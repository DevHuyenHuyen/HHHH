#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gộp các batch nội dung vào data/all.json và sinh lại các file phụ.

Cách dùng:
    python3 data/merge.py <thư-mục-batch-đầy-đủ>

Mỗi file batch là một mảng JSON các object hồ sơ đầy đủ. Script sẽ:
- thay thế hồ sơ cũ theo id,
- thêm hồ sơ mới,
- sắp xếp theo taxonomy,
- ghi all.json, 8 file theo loại, index.json, stats.json.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numbering  # noqa: E402
import store  # noqa: E402

ROOT = Path(__file__).resolve().parent
ALL = ROOT / "all.json"
TAXONOMY = ROOT / "taxonomy.json"
PLAN = ROOT / "new-entries.plan.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    batch_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "batches"
    if not batch_dir.is_dir():
        raise SystemExit(f"Không thấy thư mục batch: {batch_dir}")

    items = load_json(ALL)
    taxonomy = load_json(TAXONOMY)
    plan = load_json(PLAN) if PLAN.exists() else []
    type_order = sorted(taxonomy, key=lambda key: taxonomy[key]["order"])
    old_ids = [item["id"] for item in items]
    old_index = {item_id: idx for idx, item_id in enumerate(old_ids)}
    plan_index = {entry["id"]: idx for idx, entry in enumerate(plan)}

    incoming: dict[str, dict] = {}
    files = sorted(batch_dir.glob("*.json"))
    if not files:
        raise SystemExit(f"Không có file JSON nào trong {batch_dir}")
    for path in files:
        data = load_json(path)
        if not isinstance(data, list):
            raise SystemExit(f"{path.name}: phải là một mảng JSON")
        for entry in data:
            if not isinstance(entry, dict) or "id" not in entry:
                raise SystemExit(f"{path.name}: có phần tử không hợp lệ")
            if entry["id"] in incoming:
                raise SystemExit(f"Trùng id giữa các batch: {entry['id']}")
            incoming[entry["id"]] = entry
        print(f"Đọc {path.name}: {len(data)} mục")

    missing = [entry["id"] for entry in plan if entry["id"] not in incoming]
    if missing:
        raise SystemExit(f"Thiếu hồ sơ mới trong batch: {', '.join(missing)}")

    merged: list[dict] = []
    replaced = 0
    for item in items:
        if item["id"] in incoming:
            entry = incoming[item["id"]]
            # Số hiệu lưu trữ không đổi khi cập nhật nội dung.
            if "so_toan_cuc" in item:
                entry["so_toan_cuc"] = item["so_toan_cuc"]
            if "so_trong_nhom" in item:
                entry["so_trong_nhom"] = item["so_trong_nhom"]
            merged.append(entry)
            replaced += 1
        else:
            merged.append(item)

    existing = {item["id"] for item in merged}
    added = 0
    for entry in plan:
        if entry["id"] not in existing:
            merged.append(incoming[entry["id"]])
            existing.add(entry["id"])
            added += 1

    for item in merged:
        item["bai_viet"] = item.get("bai_viet") or []
        item["lien_quan"] = item.get("lien_quan") or []
        item.setdefault("pham_vi", "")

    # Cấp số hiệu cho hồ sơ mới trước khi sắp xếp lại danh sách.
    numbering.assign(merged, taxonomy)

    def sort_key(item):
        type_pos = type_order.index(item["loai"])
        if item["id"] in old_index:
            return (type_pos, 0, old_index[item["id"]])
        return (type_pos, 1, plan_index.get(item["id"], 9999))

    merged.sort(key=sort_key)

    ids = [item["id"] for item in merged]
    if len(ids) != len(set(ids)):
        raise SystemExit("Có id trùng sau khi gộp")
    for item in merged:
        if item["loai"] not in taxonomy:
            raise SystemExit(f"{item['id']}: loai không hợp lệ")

    store.write_all(merged)
    store.write_derived(merged, taxonomy)

    by_type = Counter(item["loai"] for item in merged)
    stats = load_json(ROOT / "stats.json")

    print(
        f"\nĐã gộp {len(merged)} hồ sơ "
        f"(thay {replaced}, thêm {added})."
    )
    print("Theo loại: " + " · ".join(f"{k} {by_type[k]}" for k in type_order))
    print(f"Từ chi tiết: {stats['so_tu_chi_tiet']} · Ví dụ: {stats['so_vi_du']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
