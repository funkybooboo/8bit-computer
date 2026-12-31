#!/usr/bin/env bash
#
# pull-from-crumb.sh
# Copy CRUMB saves (.cru) plus arduino/ and roms/ (sketches, ROM hex) from the Steam/Proton prefix into this repo.
#
# Usage:
#   ./pull-from-crumb.sh            list the pending changes, then ask y/N
#   ./pull-from-crumb.sh --dry-run  list the pending changes, change nothing
#   ./pull-from-crumb.sh --delete   mirror exactly (remove repo files no longer in game)
#   ./pull-from-crumb.sh --yes      do not ask, just copy (-y)
#
# The prompt defaults to no: only a literal y or Y proceeds. The
# opposite direction (repo -> game) is push-to-crumb.sh.
#
set -euo pipefail

STEAM_APPID="2198800"

# Where CRUMB writes, inside the Proton prefix
PREFIX="${CRUMB_PREFIX:-$HOME/.local/share/Steam/steamapps/compatdata/$STEAM_APPID/pfx}"
SAVE_DIR="$PREFIX/drive_c/users/steamuser/Documents"

# Where the copies land
DEST="${CRUMB_REPO:-/home/nate/Projects/8bit-computer/crumb}"

DRY_RUN=0
DELETE=0
YES=0

for arg in "$@"; do
    case "$arg" in
    --dry-run | -n) DRY_RUN=1 ;;
    --delete) DELETE=1 ;;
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
if [[ ! -d "$SAVE_DIR" ]]; then
    echo "error: CRUMB save dir not found:" >&2
    echo "       $SAVE_DIR" >&2
    echo "Is CRUMB installed and has it been launched at least once?" >&2
    exit 1
fi

if pgrep -f 'CRUMB\.exe' >/dev/null 2>&1; then
    echo "warning: CRUMB looks like it is running - a circuit may be half-saved."
    echo "         close the game for a clean copy."
    echo
fi

mkdir -p "$DEST"

# *.cru anywhere in Documents, plus everything in the game's arduino/
# (Arduino sketches) and roms/ (ROM hex) subdirs.
RSYNC_OPTS=(-a --prune-empty-dirs
    --include='*/'
    --include='*.cru'
    --include='arduino/***'
    --include='roms/***'
    --exclude='*')
[[ $DRY_RUN -eq 1 ]] && RSYNC_OPTS+=(-v --dry-run)
[[ $DELETE -eq 1 ]] && RSYNC_OPTS+=(--delete)

echo "pulling:  $SAVE_DIR"
echo "       -> $DEST"
echo

# ---- copy --------------------------------------------------------------------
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
    listing=$(rsync "${RSYNC_OPTS[@]}" -i --dry-run "$SAVE_DIR/" "$DEST/") || {
        echo "error: rsync failed while listing changes." >&2
        exit 1
    }
    deleted=() created=() updated=()
    while IFS= read -r line; do
        [[ -z "$line" ]] && continue
        code=${line%% *}
        name=${line#* }
        case "$code" in
        "*deleting") deleted+=("$name") ;;
        ">f"*)
            if [[ "$code" == *"+++++++++"* ]]; then
                created+=("$name")
            else
                updated+=("$name")
            fi
            ;;
        esac
    done <<< "$listing"

    if (( ${#deleted[@]} + ${#created[@]} + ${#updated[@]} == 0 )); then
        echo "nothing to pull - the repo is up to date."
        exit 0
    fi
    if (( ${#deleted[@]} )); then
        echo "delete (repo files no longer in the game):"
        printf '  %s\n' "${deleted[@]}"
        echo
    fi
    if (( ${#created[@]} )); then
        echo "create:"
        printf '  %s\n' "${created[@]}"
        echo
    fi
    if (( ${#updated[@]} )); then
        echo "update:"
        printf '  %s\n' "${updated[@]}"
        echo
    fi

    if [[ $DRY_RUN -eq 1 ]]; then
        exit 0
    fi
    ask_to_proceed "pull these into the repo?"

    rsync "${RSYNC_OPTS[@]}" "$SAVE_DIR/" "$DEST/"
else
    echo "note: rsync not found, falling back to find+cp (flattens subfolders)"
    if [[ $DRY_RUN -eq 1 ]]; then
        exit 0
    fi
    ask_to_proceed "copy .cru / arduino / roms files without a change list?"
    find "$SAVE_DIR" -type f -iname '*.cru' -exec cp -v -- {} "$DEST/" \;
    for d in arduino roms; do
        [[ -d "$SAVE_DIR/$d" ]] || continue
        mkdir -p "$DEST/$d"
        cp -av "$SAVE_DIR/$d/." "$DEST/$d/"
    done
fi

# ---- summary -----------------------------------------------------------------
echo
if [[ $DRY_RUN -eq 0 ]]; then
    count=$(find "$DEST" -type f -iname '*.cru' | wc -l)
    echo "circuits now in $DEST: $count"
    find "$DEST" -type f -iname '*.cru' -printf '  %P\n'
    for d in arduino roms; do
        [[ -d "$DEST/$d" ]] || continue
        n=$(find "$DEST/$d" -type f | wc -l)
        [[ $n -gt 0 ]] || continue
        echo "$d files now in $DEST/$d: $n"
        find "$DEST/$d" -type f -printf '  %P\n'
    done
fi
