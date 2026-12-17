# Quy chuẩn biên soạn — Hồ Sơ Khoa Huyễn

Tài liệu này là hợp đồng nội dung cho mọi hồ sơ. Mục tiêu: một bách khoa thư tra cứu, trung lập, có chiều sâu, dùng được cho cả đọc nhanh lẫn tìm hiểu kỹ.

## 1. Nguyên tắc cốt lõi

1. **Một hồ sơ = một khái niệm có định nghĩa thống nhất.** Không trộn hai truyền thống khác nhau vào cùng một hồ sơ nếu chúng không thực sự liên quan.
2. **Ưu tiên mô-típ dùng chung.** Chỉ nhận khái niệm xuất hiện ở nhiều tác phẩm. Tên riêng của một IP chỉ dùng làm ví dụ.
3. **Tách khi khác biệt lớn.** Nếu hai dị bản có cơ chế, nguồn gốc hoặc vai trò khác nhau, tách thành hai hồ sơ và ghi rõ phạm vi.
4. **Không nhắc dị bản không liên quan.** Hồ sơ “Rồng phương Tây” không cần nói về rồng phương Đông; chỉ để liên kết ở cuối nếu cần.
5. **Không đưa lời khuyên sáng tác.** Đây là wiki tra cứu, không phải sách hướng dẫn viết truyện. Không có mục “góc sáng tác”, “nên viết thế nào”, “tránh cliché”.
6. **Trung lập, không chép nguyên văn.** Tổng hợp từ nhiều nguồn, không sao chép câu chữ của wiki hay tác phẩm.
7. **Không bịa chi tiết.** Nếu không chắc một chi tiết thuộc tác phẩm nào, dùng mô tả chung hoặc bỏ. Không gán sai chi tiết cho tác phẩm nổi tiếng.

## 2. Schema mỗi mục

```jsonc
{
  "id": "rong",
  "ten": "Rồng phương Tây",
  "ten_khac": ["Western Dragon", "Dragon", "Wyrm"],
  "loai": "quai_vat",
  "the_loai": ["fantasy", "than_thoai", "huyen_huyen"],
  "pham_vi": "Rồng trong truyền thống phương Tây: sinh vật có cánh, phun lửa, giữ kho báu.",
  "mo_ta": "Tóm tắt 25–40 từ, dùng cho card và meta description.",
  "bai_viet": [
    { "tieu_de": "Tổng quan", "noi_dung": "1 đoạn hoặc nhiều đoạn; mỗi mục tối thiểu 50 từ." },
    { "tieu_de": "Hình thái & sinh thái", "noi_dung": "Mở rộng khi cần, càng đầy đủ càng tốt." },
    { "tieu_de": "Sức mạnh & điểm yếu", "noi_dung": "Có thể viết nhiều đoạn nếu nội dung phức tạp." }
  ],
  "dac_diem": ["5–7 gạch đầu dòng, mỗi dòng 5–15 từ"],
  "vi_du": [
    { "tac_pham": "The Hobbit", "chi_tiet": "Một câu mô tả vai trò của mô-típ trong tác phẩm." }
  ],
  "bien_the": "2–4 câu hoặc danh sách ngăn bằng dấu chấm phẩy, 30–60 từ.",
  "tags": ["rong", "huyen_thoai"],
  "nguon": ["Wikipedia (Dragon)", "TV Tropes", "The Hobbit"]
}
```

### Trường bắt buộc

`id`, `ten`, `ten_khac`, `loai`, `the_loai`, `mo_ta`, `bai_viet`, `dac_diem`, `vi_du`, `bien_the`, `tags`, `nguon`.

### Trường tùy chọn

- `pham_vi`: một câu nêu rõ hồ sơ bao gồm và loại trừ gì. Bắt buộc với tên dễ nhầm (Rồng, Yêu Tinh, Quỷ, Tiên Tri…).
- `lien_quan`: mảng 3–5 `id` của hồ sơ khác. Chỉ dùng id có thật trong bộ dữ liệu.

## 3. Độ sâu nội dung

| Phần | Chuẩn |
|---|---|
| `mo_ta` | 25–40 từ, 1–3 câu |
| `bai_viet` | Bắt buộc tối thiểu 3 mục, mỗi mục ≥ 50 từ, tổng ≥ 200 từ. Không giới hạn trên; 1 mục có thể 1 hoặc nhiều đoạn, càng đầy đủ chi tiết càng tốt. |
| `dac_diem` | 5–7 gạch đầu dòng |
| `vi_du` | 4–6 tác phẩm cụ thể |
| `bien_the` | 30–60 từ |
| `nguon` | 2–4 nguồn |

