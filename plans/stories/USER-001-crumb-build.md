# USER-001: a program runs on the 8-bit computer in CRUMB

As a user, I want to run programs on the 8-bit computer in CRUMB -
my own build, module by module, against Mike Bushell's reference
build - so that the dress rehearsal before the real breadboards
proves the machine.

## Acceptance criteria

### AC1: the clock module is finished

Given the clock module in progress in
[Computer.cru](../../crumb/Computer.cru), when the module is
completed in CRUMB, then the pot-tunable 555 astable and the
debounced manual pulse both drive the clock rail as designed.

### AC2: a program runs on the reference build

Given Mike Bushell's reference computer
([Computer-Mike-Bushell.cru](../../crumb/Computer-Mike-Bushell.cru))
with its ROMs programmed, when it runs in CRUMB, then a program
executes on it.

### AC3: a program runs on my own build

Given Computer.cru with every module built, when the computer runs
in CRUMB, then a program executes on it end to end.

## Status

doing (2026-12-25) -- the clock (AC1) and the reference-build
program run (AC2) landed with the two commits that cite this
story; the rest of the build serves AC3.
