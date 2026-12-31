# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 trưa (`origin/main` @ `237e583b4`) · **Live:** `7b3d8acd5` (`/assets/index-COjUBhU8.js`) · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` bỏ chạy trùng `push`/`PR` (`#251`).

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái hiện tại (2026-12-31 trưa) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`113` thư mục sách** (`114` gồm `by-school/`; `68` manifest `PUBLIC-DOMAIN`) · **`42` PDF** trong `data/published/` (**`26` nhúng Docker**, `19,76 MB`, `#756`) · gồm `10` Nhân Tướng (`#733` *Darwin* `423.898 B`), *Thuyết Văn* (`#739`), *Kinh Truyện* (`#746`), *Thái Ất* (`#763`), *Tham Đồng Khế* (`#760`), *Thái Huyền* (`#762`), *Quan Vật* (`#755`), *Lục Nhâm* (`#754`) | Gộp `#770` (bullet 6 script), `#772` (*Tiềm Hư*), `#773` (*Kinh Thị*); trả nợ `#736` (`Menlo` Bát Tự v7.0), `#743`/`#747` (Bell/Herder), `#754` (*Lục Nhâm* `20/36` & Ngũ Hợp) | `#697`, `#709`, `#724`, `#725`, `#733`, `#739`, `#746`, `#754`, `#755`, `#756`, `#760`, `#762`, `#763` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `80` tệp (`79` chuyên khảo) · **Bát Tự:** Ch. `17–21` (`#727`, `#750`, `#751`, `#761`, `#765`) · **Nhân Tướng:** `21` báo cáo (`#737`, `#767` Ch. `23` chờ CI) · **Phong Thủy:** gợi ý độ lệch từ (`#757`) · **Ward 2018:** mô phỏng SVG (`#764`) | Đóng `#758` (`Ca 304e`: sạch `64/64` đoạn dev `ngo_tat_to` gồm email/commit nội bộ, bỏ nhãn `(EN)`), nối 10/10 Nhân Tướng (`#759` chờ errata `#743`/`#747`), nâng cấp Bàn duyệt Atoms | `#721`, `#722`, `#727`, `#735`, `#737`, `#740`, `#750`, `#751`, `#753`, `#757`, `#761`, `#764`, `#765` |
| **3. Live `kinhdich.online`** | **`7b3d8acd5` healthy** (`index-COjUBhU8.js`): `105` sách/`62` PD, `overview` `200`, *Darwin* `423.898 B`, `thiet-ban/stats` sạch `mineru/qwen`, `kao-khac` sạch `ADR-0002`/`(hien)`, `Ca 304b/c` đã lên live | Chờ GHCR mới nhất (`#756` + `#757` + `#761`...) rồi kéo lên VPS; gộp `#768` (`/api/yi-diep-sequence` `HTTP 422`) & `#758` (`Ca 304e`), mời tái kiểm đóng trọn `Ca 304` | `#726`, `#729`, `#735`, `#738`, `#740`, `#752`, `#768` |
| **4. Kiểm định & Hạ tầng (`317` cổng)** | **`tests/gate_files.txt = 317`**, **`EXPECTED_FILES = 317`** (`#697` `315` → `#709` `316` → `#724` `317`) · `pytest.importorskip("scipy")` sửa sạch `8/8` lỗi collection CI (`#745`, `#752`) · f-string `hoa_giai.py` (`#766`) | Gộp `#723` V5 (Wave 18 → `EXPECTED_FILES = 318`), dọn `lien_cung.py`/`trong_cung.py`/`validate` (`#769`) | `#697`, `#709`, `#724`, `#741`, `#745`, `#752`, `#756`, `#766` |

## 📚 Kho ấn phẩm & khóa bản quyền

- **Nhân Tướng `10` PDF A5:** *Ma Y/Thái Thanh*, *Thần Tướng/Thiết Quan Đạo/Hứa Phụ*, *Băng Giám*, *Nhân Luận Đại Thông Phú*, *Cheiro–Galton*, *Ngọc Quản*, *Nguyệt Ba*, *Darwin 1872* (`423.898 B`, `#733`), *Charles Bell 1844* (`#743` — nợ sửa số `Essay` & Ch.4), *Pocket Lavater 1817* (`#747` — nợ sửa quy kết Herder Ch.2–5).
- **Cổ tịch Đông phương & tổng tập:** `bat-tu-thuc-chung-tong-hop-v6.0`, `trach-nhat-xong-dat-tet-2027-v1.0`, `tu-vi-thuc-chung-tong-hop-v2.0` (`#715`/`#742` — còn nợ dọn `snake_case`), *Thuyết Văn*, *Kinh Truyện Thích Từ*, *Thái Ất Kim Kính*, *Chu Dịch Tham Đồng Khế*, *Thái Huyền Kinh 81 Thủ*, *3 PDF Tinh Mệnh* (`#725`).
- **Khoá bản quyền cứng:** giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## ✅ Các chặng mới gộp (`#724–#766`)
- [x] **Wave PD & PDF:** Wave 16–17 & 19 (`#697`, `#709`, `#724`), 3 PDF Tinh Mệnh (`#725`), *Darwin* Ch.7 (`#733`), *Thuyết Văn* (`#739`), *Kinh Truyện* (`#746`), *Lục Nhâm* (`#754`), *Quan Vật* (`#755`), *Tham Đồng Khế* (`#760`), *Thái Huyền* (`#762`), vá `#748`/`#749`/`#751` (`#763`), nhúng **`26` PDF Docker** (`#744`, `#756`).
- [x] **Ca 304b–d & CI:** Liên Hoa di động (`#726`), lọc chú thích PDF `O(n)` + `target_year` + ẩn `str(e)` (`#729`, `#752`), Hà Lạc `paradigm` (`#735`), `429` thân thiện + khử lặp `Cục` + Thiết Bản (`#738`), làm mềm `tinh_duyen` (`#740`), 3 ngưỡng A4 (`#741`), `importorskip("scipy")` (`#745`), Việt hóa Bắc phái Phu Thê (`#753`).
- [x] **Học thuật & UX:** Chuyên khảo Bát Tự `17–21` (`#727`, `#750`, `#751`, `#761`, `#765`), gợi ý La bàn 24 Sơn (`#757`), mục lục Nhân Tướng (`#737`).

## 🟢 0 mục chờ CEO (đã đóng băng toàn bộ ngày 30/12/2026)

## ⏭️ Việc tiếp theo
1. Gộp cuốn chiếu nhóm đã `ĐẠT` khi CI xanh: **`#767`**, **`#768`**, **`#769`**, **`#770`**, **`#772`**, **`#723 V5`** (`318`), **`#758 V6`** (`Ca 304e`), và **`#775`** (`ThanSoPanel` `429`).
2. Chặn gộp tới khi sửa sạch: **`#736`** (bỏ `"Menlo"` & tái xuất Bát Tự v7.0), **`#759`** (bổ sung errata `#743`/`#747`).
3. Dọn nợ học thuật tồn đọng trên `main`: `#715` (PDF Tử Vi v2.0 `snake_case` + chuyên khảo `58` bullet), `#743` (Bell `Essay` + Ch.4), `#747` (Herder Ch.2–5), `#754` (*Lục Nhâm* `20/36`, Ngũ Hợp & từ sót).
