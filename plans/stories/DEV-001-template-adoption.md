# DEV-001: the repo matches the house template

As a dev, I want this repo to carry the template's v2.1.1 shape --
the locked runtime, the guards, the role homes, the planning layer
-- so work here runs the way the house's other repos run and the
guards prove themselves on command.

## Acceptance criteria

### AC1: the runtime is locked

Given a fresh clone with nix, when `devenv shell` runs, then the
environment builds from devenv.lock (bash, the text utilities, git,
python, node, gitleaks) and the git hooks are wired; mise is gone.

### AC2: the guards fire and prove it

Given the toolbelt, when `devenv tasks run guard:selftest` runs
(or CI does), then every check fires on a staged real violation
and the full gate passes clean.

### AC3: the machine's checks keep running

Given the task registry, when `devenv tasks run test:all` runs
(or the CI Test job), then the gallery verifies against its frozen
expectations, the display decode matches, and roms/ matches the
generator.

### AC4: the roles are named

Given the role model (user / dev / operator), when a commit lands,
then it carries a Story footer naming its role prefix, and every
role has a docs home.

## Status

done (shipped 2026-12-17; CI green on the branch -- lint, rulebook,
selftest, test, secrets, all checks; approved that day)
