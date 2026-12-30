# Đợt 13 — Kiểm hợp lệ từ vựng & bác lỗi OCR trên `101` dị bản *Toàn Thư* (qua *Đạo Tạng 1445 CE* & *Toàn Thư Việt*)

- **Mục tiêu:** Kiểm tra mức độ hợp lệ từ vựng và nhận diện lỗi OCR/chép sai trong `data/tu_vi/di_ban_toan_thu.json` (`28` dị bản Quyển 1 + `73` dị bản Quyển 2 = `101`) bằng hai kho văn bản Hán phạm vi công cộng (`PUBLIC-DOMAIN`): *Đạo Tạng Tử Vi Đẩu Số (1445 CE)* và *Tử Vi Đẩu Số Toàn Thư (La Hồng Tiên, nguyên văn Hán + phiên âm Hán-Việt)*.
- **Lưu ý phương pháp (quan trọng):** Kịch bản `scripts/tu_vi_lab/doi_chieu_101_di_ban.py` kiểm sự **tồn tại cụm chữ Hán trên toàn kho** (*lexical plausibility / OCR check*), **KHÔNG** phải đối chiếu đồng vị trí từng câu (*same-locus stemma collation*). Chỉ dùng ánh xạ tự dạng Phồn–Giản tối thiểu; **tuyệt đối không gộp** các cặp đối lập (`甲/申`, `宫/官`, `眼/限`, `吉/凶`, `福/祸`, `金/全`, `入/人`, `动/劫`).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-13-di-ban.json`.

## 1. Kết quả định lượng (`94` dòng đánh giá được / `101` tổng)

- **Đã loại trước khi đếm (`7` dòng):** `1` dòng quá ngắn `< 2` chữ Hán (`Q2 tr.83: 戌□/戊己`), `4` dòng trùng chữ Hán sau khi bỏ dấu câu/ghi chú Việt (`Q2 tr.88, 107, 111, 112`), và `2` dòng rút gọn có dấu `…` (`Q2 tr.102, 120`).

| Kho đối chiếu | Chỉ thấy `ban_in_khac` | Chỉ thấy `ban_dang_dich` | Thấy cả hai | Không thấy | Bỏ qua | Tổng | `p-value` nhị thức 2 phía |
|---|---:|---:|---:|---:|---:|---:|---:|
| *Đạo Tạng (1445 CE)* | **`10`** | **`0`** | `2` | `82` | `7` | `101` | **`0,001953`** |
| *Toàn Thư Việt* (`La Hồng Tiên`) | **`71`** | **`0`** | `17` | `6` | `7` | `101` | *(cùng hệ bản in)* |

- **Kiểm `toan_thu_q1.json` & `toan_thu_q2.json`:** **`CHƯA KIỂM bằng chữ Hán`** — cả hai tệp đều có `0` chữ Hán (`q1_json_han_chars = 0`, `q2_json_han_chars = 0`; chỉ lưu bản dịch tiếng Việt). Không đưa ra tuyên bố "0 rò lỗi" khi phép kiểm chữ Hán không áp dụng được.

## 2. Toàn bộ `10` cặp phân biệt rõ trong *Đạo Tạng (1445 CE)* (kèm tần suất xuất hiện)

| Quyển | Trang in | `ban_dang_dich` (`0×` trong Đạo Tạng) | `ban_in_khac` (tần suất trong *Đạo Tạng*) | Ghi chú loại lỗi / độ phổ biến cụm từ |
|---|---:|---|---|---|
| Q1 | 45 | `地动` | **`地劫`** (`1×`) | Tên sao Lục Sát (`动` ↔ `劫`, danh mục sao) |
| Q2 | 68 | `甲子辰` | **`申子辰`** (`1×`) | Tam hợp địa chi (`甲` ↔ `申` gần nét, phú `天贵星`) |
| Q2 | 90 | `无机` | **`天机`** (`2×`) | Tên chính tinh (`无` ↔ `天`, có mặt cả ở mục lục) |
| Q2 | 91 | `陷城` | **`陷地`** (`3×`) | Thuật ngữ độ sáng phổ biến (`城` ↔ `地`) |
| Q2 | 96 | `通房` | **`偏房`** (`1×`) | Từ vựng bối cảnh gia đình cổ |
| Q2 | 100 | `三杀会` | **`三方会`** (`1×`) | Hình học tam phương (`杀` ↔ `方`) |
| Q2 | 119 | `未名` | **`未免`** (`2×`) | Nhầm chữ gần mặt (`名` ↔ `免`) |
| Q2 | 119 | `必主伤` | **`必刑伤`** (`1×`) | Cụm từ (`主` ↔ `刑`) |
| Q2 | 121 | `相后` | **`相侵`** (`2×`) | Nhầm chữ gần nét (`后` ↔ `侵`) |
| Q2 | 123 | `此遇` | **`若遇`** (`7×`) | Hư từ điều kiện rất phổ biến toàn kho |

## 3. Giới hạn khoa học bắt buộc ghi rõ
- Phép kiểm trên đo **mức hợp lệ từ vựng / bác lỗi OCR toàn kho** (vì *Đạo Tạng 1445 CE* chỉ có `26.572` chữ Hán và các cụm như `若遇` (`7×`), `陷地` (`3×`), `天机` (`2×`) nằm rải rác, không căn cùng câu). Do đó `10/0` (`p = 0,001953`) chứng minh mạnh `ban_dang_dich` chứa các biến dạng chữ Hán lạ/lỗi OCR không xuất hiện trong cổ thư, **không** được diễn giải quá mức thành chứng cứ phả hệ đồng vị trí.
- Con số `71/0` trên *Toàn Thư Việt* không phải bằng chứng độc lập vì `ban_in_khac` cùng hệ bản in với `tu-vi-dau-so-toan-thu-viet`.
- Các dị bản **đảo ngược 180° nghĩa gốc** trong Q1 (`诸吉合照 ↔ 诸凶合照`, `其福稍轻 ↔ 其祸稍轻`, `廉贞属木 ↔ 廉贞属火` tr.13, `廉贞水 ↔ 廉贞火` tr.4, `武曲之全 ↔ 武曲之金`) cho thấy cần luôn đối chiếu đa bản in khi trích dẫn cổ thư.
