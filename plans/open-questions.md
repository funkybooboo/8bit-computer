# Open Questions

Decisions not yet made. For anyone deciding what deserves thought
before work starts.
When you would read this: before planning work that depends on an
unmade choice, or when you have a question the repo cannot answer
yet.

The boundary: a question that has been answered becomes an ADR in
[adrs/](./adrs/) and is deleted from here. A question that is
merely recorded is not being avoided -- it is being kept findable.

Format, one section per question:

```markdown
## <the question, as a question>

- **Blocks:** <story ids or "nothing yet">
- **Context:** what a decider needs to know
- **Options:** what has been considered so far, honestly labeled
```

## Should the web build get a public host?

- **Blocks:** nothing yet
- **Context:** the web build is a static directory with no backend
  and no state; today it is served locally (`devenv tasks run
  web:serve`). The operator role is named and has a docs home
  ([docs/operator/](../docs/operator/)) and a workflow
  ([docs/dev/workflows/operate.md](../docs/dev/workflows/operate.md)),
  so hosting becomes a story the moment it is wanted.
- **Options:** stay local-only (current answer); a static host
  (any static file server); bundle the build for offline use.
