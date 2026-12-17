# ADR-001: the license is AGPL-3.0

## Status

Accepted

## Context

The repo had no license. The house template ships AGPL-3.0 and the
homelab chose the same after its own decision; the operator
directed this repo to match the template as much as possible.

## Decision

License this repo AGPL-3.0, as the template ships.

## Consequences

The repo is unambiguous about sharing: derivatives that serve
users over a network share their source. Ben Eater's circuit design
remains his published work and is credited as such in the README;
this license covers this repo's own code and prose.

## Alternatives considered

No license -- leaves every reader guessing; rejected. MIT --
permissive and common, but off-house; rejected for template parity.
