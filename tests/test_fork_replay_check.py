# SPDX-FileCopyrightText: Copyright (c) 2026 Flare community contributors
# SPDX-License-Identifier: Apache-2.0

"""Run the fork's replay check against throwaway repositories and a stand-in cargo."""

from pathlib import Path
import shutil
import subprocess

import pytest


FORK_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "fork"
CHECK = FORK_SCRIPTS / "replay_check.sh"
UPSTREAM = "fn upstream() {}\nfn kept() {}\n"
FORK = "pub(crate) async fn fork_added() {}\n#[test]\nfn fork_test() {}\n"


class Repo:
    """An old base and stack on `old`, and a new base that a test replays onto."""

    def __init__(self, path, helios):
        self.path = path
        self.bin = path.parent / "bin"
        self.bin.mkdir()
        for tool in ("bash", "git", "python3", "realpath", "dirname", "mktemp", "grep", "head", "rm"):
            (self.bin / tool).symlink_to(shutil.which(tool))
        self.stand_in("cargo", f'echo "$@" >> {path.parent}/cargo.log')
        self.stand_in("protoc", "")
        path.mkdir()
        self.git("init", "--quiet", "--initial-branch=main")
        files = {"src/lib.rs": UPSTREAM, "notes.md": "upstream\n"}
        if helios:
            files["helios/Cargo.toml"] = "[package]\n"
        self.old_base = self.commit(files)
        self.git("switch", "--quiet", "-c", "old")
        self.old_tip = self.commit({"src/lib.rs": UPSTREAM + FORK})
        self.git("switch", "--quiet", "main")
        self.new_base = self.commit({"src/other.rs": "fn elsewhere() {}\n"})
        self.git("switch", "--quiet", "-c", "deploy")

    def stand_in(self, name, body):
        (self.bin / name).write_text(f"#!/bin/sh\n{body}\n")
        (self.bin / name).chmod(0o755)

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.path), "-c", "user.name=Replay Tester",
             "-c", "user.email=replay-test@example.com", "-c", "commit.gpgsign=false", *args],
            capture_output=True, text=True, check=True,
        ).stdout.strip()

    def commit(self, files):
        for name, text in files.items():
            (self.path / name).parent.mkdir(parents=True, exist_ok=True)
            (self.path / name).write_text(text)
        self.git("add", "--all")
        self.git("commit", "--quiet", "-m", "change")
        return self.git("rev-parse", "HEAD")

    def check(self, *options, commits=None):
        result = subprocess.run(
            ["bash", str(CHECK), *(commits or (self.old_base, "old", self.new_base, "deploy")), *options],
            cwd=self.path, capture_output=True, text=True,
            env={"PATH": str(self.bin), "HOME": str(self.path.parent), "TMPDIR": str(self.path.parent)},
        )
        result.output = result.stdout + result.stderr
        return result

    @property
    def cargo_calls(self):
        log = self.path.parent / "cargo.log"
        return log.read_text().splitlines() if log.exists() else []


@pytest.fixture
def repo(tmp_path):
    return Repo(tmp_path / "repo", helios=True)


def test_complete_replay_passes_and_compiles_the_helios_tests(repo):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})

    result = repo.check()

    assert result.returncode == 0, result.output
    assert repo.cargo_calls == [
        "test --locked --release --manifest-path helios/Cargo.toml --features runtime-core,server"
        " --target-dir flare-cli/target --no-run"
    ]


def test_repository_without_helios_compiles_nothing(tmp_path):
    repo = Repo(tmp_path / "repo", helios=False)
    repo.commit({"src/lib.rs": UPSTREAM + FORK})

    result = repo.check()

    assert result.returncode == 0, result.output
    assert repo.cargo_calls == []


def test_lost_definitions_fail_until_accepted(repo, tmp_path):
    # A longer name that contains the lost one does not hide the loss.
    repo.commit({"src/lib.rs": UPSTREAM + FORK.replace("fn fork_test(", "fn fork_test_renamed(")})

    result = repo.check()

    assert result.returncode == 1
    assert "src/lib.rs\tfork_test\n" in result.stdout
    assert "\tfork_added\n" not in result.stdout
    assert repo.cargo_calls == []

    accepted = tmp_path / "accepted.txt"
    accepted.write_text("# renamed on purpose\n\nsrc/lib.rs\tfork_test\n")
    assert repo.check("--accept", str(accepted)).returncode == 0


@pytest.mark.parametrize("setting", ["grep.lineNumber=true", "grep.column=true", "color.ui=always"])
def test_git_settings_do_not_hide_a_lost_definition(repo, setting):
    repo.commit({"src/lib.rs": UPSTREAM + FORK.replace("fn fork_test() {}\n", "")})
    repo.git("config", *setting.split("="))

    result = repo.check()

    assert result.returncode == 1
    assert "src/lib.rs\tfork_test\n" in result.stdout


def test_unreadable_tree_is_not_a_pass(repo):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})
    repo.git("switch", "--quiet", "old")
    repo.commit({"src/fork.rs": "fn only_here() {}\n"})
    blob = repo.git("rev-parse", "old:src/fork.rs")
    repo.git("switch", "--quiet", "deploy")
    (repo.path / ".git/objects" / blob[:2] / blob[2:]).unlink()

    assert repo.check().returncode == 2


def test_definition_that_moved_to_another_file_is_not_lost(repo):
    repo.commit({"src/lib.rs": UPSTREAM, "src/moved.rs": FORK})

    result = repo.check()

    assert result.returncode == 0, result.output
    assert "src/lib.rs: 3 of 3\n" in result.stdout


