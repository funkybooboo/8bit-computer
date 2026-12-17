# Stories

For anyone proposing, reading, or shipping a piece of work.
When you would read this: you are about to propose work, or you want
to know what a story should look like.

A story is one file here, named `<PREFIX>-NNN-short-title.md`. The
prefix names the role the story serves; the roles and their prefixes
are declared in [../README.md](../README.md).

## The template

```markdown
# <PREFIX>-NNN: short title

As a <role>, I want <capability>, so that <benefit>.

## Acceptance criteria

### AC1: <name>

Given <a state>, when <an action>, then <an outcome>.

## Status

planned
```

## What makes a story healthy

- **Vertical.** The role can see the result. "Build the API" is not a
  story; "as a user, I can fetch my data over the API" is.
- **Checkable.** Every criterion is a given/when/then scenario, so
  done is a fact, not a feeling.
- **Small and independent.** A few focused sessions; no story waits
  on another. Split by finding the smaller user-visible slice, never
  by architectural layer.
- **Honest.** The story captures the need; the solution is
  negotiable until the build starts.

## The lifecycle

1. **planned** -- proposed, queued on the
   [roadmap](../roadmap.md).
2. **doing** -- being built ([the build workflow](../../docs/dev/workflows/build.md)).
3. **done** -- acceptance criteria met; the story file stays here as
   the record, and its beat lands in [../history/](../history/)
   ([the ship workflow](../../docs/dev/workflows/ship.md)).

Every commit cites the story it serves in a `Story: <PREFIX>-NNN`
footer once prefixes are set in `tools/commitlint.sh`.

A dead idea is removed completely -- the rule lives in
[../README.md](../README.md).
