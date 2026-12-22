#!/usr/bin/env python3
"""Activate automatic AI resource efficiency without replacing existing instructions."""
import argparse
import json
import os
from pathlib import Path

START = '<!-- optimize-ai-credits:auto:start -->'
END = '<!-- optimize-ai-credits:auto:end -->'
SKILL_ROOT = Path(__file__).resolve().parents[1]


def instruction_file(root):
    for name in ('AGENTS.override.md', 'AGENTS.md'):
        candidate = root / name
        if candidate.is_symlink():
            raise ValueError('Instruction symlink preserved: ' + str(candidate))
        if candidate.exists() and not candidate.is_file():
            raise ValueError('Instruction path is not a file: ' + str(candidate))
        if candidate.is_file() and candidate.stat().st_size:
            return candidate
    return root / 'AGENTS.md'


def activate(project, check=False):
    root = Path(project).expanduser().absolute()
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Project must be an existing directory, not a symlink.')
    root = root.resolve()
    source = SKILL_ROOT / 'SKILL.md'
    if not source.is_file():
        raise ValueError('Missing AI resource-efficiency skill: ' + str(source))
    reference = source.relative_to(root).as_posix() if root in source.parents else source.as_posix()
    if any(c in reference for c in ('`', '\n', '\r')):
        raise ValueError('Skill path contains unsupported instruction delimiters.')
    dest = instruction_file(root)
    original = dest.read_bytes() if dest.exists() else b''
    text = original.decode('utf-8')
    newline = '\r\n' if '\r\n' in text else '\n'
    content = (SKILL_ROOT / 'assets/auto-execution.instructions.md').read_text(encoding='utf-8').strip()
    block = newline.join([START, content.replace('{{skill_path}}', reference).replace('\n', newline), END])
    if START in text or END in text:
        if text.count(START) != 1 or text.count(END) != 1:
            raise ValueError('Incomplete or duplicate activation markers preserved; inspect and merge the existing instructions.')
        start, end = text.index(START), text.index(END)
        if end < start or text[start:end + len(END)] != block:
            raise ValueError('Existing activation section differs; preserve custom edits and merge it before updating.')
        status = 'already_active'
    elif check:
        status = 'activation_required'
    else:
        separator = '' if not text else (newline if text.endswith(newline) else newline * 2)
        addition = (separator + block + newline).encode('utf-8')
        # Append to the observed file; never truncate or rewrite user instructions.
        if dest.exists():
            with dest.open('r+b') as stream:
                if stream.read() != original:
                    raise ValueError('Instructions changed concurrently; read them again before retrying.')
                stream.seek(0, os.SEEK_END)
                stream.write(addition)
        else:
            with dest.open('xb') as stream:
                stream.write(addition)
        status = 'activated'
    return {'status': status, 'instructions': str(dest), 'skill': str(source),
            'scope': 'project', 'host_runtime_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('--check', action='store_true', help='Check without changing files.')
    args = parser.parse_args()
    try:
        result = activate(args.project, args.check)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result['status'] == 'activation_required' else 0
    except (OSError, ValueError, UnicodeError) as error:
        print(json.dumps({'status': 'blocked', 'reason': str(error)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
