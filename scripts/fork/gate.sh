#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0
#
# Run both forks' test suites once in the image built from them, then run only
# the failing tests on pristine upstream, by name, in the same container.
#
# Usage:
#   scripts/fork/gate.sh run --image I --core C --recipes R --out DIR [--without-template NAME]...
#   scripts/fork/gate.sh upstream --core-base B --recipes-base B2 --out DIR
#
#   --image I                the preparation image, labeled with commits C and R
#   --core C, --recipes R    the stacks under test
#   --core-base, --recipes-base   the upstream commits the stacks sit on
#   --out DIR                an absent or empty directory for `run`; `upstream` takes the same one
#   --without-template NAME  run without this recipe's chat template; the tests
#                            that use it are listed as NOT RUN
#
# Run it from the core clone or a worktree of it; the recipes clone is
# hyperflare-recipes beside the core clone. Chat templates are fetched on the
# host with the Hugging Face login configured there. The container gets no GPU,
# no host mount and no credential. DIR/logs holds each suite's complete output.
#
# The comparison is valid only after replay_check.sh passed on the same commits:
# a test the replay deleted never fails here.
#
# Exit status: 0 nothing blocks, 1 failing tests or a suite error, 2 the gate
# could not run (a missing template, container tool or permission is named).
set -euo pipefail

# The crate test commands of AGENTS.md, in its order; --no-fail-fast is added to each.
CRATE_SUITES=(
  "cargo test --locked --release --manifest-path eos/Cargo.toml --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path selene/Cargo.toml --features test-support --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path selene-manager/Cargo.toml --features test-support --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path flare/Cargo.toml --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path flare-winui/bridge/Cargo.toml --target-dir flare-cli/target"
  "cargo test --locked --release --manifest-path flare-cli/Cargo.toml"
)

container=''  # Read by the exit traps, which run after main has returned.
say() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*" >&2; }
die() { warn "$*"; exit 2; }
usage() {
  warn "Usage: $0 run --image I --core C --recipes R --out DIR [--without-template NAME]..."
  die "       $0 upstream --core-base B --recipes-base B2 --out DIR"
}

# Prints one line for each thing the container lacks. The memory lock floor is the
# 64 MiB the Helios tests need; 425 is io_uring_setup on x86-64 and arm64.
CONTAINER_CHECK='
for tool in zstd cargo uv protoc python3; do command -v "$tool" >/dev/null || echo "$tool"; done
command -v python3 >/dev/null || exit 0
python3 - <<"PY"
import ctypes, os, resource
limit = resource.getrlimit(resource.RLIMIT_MEMLOCK)[0]
if limit != resource.RLIM_INFINITY and limit < 64 << 20:
    print(f"memlock (the limit is {limit} bytes)")
libc = ctypes.CDLL(None, use_errno=True)
if libc.syscall(425, 1, ctypes.create_string_buffer(120)) < 0:
    print(f"io_uring (io_uring_setup: {os.strerror(ctypes.get_errno())})")
PY'

# A pytest plugin: one `outcome<TAB>node id` line per report, and a selection by exact node id.
PYTEST_PLUGIN='
def pytest_addoption(parser):
    parser.addoption("--gate-outcomes", required=True)
    parser.addoption("--gate-only")

def pytest_configure(config):
    config.gate_file = open(config.getoption("--gate-outcomes"), "a", encoding="utf-8", buffering=1)
    config.pluginmanager.register(Outcomes(config.gate_file))

def pytest_collection_modifyitems(config, items):
    if config.getoption("--gate-only"):
        with open(config.getoption("--gate-only"), encoding="utf-8") as names:
            only = set(names.read().split("\n"))
        items[:] = [item for item in items if item.nodeid in only]

class Outcomes:
    def __init__(self, file):
        self.file = file

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or not report.passed:
            self.file.write(f"{report.outcome}\t{report.nodeid}\n")

    def pytest_collectreport(self, report):
        if report.failed:
            self.file.write(f"failed\t{report.nodeid}\n")