def test_removed_upstream_line_fails_until_accepted(repo, tmp_path):
    repo.commit({"src/lib.rs": UPSTREAM.replace("fn kept() {}\n", "") + FORK})

    result = repo.check()

    assert result.returncode == 1
    assert "src/lib.rs\tfn kept() {}\n" in result.stdout

    accepted = tmp_path / "accepted.txt"
    accepted.write_text("src/lib.rs\tfn kept() {}\n")
    assert repo.check("--accept", str(accepted)).returncode == 0


def test_upstream_line_the_old_stack_also_removed_is_not_reported(repo):
    repo.git("switch", "--quiet", "old")
    repo.commit({"src/lib.rs": UPSTREAM.replace("fn kept() {}\n", "") + FORK})
    repo.git("switch", "--quiet", "deploy")
    repo.commit({"src/lib.rs": UPSTREAM.replace("fn kept() {}\n", "") + FORK})

    assert repo.check().returncode == 0


def test_missing_fork_lines_are_counted_and_listed_in_the_details_file(repo, tmp_path):
    repo.git("switch", "--quiet", "old")
    repo.commit({"src/fork.rs": "const FORK_LIMIT: u32 = 7;\nconst FORK_FLOOR: u32 = 1;\n"})
    repo.git("switch", "--quiet", "deploy")
    repo.commit({"src/lib.rs": UPSTREAM + FORK, "src/fork.rs": "const FORK_FLOOR: u32 = 1;\n"})
    details = tmp_path / "details.txt"

    result = repo.check("--details", str(details))

    assert result.returncode == 0, result.output
    assert "src/fork.rs: 1 of 2\n" in result.stdout
    assert details.read_text() == "src/fork.rs\tconst FORK_LIMIT: u32 = 7;\n"


@pytest.mark.parametrize("marker", ["<<<<<<< HEAD", "||||||| parent of 1234567", ">>>>>>> 1234567"])
def test_conflict_marker_on_the_tip_fails(repo, marker):
    repo.commit({"src/lib.rs": UPSTREAM + FORK, "notes.md": f"upstream\n{marker}\n"})

    result = repo.check()

    assert result.returncode == 1
    assert "conflict marker on the new tip: notes.md\n" in result.stdout


def test_patch_branch_with_markers_outside_a_clean_tip_is_named(repo):
    repo.git("switch", "--quiet", "-c", "patch/03-topic")
    repo.commit({"src/lib.rs": UPSTREAM + "<<<<<<< HEAD\n" + FORK})
    repo.git("switch", "--quiet", "deploy")
    repo.commit({"src/lib.rs": UPSTREAM + FORK})

    result = repo.check()

    assert result.returncode == 1
    assert "conflict marker on patch/03-topic: src/lib.rs\n" in result.stdout
    assert "patch branch outside the new tip: patch/03-topic" in result.stdout


def test_old_stack_merged_back_fails_but_another_merge_does_not(repo):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})
    repo.git("switch", "--quiet", "-c", "topic")
    repo.commit({"src/topic.rs": "fn topic() {}\n"})
    repo.git("switch", "--quiet", "deploy")
    repo.git("merge", "--quiet", "--no-ff", "-m", "merge topic", "topic")

    result = repo.check()
    assert result.returncode == 0, result.output
    assert "Merge commits above the new base: 1 " in result.stdout

    repo.git("merge", "--quiet", "-s", "ours", "-m", "merge the old stack", "old")
    result = repo.check()
    assert result.returncode == 1
    assert f"old stack in the new history: {repo.old_tip[:12]}" in result.stdout


def test_helios_compile_failure_fails_and_shows_the_error(repo):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})
    repo.stand_in("cargo", "echo 'error[E0425]: cannot find value `x`' >&2; exit 101")

    result = repo.check()

    assert result.returncode == 1
    assert "error[E0425]: cannot find value `x`" in result.stdout


def test_compile_needs_the_tip_checked_out_unchanged_and_protoc(repo):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})

    (repo.path / "src/lib.rs").write_text("edited\n")
    result = repo.check()
    assert (result.returncode, "Tracked changes present" in result.stderr) == (2, True)
    repo.git("checkout", "--quiet", "--", ".")

    (repo.bin / "protoc").unlink()
    result = repo.check()
    assert (result.returncode, "needs protoc" in result.stderr) == (2, True)

    repo.git("switch", "--quiet", "main")
    result = repo.check()
    assert (result.returncode, "HEAD is another commit" in result.stderr) == (2, True)
    assert repo.cargo_calls == []


def test_impossible_comparisons_exit_2(repo, tmp_path):
    repo.commit({"src/lib.rs": UPSTREAM + FORK})
    old_base, new_base = repo.old_base, repo.new_base

    for commits, message in (
        ((old_base, "old", old_base, "deploy"), "Both bases are"),
        ((old_base, "old", new_base, "old"), "new base"),
        ((old_base, "old", new_base, new_base), "there is no new stack"),
        (("old", old_base, new_base, "deploy"), "is not an ancestor of the old tip"),
        ((old_base, old_base, new_base, "deploy"), "there is no old stack"),
        ((old_base, "no-such-branch", new_base, "deploy"), "Cannot resolve 'no-such-branch'"),
        ((old_base, "old", new_base), "Usage:"),
    ):
        result = repo.check(commits=commits)
        assert (result.returncode, message in result.stderr) == (2, True), result.output

    malformed = tmp_path / "accepted.txt"
    malformed.write_text("src/lib.rs fork_test\n")
    for accept in (malformed, tmp_path / "absent.txt"):
        assert repo.check("--accept", str(accept)).returncode == 2
