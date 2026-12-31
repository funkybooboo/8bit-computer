{
  pkgs,
  lib,
  config,
  inputs,
  ...
}:

# The repo's runtime, hash-locked: every tool its tasks and guards
# invoke comes from the flake, never from the machine -- bash, git,
# the GNU text utilities, python (the compiler, the assembler, the
# ROM generator, the verify harness), node (the headless runner and
# the display test), gitleaks. Editors and human-shell conveniences
# stay system concerns: the Digital simulator is a Java GUI run
# through digital/gui, and the CRUMB scripts move files into a
# Steam install -- neither belongs in a lock the repo runs.
#
# This file is the task REGISTRY (the old mise.toml's role). The
# no-argument workflows are tasks; the argument-taking operations
# (compile one program, run one image, the assembler direct, the
# EEPROM tool, the netlists, the headless Digital run) have no task
# -- run their script directly, they find the repo root themselves
# and docs/tools.md documents every one.
#
# Task names are namespace:name (devenv requires it).
{
  # https://devenv.sh/packages/
  packages = [
    # the guards' interpreter -- pinned, not inherited: the scripts
    # lean on bash-era features (mapfile, case patterns, string
    # ops), and tools/lib.sh re-execs under it when a caller's
    # shell started them elsewhere
    pkgs.bashInteractive
    # the lint gate's own utilities
    pkgs.coreutils
    pkgs.gnugrep
    pkgs.gnused
    pkgs.gawk
    pkgs.git
    # the machine's own toolchain: the .hl compiler, the assembler,
    # the ROM generator, the gallery builder and the verify harness
    pkgs.python3
    # the headless runner (web/js/run.mjs) and the display test
    pkgs.nodejs
    # the secrets guard
    pkgs.gitleaks
  ];

  # https://devenv.sh/tasks/
  tasks = {
    # -- web: the browser build ------------------------------------------
    "web:serve" = {
      description = "Serve the repo root and open web/ in the browser - the emulator, no build step; the machine powers on empty, programs go in through the panel switches";
      exec = ''
        cd "$DEVENV_ROOT"
        python3 -m http.server &
        server=$!
        sleep 1
        xdg-open http://localhost:8000/web/ || true
        wait $server
      '';
    };
    "web:display-check" = {
      description = "Check the display ROM decode against known digit patterns - proof the web build reads output-display.hex exactly as the hardware does";
      exec = "cd \"$DEVENV_ROOT\" && node web/test/test_display.mjs";
    };

    # -- gallery: the program gallery ------------------------------------
    "gallery:build" = {
      description = "Compile every .hl to its .asm, .lst (the dipswitch entry table) and .bin beside the source - for inspection, hand entry and the headless runner (gitignored artifacts)";
      exec = "cd \"$DEVENV_ROOT\" && python3 programs/build.py";
    };
    "gallery:verify" = {
      description = "Run every gallery program on the web build and check it against the frozen expectations - the repo's definition of correct (docs/tools.md, 'Running programs')";
      exec = "cd \"$DEVENV_ROOT\" && python3 programs/verify.py";
    };

    # -- test: the full check (CI's Test job runs this) -------------------
    "test:all" = {
      description = "Everything at once: verify + display + check-roms";
      exec = ''
        cd "$DEVENV_ROOT"
        python3 programs/verify.py
        node web/test/test_display.mjs
        python3 tools/genroms.py --check
      '';
    };

    # -- rom: the control-ROM images --------------------------------------
    "rom:check" = {
      description = "Verify the images archived in roms/ are exactly the generator's tables - catches drift between roms/ and tools/genroms.py";
      exec = "cd \"$DEVENV_ROOT\" && python3 tools/genroms.py --check";
    };
    "rom:generate" = {
      description = "Rewrite the images in roms/ from MICROSTEPS in tools/genroms.py - run after editing the microcode, then rom to inject them into Computer.dig";
      exec = "cd \"$DEVENV_ROOT\" && python3 tools/genroms.py --generate";
    };
    "rom:table" = {
      description = "Print the instruction/microstep table - the machine's definition in code, and the source of truth for what every instruction does";
      exec = "cd \"$DEVENV_ROOT\" && python3 tools/genroms.py";
    };

    # -- crumb: the CRUMB build ------------------------------------------
    "crumb:pull" = {
      description = "Copy the .cru files (plus arduino/ and roms/) from the CRUMB install into the repo - the safe direction; lists pending changes and asks y/N before writing (--yes skips, --dry-run only lists)";
      exec = "cd \"$DEVENV_ROOT\" && bash crumb/pull-from-crumb.sh";
    };
    "crumb:push" = {
      description = "Push the repo's .cru files (plus arduino/ and roms/) into CRUMB, overwriting the game's copies - refuses while the game is open, lists pending changes and asks y/N before writing (--yes skips, --dry-run only lists)";
      exec = "cd \"$DEVENV_ROOT\" && bash crumb/push-to-crumb.sh";
    };

    # -- guard: the repo's own gates --------------------------------------
    "guard:lint" = {
      exec = "cd \"$DEVENV_ROOT\" && bash tools/lint.sh";
    };
    "guard:rulebook-check" = {
      exec = "cd \"$DEVENV_ROOT\" && bash tools/rulebook.sh check";
    };
    "guard:rulebook" = {
      exec = "cd \"$DEVENV_ROOT\" && bash tools/rulebook.sh";
    };
    "guard:selftest" = {
      exec = "cd \"$DEVENV_ROOT\" && bash tools/selftest.sh";
    };

    # -- secrets ----------------------------------------------------------
    "secrets:scan" = {
      exec = "cd \"$DEVENV_ROOT\" && gitleaks detect --no-banner --redact -v";
    };
    "secrets:scan-staged" = {
      exec = "cd \"$DEVENV_ROOT\" && gitleaks protect --staged --no-banner --redact -v";
    };
  };

  # Entering the shell is the one-time setup: it builds the locked
  # environment and wires the git hooks (the repo carries its own
  # .githooks, so devenv's hook module stays off).
  enterShell = ''
    git config core.hooksPath .githooks
  '';
}
