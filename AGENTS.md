# AGENTS.md

Router for AI coding agents working in this repository. Humans:
[README.md](README.md) is the front door, [docs/README.md](docs/README.md)
is the docs map. This file points; it holds no rules of its own.

## Setup

```bash
devenv shell          # one-time setup: builds the locked runtime, wires git hooks
```

## Commands

```bash
devenv tasks run web:serve          # the machine in a browser, served and opened
devenv tasks run test:all           # the machine's checks: gallery, display, roms
devenv tasks run guard:lint         # the lint gate: shell syntax, json, ascii, links, rulebook
devenv tasks run guard:selftest     # every guard fired on a real violation, then clean
devenv tasks list                   # everything else; argument-taking tools are direct calls
```

## How work flows

The day-to-day loop is four documents:

- Propose or start work: [docs/dev/workflows/plan.md](docs/dev/workflows/plan.md)
- Write code: [docs/dev/workflows/build.md](docs/dev/workflows/build.md)
- Land it: [docs/dev/workflows/ship.md](docs/dev/workflows/ship.md)
- Anything went wrong: [docs/dev/workflows/fix.md](docs/dev/workflows/fix.md)

## What good looks like

- Code and tests: [docs/dev/standards/code.md](docs/dev/standards/code.md),
  [testing.md](docs/dev/standards/testing.md),
  [design.md](docs/dev/standards/design.md)
- Every file's prose: [docs/dev/standards/writing.md](docs/dev/standards/writing.md)
- The toolbelt and the guards: [docs/dev/guides/tooling.md](docs/dev/guides/tooling.md)

## Commit rules

Conventional Commits, validated by `tools/commitlint.sh`. Every
commit also carries a `Story: <PREFIX>-NNN` footer naming the role
it serves -- USER, DEV, or OPS (the roles: [plans/README.md](plans/README.md)).
The enforced rules and their proofs: [RULEBOOK.md](RULEBOOK.md).

## When in doubt

The repo's own docs are the authority; ask the owner before
inventing a convention. The project's needs trump the template.
