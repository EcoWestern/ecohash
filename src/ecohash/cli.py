from __future__ import annotations
import argparse
import hashlib
import os
import sys
from pathlib import Path

CHUNK = 1024 * 1024

ALGOS = {
    "sha256": hashlib.sha256,
    "sha1": hashlib.sha1,
    "md5": hashlib.md5,
}

def hash_file(path: Path, algo: str) -> str:
    h = ALGOS[algo]()
    with path.open("rb") as f:
        while True:
            b = f.read(CHUNK)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def parse_checksum_line(line: str) -> tuple[str, str] | None:
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    # Accept: "<hash>  <filename>" (two spaces) or "<hash> *<filename>"
    parts = line.split()
    if len(parts) < 2:
        return None
    digest = parts[0].strip()
    filename = " ".join(parts[1:]).lstrip("*")
    return digest, filename

def cmd_hash(args: argparse.Namespace) -> int:
    ok = True
    for p in args.files:
        path = Path(p)
        if not path.exists():
            print(f"ecohash: not found: {path}", file=sys.stderr)
            ok = False
            continue
        digest = hash_file(path, args.algo)
        print(f"{digest}  {path}")
    return 0 if ok else 2

def cmd_write(args: argparse.Namespace) -> int:
    out = Path(args.write)
    lines = []
    ok = True
    for p in args.files:
        path = Path(p)
        if not path.exists():
            print(f"ecohash: not found: {path}", file=sys.stderr)
            ok = False
            continue
        digest = hash_file(path, args.algo)
        lines.append(f"{digest}  {path}")
    out.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    print(f"Wrote {len(lines)} entries to {out}")
    return 0 if ok else 2

def cmd_check(args: argparse.Namespace) -> int:
    chk = Path(args.check)
    if not chk.exists():
        print(f"ecohash: not found: {chk}", file=sys.stderr)
        return 2
    bad = 0
    total = 0
    base = chk.parent
    for line in chk.read_text(encoding="utf-8", errors="replace").splitlines():
        parsed = parse_checksum_line(line)
        if not parsed:
            continue
        expected, filename = parsed
        total += 1
        path = (base / filename).resolve()
        if not path.exists():
            print(f"{filename}: MISSING")
            bad += 1
            continue
        actual = hash_file(path, args.algo)
        if actual.lower() == expected.lower():
            print(f"{filename}: OK")
        else:
            print(f"{filename}: FAIL")
            bad += 1
    if total == 0:
        print("ecohash: no checksums found in file", file=sys.stderr)
        return 2
    return 0 if bad == 0 else 1

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ecohash", description="Hash files and verify checksum lists.")
    p.add_argument("--algo", choices=sorted(ALGOS.keys()), default="sha256", help="Hash algorithm (default: sha256).")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--write", metavar="FILE", help="Write checksums to FILE (sha256sum-style).")
    g.add_argument("--check", metavar="FILE", help="Verify checksums from FILE.")
    p.add_argument("files", nargs="*", help="Files to hash (required unless --check).")
    return p

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.check:
        return cmd_check(args)
    if not args.files:
        print("ecohash: provide files or use --check", file=sys.stderr)
        return 2
    if args.write:
        return cmd_write(args)
    return cmd_hash(args)

if __name__ == "__main__":
    raise SystemExit(main())
