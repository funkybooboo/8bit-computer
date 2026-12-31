#!/usr/bin/env bash
#
# push-to-crumb.sh
# Push CRUMB saves (.cru) plus arduino/ and roms/ (sketches, ROM hex) from this repo into the game.
# Overwrites the game's copies - refuses to run while CRUMB is open.
#
# Usage:
#   ./push-to-crumb.sh            list the pending changes, then ask y/N
#   ./push-to-crumb.sh --dry-run  list the pending changes only
#   ./push-to-crumb.sh --yes      do not ask, just copy (-y)
#
# The prompt defaults to no: only a literal y or Y proceeds. Pushing
# overwrites the game's copies - close CRUMB first either way.
#
set -euo pipefail

STEAM_APPID="2198800"

# Where CRUMB writes, inside the Proton prefix
PREFIX="${CRUMB_PREFIX:-$HOME/.local/share/Steam/steamapps/compatdata/$STEAM_APPID/pfx}"
SAVE_DIR="$PREFIX/drive_c/users/steamuser/Documents"

# Where the repo copies live
SRC="${CRUMB_REPO:-/home/nate/Projects/8bit-computer/crumb}"

DRY_RUN=0
YES=0

for arg in "$@"; do
    case "$arg" in
    --dry-run | -n) DRY_RUN=1 ;;
    --yes | -y) YES=1 ;;
    -h | --help)
        grep '^#' "$0" | sed 's/^# \{0,1\}//' | sed -n '2,13p'
        exit 0
        ;;
    *)
        echo "unknown option: $arg" >&2
        exit 2
        ;;
    esac
done

# ---- sanity checks -----------------------------------------------------------
# Pushing while the game is up would clobber a live save (and the game may
# rewrite the file on exit anyway), so make this a hard error, not a warning.
if pgrep -f 'CRUMB\.exe' >/dev/null 2>&1; then
    echo "error: CRUMB is running - a push now would clobber the game's live save." >&2
    echo "       Close CRUMB completely, then re-run." >&2
    exit 1
fi

if [[ ! -d "$SAVE_DIR" ]]; then
    echo "error: CRUMB save dir not found:" >&2
    echo "       $SAVE_DIR" >&2
    echo "Is CRUMB installed and has it been launched at least once?" >&2
    exit 1
fi

if ! compgen -G "$SRC/*.cru" >/dev/null \
   && ! compgen -G "$SRC/arduino/*" >/dev/null \
   && ! compgen -G "$SRC/roms/*" >/dev/null; then
    echo "error: nothing to push - no .cru in $SRC and no arduino/ or roms/ files." >&2
    exit 1
fi

# ---- copy --------------------------------------------------------------------
echo "pushing:  $SRC"
echo "       -> $SAVE_DIR"
echo

# *.cru from the repo root, plus everything in arduino/ and roms/.
RSYNC_OPTS=(-a --prune-empty-dirs
    --include='*/'
    --include='*.cru'
    --include='arduino/***'
    --include='roms/***'
    --exclude='*')
[[ $DRY_RUN -eq 1 ]] && RSYNC_OPTS+=(-v --dry-run)

# No --delete here on purpose: never remove circuits that exist only in the game.

ask_to_proceed() {
    # $1 = what the prompt says it will do
    if [[ $YES -eq 1 ]]; then
        return 0
    fi
    local reply=""
    read -r -p "$1 [y/N] " reply || reply=""
    if [[ "$reply" != "y" && "$reply" != "Y" ]]; then
        echo "aborted - nothing was changed."
        exit 1
    fi
}

if command -v rsync >/dev/null 2>&1; then
    listing=$(rsync "${RSYNC_OPTS[@]}" -i --dry-run "$SRC/" "$SAVE_DIR/") || {
        echo "error: rsync failed while listing changes." >&2
        exit 1
    }
    created=() updated=()
    while IFS= read -r line; do
        [[ -z "$line" ]] && continue
        code=${line%% *}
        name=${line#* }
        case "$code" in
        ">f"*)
            if [[ "$code" == *"+++++++++"* ]]; then
                created+=("$name")
            else
                updated+=("$name")
            fi
            ;;
        esac
    done <<< "$listing"

    if (( ${#created[@]} + ${#updated[@]} == 0 )); then
        echo "nothing to push - the game's copies are up to date."
        exit 0
    fi
    if (( ${#created[@]} )); then
        echo "create (new in the game's folders):"
        printf '  %s\n' "${created[@]}"
        echo
    fi
    if (( ${#updated[@]} )); then
        echo "overwrite (the game's copies of these):"
        printf '  %s\n' "${updated[@]}"
        echo
    fi

    if [[ $DRY_RUN -eq 1 ]]; then
        exit 0
    fi
    ask_to_proceed "push these into the game?"

    rsync "${RSYNC_OPTS[@]}" "$SRC/" "$SAVE_DIR/"
else
    echo "note: rsync not found, falling back to find+cp (flattens subfolders)"
    if [[ $DRY_RUN -eq 1 ]]; then
        exit 0
    fi
    ask_to_proceed "overwrite the game's .cru / arduino / roms files without a change list?"
    find "$SRC" -type f -iname '*.cru' -exec cp -v -- {} "$SAVE_DIR/" \;
    for d in arduino roms; do
        [[ -d "$SRC/$d" ]] || continue
        mkdir -p "$SAVE_DIR/$d"
        cp -av "$SRC/$d/." "$SAVE_DIR/$d/"
    done
fi

echo
echo "done. Launch CRUMB and open the circuit to verify."
