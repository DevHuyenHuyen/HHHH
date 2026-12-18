#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tàng Thư Vạn Giới — static site generator.

Đọc data/all.json và sinh website tĩnh trong dist/:
  python3 web/build.py

Không cần Node, npm hay thư viện ngoài.
"""

from __future__ import annotations

import html
import json
import shutil
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DIST = ROOT / "dist"
DATA_FILE = ROOT / "data" / "all.json"
STATS_FILE = ROOT / "data" / "stats.json"
IMAGES = WEB / "images"
MANIFEST = IMAGES / "manifest.json"

sys.path.insert(0, str(ROOT / "data"))

import numbering  # noqa: E402

SITE_NAME = "Tàng Thư Vạn Giới"
SITE_TAGLINE = "Thư viện hồ sơ từ những thế giới giả tưởng"
SITE_DESC = (
    "Thư viện tra cứu các thực thể, khái niệm và quy luật siêu nhiên dùng chung "
    "trong fantasy, khoa huyễn, huyền huyễn, mạt thế và kinh dị — không giới hạn ở "
    "một bộ truyện hay một thế giới nào."
)

TAXONOMY_FILE = ROOT / "data" / "taxonomy.json"


def load_taxonomy() -> dict:
    with TAXONOMY_FILE.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict) or not data:
        raise SystemExit(f"Không đọc được taxonomy: {TAXONOMY_FILE}")
    required = {"label", "plural", "accent", "glyph", "code", "desc", "order"}
    for key, meta in data.items():
        missing = required - set(meta)
        if missing:
            raise SystemExit(f"Taxonomy '{key}' thiếu trường: {', '.join(sorted(missing))}")
    return data


TAXONOMY = load_taxonomy()
TYPES = {key: {**meta, "key": key} for key, meta in TAXONOMY.items()}
TYPE_ORDER = sorted(TYPES, key=lambda key: TYPES[key]["order"])

GENRES = {
    "fantasy": "Fantasy",
    "khoa_huyen": "Khoa huyễn",
    "huyen_huyen": "Huyền huyễn",
    "mat_the": "Mạt thế",
    "kinh_di": "Kinh dị",
    "than_thoai": "Thần thoại",
    "litrpg": "LitRPG",
    "sieu_nhien": "Siêu nhiên",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def strip_accents(text: str) -> str:
    text = text.lower().replace("đ", "d")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return " ".join(text.split())


def tag_label(tag: str) -> str:
    return tag.replace("_", " ")


def paragraphs(text: str) -> str:
    parts = [part.strip() for part in str(text or "").split("\n\n") if part.strip()]
    return "".join(f"<p>{esc(part)}</p>" for part in parts)


def first_paragraph(text: str) -> str:
    return str(text or "").split("\n\n")[0].strip()


def read_json(path: Path, default):
    try:
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def load_data():
    items = read_json(DATA_FILE, [])
    if not isinstance(items, list) or not items:
        raise SystemExit(f"Không đọc được dữ liệu: {DATA_FILE}")
    stats = read_json(STATS_FILE, {})
    for idx, item in enumerate(items):
        item["_order"] = idx
        if not numbering.is_positive_int(item.get("so_toan_cuc")):
            raise SystemExit(f"{item.get('id')}: thiếu so_toan_cuc — chạy data/assign_numbers.py")
        if not numbering.is_positive_int(item.get("so_trong_nhom")):
            raise SystemExit(f"{item.get('id')}: thiếu so_trong_nhom — chạy data/assign_numbers.py")
        item["_number"] = numbering.record_number(item, TYPES)
        item["_code"] = numbering.code_of(item, TYPES)
    return items, stats


def prepare_images(items):
    """Đọc manifest ảnh và trả về map id -> thông tin ảnh hợp lệ."""
    manifest = read_json(MANIFEST, {})
    used = {}
    if not isinstance(manifest, dict):
        return used
    for item in items:
        entry = manifest.get(item["id"])
        if not isinstance(entry, dict):
            continue
        file_name = str(entry.get("file", "")).strip()
        if not file_name:
            continue
        candidate = IMAGES / file_name
        if candidate.is_file():
            used[item["id"]] = {
                "file": file_name,
                "alt": entry.get("alt") or f"Minh họa {item['ten']}",
                "credit": entry.get("credit") or "",
            }
    return used


def copy_assets(image_map):
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy2(WEB / "style.css", DIST / "assets" / "style.css")
    shutil.copy2(WEB / "app.js", DIST / "assets" / "app.js")

    ids = [item["id"] for item in ITEMS]
    entries_js = "window.HSKH_IDS = " + json.dumps(ids, ensure_ascii=False) + ";\n"
    (DIST / "assets" / "entries.js").write_text(entries_js, encoding="utf-8")

    data_out = DIST / "data"
    data_out.mkdir(exist_ok=True)
    shutil.copy2(DATA_FILE, data_out / "all.json")

    if IMAGES.exists():
        images_out = DIST / "images"
        images_out.mkdir(exist_ok=True)
        allowed = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg"}
        for path in IMAGES.iterdir():
            if path.is_file() and path.suffix.lower() in allowed:
                shutil.copy2(path, images_out / path.name)


def nav_html(active: str, base: str) -> str:
    links = [
        ("home", "Trang chủ", "index.html"),
        ("library", "Thư viện", "thu-vien.html"),
        ("about", "Về website", "gioi-thieu.html"),
    ]
    parts = []
    for key, label, href in links:
        cls = ' class="active"' if key == active else ""
        parts.append(f'<a{cls} href="{base}{href}">{label}</a>')
    return "".join(parts)


def header_html(active: str, base: str) -> str:
    return f"""
