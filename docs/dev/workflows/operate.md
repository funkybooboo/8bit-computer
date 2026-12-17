# Operate

For anyone who keeps the thing this repo builds running in the
world -- the operator of the hosted web build, the role named in
[plans/README.md](../../../plans/README.md).
When you would read this: before serving the web build beyond your
own laptop, during an incident, or when the running thing drifted
from what the repo declares.

Today the web build runs where it is served: `devenv tasks run
web:serve` on the operator's own machine, a static directory with
no backend and no state. A public host would change the deploy
story; whether one exists is an open question
([plans/open-questions.md](../../../plans/open-questions.md)). The
principle below holds either way.

The principle is the same one the rest of the repo runs on: the repo
is the source of truth. Hand edits on the running thing do not
survive; change the repo, then converge the running thing to it.

## Deploy

- Deployment is a repeatable, reviewed action from the repo -- not a
  sequence of remembered console steps.
- The runtime is declared and locked, like everything the repo runs:
  what the service needs is pinned, so the deploy is the same today
  and on a fresh machine.
- Two commands, never confused: **verify** is the read-only drift
  check anyone can run any time; **converge** is the mutating apply.
  Verify runs before and after every converge. One heavy operation
  per window.

## State

- State that cannot be regenerated has a backup declared in the
  repo: what is backed up, where it lands, how a restore is proven.
- Extract before wipe -- never destroy the only copy of something
  on the way to replacing it. The backup keeps running through the
  work.

## Monitor

- Alert on symptoms the role feels, not internal causes: end-to-end
  checks of what the user experiences.
- Every alert is actionable; an alert nobody acts on is noise and
  gets deleted.
- The dashboards and checks live with the repo's declarations, so
  drift is visible in one place.

## Incident

- Stabilize first: restore service, then diagnose.
- The incident gets a dated record in [plans/history/](../../../plans/history/)
  like any shipped story: what was felt, what was found, what fixed
  it.
- Then the reflex: the defect is a class -- fix the class, prove the
  check fires, record the rulebook row ([fix.md](./fix.md)). A
  postmortem that ends without a new guard is a eulogy.

The project's needs trump the template: adapt this workflow, but keep
the repo the source of truth.
