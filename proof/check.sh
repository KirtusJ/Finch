#!/usr/bin/env bash
# Run from any directory. All compiler outputs are temporary.
set -euo pipefail
cd -- "$(dirname -- "$0")"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
export LEAN_PATH="$tmp"
lean --version
sha256sum Finch.lean
if grep -Enw 'sorry|admit|axiom|native_decide|unsafe' Finch.lean; then
  echo 'Unapproved declaration or proof placeholder detected' >&2
  exit 1
fi
lean -DwarningAsError=true -o "$tmp/Finch.olean" Finch.lean
echo 'import Finch' > "$tmp/Replay.lean"
cp "$tmp/Replay.lean" "$tmp/Audit.lean"
awk '/^theorem /{print "#print axioms Finch." $2}' Finch.lean >> "$tmp/Audit.lean"
lean -DwarningAsError=true "$tmp/Audit.lean" > "$tmp/axioms"
cat "$tmp/axioms"
n="$(grep -c '^theorem ' Finch.lean)"
test "$n" -gt 0
test "$(wc -l < "$tmp/axioms")" -eq "$n"
if grep -Ev "^'Finch[.][a-zA-Z0-9_]+' (does not depend on any axioms|depends on axioms: \[propext(, Quot[.]sound)?\])$" "$tmp/axioms"; then
  echo 'Unexpected axiom inventory. Inspect the report above.' >&2
  exit 1
fi
printf 'PASS: %s theorem declarations checked\n' "$n"
lean -DwarningAsError=true --run "$tmp/Replay.lean" > "$tmp/table.csv"
lean -DwarningAsError=true --run "$tmp/Replay.lean" repairs > "$tmp/repairs.csv"
cmp table.csv "$tmp/table.csv"
cmp repairs.csv "$tmp/repairs.csv"
sha256sum table.csv repairs.csv
printf 'PASS: both regenerated CSV files match byte for byte\n'
