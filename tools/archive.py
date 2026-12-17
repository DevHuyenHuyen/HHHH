#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sao lưu nén trước mỗi lần thay đổi — quy định của Tàng Thư Vạn Giới.

    python3 tools/archive.py snapshot --note "before ma ho so" data/all.json
    python3 tools/archive.py snapshot --full --note "thang 12"
    python3 tools/archive.py list
    python3 tools/archive.py check backups/20261214-0905-before-ma-ho-so.tar.gz
    python3 tools/archive.py restore --from backups/....tar.gz --dry-run
    python3 tools/archive.py restore --from backups/....tar.gz

Mỗi archive là một file .tar.gz trong backups/, chứa đúng các file được
sửa (đường dẫn tương đối từ gốc dự án) và MANIFEST.txt ghi thời điểm,
ghi chú, danh sách file kèm dung lượng + sha256.

Trước khi ghi đè, công cụ đọc lại archive để xác nhận đủ file và sha256 khớp.
Khi restore, bản hiện tại được snapshot lại trước (ghi chú "pre-restore").
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import io
import re
import shutil
import sys
import tarfile
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKUPS = ROOT / "backups"
EXCLUDE_DIRS = {"backups", "dist", "__pycache__", ".git", ".venv", "node_modules"}
SOURCE_DIRS = ["data", "web", "tools"]
SOURCE_FILES = ["README.md"]


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def slugify(text: str, limit: int = 48) -> str:
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:limit] or "snapshot"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_sources() -> list[Path]:
    files: list[Path] = []
    for folder in SOURCE_DIRS:
        base = ROOT / folder
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            if any(part in EXCLUDE_DIRS for part in path.relative_to(ROOT).parts):
                continue
            files.append(path)
    for name in SOURCE_FILES:
        path = ROOT / name
        if path.is_file():
            files.append(path)
    return files


def normalize_targets(args: list[str]) -> list[Path]:
    targets: list[Path] = []
    for raw in args:
        path = Path(raw)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        if not path.is_file():
            raise SystemExit(f"Không thấy file: {raw}")
        rel(path)  # bảo đảm nằm trong dự án
        targets.append(path)
    return targets


def manifest_text(stamp: str, note: str, files: list[Path]) -> str:
    lines = [
        "# Tàng Thư Vạn Giới — bản lưu nén",
        f"thoi_diem: {stamp}",
        f"ghi_chu: {note}",
        f"so_file: {len(files)}",
        "---",
    ]
    for path in files:
        lines.append(f"{rel(path)}|{path.stat().st_size}|{sha256(path)}")
    return "\n".join(lines) + "\n"


def verify_archive(archive: Path, files: list[Path]) -> None:
    expected = {rel(path): sha256(path) for path in files}
    with tarfile.open(archive, "r:gz") as tar:
        members = {m.name: m for m in tar.getmembers() if m.isfile()}
        if "MANIFEST.txt" not in members:
            raise SystemExit(f"{archive.name}: thiếu MANIFEST.txt")
        for name, digest in expected.items():
            member = members.get(name)
            if member is None:
                raise SystemExit(f"{archive.name}: thiếu {name}")
            fh = tar.extractfile(member)
            if fh is None:
                raise SystemExit(f"{archive.name}: không đọc được {name}")
            found = hashlib.sha256(fh.read()).hexdigest()
            if found != digest:
                raise SystemExit(f"{archive.name}: sha256 lệch ở {name}")


def snapshot(paths: list[Path], note: str) -> Path:
    if not paths:
        raise SystemExit("Không có file nào để sao lưu.")
    BACKUPS.mkdir(exist_ok=True)
    stamp = datetime.now().astimezone().isoformat(timespec="seconds")
    name = f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{slugify(note)}"
    archive = BACKUPS / f"{name}.tar.gz"
    counter = 2
    while archive.exists():
        archive = BACKUPS / f"{name}-{counter}.tar.gz"
        counter += 1

    payload = manifest_text(stamp, note, paths).encode("utf-8")
    with tarfile.open(archive, "w:gz", compresslevel=9) as tar:
        info = tarfile.TarInfo("MANIFEST.txt")
        info.size = len(payload)
        info.mtime = int(datetime.now().timestamp())
        tar.addfile(info, io.BytesIO(payload))
        for path in paths:
            tar.add(path, arcname=rel(path), recursive=False)

    verify_archive(archive, paths)

    source = sum(path.stat().st_size for path in paths)
    size = archive.stat().st_size
    ratio = size / source * 100 if source else 0
    print(f"Đã lưu {len(paths)} file → {archive.relative_to(ROOT)}")
    print(f"  Gốc: {source / 1024:.1f} KB · Nén: {size / 1024:.1f} KB ({ratio:.1f}%)")
    for path in paths:
        print(f"  · {rel(path)}")
    return archive


def read_manifest(archive: Path) -> dict:
    with tarfile.open(archive, "r:gz") as tar:
        fh = tar.extractfile("MANIFEST.txt")
        if fh is None:
            raise SystemExit(f"{archive.name}: thiếu MANIFEST.txt")
        text = fh.read().decode("utf-8")
    lines = text.splitlines()
    meta = {"note": "", "stamp": "", "files": []}
    for line in lines:
        if line.startswith("thoi_diem: "):
            meta["stamp"] = line[11:].strip()
        elif line.startswith("ghi_chu: "):
            meta["note"] = line[9:].strip()
        elif "|" in line and not line.startswith("#"):
            name, size, digest = line.split("|", 2)
            meta["files"].append((name, int(size), digest))
    return meta


