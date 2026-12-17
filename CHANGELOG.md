# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Changelogs are for humans: curated, notable changes only -- the
dated records in [plans/history/](./plans/history/) hold the detail,
and entries here link there when a reader would want it.

The template ships this file as a seed, not as its own record: a
repo created from here starts with an empty Unreleased section and
fills it as its stories ship. (This template's own versions are its
git tags and its GitHub releases, which is where adopting agents
diff from.)

---

## [Unreleased]

### Changed
- the repo's shape matches the house template (v2.1.1): devenv
  replaces mise as the locked toolchain, commit messages follow
  Conventional Commits with a story footer (USER/DEV/OPS), the
  guards (lint gate, rulebook, secrets, selftest) run on every
  commit and push, and the docs grow role homes -- user, dev,
  operator. The history record:
  [2026-12-17-DEV-001](./plans/history/2026-12-17-DEV-001.md).

<!-- Entries land here as stories ship. One block per version:

## [1.0.0] - YYYY-MM-DD

### Added
- what a user gains, in their words, linking the history record

### Changed
- what changes for existing users

### Fixed
- what stopped hurting

-->
