#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cập nhật một hoặc vài hồ sơ trong data/all.json theo id.

Khác với merge.py, script này KHÔNG thêm mục mới và KHÔNG đụng tới
các mục không được chỉ định. Dùng cho việc thay đổi dần từng hồ sơ.

    python3 data/update_entry.py data/batches/rong.json
    python3 data/update_entry.py data/batches/        # cả thư mục

Mỗi file đầu vào là một object hoặc một mảng object hồ sơ đầy đủ.
Trước khi ghi, script tạo bản lưu nén trong backups/ (không ghi đè bản cũ).
Số hiệu hồ sơ (so_toan_cuc / so_trong_nhom) luôn được giữ nguyên.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import archive  # noqa: E402
import numbering  # noqa: E402
import store  # noqa: E402

ROOT = Path(__file__).resolve().parent
ALL = ROOT / "all.json"
TAXONOMY = ROOT / "taxonomy.json"

REQUIRED = [
    "id",
    "ten",
    "loai",
    "the_loai",
    "mo_ta",
    "bai_viet",
    "dac_diem",
    "vi_du",
    "bien_the",
    "tags",
    "nguon",
]


def load_entries(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list) or not data:
        raise SystemExit(f"{path.name}: phải là object hoặc mảng object")
    for entry in data:
        if not isinstance(entry, dict) or not entry.get("id"):
            raise SystemExit(f"{path.name}: có phần tử thiếu id")
        for field in REQUIRED:
            if field not in entry:
                raise SystemExit(f"{path.name} [{entry['id']}]: thiếu trường {field}")
        if len(entry["bai_viet"]) < 3:
            print(
                f"Cảnh báo: {entry['id']} chỉ có {len(entry['bai_viet'])} mục bai_viet "
                "(chấp nhận khi khôi phục bản cũ)."
            )
    return data


def main() -> int:
    if len(sys.argv) < 2:
        raise SystemExit("Dùng: python3 data/update_entry.py <file-hoặc-thư-mục>")
    target = Path(sys.argv[1]).resolve()
    if target.is_dir():
        files = sorted(target.glob("*.json"))
    else:
        files = [target]
    if not files:
        raise SystemExit(f"Không thấy file JSON nào: {target}")

    incoming: dict[str, dict] = {}
    for path in files:
        for entry in load_entries(path):
            if entry["id"] in incoming:
                raise SystemExit(f"Trùng id giữa các file: {entry['id']}")
            incoming[entry["id"]] = entry

    items = store.load(ALL)
    taxonomy = store.load(TAXONOMY)
    by_id = {item["id"]: item for item in items}
    missing = [entry_id for entry_id in incoming if entry_id not in by_id]
    if missing:
        raise SystemExit(
            "Không tìm thấy id trong all.json: " + ", ".join(missing)
        )

    archive.snapshot([ALL], "before-update " + ", ".join(sorted(incoming)))

    replaced = []
    for pos, item in enumerate(items):
        if item["id"] in incoming:
            entry = incoming[item["id"]]
            # Số hiệu lưu trữ là bất biến: luôn giữ số đã cấp.
            entry["so_toan_cuc"] = item["so_toan_cuc"]
            entry["so_trong_nhom"] = item["so_trong_nhom"]
            items[pos] = entry
            replaced.append(item["id"])

    numbering.assign(items, taxonomy)
    store.write_all(items)
    store.write_derived(items, taxonomy)

    print(f"Đã cập nhật {len(replaced)} hồ sơ: {', '.join(replaced)}")
    print(f"Tổng hồ sơ trong all.json: {len(items)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
