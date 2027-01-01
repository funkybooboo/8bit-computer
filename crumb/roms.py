#!/usr/bin/env python3
"""roms.py - export the machine's ROMs in CRUMB's Hex Editor format.

CRUMB exporter over tools/genroms.py, the repo's source of truth
for the machine's opcodes and microcode. The control pair renders
genroms.py's 28C16 images with one bit masked - ROM2 bit 0 is BO on
this build, not genroms' FI (control_pair, below); the display
image is the one thing this script owns - a verbatim transcription
of Ben Eater's own sketch, deliberately kept out of the global
tool (the CRUMB build's display is its own design, not the
web/hardware one). Both
are rendered in the format CRUMB's in-game Hex Editor loads (16
space-separated hex bytes per line, 128 lines, trailing space, LF
- byte-identical to the files CRUMB itself exports to
Documents/roms).

  roms/con-rom1.hex    control half: HLT MI RI RO IO II AI AO  (U47)
  roms/con-rom2.hex    control half: EO SU BI OI CE CO J BO   (U52)
  roms/out-display.hex  the output module's display ROM         (U45)

Control addressing (genroms.py, per docs/dev/microcode.md): step on
A0-A2, opcode on A3-A6, CF on A8, ZF on A9; the images are replicated
across A7 and A10 so any wiring of those bits reads correctly. Ground
A8/A9 until the flags register exists: the grounded flags pin the
CF=0/ZF=0 halves, where JC/JZ never jump and JNC/JNZ always do -
the conditionals wake up when the flags register lands. Bit layout:
ROM1 bits 7..0 = HLT MI RI RO IO II AI AO, rendered exactly as
genroms lays them out; ROM2 bits 7..0 = EO SU BI OI CE CO J BO -
genroms' assignment with one pin rewired: bit 0 carries BO (the B
register's output enable, U23's ~OE through inverter U10), not FI
(the flags register is not built yet), and control_pair masks it to
zero because no instruction asserts BO - unmasked, the FI bits set
on the ADD/SUB/ADDI/SUBI/DBL execute steps would assert BO
alongside EO and drive the bus twice.

Display: the output module's single 28C16, the multiplexed
4-digit design (this script's multiplexed_display, U45): the byte
on A0-A7, the digit page on A8-A9 (the multiplex counter), and
the bank on A10 - 0 is the unsigned decimal view (no leading-zero
blanking: 7 reads 007, sign page blank), 1024 the two's-complement
view (abs() digits, sign page 0x01 when negative). The content is
Ben Eater's own, transcribed from his multiplexed-display.ino
(beneater/eeprom-programmer, youtu.be/dLh1n2dErzE); the local copy
of the sketch is arduino/multiplexed-display.c. The web/hardware
build keeps its separate dec/hex design in roms/output-display.hex,
untouched here. If the digits come out inverted once wired, the
CRUMB display part wants the complement - regenerate with the bytes
inverted rather than re-wiring.

In-game: open the 28C16's Hex Editor and load the matching file. CRUMB
does not persist EEPROM contents in the .cru save, so the ROMs must be
reloaded each session; this directory (in git) is the CRUMB copy of
the truth. After editing MICROSTEPS in tools/genroms.py, run
rom:generate for the other builds, then this script to refresh the
CRUMB copies. roms/test-all-ones.hex is a burn-verification image,
not generated here.

Usage:
  python3 crumb/roms.py
"""

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import genroms                      # noqa: E402 - the tables' home

ROM_SIZE = 2048                     # 28C16: 2K x 8

# genroms' control-word assignment, pinned: the images this script
# renders are correct only while genroms lays the lines out exactly
# like this, so control_pair refuses to render if they move. ROM1
# matches this build's wiring bit for bit; ROM2's bit 0 is the one
# pin this build wires differently - FI there, BO here (the flags
# register is not built yet; BO is the B register's output enable,
# U23's ~OE through inverter U10).
GENROMS_ROM1_BITS = {"HLT": 0x80, "MI": 0x40, "RI": 0x20, "RO": 0x10,
                     "IO": 0x08, "II": 0x04, "AI": 0x02, "AO": 0x01}
