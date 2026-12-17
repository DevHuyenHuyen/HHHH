#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cấp số hiệu lưu trữ cho hồ sơ còn thiếu, rồi ghi lại toàn bộ file dữ liệu.

    python3 data/assign_numbers.py            # cấp số + ghi all.json và file phụ
    python3 data/assign_numbers.py --dry-run  # chỉ xem sẽ cấp số gì

Quy tắc số hiệu nằm trong data/numbering.py. Script này dùng cho lần đóng
băng số hiệu đầu tiên và cho hồ sơ mới thêm vào sau này.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numbering
import store

ROOT = Path(__file__).resolve().parent


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    items = store.load(store.ALL)
    taxonomy = store.load(ROOT / "taxonomy.json")

    assigned = numbering.assign(items, taxonomy)
    by_id = {item["id"]: item for item in items}
    if assigned:
        print(f"Cấp số cho {len(assigned)} hồ sơ:")
        for entry_id in assigned:
            item = by_id[entry_id]
            print(f"  {numbering.record_number(item, taxonomy)}  {item['ten']}")
    else:
        print("Không có hồ sơ nào thiếu số hiệu.")

    if dry:
        print("\n[dry-run] Không ghi file.")
        return 0

    store.write_all(items)
    store.write_derived(items, taxonomy)
    print(f"\nĐã ghi all.json + 8 file theo loại + index.json + stats.json ({len(items)} hồ sơ).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
