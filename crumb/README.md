# crumb/ - the Crumb build

The machine in [Crumb](https://crumb.breadboard.cc/), the breadboard
simulator - the dress rehearsal before the real breadboards.
Current state: the clock module and the A register (`Computer.cru`)
are verified working -- load, reset, hold, and output to the bus all
respond by hand; the B register is wired to the same pattern, ready
for its hand tests; the instruction register is wired the same way
but mirrored, its low nibble driving the bus and its high nibble
reserved for the decoder boards.

Build policy: every LED gets a 1k series resistor (the A register's
LEDs were re-tied; the reasoning lives in the
[guide](../docs/dev/guides/crumb.md#simulation-vs-real-hardware)).

`pull-from-crumb.sh` copies the .cru files plus the arduino/ sketches and
roms/ ROM hex from the Steam install into this repo (safe direction).
`push-to-crumb.sh` pushes them back into the game - it refuses to run while
CRUMB is open, so close the game first. Both list the pending changes and
ask y/N before writing anything - the default answer is no; `--yes` skips
the prompt and `--dry-run` lists only.

(devenv: `devenv tasks run crumb:pull` / `crumb:push`.)

`Computer-Mike-Bushell.cru` is the CRUMB creator's own build of Ben
Eater's 8-bit computer - the authoritative
reference for the rest of the build; the video and the .cru download
are linked in the repo-level [Credits](../README.md#credits). His
clock module: astable = 1k + 50k + 1M pot + 1uF; debounce monostable
= 1M + 0.45uF.

## Netlisting the saves

`netlist.py` extracts electrical netlists from a .cru save: component
inventory, every net, per-module IC pin tables, and heuristic wiring
checks. `cru.py` is the one CLI for .cru files - netlisting plus the
operations around it:

    python3 crumb/netlist.py crumb/Computer.cru --module "A Register" --check
    python3 crumb/cru.py diff /tmp/old.cru crumb/Computer.cru --summary
    python3 crumb/cru.py stats crumb/Computer.cru

`cru.py diff` answers "what did I just build in-game?" - compare a git
revision against the working file and see every added wire and part
(`git show HEAD:crumb/Computer.cru > /tmp/old.cru` first). `cru.py
stats` is the build-progress table, board by board. `netlist.py
--check` flags control pins welded to power rails - the checks that
caught the A register's dead output enable.

Both tools share one model of the save format, verified against
`Computer-Mike-Bushell.cru` and the working clock module: breadboard
hole ids, IC tie order (DIP pin order, pin 1 at the south-west pin),
and rail-strip structure (two lines, 12-hole id blocks). The rail
lines are electrically continuous end to end - the proof and the
format details live in
[docs/dev/guides/crumb.md](../docs/dev/guides/crumb.md) - so the
default `--rails line` model matches the hardware; `block` and `hole`
remain for what-if analysis.

The same guide also records where CRUMB's simulation differs from
real hardware (undriven inputs read low, PSU cycles do not clear IC
state) - worth knowing before trusting any single test result.

## ROM images

`roms.py` is a thin adapter over [tools/genroms.py](../tools/genroms.py),
the repo's source of truth for the opcodes and microcode: it renders
the same tables every other build runs in the format CRUMB's in-game
Hex Editor loads (16 bytes per line, trailing space - byte-identical
to the game's own exports).

    python3 crumb/roms.py            # writes con-rom1/2 + out-display
    devenv tasks run rom:table       # prints the canonical microcode

- `con-rom1.hex` + `con-rom2.hex` - the control pair: ONE shared
  image, the two files byte-identical - either loads into either
  chip. The build pages it on A7 (ROM1's A7 grounded, ROM2's tied
  to +5): ROM1 reads the bit-7-clear page, bits 7..0 = HLT MI RI
  RO IO II AI AO; ROM2 the bit-7-set page, bits 7..0 = EO SU BI
  OI CE CO J BO. Step on A0-A2, opcode on A3-A6, CF on A8, ZF on
  A9; ground the flag lines until the flags register exists - the
  grounded halves make JC/JZ never jump and JNC/JNZ always do, so
  the conditionals wait for the flags register. The ROM2 page's
  bit 0 is BO, not
  genroms' FI: the flags register is not built yet, the pin is
  wired to the B register's output enable, and no instruction
  asserts it - roms.py masks the bit so the arithmetic execute
  steps cannot drive the ALU and the B register onto the bus
  together. The full 16-opcode ISA is already in the table; edit
  MICROSTEPS in tools/genroms.py, run rom:generate, then this
  script to refresh the CRUMB copies.
- `out-display.hex` - the output module's single 28C16, the
  multiplexed 4-digit design (U45): the byte on A0-A7, the digit
  page on A8-A9 (the multiplex counter), the bank on A10 - 0 is
  the unsigned decimal view (no leading-zero blanking: 7 reads
  007, sign page blank), 1024 the two's-complement view (abs()
  digits, sign page 0x01 when negative). The content is Ben
  Eater's own, transcribed from his multiplexed-display.ino
  programmer sketch (local copy: arduino/multiplexed-display.c)
  into crumb/roms.py - the global tools stay untouched; the
  web/hardware build's dec/hex image (roms/output-display.hex)
  is separate and unaffected. If the digits come out inverted
  once wired, the CRUMB display part wants the complement -
  invert the bytes rather than re-wiring.

The push script syncs `roms/` into the game's `Documents/roms`, and
the 28C16's Hex Editor loads them from there. CRUMB does not
persist EEPROM contents in the `.cru` save - every fresh open
starts blank - so `roms/` in git is the CRUMB copy of the truth,
reloaded in-game each session. `test-all-ones.hex` and
`test-all-zeros.hex` are burn-verification images, not generated
by the script. `mike-*.hex`
are Mike's own exports kept as reference; his machines use a
different bit layout, so they never go into our sockets.
