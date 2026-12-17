#!/usr/bin/env bash
# The guards' self-test: fire every check on a real violation, then
# watch the full gate pass clean.
#
# The rulebook contract says a check nobody watched fire is a guess
# -- this script makes watching it a command. A porting agent runs
# it after adopting the toolbelt; CI runs it on every push; any
# change to a guard runs it before landing.
#
# What it proves, in this repo's own rules: commitlint rejects each
# bad message shape and accepts the good ones (conventional header,
# the USER/DEV/OPS story footer, merge passthrough); the rulebook
# check fails on a missing file, an empty table, a broken row, and
# an expired exemption; gitleaks rejects a staged fake credential;
# the lint gate fails on a real shell syntax error, a real bad
# JSON file, a real non-ASCII file, a real dangling link, and a
# real unguarded grep -c. Then the unmodified gate passes green.
#
# The staged sections remove their probes per-file (a single
# multi-path restore fails wholesale when a listed path is not
# currently staged); a trap removes them even when a step fails.
# Nothing else is touched.

set -uo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

PASS_COUNT=0
FAIL_COUNT=0

ok() {
    printf '    [OK]    %s\n' "$*"
    PASS_COUNT=$((PASS_COUNT + 1))
}

bad() {
    printf '    [FAIL]  %s\n' "$*"
    FAIL_COUNT=$((FAIL_COUNT + 1))
}

# expect_fail <name> <command...>: the command must exit non-zero.
expect_fail() {
    local _name="$1"
    shift
    if "$@" >/dev/null 2>&1; then
        bad "$_name: expected failure, got success"
    else
        ok "$_name fires"
    fi
}

# expect_pass <name> <command...>: the command must exit zero.
expect_pass() {
    local _name="$1"
    shift
    if "$@" >/dev/null 2>&1; then
        ok "$_name passes"
    else
        bad "$_name: expected success, got failure"
    fi
}

# expect_line <name> <substring> : the captured output must contain
# the substring (proves the right check fired, not just any failure).
expect_line() {
    local _name="$1" _sub="$2"
    if printf '%s' "$GATE_OUTPUT" | grep -qF "$_sub"; then
        ok "$_name names the violation"
    else
        bad "$_name: failure output does not name: $_sub"
        printf '%s\n' "$GATE_OUTPUT" | sed 's/^/        /' >&2
    fi
}

TMP=$(mktemp -d)

# The probes stage bad files; this removes them and the staging
# whatever happens -- per-file, because each section stages a
# different subset.
STAGED_KEY="selftest-tmp-key.txt"
STAGED_SH="tools/selftest-tmp-bad.sh"
STAGED_TRAP="tools/selftest-tmp-trap.sh"
STAGED_JSON="selftest-tmp-bad.json"
STAGED_MD="selftest-tmp-bad.md"

cleanup() {
    local _f
    for _f in "$STAGED_KEY" "$STAGED_SH" "$STAGED_TRAP" \
        "$STAGED_JSON" "$STAGED_MD"; do
        git -C "$REPO_ROOT" restore --staged "$_f" \
            >/dev/null 2>&1 || true
    done
    rm -f "$REPO_ROOT/$STAGED_KEY" "$REPO_ROOT/$STAGED_SH" \
        "$REPO_ROOT/$STAGED_TRAP" "$REPO_ROOT/$STAGED_JSON" \
        "$REPO_ROOT/$STAGED_MD"
    rm -rf "$TMP"
}
trap cleanup EXIT

cd "$REPO_ROOT"

# 1. commitlint: the commit rules fire on each bad shape.
step "commitlint"
printf 'update stuff\n' >"$TMP/msg"
expect_fail "rejects a non-conventional header" \
    tools/commitlint.sh "$TMP/msg"
printf 'feature: add X\n' >"$TMP/msg"
expect_fail "rejects a non-enum type" \
    tools/commitlint.sh "$TMP/msg"
printf 'feat: add X\n' >"$TMP/msg"
expect_fail "rejects a missing story footer" \
    tools/commitlint.sh "$TMP/msg"
printf 'feat: add X\n\nStory: BUILD-999\n' >"$TMP/msg"
expect_fail "rejects a foreign-prefix footer" \
    tools/commitlint.sh "$TMP/msg"
printf 'feat: add X\n\nStory: DEV-1\n' >"$TMP/msg"
expect_pass "accepts a conventional message with a story footer" \
    tools/commitlint.sh "$TMP/msg"
