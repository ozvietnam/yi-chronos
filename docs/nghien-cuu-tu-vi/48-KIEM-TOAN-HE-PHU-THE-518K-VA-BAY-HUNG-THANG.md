# Chuyên khảo 48 — Kiểm toán hệ `Phu Thê` (`518.400` lá + `17.280` lá sống): 5 luật `v4` bất khả, lỗi khóa `"Kỵ"` và độ lệch `HUNG THẮNG` `8,13×`

> **Thời gian chạy:** **`5,37 s`** (chứng minh đại số trọn **`518.400`** lá + quét sống **`17.280`** lá qua `quy_luat_phu_the()`).
> **Số liệu gốc:** [`so-lieu-dot-103-phu-the-audit-518k.json`](so-lieu-dot-103-phu-the-audit-518k.json) · **Kịch bản:** [`kiem_chung_dot_103_phu_the_audit_518k.py`](../../scripts/tu_vi_lab/kiem_chung_dot_103_phu_the_audit_518k.py).
> **Tinh thần đọc cổ tịch:** *Đây là kiểm toán mã nguồn và tỷ lệ nền (`base rate`) để tách lỗi lập trình khỏi kinh nghiệm cổ nhân. Cổ thư thường diễn tả phép biến hóa theo đại vận / tam phương, không phải hai sao cùng hiện diện ở hai cung tĩnh một lúc.*

---

## 1. Lỗi thiếu khóa `"Kỵ"` ở `engine/tu_vi/phu_the/nen.py:182` (`0 → 35.424` lá!)

Hàm `_detect_hoa_ki()` trong `nen.py:182` tra `tu_hoa.get("Hóa Kỵ") or tu_hoa.get("hoa_ki") or tu_hoa.get("ki")`, nhưng bảng `TU_HOA_TABLE` (`cast_la_so()` và `TuViAnalyzer.la_so`) dùng khóa **`"Kỵ"`**. Mọi mô-đun `phu_the/*.py` còn lại đều có dự phòng `"Kỵ"`, riêng hàm dùng chung cho cả **v1 (`nen.py`), v2 (`trong_cung.py`), và v3 (`toan_canh.py:535`)** lại bị thiếu:

| Chỉ số trên trọn `518.400` lá | Trước vá (`nen.py:182`) | Sau vá (bổ sung `"Kỵ"`) | Tỷ lệ |
| :--- | :---: | :---: | :---: |
| Tổng lá kích hoạt `hoa_ki_trong_cung` | **`0`** | **`35.424`** | **`6,8333%`** |
| Nhóm `Vũ Khúc` / `Thái Dương` / `Liêm Trinh` | **`0`** | **`12.816`** | **`2,4722%`** |
| Nhóm `5` chính tinh còn lại | **`0`** | **`22.608`** | **`4,3611%`** |

- Đối chiếu chéo công thức nhanh với `cast_la_so()` + `chiem_phu_the()` trên `120` lá: **`0` sai lệch**.
- Phân bổ theo sao (`518.400` lá): `Cự Môn`, `Thiên Cơ`, `Thiên Đồng` đều **`4.752`**; `Liêm Trinh` **`4.608`**; `Thái Dương` **`4.320`**; `Tham Lang`, `Thái Âm` đều **`4.176`**; `Vũ Khúc` **`3.888`**.
- Lưu ý thiết kế: `Kỷ → Văn Khúc` và `Tân → Văn Xương` là **phụ tinh** nên không thuộc phạm vi chính tinh của `_detect_hoa_ki()`. *(Bản vá mã sẽ tách riêng PR Đợt 102.)*

---

## 2. Năm luật `v4` bất khả toán học (`0 / 518.400` lá)

