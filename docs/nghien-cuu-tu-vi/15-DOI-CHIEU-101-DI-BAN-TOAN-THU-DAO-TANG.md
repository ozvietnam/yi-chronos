# Đợt 13 — Đối chiếu thực chứng `101` dị bản *Tử Vi Đẩu Số Toàn Thư* với *Đạo Tạng (1445 CE)* & *Toàn Thư Việt*

- **Mục tiêu:** Kiểm định độc lập `data/tu_vi/di_ban_toan_thu.json` (`28` dị bản Quyển 1 + `73` dị bản Quyển 2 = `101`) bằng hai nhân chứng phạm vi công cộng (`PUBLIC-DOMAIN`) vừa xuất bản PDF: *Đạo Tạng Tử Vi Đẩu Số (1445 CE)* và *Tử Vi Đẩu Số Toàn Thư (La Hồng Tiên, nguyên văn Hán + phiên âm Hán-Việt)*.
- **Kịch bản tái lập:** `scripts/tu_vi_lab/doi_chieu_101_di_ban.py` (không dùng mô hình ngôn ngữ lớn, chỉ ánh xạ tự dạng Phồn–Giản tối thiểu, **tuyệt đối không gộp** các cặp dễ nhầm như `甲/申`, `宫/官`, `眼/限`, `吉/凶`, `福/祸`, `金/全`, `入/人`, `动/劫`).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-13-di-ban.json`.

## 1. Kết quả định lượng

| Nhân chứng văn bản | Nghiêng về `ban_in_khac` | Nghiêng về `ban_dang_dich` | Thấy cả hai | Bỏ qua (`< 2` chữ) | `p-value` nhị thức 2 phía |
|---|---:|---:|---:|---:|---:|
| *Đạo Tạng Tử Vi Đẩu Số (1445 CE)* | **`10`** (`100%`) | **`0`** (`0%`) | `2` | `1` (`戌□/戊己`) | **`0,001953`** |
| *Toàn Thư Việt* (`La Hồng Tiên`) | **`71`** (`100%`) | **`0`** (`0%`) | `20` | `1` | *(cùng hệ bản in)* |

- **Kiểm rò lỗi vào `data/tu_vi/toan_thu_q1.json` & `toan_thu_q2.json`:** **`0 / 96`** dòng (khi `can_cu = ban_in_khac`, không có bản ghi nào giữ nhầm chữ `ban_dang_dich` thay cho `ban_in_khac`).

## 2. Toàn bộ `10` nhân chứng phân biệt rõ trong *Đạo Tạng (1445 CE)*

| Quyển | Trang in | `ban_dang_dich` (bản quét) | `ban_in_khac` (khớp *Đạo Tạng*) | Loại lỗi sao chép / nhận dạng chữ |
|---|---:|---|---|---|
| Q1 | 45 | `地动` | **`地劫`** | Sai tên sao Lục Sát (`动` ↔ `劫`) |
| Q2 | 68 | `甲子辰` | **`申子辰`** | Sai tam hợp địa chi (`甲` ↔ `申` gần nét!) |
| Q2 | 90 | `无机` | **`天机`** | Sai tên chính tinh (`无` ↔ `天`) |
| Q2 | 91 | `陷城` | **`陷地`** | Sai thuật ngữ độ sáng (`城` ↔ `地`) |
| Q2 | 96 | `通房` | **`偏房`** | Lệch từ vựng bối cảnh gia đình cổ |
| Q2 | 100 | `三杀会` | **`三方会`** | Sai khái niệm hình học tam phương (`杀` ↔ `方`) |
| Q2 | 119 | `未名` | **`未免`** | Nhầm chữ gần mặt (`名` ↔ `免`) |
| Q2 | 119 | `必主伤` | **`必刑伤`** | Sai chữ (`主` ↔ `刑`) |
| Q2 | 121 | `相后` | **`相侵`** | Nhầm chữ gần nét (`后` ↔ `侵`) |
| Q2 | 123 | `此遇` | **`若遇`** | Sai hư từ điều kiện (`此` ↔ `若`) |

## 3. Giới hạn & Cảnh báo khoa học (trung thực phạm vi)
- *Đạo Tạng (1445 CE)* là tuyển tập cổ ngắn hơn *Toàn Thư*, nên chỉ chứa **`10`** điểm đối chiếu phân biệt dài `>= 2` chữ Hán (`1` ở Q1, `9` ở Q2). Dù mẫu nhỏ (`n = 10`), sự đồng thuận `10/10` (`p = 0,001953`) củng cố rất mạnh lựa chọn giữ chữ theo `ban_in_khac` thay vì bản quét lỗi `tuvidauso-zh`.
- Tỷ lệ `71/71` trên *Toàn Thư Việt* không được tính như bằng chứng độc lập vì `ban_in_khac` vốn cùng dòng bản in với `tu-vi-dau-so-toan-thu-viet`.
- Phát hiện thêm nhóm dị bản **đảo ngược 180° nghĩa gốc** trong Q1 (`诸吉合照 ↔ 诸凶合照`, `其福稍轻 ↔ 其祸稍轻`, `廉贞木/水 ↔ 廉贞火`, `武曲之全 ↔ 武曲之金`) — minh chứng vì sao không bao giờ được tin tuyệt đối một bản in đơn lẻ khi dựng luật.
