#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Số hiệu lưu trữ của Tàng Thư Vạn Giới.

Quy tắc (đã chốt):
  * Mã hiển thị:  №[toàn cục][MÃ NHÓM][số trong nhóm]   →  №29QV1
  * Số toàn cục tăng vô hạn theo thứ tự nhập hồ sơ (1, 2, 3, …).
  * Số trong nhóm đếm riêng từng nhóm, cũng theo thứ tự nhập.
  * Số được cấp một lần rồi giữ cố định; xoá hồ sơ thì để trống, không cấp lại.
"""

from __future__ import annotations

NUMBER_FIELDS = ("so_toan_cuc", "so_trong_nhom")


def is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def assign(items: list[dict], taxonomy: dict) -> list[str]:
    """Cấp số cho hồ sơ còn thiếu. Trả về danh sách id vừa được cấp."""
    used = {i["so_toan_cuc"] for i in items if is_positive_int(i.get("so_toan_cuc"))}
    next_global = max(used, default=0) + 1
    per_type: dict[str, int] = {}
    for item in items:
        if is_positive_int(item.get("so_trong_nhom")):
            key = item.get("loai", "")
            per_type[key] = max(per_type.get(key, 0), item["so_trong_nhom"])

    assigned: list[str] = []
    for item in items:
        changed = False
        if not is_positive_int(item.get("so_toan_cuc")):
            item["so_toan_cuc"] = next_global
            next_global += 1
            changed = True
        if not is_positive_int(item.get("so_trong_nhom")):
            key = item.get("loai", "")
            per_type[key] = per_type.get(key, 0) + 1
            item["so_trong_nhom"] = per_type[key]
            changed = True
        if changed:
            assigned.append(item["id"])
    return assigned


def ordered(item: dict) -> dict:
    """Đưa hai trường số hiệu lên ngay sau `loai` để JSON dễ đọc."""
    out: dict = {}
    for key, value in item.items():
        if key in NUMBER_FIELDS:
            continue
        out[key] = value
        if key == "loai":
            out["so_toan_cuc"] = item.get("so_toan_cuc")
            out["so_trong_nhom"] = item.get("so_trong_nhom")
    for key in NUMBER_FIELDS:
        if key in item and key not in out:
            out[key] = item[key]
    return out


def code_of(item: dict, taxonomy: dict) -> str:
    return str(taxonomy[item["loai"]]["code"])


def record_number(item: dict, taxonomy: dict) -> str:
    """№29QV1 — dạng đầy đủ, dùng cho banner và thẻ hồ sơ."""
    return f"№{item['so_toan_cuc']}{code_of(item, taxonomy)}{item['so_trong_nhom']}"


def sort_key(item: dict) -> tuple[int, int]:
    return (item["so_toan_cuc"], item["so_trong_nhom"])


def search_tokens(item: dict, taxonomy: dict) -> list[str]:
    """Các cách gõ số hiệu để tìm: 29qv1, no29qv1, qv1, №29qv1."""
    code = code_of(item, taxonomy).lower()
    global_no = item["so_toan_cuc"]
    local_no = item["so_trong_nhom"]
    tokens = {
        f"{global_no}{code}{local_no}",
        f"no{global_no}{code}{local_no}",
        f"№{global_no}{code}{local_no}",
        f"{code}{local_no}",
        f"{global_no}",
    }
    return sorted(tokens)
