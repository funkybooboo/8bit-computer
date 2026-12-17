# User Documentation

For the people who run the machine this repo builds. They choose a
build -- the browser, the Digital simulator, CRUMB, or real
breadboards -- and they should never need to read this repo's code.

When you would read this: you want the machine running, or you are
writing a document for someone who does.

The builds, one line each:

- **The web build** -- the machine in a browser, every module,
  lamp and switch, no install beyond a file server. Start here.
- **The Digital build** -- the same wiring in the Digital logic
  simulator, pin-exact against Ben's KiCad project
  ([digital/](../../digital/README.md)).
- **The CRUMB build** -- the same machine in the breadboard
  simulator, module by module ([crumb/](../../crumb/README.md)).
- **Real breadboards** -- Ben's module schematics
  ([schematics/](../../schematics/README.md)) and KiCad project
  ([kicad/](../../kicad/README.md)), for building it for real.

Start with [getting-started.md](./getting-started.md). From there
the machine reference owns the detail: the
[hardware](../hardware.md), the [instruction set](../instruction-set.md),
the [program gallery](../programs.md) and the small
[.hl language](../language.md) it is written in.

No internal jargon, no architecture terms, no file paths inside
the source tree.
