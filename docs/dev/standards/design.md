# Design Standards

For anyone modeling a domain or drawing a boundary.
When you would read this: before building a module, an API, or a data
model -- the decisions that are expensive to reverse.

The rule the whole repo opens with: **if you want to go fast, go deep
first**. Get the data shape and the model right before the logic;
the deep pass is the fast pass.

## Core and infrastructure

The most valuable architectural decision is the line between:

- **Core logic** -- the rules, decisions, and transformations that
  make the software worth having. Pure, testable, ignorant of the
  outside world.
- **Infrastructure** -- files, networks, databases, terminals,
  hardware, external services. Swappable without touching core.

Keep core ignorant of infrastructure. When core needs the outside
world, it declares a **port** (an interface describing the
capability), and infrastructure provides **adapters** that satisfy
it:

| Port | Production adapter | Test adapter |
|---|---|---|
| Storage | database | in-memory map |
| Clock | system time | fixed |
| Notifier | email / SMS | recording |

This is ports-and-adapters / hexagonal / clean architecture -- the
name does not matter, the boundary does.

## Patterns that earn their keep

Use a pattern when it solves a problem you actually have, not before.
Each one adds complexity; make it pay.

- **Adapter** -- core logic needs an outside world without depending
  on a specific one.
- **Repository** -- a collection-like interface over your data; the
  boundary between domain and storage. Business logic asks the
  repository; SQL and file paths never leak past it.
- **Dependency injection** -- pass collaborators in; wire everything
  in one composition root. Not optional: it is the foundation of
  testable code. The code-side rule: [code.md](./code.md).
- **Result type** -- a value that is either success or failure, when
  exceptions hide failure from the caller (see errors-as-values in
  [code.md](./code.md)).

## What to avoid

- **God objects** -- one module that knows and does everything
- **Hidden dependencies** -- globals and singletons grabbed in place
  of injection
- **Infrastructure in core** -- a database driver imported inside a
  business rule
- **Premature abstraction** -- an interface with exactly one
  implementation forever
- **Inheritance for reuse** -- prefer composition; inheritance
  couples you to a parent's internals

## Recording the decision

A boundary, a pattern adoption, or a technology choice that is hard
to reverse gets an ADR in [plans/adrs/](../../../plans/adrs/) --
decided things are recorded, not remembered. The intake rules live
there.