<header class="site-header">
  <nav class="nav" aria-label="Điều hướng chính">
    <a class="brand" href="{base}index.html">
      <span class="brand-mark" aria-hidden="true">T</span>
      <span>{SITE_NAME}<small>{SITE_TAGLINE}</small></span>
    </a>
    <div class="nav-links" id="nav-links">
      {nav_html(active, base)}
    </div>
    <span class="nav-spacer"></span>
    <a class="nav-saved" href="{base}da-luu.html">Đã lưu <span class="nav-saved-count" data-saved-count>0</span></a>
    <a class="nav-cta" href="{base}thu-vien.html" data-random>Mở ngẫu nhiên <span class="rune" aria-hidden="true">→</span></a>
    <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="nav-links" aria-label="Mở menu">☰</button>
  </nav>
</header>"""


def footer_html(base: str) -> str:
    type_links = "".join(
        f'<a href="{base}thu-vien.html?loai={key}">{TYPES[key]["label"]}</a>'
        for key in TYPE_ORDER
    )
    year = date.today().year
    return f"""
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand" href="{base}index.html">
          <span class="brand-mark" aria-hidden="true">T</span>
          <span>{SITE_NAME}<small>{SITE_TAGLINE}</small></span>
        </a>
        <p>Bách khoa thư các mô-típ, thực thể và quy luật siêu nhiên dùng chung trong tác phẩm giả tưởng. Tổng hợp đa tác phẩm, không giới hạn ở một bộ truyện hay một thế giới nào.</p>
      </div>
      <div class="footer-col">
        <h2>Khám phá</h2>
        <a href="{base}index.html">Trang chủ</a>
        <a href="{base}thu-vien.html">Toàn bộ thư viện</a>
        <a href="{base}gioi-thieu.html">Về website</a>
        <a href="{base}thu-vien.html" data-random>Mở hồ sơ ngẫu nhiên</a>
      </div>
      <div class="footer-col">
        <h2>Nhóm hồ sơ</h2>
        <div class="footer-type-grid">{type_links}</div>
      </div>
    </div>
    <div class="footer-bottom">
      <span>© {year} {SITE_NAME} · {len(ITEMS)} hồ sơ · {len(TYPES)} nhóm thực thể</span>
      <span>Nguồn tham khảo ẩn mặc định · <a href="{base}data/all.json">Tải dữ liệu JSON</a></span>
    </div>
  </div>
</footer>"""


def shell(
    title: str,
    description: str,
    content: str,
    *,
    base: str = "",
    active: str = "",
    body_class: str = "",
) -> str:
    full_title = title if title.startswith(SITE_NAME) else f"{title} · {SITE_NAME}"
    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="theme-color" content="#141210">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(SITE_NAME)}">
  <meta property="og:title" content="{esc(full_title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta name="twitter:card" content="summary">
  <link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
  <script>document.documentElement.classList.add("js");</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&family=Lora:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{base}assets/style.css">
  <script src="{base}assets/entries.js" defer></script>
  <script src="{base}assets/app.js" defer></script>
</head>
<body class="{body_class}" data-base="{base}">
  <div class="read-progress" data-progress aria-hidden="true"></div>
  <a class="skip-link" href="#main">Bỏ qua điều hướng</a>
  {header_html(active, base)}
  <main id="main">
    {content}
  </main>
  {footer_html(base)}
  <button class="to-top" type="button" data-to-top aria-label="Lên đầu trang">↑</button>
  <div class="share-toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>
"""


def badges_html(item) -> str:
    genres = "".join(
        f'<span class="genre-badge">{esc(GENRES.get(g, g))}</span>'
        for g in item["the_loai"]
    )
    return genres


def card_html(item, base: str) -> str:
    t = TYPES[item["loai"]]
    aliases = " · ".join(item.get("ten_khac", [])[:3])
    genres = "".join(
        f'<span class="mini-badge">{esc(GENRES.get(g, g))}</span>'
        for g in item.get("the_loai", [])[:3]
    )
    search_blob = " ".join(
        [
            item["ten"],
            " ".join(item.get("ten_khac", [])),
            item.get("pham_vi", ""),
            item.get("mo_ta", ""),
            t["label"],
            " ".join(numbering.search_tokens(item, TYPES)),
            " ".join(GENRES.get(g, g) for g in item.get("the_loai", [])),
            " ".join(tag_label(tag) for tag in item.get("tags", [])),
            " ".join(
                f'{ex.get("tac_pham", "")} {ex.get("chi_tiet", "")}'
                for ex in item.get("vi_du", [])
            ),
            " ".join(
                section.get("noi_dung", "")
                for section in item.get("bai_viet", [])
                if isinstance(section, dict)
            ),
        ]
    )
    code_lower = f"{item['so_toan_cuc']}{t['code'].lower()}{item['so_trong_nhom']}"
    serial_value = item["_number"].removeprefix("№")
    return f"""
<a class="card" href="{base}muc/{item['id']}.html"
   data-id="{item['id']}" data-type="{item['loai']}"
   data-genres="{' '.join(item.get('the_loai', []))}"
   data-name="{esc(item['ten'])}" data-order="{item['_order']}"
   data-type-order="{t['order']}"
   data-code="{code_lower}"
   data-examples="{len(item.get('vi_du', []))}"
   data-search="{esc(strip_accents(search_blob))}"
   style="--accent:{t['accent']}">
  <div class="card-top">
    <span class="type-badge" style="--accent:{t['accent']}">{t['label']}</span>
  </div>
  <h3 class="card-title">{esc(item['ten'])}</h3>
  {f'<div class="alias-line">{esc(aliases)}</div>' if aliases else ''}
  <p>{esc(item.get('mo_ta', ''))}</p>
  <div class="card-genres">{genres}</div>
  <div class="card-foot"><span class="card-serial" title="Số hiệu lưu trữ"><span class="serial-mark">№</span><span class="serial-value">{serial_value}</span></span><span class="arrow" aria-hidden="true">→</span></div>
</a>"""


def type_cards_html(base: str) -> str:
    counts = Counter(item["loai"] for item in ITEMS)
    return "".join(
        f"""
<a class="cat reveal-on-scroll" href="{base}thu-vien.html?loai={key}" style="--accent:{TYPES[key]['accent']}">
  <span class="cat-ico" aria-hidden="true">{TYPES[key]['code']} · {TYPES[key]['glyph']}</span>
  <span class="count">{counts[key]}</span>
  <h3>{TYPES[key]['label']}</h3>
  <p>{TYPES[key]['desc']}</p>
</a>"""
        for key in TYPE_ORDER
    )


