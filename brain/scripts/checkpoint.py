#!/usr/bin/env python3
"""Read or save an explicitly chosen local Brain checkpoint; no remote writes."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import tempfile

PREFIX = "<!-- brain:checkpoint:v1 "
SUFFIX = " -->"
MAX_BODY_BYTES = 16 * 1024
MAX_RECORD_BYTES = MAX_BODY_BYTES + 4096
MISSING = "missing"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def resolve_record(project, record):
    root = Path(project).expanduser().absolute()
    require(root.is_dir() and not root.is_symlink(), "Use an existing project directory, not a symlink")
    root = root.resolve()
    relative = PurePosixPath(record)
    require(not relative.is_absolute() and ".." not in relative.parts
            and "\\" not in record and ":" not in record
            and relative.name == "PROJECT_BRAIN.md",
            "Use PROJECT_BRAIN.md in the project or an existing project subdirectory")
    require(not any(p.lower() in {".git", ".agents", ".codex", ".aws"} for p in relative.parts),
            "Do not store checkpoint data in protected configuration directories")
    path = root
    for part in relative.parts:
        path = path / part
        require(not path.is_symlink(), "Preserving symlink: " + str(path))
    require(path.parent.is_dir(), "Checkpoint parent directory must already exist")
    require(not path.exists() or path.is_file(), "Checkpoint must be a regular file")
    return root, path


def git_command(root, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
    try:
        result = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
            env=env, capture_output=True, timeout=5, check=False,
        )
        return result.stdout if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def git_snapshot(root, path):
    empty = {"state": "not_repository_or_unavailable", "head": None,
             "branch": None, "dirty": None}
    top = git_command(root, "rev-parse", "--show-toplevel")
    if top is None:
        return empty
    try:
        repo_root = Path(os.fsdecode(top.rstrip(b"\n"))).resolve()
    except (OSError, ValueError):
        return empty
    if repo_root != root:
        return dict(empty, state="different_repository_root")
    head = git_command(root, "rev-parse", "--verify", "HEAD")
    branch = git_command(root, "symbolic-ref", "--quiet", "--short", "HEAD")
    exclude = ":(top,literal,exclude)" + path.relative_to(root).as_posix()
    lock = path.with_name("." + path.name + ".brain.lock")
    exclude_lock = ":(top,literal,exclude)" + lock.relative_to(root).as_posix()
    status = git_command(root, "status", "--porcelain=v1", "-z",
                         "--untracked-files=normal", "--", ".", exclude, exclude_lock)
    return {
        "state": "repository",
        "head": head.decode("utf-8", errors="replace").strip() if head else None,
        "branch": branch.decode("utf-8", errors="replace").strip() if branch else None,
        "dirty": bool(status) if status is not None else None,
    }


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_record(path):
    require(not path.is_symlink(), "Checkpoint symlink preserved")
    if not path.exists():
        return None
    require(path.is_file(), "Checkpoint must be a regular file")
    with path.open("rb") as stream:
        raw = stream.read(MAX_RECORD_BYTES + 1)
    require(len(raw) <= MAX_RECORD_BYTES, "Checkpoint too large; reconcile and compact manually")
    header, separator, body = raw.decode("utf-8").partition("\n")
    require(separator and header.startswith(PREFIX) and header.endswith(SUFFIX),
            "Existing document is not a managed Brain checkpoint; use normal document editing")
    try:
        metadata = json.loads(header[len(PREFIX):-len(SUFFIX)])
    except json.JSONDecodeError as error:
        raise ValueError("Malformed Brain metadata; preserve and inspect it") from error
    require(isinstance(metadata, dict) and set(metadata) == {"recorded_at", "git"}
            and isinstance(metadata["recorded_at"], str)
            and isinstance(metadata["git"], dict)
            and set(metadata["git"]) == {"state", "head", "branch", "dirty"},
            "Invalid Brain metadata; preserve and inspect it")
    require(body.strip() and len(body.encode("utf-8")) <= MAX_BODY_BYTES,
            "Checkpoint body empty or too large; inspect manually")
    return {"revision": digest(raw), "metadata": metadata, "body": body, "raw": raw}


def revision(current):
    return current["revision"] if current else MISSING


def inspect(project, record="PROJECT_BRAIN.md"):
    root, path = resolve_record(project, record)
    current = read_record(path)
    live = git_snapshot(root, path)
    warnings = []
    if current:
        saved = current["metadata"]["git"]
        if saved["state"] != live["state"]:
            warnings.append("Git availability or project root changed; reconcile sources.")
        if saved["head"] != live["head"]:
            warnings.append("HEAD changed since checkpoint; revalidate affected evidence.")
        if saved["branch"] != live["branch"]:
            warnings.append("Branch changed since checkpoint; reconcile scope before resuming.")
    if live["dirty"] is True:
        warnings.append("Other working changes are present; inspect relevant diffs before acting.")
    if live["state"] != "repository" or live["dirty"] is None:
        warnings.append("Git baseline/status is unavailable; verify the relevant files directly.")
    warnings.append("Checkpoint provenance is not proof of unchanged content or successful tests.")
    return {
        "status": "present" if current else "missing",
        "path": str(path),
        "revision": revision(current),
        "checkpoint": {"metadata": current["metadata"], "body": current["body"]} if current else None,
        "live_git": live,
        "warnings": warnings,
    }


def normalized_body(body):
    require(isinstance(body, str) and body.strip() and "\x00" not in body,
            "Provide a nonempty reviewed Markdown checkpoint")
    body = body.rstrip() + "\n"
    require(len(body.encode("utf-8")) <= MAX_BODY_BYTES,
            "Body exceeds 16 KiB; link existing authoritative history instead of truncating it")
    return body


def encode(metadata, body):
    # Prevent an unusual branch name from breaking the metadata comment.
    header = json.dumps(metadata, ensure_ascii=True, separators=(",", ":"))
    header = header.replace("<", "\\u003c").replace(">", "\\u003e")
    return (PREFIX + header + SUFFIX + "\n" + body).encode("utf-8")


def save(project, record, expected, body):
    require(expected == MISSING or (isinstance(expected, str) and re.fullmatch(r"[a-f0-9]{64}", expected)),
            "Use the revision from read (or 'missing' for a new checkpoint)")
    root, path = resolve_record(project, record)
    body = normalized_body(body)
    lock = path.with_name("." + path.name + ".brain.lock")
    # Exclusive cooperative lock; do not remove an existing lock belonging to another writer.
    try:
        lock_file = lock.open("x", encoding="utf-8")
    except FileExistsError as error:
        raise ValueError("Another save/leftover lock exists; preserve it and inspect before retrying") from error
    temp_path = None
    try:
        with lock_file:
            lock_file.write("Brain checkpoint save in progress\n")
        current = read_record(path)
        require(revision(current) == expected, "Checkpoint changed; reread and merge before saving")
        if current and current["body"] == body:
            return {"status": "unchanged", "path": str(path), "revision": expected,
                    "verified": True, "recorded_at": current["metadata"]["recorded_at"]}
        metadata = {
            "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "git": git_snapshot(root, path),
        }
        raw = encode(metadata, body)
        require(len(raw) <= MAX_RECORD_BYTES, "Checkpoint metadata too large")
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".brain-save-", delete=False) as stream:
            temp_path = Path(stream.name)
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if current:
            os.chmod(temp_path, stat.S_IMODE(path.stat().st_mode))
        # Check again immediately before publishing; the lock coordinates helper writers.
        require(revision(read_record(path)) == expected, "Checkpoint changed during save; reread and merge")
        if current:
            os.replace(temp_path, path)
        else:
            # Atomically create without replacing an independently created file.
            os.link(temp_path, path)
        verified = read_record(path)
        require(verified is not None and verified["raw"] == raw,
                "Saved checkpoint could not be verified; inspect current file before retrying")
        return {"status": "updated" if current else "created", "path": str(path),
                "revision": verified["revision"], "recorded_at": metadata["recorded_at"],
                "verified": True}
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--record", default="PROJECT_BRAIN.md")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("read", help="Read checkpoint and current Git hints without changing files")
    save_parser = sub.add_parser("save", help="Save a reviewed complete Markdown body with revision check")
    save_parser.add_argument("--expected", required=True)
    save_parser.add_argument("--body", required=True, help="Reviewed Markdown file or '-' for stdin")
    args = parser.parse_args()
    try:
        if args.command == "read":
            result = inspect(args.project, args.record)
        else:
            if args.body == "-":
                body = sys.stdin.read(MAX_BODY_BYTES + 1)
            else:
                with Path(args.body).open("r", encoding="utf-8") as stream:
                    body = stream.read(MAX_BODY_BYTES + 1)
            result = save(args.project, args.record, args.expected, body)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, UnicodeError) as error:
        print(json.dumps({"status": "blocked", "reason": str(error)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