'

# Works on templates and the suites' logs. `sources` points gated templates at a public copy,
# `templates` checks the prepared templates, `affected` lists the
# tests that use an excepted one, `run` and `upstream` print each mode's result.
results() {
  python3 - "$@" <<'PY'
import ast, json, re, sys
from pathlib import Path

HEADER = re.compile(r'^\s+(?:Running (?:unittests )?(\S+) \(.+\)|Doc-tests (\S+))$')
RESULT = re.compile(r'^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured;')
TEMPLATE_VARIABLE = 'FLARE_TEST_TEMPLATE_DIR'
# A gated repository, and the public commit that holds the same chat template. The fixture's
# SHA-256 stays the check: when Meta's template changes and upstream's fixture follows, the gate
# stops on the mismatch until this commit is replaced by one that holds the changed file.
PUBLIC_COPIES = {
    'meta-models/Muse-Spark-Open-816B-A42B-NVFP4':
        ('RedHatAI/Muse-Spark-Open-816B-A42B-MXFP4xFP8', '8b3dab841c177e8a0ad5bd1a74c93b1872eff2a9'),
}


def rust_tests(tree, recipes):
    """Yield (file, function, is ignored) for each Rust test that uses a template of `recipes`."""
    for path in sorted((tree / 'helios').rglob('*.rs')):
        text = path.read_text(encoding='utf-8')
        if 'template_fixtures::' not in text:
            continue
        lines, tests, inside = text.split('\n'), [], set()
        for start, line in enumerate(lines):
            if line.strip() != '#[test]':
                continue
            indent = line[:len(line) - len(line.lstrip())]
            head = next(n for n in range(start, len(lines)) if re.match(r'\s*(?:pub )?fn ', lines[n]))
            end = next(n for n in range(head, len(lines)) if lines[n].rstrip() == indent + '}')
            name = re.search(r'fn (\w+)', lines[head])[1]
            tests.append((name, any('#[ignore' in l for l in lines[start:head]), '\n'.join(lines[start:end])))
            inside.update(range(start, end + 1))
        outside = '\n'.join(l for n, l in enumerate(lines) if n not in inside)
        for recipe in recipes:
            shared = f'"{recipe}"' in outside
            if shared and not tests:
                sys.exit(f'{path.relative_to(tree)} names template {recipe} but holds no test to list')
            for name, ignored, body in tests:
                if shared or f'"{recipe}"' in body:
                    yield str(path.relative_to(tree)), name, ignored


def is_rust_test(file, function, target, name):
    """Whether cargo's (target, name) is `function` of `file`."""
    parts = Path(file).with_suffix('').parts[1:]
    if parts[0] == 'tests':
        return target == str(Path(*Path(file).parts[1:])) and name.split('::')[-1] == function
    module = [p for p in parts if p != 'mod'][-1]
    return target.startswith('src/') and name.split('::')[-1] == function and module in name.split('::')


def pytest_template_users(tree, file):
    """Map each test function of `file` that reads the template directory to its source."""
    path = tree / file
    text = path.read_text(encoding='utf-8') if path.is_file() else ''
    if TEMPLATE_VARIABLE not in text:
        return {}
    source = {}
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Without the decorators: a parameter's recipe is read from the node id.
            source[node.name] = '\n'.join(text.split('\n')[node.lineno - 1:node.end_lineno])
    readers = {name for name, body in source.items() if TEMPLATE_VARIABLE in body}
    calls = re.compile(r'\b(?:' + '|'.join(map(re.escape, readers)) + r')\b') if readers else None
    return {name: body for name, body in source.items()
            if name.startswith('test') and (name in readers or calls and calls.search(body))}


def pytest_uses(tree, node, recipes, cache):
    file, _, rest = node.partition('::')
    function, _, parameters = rest.partition('[')
    if file not in cache:
        cache[file] = pytest_template_users(tree, file)
    body = cache[file].get(function.split('::')[-1])
    return body is not None and any(
        re.search(rf'["\']{re.escape(r)}["\']', body) or re.search(rf'(?<!\w){re.escape(r)}(?!\w)', parameters)
        for r in recipes)


def read_pytest(log, status, partial):
    """Return ({('', node id): outcome}, errors) for one pytest suite."""
    outcomes = {}
    file = log.with_suffix('.outcomes')
    for line in file.read_text(encoding='utf-8').splitlines() if file.exists() else []:
        outcome, _, node = line.partition('\t')
        # A failed setup, call or teardown outweighs the test's other reports.
        if outcomes.get(('', node)) != 'failed':
            outcomes['', node] = outcome
    failed = 'failed' in outcomes.values()
    # Pytest exits 5 when it selects no test, which is an answer when only named tests run.
    if status not in ((0, 1, 5) if partial else (0, 1)) or failed != (status == 1):
        return outcomes, [f'pytest exited {status} with {"" if failed else "no "}failing test names']
    return outcomes, []


def read_cargo(log, status):
    """Return ({(target, name): outcome}, [passed, failed, ignored], errors) for one crate.

    Test output can hold a child process's own `test result:` and `failures:` lines, so each
    target's last ones count, and they must agree with the number of tests it started."""
    targets, outcomes, errors = [], {}, []
    totals = [0, 0, 0]
    for line in log.read_text(encoding='utf-8', errors='replace').split('\n'):
        if header := HEADER.match(line):
            targets.append((header[1] or f'doc-tests {header[2]}', []))
        elif targets:
            targets[-1][1].append(line)
    for target, lines in targets:
        ends = [n for n, line in enumerate(lines) if RESULT.match(line)]
        running = next((m for line in lines if (m := re.match(r'running (\d+) tests?$', line))), None)
        if not ends or not running:
            errors.append(f'{target} ended without a summary')
            continue
        passed, failed, ignored, measured = map(int, RESULT.match(lines[ends[-1]]).groups())
        names = []
        if failed:
            lists = [n for n, line in enumerate(lines[:ends[-1]]) if line == 'failures:']
            for line in lines[lists[-1] + 1:ends[-1]] if lists else []:
                if not line.startswith('    '):
                    break
                names.append(line[4:])
        if passed + failed + ignored + measured != int(running[1]):
            errors.append(f'{target} ended without its own summary: it started {running[1]} tests')
        elif len(names) != failed:
            errors.append(f'{target} reports {failed} failed tests but names {len(names)}')
        for line in lines[:ends[-1]]:
            if m := re.match(r'test (.+?)(?: - should panic)? \.\.\. (ignored)?', line):
                outcomes[target, m[1]] = 'skipped' if m[2] else 'passed'
        outcomes.update({(target, name): 'failed' for name in names})
        totals = [a + b for a, b in zip(totals, (passed, failed, ignored))]
    if not targets:
        errors.append(f'cargo exited {status} before any test target ran')
    elif (status != 0) != ('failed' in outcomes.values()) and not errors:
        errors.append(f'cargo exited {status} with {totals[1]} failing test names')
    return outcomes, totals, errors


def read_suites(logs, partial=False):
    for status_file in sorted(logs.glob('*.status'), key=lambda p: p.stat().st_mtime_ns):
        log, status = status_file.with_suffix('.log'), int(status_file.read_text())
        if status_file.stem.endswith('-pytest'):
            outcomes, errors = read_pytest(log, status, partial)
            totals = [list(outcomes.values()).count(o) for o in ('passed', 'failed', 'skipped')]
        else:
            outcomes, totals, errors = read_cargo(log, status)
        yield status_file.stem, outcomes, totals, errors


def rows(path):
    text = path.read_text(encoding='utf-8')
    return [tuple(line.split('\t')) for line in text.split('\n')[:-1]]


def write_rows(path, values):
    path.write_text(''.join('\t'.join(row) + '\n' for row in values), encoding='utf-8')


def label(suite, target, name):
    return ' '.join(filter(None, (suite, target, name)))


def template_patches(tree, excepted):
    return [patch for patch in sorted((tree / 'helios/tests/fixtures/templates').glob('*/*.patch.json'))
            if patch.parent.name not in excepted]


def sources(tree, *excepted):
    for path in template_patches(tree, excepted):
        patch = json.loads(path.read_text())
        source = patch['source']
        gated = source['repository']
        if gated in PUBLIC_COPIES:
            source['repository'], source['revision'] = PUBLIC_COPIES[gated]
            path.write_text(json.dumps(patch))
            print(f'chat template {path.parent.name}: {source["filename"]} from {source["repository"]} at '
                  f'{source["revision"]}, a public copy of {gated}; required SHA-256 {patch["source_sha256"]}')
    return 0


def templates(tree, output, logs, *excepted):
    absent = False
    for patch in template_patches(tree, excepted):
        recipe, name = patch.parent.name, patch.name.removesuffix('.patch.json')
        if (output / recipe / f'{name}.jinja').is_file():
            continue
        absent = True
        repository = json.loads(patch.read_text())['source']['repository']
        log = (logs / f'template-{recipe}.log').read_text()
        if mismatch := re.findall(r'^ValueError: (.+)', log, re.M):
            reason = mismatch[-1]
            if repository in (copy for copy, _ in PUBLIC_COPIES.values()):
                reason += '; replace the commit in PUBLIC_COPIES of gate.sh with one that holds that file'
        else:
            raised = re.findall(r'^([\w.]*(?:Error|Exception))\b', log, re.M)
            reason = raised[-1].split('.')[-1] if raised else 'no error reported'
        print(f'missing chat template: recipe {recipe}, repository {repository}, {reason}')
    return 2 if absent else 0


def affected(out, tree, *excepted):
    found = sorted({(f, n, 'ignored' if i else '') for f, n, i in rust_tests(tree, excepted)})
    write_rows(out / 'not-run-rust.tsv', found)
    for file, name, _ in found:
        print(f'NOT RUN: helios {file} {name}')
    return 0


def run(out, core, recipes, *excepted):
    rust = rows(out / 'not-run-rust.tsv')
    failures, suite_errors, cache = [], [], {}
    for suite, outcomes, (passed, failed, skipped), errors in read_suites(out / 'logs'):
        not_run = set()
        if suite == 'helios':
            for file, function, ignored in rust:
                print(f'NOT RUN: helios {file} {function}')
                hits = {k for k, o in outcomes.items() if o == 'failed' and is_rust_test(file, function, *k)}
                not_run |= hits
                # Without a failure or an #[ignore], the test passed without its template.
                passed -= not hits and not ignored
        elif suite.endswith('-pytest'):
            tree = core if suite == 'core-pytest' else recipes
            not_run = {k for k in outcomes if pytest_uses(tree, k[1], excepted, cache)}
            passed -= sum(outcomes[k] == 'passed' for k in not_run)
            skipped -= sum(outcomes[k] == 'skipped' for k in not_run)
            for _, name in sorted(not_run):
                print(f'NOT RUN: {suite} {name}')
        names = sorted(k for k, o in outcomes.items() if o == 'failed' and k not in not_run)
        failures += [(suite, *k) for k in names]
        print(f'{suite}: {max(passed, 0)} passed, {len(names)} failed, {skipped} skipped')
        for error in errors:
            suite_errors.append((suite, error))
            print(f'SUITE ERROR: {suite}: {error}; see logs/{suite}.log')
    write_rows(out / 'failures.tsv', failures)
    write_rows(out / 'suite-errors.tsv', suite_errors)
    return 1 if failures or suite_errors else 0


def upstream(out):
    seen, broken, errors = {}, set(), rows(out / 'suite-errors.tsv')
    for suite, outcomes, _, found in read_suites(out / 'upstream-logs', partial=True):
        seen.update({(suite, *k): o for k, o in outcomes.items()})
        errors += [(f'{suite} on upstream', e) for e in found]
        if found:
            broken.add(suite)
    fork = 0
    for row in rows(out / 'failures.tsv'):
        outcome = seen.get(row, 'absent')
        if outcome == 'failed':
            print(f'upstream failure: {label(*row)}')
        elif row[0] not in broken:
            fork += 1
            reason = {'passed': 'passes', 'skipped': 'is skipped', 'absent': 'does not exist'}[outcome]
            print(f'FORK FAILURE: {label(*row)} ({reason} on upstream)')
    for suite, error in errors:
        print(f'SUITE ERROR: {suite}: {error}')
    return 1 if fork or errors else 0


mode, *arguments = sys.argv[1:]
paths = {'sources': 1, 'templates': 3, 'affected': 2, 'run': 3, 'upstream': 1}[mode]
sys.exit(globals()[mode](*map(Path, arguments[:paths]), *arguments[paths:]))
PY
}

