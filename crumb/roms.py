#!/usr/bin/env python3
"""roms.py - export the machine's ROMs in CRUMB's Hex Editor format.

Thin adapter over tools/genroms.py, the repo's source of truth for
the machine's opcodes, microcode, and display encoding. This script
adds no tables of its own: it renders genroms.py's 28C16 images in the
format CRUMB's in-game Hex Editor loads (16 space-separated hex bytes
per line, 128 lines, trailing space, LF - byte-identical to the files
CRUMB itself exports to Documents/roms).

  roms/con-rom1.hex    control half: HLT MI RI RO IO II AI AO  (U47)
  roms/con-rom2.hex    control half: EO SU BI OI CE CO J FI   (U52)
  roms/out-display.hex  the output module's display ROM         (U45)

Control addressing (genroms.py, per docs/dev/microcode.md): step on
A0-A2, opcode on A3-A6, CF on A8, ZF on A9; the images are replicated
across A7 and A10 so any wiring of those bits reads correctly. Ground
A8/A9 until the flags register exists - the JC/JZ family then simply
does nothing, by design. Bit layout: ROM1 bits 7..0 = HLT MI RI RO IO
II AI AO; ROM2 bits 7..0 = EO SU BI OI CE CO J FI.

Display: the output module's single 28C16, the multiplexed
4-digit design (genroms.output_display, U45): the byte on A0-A7,
the digit page on A8-A9 (the multiplex counter), and the bank on
A10 - 0 selects the two-hex-digit view (high digit blanked below
0x10), 1024 the three-decimal-digit view (leading zeros blanked).
If the digits come out inverted once wired, the CRUMB display part
wants the complement - regenerate with the bytes inverted rather
than re-wiring.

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

    r1, r2 = genroms.control_images()
    images = [
        ("con-rom1.hex", r1),
        ("con-rom2.hex", r2),
        ("out-display.hex", genroms.output_display()),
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
