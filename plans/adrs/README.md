# ADRs

For anyone about to make a choice that is expensive to reverse.
When you would read this: a decision is forming that future
contributors will need to understand, or you want to know why
something is the way it is.

An ADR records a decision already made: context, decision,
consequences, alternatives. Decisions not yet made belong in
[../open-questions.md](../open-questions.md); when a question is
answered, the answer becomes an ADR and the question is deleted.

## When a choice deserves an ADR

- Two non-obvious approaches, one chosen
- A decision that will be hard to reverse
- Adopting or rejecting a technology, library, or pattern
- A convention others will follow

## The rules

- One ADR per decision, named `ADR-NNN-short-title.md`, numbered
  from 001.
- Immutable once accepted. A reversed decision gets a new ADR that
  supersedes it; the old one keeps its status line and stays.
- Short. Written at the time of the decision, by the decider.

## The template

```markdown
# ADR-NNN: <short title>

## Status

Accepted <!-- or: Proposed | Superseded by ADR-NNN | Deprecated -->

## Context

What situation prompted the decision. What options were available.

## Decision

What we decided, stated plainly.

## Consequences

What becomes easier, what becomes harder. Live with both honestly.

## Alternatives considered

What was rejected, and why -- one line each.
```