commit_of() { # <repository> <ref>
  git -C "$1" rev-parse --verify --quiet "$2^{commit}" || die "Cannot resolve '$2' to a commit in $1."
}

prepare_templates() { # <tree> <output> <logs>
  local fixtures="$1/helios/tests/fixtures/templates" recipe
  mkdir -p "$2"
  results sources "$1" "${excepted[@]}" || die "Cannot read the chat template fixtures in ${fixtures}."
  for recipe in "${fixtures}"/*/; do
    recipe="$(basename "${recipe}")"
    compgen -G "${fixtures}/${recipe}/*.patch.json" >/dev/null || continue
    [[ " ${excepted[*]} " != *" ${recipe} "* ]] || continue
    uv run --no-project --with huggingface-hub==1.33.0 python "$1/tests/frontend/prepare_templates.py" \
      --output "$2" --recipe "${recipe}" >"$3/template-${recipe}.log" 2>&1 || true
  done
  results templates "$1" "$2" "$3" "${excepted[@]}" \
    || die "Fix each template named above: log in to an account that can read it, or do what its line says. A run can go on without one named with --without-template."
}

copy_tree() { # <repository> <commit> <container directory>
  docker exec "${container}" mkdir -p "$3"
  git -C "$1" archive "$2" | docker cp - "${container}:$3"
}

copy_templates() { # <directory> <container directory>
  docker exec "${container}" mkdir -p "$2"
  tar -C "$1" --owner=0 --group=0 -c . | docker cp - "${container}:$2"
}

run_suite() { # <logs> <name> <command> [argument]...
  local logs="$1" name="$2" command="$3" status=0
  shift 3
  say "Running ${name}; output in ${logs}/${name}.log"
  docker exec "${container}" bash -c "${command}" gate "$@" >"${logs}/${name}.log" 2>&1 || status=$?
  if [[ "${name}" == *-pytest ]]; then
    docker exec "${container}" cat "/gate/${name}.outcomes" >"${logs}/${name}.outcomes" 2>/dev/null || true
  fi
  echo "${status}" >"${logs}/${name}.status"
}

suite_name() { # <crate command>
  local name="${1#*--manifest-path }"
  name="${name%%/Cargo.toml*}"
  echo "${name//\//-}"
}

run_gate() {
  local core recipes name tree recipes_tree lock url missing
  [[ -n "${image}" && -n "${core_ref}" && -n "${recipes_ref}" && -z "${core_base}${recipes_base}" ]] || usage
  core="$(commit_of "${core_repo}" "${core_ref}")"
  recipes="$(commit_of "${recipes_repo}" "${recipes_ref}")"
  [[ ! -e "${out}" || -z "$(ls -A "${out}")" ]] || die "${out} is not empty."

  local revision
  for name in "org.opencontainers.image.revision ${core}" "org.flare.recipes.revision ${recipes}"; do
    revision="$(docker image inspect --format "{{index .Config.Labels \"${name% *}\"}}" "${image}")" \
      || die "Cannot inspect image ${image}."
    [[ "${revision}" == "${name#* }" ]] \
      || die "Image ${image} has ${name% *}=${revision:-nothing}, not ${name#* }."
  done

  mkdir -p "${out}/logs" "${out}/core" "${out}/recipes"
  tree="${out}/core" recipes_tree="${out}/recipes"
  git -C "${core_repo}" archive "${core}" helios selene-manager/deploy tests | tar -x -C "${tree}"
  git -C "${recipes_repo}" archive "${recipes}" tests | tar -x -C "${recipes_tree}"
  for name in "${excepted[@]}"; do
    compgen -G "${tree}/helios/tests/fixtures/templates/${name}/*.patch.json" >/dev/null \
      || die "--without-template ${name}: no recipe of that name has a fetched template."
  done
  say "Preparing chat templates on the host"
  prepare_templates "${tree}" "${out}/templates" "${out}/logs"
  results affected "${out}" "${tree}" "${excepted[@]}" || die "Cannot list the tests that use an excepted template."

  container="$(docker run --detach --init --entrypoint sleep \
    --ulimit memlock=-1:-1 --shm-size 8g --memory 14g --env NVIDIA_VISIBLE_DEVICES=void \
    --security-opt "seccomp=${tree}/selene-manager/deploy/seccomp-io-uring.json" \
    "${image}" infinity)" || die "Cannot start a container from ${image}."
  trap 'docker rm --force "${container}" >/dev/null' EXIT
  say "Started container ${container:0:12} from ${image}"
  missing="$(docker exec "${container}" bash -c "${CONTAINER_CHECK}")" || die "The container check did not run."
  [[ -z "${missing}" ]] || die "The container lacks: ${missing//$'\n'/, }."

  copy_tree "${core_repo}" "${core}" /gate/core
  copy_tree "${recipes_repo}" "${recipes}" /gate/recipes
  copy_templates "${out}/templates" /gate/templates
  docker exec -i "${container}" bash -c 'mkdir -p /gate/plugin && cat >/gate/plugin/gate_outcomes.py' \
    <<<"${PYTEST_PLUGIN}"
  # The recipes lock names the core commit by URL before that commit is pushed; git in the
  # container reads the URL from a repository that holds only the commit.
  lock="$(git -C "${recipes_repo}" show "${recipes}:uv.lock")"
  url="$(sed -n '/^name = "ignition"$/,/^$/s/.*git = "\([^"?#]*\).*/\1/p' <<<"${lock}")"
  [[ -n "${url}" ]] || die "The recipes lock at ${recipes:0:12} names no git source for ignition."
  git init --quiet --bare "${out}/core.git"
  git -C "${out}/core.git" fetch --quiet --depth 1 "${core_repo}" "${core}:refs/heads/core"
  docker exec "${container}" mkdir -p /gate/core.git
  tar -C "${out}/core.git" --owner=0 --group=0 -c . | docker cp - "${container}:/gate/core.git"
  docker exec "${container}" git config --global "url.file:///gate/core.git.insteadOf" "${url}"

  local pytest='.venv/bin/python -m pytest tests -q --rootdir . --continue-on-collection-errors -p gate_outcomes --gate-outcomes'
  local environment='export FLARE_TEST_TEMPLATE_DIR=/gate/templates PYTHONPATH=/gate/plugin UV_PROJECT_ENVIRONMENT=.venv'
  run_suite "${out}/logs" core-pytest "cd /gate/core && ${environment} \
    && uv sync --extra prepare --extra test && ${pytest} /gate/core-pytest.outcomes"
  run_suite "${out}/logs" recipes-pytest "cd /gate/recipes && ${environment} \
    && uv sync --locked --extra test && ${pytest} /gate/recipes-pytest.outcomes"
  for name in "${CRATE_SUITES[@]}"; do
    run_suite "${out}/logs" "$(suite_name "${name}")" \
      "cd /gate/core && export FLARE_TEST_TEMPLATE_DIR=/gate/templates && ${name} --no-fail-fast"
  done

  local status=0
  results run "${out}" "${tree}" "${recipes_tree}" "${excepted[@]}" | tee "${out}/result.txt" || status=$?
  [[ "${status}" -le 1 && -f "${out}/failures.tsv" ]] || die "Cannot read the suites' results in ${out}/logs."
  if [[ -s "${out}/failures.tsv" ]]; then
    docker stop "${container}" >/dev/null
    trap - EXIT
    echo "${container}" >"${out}/container"
    printf '%s\n' "${excepted[@]}" >"${out}/excepted"
    say "Compare the failing tests with upstream: $0 upstream --core-base B --recipes-base B2 --out ${out}"
  fi
  say "This result counts only when replay_check.sh passed on ${core:0:12} and ${recipes:0:12}."
  return "${status}"
}