| Luật (`toan_canh.py`) | Điều kiện viết trong mã | Lý do bằng `0 / 518.400` |
| :--- | :--- | :--- |
| **`Q14_vu_khuc_ki_sn_phu`** | `Vũ Khúc` ở `Quan Lộc` (`+4`) **và** `Phu Thê` (`-2`) | Một sao chỉ đứng tại `1` cung tĩnh |
| **`Q15_tham_lang_loc_cung_sang_lap`** | `Tham Lang` ở `Quan Lộc` (`+4`) **và** `Phu Thê` (`-2`) | Một sao chỉ đứng tại `1` cung tĩnh |
| **`Q21_tham_lang_dao_hoa_tu_tuc`** | `Tham Lang` ở `Tử Tức` (`-3`) **và** `Phu Thê` (`-2`) | Một sao chỉ đứng tại `1` cung tĩnh |
| **`Q23_lien_trinh_ki_hd_pha_phu`** | `Liêm Trinh` ở `Huynh Đệ` (`-1`) **và** `Phá Quân` ở `Phu Thê` (`-2`) | **Định lý chẵn–lẻ:** `(Liêm Trinh − Phá Quân) mod 12 ∈ {0, 2, 4, 6, 8, 10}` luôn chẵn, trong khi `(Huynh Đệ − Phu Thê) mod 12 = 1` luôn lẻ |
| **`Q24_cu_mon_phu_mau_phu_the`** | `Cự Môn` ở `Phụ Mẫu` (`+1`) **và** `Phu Thê` (`-2`) | Docstring ghi **`HOẶC`** (`OR`), nhưng mã viết nhầm thành `and` |

- **Lệch kho sao bổ sung (kiểm trên lá mẫu):**
  - `Q26_sat_tat_ach_phu_the` tìm `"Bạch Hổ"` và `"Phi Xà"` trong `phu_tinh + sat_tinh + sao_q2`, nhưng **`"Bạch Hổ"` nằm ở `thai_tue_belt`** còn **`"Phi Xà"` không tồn tại** trong bất kỳ vòng sao nào của `cast_la_so()` (chỉ còn lại `Kình Dương`, `Đà La`, `Linh Tinh` nên `Q26` vẫn nổ `240/17.280 = 1,3889%`).
  - **`"Hàm Trì"` nằm ở `tuong_tinh_belt`** và **`"Đại Hao"` nằm ở `bac_si_belt`**, trong khi `sao_q2` dùng tên **`"Đại Hao đào hoa"`**.

---

## 3. Quét sống `17.280` lá phân tầng: độ lệch `HUNG THẮNG` `8,13×` và các luật nền cao

Quét **`12` tháng × `12` giờ × `60` Hoa Giáp × `2` giới = `17.280` lá** (ngày âm luân phiên phủ đều `30` ngày) qua `quy_luat_phu_the()`:

| Nhãn `panorama_hon_nhan.overall` | Số lá (`17.280`) | Tỷ lệ |
| :--- | :---: | :---: |
| **`HUNG THẮNG`** | **`8.686`** | **`50,2662%`** |
| **`TRUNG HÒA`** | **`7.526`** | **`43,5532%`** |
| **`CÁT THẮNG`** | **`1.068`** | **`6,1806%`** |

- **`HUNG THẮNG` gấp `8,13×` `CÁT THẮNG`!** Điểm trung bình: `score_cat = 1,9027`, `score_hung = 3,4109`, **`net = -1,5082`** — dù hiện tại `nen.py:182` đang bằng `0` và `v3_result.get("canh_bao", [])` ở `toan_canh.py:525` luôn rỗng (`luat_lien_cung()` không truyền khóa `"canh_bao"`).
- **6 luật trên `50` luật boolean có tỷ lệ nền `≥ 30%` (nguy cơ hiệu ứng `Barnum` — lời phán chung đúng với quá nhiều người):**
  - `quy_luat_v3.22_sao_doi_cap_3_cung`: **`16.662 / 17.280` (`96,4236%`)**
  - `quy_luat_v3.72_phuong_cac_menh`: **`10.320 / 17.280` (`59,7222%`)**
  - `quy_luat_v2.3_xuong_khuc_anh_huong`: **`7.680 / 17.280` (`44,4444%`)**
  - `quy_luat_v3.57_da_la_cung_luc_than`: **`7.200 / 17.280` (`41,6667%`)**
  - `quy_luat_v3.71_pha_toai_tai_tinh`: **`6.620 / 17.280` (`38,3102%`)**
  - `quy_luat_v3.29_tham_lang_chi_nam_tam_hop`: **`5.540 / 17.280` (`32,0602%`)**

---

## 4. Giới hạn phép kiểm

- Phần B dùng mẫu phân tầng `17.280` lá (`1/30` không gian `518.400`), đủ để đo độ lệch lớn (`±0,75 pp` ở độ tin cậy `95%`), chưa quét trọn `518.400` cho `quy_luat_phu_the()`.
- Nghiên cứu này không sửa mã `engine/`; đề xuất tách riêng PR Đợt 102 để vá `nen.py:182` và PR riêng cho `Q24`/`Q26`/giảm thiên lệch nhãn `overall`.
