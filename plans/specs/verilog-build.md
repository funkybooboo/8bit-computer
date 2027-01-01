# The Verilog build

For the builder who picks up USER-002, and for anyone deciding
whether to trust its result.
When you would read this: before building the Verilog build, or
when wondering why it is shaped the way it is.

## What a build must prove here

The builds that already run carry proofs, and a new build earns
its place by carrying the ones it can:

- Behavior: the program gallery passes the frozen expectations in
  [programs/verify.py](../../programs/verify.py). Today that
  check drives the web build.
- Wiring: the chips and pins match the reference netlist
  ([kicad/8bit-computer.net](../../kicad/8bit-computer.net)) the
  way [digital/netlist.py](../../digital/netlist.py) checks the
  Digital build, pin for pin.

The web build carries only the behavior proof; a Verilog build can
carry both, and that is most of the point of adding it.

## The shape: structural, not behavioral

The build is one module per IC type -- the 74LS273, the 28C16, the
74LS139, every chip the schematics use -- one named instance per
chip, pins by number, wired net for net after the schematics.

The netlist check works on (chip, pin) -> net. Only a structural
build has chips and pins to check. A behavioral build (registers
and ALU as always blocks, the bus as a mux) could pass the gallery
but could not be wiring-checked, and would restate what the web
emulator already is.

The bus stays tri-state where the schematics drive it that way. In
simulation it is a tri net, z when nothing drives it -- Icarus
models that faithfully, and high-Z fidelity is a proven need in
this repo (the patched Digital jar). Hand-rewriting the bus as a
mux would delete the output-enable pins the netlist check must
see, so it is not done. Synthesis resolves tri-states to muxes on
its own when the FPGA story starts.

The HLT line gates the clock exactly as the machine wires it; the
clock-enable idiom belongs to the FPGA shell, not the core.

## The moving parts

- A new verilog/ directory, with its own README like the other
  build directories: the IC library, the machine modules, the top
  core, a testbench. Instance names carry the schematic
  designators.
- The ROMs stay single-sourced: a small converter turns the
  [roms/](../../roms/README.md) images into $readmemh files (the
  Digital "v2.0 raw" header line is the only thing to strip), and
  the generated files are gitignored build artifacts, the same
  doctrine as [programs/](../../programs/README.md). The same
  converter pattern loads a program's .bin as the RAM image for
  the gallery.
- The netlist check grows a Verilog side: an extractor that reads
  the structural build and prints (chip, pin) -> net in the form
  the two existing netlist tools speak, for the same pin-by-pin
  comparison.
- [programs/verify.py](../../programs/verify.py) grows a backend:
  the same expectations table runs the gallery on the web build
  and on the Verilog build.
- Icarus Verilog and Yosys enter the devenv runtime. Verilator
  stays out: it is 2-state, wrong for a bus whose z matters.

## Core and shell

The top module is the machine and nothing else. Clock generation,
button debounce, pin mapping, and constraints belong to a shell a
later FPGA story adds above the unchanged core. That story is not
this one; this build leaves its door open, and the synthesis
criterion is the door.

## Open points

- The extractor: parse a constrained structural style with a
  small script, the netlist.py pattern, or read the design with
  Yosys and dump its JSON netlist. Yosys is entering the runtime
  anyway for the synthesis criterion, so the JSON route may prove
  cheaper; the builder measures and picks.
- Identity: the comparison keys on the schematic designators
  (kicad/netlist.py takes --refs U37,U38,...), so the Verilog
  instances carry the same names; the exact keying is confirmed
  against the two existing netlist tools during the build.
- Coverage: parity is checked over what the reference netlist
  covers -- the modules of 8bit-computer.net, display chain and
  front panel included, not just what the gallery needs.
- The Digital build keeps its job. Whether the Verilog build one
  day replaces it -- the patched jar, the headless Java drivers --
  is a question for after it proves itself.
