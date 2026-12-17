# Testing Standards

For anyone writing a test. Human or agent.
When you would read this: you are about to write a test, or a test
you did not expect to fail just failed.

Tests are not a checkbox. They are living documentation of behavior,
the safety net that makes change possible, and the first proof that
something works. Hard-to-test code is usually poorly designed code.

## Behavior, not implementation

Test what a thing does, not how it does it. Tests coupled to internal
structure break during refactoring -- exactly when they are needed
most.

```
# Bad -- tests that a specific method was called
assert mock.save_call_count == 1

# Good -- tests the observable result
assert repo.find_by_id(data.id) == data
```

## No mocks

Mocks test wiring, not behavior, and they couple tests to
implementation. Instead:

- **In-memory implementations** for storage, queues, caches
- **Test adapters** for external services (recording, replaying,
  no-op)
- **Real services in containers** for integration tests
- **Controlled implementations** for time and randomness

The only acceptable double is for a service you do not control, and
even then write a test adapter, not a mock.

## Test first

Write the failing test before the code. Red proves you have a
target; green proves you hit it. Tests written after the fact tend to
describe what the code does; tests written first define what it
should do. The loop lives in
[workflows/build.md](../workflows/build.md).

## Deterministic

A flaky test is a defect: same result every time, any order, any
machine.

- No shared mutable state between tests
- No reliance on execution order
- No current time, no unseeded randomness -- control them
- No external services in unit tests

## Structure and naming

Arrange -- act -- assert, visibly. And test names describe behavior:
a failing test's name should tell you what broke without reading the
body. `test_created_user_is_retrievable_by_email`, not `test_save`.

## The pyramid

- **Unit (most):** pure logic, no I/O, runs in seconds
- **Integration (some):** real components together, real storage,
  under a minute
- **End-to-end (few):** full workflows through the real interface;
  every acceptance criterion maps to at least one

Every criterion in a story is covered by at least one test -- that is
the link between the story and the suite.

## Coverage

A tool, not a goal. Critical logic and every error path covered;
100% with bad tests is worse than 80% with good ones.
