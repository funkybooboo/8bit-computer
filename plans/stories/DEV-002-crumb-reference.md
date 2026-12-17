# DEV-002: the CRUMB reference moves into the repo

As a dev, I want the CRUMB (.cru) reference living in this repo's
docs, so that editing the machine's circuits never depends on a
machine-local pi-agent skill -- the format, the geometry, and the
traps become versioned, guarded by the lint gate, and readable by
anyone cloning the repo.

## Acceptance criteria

### AC1: the guide answers what the skill answered

Given any question the pi-agent crumb skill could answer (file
format, toolID map, hole-id formula, safe edit recipe, 555 math,
the traps), when the reader opens
[docs/dev/guides/crumb.md](../../docs/dev/guides/crumb.md), then
the answer is there; the build state and the sync scripts stay in
[crumb/README.md](../../crumb/README.md), linked, not repeated.

### AC2: the skill is gone

Given the port committed, when ~/.pi/agent/skills/crumb is
checked, then it no longer exists (the operator's standing rule:
pi-agent carries no repo-specific skills).

## Status

doing (2026-12-18) -- operator-directed the same day ("move those
skills to their appropriate repos"); the port is complete in the
landing commit, the done-flip and its history record are the
operator's review away.
