# Tàng Thư Vạn Giới

Thư viện tiếng Việt về **150 thực thể, khái niệm và quy luật siêu nhiên** dùng chung trong fantasy, khoa huyễn, huyền huyễn, mạt thế và kinh dị.

Mỗi hồ sơ gồm hai tầng: **tóm tắt ngắn** để tra cứu nhanh và **bài chi tiết** về nguồn gốc, cơ chế, dị bản, ví dụ qua nhiều tác phẩm. Bộ dữ liệu không giới hạn ở một bộ truyện hay một thế giới nào.

## Cấu trúc

```
data/                 # dữ liệu JSON (all.json + 8 file theo loại + taxonomy)
  numbering.py        # quy tắc số hiệu hồ sơ
  store.py            # ghi all.json + file phụ, dùng chung cho các script
tools/
  archive.py          # sao lưu nén trước mỗi lần sửa
web/
  build.py            # sinh website tĩnh bằng Python
  style.css           # design system
  app.js              # tìm kiếm, lọc, tương tác
  images/             # ảnh tùy chọn + manifest.json
backups/              # bản lưu .tar.gz (mỗi lần thay đổi một bản)
dist/                 # đầu ra đã build
```

## Chạy

```bash
python3 web/build.py
python3 -m http.server 8080 -d dist
```

Mở <http://localhost:8080>. Không cần Node.js hay thư viện ngoài.

## Tính năng

- 8 nhóm: Thần linh · Chủng tộc · Quái vật · Khái niệm · Hiện tượng · Hệ thống · Năng lực · Vật phẩm
- Số hiệu lưu trữ cho từng hồ sơ, dạng `№29QV1` (xem bên dưới)
- Tìm kiếm **không dấu**, tìm cả bằng số hiệu (`29qv1`, `qv1`), lọc theo nhóm/thể loại, sắp xếp, đồng bộ URL
- 199 trang hồ sơ + hồ sơ liên quan + điều hướng trước/sau
- Nút mở ngẫu nhiên, sao chép liên kết, menu di động, chế độ giảm chuyển động
- Banner ảnh tùy chọn, thay/thu hồi ảnh nhanh qua `web/images/manifest.json`

## Số hiệu hồ sơ

Mã hiển thị: **№[toàn cục][mã nhóm][số trong nhóm]** — ví dụ `№29QV1`.

- Số toàn cục đếm theo **thứ tự nhập** hồ sơ vào thư viện, tăng vô hạn.
- Số trong nhóm đếm riêng từng nhóm, cũng theo thứ tự nhập.
- Mã nhóm: `TL` `CT` `QV` `KN` `HT` `HE` `NL` `VP`.
- Số được cấp một lần và **giữ cố định**; hồ sơ bị bỏ để trống số, không cấp lại.
- Vì số toàn cục theo thứ tự nhập, số trong một nhóm sẽ nhảy — đó là chủ ý, không phải lỗi.
- URL vẫn dùng slug (`/muc/rong.html`); số hiệu dùng để hiển thị và tra cứu.

Cấp số cho hồ sơ mới: `python3 data/assign_numbers.py` (chỉ điền số còn thiếu, không đổi số cũ).

## Dữ liệu

- `data/all.json` là nguồn chính để build.
- Hiện có 199 hồ sơ; 5 hồ sơ đã có `bai_viet` chi tiết đầy đủ (`rong`, `ma-ca-rong`, `nguoi-soi`, `van-menh`, `linh-hon`), các hồ sơ còn lại dùng tóm tắt và sẽ được bổ sung dần.
- `data/taxonomy.json` quy định 8 loại, mã nhóm, màu, glyph và thứ tự.
- `data/STYLE.md` là quy chuẩn biên soạn.
- `python3 data/validate.py` kiểm tra schema, số hiệu và liên kết.
- `python3 data/update_entry.py data/batches/rong.json` cập nhật một hồ sơ đã có (tự sao lưu, giữ nguyên số hiệu).
- `python3 data/merge.py <thư-mục-batch-đầy-đủ>` chỉ dùng khi gộp trọn bộ lô hồ sơ, gồm cả các mục mới trong `data/new-entries.plan.json`.

## Quy định sao lưu

**Mọi thay đổi phải lưu bản cũ trước khi ghi.** Bản lưu là file nén `.tar.gz` trong `backups/`, không ghi đè.

```bash
python3 tools/archive.py snapshot --note "before sua ho so" data/all.json
python3 tools/archive.py snapshot --full --note "thang 12"     # toàn bộ nguồn
python3 tools/archive.py list                                  # xem các bản lưu
python3 tools/archive.py check backups/<file>.tar.gz           # kiểm tra sha256
python3 tools/archive.py restore --from backups/<file>.tar.gz --dry-run
python3 tools/archive.py restore --from backups/<file>.tar.gz
```

Mỗi archive chứa đúng các file thay đổi + `MANIFEST.txt` (thời điểm, ghi chú, dung lượng, sha256). `data/update_entry.py` tự tạo bản lưu trước khi ghi. Nén gzip đưa `all.json` từ ~186 KB xuống ~35 KB, nên giữ toàn bộ lịch sử cũng không tốn chỗ.

## Thay ảnh

Xem `web/images/README.md`. Tóm tắt: đặt ảnh vào `web/images/`, khai báo `{ "id": { "file": "..." } }` trong `manifest.json`, build lại. Xóa mục khỏi manifest để quay về banner số hiệu.

## Triển khai

- **Cloudflare Pages**: build command `python3 web/build.py`, output `dist`
- **GitHub Pages**: workflow `.github/workflows/pages.yml` tự chạy `python3 web/build.py` rồi deploy `dist`
- **Netlify**: chạy build trong CI rồi deploy `dist`

Chi tiết: `web/README.md`.
