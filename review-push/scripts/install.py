#!/usr/bin/env python3
"""Preview/install the push reviewer without overwriting existing project files."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    root = args.project.expanduser().absolute()
    if not root.is_dir() or root.is_symlink():
        parser.error('Project must be an existing directory, not a symlink.')
    assets = Path(__file__).resolve().parents[1] / 'assets' / 'project'
    destinations = {
        '.github/workflows/code-review.yml': (assets / 'code-review.yml').read_bytes(),
        'Code_Review/.gitkeep': b'',
    }
    for name in ('review.py', 'persist.py', 'config.json', 'requirements.txt'):
        destinations['.code-review/' + name] = (assets / name).read_bytes()
    pending, conflicts = [], []
    for relative, content in destinations.items():
        dest = root / relative
        # Inspect actual path components before any reads/writes through them.
        paths = [root / p for p in dest.relative_to(root).parents] + [dest]
        if any(p.is_symlink() for p in paths):
            conflicts.append(relative + ': symlink path')
        elif any(p.exists() and not p.is_dir() for p in dest.parents if p != dest and p.is_relative_to(root)):
            conflicts.append(relative + ': parent is a file')
        elif dest.exists():
            if not dest.is_file() or dest.read_bytes() != content:
                conflicts.append(relative + ': existing content differs; merge manually')
            else:
                print('UNCHANGED ' + relative)
        else:
            pending.append((dest, content))
            print('CREATE ' + relative)
    if conflicts:
        parser.exit(1, '\n'.join(conflicts) + '\nNo files written.\n')
    if args.apply:
        for dest, content in pending:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as stream:
                stream.write(content)
        print('Installation files prepared. Configure GitHub credentials before activation.')
    else:
        print('Preview only. Add --apply to write these files.')


if __name__ == '__main__':
    main()