def genre_chips_html(base: str) -> str:
    counts = Counter(g for item in ITEMS for g in item.get("the_loai", []))
    return "".join(
        f'<a class="chip" href="{base}thu-vien.html?the_loai={key}">{esc(label)} <span class="count-badge">{counts[key]}</span></a>'
        for key, label in GENRES.items()
        if counts[key]
    )


def build_home():
    counts = Counter(item["loai"] for item in ITEMS)
    featured_ids = [
        "ngoai-than",
        "orc",
        "rong",
        "van-menh",
        "ragnarok",
        "ma-thuat",
        "di-nang",
        "hop-pandora",
    ]
    by_id = {item["id"]: item for item in ITEMS}
    featured = [by_id[i] for i in featured_ids if i in by_id]
    if len(featured) < len(featured_ids):
        chosen = {x["id"] for x in featured}
        featured += [
            item for item in ITEMS if item["id"] not in chosen
        ][: len(featured_ids) - len(featured)]

    stats = {
        "ho_so": len(ITEMS),
        "nhom": len(TYPES),
        "vi_du": sum(len(i.get("vi_du", [])) for i in ITEMS),
        "the_loai": len({g for i in ITEMS for g in i.get("the_loai", [])}),
    }

    specimen_rows = "".join(
        f'<li><span class="sp-index">{TYPES[k]["code"]}</span>'
        f'<span class="sp-name">{TYPES[k]["label"]}</span>'
        f'<span class="sp-count">{counts[k]:02d}</span></li>'
        for k in TYPE_ORDER
    )

    content = f"""
<section class="hero">
  <div class="wrap">
    <div class="hero-grid">
      <div class="reveal-on-scroll in">
        <span class="eyebrow">Thư viện lưu trữ vạn giới · {stats['ho_so']} hồ sơ</span>
        <h1>Tàng Thư<br><span class="grad">Vạn Giới</span></h1>
        <p class="lead">Tra cứu những <b>thực thể, khái niệm và quy luật siêu nhiên</b> dùng chung trong fantasy, khoa huyễn, huyền huyễn, mạt thế và kinh dị — tổng hợp từ nhiều tác phẩm, không giới hạn ở một bộ truyện hay một thế giới nào.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="thu-vien.html">Khám phá {stats['ho_so']} hồ sơ <span aria-hidden="true">→</span></a>
          <a class="btn btn-ghost" href="gioi-thieu.html">Về website</a>
        </div>
        <div class="hero-meta">
          <span><i></i>{stats['nhom']} nhóm thực thể</span>
          <span><i></i>{stats['vi_du']} ví dụ chéo tác phẩm</span>
          <span><i></i>Nguồn ẩn mặc định</span>
        </div>
      </div>
      <div class="hero-art" aria-hidden="true">
        <div class="specimen">
          <div class="specimen-top">
            <span>Mục lục vạn giới</span>
            <span>№1 → №{stats['ho_so']}</span>
          </div>
          <div class="specimen-rule"></div>
          <ul class="specimen-list">{specimen_rows}</ul>
          <div class="specimen-foot">
            <span>Fantasy · Khoa huyễn · Huyền huyễn · Mạt thế · Kinh dị</span>
            <span class="specimen-stamp">Tra cứu</span>
          </div>
        </div>
      </div>
    </div>
    <div class="stats reveal-on-scroll">
      <div class="stat"><b>{stats['ho_so']}</b><span>Hồ sơ</span></div>
      <div class="stat"><b>{stats['nhom']}</b><span>Nhóm thực thể</span></div>
      <div class="stat"><b>{stats['vi_du']}</b><span>Ví dụ tác phẩm</span></div>
      <div class="stat"><b>{stats['the_loai']}</b><span>Thể loại</span></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div>
        <span class="eyebrow">Danh mục</span>
        <h2>Tám nhóm thực thể</h2>
        <p>Mỗi hồ sơ thuộc đúng một nhóm, nhưng có thể mang nhiều thể loại và tag liên kết chéo.</p>
      </div>
      <a class="link" href="thu-vien.html">Xem toàn bộ →</a>
    </div>
    <div class="cat-grid">{type_cards_html('')}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div>
        <span class="eyebrow">Tuyển chọn</span>
        <h2>Hồ sơ tiêu điểm</h2>
        <p>Tám hồ sơ đại diện cho tám nhóm — từ ngoại thần vũ trụ, chủng tộc cổ xưa đến năng lực và cổ vật phong ấn.</p>
      </div>
      <a class="link" href="thu-vien.html?sort=examples">Nhiều ví dụ nhất →</a>
    </div>
    <div class="grid featured-grid reveal-on-scroll">
      {''.join(card_html(item, '') for item in featured)}
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div>
        <span class="eyebrow">Thể loại</span>
        <h2>Duyệt theo sắc thái</h2>
        <p>Cùng một mô-típ có thể xuất hiện ở fantasy, khoa huyễn, mạt thế hoặc kinh dị với cách xử lý rất khác nhau.</p>
      </div>
    </div>
    <div class="filters">{genre_chips_html('')}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <div>
        <span class="eyebrow">Phương pháp</span>
        <h2>Nguyên tắc biên soạn</h2>
        <p>Bộ dữ liệu được xây dựng để tra cứu mô-típ, không phải để quảng bá hay sao chép một tác phẩm cụ thể.</p>
      </div>
    </div>
    <div class="method-grid">
      <div class="method reveal-on-scroll" data-n="01"><h3>Tổng hợp đa tác phẩm</h3><p>Mỗi hồ sơ mô tả mô-típ lõi, rồi đối chiếu cách nó xuất hiện ở nhiều tác phẩm khác nhau.</p></div>
      <div class="method reveal-on-scroll" data-n="02"><h3>Không gói trong một bộ truyện</h3><p>Tên riêng chỉ dùng làm ví dụ. Hồ sơ mô tả mô-típ chung, không phải wiki riêng của một bộ truyện hay một thế giới.</p></div>
      <div class="method reveal-on-scroll" data-n="03"><h3>Nguồn ẩn mặc định</h3><p>Danh mục tham khảo được gấp gọn trong từng hồ sơ, không chiếm spotlight của nội dung chính.</p></div>
      <div class="method reveal-on-scroll" data-n="04"><h3>Dữ liệu mở</h3><p>Toàn bộ nội dung nằm trong JSON, tách khỏi giao diện và có thể tải về để tra cứu hoặc tái sử dụng.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="cta-band">
      <div>
        <h2>Bắt đầu từ một cái tên.</h2>
        <p>Gõ “rồng”, “nghiệp”, “hệ thống”, “hộp Pandora” hay số hiệu “29qv1” — thư viện tìm được cả khi bạn không gõ dấu.</p>
      </div>
      <div class="hero-actions">
        <a class="btn btn-primary" href="thu-vien.html">Mở thư viện</a>
        <a class="btn btn-ghost" href="thu-vien.html" data-random>Ngẫu nhiên</a>
      </div>
    </div>
  </div>
</section>
"""
    return shell(
        f"{SITE_NAME} — Thư viện hồ sơ vạn giới",
        SITE_DESC,
        content,
        base="",
        active="home",
        body_class="home",
    )


