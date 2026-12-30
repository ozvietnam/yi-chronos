# Báo cáo Đối Thoại Ngang Liên Viện (`Peer Critique` — `decisions/0050`, 3 hồ sơ `Zero-PII`)

- **Tài liệu nền:** Hiến chương `ai-memory` (`oz/yi-chronos:decisions/0050-co-che-tu-hoi-tu-ve-dich-su-menh-to-yi.md`).
- **Phiên bản đo ban đầu:** `yi-chronos @ e9faec3e5` · **Hàm gọi thật:** `engine.cross_paradigm.trang_hoi_tu.build_trang_hoi_tu` (mô phỏng trực tiếp `POST /api/cross-paradigm/trang-hoi-tu`, `0-LLM`, `Zero-PII`).
- **3 hồ sơ chuẩn ẩn danh:**
  1. `ho_so_a_1990`: `1990-05-15T08:30:00`, `nam`, `Hà Nội`, `zi_convention="auto"` (Canh Ngọ — có bất đồng Tứ Hóa can `Canh`).
  2. `ho_so_b_2000`: `2000-02-04T23:30:00`, `nữ`, `TP. Hồ Chí Minh`, `zi_convention="late"` (đêm Giao thừa biên `23:30` Dạ Tý).
  3. `ho_so_c_1987`: `1987-12-22T14:15:00`, `nam`, `Đà Nẵng`, `zi_convention="auto"` (Đông Chí Đinh Mão).

## 1. Đo kiểm `Jaccard` chống văn mẫu (cổng mục tiêu `< 0,45`) & độ trễ

| Miền (`domains`) | 3 cặp `Jaccard` | Trung bình | Phán quyết (`< 0,45`) |
|---|---|---:|---|
| `tai_chinh` | `[0,2857, 0,3284, 0,4380]` | **`0,3507`** | **ĐẠT** |
| `tinh_cam_gia_dao` | `[0,3093, 0,3542, 0,4729]` | **`0,3788`** | **ĐẠT** |
| `suc_khoe` | `[0,5894, 0,3777, 0,6085]` | **`0,5252`** | **VƯỢT NGƯỠNG** |
| `su_nghiep` | `[0,6641, 0,4639, 0,6875]` | **`0,6052`** | **VƯỢT NGƯỠNG** |
| `thoi_diem_phuong_vi` | `[1,0000, 0,8750, 0,8750]` | **`0,9167`** | **VƯỢT NGƯỠNG** |

- **Độ trễ:** `ho_so_a` (cold start) = **`711,82 ms`** (`> 500 ms`); `ho_so_b` = **`48,33 ms`**; `ho_so_c` = **`79,74 ms`**.

## 2. Phát hiện lỗi & hành động phối hợp ngang (`oz-ban-giao.mjs`)

| Viện chủ tệp | Lỗi phát hiện | Trạng thái xử lý |
|---|---|---|
| **`yi-tu-vi`** | `PR #253` trên `main` đã dọn `12/12` `reversed_statement_vi`, nhưng còn sót `card-tv-tet-03.primary_statement_vi` (`chi_so_can_nam`) và `card-tv-tet-09.primary_statement_vi` (`f(a, b) == f(b, a)`). | **Đã sửa nốt 2 dòng** trên nền `origin/main` + khóa test `tests/test_tu_vi_tet_ast_no_code_leak.py` (`0` rò còn lại). |
| **`yi-bat-tu`** | (1) `bat_tu` rò `'lưu ý kỹ thuật TN8a: Thai Nguyên'` + cụm `'phe mình 66.7%/64.7%/70.7%'`; (2) `hoang_cuc` rò chữ Hán `'Độn (遁)'`; (3) `dong_y_van_khi` hồ sơ 1987 in `'Mộc Anh khắc Thổ NẶNG HƠN — Tỳ Vị dễ kém, đau khớp nặng nề'`; (4) `Jaccard > 0,45` tại 3 miền trên. | Đã gửi phiếu **`bg-mya7zwry-ghp1`** (`tra-nghien-cuu`). |
| **`yi-nhan-tuong`** | Chưa hiện thẻ `nhan_tuong_hoc` trong `school_details` khi chưa truyền `nhan_tuong_profile`; `paradigm_guard` còn rò `'ADR-0002'`; cold latency `711,82 ms`. | Đã gửi phiếu **`bg-mya7zwuq-e6ol`** (`tra-nghien-cuu`). |

## 3. Xuất bản sách `Public Domain` Tử Vi (`6/6 PDF`)
- `tu-vi-dau-so-toan-thu` đã có `tu-vi-bo-toan-thu.pdf`, `tu-vi-q1..q4` và `tuvidauso-zh-v1.2-final-p1-346.pdf`.
- **`dao-tang-tu-vi-dau-so` (Đạo Tạng `1445 CE`, `PUBLIC-DOMAIN`, `49` trang / `163.423` ký tự song ngữ Hán – Hán-Việt)** → đã xuất bản **`data/published/dao-tang-tu-vi-dau-so-v1.0.pdf`** (`1.369 KB`, **`152` trang A5**, **`6` liên kết mục lục clickable**, ghi chú nhận thức & `PUBLIC-DOMAIN` ngay trang `1`, render chuẩn Việt–Hán bằng `pandoc` + `WeasyPrint` + `BiauKaiTC`, kiểm trích xuất chữ qua `PyMuPDF`).
