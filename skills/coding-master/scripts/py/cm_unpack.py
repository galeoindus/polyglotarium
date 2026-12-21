#!/usr/bin/env python3
"""cm_unpack.py — safe archive extraction.

Unpacks zip / tar / tar.gz / tar.bz2 / tar.xz / plain .gz into a fresh directory
while refusing the four hazards of an untrusted archive:

  1. path traversal  ("../../.ssh/authorized_keys", absolute paths, drive letters)
  2. archive bombs   (total uncompressed size, member count, per-member size, ratio)
  3. symlink escapes (links are skipped unless they stay inside the destination)
  4. silent overwrite of an existing file outside the destination

Needs nothing but the Python standard library.

Usage
  python3 cm_unpack.py archive.zip --list
  python3 cm_unpack.py archive.zip --dest ./incoming
  python3 cm_unpack.py archive.tar.gz --dest ./incoming --max-bytes 500000000
  python3 cm_unpack.py archive.zip --dest ./incoming --include 'src/*' --exclude 'node_modules/*'

Exit codes: 0 ok, 1 refused (unsafe), 2 usage/IO error.
"""

from __future__ import annotations

import argparse
import fnmatch
import gzip
import os
import shutil
import sys
import tarfile
import zipfile
from pathlib import Path

DEFAULT_MAX_BYTES = 2 * 1024 * 1024 * 1024      # 2 GiB uncompressed in total
DEFAULT_MAX_MEMBERS = 200_000
DEFAULT_MAX_MEMBER_BYTES = 512 * 1024 * 1024    # 512 MiB for a single file
DEFAULT_MAX_RATIO = 2000                        # uncompressed:compressed


class Unsafe(Exception):
    pass


def safe_target(dest: Path, name: str) -> Path:
    """Resolve a member name inside dest, or raise Unsafe."""
    if name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":"):
        raise Unsafe(f"absolute path in archive: {name!r}")
    # Normalise both separators so a Windows-made archive cannot escape on Linux.
    cleaned = name.replace("\\", "/").lstrip("/")
    target = (dest / cleaned).resolve()
    dest_resolved = dest.resolve()
    try:
        target.relative_to(dest_resolved)
    except ValueError:
        raise Unsafe(f"path traversal in archive: {name!r}") from None
    return target


def wanted(name: str, include: list[str], exclude: list[str]) -> bool:
    n = name.replace("\\", "/")
    if include and not any(fnmatch.fnmatch(n, pat) for pat in include):
        return False
    if exclude and any(fnmatch.fnmatch(n, pat) for pat in exclude):
        return False
    return True


def report_plan(members: list[tuple[str, int]], max_bytes: int, max_members: int) -> None:
    total = sum(size for _, size in members)
    print(f"{len(members)} members, {total:,} bytes uncompressed")
    for name, size in members[:200]:
        print(f"  {size:>12,}  {name}")
    if len(members) > 200:
        print(f"  ... {len(members) - 200} more")
    if len(members) > max_members:
        print(f"WARNING: member count exceeds the limit of {max_members:,}")
    if total > max_bytes:
        print(f"WARNING: total size exceeds the limit of {max_bytes:,} bytes")


def extract_zip(zf: zipfile.ZipFile, dest: Path, args) -> list[str]:
    infos = zf.infolist()
    members = [(i.filename, i.file_size) for i in infos if not i.is_dir()]
    report_plan(members, args.max_bytes, args.max_members)

    if args.list:
        return []

    if len(members) > args.max_members:
        raise Unsafe(f"{len(members)} members exceeds --max-members {args.max_members}")

    total = 0
    written: list[str] = []
    for info in infos:
        name = info.filename
        if info.is_dir():
            continue
        if not wanted(name, args.include, args.exclude):
            continue
        if info.file_size > args.max_member_bytes:
            raise Unsafe(f"member too large ({info.file_size:,} bytes): {name!r}")
        if info.compress_size > 0 and info.file_size / max(info.compress_size, 1) > args.max_ratio:
            raise Unsafe(f"suspicious compression ratio for {name!r} — possible bomb")

        # symlinks in zip are encoded in the external attributes
        mode = info.external_attr >> 16
        if mode and (mode & 0o170000) == 0o120000:
            print(f"skip symlink: {name}")
            continue

        target = safe_target(dest, name)
        total += info.file_size
        if total > args.max_bytes:
            raise Unsafe(f"total uncompressed size exceeds --max-bytes {args.max_bytes}")

        target.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, open(target, "wb") as out:
            shutil.copyfileobj(src, out, length=1 << 20)
        written.append(str(target.relative_to(dest.resolve())))
    return written


