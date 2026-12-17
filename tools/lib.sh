# Shared helpers for the scripts in tools/. Source this file; never
# execute it directly.
#
# Every script that sources this gets:
#   REPO_ROOT  -- absolute path to the repo, regardless of the caller's cwd
#                (safe to invoke from anywhere, including other worktrees)
#   step/note/die -- logging helpers (all output is plain ASCII)
#   the pinned runtime -- this script re-execs its caller under the
#                devenv profile's bash when another shell started it,
#                and puts the profile's tools on PATH first (v2: the
#                repo's runtime comes from the lock, never the machine)
#
# The re-exec uses a sentinel variable, not path comparison: after
# exec the running bash's $BASH differs from the profile symlink, so
# comparing paths loops; the sentinel survives the exec and stops it.

_devenv_profile_bin="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.devenv/profile/bin"

if [ -z "${_PINNED_BASH:-}" ] && [ -x "$_devenv_profile_bin/bash" ]; then
    export _PINNED_BASH=1
    exec "$_devenv_profile_bin/bash" "$0" "$@"
fi

if [ -d "$_devenv_profile_bin" ]; then
    case ":$PATH:" in
    *":$_devenv_profile_bin:"*) ;;
    *) PATH="$_devenv_profile_bin:$PATH" && export PATH ;;
    esac
fi

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$TOOLS_DIR/.." && pwd)"

# Section header.
step() {
    printf '==> %s\n' "$*"
}

# Indented detail line.
note() {
    printf '    %s\n' "$*"
}

# Fatal error: print message to stderr and exit 1.
die() {
    printf 'ERROR: %s\n' "$*" >&2
    exit 1
}

# Run a command with the repo root as cwd.
from_root() {
    (cd "$REPO_ROOT" && "$@")
}