def build_library():
    counts = Counter(item["loai"] for item in ITEMS)
    type_chips = (
        f'<button class="chip active" type="button" data-filter-type="all">Tất cả <span class="count-badge">{len(ITEMS)}</span></button>'
        + "".join(
            f'<button class="chip" type="button" data-filter-type="{key}">{TYPES[key]["label"]} <span class="count-badge">{counts[key]}</span></button>'
            for key in TYPE_ORDER
        )
    )
    genre_options = "".join(
        f'<option value="{key}">{esc(label)}</option>' for key, label in GENRES.items()
    )
    cards = "".join(card_html(item, "") for item in ITEMS)

    content = f"""
<section class="browse-hero">
  <div class="wrap">
    <span class="eyebrow">Thư viện · {len(ITEMS)} hồ sơ</span>
    <h1>Tra cứu <span class="grad">vạn giới</span></h1>
    <p>Tìm theo tên, tên khác, số hiệu hồ sơ, mô tả, thể loại hoặc tag. Bộ lọc chạy ngay trên trình duyệt; địa chỉ trang được cập nhật để bạn chia sẻ một truy vấn cụ thể.</p>
  </div>
</section>

<section class="section" style="padding-top:22px">
  <div class="wrap">
    <div class="toolbar">
      <div class="field field-search">
        <label class="field-label" for="search">Tìm hồ sơ</label>
        <div class="search-wrap">
          <input id="search" type="search" placeholder="Tên, số hiệu (29qv1), tag…" autocomplete="off" spellcheck="false">
        </div>
      </div>
      <div class="field">
        <label class="field-label" for="genre">Thể loại</label>
        <select id="genre">
          <option value="all">Mọi thể loại</option>
          {genre_options}
        </select>
      </div>
      <div class="field">
        <label class="field-label" for="sort">Sắp xếp</label>
        <select id="sort">
          <option value="default">Số hiệu (№1 → №{len(ITEMS)})</option>
          <option value="type">Theo nhóm hồ sơ</option>
          <option value="name">Tên A → Z</option>
          <option value="examples">Nhiều ví dụ trước</option>
        </select>
      </div>
    </div>
    <p class="search-hint">Gõ không dấu hoặc số hiệu hồ sơ · nhấn <kbd>/</kbd> để tìm nhanh</p>

    <div class="filters" role="group" aria-label="Lọc theo nhóm thực thể">{type_chips}</div>

    <h2 class="sr-only">Danh sách hồ sơ</h2>
    <div class="results-bar">
      <p class="result-count" id="result-count">Hiển thị <b>{len(ITEMS)}</b> / {len(ITEMS)} hồ sơ</p>
      <div class="mini-actions">
        <a class="rand-link" href="thu-vien.html" data-random>Mở ngẫu nhiên →</a>
        <button class="btn-clear" type="button" id="clear-filters">Xóa bộ lọc</button>
      </div>
    </div>

    <div class="grid library-grid" id="library-grid">
      {cards}
    </div>
    <div class="empty" id="library-empty" hidden>
      <b>Không tìm thấy hồ sơ</b>
      Thử từ khóa khác, đổi thể loại hoặc xóa bộ lọc.
    </div>

    <noscript>
      <p class="noscript-note">Tìm kiếm và bộ lọc cần JavaScript. Bạn vẫn có thể duyệt toàn bộ {len(ITEMS)} hồ sơ trong danh sách bên trên và mở từng trang chi tiết.</p>
    </noscript>
  </div>
</section>
"""
    return shell(
        "Thư viện hồ sơ",
        f"Tra cứu {len(ITEMS)} hồ sơ về thần linh, chủng tộc, quái vật, khái niệm, hiện tượng, hệ thống, năng lực và vật phẩm hư cấu. Tìm theo tên hoặc số hiệu, lọc theo nhóm và thể loại.",
        content,
        base="",
        active="library",
        body_class="library",
    )


def related_items(item, limit=3):
    by_id = {x["id"]: x for x in ITEMS}
    picked = []
    for related_id in item.get("lien_quan", []):
        other = by_id.get(related_id)
        if other and other["id"] != item["id"] and other not in picked:
            picked.append(other)
            if len(picked) >= limit:
                return picked

    tags = set(item.get("tags", []))
    genres = set(item.get("the_loai", []))
    chosen = {x["id"] for x in picked} | {item["id"]}
    scored = []
    for other in ITEMS:
        if other["id"] in chosen:
            continue
        score = len(tags & set(other.get("tags", []))) * 3
        if other["loai"] == item["loai"]:
            score += 2
        if genres & set(other.get("the_loai", [])):
            score += 1
        if score:
            scored.append((score, other["_order"], other))
    scored.sort(key=lambda row: (-row[0], row[1]))
    picked += [row[2] for row in scored[: limit - len(picked)]]
    if len(picked) < limit:
        chosen = {x["id"] for x in picked} | {item["id"]}
        for other in ITEMS:
            if other["id"] not in chosen:
                picked.append(other)
                chosen.add(other["id"])
                if len(picked) >= limit:
                    break
    return picked


