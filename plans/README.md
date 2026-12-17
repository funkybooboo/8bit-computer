# Plans

The planning layer: how work is proposed, prioritized, and recorded.
For anyone proposing work or wondering where a piece of planning
lives.
When you would read this: before proposing work, or when you cannot
remember which file holds which kind of truth.

| Path | What it holds |
|---|---|
| [roadmap.md](./roadmap.md) | the queue: the work, in order. The list is the plan. |
| [stories/](./stories/) | one file per story; the format and lifecycle are in [stories/README.md](./stories/README.md) |
| [specs/](./specs/) | the reasoning behind stories: research, reviews, the shape of a solution |
| [adrs/](./adrs/) | ADRs: decisions already made, one numbered record each |
| [open-questions.md](./open-questions.md) | decisions not yet made |
| [history/](./history/) | one dated record per shipped story |

## Roles pick prefixes

Work serves roles; the roles are named here. This repo's roles,
with their story prefixes and docs homes:

- **user** -- the people who run the machine, in whichever build
  they choose: the web build in a browser, the Digital simulator,
  CRUMB, or real breadboards from the schematics.
  Stories: `USER-nn`; docs home: [../docs/user/](../docs/user/)
- **dev** -- the people who change this repo, human and agent
  alike: the .hl compiler, the assembler, the ROM generator, the
  web emulator, the verification harness, the guards.
  Stories: `DEV-nn`; docs home: [../docs/dev/](../docs/dev/)
- **operator** -- whoever serves the web build to other people,
  beyond their own laptop. Today nothing is hosted (local serve
  only); the role is named so its work has a prefix when it
  starts.
  Stories: `OPS-nn`; docs home:
  [../docs/operator/](../docs/operator/)

A repo discovers more roles as it grows -- a hardware builder
  working from the KiCad project is a user role waiting to be
  named. Adding one is three moves:

1. Name the role and its prefix here.
2. Set the prefix in `tools/commitlint.sh` (`STORY_PREFIXES`).
3. Create its docs home under `docs/`, like the user home.

Every role answers to the admission rule in
[the plan workflow](../docs/dev/workflows/plan.md): work that cannot
name its role is an open question, not a story.

## The workflow

1. Work is proposed as a story file ([the format](./stories/README.md)).
2. The roadmap queues it; the list is the plan -- edit the order
   whenever the order should change.
3. Every commit cites its story in a `Story: <PREFIX>-NNN` footer
   (enforced by `tools/commitlint.sh` once prefixes are set).
4. When a story ships, its status flips to done and its dated record
   lands in [history/](./history/). The story file stays: shipped
   stories are records.

A dead idea is removed completely: the story file, the roadmap line,
any spec records. Git history is the archive. The repo records no
dead ideas.
