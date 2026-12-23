#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0
#
# Check that replaying the patch stack onto another upstream base lost no work.
#
# Usage:
#   scripts/fork/replay_check.sh <old-base> <old-tip> <new-base> <new-tip> [--accept FILE] [--details FILE]
#
#   <old-base> <old-tip>   the upstream commit and the stack before the replay
#   <new-base> <new-tip>   the upstream commit and the stack after it
#   --accept FILE          reviewed findings, one <path><TAB><line or name> per line,
#                          copied from this report; lines starting with # are comments
#   --details FILE         receives every missing fork line the report only counts
#
# Acts on the repository of the working directory, so core's copy serves both
# forks. It fails on fork definitions the new tip lacks, upstream lines only the
# new stack removes, conflict markers on the new tip or a local patch/* branch, a
# patch/* branch outside the new tip, and old stack commits in the new history.
# When those pass and the tree has helios/, it compiles the Helios tests, which
# needs HEAD at <new-tip>, no tracked change, and protoc (PROTOC or on PATH).
#
# Exit status: 0 passed, 1 findings, 2 the check could not be made.
set -euo pipefail

say() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die() { warn "$*"; exit 2; }
usage() { die "Usage: $0 <old-base> <old-tip> <new-base> <new-tip> [--accept FILE] [--details FILE]"; }

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
commits=()
options=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --accept | --details)
      [[ $# -ge 2 && -n "$2" ]] || usage
      options+=("$1" "$(realpath -m -- "$2")")
      shift 2
      ;;
    -*) usage ;;
    *)
      commits+=("$(git rev-parse --verify --quiet "$1^{commit}")") || die "Cannot resolve '$1' to a commit."
      shift
      ;;
  esac
done
[[ ${#commits[@]} -eq 4 ]] || usage
old_base="${commits[0]}" old_tip="${commits[1]}" new_base="${commits[2]}" new_tip="${commits[3]}"
[[ "${old_base}" != "${new_base}" ]] || die "Both bases are ${old_base:0:12}; there is no replay to compare."
require_stack() { # <old|new> <base> <tip>
  [[ "$2" != "$3" ]] || die "The $1 base and the $1 tip are both ${2:0:12}; there is no $1 stack to compare."
  git merge-base --is-ancestor "$2" "$3" || die "The $1 base ${2:0:12} is not an ancestor of the $1 tip ${3:0:12}."
}
require_stack old "${old_base}" "${old_tip}"
require_stack new "${new_base}" "${new_tip}"
cd "$(git rev-parse --show-toplevel)"

failed=0
finding() { printf '%s\n' "$*"; failed=1; }

say "Comparing ${old_base:0:12}..${old_tip:0:12} with ${new_base:0:12}..${new_tip:0:12}"
status=0
python3 "${script_dir}/fork_line_survival.py" --repo . --summary \
  --old-base "${old_base}" --old-tip "${old_tip}" \
  --new-base "${new_base}" --new-tip "${new_tip}" "${options[@]}" || status=$?
case "${status}" in
  0) ;;
  1) failed=1 ;;
  *) die "The line comparison did not finish." ;;
esac

report_markers() { # <name> <commit>
  local files status=0
  files="$(git grep --no-color -IlE '^(<<<<<<<|[|]{7}|>>>>>>>)' "$2" --)" || status=$?
  [[ "${status}" -le 1 ]] || die "Cannot search $1 for conflict markers."
  while IFS= read -r file; do
    [[ -z "${file}" ]] || finding "conflict marker on $1: ${file#*:}"
  done <<<"${files}"
}

report_markers "the new tip" "${new_tip}"
while read -r branch commit; do
  [[ -n "${branch}" ]] || continue
  report_markers "${branch}" "${commit}"
  git merge-base --is-ancestor "${commit}" "${new_tip}" \
    || finding "patch branch outside the new tip: ${branch} (${commit:0:12})"
done <<<"$(git for-each-ref --format='%(refname:short) %(objectname)' refs/heads/patch/)"

for shared in $(git merge-base --all "${old_tip}" "${new_tip}" || true); do
  git merge-base --is-ancestor "${shared}" "${new_base}" \
    || finding "old stack in the new history: ${shared:0:12} is reachable from both tips and is not upstream's"
done
say "Merge commits above the new base: $(git rev-list --count --merges "${new_base}..${new_tip}") (not a failure)"

if [[ "${failed}" -ne 0 ]]; then
  warn "Replay check failed. Fix each finding, or record a reviewed line in the --accept file."
  exit 1
fi

if git cat-file -e "${new_tip}:helios/Cargo.toml" 2>/dev/null; then
  [[ "$(git rev-parse HEAD)" == "${new_tip}" ]] \
    || die "Check out ${new_tip:0:12} to compile its Helios tests; HEAD is another commit."
  git diff --quiet HEAD -- || die "Tracked changes present; the Helios tests must compile from the commit."
  [[ -n "${PROTOC:-}" ]] || command -v protoc >/dev/null \
    || die "The Helios build needs protoc: put it on PATH or set PROTOC."
  log="$(mktemp --suffix=-helios-tests.log)"
  say "Compiling the Helios tests; output in ${log}"
  if ! cargo test --locked --release --manifest-path helios/Cargo.toml \
    --features runtime-core,server --target-dir flare-cli/target --no-run >"${log}" 2>&1; then
    grep -A1 '^error' "${log}" | head -n 20 || true
    warn "Replay check failed: the Helios tests do not compile. Full output: ${log}"
    exit 1
  fi
  rm -f "${log}"
fi
say "Replay check passed for ${new_tip:0:12}."