def build_detail(item, image_map):
    t = TYPES[item["loai"]]
    same_type = [x for x in ITEMS if x["loai"] == item["loai"]]
    pos = next(i for i, x in enumerate(same_type) if x["id"] == item["id"])
    prev_item = same_type[pos - 1] if pos > 0 else None
    next_item = same_type[pos + 1] if pos < len(same_type) - 1 else None

    aliases = item.get("ten_khac", [])
    alias_html = (
        f'<p class="detail-aliases"><b>Còn gọi là:</b> {esc(" · ".join(aliases))}</p>'
        if aliases
        else ""
    )
    traits = "".join(f"<li>{esc(x)}</li>" for x in item.get("dac_diem", []))
    examples = "".join(
        f"""
<div class="example">
  <span class="ex-idx" aria-hidden="true">{i + 1}</span>
  <div class="ex-body"><b>{esc(ex.get('tac_pham', ''))}</b><span>{esc(ex.get('chi_tiet', ''))}</span></div>
</div>"""
        for i, ex in enumerate(item.get("vi_du", []))
    )
    sources = "".join(f"<span>{esc(x)}</span>" for x in item.get("nguon", []))

    scope_lead_html = (
        f'<p class="scope-lead"><b>Phạm vi:</b> {esc(item["pham_vi"])}</p>'
        if item.get("pham_vi")
        else ""
    )

    sections = [
        section
        for section in item.get("bai_viet", [])
        if isinstance(section, dict) and str(section.get("noi_dung", "")).strip()
    ]
    def section_html(section: dict, lead: str = "") -> str:
        return (
            f'<section class="article-section"><h2>{esc(section.get("tieu_de", "Nội dung"))}</h2>'
            f'{lead}{paragraphs(section.get("noi_dung", ""))}</section>'
        )

    if sections:
        article_lead_html = section_html(sections[0], scope_lead_html)
        article_rest_html = "".join(section_html(section) for section in sections[1:])
    else:
        article_lead_html = (
            f'<section class="article-section"><h2>Tổng quan</h2>'
            f'{scope_lead_html}{paragraphs(item.get("mo_ta", ""))}</section>'
        )
        article_rest_html = ""

    related = related_items(item, 3)
    related_html = "".join(card_html(x, "../") for x in related)

    image = image_map.get(item["id"])
    if image:
        banner_class = "entity-banner has-image"
        banner_style = (
            f"--accent:{t['accent']};"
            f"background-image:linear-gradient(180deg,rgba(33,27,20,.10),rgba(33,27,20,.74)),url('../images/{quote(image['file'])}')"
        )
        banner_role = f' role="img" aria-label="{esc(image["alt"])}"'
        credit_html = (
            f'<div class="src-list"><span>{esc(image["credit"])}</span></div>'
            if image.get("credit")
            else ""
        )
    else:
        banner_class = "entity-banner"
        banner_style = f"--accent:{t['accent']}"
        banner_role = ""
        credit_html = ""

    prev_html = (
        f'<a href="../muc/{prev_item["id"]}.html"><span class="lbl">← Hồ sơ trước</span><span class="nm">{esc(prev_item["ten"])}</span></a>'
        if prev_item
        else "<span></span>"
    )
    next_html = (
        f'<a class="next" href="../muc/{next_item["id"]}.html"><span class="lbl">Hồ sơ tiếp →</span><span class="nm">{esc(next_item["ten"])}</span></a>'
        if next_item
        else "<span></span>"
    )

    content = f"""
<div class="wrap">
  <div class="crumbs">
    <a href="../index.html">Trang chủ</a><span class="sep">/</span>
    <a href="../thu-vien.html">Thư viện</a><span class="sep">/</span>
    <a href="../thu-vien.html?loai={item['loai']}">{t['label']}</a><span class="sep">/</span>
    <span>{esc(item['ten'])}</span>
  </div>
</div>

<div class="wrap detail detail-wrap">
  <div class="detail-main" style="--accent:{t['accent']}">
    <div class="{banner_class}" style="{banner_style}"{banner_role}>
      <div class="banner-copy">
        <span class="sr-only">Hồ sơ {t['label']}</span>
        <span class="banner-serial" title="Số hiệu lưu trữ">{item['_number']}</span>
        <h1 class="banner-title">{esc(item['ten'])}</h1>
      </div>
    </div>

    {alias_html}
    <div class="detail-actions">
      <button class="copy-btn" type="button" data-copy>Sao chép liên kết</button>
      <a href="../thu-vien.html?loai={item['loai']}">← Cùng nhóm {t['label'].lower()}</a>
      <a href="../thu-vien.html" data-random>Hồ sơ ngẫu nhiên</a>
    </div>

    <div class="save-panel" data-save-panel data-id="{item['id']}">
      <button class="save-btn" type="button" data-save-toggle aria-pressed="false">Lưu hồ sơ</button>
      <div class="save-note" data-save-note-wrap hidden>
        <label for="save-note">Ghi chú của bạn</label>
        <textarea id="save-note" data-save-note rows="3" placeholder="Viết ghi chú cho hồ sơ này…"></textarea>
        <p class="save-status" data-save-status>Tự động lưu trên thiết bị này</p>
      </div>
    </div>

    <div class="prose">
      {article_lead_html}

      <h2>Đặc điểm nhận diện</h2>
      <ul class="trait-list">{traits}</ul>

      {article_rest_html}

      <h2>Dị bản</h2>
      <p class="variant-note">{esc(item.get('bien_the', 'Chưa có ghi chú dị bản.'))}</p>

      <h2>Ví dụ trong tác phẩm</h2>
      <div class="examples">{examples}</div>
    </div>

    <div class="prevnext">
      {prev_html}
      {next_html}
    </div>

    <section class="related">
      <div class="section-head" style="margin-bottom:18px">
        <div><h2 style="margin:0">Hồ sơ liên quan</h2></div>
        <a class="link" href="../thu-vien.html?loai={item['loai']}">Xem thêm →</a>
      </div>
      <div class="grid">{related_html}</div>
    </section>
  </div>

  <aside class="infobox" aria-label="Thông tin nhanh">
    <div class="infobox-head" style="--accent:{t['accent']}">
      <div><b>Hồ sơ thực thể</b><small>{t['label']}</small></div>
    </div>
    <div class="info-group">
      <h2 class="info-group-title">Định danh</h2>
      <div class="info-row"><span class="k">Số hồ sơ</span><span class="v mono">{item['_number']}</span></div>
    </div>
    <div class="info-group">
      <h2 class="info-group-title">Phân loại</h2>
      <div class="info-badges">{badges_html(item)}</div>
    </div>
    <div class="info-group">
      <h2 class="info-group-title">Thống kê</h2>
      <div class="info-stats">
        <span><b>{len(sections) or 1}</b> mục nội dung</span>
        <span><b>{len(item.get('dac_diem', []))}</b> đặc điểm</span>
        <span><b>{len(item.get('vi_du', []))}</b> ví dụ tác phẩm</span>
      </div>
    </div>
    <details>
      <summary>Nguồn tham khảo</summary>
      <div class="src-list">{sources}</div>
      {credit_html}
      <p class="src" style="padding-top:8px">Nguồn được ẩn mặc định và chỉ dùng để đối chiếu nội dung.</p>
    </details>
    <div class="infobox-actions">
      <a href="../thu-vien.html">← Về thư viện</a>
    </div>
  </aside>
</div>
"""
    description = item.get("mo_ta", "")[:180]
    return shell(
        item["ten"],
        description,
        content,
        base="../",
        active="library",
        body_class="detail-page",
    )


