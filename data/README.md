# Bộ dữ liệu Tàng Thư Vạn Giới

Thư mục này chứa dữ liệu JSON cho bộ bách khoa thư. Website trong `../web/` đọc `all.json` để build. Quy chuẩn biên soạn chi tiết nằm trong [`STYLE.md`](STYLE.md).

## Cấu trúc

| File | Loại | Số mục |
|---|---|---:|
| `than-linh.json` | Thần linh | 28 |
| `chung-toc.json` | Chủng tộc | 4 |
| `quai-vat.json` | Quái vật | 24 |
| `khai-niem.json` | Khái niệm | 28 |
| `hien-tuong.json` | Hiện tượng | 22 |
| `he-thong.json` | Hệ thống | 14 |
| `nang-luc.json` | Năng lực | 12 |
| `vat-pham.json` | Vật phẩm | 18 |
| `all.json` | Gộp toàn bộ | 150 |
| `taxonomy.json` | Nhãn, mã nhóm, màu, glyph, thứ tự 8 loại | — |
| `numbering.py` | Quy tắc cấp số hiệu hồ sơ | — |
| `store.py` | Ghi `all.json` + file phụ (dùng chung) | — |
| `index.json` | Danh mục rút gọn | 150 |
| `stats.json` | Thống kê | — |

Các file theo loại và `index.json`, `stats.json` là **đầu ra phụ**, sinh lại bằng `store.write_derived()`; không sửa tay. Nguồn chính để build website là `all.json`.

Hiện `rong` là hồ sơ mẫu có `bai_viet` đầy đủ; các hồ sơ còn lại đang để trống phần này và dùng `mo_ta` làm tổng quan trên website. Khi bổ sung nội dung, cập nhật từng hồ sơ bằng `update_entry.py` (có backup tự động) hoặc gộp batch bằng `merge.py`.

## Schema mỗi mục

```jsonc
{
  "id": "rong",
  "ten": "Rồng phương Tây",
  "ten_khac": ["Western Dragon", "Dragon", "Wyrm"],
  "loai": "quai_vat",
  "so_toan_cuc": 29,
  "so_trong_nhom": 1,
  "the_loai": ["fantasy", "than_thoai", "huyen_huyen"],
  "pham_vi": "Rồng trong truyền thống phương Tây...",
  "mo_ta": "Tóm tắt 25–40 từ, dùng cho card và meta description.",
  "bai_viet": [
    { "tieu_de": "Tổng quan", "noi_dung": "Đoạn 50–90 từ." }
  ],
  "dac_diem": ["5–7 gạch đầu dòng"],
  "vi_du": [
    { "tac_pham": "The Hobbit", "chi_tiet": "Một câu mô tả." }
  ],
  "bien_the": "30–60 từ về các dị bản.",
  "lien_quan": ["rong-phuong-dong"],
  "tags": ["rong", "huyen_thoai"],
  "nguon": ["Wikipedia (Dragon)", "TV Tropes"]
}
```

### Trường bắt buộc

`id`, `ten`, `ten_khac`, `loai`, `so_toan_cuc`, `so_trong_nhom`, `the_loai`, `mo_ta`, `bai_viet`, `dac_diem`, `vi_du`, `bien_the`, `tags`, `nguon`.

`so_toan_cuc` và `so_trong_nhom` do máy cấp, không tự sửa; xem mục **Số hiệu hồ sơ** bên dưới.

Trong giai đoạn biên soạn, `bai_viet` có thể để mảng rỗng; website sẽ dùng `mo_ta` làm phần tổng quan. Khi đã có bài chi tiết, cần ít nhất 3 mục.

### Trường tùy chọn

- `pham_vi` — một câu nêu rõ hồ sơ bao gồm và loại trừ gì. Bắt buộc với tên dễ nhầm.
- `lien_quan` — mảng id của 3–5 hồ sơ liên quan. Nếu bỏ trống, website tự tính theo tag.

## Loại hợp lệ

`than_linh`, `chung_toc`, `quai_vat`, `khai_niem`, `hien_tuong`, `he_thong`, `nang_luc`, `vat_pham`.

Nhãn hiển thị, mã nhóm (`code`), màu, glyph và thứ tự nằm trong `taxonomy.json`. Không hardcode loại hay mã nhóm trong giao diện.

## Nguyên tắc nội dung

- Chỉ gồm **khái niệm/mô-típ dùng chung** ở nhiều tác phẩm, không thuộc riêng một bộ truyện hay một thế giới.
- Tên tác phẩm cụ thể chỉ xuất hiện trong `vi_du` làm ví dụ.
- Một hồ sơ = một khái niệm. Tách khi khác biệt lớn; ghi `pham_vi` khi tên dễ nhầm.
- `mo_ta` là tóm tắt ngắn; `bai_viet` là phần chi tiết.
- `nguon` để kiểm chứng, **không hiển thị mặc định** trên website.
- Không có mục “góc sáng tác” hay lời khuyên viết truyện.

## Số hiệu hồ sơ

Mã hiển thị: **№[toàn cục][mã nhóm][số trong nhóm]** — ví dụ `№29QV1`.

- `so_toan_cuc` tăng theo thứ tự nhập hồ sơ vào `all.json`, không theo nhóm.
- `so_trong_nhom` đếm riêng từng nhóm, cũng theo thứ tự nhập.
- Mã cấp một lần rồi giữ cố định; xoá hồ sơ để trống số, không cấp lại.
- Thứ tự trong `all.json` được giữ nguyên để số toàn cục không đổi, nên khi duyệt một nhóm riêng số sẽ nhảy.

```bash
# Cấp số cho hồ sơ còn thiếu (không đổi số đã cấp)
python3 data/assign_numbers.py
python3 data/assign_numbers.py --dry-run
```

## Kiểm tra và gộp dữ liệu

```bash
# Kiểm tra schema, id trùng, liên kết hỏng
python3 data/validate.py

# Cập nhật một hồ sơ đã có (tự tạo bản lưu nén trong backups/)
python3 data/update_entry.py data/batches/rong.json

# Gộp trọn bộ lô hồ sơ, gồm cả các mục mới trong new-entries.plan.json
python3 data/merge.py <thư-mục-batch-đầy-đủ>

# Build lại website
python3 web/build.py
```

`merge.py` sẽ thay hồ sơ cũ theo `id`, thêm hồ sơ mới, cấp số hiệu cho mục mới, sắp xếp theo taxonomy và ghi lại toàn bộ file phụ.

## Quy định sao lưu

Trước mọi thay đổi file nguồn, lưu bản cũ dưới dạng nén:

```bash
python3 tools/archive.py snapshot --note "before sua <noi dung>" data/all.json
python3 tools/archive.py snapshot --full --note "thang 12"   # toàn bộ data/ web/ tools/
python3 tools/archive.py list
```

Bản lưu nằm trong `backups/` ở gốc dự án, tên `YYYYMMDD-HHMMSS-<ghi-chu>.tar.gz`, kèm `MANIFEST.txt` ghi thời điểm, danh sách file và sha256. Không ghi đè bản cũ.