GENROMS_ROM2_BITS = {"EO": 0x80, "SU": 0x40, "BI": 0x20, "OI": 0x10,
                     "CE": 0x08, "CO": 0x04, "J": 0x02, "FI": 0x01}
BO_BIT = 0x01                       # ROM2 bit 0 on this build - BO


def control_pair():
    """The control-ROM pair in this build's wiring.

    ROM1 renders genroms' image unchanged; ROM2 renders it with bit 0
    masked to zero - the one pin this build wires differently. In
    genroms' layout that bit is FI; here it is BO (the B register's
    output enable, U23's ~OE through inverter U10), and no instruction
    in the ISA asserts BO yet, so every row must read zero there.
    Unmasked, the FI bits genroms sets on the ADD/SUB/ADDI/SUBI/DBL
    execute steps would assert BO alongside EO - the ALU and the B
    register would drive the bus together. When the flags register
    lands, FI needs a pin of its own; bit 0 is taken.
    """
    if (genroms.ROM1_BITS != GENROMS_ROM1_BITS
            or genroms.ROM2_BITS != GENROMS_ROM2_BITS):
        raise SystemExit(
            "crumb/roms.py: genroms' control-word bits no longer match "
            "the pinned layout - re-check the microcode EEPROM wiring "
            "before regenerating the CRUMB ROMs")
    r1, r2 = genroms.control_images()
    return r1, bytes(b & (0xFF ^ BO_BIT) for b in r2)

# Ben Eater's digit patterns, the sketch's digits[] verbatim
# (arduino/multiplexed-display.c; identical to genroms.SEG_DIGITS,
# kept local so the CRUMB display image stands on its own).
DIGITS = [0x7e, 0x30, 0x6d, 0x79, 0x33, 0x5b, 0x5f, 0x70, 0x7f, 0x7b]


def multiplexed_display():
    """U45: the output module's display ROM, Ben Eater's own image,
    transcribed from his programmer sketch multiplexed-display.ino
    (beneater/eeprom-programmer; youtu.be/dLh1n2dErzE; local copy:
    arduino/multiplexed-display.c).

    The byte on A0-A7, the digit page on A8-A9 (ones, tens,
    hundreds, sign), the bank on A10: bank 0 is unsigned decimal
    with NO leading-zero blanking (7 reads 007) and a blank sign
    page; bank 1024 is the two's-complement view - abs() digits
    and a 0x01 sign byte on the sign page when the value is
    negative. The sketch's C integer division truncates toward
    zero; a // b on the abs() value gives the same digits.
    """
    rom = [0] * ROM_SIZE
    for b in range(256):
        rom[b] = DIGITS[b % 10]                     # ones
        rom[256 + b] = DIGITS[b // 10 % 10]         # tens
        rom[512 + b] = DIGITS[b // 100 % 10]        # hundreds
        # 768 + b stays 0x00: the unsigned sign page
        v = b - 256 if b & 0x80 else b              # the byte as signed
        a = -v if v < 0 else v                      # the sketch's abs()
        rom[1024 + b] = DIGITS[a % 10]              # ones, signed
        rom[1280 + b] = DIGITS[a // 10 % 10]        # tens, signed
        rom[1536 + b] = DIGITS[a // 100 % 10]       # hundreds, signed
        rom[1792 + b] = 0x01 if v < 0 else 0x00     # sign
    return bytes(rom)


def crumb_text(img):
    """One image -> CRUMB Hex Editor text: 16 bytes per line."""
    lines = []
    for base in range(0, ROM_SIZE, 16):
        lines.append(" ".join("%02X" % b for b in img[base:base + 16]) + " ")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="export the machine's ROMs in CRUMB's Hex Editor format")
    args = ap.parse_args(argv)

    r1, r2 = control_pair()
    images = [
        ("con-rom1.hex", r1),
        ("con-rom2.hex", r2),
        ("out-display.hex", multiplexed_display()),
    ]
    romdir = os.path.join(HERE, "roms")
    for name, img in images:
        path = os.path.join(romdir, name)
        with open(path, "w", newline="\n") as f:
            f.write(crumb_text(img))
        print("wrote %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
