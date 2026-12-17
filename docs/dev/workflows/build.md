# Build

For anyone turning a story into a change. Human or agent.
When you would read this: a story sits at the top of the roadmap and
you are about to write code.

## The loop

1. **Branch short-lived from main.** `<type>/<short-description>`.
   Branches that live days drift; merge back fast.
2. **Write the failing test first.** One test per acceptance
   criterion, named for the behavior it proves. Red means you have a
   target. The full doctrine: [standards/testing.md](../standards/testing.md).
3. **Red, green, refactor.** Minimum code to pass; then improve the
   code while it stays green. Do not skip the refactor -- green tests
   over messy code is not done.
4. **Update the docs in the same change.** A change that changes
   behavior updates the doc that describes the behavior. Same commit,
   same PR. The docs standards: [standards/documentation.md](../standards/documentation.md).
5. **Commit small and often.** Each commit is one complete logical
   change and follows Conventional Commits -- `tools/commitlint.sh`
   rejects anything else (and requires a `Story:` footer if this repo
   names story prefixes; see `tools/commitlint.sh`).
6. **Open a small PR.** Under ~400 changed lines where you can. The
   PR states the story it serves; reviewers read the diff in one sitting.

## The pipeline is the judge

The hooks fire on every commit (secrets, the lint gate, the message
format); CI runs the same gate plus the rulebook check on every push.
**Green means shippable; red means work stops until it is fixed.**
A red build is never an inconvenience to route around -- it is the
system doing its job.

## Dependencies and updates

- Advisories are triaged the moment they are seen -- they never
  wait for a release to be looked at.
- Pins roll deliberately (`devenv update` for the runtime, the
  dependency slots for the stack) and never ahead of compatibility:
  a pin that outruns what it supports is a defect, not freshness.
- Every roll is a small, story-cited commit, and the gate runs on
  it.

## Review

The PR checklist, for the reviewer (even when the reviewer is you,
later):

- Every acceptance criterion is met and visible in the diff
- Tests prove the behavior, not the implementation
- Names say what they mean; no comment explains what code should say
- Errors are handled, not swallowed
- Docs updated with the change; no dead links
- Nothing snuck in that the story does not cover -- that is a new story

When the criteria pass, read [ship.md](./ship.md).

The project's needs trump the template: adapt this workflow, but keep
the pipeline as the judge.
