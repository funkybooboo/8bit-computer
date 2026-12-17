# Tooling

For anyone about to run, add to, or wonder about the repo's tools and
guards. Human or agent.
When you would read this: before calling a tool, before adding a
check, or when something just fired and you want to know what.

## The guards, and when they run

| Guard | Runs when | What it checks |
|---|---|---|
| `.githooks/pre-commit` | every commit | gitleaks on staged changes, then the full lint gate |
| `.githooks/commit-msg` | every commit | the message, via `tools/commitlint.sh` |
| `tools/lint.sh` | pre-commit, and CI on every push | shell syntax, JSON validity, ASCII, link resolution, the grep-c trap, the rulebook |
| `tools/selftest.sh` | before landing a guard change, and CI on every push | fires every guard on a real violation, then passes clean |
| `tools/rulebook.sh check` | inside the lint gate, and CI | every enforced rule has an enforcer and a live proof; the table is never empty |
| CI (`.github/workflows/ci.yml`) | every push and PR | the lint gate, the rulebook check, the machine's checks, a secret scan -- the same commands, so local green means CI green |

Hooks are wired once per clone by `devenv shell`
(`git config core.hooksPath .githooks`). `--no-verify` is an escape
hatch whose use is recorded in the rulebook, not a convenience.

## The toolbelt

Every guard is a script in `tools/`, bash so far; the machine's
own tools live there too and in the build directories -- python and
javascript, each documented in [tools.md](../../../docs/tools.md). Each one's header comment says what it does, why it
exists, and how to call it. Run them from anywhere; they find the
repo root themselves.

| Tool | What it does |
|---|---|
| `tools/commitlint.sh` | validates commit messages: Conventional Commits, plus a `Story:` footer naming the story's role prefix (USER, DEV, OPS -- `STORY_PREFIXES` in the script) |
| `tools/rulebook.sh` | `add` a rule row, `list` them, `check` them; check fails on an empty table, an incomplete row, or an expired exemption |
| `tools/lint.sh` | the lint gate -- the local mirror of what CI checks |
| `tools/selftest.sh` | fires every guard on a staged real violation, then runs the gate clean; the proofs behind the rulebook, rerunnable |
| `tools/lib.sh` | shared helpers; sourced by the others, never executed |

## How to add a check

When a defect teaches a rule (the method:
[workflows/fix.md](../workflows/fix.md)):

1. Add the check to `tools/lint.sh` (or as a type error, a test, a
   structural change -- the least skippable mechanism that works).
2. Prove it fires on the real historical defect.
3. Add the rulebook row: `tools/rulebook.sh add "rule" "enforcer"
   "proof sha"`.
4. CI runs the gate, so nothing else needs wiring.

## The self-test

Every guard's proof is one command: `tools/selftest.sh`
(`devenv tasks run guard:selftest`) stages real violations, watches
each check fire and name its violation, cleans up, and passes the
full gate. Run it after changing any guard; CI runs it on every
push. A check that stops firing is caught by the self-test, not by
the next real defect.

## devenv tasks

`devenv tasks list` lists them; `devenv.nix` defines them, and the
flake lock hash-pins every tool they run. The real ones:
`guard:lint`, `guard:rulebook-check`, `guard:selftest`,
`secrets:scan`; the machine's own checks -- `web:serve`,
`web:display-check`, `gallery:build`, `gallery:verify`, `test:all`,
`rom:check`, `rom:generate`, `rom:table`, `crumb:pull`,
`crumb:push`. Argument-taking operations (compiling one program,
running one image, the EEPROM tool, the netlists) have no task:
[tools.md](../../../docs/tools.md) documents each direct call.

The runtime principle (v2): everything the repo's tasks and guards
invoke -- bash, the text utilities, git, python, node, gitleaks --
comes from `packages` in devenv.nix, locked by the flake, never
from the machine. The Digital simulator's Java GUI is a human-shell
convenience and stays a system concern (digital/gui finds it);
editors and other human-shell conveniences stay system concerns too.
`tools/lib.sh` makes it real from any shell: it re-execs its caller
under the profile's pinned bash and puts the profile's bin first on
PATH, so a commit from a bare shell runs on the locked runtime
without anyone entering the shell first.
