#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm tra schema và chất lượng tối thiểu của data/all.json.

    python3 data/validate.py

Trả mã 0 nếu không có lỗi; mã 1 nếu có lỗi cấu trúc.
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "all.json"
TAXONOMY = ROOT / "taxonomy.json"

sys.path.insert(0, str(ROOT))

import numbering  # noqa: E402  (cần sys.path ở trên khi chạy từ thư mục khác)

REQUIRED = [
    "id",
    "ten",
    "ten_khac",
    "loai",
    "so_toan_cuc",
    "so_trong_nhom",
    "the_loai",
    "mo_ta",
    "bai_viet",
    "dac_diem",
    "vi_du",
    "bien_the",
    "tags",
    "nguon",
]
GENRES = {
    "fantasy",
    "khoa_huyen",
    "huyen_huyen",
    "mat_the",
    "kinh_di",
    "than_thoai",
    "litrpg",
    "sieu_nhien",
}
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FORBIDDEN = ("góc sáng tác", "goi y sang tac", "nên viết", "lời khuyên sáng tác")


def words(text: str) -> int:
    return len(str(text or "").split())


def norm(text: str) -> str:
    text = str(text or "").lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in text if unicodedata.category(ch) != "Mn")


def main() -> int:
    items = json.loads(DATA.read_text(encoding="utf-8"))
    taxonomy = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []
    missing_articles: list[str] = []
    ids: dict[str, int] = {}
    names: dict[str, str] = {}
    global_numbers: dict[int, str] = {}
    local_numbers: dict[tuple[str, int], str] = {}

    codes = {}
    for type_key, meta in taxonomy.items():
        code = str(meta.get("code", "")).strip()
        if not code:
            errors.append(f"taxonomy.{type_key}: thiếu code (mã nhóm, ví dụ QV)")
            continue
        if not re.fullmatch(r"[A-Z]{2,3}", code):
            errors.append(f"taxonomy.{type_key}: code '{code}' phải 2-3 chữ in hoa")
        if code in codes:
            errors.append(f"taxonomy.{type_key}: code '{code}' trùng với {codes[code]}")
        codes[code] = type_key

    for pos, item in enumerate(items, 1):
        label = item.get("id") or f"#{pos}"
        for field in REQUIRED:
            if field not in item:
                errors.append(f"{label}: thiếu trường {field}")
        item_id = str(item.get("id", ""))
        if not SLUG.match(item_id):
            errors.append(f"{label}: id không hợp lệ")
        if item_id in ids:
            errors.append(f"{label}: trùng id (dòng {ids[item_id]})")
        ids[item_id] = pos
        name = str(item.get("ten", "")).strip()
        if not name:
            errors.append(f"{label}: thiếu ten")
        elif name.lower() in names:
            errors.append(f"{label}: trùng tên với {names[name.lower()]}")
        names[name.lower()] = item_id
        if item.get("loai") not in taxonomy:
            errors.append(f"{label}: loai '{item.get('loai')}' không có trong taxonomy")

        global_no = item.get("so_toan_cuc")
        local_no = item.get("so_trong_nhom")
        if not numbering.is_positive_int(global_no):
            errors.append(f"{label}: so_toan_cuc phải là số nguyên dương")
        else:
            if global_no in global_numbers:
                errors.append(
                    f"{label}: trùng số toàn cục {global_no} với {global_numbers[global_no]}"
                )
            global_numbers[global_no] = item_id
        if not numbering.is_positive_int(local_no):
            errors.append(f"{label}: so_trong_nhom phải là số nguyên dương")
        elif item.get("loai") in taxonomy:
            key = (item["loai"], local_no)
            if key in local_numbers:
                errors.append(
                    f"{label}: trùng số trong nhóm {taxonomy[item['loai']]['code']}{local_no} "
                    f"với {local_numbers[key]}"
                )
            local_numbers[key] = item_id
        genres = item.get("the_loai") or []
        if not genres:
            errors.append(f"{label}: thiếu the_loai")
        for genre in genres:
            if genre not in GENRES:
                errors.append(f"{label}: the_loai '{genre}' không hợp lệ")
        if words(item.get("mo_ta")) < 15:
            warnings.append(f"{label}: mo_ta ngắn ({words(item.get('mo_ta'))} từ)")
        sections = item.get("bai_viet") or []
        if not isinstance(sections, list):
            errors.append(f"{label}: bai_viet phải là mảng")
        elif not sections:
            missing_articles.append(label)
        elif len(sections) < 3:
            errors.append(f"{label}: bai_viet phải có ít nhất 3 mục")
        else:
            total_words = 0
            for idx, section in enumerate(sections, 1):
                if not isinstance(section, dict):
                    errors.append(f"{label}: bai_viet[{idx}] không phải object")
                    continue
                if not str(section.get("tieu_de", "")).strip():
                    errors.append(f"{label}: bai_viet[{idx}] thiếu tieu_de")
                count = words(section.get("noi_dung"))
                total_words += count
                if count < 50:
                    warnings.append(
                        f"{label}: bai_viet[{idx}] dưới giới hạn dưới ({count} từ, cần >= 50)"
                    )
            if total_words < 200:
                warnings.append(
                    f"{label}: bai_viet tổng {total_words} từ, dưới giới hạn dưới 200"
                )
        if len(item.get("dac_diem") or []) < 3:
            errors.append(f"{label}: cần ít nhất 3 dac_diem")
        examples = item.get("vi_du") or []
        if len(examples) < 3:
            errors.append(f"{label}: cần ít nhất 3 vi_du")
        for idx, example in enumerate(examples, 1):
            if not isinstance(example, dict):
                errors.append(f"{label}: vi_du[{idx}] không phải object")
            elif not example.get("tac_pham") or not example.get("chi_tiet"):
                errors.append(f"{label}: vi_du[{idx}] thiếu tac_pham/chi_tiet")
        if not str(item.get("bien_the", "")).strip():
            errors.append(f"{label}: thiếu bien_the")
        if not item.get("tags"):
            errors.append(f"{label}: thiếu tags")
        if not item.get("nguon"):
            errors.append(f"{label}: thiếu nguon")

        blob = norm(json.dumps(item, ensure_ascii=False))
        for phrase in FORBIDDEN:
            if norm(phrase) in blob:
                errors.append(f"{label}: chứa cụm bị cấm '{phrase}'")

    for item in items:
        for related in item.get("lien_quan") or []:
            if related not in ids:
                errors.append(f"{item.get('id')}: lien_quan '{related}' không tồn tại")

    by_type = Counter(item.get("loai") for item in items)
    if missing_articles:
        warnings.append(
            f"{len(missing_articles)} hồ sơ chưa có bai_viet, dùng mo_ta làm tổng quan"
        )
    gaps = sorted(set(range(1, max(global_numbers, default=0) + 1)) - set(global_numbers))
    if gaps:
        shown = ", ".join(str(n) for n in gaps[:10])
        warnings.append(
            f"{len(gaps)} số toàn cục bị trống (đã xoá hồ sơ, không cấp lại): {shown}"
            + (" …" if len(gaps) > 10 else "")
        )
    total_words = sum(words(item.get("mo_ta")) for item in items)
    total_sections = sum(len(item.get("bai_viet") or []) for item in items)
    total_examples = sum(len(item.get("vi_du") or []) for item in items)
    total_tags = len({tag for item in items for tag in item.get("tags") or []})

    print(f"Tổng hồ sơ: {len(items)}")
    print("Theo loại: " + " · ".join(f"{k} {by_type[k]}" for k in taxonomy))
    if global_numbers:
        print(
            f"Số hiệu: №1 → №{max(global_numbers)} · "
            + " · ".join(
                f"{taxonomy[k]['code']} 1-{max((n for (t, n) in local_numbers if t == k), default=0)}"
                for k in taxonomy
            )
        )
    print(f"Từ mô tả: {total_words} · Mục chi tiết: {total_sections} · Ví dụ: {total_examples} · Tag: {total_tags}")
    if warnings:
        print(f"\nCảnh báo ({len(warnings)}):")
        for line in warnings[:40]:
            print("  -", line)
        if len(warnings) > 40:
            print(f"  ... và {len(warnings) - 40} cảnh báo khác")
    if errors:
        print(f"\nLỖI ({len(errors)}):")
        for line in errors:
            print("  -", line)
        return 1
    print("\nKhông có lỗi cấu trúc.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
