# Specs

For anyone about to turn an idea into work, or wondering how a
story got its shape.
When you would read this: a story is forming and the reasoning
will not fit in the story file, or you want to know how a shipped
story came to look the way it does.

A spec record is the reasoning behind a story: the research, the
review of what exists, the shape of a solution before it becomes
work. It is written before the build, by whoever does the thinking.
It is not a decision record -- a settled decision is an ADR
([../adrs/](../adrs/README.md)), and a question not yet answered
lives in [../open-questions.md](../open-questions.md).

## What lands here

- The research that informs a story (surveys, comparisons, the
  state of what already exists)
- The shape of a solution: the model, the moving parts, the
  constraints a story will not restate
- A review of an existing system when the story responds to what
  the review found

## The rules

- One spec per topic, named `short-title.md` -- plain words, no
  numbering (numbers belong to ADRs and stories).
- Written for the reader building the story: what is true, what
  was considered, what the shape is.
- Not a decision record. When a spec's open point settles into a
  standing decision, that point graduates to an ADR and the spec
  links it.
- Dead ideas are removed completely, spec included; a superseded
  spec is deleted, not annotated -- the ADR it produced carries
  the record forward.