def extract_tar(tf: tarfile.TarFile, dest: Path, args) -> list[str]:
    members = [(m.name, m.size) for m in tf.getmembers() if m.isfile()]
    report_plan(members, args.max_bytes, args.max_members)

    if args.list:
        return []

    if len(members) > args.max_members:
        raise Unsafe(f"{len(members)} members exceeds --max-members {args.max_members}")

    total = 0
    written: list[str] = []
    for member in tf.getmembers():
        if member.isdir():
            continue
        if not wanted(member.name, args.include, args.exclude):
            continue
        if not member.isfile():
            print(f"skip non-regular member ({'symlink' if member.issym() else 'special'}): {member.name}")
            continue
        if member.size > args.max_member_bytes:
            raise Unsafe(f"member too large ({member.size:,} bytes): {member.name!r}")

        target = safe_target(dest, member.name)
        total += member.size
        if total > args.max_bytes:
            raise Unsafe(f"total uncompressed size exceeds --max-bytes {args.max_bytes}")

        target.parent.mkdir(parents=True, exist_ok=True)
        src = tf.extractfile(member)
        if src is None:
            continue
        with src, open(target, "wb") as out:
            shutil.copyfileobj(src, out, length=1 << 20)
        written.append(str(target.relative_to(dest.resolve())))
    return written


def extract_gz(path: Path, dest: Path, args) -> list[str]:
    out_name = path.stem if path.suffix == ".gz" else path.name + ".out"
    target = safe_target(dest, out_name)
    if args.list:
        print(f"1 member: {out_name}")
        return []
    target.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with gzip.open(path, "rb") as src, open(target, "wb") as out:
        while True:
            chunk = src.read(1 << 20)
            if not chunk:
                break
            total += len(chunk)
            if total > args.max_bytes:
                raise Unsafe(f"decompressed size exceeds --max-bytes {args.max_bytes}")
            out.write(chunk)
    return [str(target.relative_to(dest.resolve()))]


def main() -> int:
    ap = argparse.ArgumentParser(description="Safely unpack an archive.")
    ap.add_argument("archive")
    ap.add_argument("--dest", default=None, help="destination directory (created if absent)")
    ap.add_argument("--list", action="store_true", help="list members and stop")
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    ap.add_argument("--max-members", type=int, default=DEFAULT_MAX_MEMBERS)
    ap.add_argument("--max-member-bytes", type=int, default=DEFAULT_MAX_MEMBER_BYTES)
    ap.add_argument("--max-ratio", type=int, default=DEFAULT_MAX_RATIO)
    ap.add_argument("--include", action="append", default=[], help="glob to include (repeatable)")
    ap.add_argument("--exclude", action="append", default=[], help="glob to exclude (repeatable)")
    args = ap.parse_args()

    path = Path(args.archive)
    if not path.is_file():
        print(f"cm_unpack: no such file: {path}", file=sys.stderr)
        return 2

    if args.dest is None and not args.list:
        print("cm_unpack: --dest is required unless --list is given", file=sys.stderr)
        return 2

    dest = Path(args.dest) if args.dest else Path(".")
    dest.mkdir(parents=True, exist_ok=True)

    lowered = path.name.lower()
    try:
        if zipfile.is_zipfile(path):
            with zipfile.ZipFile(path) as zf:
                written = extract_zip(zf, dest, args)
        elif tarfile.is_tarfile(path):
            with tarfile.open(path) as tf:
                written = extract_tar(tf, dest, args)
        elif lowered.endswith(".gz"):
            written = extract_gz(path, dest, args)
        else:
            print(f"cm_unpack: unsupported format (zip, tar, tar.gz/bz2/xz, gz): {path.name}", file=sys.stderr)
            return 2
    except Unsafe as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        print(
            "Extraction stopped. Any file written before this point is untrusted — "
            "delete the destination directory, then inspect with --list.",
            file=sys.stderr,
        )
        return 1
    except (zipfile.BadZipFile, tarfile.TarError, OSError) as exc:
        print(f"cm_unpack: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.list:
        return 0

    print(f"\nextracted {len(written)} files into {dest.resolve()}")
    for name in written[:40]:
        print(f"  {name}")
    if len(written) > 40:
        print(f"  ... {len(written) - 40} more")
    print("\nNext: python3 cm_scan.py <dest> --format md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
