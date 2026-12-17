# Operator Documentation

For whoever serves the web build to other people -- the operator
role in [plans/README.md](../../plans/README.md).
When you would read this: the web build is about to be served
somewhere beyond your own laptop.

Today the web build runs where it is served:
`devenv tasks run web:serve` on the operator's own machine -- a
static directory, no backend, no state, no secrets. Nothing here
assumes more than that.

Whether the build gets a public host is an open question
([plans/open-questions.md](../../plans/open-questions.md)); when it
is answered, this home grows the real serve story and
[the operate workflow](../dev/workflows/operate.md) is the loop it
runs in.
