#!/usr/bin/env python3
"""Hash the Lab 14 evidence files with SHA-256 (file and log integrity).

Run from the repository root. Standard library only. Read-only.

  python labs/resources/lab14/hash_evidence.py
      Prints the SHA-256 hash and size of every file in
      labs/resources/lab14/artifacts/. Record them in the evidence register
      of your incident report. Re-run later: an identical hash proves the
      file has not changed since it was collected.

  python labs/resources/lab14/hash_evidence.py --verify FILE HASH
      Re-hashes one file and says whether it still matches.
"""
import argparse
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "artifacts")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def artifact_hashes():
    return {name: sha256(os.path.join(ART, name)) for name in sorted(os.listdir(ART))
            if os.path.isfile(os.path.join(ART, name))}


def main():
    ap = argparse.ArgumentParser(description="SHA-256 hashes for the Lab 14 evidence files.")
    ap.add_argument("--verify", nargs=2, metavar=("FILE", "HASH"), help="check one file against a recorded hash")
    args = ap.parse_args()
    if args.verify:
        path, want = args.verify
        if not os.path.isfile(path):
            path = os.path.join(ART, path)
        got = sha256(path)
        print(f"{'MATCH' if got == want.lower() else 'MISMATCH'}  {os.path.basename(path)}  {got}")
        return 0 if got == want.lower() else 1
    for name, digest in artifact_hashes().items():
        size = os.path.getsize(os.path.join(ART, name))
        print(f"{digest}  {size:>6} bytes  {name}")
    print("\nCopy each hash into the evidence register exactly as printed (64 hexadecimal characters).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
