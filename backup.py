import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def snapshot(source, destination):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if not source.is_dir() or destination.exists() or source in destination.parents:
        raise ValueError("Use an existing source and a new destination outside it")
    if any(p.is_symlink() for p in source.rglob("*")):
        raise ValueError("Symlinks are not supported")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp) / "snapshot"
        shutil.copytree(source, stage / "data")
        manifest = {p.relative_to(stage / "data").as_posix(): digest(p)
                    for p in sorted((stage / "data").rglob("*")) if p.is_file()}
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2))
        os.rename(stage, destination)

def verify(snapshot_path):
    root = Path(snapshot_path)
    expected = json.loads((root / "manifest.json").read_text())
    data = root / "data"
    if not data.is_dir() or any(p.is_symlink() for p in data.rglob("*")):
        return False
    actual = {p.relative_to(data).as_posix(): digest(p)
              for p in data.rglob("*") if p.is_file()}
    return actual == expected

def restore(snapshot_path, destination):
    dest = Path(destination)
    if dest.exists() or dest.is_symlink() or not verify(snapshot_path):
        raise ValueError("Destination must be new and snapshot must verify")
    shutil.copytree(Path(snapshot_path) / "data", dest)

def main():
    parser = argparse.ArgumentParser(description="Local directory snapshots")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("snapshot", "restore"):
        p = sub.add_parser(name)
        p.add_argument("source")
        p.add_argument("destination")
    sub.add_parser("verify").add_argument("source")
    args = parser.parse_args()
    try:
        if args.command == "verify":
            return 0 if verify(args.source) else 1
        {"snapshot": snapshot, "restore": restore}[args.command](args.source, args.destination)
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    raise SystemExit(main())
