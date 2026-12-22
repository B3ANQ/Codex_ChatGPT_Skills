#!/usr/bin/env python3
"""Persist only reviewed artifacts; never force push or bypass branch protection."""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def run(*args, check=True):
    return subprocess.run(['git', *args], check=check)


def main():
    branch = os.environ['REVIEW_BRANCH']
    reviewed_head = os.environ['REVIEW_HEAD']
    run('check-ref-format', 'refs/heads/' + branch)
    source = Path('review-artifact/Code_Review')
    files = sorted(source.rglob('*'))
    changed = []
    # Artifacts can only contribute a PDF and its JSON metadata.
    candidates = [p for p in files if p.is_file()]
    if not candidates or any(p.is_symlink() for p in files):
        raise RuntimeError('Missing artifacts or symlink in artifact.')
    if len(candidates) != 2 or {p.suffix for p in candidates} != {'.pdf', '.json'}:
        raise RuntimeError('Expected exactly one PDF and one JSON metadata file.')
    for path in candidates:
        relative = path.relative_to(source)
        if relative.suffix == '.pdf' and len(relative.parts) != 1:
            raise RuntimeError('Invalid PDF location.')
        if relative.suffix == '.json' and relative.parent != Path('.metadata'):
            raise RuntimeError('Invalid metadata location.')
        target = Path('Code_Review') / relative
        if any(p.is_symlink() for p in [target, *target.parents]):
            raise RuntimeError('Symlink in destination.')
        if target.exists():
            if target.read_bytes() != path.read_bytes():
                raise RuntimeError('Existing report differs: ' + str(target))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        changed.append(str(target))
    if not changed:
        print('Report already persisted.')
        return
    run('config', 'user.name', 'github-actions[bot]')
    run('config', 'user.email', '41898282+github-actions[bot]@users.noreply.github.com')
    run('add', '--', *changed)
    run('commit', '-m', 'docs: archive code review ' + reviewed_head[:12])
    for attempt in range(3):
        remote = 'refs/remotes/origin/review-target'
        run('fetch', '--no-tags', 'origin', '+refs/heads/' + branch + ':' + remote)
        if run('merge-base', '--is-ancestor', reviewed_head, remote, check=False).returncode:
            raise RuntimeError('Branch was rewritten since the reviewed push; report is archived as an artifact.')
        run('rebase', remote)
        if not run('push', 'origin', 'HEAD:refs/heads/' + branch, check=False).returncode:
            return
    raise RuntimeError('Report commit refused after three attempts. Download the artifact; branch protections may require a pull request.')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print('Report persistence failed: ' + str(error), file=sys.stderr)
        sys.exit(1)
