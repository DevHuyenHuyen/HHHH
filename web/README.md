# Tàng Thư Vạn Giới — website

Website tĩnh cho bộ dữ liệu 150 hồ sơ thực thể hư cấu. Không cần Node.js, npm hay framework.

## Cấu trúc

```
data/
  all.json          # toàn bộ hồ sơ (nguồn chính để build)
  taxonomy.json     # 8 loại: nhãn, mã nhóm, màu, glyph, thứ tự
  numbering.py      # quy tắc số hiệu hồ sơ
  stats.json        # thống kê
web/
  build.py          # generator Python
  style.css         # design system
  app.js            # tìm kiếm, lọc, tương tác
  images/           # ảnh tùy chọn + manifest.json
backups/            # bản lưu nén .tar.gz
dist/               # đầu ra (tự sinh, không sửa tay)
```

## Build

```bash
python3 web/build.py
```

Kết quả:

- `dist/index.html` — trang chủ
- `dist/thu-vien.html` — thư viện + tìm kiếm/lọc
- `dist/gioi-thieu.html` — giới thiệu website
- `dist/da-luu.html` — hồ sơ đã lưu (lưu trên trình duyệt)
- `dist/muc/<id>.html` — 150 trang chi tiết
- `dist/assets/style.css`, `dist/assets/app.js`
- `dist/data/all.json` — bản tải xuống
- `dist/favicon.svg`, `dist/robots.txt`

## Xem thử

```bash
python3 -m http.server 8080 -d dist
```

Mở `http://localhost:8080`.

## Triển khai

### Cloudflare Pages

- Build command: `python3 web/build.py`
- Output directory: `dist`

### GitHub Pages / Netlify

Chạy `python3 web/build.py` trong CI rồi deploy thư mục `dist`.

## Tìm kiếm và số hiệu

Tìm kiếm chạy phía trình duyệt, không phân biệt hoa thường và **không cần gõ dấu**. Có thể tìm bằng số hiệu hồ sơ: `29qv1`, `qv1` hoặc `№29QV1`. Bộ lọc theo nhóm, thể loại và sắp xếp được đồng bộ vào URL:

```
thu-vien.html?q=rong&loai=quai_vat&the_loai=fantasy&sort=default
```

Giá trị `sort`: `default` (số hiệu tăng dần), `type` (theo nhóm), `name` (tên A → Z), `examples` (nhiều ví dụ trước).

Phím tắt: `/` hoặc `Ctrl/Cmd + K` để focus ô tìm kiếm; `Esc` để bỏ focus.

## Thay ảnh

Xem `web/images/README.md`. Tóm tắt: thêm file vào `web/images/`, khai báo trong `web/images/manifest.json`, chạy lại build. Xóa mục khỏi manifest để thu hồi ảnh.

## Thêm hoặc sửa dữ liệu

1. Với hồ sơ đã có, đặt bản cập nhật vào `data/batches/` rồi chạy `python3 data/update_entry.py data/batches/<ten-file>.json`; script tự tạo bản lưu nén trước khi ghi và giữ nguyên số hiệu.
2. `python3 data/merge.py <thư-mục-batch-đầy-đủ>` chỉ dùng khi gộp trọn bộ lô hồ sơ, gồm cả các mục mới trong `data/new-entries.plan.json`.
3. Hồ sơ mới được cấp số hiệu bằng `python3 data/assign_numbers.py`.
4. Giữ schema trong `data/STYLE.md`: `id`, `ten`, `ten_khac`, `loai`, `so_toan_cuc`, `so_trong_nhom`, `the_loai`, `mo_ta`, `bai_viet`, `dac_diem`, `vi_du`, `bien_the`, `tags`, `nguon`.
5. Chạy `python3 data/validate.py`, sau đó `python3 web/build.py`.

`id` phải duy nhất và không chứa dấu cách. `loai` phải là một trong 8 loại trong `data/taxonomy.json`. Mã nhóm (`TL`, `CT`, …) cũng nằm trong taxonomy; thêm loại mới chỉ cần bổ sung `code` và các trường còn lại, giao diện và bộ lọc sẽ tự cập nhật.
