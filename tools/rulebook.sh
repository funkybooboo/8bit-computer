#!/usr/bin/env bash
# Rule->enforcer rulebook: add, list, and check.
#
# The rulebook is a markdown table in RULEBOOK.md at the repo root:
#
#   | rule | enforcer | proof |
#   |---|---|---|
#   | no raw SQL string concatenation | parameterized-query lint | abc1234 |
#
# The contract (stated once in RULEBOOK.md itself):
#   - a rule with no enforcer is a bug in the rulebook
#   - an enforcer never watched fire on a real defect is a guess
#
# check exits 1 on a missing file, an empty table, a data row missing
# any cell, or an exemption whose expiry date has passed. A check that
# finds nothing fails -- an empty rulebook is a red, not a green.
#
# Exemptions live in the enforcer cell:
#   exempt until 2027-06-01 (reason: ...; operator-approved)
#
# Usage:
#   tools/rulebook.sh add "rule" "enforcer" "proof commit sha"
#   tools/rulebook.sh list
#   tools/rulebook.sh check

set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

RULEBOOK="${RULEBOOK_FILE:-$REPO_ROOT/RULEBOOK.md}"

usage() {
    die "usage: rulebook.sh add \"rule\" \"enforcer\" \"proof sha\" | list | check"
}

ensure_file() {
    if [ ! -f "$RULEBOOK" ]; then
        printf '# Rulebook\n\n| rule | enforcer | proof |\n|---|---|---|\n' \
            >"$RULEBOOK"
    fi
}

table_rows() {
    # data rows only: skip the title, the header, and the alignment row
    grep -E '^\| ' "$RULEBOOK" \
        | grep -v '^| rule | enforcer | proof |$' \
        | grep -v '^|---|---|---|$'
}

cmd="${1:-check}"
shift || true

case "$cmd" in
add)
    [ "$#" -eq 3 ] || usage
    ensure_file
    printf '| %s | %s | %s |\n' "$1" "$2" "$3" >>"$RULEBOOK"
    note "rulebook row added to $RULEBOOK"
    ;;
list)
    [ -f "$RULEBOOK" ] || die "no $RULEBOOK"
    table_rows
    ;;
check)
    if [ ! -f "$RULEBOOK" ]; then
        printf '    [FAIL]  no %s -- an empty rulebook is a red, not a green\n' "$RULEBOOK"
        die "rulebook check failed: file missing"
    fi
    _fail=0
    # non-vacuous: a check that finds nothing fails
    _rows=$(table_rows | grep -c . || true)
    if [ "$_rows" -eq 0 ]; then
        printf '    [FAIL]  rulebook table is empty\n'
        die "rulebook check failed: no rules recorded"
    fi
    while IFS= read -r row; do
        [ -z "$row" ] && continue
        # three non-empty cells required
        if ! printf '%s' "$row" | grep -qE '^\| [^|]+ \| [^|]+ \| [^|]+ \|$'; then
            printf '    [FAIL]  incomplete row: %s\n' "$row"
            _fail=$((_fail + 1))
            continue
        fi
        # exemption expiry, if present
        _exp=$(printf '%s' "$row" | grep -oE 'exempt until [0-9]{4}-[0-9]{2}-[0-9]{2}' || true)
        if [ -n "$_exp" ]; then
            _date=${_exp#exempt until }
            if [ "$(date +%Y-%m-%d)" \> "$_date" ]; then
                printf '    [FAIL]  exemption expired: %s\n' "$row"
                _fail=$((_fail + 1))
            fi
        fi
    done < <(table_rows)
    if [ "$_fail" -gt 0 ]; then
        die "rulebook check failed: ${_fail} row(s) incomplete or expired"
    fi
    note "rulebook clean: ${_rows} rule(s)"
    ;;
*)
    usage
    ;;
esac