def build_about():
    counts = Counter(item["loai"] for item in ITEMS)
    type_rows = "".join(
        f'<li><span class="left"><span class="swatch" style="background:{TYPES[k]["accent"]}"></span><b>{TYPES[k]["label"]}</b> <span class="type-code">{TYPES[k]["code"]}</span></span><span>{counts[k]} hồ sơ</span></li>'
        for k in TYPE_ORDER
    )
    type_list = "".join(
        f'<li><b>{TYPES[k]["label"]}</b> — {TYPES[k]["desc"]}</li>'
        for k in TYPE_ORDER
    )
    genre_count = len({g for item in ITEMS for g in item.get("the_loai", [])})
    example_count = sum(len(item.get("vi_du", [])) for item in ITEMS)
    section_count = sum(len(item.get("bai_viet", [])) for item in ITEMS)

    content = f"""
<section class="page-hero">
  <div class="wrap">
    <span class="eyebrow">Về website</span>
    <h1>Một lối vào<br><span class="grad">vạn giới</span></h1>
    <p class="lead">{SITE_NAME} là thư viện tiếng Việt giúp tra cứu những thực thể, khái niệm và quy luật siêu nhiên dùng chung trong fantasy, khoa huyễn, huyền huyễn, mạt thế và kinh dị. Nội dung được tổng hợp từ nhiều tác phẩm, không thuộc riêng một bộ truyện hay một thế giới nào.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="thu-vien.html">Mở thư viện <span aria-hidden="true">→</span></a>
      <a class="btn btn-ghost" href="thu-vien.html" data-random>Hồ sơ ngẫu nhiên</a>
    </div>
  </div>
</section>

<section class="about-body">
  <div class="wrap about-grid">
    <div class="about-prose">
      <h2>Website này là gì</h2>
      <p>Đây là một thư viện tra cứu các mô-típ quen thuộc của văn học và truyền thông giả tưởng: rồng, ma cà rồng, lời nguyền, hệ thống cấp độ, cổ vật phong ấn, chủng tộc, năng lực… Mỗi hồ sơ trả lời ba câu hỏi cơ bản: khái niệm này là gì, nó vận hành ra sao, và nó xuất hiện như thế nào trong các tác phẩm khác nhau.</p>
      <p>Nội dung được chia thành hai tầng. Phần tóm tắt đủ ngắn để quét nhanh trong thư viện. Khi hồ sơ đã có bài chi tiết, phần này đi sâu vào nguồn gốc, cơ chế, biến thể và ví dụ, phù hợp khi bạn cần hiểu kỹ hoặc đối chiếu nhiều cách xử lý.</p>
      <p class="callout"><b>Hiện trạng biên soạn:</b> <b>{len(ITEMS)} hồ sơ</b> đã có tóm tắt, đặc điểm nhận diện và ví dụ. <b>{len([i for i in ITEMS if i.get('bai_viet')])}</b> hồ sơ đã có bài chi tiết đầy đủ; phần còn lại sẽ được bổ sung dần theo cùng khuôn.</p>

      <h2>Bạn có thể tìm thấy gì</h2>
      <p>Hiện có <b>{len(ITEMS)} hồ sơ</b> trong <b>{len(TYPES)} nhóm</b>:</p>
      <ul>{type_list}</ul>
      <p>Ngoài ra, mỗi hồ sơ còn được gắn với các thể loại như fantasy, khoa huyễn, huyền huyễn, mạt thế, kinh dị, thần thoại, LitRPG và siêu nhiên. Cùng một mô-típ có thể xuất hiện ở nhiều thể loại với sắc thái rất khác nhau.</p>

      <h2>Cách tra cứu</h2>
      <ul>
        <li><b>Tìm kiếm không dấu.</b> Gõ “rong”, “nghiep” hay “he thong” vẫn ra kết quả. Tìm kiếm khớp theo từ và ưu tiên đầu từ, nên “rong” không kéo theo “trong”.</li>
        <li><b>Tìm theo số hiệu.</b> Mỗi hồ sơ có một số hiệu lưu trữ, viết tắt nhóm và số thứ tự trong nhóm — ví dụ <b>№29QV1</b>. Gõ “29qv1” hoặc “qv1” là ra đúng hồ sơ.</li>
        <li><b>Lọc theo nhóm và thể loại.</b> Dùng các nút lọc trong thư viện để thu hẹp phạm vi. Bộ lọc được đồng bộ vào địa chỉ trang, thuận tiện khi muốn chia sẻ một truy vấn cụ thể.</li>
        <li><b>Mở ngẫu nhiên.</b> Nút “Mở ngẫu nhiên” đưa bạn tới một hồ sơ bất kỳ — cách nhanh để khám phá những mục nằm ngoài từ khóa quen thuộc.</li>
        <li><b>Đi theo liên kết.</b> Cuối mỗi hồ sơ có phần hồ sơ liên quan, dựa trên tag, nhóm và thể loại. Đây là cách đọc theo cụm chủ đề thay vì tra từng mục rời rạc.</li>
        <li><b>Lưu để đọc lại.</b> Mỗi hồ sơ có thể được đánh dấu và ghi chú; dữ liệu lưu cục bộ trên thiết bị của bạn (không gửi đi đâu).</li>
      </ul>

      <h2>Một hồ sơ gồm những gì</h2>
      <ul>
        <li><b>Tóm tắt</b> — vài câu nêu định nghĩa lõi, dùng trên card và phần mô tả trang.</li>
        <li><b>Tổng quan và các mục chuyên sâu</b> — phần chính của bài khi hồ sơ đã có bản chi tiết, tùy loại hồ sơ mà đi vào nguồn gốc, cơ chế, văn hóa, sinh thái, hệ quả hoặc cái giá.</li>
        <li><b>Đặc điểm nhận diện</b> — các dấu hiệu thường gặp, trình bày dạng gạch đầu dòng.</li>
        <li><b>Dị bản</b> — những biến thể đáng chú ý và khác biệt giữa các cách xử lý.</li>
        <li><b>Ví dụ trong tác phẩm</b> — tên tác phẩm cụ thể, kèm vai trò của mô-típ trong tác phẩm đó.</li>
        <li><b>Nguồn tham khảo</b> — danh mục đối chiếu, gấp gọn và ẩn mặc định.</li>
      </ul>

      <h2>Nguyên tắc biên soạn</h2>
      <ul>
        <li><b>Ưu tiên mô-típ dùng chung.</b> Hồ sơ phải đúng với nhiều tác phẩm, không chỉ đúng với một bộ. Tên riêng của nhân vật hoặc thương hiệu chỉ xuất hiện trong phần ví dụ.</li>
        <li><b>Tách khái niệm khi cần.</b> Nếu hai dị bản khác nhau về nguồn gốc, cơ chế hoặc vai trò, chúng được tách thành hồ sơ riêng và ghi rõ phạm vi. Một hồ sơ không trộn những truyền thống không liên quan.</li>
        <li><b>Ví dụ phải cụ thể.</b> Mỗi hồ sơ có nhiều tác phẩm đối chiếu, hạn chế các nhãn chung như “nhiều fantasy” hoặc “nhiều web novel”.</li>
        <li><b>Không đưa lời khuyên sáng tác.</b> Đây là nơi tra cứu và mô tả, không phải sách hướng dẫn viết truyện. Việc sáng tác thuộc về người viết.</li>
        <li><b>Nguồn ẩn mặc định.</b> Danh mục tham khảo được gấp gọn trong từng hồ sơ để không chiếm chỗ của nội dung chính, nhưng vẫn có thể mở ra khi cần kiểm chứng.</li>
      </ul>

      <h2>Số hiệu hồ sơ</h2>
      <p>Mỗi hồ sơ được cấp một số hiệu lưu trữ theo dạng <b>№[số toàn cục][mã nhóm][số trong nhóm]</b>. Ví dụ <b>№29QV1</b> là hồ sơ thứ 29 được nhập vào thư viện, thuộc nhóm Quái vật (QV) và là hồ sơ đầu tiên của nhóm đó.</p>
      <ul>
        <li><b>Số toàn cục</b> đếm theo thứ tự nhập hồ sơ vào thư viện, không theo nhóm.</li>
        <li><b>Số trong nhóm</b> đếm riêng từng nhóm, cũng theo thứ tự nhập.</li>
        <li><b>Số được giữ cố định.</b> Sửa nội dung không đổi số; hồ sơ bị bỏ sẽ để trống số và không cấp lại cho hồ sơ khác.</li>
      </ul>
      <p>Vì số toàn cục theo thứ tự nhập, khi duyệt riêng một nhóm bạn sẽ thấy số nhảy — đó là dấu vết thời điểm hồ sơ được đưa vào thư viện, không phải thứ hạng hay mức độ mạnh yếu.</p>

      <h2>Về hình ảnh</h2>
      <p>Mỗi hồ sơ mặc định dùng một banner tối với chữ chìm là số hiệu lưu trữ của hồ sơ, tô theo màu của nhóm. Cách này giữ website nhẹ, đồng nhất và không phụ thuộc vào ảnh ngoài. Khi một hồ sơ có ảnh minh họa, ảnh sẽ thay thế nền banner; nếu ảnh được thay hoặc thu hồi, giao diện tự quay về banner số hiệu.</p>
      <p>Website không hiển thị nguồn ảnh mặc định. Phần ghi nhận ảnh, nếu có, nằm trong mục nguồn gấp gọn của hồ sơ.</p>

      <h2>Dữ liệu</h2>
      <p>Toàn bộ nội dung được lưu ở dạng JSON, tách khỏi giao diện. Bạn có thể tải về để tra cứu ngoại tuyến, đối chiếu hoặc dùng làm chất liệu cho dự án khác.</p>
      <a class="download-card" href="data/all.json" download>
        <span class="dl-ico" aria-hidden="true">↓</span>
        <span><b>Tải toàn bộ dữ liệu JSON</b><small>{len(ITEMS)} hồ sơ · UTF-8 · {section_count} mục nội dung chi tiết</small></span>
      </a>
      <div class="callout"><b>Lưu ý:</b> đây là bách khoa thư mô-típ, không phải wiki canon của một tác phẩm cụ thể. Chi tiết trong từng tác phẩm có thể khác với mô tả chung; phần ví dụ chỉ ra cách mô-típ được sử dụng trong từng trường hợp.</div>
    </div>

    <aside class="about-side">
      <div class="side-card">
        <h3>Tổng quan dữ liệu</h3>
        <ul class="type-list">{type_rows}</ul>
      </div>
      <div class="side-card">
        <h3>Bắt đầu</h3>
        <p>Duyệt toàn bộ hồ sơ, mở ngẫu nhiên hoặc tải dữ liệu về máy.</p>
        <p><a href="thu-vien.html">→ Mở thư viện</a></p>
        <p><a href="thu-vien.html" data-random>→ Hồ sơ ngẫu nhiên</a></p>
        <p><a href="data/all.json" download>→ Tải JSON</a></p>
      </div>
      <div class="side-card">
        <h3>Phạm vi</h3>
        <p>{len(ITEMS)} hồ sơ · {len(TYPES)} nhóm · {example_count} ví dụ tác phẩm.<br>Tập trung vào mô-típ dùng chung. Tổ chức, phe phái và địa danh độc lập không thành hồ sơ riêng; chúng chỉ xuất hiện trong phần ví dụ.</p>
      </div>
    </aside>
  </div>
</section>
"""
    return shell(
        "Về website",
        f"Giới thiệu {SITE_NAME}: thư viện tra cứu thần linh, chủng tộc, quái vật, khái niệm, hiện tượng, hệ thống, năng lực và vật phẩm hư cấu theo số hiệu hồ sơ.",
        content,
        base="",
        active="about",
        body_class="about",
    )


