#!/usr/bin/env python3
"""Fork-line survival sweep for base moves (openspec/lessons.md#clean-merge-silently-drops-fork-edits).

Every line the fork added between the old base and its replayed tip must survive
on the same path at the new replayed tip. Byte-equality checks exclude
upstream-touched paths, so this sweep checks the both-sides-rewrote overlap
(`old_base..old_tip` intersected with `old_base..new_base`) or an explicit
`--paths` list. Reports candidates; each needs a triage decision (a line
upstream legitimately removed is not a defect). Usage:

  fork_line_survival.py --repo DIR --old-base SHA --old-tip SHA --new-tip SHA [--new-base SHA] [--paths p1 p2]
"""
import argparse, subprocess, sys, re


def git(repo, *args, check=True):
    r = subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True)
    if check and r.returncode:
        raise subprocess.CalledProcessError(r.returncode, r.args)
    return r.stdout


def path_exists_at(repo, rev, path):
    r = subprocess.run(
        ['git', '-C', repo, 'cat-file', '-e', f'{rev}:{path}'],
        capture_output=True,
        text=True,
    )
    return r.returncode == 0


def added_lines(repo, base, tip, path):
    d = git(repo, 'diff', f'{base}..{tip}', '--', path)
    out = []
    for line in d.splitlines():
        if line.startswith('+') and not line.startswith('+++'):
            t = line[1:]
            if t.strip():
                out.append(t)
    return out


NAME_RE = re.compile(
    r'\b(?:[a-z][a-z0-9]*_[a-z0-9_]+|[A-Z][a-zA-Z0-9]*[a-z][a-zA-Z0-9]*_[a-zA-Z0-9]*|[A-Z][a-z]+(?:[A-Z][a-z]+)+|[A-Z][A-Z0-9_]{2,})\b'
)


def names_added(repo, base, tip, path):
    """Fork-introduced code identifiers on a source path (skip docs/markup)."""
    if not path.endswith(('.py', '.rs', '.proto', '.toml')):
        return []
    d = git(repo, 'diff', f'{base}..{tip}', '--', path)
    added = [l[1:] for l in d.splitlines() if l.startswith('+') and not l.startswith('+++')]
    removed_any = {l[1:].strip() for l in d.splitlines() if l.startswith('-') and not l.startswith('---')}
    old = git(repo, 'show', f'{base}:{path}', check=False) if path_exists_at(repo, base, path) else ''
    cands = set()
    for l in added:
        for n in NAME_RE.findall(l):
            if n not in old and n not in removed_any and len(n) > 5:
                cands.add(n)
    return sorted(cands)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--old-base', required=True)
    ap.add_argument('--old-tip', required=True)
    ap.add_argument('--new-base', default='base/current',
                    help='New upstream base ref (default: base/current)')
    ap.add_argument('--new-tip', required=True)
    ap.add_argument('--paths', nargs='*')
    a = ap.parse_args()

    old_changed = set(git(a.repo, 'diff', '--name-only', f'{a.old_base}..{a.old_tip}').split())
    upstream_changed = set(git(a.repo, 'diff', '--name-only', f'{a.old_base}..{a.new_base}').split())
    overlap = old_changed & upstream_changed
    scan_paths = sorted(set(a.paths)) if a.paths else sorted(overlap)

    dropped_total = 0
    for p in scan_paths:
        # A file deleted by the fork at old_tip has no fork-added lines to survive.
        if not path_exists_at(a.repo, a.old_tip, p):
            continue
        fork_added = added_lines(a.repo, a.old_base, a.old_tip, p)
        fork_names = names_added(a.repo, a.old_base, a.old_tip, p)
        if not fork_added and not fork_names:
            continue
        if not path_exists_at(a.repo, a.new_tip, p):
            print(f'{p}: MISSING FILE at new tip')
            dropped_total += 1
            continue
        head = git(a.repo, 'show', f'{a.new_tip}:{p}')
        head_lines = set(head.splitlines())
        missing = [l for l in fork_added if l not in head_lines]
        if missing:
            print(f'{p}: {len(missing)} dropped fork line(s):')
            for l in missing[:12]:
                print(f'    {l[:140]}')
            dropped_total += len(missing)
        for n in fork_names:
            if n not in head:
                print(f'{p}: fork name {n} absent at tip')
                dropped_total += 1

    scope_label = f'{len(scan_paths)} requested paths' if a.paths else (
        f'{len(overlap)} both-sides paths ({len(old_changed - upstream_changed)} fork-only paths byte-checked separately)'
    )
    print(f'sweep: {dropped_total} candidate drops across {scope_label}')
    sys.exit(1 if dropped_total else 0)


if __name__ == '__main__':
    main()