Không cần mục nào cũng dài bằng nhau. Giới hạn dưới là bắt buộc; không có giới hạn trên. Mục phức tạp (Ngoại Thần, Nghiệp, Hệ Thống Giáng Lâm) nên viết sâu hơn, nhiều đoạn hơn; mục đơn giản (Slime, Bùa Hộ Mệnh) có thể chỉ đạt mức dưới nhưng vẫn phải đủ rõ.

## 4. Template theo loại

### Thần linh

1. Tổng quan
2. Nguồn gốc & uy quyền
3. Chức năng & quyền năng
4. Tín ngưỡng & nghi lễ (nếu có)
5. Quan hệ thần hệ (nếu có)

### Chủng tộc

1. Tổng quan
2. Sinh học & hình thái
3. Văn hóa & xã hội
4. Năng lực & giới hạn
5. Quan hệ với các loài (nếu có)

### Quái vật

1. Tổng quan
2. Hình thái & sinh thái
3. Tập tính & săn mồi
4. Sức mạnh & điểm yếu

### Khái niệm

1. Tổng quan
2. Định nghĩa & cơ chế
3. Biểu hiện trong tác phẩm
4. Hệ quả & biến thể

### Hiện tượng

1. Tổng quan
2. Nguyên nhân & diễn biến
3. Quy mô & hệ quả
4. Cách ứng phó

### Hệ thống

1. Tổng quan
2. Quy tắc vận hành
3. Tài nguyên & tiến trình
4. Giới hạn & cái giá

### Năng lực

1. Tổng quan
2. Cơ chế & biểu hiện
3. Cấp độ & điều kiện
4. Cái giá & giới hạn

### Vật phẩm

1. Tổng quan
2. Nguồn gốc & hình thức
3. Công dụng & điều kiện
4. Cái giá & lời nguyền

## 5. Quy tắc đặt tên và phân biệt

- Tên hồ sơ phải đủ để phân biệt. Dùng “Rồng phương Tây”, không dùng “Rồng” cho một hồ sơ trộn nhiều truyền thống.
- Nếu tên Việt dễ nhầm, thêm tên gốc trong ngoặc: “Yêu Tinh (Fairy)”, “Quỷ (Demon)”.
- `ten_khac` chứa tên gọi khác, tên tiếng Anh, tên Hán Việt. Không chứa tên nhân vật hoặc tên tác phẩm.
- Không tạo mục “Dị Năng Tàng Hình” nếu đã có “Tàng Hình”. Đó là alias, không phải hồ sơ mới.

## 6. Quy tắc ví dụ

- Ưu tiên tác phẩm cụ thể, nổi tiếng, kiểm chứng được.
- Mỗi hồ sơ 4–6 ví dụ, đến từ ít nhất 3 tác phẩm/truyền thống khác nhau.
- Tối đa 1 ví dụ dạng nhãn chung (“Nhiều fantasy”, “Nhiều web novel mạt thế”).
- Không dùng ví dụ chỉ để khoe tên tác phẩm; mỗi ví dụ phải nói rõ mô-típ xuất hiện như thế nào.
- Không gán chi tiết sai canon. Nếu chỉ nhớ mang máng, dùng mô tả ở mức chung.

## 7. Giọng văn

- Tiếng Việt, văn phong bách khoa, khách quan.
- Không dùng “bạn”, “chúng ta”, “hãy”.
- Không dùng từ cường điệu kiểu “cực kỳ”, “vô cùng”, “đỉnh cao” nếu không cần.
- Câu ngắn, rõ; hạn chế ngoặc đơn dài.
- Nhất quán thuật ngữ: “dị bản” (không dùng lẫn “biến thể” và “dị bản” trong cùng một mục), “hồ sơ”, “mô-típ”.

## 8. Nguồn

- Ghi tên nguồn cụ thể: `Wikipedia (Dragon)`, `TV Tropes (Our Dragons Are Different)`, `Dungeons & Dragons Monster Manual`, `The Hobbit`.
- Không dùng “Internet” hoặc “Nhiều nguồn” làm nguồn duy nhất.
- Nguồn chỉ để đối chiếu, không hiển thị mặc định trên website.

## 9. Kiểm tra trước khi giao

- [ ] `id` duy nhất, không dấu, không khoảng trắng.
- [ ] `loai` nằm trong 8 loại.
- [ ] `mo_ta` 25–40 từ.
- [ ] `bai_viet` có tối thiểu 3 mục, mỗi mục ≥ 50 từ, tổng ≥ 200 từ (không giới hạn trên).
- [ ] `dac_diem` có 5–7 mục.
- [ ] `vi_du` có 4–6 mục, ít nhất 3 tác phẩm khác nhau.
- [ ] Không có “góc sáng tác”, “lời khuyên”, “nên viết”.
- [ ] Không nhắc dị bản không liên quan trong thân bài.
- [ ] `lien_quan` (nếu có) chỉ trỏ tới id có thật.
