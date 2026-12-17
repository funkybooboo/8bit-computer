# Developer Guides

For the developer about to work inside a specific part of this
codebase. When you would read this: you are about to change a
feature, module, or subsystem whose moving parts are not obvious
from the code alone.

This home is mocked out from the template and grows only when a real
guide exists. A guide explains one part: the moving pieces, the
invariants that must hold, the traps that have bitten before, and
where the tests for it live. One guide per part, named for the part
(`short-name.md`, no numbering -- numbers belong to ADRs and
stories).

What a guide is not:

- A restatement of what the code says -- the code is the authority; a
  guide carries what the code cannot (the why, the traps).
- A second home for a decision -- a settled decision is an ADR
  ([../../../plans/adrs/](../../../plans/adrs/README.md)); a guide
  links it.
- A substitute for the standards ([../standards/](../standards/)) --
  those hold for every guide written here.

A guide also carries its part's traps: the gotchas that have bitten,
each with its condition, its fix, and where the fix lives. A trap
that can be mechanized is not re-documented here -- it graduates to
the rulebook ([fix.md](../workflows/fix.md)).

Guides update with the code they describe, in the same change
([documentation.md](../standards/documentation.md)).
