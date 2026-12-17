# Ship

For anyone whose story just passed its acceptance criteria.
When you would read this: the work is done and it is time to make that
a fact, not a feeling.

## The ritual

1. **Flip the story's status to done.** The story file stays in
   [plans/stories/](../../../plans/stories/) -- shipped stories are
   records, and the file is the record.
2. **Write the history record.** One dated file in
   [plans/history/](../../../plans/history/):
   `YYYY-MM-DD-<story-id>.md`. What shipped, what it changed for the
   role it serves, anything learned that a future reader needs.
3. **Add the changelog entry.** `CHANGELOG.md`, under the version the
   change ships in. Changelogs are for humans: curated, notable
   changes only -- not a git log dump. Entries link to the dated
   history record when a reader would want the detail.
4. **Tag and release** (a stack slot): semantic versioning -- MAJOR
   for incompatible changes, MINOR for new backward-compatible
   functionality, PATCH for fixes. Repos that do not release on a
   cadence still tag their milestones; a tag is the diffing anchor
   everyone downstream relies on.

## After shipping

The roadmap's next story is already queued.
If what you just shipped taught the repo something -- a defect
class, a rule that proved itself, a guard that should exist -- that
lands in [fix.md](./fix.md) and [RULEBOOK.md](../../../RULEBOOK.md)
before the next story starts.

The project's needs trump the template: adapt this workflow, but keep
the shipped record honest.
