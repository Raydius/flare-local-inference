# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0

"""Run the fork's gate against throwaway forks with stand-in docker, uv and cargo commands.

The stand-in container executes the gate's own shell commands on the host with `/gate`
mapped to a temporary directory, so pytest, the outcome plugin and git are real.
"""

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "scripts" / "fork" / "gate.sh"
TEMPLATE = "{{ messages }}"
MUSE_SPARK = "helios/tests/fixtures/templates/muse_spark/chat_template.patch.json"
HELIOS_BINARY = "/tmp/gate-target/release/build/flare-helios/aadb8535e0861378/out/flare_helios-aadb8535e0861378"
PASSING = """\
     Running unittests src/lib.rs (/target/release/deps/crate-aadb8535e0861378)

running 1 test
test tests::works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

"""
# Lines of a Helios test run: progress output between results, and the summaries of child test
# processes, which look like the target's own.
HELIOS_FAILING = f"""\
    Finished `release` profile [optimized] target(s) in 2m 00s
     Running unittests src/lib.rs ({HELIOS_BINARY})

running 5 tests
[ PENDING  ] Publish rank 0 data.  0.0s
test core::protection::tests::later_compressed_chunks_are_authenticated_before_decode ... ok
test engram::reader::tests::warm_rows_avoid_disk_and_failed_misses_never_enter_the_cache ... FAILED
[    OK    ] Compress and publish rank 0 executables.  33 plaintext bytes  0.0s
test engram::reader::tests::shared_process::independent_replicas_share_after_publisher_exit ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 3260 filtered out; finished in 0.01s

test engram::shared_resident::tests::oversized_socket_directory_is_rejected_at_startup ... ok
test async_transfer::io_backend::tests::uring_cancel_and_drain_bounds_wait_with_timespec ... FAILED

failures:

---- async_transfer::io_backend::tests::uring_cancel_and_drain_bounds_wait_with_timespec stdout ----

thread 'async_transfer::io_backend::tests::uring_cancel_and_drain_bounds_wait_with_timespec' (15893) panicked at src/async_transfer/io_backend.rs:658:68:
create pipe io_uring: Os {{ code: 1, kind: PermissionDenied, message: "Operation not permitted" }}


failures:
    async_transfer::io_backend::tests::uring_cancel_and_drain_bounds_wait_with_timespec
    engram::reader::tests::warm_rows_avoid_disk_and_failed_misses_never_enter_the_cache

test result: FAILED. 3 passed; 2 failed; 0 ignored; 0 measured; 0 filtered out; finished in 15.72s

error: test failed, to rerun pass `--lib`
"""
COMPILE_FAILURE = """\
error: could not compile `flare-helios` (lib test) due to 14 previous errors; 7 warnings emitted
warning: build failed, waiting for other jobs to finish...
"""
URING, WARM_ROWS = (
    "async_transfer::io_backend::tests::uring_cancel_and_drain_bounds_wait_with_timespec",
    "engram::reader::tests::warm_rows_avoid_disk_and_failed_misses_never_enter_the_cache",
)