printf 'feat: add X\n\nStory: USER-1, DEV-1\n' >"$TMP/msg"
expect_pass "accepts multiple comma-separated stories" \
    tools/commitlint.sh "$TMP/msg"
printf '# This is a merge commit\n' >"$TMP/msg"
expect_pass "merge commits pass through" \
    tools/commitlint.sh "$TMP/msg"

# 2. rulebook: the registry rules fire on each bad table.
step "rulebook"
printf '# Rulebook\n\n| rule | enforcer | proof |\n|---|---|---|\n' \
    >"$TMP/rb-empty.md"
expect_fail "fails on an empty table" \
    env RULEBOOK_FILE="$TMP/rb-empty.md" tools/rulebook.sh check
printf '# Rulebook\n\n| rule | enforcer | proof |\n|---|---|---|\n| no raw sql | | abc |\n' \
    >"$TMP/rb-broken.md"
expect_fail "fails on an incomplete row" \
    env RULEBOOK_FILE="$TMP/rb-broken.md" tools/rulebook.sh check
printf '# Rulebook\n\n| rule | enforcer | proof |\n|---|---|---|\n| rule | exempt until 2020-01-01 (x) | abc |\n' \
    >"$TMP/rb-expired.md"
expect_fail "fails on an expired exemption" \
    env RULEBOOK_FILE="$TMP/rb-expired.md" tools/rulebook.sh check
expect_pass "passes on the real rulebook" \
    tools/rulebook.sh check

# 3. gitleaks: a staged fake credential is rejected by name.
step "gitleaks (staged)"
# the probe header is assembled at runtime so this generator never
# itself reads as a key -- the scan is the guard; the guard stays
# honest (same dodge as the grep-c generator line below)
_pem_a="-----BEGIN RSA "
_pem_b="PRIVATE KEY-----"
printf -- '%s%s\nMIIEpAIBAAKCAQEA0123abcdFAKEkeyFORtestingONLYneverUSE\n-----END RSA %s\n' \
    "$_pem_a" "${_pem_b}" "${_pem_b}" >"$STAGED_KEY"
git add "$STAGED_KEY"
_gitleaks_out=$(gitleaks protect --staged --source . \
    --config .gitleaks.toml --no-banner --redact 2>&1 || true)
if printf '%s' "$_gitleaks_out" | grep -qF "leaks found"; then
    ok "gitleaks rejects the staged credential"
else
    bad "gitleaks: staged credential not rejected"
    printf '%s\n' "$_gitleaks_out" | sed 's/^/        /' >&2
fi
cleanup

# 4. lint gate: each tracked-file check fires on a real bad file.
step "lint gate (staged violations)"
printf 'if [ then\n' >"$STAGED_SH"
printf '{"a":\n' >"$STAGED_JSON"
{
    printf 'bad [link](./selftest-nothing-here.md) and non-ascii: '
    printf 'caf\xc3\xa9\n'
} >"$STAGED_MD"
# the || true keeps this generator line out of the gate's own
# grep-c trap scan: the violation string is data, not code
printf 'x=$(grep -c foo README.md)\n' >"$STAGED_TRAP" || true
git add "$STAGED_SH" "$STAGED_JSON" "$STAGED_MD" "$STAGED_TRAP"
GATE_OUTPUT=$(tools/lint.sh 2>&1)
if [ $? -eq 0 ]; then
    bad "lint gate: expected failure with staged violations, got green"
else
    ok "lint gate fires with staged violations"
fi
expect_line "bash -n" "bash -n: $STAGED_SH"
expect_line "json" "json: $STAGED_JSON"
expect_line "ascii" "non-ascii: $STAGED_MD"
expect_line "link" "dangling link: $STAGED_MD: ./selftest-nothing-here.md"
expect_line "grep-c" "grep -c without or-true: $STAGED_TRAP"
cleanup

# 5. The unmodified gate passes clean and leaves no trace.
step "clean pass"
expect_pass "full gate on the unmodified repo" tools/lint.sh
if git -C "$REPO_ROOT" status --porcelain | grep -q selftest-tmp; then
    bad "cleanup: self-test left files behind"
else
    ok "cleanup: no trace left"
fi

# Verdict.
step "verdict"
if [ "$FAIL_COUNT" -gt 0 ]; then
    printf 'SELFTEST: FAILURES ABOVE (%s of %s checks)\n' \
        "$FAIL_COUNT" "$((PASS_COUNT + FAIL_COUNT))"
    exit 1
fi
printf 'SELFTEST: all green (%s checks)\n' "$PASS_COUNT"
