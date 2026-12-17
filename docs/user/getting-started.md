# Getting Started

For the person who wants the machine running for the first time.
When you would read this: you want to watch a breadboard computer
count, and you have not opened this repo before.

## What you get

Ben Eater's 8-bit breadboard computer, running in your browser:
every module, lamp and switch, laid out like the real thing. It
powers on like the hardware does -- empty memory, clock ticking --
and you load programs the way the hardware does, through the front
panel.

## Requirements

A browser, and a way to serve the repo's files. With
[devenv](https://devenv.sh) installed (nix is the prerequisite),
both come from one command. Without it, any static file server
works -- the web build has no dependencies of its own.

## First run

1. From the repo root, start the server and open the build:

       devenv tasks run web:serve

   (or, by hand: `python3 -m http.server`, then open
   <http://localhost:8000/web/>)

2. The machine powers on: empty RAM (16 NOPs), the clock already
   ticking. Nothing is broken -- the real machine starts the same
   way.

3. There is exactly one way to load a program, the same way the
   hardware does it: the dipswitches. Build the entry listing for
   any program in the gallery:

       devenv tasks run gallery:build

   ...then enter it on the panel (the procedure:
   [hardware.md](../hardware.md), "Front panel"; the app's footer
   carries the same steps), press RESET, and watch the display
   count.

4. Pick any program from the [gallery](../programs.md), or write
   your own in the small [.hl language](../language.md).

## Where to go next

- The other builds: the Digital simulator
  ([digital/](../../digital/README.md)), CRUMB
  ([crumb/](../../crumb/README.md)), or the schematics for building
  it real ([schematics/](../../schematics/README.md)).
- What the machine can do: the [instruction set](../instruction-set.md).
