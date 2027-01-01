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

`roms.py` renders the CRUMB build's four 28C16 images in the game's
Hex Editor format (16 bytes per line, trailing space). The CRUMB
build **deliberately deviates from Ben Eater's arrangement** - and
from this repo's canonical ROMs ([tools/genroms.py](../tools/genroms.py),
which the real-hardware build follows) - because Ben's
`shiftOut`-based programmer and per-nibble display do not survive
CRUMB's stepped simulation, while Mike Bushell's demonstrably do.
The deviation is CRUMB-only and on purpose:

- The EEPROM programmer follows Mike's: both 74HC595s generate the
  11-bit address, the Nano drives the eight data lines directly
  (D4-D11), and one sketch burns either half of the 16-bit control
  word (CHOICE on D13 picks the half). The microcode table is
  parsed straight out of `arduino/mike-arduino.c` - the exact
  sketch embedded in the in-game Nano - so the burned ROMs and
  these hex images cannot drift apart. Mike's ISA (NOP LDA ADD
  JMP OUT HLT) is implemented; the rest of the table is zeros.
- The output display follows Mike's: two 28C16s, the whole output
  byte on A0-A7, the digit page on A8-A10, common-cathode
  segments.

    python3 crumb/roms.py            # writes con-rom1/2 + out-rom1/2/3
    python3 crumb/roms.py --check    # verify against mike-*.hex only

- `con-rom1.hex` - control word high half, bits 7..0 = HLT IO BO
  AI AO J CE CO; table at words 0-127 (step on A0-A2, opcode on
  A3-A6), zeros beyond.
- `con-rom2.hex` - control word low half, bits 7..0 = SU EO BI
  OI MI RI RO II.
- `out-rom1.hex` / `out-rom2.hex` - the display pair. Digit pages
  on A8-A10: page 0 = hundreds on ROM1 (blanked below 100, one
  stray '0' burned at 78 - Mike's table, kept verbatim) and tens
  on ROM2 (blanked below 10); page 1 = tens unblanked on both;
  page 2 = hundreds unblanked on both; pages 3-7 zero. Note the
  ones digit appears on no page in Mike's exports - he drives his
  4th display from a third 28C16 on his BI board.
- `out-rom3.hex` - the ones digit for that 4th display, seated on
  the IO board's east end in our build. Our own image (Mike never
  exported his): words 0-254 = SEG[byte % 10], word 255 blank
  like his pages, pages 1-7 zero. Its A0-A7 taps the same
  register-output nets as the other two ROMs, so it needs no
  separate wiring; burn it alongside the others.

Every generated image is verified byte-for-byte against Mike's own
exports (`mike-*.hex`), which double as the reference copies and
never go into sockets directly. The push script syncs `roms/` into
the game's `Documents/roms`, and the 28C16's Hex Editor loads them
from there. CRUMB does not persist EEPROM contents in the `.cru`
save - every fresh open starts blank - so `roms/` in git is the
CRUMB copy of the truth, reloaded in-game each session.
`test-all-ones.hex` and `test-all-zeros.hex` are burn-verification
images, not generated by the script.
