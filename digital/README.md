# digital/ - the Digital build

The whole computer as one Digital circuit: Computer.dig - all ten
modules plus the front panel, with the EEPROM contents stored in the
circuit file itself.

- What the parts are and how they make a computer:
  [../docs/user/architecture.md](../docs/user/architecture.md)
- Every part and every wire: [../docs/user/hardware.md](../docs/user/hardware.md)
- The EEPROM images and how to change them:
  [../roms/README.md](../roms/README.md), [../docs/dev/tools.md](../docs/dev/tools.md)
- Headless simulation: `digsim` (drives Digital's own model, see its
  `--help`); netlist cross-checks: `netlist.py`.
- GUI with the Driver high-Z fix: `gui` - builds a patched Digital.jar
  on demand and launches it (why: [../docs/dev/tools.md](../docs/dev/tools.md),
  "Digital 0.31 notes"). Use the same jar headless with
  `DIGITAL_JAR=~/.cache/digital-patched/Digital.jar digsim ...`.

(The GUI is a direct call - `digital/gui` - since it is an
interactive Java application, a human-shell convenience outside the
locked runtime; so is `digital/digsim` for headless runs. The `rom`,
`netlist-digital` and `netlist-kicad` tools are direct calls too,
all documented in [../docs/dev/tools.md](../docs/dev/tools.md).)
