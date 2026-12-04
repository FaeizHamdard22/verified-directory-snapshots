# Verified directory snapshots

A local backup utility for Linux administration exercises. Copies a directory into a separate snapshot, generates SHA-256 checksums, verifies missing, extra and changed files, and restores into a new directory without overwriting existing data.

## Usage

Requires Python 3.11 or newer. No external packages.

```sh
python3 backup.py snapshot ./documents ./snapshots/first
python3 backup.py verify ./snapshots/first
python3 backup.py restore ./snapshots/first ./restored
python3 -m unittest -v
```

Snapshots are staged before publication. Verification exits nonzero on failure. Symlinks are deliberately unsupported. Use trusted, quiescent local directories; the manifest detects accidental corruption, not malicious modification. This is not a replacement for encrypted offsite backups or filesystem-level consistent snapshots. Ownership and ACL preservation are outside its scope.