def cmd_list(_args) -> int:
    if not BACKUPS.is_dir():
        print("Chưa có bản lưu nào.")
        return 0
    archives = sorted(BACKUPS.glob("*.tar.gz"))
    if not archives:
        print("Chưa có bản lưu nào.")
        return 0
    total = 0
    for archive in archives:
        total += archive.stat().st_size
        try:
            meta = read_manifest(archive)
        except (tarfile.TarError, SystemExit):
            print(f"{archive.name:52s}  (hỏng hoặc không đọc được)")
            continue
        print(f"{archive.name:52s}  {archive.stat().st_size / 1024:7.1f} KB  "
              f"{len(meta['files']):2d} file  {meta['note']}")
    print(f"\nTổng: {len(archives)} bản lưu · {total / 1024 / 1024:.2f} MB")
    return 0


def cmd_check(args) -> int:
    for raw in args.archives:
        archive = Path(raw)
        if not archive.is_absolute():
            archive = ROOT / archive
        meta = read_manifest(archive)
        with tarfile.open(archive, "r:gz") as tar:
            for name, size, digest in meta["files"]:
                member = tar.getmember(name)
                fh = tar.extractfile(member)
                found = hashlib.sha256(fh.read()).hexdigest() if fh else ""
                status = "ok" if found == digest else "LỆCH"
                print(f"{status:4s} {name} ({size} byte)")
        print(f"Đã kiểm tra {archive.name}: {len(meta['files'])} file")
    return 0


def cmd_restore(args) -> int:
    archive = Path(args.archive)
    if not archive.is_absolute():
        archive = ROOT / archive
    if not archive.is_file():
        raise SystemExit(f"Không thấy bản lưu: {archive}")
    meta = read_manifest(archive)
    selected = meta["files"]
    if args.files:
        wanted = {name.replace("\\", "/") for name in args.files}
        selected = [row for row in selected if row[0] in wanted]
        missing = wanted - {row[0] for row in selected}
        if missing:
            raise SystemExit("Không có trong bản lưu: " + ", ".join(sorted(missing)))

    with tempfile.TemporaryDirectory(prefix="tthk-restore-") as tmp:
        tmp_dir = Path(tmp)
        with tarfile.open(archive, "r:gz") as tar:
            for name, _size, _digest in selected:
                member = tar.getmember(name)
                fh = tar.extractfile(member)
                if fh is None:
                    raise SystemExit(f"Không đọc được {name}")
                out = tmp_dir / name
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(fh.read())

        changed: list[str] = []
        for name, _size, _digest in selected:
            target = ROOT / name
            new = tmp_dir / name
            old_text = target.read_text(encoding="utf-8", errors="replace") if target.exists() else ""
            new_text = new.read_text(encoding="utf-8", errors="replace")
            if old_text == new_text:
                print(f"= {name} (không đổi)")
                continue
            changed.append(name)
            if target.exists():
                diff = list(
                    difflib.unified_diff(
                        old_text.splitlines(),
                        new_text.splitlines(),
                        fromfile=f"hiện tại/{name}",
                        tofile=f"bản lưu/{name}",
                        lineterm="",
                        n=2,
                    )
                )
                print("\n".join(diff[: args.diff_lines]))
                if len(diff) > args.diff_lines:
                    print(f"... (+{len(diff) - args.diff_lines} dòng)")
            else:
                print(f"+ {name} (file mới từ bản lưu)")

        if not changed:
            print("Không có gì để khôi phục.")
            return 0
        if args.dry_run:
            print(f"\n[thử] Sẽ khôi phục {len(changed)} file: {', '.join(changed)}")
            return 0

        current = [ROOT / name for name in changed if (ROOT / name).exists()]
        if current:
            snapshot(current, f"pre-restore {archive.stem}")
        for name in changed:
            (ROOT / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tmp_dir / name, ROOT / name)
            print(f"↺ {name}")
        print(f"\nĐã khôi phục {len(changed)} file từ {archive.name}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Sao lưu nén trước khi sửa file.")
    sub = parser.add_subparsers(dest="command", required=True)

    snap = sub.add_parser("snapshot", help="Tạo bản lưu nén")
    snap.add_argument("--note", required=True, help="ghi chú ngắn cho lần lưu")
    snap.add_argument("--full", action="store_true", help="lưu toàn bộ data/ web/ tools/")
    snap.add_argument("files", nargs="*", help="các file cần lưu")

    sub.add_parser("list", help="Liệt kê bản lưu")

    check = sub.add_parser("check", help="Kiểm tra toàn vẹn archive")
    check.add_argument("archives", nargs="+")

    restore = sub.add_parser("restore", help="Khôi phục từ bản lưu")
    restore.add_argument("--from", dest="archive", required=True)
    restore.add_argument("--files", nargs="*", help="chỉ khôi phục các file này")
    restore.add_argument("--dry-run", action="store_true", help="chỉ xem diff")
    restore.add_argument("--diff-lines", type=int, default=60)

    args = parser.parse_args()
    if args.command == "snapshot":
        if args.full or not args.files:
            paths = collect_sources()
            if args.files and not args.full:
                raise SystemExit("Dùng --full hoặc liệt kê file, không dùng cả hai.")
        else:
            paths = normalize_targets(args.files)
        snapshot(paths, args.note)
        return 0
    if args.command == "list":
        return cmd_list(args)
    if args.command == "check":
        return cmd_check(args)
    if args.command == "restore":
        return cmd_restore(args)
    return 1


if __name__ == "__main__":
    sys.exit(main())
