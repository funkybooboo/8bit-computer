# Documentation

For anyone opening this repo: the map of what to read and when.
When you would read this: first contact with the docs, or when you
need a fact and cannot remember which file owns it.

## How docs work here

- **Every document is written for one kind of reader.** Documents
  live in role homes; a doc names its home. Nothing sits at this
  directory's root -- every document is under a role.
- **Every document opens with two lines:** who it is for, and when
  you would read it. If a doc cannot answer both, it does not
  exist.
- **Each kind of truth has one home.** Every other mention links
  there instead of repeating it. If you find yourself restating
  something, link it.
- **Docs update with the code.** A change that changes behavior
  updates the doc in the same commit.

## Role homes

| Home | Serves | Contents |
|---|---|---|
| [user/](./user/) | the people who run the machine, in any build: the browser, the Digital simulator, CRUMB, or real breadboards | getting started, and the machine reference: the [hardware](./user/hardware.md), the [architecture](./user/architecture.md), the [instruction set](./user/instruction-set.md), both [languages](./user/language.md), the [program gallery](./user/programs.md), the [additions](./user/additions.md) |
| [dev/](./dev/) | the people who change this repo (humans and the agents acting for them) | the workflows, the standards, the guides, and the builder's reference: [every command](./dev/tools.md), the [microcode](./dev/microcode.md), the staged paths to [a C compiler](./dev/getting-to-c.md) and [an OS](./dev/getting-to-os.md) |
| [operator/](./operator/) | whoever serves the web build to other people | the serve story, today and when hosted |

## The developer home

| Path | What it holds |
|---|---|
| [dev/workflows/](./dev/workflows/) | the day-to-day loop: plan, build, ship, fix, operate |
| [dev/standards/](./dev/standards/) | what good code, tests, design, and prose look like |
| [dev/guides/](./dev/guides/) | the toolbelt and guards today; feature-specific guides as they appear |

## The when-to-read index

| Read | When |
|---|---|
| [user/getting-started.md](./user/getting-started.md) | you want the machine running, first time |
| [user/hardware.md](./user/hardware.md) | what the modules are, how the front panel loads a program |
| [user/instruction-set.md](./user/instruction-set.md) | what every instruction does |
| [user/language.md](./user/language.md) | the .hl language the gallery is written in |
| [user/programs.md](./user/programs.md) | the program gallery, program by program |
| [dev/tools.md](./dev/tools.md) | every command in the repo, by hand and by task |
| [dev/microcode.md](./dev/microcode.md) | the microsteps behind every instruction |
| [workflows/README.md](./dev/workflows/README.md) | before the first piece of work -- the shape of the whole loop |
| [workflows/plan.md](./dev/workflows/plan.md) | before proposing or starting any piece of work |
| [workflows/build.md](./dev/workflows/build.md) | before writing code |
| [workflows/ship.md](./dev/workflows/ship.md) | when acceptance criteria pass |
| [workflows/fix.md](./dev/workflows/fix.md) | when something breaks, fails a check, or gets corrected |
| [workflows/operate.md](./dev/workflows/operate.md) | when the web build gets served beyond your own laptop |
| [standards/code.md](./dev/standards/code.md) | while writing any code |
| [standards/testing.md](./dev/standards/testing.md) | while writing any test |
| [standards/design.md](./dev/standards/design.md) | before modeling a domain or drawing a boundary |
| [standards/writing.md](./dev/standards/writing.md) | while writing any file |
| [standards/documentation.md](./dev/standards/documentation.md) | before adding or editing a doc |
| [guides/tooling.md](./dev/guides/tooling.md) | before adding a check, a tool, or wondering what just fired |
| [guides/crumb.md](./dev/guides/crumb.md) | before editing a .cru file, or when a CRUMB save or simulation misbehaves |

Everything the repo enforces is registered in
[RULEBOOK.md](../RULEBOOK.md). Everything this repo is and how to
start it is [README.md](../README.md).
