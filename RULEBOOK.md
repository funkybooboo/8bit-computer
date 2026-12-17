# Rulebook

The registry of enforced rules: each recurring rule this repo holds,
paired with what enforces it now and the commit that proves the
enforcer fires on a real defect.

The contract:

- A rule with no enforcer is a bug in this file.
- An enforcer never watched fire on a real defect is a guess.
- A check that finds nothing fails: an empty table is a red, not a
  green.

Managed by `tools/rulebook.sh` (`add`, `list`, `check`); checked by
`tools/lint.sh` on every commit and by CI on every push. Exemptions
live in the enforcer cell and carry three things: the reason, an
expiry date, and the approval -- `exempt until 2027-06-01 (reason:
...; operator-approved)`.

Ported from the template repo (v2.1.1) by DEV-001, per the
operator's direction that this repo match the template. The rows
below are this repo's real rules: the guard rows name the checks
that landed with the toolbelt, and the machine rows name the
checks that already existed -- the gallery's frozen expectations,
the ROM drift check, the display decode proof -- and where their
enforcer runs now. The proof cells name the landing commit; the
follow-up commit replaces those names with the real sha.

| rule | enforcer | proof |
|---|---|---|
| commit messages follow Conventional Commits and cite their story (USER/DEV/OPS) | tools/commitlint.sh via .githooks/commit-msg | DEV-001's landing commit (probed live; the selftest rejects each bad shape) |
| no secrets in commits | gitleaks (.githooks/pre-commit + CI) | DEV-001's landing commit (probed live: a staged fake PEM key rejected by name) |
| every shell file parses | tools/lint.sh (bash -n) | DEV-001's landing commit (probed live in the selftest) |
| every tracked JSON file is valid | tools/lint.sh | DEV-001's landing commit (probed live in the selftest) |
| agent-written content is ASCII only | tools/lint.sh (ascii check) | DEV-001's landing commit (probed live in the selftest) |
| every relative markdown link points at a file that exists | tools/lint.sh (link resolution) | DEV-001's landing commit (probed live in the selftest) |
| grep -c counts carry or-true in error-exit contexts | tools/lint.sh (grep-c trap scan) | DEV-001's landing commit (probed live; its first catch was the selftest's own generator line) |
| every enforced rule has an enforcer and a live proof, and this table is never empty | tools/rulebook.sh check | DEV-001's landing commit (probed live in the selftest) |
| the guards themselves are tested: every check fires on a staged real violation, then the full gate passes clean | tools/selftest.sh via guard:selftest + CI | DEV-001's landing commit (the selftest run of record) |
| the runtime is locked -- every tool the tasks and guards invoke comes from devenv.nix, never the machine | tools/lib.sh re-exec under pinned bash + CI on the locked runtime | DEV-001's landing commit |
| every gallery program behaves exactly as its frozen expectations say (programs/verify.py is the contract) | gallery:verify in test:all + the CI Test job | DEV-001's landing commit (the suite predates the row; the row records its enforcer) |
| the images in roms/ are exactly the generator's tables -- roms/ and tools/genroms.py never drift | rom:check (tools/genroms.py --check) in test:all + the CI Test job | DEV-001's landing commit (the suite predates the row; the row records its enforcer) |
| the web build decodes output-display.hex exactly as the hardware does | web:display-check (web/test/test_display.mjs) in test:all + the CI Test job | DEV-001's landing commit (the suite predates the row; the row records its enforcer) |

When a defect appears: fix the class, not the instance; escalate the
enforcer to the least skippable mechanism that works; prove it fires
on the real defect; add the row. The full method lives in
[docs/dev/workflows/fix.md](docs/dev/workflows/fix.md).
| the runtime is locked -- every tool the guards invoke comes from devenv.nix, never the machine | tools/lib.sh re-exec under pinned bash + CI on the locked runtime | fec3423 |
| every relative markdown link points at a file that exists | tools/lint.sh (link resolution) | 834a727 |
| every guard's proof is rerunnable from one command | tools/selftest.sh (guard:selftest, CI selftest job) | 7768f40 |
