#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghi all.json và các file phụ (8 file theo loại, index.json, stats.json).

Dùng chung cho merge.py, update_entry.py và assign_numbers.py để mọi
đường ghi dữ liệu đều đồng bộ số hiệu hồ sơ.
"""

from __future__ import annotations

import json
import statistics
from collections import Counter
from pathlib import Path

import numbering

ROOT = Path(__file__).resolve().parent
ALL = ROOT / "all.json"

SLUG_BY_TYPE = {
    "than_linh": "than-linh",
    "chung_toc": "chung-toc",
    "quai_vat": "quai-vat",
    "khai_niem": "khai-niem",
    "hien_tuong": "hien-tuong",
    "he_thong": "he-thong",
    "nang_luc": "nang-luc",
    "vat_pham": "vat-pham",
}


def words(text: str) -> int:
    return len(str(text or "").split())


def dump(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_all(items: list[dict]) -> None:
    dump(ALL, [numbering.ordered(item) for item in items])


def write_derived(items: list[dict], taxonomy: dict) -> None:
    type_order = sorted(taxonomy, key=lambda key: taxonomy[key]["order"])

    for type_key, slug in SLUG_BY_TYPE.items():
        subset = [numbering.ordered(item) for item in items if item["loai"] == type_key]
        dump(ROOT / f"{slug}.json", subset)

    dump(
        ROOT / "index.json",
        [
            {
                "id": item["id"],
                "ten": item["ten"],
                "loai": item["loai"],
                "so_toan_cuc": item.get("so_toan_cuc"),
                "so_trong_nhom": item.get("so_trong_nhom"),
                "ma_ho_so": numbering.record_number(item, taxonomy),
                "tags": item.get("tags", []),
                "so_vi_du": len(item.get("vi_du", [])),
                "so_muc": len(item.get("bai_viet", [])),
            }
            for item in items
        ],
    )

    by_type = Counter(item["loai"] for item in items)
    stats = {
        "tong_muc": len(items),
        "theo_loai": {key: by_type[key] for key in type_order},
        "so_tu_mo_ta": sum(words(item.get("mo_ta")) for item in items),
        "so_muc_chi_tiet": sum(len(item.get("bai_viet", [])) for item in items),
        "so_tu_chi_tiet": sum(
            words(section.get("noi_dung"))
            for item in items
            for section in item.get("bai_viet", [])
        ),
        "so_vi_du": sum(len(item.get("vi_du", [])) for item in items),
        "so_tag": len({tag for item in items for tag in item.get("tags", [])}),
        "trung_binh_tu_moi_muc": round(
            statistics.mean(
                words(item.get("mo_ta"))
                + sum(words(section.get("noi_dung")) for section in item.get("bai_viet", []))
                for item in items
            ),
            1,
        ),
    }
    dump(ROOT / "stats.json", stats)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))
