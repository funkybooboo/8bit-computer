# Fix

For anyone whose work just went wrong. Human or agent.
When you would read this: a bug appeared, a check failed, a review
found something, the operator corrected the work, or the same
mistake is happening again.

## The reflex

Every defect is a **class**, not an event. Fix the class, and the
instance dies with it; fix only the instance, and the class comes
back. A class counts at two occurrences -- one is an anecdote, two is
a pattern.

1. **Fix the class, not the instance.** Find every place with the same
   fault. To hunt classes you have not noticed yet, grep the log for
   fix/revert/broken commits and read what keeps recurring.
2. **Escalate to the least skippable mechanism that works.** A rule
   that was already documented and recurred proves the doc failed:
   escalate in the same change.

   Ordered from hardest to skip to easiest:

   1. **Impossible to express** -- moves, renames, deletions; the
      structure teaches, and copying the nearest example copies the
      right thing
   2. **Can't be written** -- types, invariants, schemas parsed at
      the boundary, exhaustive matching
   3. **Fires without being asked** -- linters, static analysis,
      invariant guards
   4. **Fails a rerunnable command** -- tests, property tests,
      fuzzing
   5. **Can't be bypassed locally** -- CI and hooks running the same
      commands you ran
   6. **Nothing fails when skipped** -- prose, docs, comments.
      Judgment calls only, and always last.

   Drop a mechanism only when it is shown to fail.
3. **Prove it fires.** Run the new check against the real historical
   defect and watch it fail. A check nobody watched fire is a guess.
4. **Record the row.** `tools/rulebook.sh add "rule" "enforcer" "proof
   sha"` -- the rule, the mechanism that now enforces it, the commit
   where it was proven. The contract and the table live in
   [RULEBOOK.md](../../../RULEBOOK.md).

## Exemptions

A rule that must be temporarily broken carries an exemption in the
rulebook's enforcer cell: the reason, an expiry date, and the
approval. `tools/rulebook.sh check` fails on expired exemptions, so
an exemption is a countdown, not a pardon. `--no-verify` on a hook
is an exemption that must be recorded, not a convenience.

## After the fix

Run the repo's checks and fix every failure before moving on. Do not
advance on a red check. Do not report success from a check you did not
watch pass.

The project's needs trump the template: adapt this workflow, but keep
the class-not-instance reflex.
