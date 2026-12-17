#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chuyển bộ dữ liệu 150 mục sang taxonomy 8 loại + schema nội dung 2 tầng.

Chạy một lần:
    python3 data/migrate_v2.py

Script giữ nguyên id và thứ tự mục, chỉ đổi loại, đổi tên các mục dễ nhầm,
và thêm các trường mới với giá trị rỗng để build/validator xử lý.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALL = ROOT / "all.json"

RECLASSIFY = {
    # Quái vật có xã hội/văn hóa -> Chủng tộc
    "orc": "chung_toc",
    "goblin": "chung_toc",
    "nhan-ngu": "chung_toc",
    "yeu-tinh": "chung_toc",
    # Năng lực cá nhân -> Năng lực
    "di-nang": "nang_luc",
    "ngoai-cam": "nang_luc",
    "dieu-khien-tam-tri": "nang_luc",
    "hoi-phuc": "nang_luc",
    "bat-tu": "nang_luc",
    "bien-hinh": "nang_luc",
    "tang-hinh": "nang_luc",
    "ngung-dong-thoi-gian": "nang_luc",
    "tien-kien": "nang_luc",
    "hap-thu-nang-luong": "nang_luc",
    "trieu-hoi": "nang_luc",
    "dich-chuyen": "nang_luc",
}

RENAMES = {
    "rong": {
        "ten": "Rồng phương Tây",
        "ten_khac": ["Western Dragon", "Dragon", "Wyrm"],
        "pham_vi": "Hồ sơ này mô tả rồng trong truyền thống phương Tây: sinh vật có cánh, phun lửa hoặc hơi thở nguyên tố, giữ kho báu và thường đối đầu với con người.",
        "mo_ta": "Sinh vật bò sát khổng lồ có cánh trong truyền thống phương Tây, thường phun lửa, giữ kho báu và sở hữu trí tuệ cổ xưa.",
        "tags": ["rong", "rong_phuong_tay", "huyen_thoai"],
    },
    "yeu-tinh": {
        "ten": "Yêu Tinh (Fairy)",
        "ten_khac": ["Fairy", "Pixie", "Sprite", "Fae nhỏ"],
        "pham_vi": "Hồ sơ này nói về fairy — sinh vật nhỏ gắn với thiên nhiên trong truyền thống châu Âu. Không bao gồm goblin, jinn hay các loại yêu quái khác cùng tên trong tiếng Việt.",
        "mo_ta": "Sinh vật nhỏ gắn với thiên nhiên và phép thuật trong truyền thống châu Âu, có thể ban phước hoặc gieo rắc trò tai quái.",
        "tags": ["fairy", "yeu_tinh", "fae", "thien_nhien"],
    },
    "quy": {
        "ten": "Quỷ (Demon)",
        "ten_khac": ["Demon", "Fiend", "Ác Quỷ"],
        "pham_vi": "Hồ sơ này nói về demon — thực thể siêu nhiên từ cõi khác, thường gắn với cám dỗ và giao kèo. Không bao gồm hồn ma (ghost) hay quỷ trong văn hóa dân gian Việt Nam.",
        "mo_ta": "Thực thể siêu nhiên đến từ cõi khác, thường gắn với cám dỗ, giao kèo và sức mạnh đối kháng thần thánh.",
        "tags": ["demon", "quy", "ac", "giao_keo"],
    },
}


def main() -> None:
    items = json.loads(ALL.read_text(encoding="utf-8"))
    seen = set()
    for item in items:
        if item["id"] in seen:
            raise SystemExit(f"Trùng id: {item['id']}")
        seen.add(item["id"])

        item["bai_viet"] = item.get("bai_viet") or []
        item["lien_quan"] = item.get("lien_quan") or []
        if "pham_vi" not in item:
            item["pham_vi"] = ""

        if item["id"] in RECLASSIFY:
            item["loai"] = RECLASSIFY[item["id"]]

        if item["id"] in RENAMES:
            item.update(RENAMES[item["id"]])

    ALL.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Đã migrate {len(items)} mục sang schema v2.")


if __name__ == "__main__":
    main()
