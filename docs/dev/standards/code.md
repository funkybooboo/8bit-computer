# Code Standards

For anyone writing or reviewing code. Human or agent.
When you would read this: you are about to write code, or you are
reading code and something feels off.

The doctrine in one line: **if you want to go fast, go deep first** --
get the data shape, the types, and the model right before the logic.
The deep pass is the fast one.

## Correctness first

- **Make illegal states unrepresentable.** A `Status` enum with the
  three real states beats a `bool` pair where `(true, true)` is
  nonsense. If a wrong value cannot be constructed, no code has to
  check for it.
- **Parse, don't validate.** At the boundary, turn untrusted input
  into trusted types once; downstream code receives values that are
  already correct, not values it must re-check.
- **Errors as values.** Make failure visible in the signature. If a
  function can fail, the caller should see that where the call
  happens. Never silently swallow an error; log it, wrap it, or
  propagate it.
- **Exhaustive matching.** When every case must be handled, prefer
  constructs that fail to compile when a new case appears. In Rust
  that is `match` without a wildcard; find your language's equivalent.
- **No quick fixes.** A quick fix is a slow bug. If the correct fix
  is too big for this change, split the work -- but never leave the
  wrong shape behind.

## Readability

Code is read far more often than it is written. Write for the next
reader -- usually you, six months from now.

- **Explicit over implicit** -- intent shows through names, types, and
  structure
- **Readable over clever** -- obvious beats elegant-but-needs-study
- **Consistent** -- follow the patterns already here before adding
  new ones
- **Functions do one thing** -- if you need "and" to describe it,
  split it
- **Dependencies passed in, not grabbed** -- a hidden dependency is
  a hidden bug

## Naming

The strongest readability tool. Spend the time.

- Functions are verbs: `calculate_total`, `is_authenticated`
- Variables describe the value, not the type: `user_count`, not `n`
- Booleans read as questions: `is_active`, `has_permission`
- Constants name the meaning: `MAX_RETRY_ATTEMPTS`, not `THREE`
- Full words, universally-known abbreviations only: `error_handler`,
  not `err_hndlr`
- Domain types over primitives: `UserId` beats a bare `string`

## Comments

- **Comment why, not what.** The code shows what; the comment carries
  the reason a future reader cannot reconstruct.
- **Do comment:** non-obvious decisions, external workarounds,
  invisible business rules.
- **Don't comment:** what names already say, or code that should be
  refactored instead of explained.

## Boundaries

Validate inputs at the edge and fail fast; invalid data never travels
deep. Separate core logic from infrastructure so the rules that make
the software valuable never depend on the details of how it talks to
the world. The modeling side of this: [design.md](./design.md).

## Enforcement

Style is a formatter's job -- configure one for your stack and never
debate whitespace. Every enforced code rule in this repo is a row in
[RULEBOOK.md](../../../RULEBOOK.md); if a standard has no enforcer,
fixing that is the first fix. The general method:
[workflows/fix.md](../workflows/fix.md).