def build_saved():
    index = [
        {
            "id": item["id"],
            "ten": item["ten"],
            "so": item["_number"],
            "accent": TYPES[item["loai"]]["accent"],
        }
        for item in ITEMS
    ]
    index_json = json.dumps(index, ensure_ascii=False).replace("<", chr(92) + "u003c")
    content = f"""
<section class="page-hero saved-hero">
  <div class="wrap">
    <span class="eyebrow">Tủ cá nhân · {len(ITEMS)} hồ sơ trong thư viện</span>
    <h1>Hồ sơ <span class="grad">đã lưu</span></h1>
    <p class="lead">Những hồ sơ bạn đánh dấu để đọc lại, kèm ghi chú riêng. Dữ liệu chỉ lưu trên thiết bị này.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="thu-vien.html">Mở thư viện <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="saved-head">
      <h2>Đã lưu <span class="saved-total" data-saved-total>0</span></h2>
      <p>Ghi chú được tự động lưu khi bạn gõ trong trang hồ sơ.</p>
    </div>
    <div class="saved-list" data-saved-list></div>
    <div class="empty saved-empty" data-saved-empty>
      <b>Chưa có hồ sơ nào</b>
      Bấm “Lưu hồ sơ” trong trang chi tiết để đưa hồ sơ vào đây.
    </div>
  </div>
</section>
<script type="application/json" id="saved-index">{index_json}</script>
"""
    return shell(
        "Hồ sơ đã lưu",
        "Danh sách hồ sơ bạn đã lưu để đọc lại, kèm ghi chú cá nhân — lưu trên thiết bị này.",
        content,
        active="library",
        body_class="saved-page",
    )


