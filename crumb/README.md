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

`pull-from-crumb.sh` copies the .cru files from the Steam install into
this repo (safe direction). `push-to-crumb.sh` pushes them back into the
game - it refuses to run while CRUMB is open, so close the game first.
`--dry-run` shows what would move, in either script.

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