DOCKER = '''
import json, os, subprocess, sys
from pathlib import Path
state = Path({state!r})
args = sys.argv[1:]
with open(state / "docker.log", "a") as log:
    log.write(json.dumps(args) + "\\n")
inside = lambda text: text.replace("/gate/", f"{{state}}/gate/")
if args[:2] == ["image", "inspect"]:
    labels = json.loads((state / "labels.json").read_text())
    print(next(value for name, value in labels.items() if name in args[3]))
elif args[0] == "run":
    print("0123456789abcdef")
elif args[0] == "cp":
    subprocess.run(["tar", "-x", "-C", inside(args[2].partition(":")[2] + "/")], check=True)
elif args[0] == "exec":
    command = args[3:] if args[1] == "-i" else args[2:]
    sys.exit(subprocess.run([inside(a) for a in command], env={{
        "PATH": f"{{state}}/container-bin", "HOME": f"{{state}}/container-home"}}).returncode)
'''
HOST_UV = '''
import os, sys
assert sys.argv[1:6] == ["run", "--no-project", "--with", "huggingface-hub==1.33.0", "python"]
os.environ["PYTHONPATH"] = {state!r}
os.execv(sys.executable, [sys.executable, "-S", *sys.argv[6:]])
'''
# Stands in for the Hugging Face client under the repository's own prepare_templates.py.
HUB = '''
from pathlib import Path
state = Path(__file__).parent

class GatedRepoError(Exception):
    pass

GatedRepoError.__module__ = "huggingface_hub.errors"

def hf_hub_download(repository, filename, revision, cache_dir):
    with open(state / "downloads.log", "a") as log:
        log.write(f"{repository} {filename} {revision}\\n")
    if repository in ("lab/gated-model", "meta-models/Muse-Spark-Open-816B-A42B-NVFP4"):
        raise GatedRepoError("403 Client Error. (Request ID: 1)")
    return state / "template.jinja"
'''
CONTAINER_UV = '''
import sys
from pathlib import Path
if sys.argv[1] == "sync":
    python = Path(".venv/bin/python")
    python.parent.mkdir(parents=True)
    python.write_text(f'#!/bin/sh\\nexec {{sys.executable}} "$@"\\n')
    python.chmod(0o755)
else:
    with open({state!r} + "/installs.log", "a") as log:
        log.write(" ".join(sys.argv[1:]) + "\\n")
'''
CARGO = '''
import json, os, sys
from pathlib import Path
state = Path({state!r})
crate = sys.argv[sys.argv.index("--manifest-path") + 1].removesuffix("/Cargo.toml").replace("/", "-")
tree = Path.cwd().name
with open(state / "cargo.log", "a") as log:
    log.write(json.dumps([tree, *sys.argv[1:]]) + "\\n")
output = state / f"{{tree}}-{{crate}}.txt"
status, _, text = output.read_text().partition("\\n") if output.exists() else ("0", "", {passing!r})
sys.stdout.write(text)
sys.exit(int(status))
'''
CORE_TESTS = '''
import pytest

@pytest.mark.parametrize("text", ["two words", "one"])
def test_shared(text):
    assert text == "one"

def test_passes_upstream():
    assert STACK == "upstream"

@pytest.mark.skipif(STACK == "upstream", reason="fork only")
def test_skipped_upstream():
    assert False
'''
RECIPE_TESTS = '''
import os
import pytest

def template(recipe):
    path = f"{os.environ['FLARE_TEST_TEMPLATE_DIR']}/{recipe}/chat_template.jinja"
    return open(path).read()

@pytest.mark.parametrize("recipe", ["open", "gated"])
def test_template(recipe):
    assert template(recipe)
'''
RUST_TEMPLATE_TESTS = '''
#[cfg(test)]
mod tests {
    #[test]
    fn gated_template_renders() {
        crate::template_fixtures::template("gated", "chat_template");
    }

    #[test]
    fn open_template_renders() {
        crate::template_fixtures::template("open", "chat_template");
    }
}
'''


def executable(path, body, interpreter=f"{sys.executable} -S"):
    path.write_text(f"#!{interpreter}\n{body}")
    path.chmod(0o755)


def template_fixture(repository):
    digest = hashlib.sha256(TEMPLATE.encode()).hexdigest()
    return json.dumps({
        "source": {"repository": repository, "revision": "4239e4db", "filename": "chat_template.jinja"},
        "source_sha256": digest, "result_sha256": digest, "insertions": []})


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Gate Tester",
         "-c", "user.email=gate-test@example.com", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True,
    ).stdout.strip()


