#!/usr/bin/env python3
"""
roms.py - the CRUMB build's EEPROM images, in the game's Hex Editor format.

THE CRUMB DEVIATION (deliberate): the real-hardware build follows Ben
Eater and this repo's canonical ROMs (tools/genroms.py, the 16-opcode
ISA). The CRUMB build deviates on two modules, on purpose, because
Ben's arrangements do not survive CRUMB's stepped simulation while
Mike Bushell's demonstrably do (his reference build runs in this
install):

- the EEPROM programmer follows Mike's: both 74HC595s generate the
  11-bit address, the Nano drives the 8 data lines directly (D4-D11),
  and one sketch burns either half of the 16-bit control word
  (CHOICE on D13 picks the half). Ben's shiftOut-based sketch stalls
  in the interpreter; Mike's delay(1)-spaced bit-bang runs. The
  microcode table itself is parsed straight out of
  arduino/mike-arduino.c - the exact sketch the Nano runs - so the
  burned ROMs and these hex images cannot drift apart.
- the output display follows Mike's: two 28C16s, the whole output byte
  on A0-A7, the digit page on A8-A10, common-cathode segments
  (0x3F = '0'). Decoded from Mike's own exports:
    page 0: out-rom1 = hundreds, blanked below 100 (one stray '0'
            burned at 78 - Mike's table, kept verbatim);
            out-rom2 = tens, blanked below 10
    page 1: both ROMs = tens, unblanked (note: NOT the ones digit -
            no page in Mike's exports carries ones)
    page 2: both ROMs = hundreds, unblanked
    pages 3-7: zero
  Page bytes at 255 are blank on pages 1 and 2.

Control-word halves (bit 7..0 of each ROM byte):
  con-rom1: HLT IO BO AI AO J CE CO   (the high half of the word)
  con-rom2: SU EO BI OI MI RI RO II   (the low half)
The table lives at words 0-127 (step on A0-A2, opcode on A3-A6);
words 128-2047 are zero. This is Mike's ISA (NOP LDA ADD JMP OUT HLT
implemented), NOT the canonical genroms table - see the deviation
note above.

Files written to roms/ (2K bytes, 16 per line, CRUMB Hex Editor
format, byte-identical to Mike's exported roms/mike-*.hex):
  con-rom1.hex con-rom2.hex out-rom1.hex out-rom2.hex

Usage:
  python3 crumb/roms.py            # write the four images
  python3 crumb/roms.py --check    # verify against mike-*.hex only
"""

import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKETCH = os.path.join(HERE, "arduino", "mike-arduino.c")
ROMS = os.path.join(HERE, "roms")
ROM_SIZE = 2048

SEG = [0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F]
BLANK = 0x00


def parse_sketch(path):
    """Mike's microcode: the #define bit positions and the data[] table,
    read out of the C sketch the Nano runs."""
    src = open(path).read()
    src = re.sub(r"//[^\n]*", "", src)
    bits = {}
    for name, shift in re.findall(r"#define\s+(\w+)\s+1\s*<<\s*(\d+)", src):
        bits[name] = 1 << int(shift)
    table = []
    m = re.search(r"data\[\]\s*=\s*\{(.*?)\};", src, re.S)
    for row in m.group(1).split(","):
        row = row.strip()
        if not row:
            continue
        word = 0
        for term in row.split("|"):
            term = term.strip()
            word |= int(term) if term.isdigit() else bits[term]
        table.append(word)
    assert len(table) == 128, "expected 128 microcode words, got %d" % len(table)
    return table


def control_roms():
    """con-rom1 = high half of each word, con-rom2 = low half."""
    words = parse_sketch(SKETCH)
    hi = bytearray(ROM_SIZE)
    lo = bytearray(ROM_SIZE)
    for adr, word in enumerate(words):
        hi[adr] = (word >> 8) & 0xFF
        lo[adr] = word & 0xFF
    return {"con-rom1.hex": hi, "con-rom2.hex": lo}


def display_roms():
    """Mike's two display EEPROMs: digit pages on A8-A10, byte on A0-A7."""
    rom1 = bytearray(ROM_SIZE)
    rom2 = bytearray(ROM_SIZE)
    for v in range(256):
        # page 0: hundreds (blanked, with Mike's stray '0' at 78), tens
        rom1[v] = SEG[v // 100] if v >= 100 else (SEG[0] if v == 78 else BLANK)
        rom2[v] = SEG[(v // 10) % 10] if v >= 10 else BLANK
        # page 1: tens unblanked; page 2: hundreds unblanked
        digit = SEG[(v // 10) % 10] if v != 255 else BLANK
        rom1[256 + v] = rom2[256 + v] = digit
        digit = SEG[v // 100] if v != 255 else BLANK
        rom1[512 + v] = rom2[512 + v] = digit
    return {"out-rom1.hex": rom1, "out-rom2.hex": rom2}


def ones_rom():
    """The ones-digit EEPROM (out-rom3). Mike drives his 4th display
    from a third 28C16 on his BI board; he never exported its
    contents, so this image is our own: page 0 carries the decimal
    ones digit of the byte on A0-A7, blank at 255 like his pages."""
    rom3 = bytearray(ROM_SIZE)
    for v in range(255):
        rom3[v] = SEG[v % 10]
    return {"out-rom3.hex": rom3}


def crumb_text(img):
    """One CRUMB Hex Editor file: 16 uppercase hex bytes per line,
    each followed by a space; 128 lines, LF endings."""
    lines = []
    for base in range(0, len(img), 16):
        lines.append(" ".join("%02X" % b for b in img[base:base + 16]) + " ")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="export the CRUMB build's ROMs in Mike Bushell's "
                    "arrangement (see module docstring)")
    ap.add_argument("--check", action="store_true",
                    help="verify against Mike's exports, write nothing")
    args = ap.parse_args(argv)

    images = {}
    images.update(control_roms())
    images.update(display_roms())
    images.update(ones_rom())

    # The proof: every image must equal Mike's own export byte for byte.
    failures = []
    for name, img in sorted(images.items()):
        if name == "out-rom3.hex":
            continue    # ours by design; Mike never exported his ones ROM
        ref = os.path.join(ROMS, "mike-" + name)
        if not os.path.exists(ref):
            failures.append("%s: no reference export" % name)
            continue
        ref_img = bytes(int(b, 16) for b in open(ref).read().split())
        if bytes(img) != ref_img:
            bad = [i for i in range(ROM_SIZE) if img[i] != ref_img[i]]
            failures.append("%s: %d bytes differ (first at %d)"
                            % (name, len(bad), bad[0]))
    if failures:
        for f in failures:
            print("FAIL %s" % f, file=sys.stderr)
        return 1
    print("all four images match Mike's exports byte for byte")

    if args.check:
        return 0
    for name, img in sorted(images.items()):
        path = os.path.join(ROMS, name)
        with open(path, "w", newline="\n") as fh:
            fh.write(crumb_text(img))
        print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
