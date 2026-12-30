# 12 — Báo cáo nghiệm thu `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng)

> **Ngày chốt báo cáo:** 30/12/2026 · **Bản quyền:** 100% tư liệu công cộng trước năm 1912 (`decisions/0049` — loại trừ hoàn toàn sách hiện đại và bài tựa hiện đại). · **Dữ liệu cá nhân:** `0` (`Zero-PII`).

## 1. Bảng các đợt đã gộp về `main`

| Đợt | PR | Mã commit `main` | Kết quả thật |
|---|---|---|---|
| Đợt A | `#294` | `90fd09a09` | 4 hồ sơ mẫu 1 chạm đón Tết (không cần tải ảnh), công tắc SVG **Tam Đình & Ngũ Nhạc**, 4 liên kết tải PDF, kế hoạch `07-KE-HOACH-CHU-SAN-PHAM-0051.md`. |
| Đợt 6–8 | `#298` | `b74c0fd64` | Ma trận ánh sáng × cự ly `20` cấu hình (`dot6`), ma trận `24` tiết khí *Khí Sắc* cổ bản trước 1912 (`dot7`), đánh giá `N=12` hồ sơ ẩn danh trên `Trang Hội Tụ` (`dot8`: `Jaccard TB = 0,2829 < 0,45`, `0` rò mã máy ở phần Nhân Tướng). |
| Đợt B+C+10+11A | `#297` + `#300` | `9e4abe338` | Xuất bản **4 ấn phẩm PDF A5 thật** (`144` trang, `4,00 MB`, `fitz_jargon=0`, `0` `&amp;`, `0` trang trống), làm dày `index_12_tang.json` *Thiết Quan Đạo* (`538 B → 48,6 KB`, `20` chuyên khảo), hiệu đính đủ `13` chương *Galton 1892*, phục vụ PDF in sẵn `< 5 ms` giữ hợp đồng tên tệp `yi-chronos-<slug>.pdf`, vá sạch mã máy trong `4` SVG nhúng, thêm hộp khoa học `.nt-science-proof`. |
| Đợt 9 | `#299` | `457b7695c` | La bàn *Khí Sắc* theo đúng giờ giao tiết thiên văn (`engine/nhan_tuong/tiet_khi_khi_sac.py` tái sử dụng duy nhất `core.tiet_khi` / `sxtwl`) + kế hoạch Đợt 9–11. |
| Đợt 11B | `#316` | `1dc56749a` | Nối `active_tiet_khi_khi_sac` vào `build_portrait_synthesis()` và hiển thị 1 dòng gọn `.nt-tiet-khi-line` trong *Lộ trình tự rèn 7 ngày*. |
| Đợt 12 | `#325` | *(đang chờ CI)* | Khóa cả `test_nhan_tuong_dot6_7_8.py` và `test_nhan_tuong_tiet_khi_khi_sac.py` vào `tests/gate_files.txt` (`EXPECTED_FILES=275`) và chốt báo cáo nghiệm thu `0051`. |

## 2. Kiểm kê 4 ấn phẩm PDF A5 trong `data/published/`

| Tệp PDF | Số trang | Dung lượng | Mã máy (`fitz`) | Ghi chú học thuật |
|---|---:|---:|---:|---|
| `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | 28 | 1.432.885 B | `0` | *Băng Giám* (7 thiên + tựa), *Tâm Tướng*, *Tuân Tử Phi Tướng*, *Nhân Luân Đại Thống Phú*. |
| `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | 69 | 1.271.792 B | `0` | *Ma Y Thần Tướng*, *Thần Tướng Toàn Biên* (bản trước 1912), *Thái Thanh Thần Giám*, liên kết *Thủy Kính Tập* PD. |
| `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | 24 | 1.054.661 B | `0` | Tuyển tập đạo đức *Thiết Quan Đao* + *Hứa Phụ* (loại trừ thiên bệnh/tử vong/định kiến). |
| `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | 23 | 237.584 B | `0` | Đủ `13` chương *Galton (1892)* đã hiệu đính tiêu đề + bình giải phê phán chương XII, *Cheiro (1900)*, `3` kiểm định hiện đại. |
| **Tổng cộng** | **144** | **3.996.922 B** | **`0`** | Khóa cứng `403` cho sách ngoài phạm vi công cộng. |

## 3. Minh bạch khoa học & việc nối tiếp (`Đợt 13`)

- **Tiếp thu phản biện ngang từ PR `#315` (`c45c730c9`, đã gộp):** Kết quả khóa góc gần `10/10` ở Đợt 6 thuộc nhánh **có thông tin cự ly/góc máy đi kèm (`camera_distance_cm` / `fov_deg`)**; trên ảnh hình học tổng hợp thuần không kèm dữ liệu máy, ngưỡng cũ `skin_coverage >= 0,38` cho `0/10` (do diện tích elip mặt vuông tối đa chỉ `0,344`).
- **Đợt 13 (kế tiếp):**
  1. Cập nhật câu mô tả trong `.nt-science-proof` trên `NhanTuongPanel.vue` nói rõ `10/10` là **khi có thông tin cự ly/góc máy đi kèm**.
  2. Nghiên cứu hiệu chỉnh lại ngưỡng ảnh thuần (kiểm định trên ảnh tổng hợp nhiều tỷ lệ khung hình, bảo đảm `0` báo nhầm ở `>= 100 cm`).
- **Trạng thái máy chủ sống (`ADR-0026`):** Tính tới 30/12/2026, `kinhdich.online` vẫn chạy ảnh Docker cũ (`48` sách cũ, `0` sách Nhân Tướng) vì GitHub Actions chỉ dựng ảnh lên `GHCR`; cần máy có quyền `SSH` chạy `deploy/remote_deploy.sh` để đưa toàn bộ bản mới lên web thật.
