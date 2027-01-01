# USER-002: the machine runs in Verilog

As a user, I want to run the machine's programs in a Verilog
build, so that a fifth build of the machine exists -- one an FPGA
can wear later -- and it carries the same wiring and behavior
proofs as the builds that already run.

The shape of the build and its open points are in
[specs/verilog-build.md](../specs/verilog-build.md).

## Acceptance criteria

### AC1: the gallery passes on the Verilog build

Given the Verilog build with its control and display ROMs loaded
from the images in [roms/](../../roms/README.md), when
[verify.py](../../programs/verify.py) runs the program gallery on
the web build and the Verilog build, then both meet the same
expectations table.

### AC2: the wiring is netlist-checked like the Digital build's

Given the Verilog build wired after the schematics, when the
netlist check extracts its chips and pins, then every pin matches
the reference netlist the Digital build is checked against
([8bit-computer.net](../../kicad/8bit-computer.net)), pin for pin.

### AC3: the core synthesizes

Given the machine core written in a synthesizable subset, when
Yosys reads and synthesizes it, then the pass completes without
errors -- the door the FPGA build walks through later.

## Status

planned
