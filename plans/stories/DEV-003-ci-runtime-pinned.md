# DEV-003: CI's devenv is pinned, not floating

As a dev, I want CI's devenv installed from its release flake
instead of the live nixpkgs channel, so that "the runtime is
locked" is true for the installer too and an upstream channel
break never blocks every PR in the repo.

## Acceptance criteria

### AC1: a broken channel cannot block CI

Given a nixpkgs-unstable that cannot build devenv's closure (the
2026-12-25 breakage: nix 2.35 no longer compiles against the
channel's libgit2), when CI runs on any PR, then every job
installs devenv from the pinned release flake
(github:cachix/devenv/v2.4.0) and the checks run.

## Status

doing (2026-12-25) -- the pin lands with the fix commit; the proof
is PR #5's checks running green while unstable is still broken.
The done-flip and its history record are the operator's review
away.
