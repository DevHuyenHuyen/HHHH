# Hình ảnh hồ sơ

Thư mục này chứa ảnh minh họa tùy chọn cho từng hồ sơ.

## Cách thêm / thay ảnh

1. Đặt file ảnh vào thư mục này, ví dụ `rong.jpg`.
2. Mở (hoặc tạo) `manifest.json` và thêm một mục theo `id` của hồ sơ:

```json
{
  "rong": {
    "file": "rong.jpg",
    "alt": "Minh họa rồng",
    "credit": "Nguồn ảnh (ẩn)"
  }
}
```

3. Chạy lại build:

```bash
python3 web/build.py
```

Ảnh sẽ xuất hiện thành banner trong trang chi tiết `dist/muc/rong.html`.

## Thu hồi ảnh

- Xóa mục của hồ sơ khỏi `manifest.json`, hoặc xóa file ảnh, rồi build lại.
- Giao diện sẽ tự quay về banner “sigil” chữ cái đầu.

## Định dạng hỗ trợ

`.jpg`, `.jpeg`, `.png`, `.webp`, `.avif`, `.gif`, `.svg`.

## Ghi chú

- Ảnh chỉ dùng cho giao diện; không hiển thị công khai trường `credit` (nằm trong mục nguồn gấp gọn).
- Các file `.md` và `.json` trong thư mục này không được copy vào `dist/`.
- Nếu không có `manifest.json`, website vẫn hoạt động bình thường với banner mặc định.