def build_404():
    content = """
<section class="page-hero">
  <div class="wrap">
    <span class="eyebrow">Lạc đường · 404</span>
    <h1>Trang này <span class="grad">không tồn tại</span></h1>
    <p class="lead">Có thể hồ sơ đã được đổi tên, hoặc đường dẫn bị gõ sai. Hãy quay lại thư viện để tra cứu tiếp.</p>
    <div class="hero-actions">
      <a class="btn btn-primary" href="thu-vien.html">Mở thư viện</a>
      <a class="btn btn-ghost" href="index.html">Về trang chủ</a>
    </div>
  </div>
</section>
<section class="section"><div class="wrap"><div class="empty"><b>Không tìm thấy hồ sơ</b>Bạn có thể dùng tìm kiếm trong thư viện hoặc mở ngẫu nhiên một mục.</div></div></section>
"""
    return shell("Không tìm thấy trang", "Trang không tồn tại.", content, base="", active="")


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="6" fill="#141210"/>
  <rect x="1" y="1" width="62" height="62" rx="5" fill="none" stroke="#e8dcc7" stroke-opacity=".24"/>
  <text x="32" y="46" text-anchor="middle" font-family="Georgia, serif" font-size="38" font-weight="600" fill="#c79a5b">T</text>
</svg>
"""

ROBOTS = "User-agent: *\nAllow: /\n"


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main():
    global ITEMS
    ITEMS, _stats = load_data()
    image_map = prepare_images(ITEMS)
    copy_assets(image_map)

    write(DIST / "index.html", build_home())
    write(DIST / "thu-vien.html", build_library())
    write(DIST / "gioi-thieu.html", build_about())
    write(DIST / "da-luu.html", build_saved())
    write(DIST / "404.html", build_404())
    write(DIST / "favicon.svg", FAVICON)
    write(DIST / "robots.txt", ROBOTS)

    for item in ITEMS:
        write(DIST / "muc" / f"{item['id']}.html", build_detail(item, image_map))

    detailed = sum(1 for item in ITEMS if item.get("bai_viet"))
    print(f"Đã build {len(ITEMS)} hồ sơ + 5 trang chính vào {DIST}")
    print(f"Bài chi tiết: {detailed}/{len(ITEMS)} · Ảnh đang dùng: {len(image_map)}")
    print("Xem thử: python3 -m http.server 8080 -d dist")


if __name__ == "__main__":
    main()