def commit(repo, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    git(repo, "add", "--all")
    git(repo, "commit", "--quiet", "-m", "change")
    return git(repo, "rev-parse", "HEAD")


class Gate:
    def __init__(self, tmp_path):
        self.state = tmp_path / "state"
        self.out = tmp_path / "out"
        self.core = tmp_path / "flare"
        self.recipes = tmp_path / "hyperflare-recipes"
        self.bin = tmp_path / "bin"
        self.container_bin = self.state / "container-bin"
        for directory in (self.core, self.recipes, self.bin, self.container_bin,
                          self.state / "gate", self.state / "container-home"):
            directory.mkdir(parents=True)
        for repo in (self.core, self.recipes):
            git(repo, "init", "--quiet", "--initial-branch=main")
        templates = "helios/tests/fixtures/templates"
        self.core_base = commit(self.core, {
            **{f"{templates}/{recipe}/chat_template.patch.json":
               template_fixture(f"lab/{recipe}-model") for recipe in ("open", "gated")},
            f"{templates}/tracked/chat_template.jinja": "tracked",
            "helios/src/frontend.rs": RUST_TEMPLATE_TESTS,
            "selene-manager/deploy/seccomp-io-uring.json": "{}",
            "tests/frontend/prepare_templates.py": (ROOT / "tests/frontend/prepare_templates.py").read_text(),
            "tests/test_core.py": 'STACK = "upstream"\n' + CORE_TESTS,
        })
        self.recipes_base = commit(self.recipes, {"tests/test_recipes.py": "def test_recipes():\n    pass\n"})
        self.recipes_tip = commit(self.recipes, {
            "uv.lock": '[[package]]\nname = "ignition"\nversion = "0.1.0"\n'
                       'source = { git = "https://example.com/flare.git?rev=1#1" }\n\n',
            "tests/test_recipes.py": RECIPE_TESTS})
        self.commit_core({
            "tests/test_core.py": 'STACK = "fork"\n' + CORE_TESTS
            + "\ndef test_only_the_fork_has():\n    assert False\n"})
        state = {"state": str(self.state), "passing": PASSING}
        executable(self.bin / "docker", DOCKER.format(**state))
        executable(self.bin / "uv", HOST_UV.format(**state))
        (self.state / "huggingface_hub.py").write_text(HUB)
        (self.state / "template.jinja").write_text(TEMPLATE)
        executable(self.container_bin / "uv", CONTAINER_UV.format(**state))
        executable(self.container_bin / "cargo", CARGO.format(**state))
        # Stands in for the memlock and io_uring probe.
        executable(self.container_bin / "python3", f"cat {self.state}/refused 2>/dev/null; true", "/bin/sh")
        for tool in ("zstd", "protoc"):
            executable(self.container_bin / tool, "", "/bin/sh")
        for tool in ("bash", "cat", "git", "mkdir", "rm", "sed", "sort"):
            (self.container_bin / tool).symlink_to(shutil.which(tool))

    def commit_core(self, files):
        self.core_tip = commit(self.core, files)
        (self.state / "labels.json").write_text(json.dumps({
            "org.opencontainers.image.revision": self.core_tip,
            "org.flare.recipes.revision": self.recipes_tip}))

    def cargo_output(self, tree, crate, status, text):
        (self.state / f"{tree}-{crate}.txt").write_text(f"{status}\n{text}")

    def call(self, *args):
        result = subprocess.run(
            ["bash", str(GATE), *args, "--out", str(self.out)], cwd=self.core, capture_output=True, text=True,
            env={"PATH": f"{self.bin}:/usr/bin:/bin", "HOME": str(self.state)},
        )
        result.output = result.stdout + result.stderr
        return result

    def run(self, *without, core="main"):
        return self.call("run", "--image", "local/image", "--core", core, "--recipes", "main",
                         *(a for name in without for a in ("--without-template", name)))

    def upstream(self):
        return self.call("upstream", "--core-base", self.core_base, "--recipes-base", self.recipes_base)

    def log(self, name):
        path = self.state / name
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def docker_calls(self, command):
        return [call for call in self.log("docker.log") if call[0] == command]


@pytest.fixture
def gate(tmp_path):
    return Gate(tmp_path)


def test_failures_are_compared_with_upstream_by_name(gate):
    gate.cargo_output("core", "helios", 101, HELIOS_FAILING)
    gate.cargo_output("upstream-core", "helios", 101, f"""\
     Running unittests src/lib.rs ({HELIOS_BINARY})

running 2 tests
test {WARM_ROWS} ... ignored, needs a disk
test {URING} ... FAILED

failures:

failures:
    {URING}

test result: FAILED. 0 passed; 1 failed; 1 ignored; 0 measured; 3259 filtered out; finished in 0.01s
""")

    result = gate.run("gated")

    assert result.returncode == 1, result.output
    # Three tests passed; one of them may be the listed test of the excepted template.
    assert "helios: 2 passed, 2 failed, 0 skipped\n" in result.stdout
    assert "SUITE ERROR" not in result.stdout
    assert "core-pytest: 1 passed, 4 failed, 0 skipped\n" in result.stdout
    assert (gate.out / "logs/helios.log").read_text() == HELIOS_FAILING
    assert (gate.out / "logs/helios.status").read_text() == "101\n"
    assert gate.docker_calls("rm") == [] and len(gate.docker_calls("stop")) == 1

    result = gate.upstream()

    assert result.returncode == 1, result.output
    verdicts = [line for line in result.stdout.splitlines() if line.startswith(("upstream failure", "FORK"))]
    assert sorted(verdicts) == [
        "FORK FAILURE: core-pytest tests/test_core.py::test_only_the_fork_has (does not exist on upstream)",
        "FORK FAILURE: core-pytest tests/test_core.py::test_passes_upstream (passes on upstream)",
        "FORK FAILURE: core-pytest tests/test_core.py::test_skipped_upstream (is skipped on upstream)",
        f"FORK FAILURE: helios src/lib.rs {WARM_ROWS} (is skipped on upstream)",
        "upstream failure: core-pytest tests/test_core.py::test_shared[two words]",
        f"upstream failure: helios src/lib.rs {URING}",
    ]
    # Only the failing suites and names ran, in the first container, which is then removed.
    upstream_calls = [call for call in gate.log("cargo.log") if call[0] == "upstream-core"]
    assert [call[-4:] for call in upstream_calls] == [["--", "--exact", URING, WARM_ROWS]]
    assert len(gate.docker_calls("run")) == 1
    assert len(gate.docker_calls("rm")) == 1
    installs = (gate.state / "installs.log").read_text().splitlines()
    assert len(installs) == 1
    assert "--no-deps --reinstall -e " in installs[0] and installs[0].endswith("/gate/upstream-core/heliopause")


def test_failures_upstream_shares_do_not_block(gate):
    gate.cargo_output("core", "helios", 101, HELIOS_FAILING)
    gate.cargo_output("upstream-core", "helios", 101, HELIOS_FAILING)
    tests = 'STACK = "upstream"\n' + CORE_TESTS
    gate.commit_core({"tests/test_core.py": tests})
    assert gate.run("gated").returncode == 1

    result = gate.upstream()

    assert result.returncode == 0, result.output
    assert result.stdout.count("upstream failure: ") == 3


@pytest.mark.parametrize("status, output, message", [
    (101, COMPILE_FAILURE, "cargo exited 101 before any test target ran"),
    (101, HELIOS_FAILING.replace("3 passed; 2 failed", "2 passed; 3 failed"), "reports 3 failed tests but names 2"),
    # The target crashed after a child process printed its own passing summary.
    (101, HELIOS_FAILING.partition("test engram::shared_resident")[0], "ended without its own summary"),
    (101, HELIOS_FAILING.partition("test core::protection")[0], "ended without a summary"),
    (101, PASSING, "cargo exited 101 with 0 failing test names"),
])
def test_suite_that_does_not_report_its_tests_is_a_suite_error(gate, status, output, message):
    gate.cargo_output("core", "helios", status, output)

    result = gate.run("gated")

    assert result.returncode == 1
    assert "SUITE ERROR: helios: " in result.stdout and message in result.stdout

    # The error still blocks after every failing test proved to be upstream's.
    result = gate.upstream()
    assert result.returncode == 1
    assert "SUITE ERROR: helios: " in result.stdout


def test_pytest_that_does_not_finish_is_a_suite_error(gate):
    executable(gate.container_bin / "uv", "import sys; sys.exit(2)")

    result = gate.run("gated")

    assert result.returncode == 1
    assert "SUITE ERROR: core-pytest: pytest exited 2 with no failing test names" in result.stdout


def test_module_that_does_not_import_is_a_named_failure_beside_the_other_tests(gate):
    gate.commit_core({"tests/test_broken.py": "import no_such_module\n"})

    result = gate.run("gated")

    assert "core-pytest\t\ttests/test_broken.py\n" in (gate.out / "failures.tsv").read_text()
    assert "core-pytest: 1 passed, 5 failed" in result.stdout


def test_missing_template_stops_the_gate_and_is_named(gate):
    result = gate.run()

    assert result.returncode == 2
    assert "missing chat template: recipe gated, repository lab/gated-model, GatedRepoError\n" in result.stdout
    assert "recipe open" not in result.stdout
    assert gate.docker_calls("run") == []


def test_muse_spark_template_comes_from_the_pinned_public_copy_in_both_modes(gate):
    # Upstream's fixture names the gated repository too.
    git(gate.core, "switch", "--quiet", "-c", "upstream", gate.core_base)
    gate.core_base = commit(gate.core, {MUSE_SPARK: template_fixture("meta-models/Muse-Spark-Open-816B-A42B-NVFP4")})
    git(gate.core, "switch", "--quiet", "main")
    gate.commit_core({MUSE_SPARK: template_fixture("meta-models/Muse-Spark-Open-816B-A42B-NVFP4")})
    public = "RedHatAI/Muse-Spark-Open-816B-A42B-MXFP4xFP8", "8b3dab841c177e8a0ad5bd1a74c93b1872eff2a9"

    for result, prepared in ((gate.run("gated"), "templates"), (gate.upstream(), "upstream-templates")):
        assert f"chat template muse_spark: chat_template.jinja from {public[0]} at {public[1]}, a public copy of" \
               in result.stdout, result.output
        assert (gate.out / prepared / "muse_spark/chat_template.jinja").read_text() == TEMPLATE
        assert "missing chat template" not in result.stdout

    downloads = (gate.state / "downloads.log").read_text().splitlines()
    assert [d for d in downloads if "Muse" in d] == [f"{public[0]} chat_template.jinja {public[1]}"] * 2


def test_changed_template_stops_the_gate_with_both_hashes(gate):
    gate.commit_core({MUSE_SPARK: template_fixture("meta-models/Muse-Spark-Open-816B-A42B-NVFP4")})
    (gate.state / "template.jinja").write_text("changed")

    result = gate.run("gated", "open")

    assert result.returncode == 2
    (line,) = [line for line in result.stdout.splitlines() if line.startswith("missing chat template")]
    assert "recipe muse_spark, repository RedHatAI/" in line
    assert f"its SHA-256 is {hashlib.sha256(b'changed').hexdigest()}" in line
    assert f"the patch applies to {hashlib.sha256(TEMPLATE.encode()).hexdigest()}" in line
    assert "replace the commit in PUBLIC_COPIES of gate.sh" in line
    assert gate.docker_calls("run") == []


def test_tests_of_an_excepted_template_are_not_run_and_never_passed(gate):
    result = gate.run("gated")

    assert "NOT RUN: helios helios/src/frontend.rs gated_template_renders\n" in result.stdout
    assert "open_template_renders" not in result.stdout
    assert "NOT RUN: recipes-pytest tests/test_recipes.py::test_template[gated]\n" in result.stdout
    # Helios reported one pass, which the listed test may be.
    assert "helios: 0 passed, 0 failed, 0 skipped\n" in result.stdout
    assert "recipes-pytest: 1 passed, 0 failed, 0 skipped\n" in result.stdout
    assert "gated" not in (gate.out / "failures.tsv").read_text()


def test_failing_test_of_an_excepted_template_is_not_run(gate):
    name = "frontend::tests::gated_template_renders"
    gate.cargo_output("core", "helios", 101, f"""\
     Running unittests src/lib.rs ({HELIOS_BINARY})

running 1 test
test {name} ... FAILED

failures:

failures:
    {name}

test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s
""")

    result = gate.run("gated")

    assert "helios: 0 passed, 0 failed, 0 skipped\n" in result.stdout
    assert "SUITE ERROR" not in result.stdout
    assert name not in (gate.out / "failures.tsv").read_text()


def test_exception_must_name_a_fetched_template(gate):
    for name in ("tracked", "no-such-recipe"):
        result = gate.run(name)
        assert (result.returncode, f"--without-template {name}:" in result.stderr) == (2, True)
        shutil.rmtree(gate.out)


def test_image_built_from_other_commits_is_refused(gate):
    result = gate.run("gated", core=gate.core_base)

    assert result.returncode == 2
    assert f"org.opencontainers.image.revision={gate.core_tip}, not {gate.core_base}" in result.stderr
    assert gate.docker_calls("run") == []


@pytest.mark.parametrize("item", ["zstd", "cargo", "uv", "protoc", "python3", "memlock", "io_uring"])
def test_container_that_lacks_an_item_stops_before_any_suite(gate, item):
    if (gate.container_bin / item).exists():
        (gate.container_bin / item).unlink()
    else:
        (gate.state / "refused").write_text(f"{item}\n")

    result = gate.run("gated")

    assert result.returncode == 2
    assert f"The container lacks: {item}." in result.stderr
    assert not list((gate.out / "logs").glob("*.status"))
    assert len(gate.docker_calls("rm")) == 1


def test_container_settings(gate):
    gate.run("gated")

    (started,) = gate.docker_calls("run")
    arguments = " ".join(started)
    for setting in ("--ulimit memlock=-1:-1", "--shm-size 8g", "--memory 14g",
                    f"--security-opt seccomp={gate.out}/core/selene-manager/deploy/seccomp-io-uring.json"):
        assert setting in arguments
    assert not {"--gpus", "--volume", "-v", "--mount"} & set(started)


def test_crate_suites_are_the_commands_agents_md_lists(gate):
    gate.run("gated")

    listed = re.findall(r"^cargo (test .+)$", (ROOT / "AGENTS.md").read_text(), re.MULTILINE)
    assert [" ".join(call[1:]) for call in gate.log("cargo.log")] == [f"{c} --no-fail-fast" for c in listed]
    assert len(listed) == 7


def test_every_template_use_in_helios_resolves_to_a_test(gate):
    """Except every recipe of this repository's own Helios sources; each file that reads a
    prepared template must then list a test."""
    shutil.rmtree(gate.core / "helios")
    shutil.copytree(ROOT / "helios/src", gate.core / "helios/src")
    shutil.copytree(ROOT / "helios/tests", gate.core / "helios/tests")
    gate.commit_core({})
    recipes = {p.parent.name for p in (ROOT / "helios/tests/fixtures/templates").glob("*/*.patch.json")}

    result = gate.run(*sorted(recipes))

    users = {str(path.relative_to(ROOT)) for path in (ROOT / "helios").rglob("*.rs")
             if re.search(r"template_fixtures::(?:path|template)\(", path.read_text())}
    listed = {line.split("\t")[0] for line in (gate.out / "not-run-rust.tsv").read_text().splitlines()}
    assert users and users == listed, result.output


def test_order_dependent_upstream_pollution_retries_full_upstream_suite(gate):
    polluter = 'import os\ndef test_leaks_env():\n    os.environ["GATE_LEAKED_FLAG"] = "1"\n'
    victim = 'import os\ndef test_victim():\n    assert os.environ.get("GATE_LEAKED_FLAG") != "1"\n'
    fork_polluter = 'import os\ndef test_fork_leaks():\n    os.environ["GATE_FORK_FLAG"] = "1"\n'
    fork_victim = 'import os\ndef test_fork_victim():\n    assert os.environ.get("GATE_FORK_FLAG") != "1"\n'

    git(gate.core, "switch", "--quiet", "-c", "upstream", gate.core_base)
    gate.core_base = commit(gate.core, {
        "tests/test_core.py": "def test_ok():\n    pass\n",
        "tests/test_a_upstream_polluter.py": polluter,
        "tests/test_z_upstream_victim.py": victim,
        "tests/test_z_fork_victim.py": fork_victim,
    })
    git(gate.core, "switch", "--quiet", "main")
    gate.commit_core({
        "tests/test_core.py": "def test_ok():\n    pass\n",
        "tests/test_a_upstream_polluter.py": polluter,
        "tests/test_a_fork_polluter.py": fork_polluter,
        "tests/test_z_upstream_victim.py": victim,
        "tests/test_z_fork_victim.py": fork_victim,
    })

    assert gate.run("gated").returncode == 1
    result = gate.upstream()

    assert result.returncode == 1, result.output
    verdicts = [line for line in result.stdout.splitlines() if line.startswith(("upstream failure", "FORK"))]
    assert sorted(verdicts) == [
        "FORK FAILURE: core-pytest tests/test_z_fork_victim.py::test_fork_victim (passes on upstream)",
        "upstream failure: core-pytest tests/test_z_upstream_victim.py::test_victim",
    ]