run_upstream() {
  local core_base_commit recipes_base_commit name suite status=0 names
  [[ -n "${core_base}" && -n "${recipes_base}" && -z "${image}${core_ref}${recipes_ref}${excepted[*]}" ]] || usage
  [[ -f "${out}/container" ]] || die "${out} holds no failing tests to compare; use the --out of a run that reported some."
  core_base_commit="$(commit_of "${core_repo}" "${core_base}")"
  recipes_base_commit="$(commit_of "${recipes_repo}" "${recipes_base}")"
  container="$(<"${out}/container")"
  mapfile -t excepted < <(grep . "${out}/excepted" || true)

  rm -rf "${out}/upstream-core" "${out}/upstream-templates" "${out}/upstream-logs"
  mkdir -p "${out}/upstream-core" "${out}/upstream-logs"
  git -C "${core_repo}" archive "${core_base_commit}" helios tests | tar -x -C "${out}/upstream-core"
  say "Preparing upstream's chat templates on the host"
  prepare_templates "${out}/upstream-core" "${out}/upstream-templates" "${out}/upstream-logs"

  docker start "${container}" >/dev/null || die "Cannot start the run's container ${container:0:12}."
  trap 'docker stop "${container}" >/dev/null' EXIT
  say "Started container ${container:0:12} again"
  docker exec "${container}" rm -rf /gate/upstream-core /gate/upstream-recipes /gate/upstream-templates
  copy_tree "${core_repo}" "${core_base_commit}" /gate/upstream-core
  copy_tree "${recipes_repo}" "${recipes_base_commit}" /gate/upstream-recipes
  copy_templates "${out}/upstream-templates" /gate/upstream-templates

  # Upstream's packages replace the stack's in the same environment, installed the way
  # `uv sync` installed them: the tree under test editable, the others built.
  local -A packages=(
    [core]="-e /gate/upstream-core /gate/upstream-core/heliopause"
    [recipes]="-e /gate/upstream-recipes /gate/upstream-core /gate/upstream-core/heliopause"
  )
  for name in core recipes; do
    suite="${name}-pytest"
    cut -f1,3 "${out}/failures.tsv" | sed -n "s/^${suite}\t//p" >"${out}/${suite}.only"
    [[ -s "${out}/${suite}.only" ]] || continue
    docker exec -i "${container}" bash -c "cat >/gate/${suite}.only" <"${out}/${suite}.only"
    run_suite "${out}/upstream-logs" "${suite}" "cd /gate/upstream-${name} \
      && export FLARE_TEST_TEMPLATE_DIR=/gate/upstream-templates PYTHONPATH=/gate/plugin \
      && : >/gate/${suite}.outcomes \
      && uv pip install --python /gate/${name}/.venv/bin/python --no-deps --reinstall ${packages[${name}]} \
      && mapfile -t files < <(sed 's/::.*//' /gate/${suite}.only | sort -u | while read -r f; do [ ! -e \"\$f\" ] || echo \"\$f\"; done) \
      && { [ \${#files[@]} -gt 0 ] || exit 5; } \
      && /gate/${name}/.venv/bin/python -m pytest \"\${files[@]}\" -q --rootdir . --continue-on-collection-errors \
        -p gate_outcomes --gate-outcomes /gate/${suite}.outcomes --gate-only /gate/${suite}.only"
    # A subset run omits earlier upstream files whose process-level state (env or imports)
    # can cause a full-suite failure on pristine upstream too. When any existing upstream test
    # passed or skipped in subset mode, re-run the full upstream suite once for apples-to-apples
    # comparison; fork-induced pollution still passes on pristine upstream and stays FORK FAILURE.
    if grep -qE '^(passed|skipped)	' "${out}/upstream-logs/${suite}.outcomes" 2>/dev/null; then
      say "Retrying ${suite} full upstream suite for order-dependent failures"
      run_suite "${out}/upstream-logs" "${suite}" "cd /gate/upstream-${name} \
        && export FLARE_TEST_TEMPLATE_DIR=/gate/upstream-templates PYTHONPATH=/gate/plugin \
        && : >/gate/${suite}.outcomes \
        && /gate/${name}/.venv/bin/python -m pytest tests -q --rootdir . --continue-on-collection-errors \
          -p gate_outcomes --gate-outcomes /gate/${suite}.outcomes"
    fi
  done
  for name in "${CRATE_SUITES[@]}"; do
    suite="$(suite_name "${name}")"
    mapfile -t names < <(cut -f1,3 "${out}/failures.tsv" | sed -n "s/^${suite}\t//p" | sort -u)
    [[ ${#names[@]} -gt 0 ]] || continue
    run_suite "${out}/upstream-logs" "${suite}" "cd /gate/upstream-core \
      && export FLARE_TEST_TEMPLATE_DIR=/gate/upstream-templates && ${name} --no-fail-fast -- --exact \"\$@\"" "${names[@]}"
  done

  results upstream "${out}" | tee "${out}/verdicts.txt" || status=$?
  [[ "${status}" -le 1 && -s "${out}/verdicts.txt" ]] || die "Cannot read the results in ${out}/upstream-logs."
  docker rm --force "${container}" >/dev/null
  trap - EXIT
  rm "${out}/container"
  if [[ "${status}" -eq 0 ]]; then
    say "Every failing test also fails on pristine upstream."
  fi
  return "${status}"
}

main() {
  [[ $# -gt 0 ]] || usage
  local mode="$1" image='' core_ref='' recipes_ref='' core_base='' recipes_base='' out=''
  local core_repo recipes_repo
  local -a excepted=()
  shift
  while [[ $# -gt 0 ]]; do
    [[ $# -ge 2 && -n "$2" ]] || usage
    case "$1" in
      --image) image="$2" ;;
      --core) core_ref="$2" ;;
      --recipes) recipes_ref="$2" ;;
      --core-base) core_base="$2" ;;
      --recipes-base) recipes_base="$2" ;;
      --out) out="$(realpath -m -- "$2")" ;;
      --without-template) excepted+=("$2") ;;
      *) usage ;;
    esac
    shift 2
  done
  [[ -n "${out}" ]] || usage
  core_repo="$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
  recipes_repo="$(dirname "${core_repo}")/hyperflare-recipes"
  [[ -d "${recipes_repo}" ]] || die "No recipes clone at ${recipes_repo}."
  case "${mode}" in
    run) run_gate ;;
    upstream) run_upstream ;;
    *) usage ;;
  esac
}

# The whole file is read before anything runs, so editing it cannot change a gate in progress.
main "$@"; exit
