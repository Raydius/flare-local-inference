#!/usr/bin/env python3
"""Fork-line survival sweep for base moves (openspec/lessons.md#clean-merge-silently-drops-fork-edits).

Every line the fork added between the old base and its replayed tip must survive
on the same path at the new replayed tip. Byte-equality checks exclude
upstream-touched paths, so this sweep checks the both-sides-rewrote overlap
(`old_base..old_tip` intersected with `old_base..new_base`) or an explicit
`--paths` list. Reports candidates; each needs a triage decision (a line
upstream legitimately removed is not a defect). Usage:

  fork_line_survival.py --repo DIR --old-base SHA --old-tip SHA --new-tip SHA [--new-base SHA] [--paths p1 p2]
  fork_line_survival.py ... --summary [--accept FILE] [--details FILE]

`--summary` prints the short report `replay_check.sh` acts on and compares every
fork-changed path. Two kinds of finding fail it, each printed as
`<path><TAB><line or name>`: a definition the fork added that the new tip has
nowhere in its tree, and an upstream line the new stack removes that the old
stack did not. `--accept` names a file of reviewed findings in that same form;
its blank lines and lines starting with `#` are ignored. Other missing fork lines
print as one count per file, and `--details` receives each of them. Exit status:
0 nothing found, 1 findings, 2 the comparison could not be made.
"""
import argparse, subprocess, sys, re
from collections import Counter


def git(repo, *args, check=True):
    r = subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True, errors='replace')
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


DEFINITIONS = {
    '.rs': re.compile(
        r'^\s*(?:#\[[^\]]*\]\s*)*'
        r'(?:(?:pub(?:\([^)]*\))?|async|const|default|unsafe|extern(?:\s+"[^"]*")?)\s+)*'
        r'(?:fn|struct|enum|trait|mod)\s+(?:r#)?([A-Za-z_]\w*)'
    ),
    '.py': re.compile(r'^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)'),
}
# Prose, records, locks and generated code: a replay regenerates or rewrites these.
NOT_COMPARED = ('openspec/', '*.md', '*.txt', '*.json', '*.jsonl', 'uv.lock', '*_pb2.py')


def definitions(repo, rev):
    """Map each Rust and Python definition name in the tree at `rev` to the first file defining it."""
    command = ['git', '-C', repo, 'grep', '--no-color', '--no-line-number', '--no-column', '-zE',
               r'(def|class|fn|struct|enum|trait|mod)[[:space:]]', rev, '--', '*.rs', '*.py']
    found = subprocess.run(command, capture_output=True, text=True, errors='replace')
    if found.returncode > 1:  # 1 means that no line matched.
        raise subprocess.CalledProcessError(found.returncode, command)
    names = {}
    for entry in found.stdout.split('\n'):
        location, _, line = entry.partition('\0')
        path = location.partition(':')[2]
        if path and (m := DEFINITIONS[path[-3:]].match(line)):
            names.setdefault(m[1], path)
    return names


def changed_lines(repo, base, tip, sign):
    """Map each compared path to the nonblank lines, stripped, that `base..tip` adds or removes."""
    diff = git(repo, '-c', 'core.quotePath=false', 'diff', '-U0', '--no-renames', '--no-color',
               '--no-ext-diff', '--src-prefix=a/', '--dst-prefix=b/', base, tip, '--', '.',
               *(f':(exclude,top){p}' for p in NOT_COMPARED))
    lines, path, header = {}, None, False
    for line in diff.split('\n'):
        if line.startswith('diff --git '):
            header = True
        elif line.startswith('@@ '):
            header = False
        elif header:
            if line.startswith(('--- a/', '+++ b/')):
                path = line[6:].rstrip('\t')
        elif line.startswith(sign) and line[1:].strip():
            lines.setdefault(path, []).append(line[1:].strip())
    return lines


def read_accepted(path):
    accepted = set()
    with open(path, encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            if not line.strip() or line.startswith('#'):
                continue
            where, tab, text = line.partition('\t')
            if not tab:
                raise ValueError(f'{path}:{number}: expected <path><TAB><line or name>')
            accepted.add((where, text.strip()))
    return accepted


def summarize(a):
    accepted = read_accepted(a.accept) if a.accept else set()

    before, stack = definitions(a.repo, a.old_base), definitions(a.repo, a.old_tip)
    after = definitions(a.repo, a.new_tip)
    lost = [(path, name) for name, path in stack.items() if name not in before and name not in after]

    removed_before = {p: Counter(ls) for p, ls in changed_lines(a.repo, a.old_base, a.old_tip, '-').items()}
    upstream = []
    for path, lines in changed_lines(a.repo, a.new_base, a.new_tip, '-').items():
        upstream += [(path, line) for line in (Counter(lines) - removed_before.get(path, Counter())).elements()]

    missing = {}
    for path, lines in changed_lines(a.repo, a.old_base, a.old_tip, '+').items():
        if path_exists_at(a.repo, a.old_base, path) and not path_exists_at(a.repo, a.new_base, path):
            continue  # Upstream deleted the file.
        tip = git(a.repo, 'show', f'{a.new_tip}:{path}', check=False)
        present = {line.strip() for line in tip.split('\n')}
        if gone := [line for line in lines if line not in present]:
            missing[path] = (gone, len(lines))

    failed = False
    for title, findings in (
        ('fork definitions absent from the new tip', lost),
        ('upstream lines only the new stack removes', upstream),
    ):
        open_findings = sorted(f for f in findings if f not in accepted)
        failed |= bool(open_findings)
        print(f'{title}: {len(open_findings)} ({len(findings) - len(open_findings)} accepted)')
        for path, text in open_findings:
            print(f'{path}\t{text}')
    print(f'files with other missing fork lines: {len(missing)} (for review, not a failure)')
    for path, (gone, total) in sorted(missing.items()):
        print(f'{path}: {len(gone)} of {total}')
    print(f'lines not compared: files upstream deleted, {", ".join(NOT_COMPARED)}')
    if a.details:
        with open(a.details, 'w', encoding='utf-8') as f:
            for path, (gone, _) in sorted(missing.items()):
                f.writelines(f'{path}\t{line}\n' for line in gone)
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', required=True)
    ap.add_argument('--old-base', required=True)
    ap.add_argument('--old-tip', required=True)
    ap.add_argument('--new-base', default='base/current',
                    help='New upstream base ref (default: base/current)')
    ap.add_argument('--new-tip', required=True)
    ap.add_argument('--paths', nargs='*')
    ap.add_argument('--summary', action='store_true', help='Print the short report')
    ap.add_argument('--accept', metavar='FILE', help='Reviewed findings the short report does not fail on')
    ap.add_argument('--details', metavar='FILE', help='Receives every other missing fork line')
    a = ap.parse_args()
    if a.summary:
        if a.paths:
            ap.error('--summary compares every fork-changed path; drop --paths')
        try:
            sys.exit(summarize(a))
        except (subprocess.CalledProcessError, OSError, ValueError) as error:
            print(f'could not compare: {error}', file=sys.stderr)
            sys.exit(2)
    if a.accept or a.details:
        ap.error('--accept and --details need --summary')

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
