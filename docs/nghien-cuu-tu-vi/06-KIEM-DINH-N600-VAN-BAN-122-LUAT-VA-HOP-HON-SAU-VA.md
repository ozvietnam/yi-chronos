# Đợt 6 — Kiểm Định Cỡ Mẫu Lớn `N = 600` (`TN20`), Văn Bản Học `122` Luật & `101` Dị Bản (`TN21`), và Kiểm Toán `Hợp Hôn` Sau Vá (`TN22`)

> **Nguồn số liệu tái lập 100%:** [so-lieu-dot-6.json](so-lieu-dot-6.json) · Sổ dị bản: [so-di-ban-toan-thu-101.json](so-di-ban-toan-thu-101.json) · Bộ mẫu công cộng: [cohort-lich-su-600-wikidata.json](cohort-lich-su-600-wikidata.json)  
> **Kịch bản:** [fetch_cohort_600_wikidata.py](../../scripts/tu_vi_lab/fetch_cohort_600_wikidata.py) · [kiem_chung_dot_6.py](../../scripts/tu_vi_lab/kiem_chung_dot_6.py) (`SEED = 20261231`, `MC_PERMS = 20.000`, `base_sha = eb5b80cce`, `44.4s`, `EXIT=0`).  
> **Nguyên tắc tôn trọng tác giả cổ thư (`ADR-0002`):** Mọi kết quả chỉ kết luận đúng phần đo kiểm được trên dữ liệu lịch sử công cộng và cấu trúc đại số của mã nguồn. Các quy luật cổ nhân (*Toàn Thư*, *Trung Châu*, *Cụ Nguyễn Phát Lộc 1972*) được nhìn nhận như **kinh nghiệm cổ nhân có xác suất đúng/gần đúng**; việc bác bỏ ngưỡng `AUROC >= 0.60` không đồng nghĩa phủ nhận mọi tín hiệu siêu nhỏ (`< 0.594`) hay giá trị tham khảo tu thân.

```mermaid
flowchart LR
    TN20["TN20: N=600 Wikidata<br/>mod 10 & era cân bằng (p=1.0)<br/>0/6 qua Bonferroni · L6 tụt 0.712 → 0.465"] --> D6["Kết Luận Đợt 6<br/>(Chuẩn ADR-0002)"]
    TN21["TN21: 122/122 luật thỏa<br/>30055=4/720 · Cắt nhánh chết 30094 (0/144)<br/>Sổ 101 dị bản (9 ca đảo cực tự động + Q1-13)"] --> D6
    TN22["TN22: Hop Hon N=10.000<br/>Barnum đôi 95.92% → 33.98%<br/>ha_lac r=0.0 → 0.1698 · Dọn cdk_cung_analyzer"] --> D6
```

---

## 1. `TN20` — Kiểm định cỡ mẫu lớn độc lập **`N = 600`** (`Wikidata`, cân bằng kép Thế kỷ × `10` Thiên Can)

### 1.1 Thiết kế chống nhiễu chọn mẫu (`confounder-free`)
- **Nguồn công cộng 100% tái lập:** `Wikidata SPARQL + wbgetentities`, chỉ lấy nhân vật lịch sử đã mất **`<= 2020`** (`0` người sống đời tư), **`P569` độ chính xác ngày (`precision == 11`, lịch Dương `Q1985727`)**, loại ngày sinh `01-01` nghi vấn mặc định, **tách biệt hoàn toàn** với tập `N = 100` của Đợt 5 (`0` trùng lặp).
- **Lọc nghề chéo nghiêm ngặt:** `van_nghe` (`300`: *composer, painter, poet, novelist*) loại bỏ *politician, military_officer, physicist, mathematician, chemist*; `quan_chinh_khoa` (`300`: *physicist, mathematician, chemist, military_officer*) loại bỏ nghề văn nghệ.
- **Cân bằng tuyệt đối 2 chiều (`p = 1.0`):**
  - `5` thời kỳ (`1750–1799`, `1800–1849`, `1850–1899`, `1900–1924`, `1925–1949`): mỗi ô đúng **`60` `van_nghe` / `60` `quan_chinh_khoa`** (`χ² p = 1.0`). Năm sinh TB gần trùng khít: **`1865.53` vs `1864.63`**.
  - `10` Thiên Can năm sinh (`year % 10 = 0..9`): mỗi Can đúng **`30` `van_nghe` / `30` `quan_chinh_khoa`** (`χ² p = 1.0`). Kiểm tra *Fisher* Kim/Thủy vs Mộc/Hỏa: `van_nghe` **`119 vs 121`**, `quan_chinh_khoa` **`119 vs 123`**, **`p_Fisher = 1.0`** *(triệt tiêu sạch bẫy `mod 10`, `p_Fisher = 0.0075` của Đợt 5!)*.
- **Năm đỉnh thật (`peak_year`) từ Wikidata (`P166/P585` giải thưởng hoặc `P39/P580` nhận chức):** **`566 / 600`** người có mốc năm đỉnh thật, đối chiếu với năm mất thật (`P570`).
- **Lực thống kê (`Bonferroni × 6`, `α_Bonf = 0.001667`, lực `80%`):**
  - Ngưỡng `N` yêu cầu cho `AUROC = 0.60`: **`530`**.
  - **`MDE` ở `N = 600`:** **`0.5940`** (tập `peak_year N = 566`: **`0.5968`**) — **đạt chuẩn kiểm định dứt điểm vùng `AUROC >= 0.60`!**
- **Giới hạn ghi nhận minh bạch:** (1) `Wikidata` không có giờ sinh nên `L1, L3, L4, L5, L6` lấy trung bình đều trên `12` canh giờ (`7.200` lá số); (2) tỷ lệ nữ còn lệch (`van_nghe 54/300` vs `quan_chinh_khoa 8/300`).

### 1.2 Kết quả `6` phép thử mù (`20.000` hoán vị tự do + khóa tầng `era × mod 10`)

| Mã phép thử | `n` | Chỉ số chính | `p_raw` *(tầng/hai phía)* | `p_Bonf (×6)` | Kết luận |
|---|---:|---:|---:|---:|---|
| `L1` — Chỉ số cổ điển Văn tinh vs Võ–Quý | `600` | `AUROC = 0.51699` | `0.235488` | `1.0` | **BÁC BỎ** |
| `L3` — Vận hạn *Trung Châu* (`peak` vs `death`) | `566` | `Δ = -0.01620` (`228+ / 227- / 111=`) | `0.593420` | `1.0` | **BÁC BỎ** |
| `L4_115` — *Hàm Số* `115` luật gốc (`peak` vs `death`) | `566` | `Δ = -0.23204` (`234+ / 272- / 60=`) | `0.082346` | `0.494076` | **BÁC BỎ** |
| `L4_122` — *Hàm Số* `122` luật đã vá (`peak` vs `death`) | `566` | `Δ = -0.23314` (`235+ / 272- / 59=`) | `0.083346` | `0.500076` | **BÁC BỎ** |
| `L5` — `Ridge LOOCV` Tử Vi `25D` | `600` | `AUROC = 0.49918` (`acc = 0.5067`) | `0.328734` | `1.0` | **BÁC BỎ** |
| `L6` — `Ridge LOOCV` Song Phái `50D` (`TV+BT`) | `600` | `AUROC = 0.46467` (`acc = 0.4717`) | `0.697915` | `1.0` | **BÁC BỎ** |

### 1.3 Phân rã từng trụ (`pillar ablation`) — Xác nhận tan biến ảo ảnh Đợt 5

| Bộ đặc trưng | Số chiều | `AUROC` Đợt 5 (`N=100`, lệch Can năm) | `AUROC` Đợt 6 (`N=600`, `p_Fisher = 1.0`) | `p_perm_stratified` |
|---|---:|---:|---:|---:|
| **`YEAR_10`** *(Can–Chi năm)* | `10` | `0.6908` | **`0.47132`** | `0.051797` |
| **`MONTH_10`** *(Can–Chi tháng)* | `10` | `0.4588` | **`0.47684`** | `0.474376` |
| **`DAY_10`** *(Can–Chi ngày)* | `10` | `0.5060` | **`0.41299`** | `0.912254` |
| **`BT_25D_local`** *(Bát Tự proxy)* | `25` | `0.7556` | **`0.45313`** | `0.778311` |
| **`TV_25D`** *(Tử Vi)* | `25` | `0.4120` | **`0.49918`** | `0.328734` |
| **`Song Phái 50D`** | `50` | `0.7120` | **`0.46467`** | `0.697915` |
| `birth_year_only` | `1` | `0.5308` | **`0.50506`** | — |

> **Kết luận thẳng thắn của `TN20`:** Khi khử sạch nhiễu chọn mẫu `mod 10` và nâng cỡ mẫu lên `N = 600` (`MDE = 0.594`), **ảo ảnh `AUROC = 0.712–0.756` ở Đợt 5 tan biến hoàn toàn về quanh `0.45–0.52`**. Chưa có bằng chứng thực nghiệm nào cho thấy `Tử Vi`, `Bát Tự`, `Trung Châu`, `Hàm Số` hay `Song Phái 50D` phân biệt được lĩnh vực nghề nghiệp hoặc năm đỉnh–năm mất ở ngưỡng `AUROC >= 0.60`.

---

## 2. `TN21` — Kiểm toán vét cạn `122` luật `ham_so_han.json` & Sổ định lượng `101` dị bản *Toàn Thư*

### 2.1 Đối chiếu Trước (`a8bd4945f^`) vs Sau (`eb5b80cce` + cắt nhánh chết `30094`) trên `17.280` khuôn (`ngày = 15`)
- **`116 / 122`** luật khớp ngay trên lưới `17.280` khuôn (`60 Hoa Giáp × 12 tháng × 12 giờ × 2 giới`, `lunar_day = 15`).
- **`6` luật còn lại nhạy với `lunar_day`:** kiểm trên `ngày 1..30` xác nhận `30003` (`816` hit), `30011` (`1.440`), `30029` (`492`), `30059` (`180`), `30060` (`1.440`).
- **Chứng minh vét cạn `720 / 720` trạng thái `(Hoa Giáp × vị trí Tử Vi)` cho `30055` (`toi:thai_duong hoi:tang_mon,da_la,hoa_ky`):**
  - Không hề `UNSAT`, nhưng **cực hiếm (`4 / 720 = 0.5556%`)**: chỉ xuất hiện ở các năm **`Đinh` (`Mão, Sửu, Dậu, Tỵ`)** khi `Tử Vi` ở `Dần` → `Thái Dương` ở `Hợi` tối!
  - Kết luận: **`122 / 122` luật hiện hành đều thỏa được (`all_122_satisfiable = true`)**.
- **Chứng minh đại số `144 / 144` tổ hợp `(chi năm × tháng âm)` và cắt nhánh chết trong `30094`:**
  - Nhánh 1 cũ sau PR `#189` (`hoi:hong_loan,ta_phu,huu_bat,thien_rieu`) cho **`0 / 144` (`0 / 518.400`)**, tập con tối đa chỉ **`3 / 4`** sao (vd. năm `Tý`, tháng `2`, `Thiên Hỷ` tại `Dậu`: khớp `hong_loan, huu_bat, ta_phu`, thiếu `thien_rieu`).
  - Đã **cắt bỏ nhánh chết `0/518.400`** trong [ham_so_han.json](../../data/tu_vi/ham_so_han.json), giữ nguyên nhánh thật duy nhất `hoi:hong_loan,thien_rieu menh.hoimot:long_tri,phuong_cac` (**`2.560 / 17.280`** hit, không thay đổi bất kỳ đầu ra chạy thật nào).

| Mã | Sao | Trước `PR #189` (`0` hit?) | Hits `/17.280` trước | Sau vá `M5 + TN21` (hits từng nhánh `;`) | Tổng `/17.280` |
|---:|---|---:|---:|---|---:|
| `30008` | `vu_khuc` | `UNSAT` | `0` | `[1440, 2880, 2880]` | **`7.200`** |
| `30009` | `vu_khuc` | `UNSAT` | `0` | `[2016, 1728]` | **`3.744`** |
| `30046` | `thai_am` | `UNSAT` | `0` | `[2880, 2880]` | **`5.760`** |
| `30084` | `long_tri` | `UNSAT` | `0` | `[2304]` | **`2.304`** |
| `30089` | `ts_thai` | `UNSAT` | `0` | `[3744, 648]` | **`4.392`** |
| `30094` | `thien_hy` | `UNSAT` | `0` | `[2560]` *(đã cắt nhánh 1 `0/144`)* | **`2.560`** |
| `30117` | `thien_su` | *Mẫu Đợt 5 lệch parity* | **`2.880`** | `[2880]` | **`2.880`** |

### 2.2 Sổ định lượng **`101`** dị bản *Toàn Thư* ([so-di-ban-toan-thu-101.json](so-di-ban-toan-thu-101.json))
- Tổng: **`101` dị bản** (`28` Q1 + `73` Q2; căn cứ `ban_in_khac`: `96`, `mach_cau`: `5`).
- Phân loại tự động: `chinh_ta_dau_cau_gan_hinh` **`44`** · `sai_ten_sao` **`19`** · `sai_can_chi_cung_vi` **`15`** · **`dao_cuc_cat_hung` `9`** · `sai_ngu_hanh_sao` **`7`** · `them_bot_dieu_kien_sao` **`6`** · `khuyet_chu_moc_ban` **`1`**.
- **9 ca đảo cực cát/hung được gắn cờ tự động** (nếu tin mù đơn bản sẽ luận ngược `180°`):
  `Q1-08` (*诸吉合照 ↔ 诸凶合照*), `Q1-15` (*作祸无深 ↔ 作祸忧深*), `Q1-25` (*福非轻 ↔ 祸非轻*), `Q2-40` (*祸必多 ↔ 福必多*), `Q2-62` (*无妄福 ↔ 无妄祸*), `Q2-63` (*有吉福轻…未等论 ↔ 有吉祸轻…夭寿论*), `Q2-64` (*无祸危 ↔ 有祸危*), `Q2-66` (*性重 ↔ 性恶*), `Q2-73` (*可免多死亡 ↔ 恶多死亡*).
  *(Ghi chú soát mắt: `Q1-13` `福德其福稍轻 ↔ 福德其祸稍轻` cũng là ca đảo `福↔祸` — bộ lọc tự động bỏ sót vì chữ `福` xuất hiện sẵn trong `福德`.)*

---

## 3. `TN22` — Xác minh `Hợp Hôn` (`N = 10.000` cặp) & Dọn `cdk_cung_analyzer.py`

| Chỉ số `hop_hon.py` | Trước bản vá `M5` | Sau bản vá (`eb5b80cce` + dọn hằng thừa) |
|---|---:|---:|
| **`Dual Barnum`** *(vừa khen `khoa_duyen` vừa nhắc `cho_phai_giu`)* | **`95.92%`** | **`33.98%`** (`3.398 / 10.000`, đạt mục tiêu `< 40%`) |
| Điểm `ha_lac` *(TB / độ lệch chuẩn)* | `50.00 / 0.00` *(hằng số)* | **`55.799 / 12.588`** |
| Tương quan Pearson `r(ha_lac, diem_tong)` | **`0.00000`** | **`0.16979`** |
| `r(cuong_nhu / tu_vi / bat_tu / con_cai)` | `0.858 / 0.334 / 0.334 / 0.239` | `0.85073 / 0.34943 / 0.35092 / 0.25898` |
| Phân bố 4 mức *(Cao / Khá / Vừa / Cần dụng công)* | `0.30% / 37.02% / 54.44% / 8.24%` | `0.57% / 38.90% / 54.56% / 5.97%` |
| Độ nhạy lệch **`+1` canh giờ** (`1.000` cặp) | nhảy bậc `45.8%`, lật cờ `25.6%` | nhảy bậc **`46.6%`**, lật cờ **`32.9%`** |

- **Dọn mã hoàn tất:**
  - `engine/tu_vi/hop_hon.py`: xóa hằng số thừa `_TU_VI_LOC_DON_NHAN`.
  - `engine/tu_vi/cdk_cung_analyzer.py`: sửa 2 chỗ trừ năm dương lịch (`678–680`, `827–829`) sang **`tuoi_mu`** đồng bộ `from_birth.tuoi_mu` (ghi rõ `tuổi mụ` ở dòng `852`), xóa `from datetime import datetime` thừa trong `_compute_luu_nien_years` (`1007`). Kiểm chứng mốc sinh trước Tết `1990-01-20T10:00:00` tại `2026` → **`~38 tuổi mụ`** ở cả `_build_tong_doan_context` lẫn `_build_dai_han_context`.

---

## 4. Bảng Tổng Kết 3 Cột cho CEO Anh Thắng

| [1] Đã chứng minh & Khóa chặt trong mã | [2] Giới hạn mở / Kinh nghiệm cổ nhân (`ADR-0002`) | [3] Ảo ảnh & Lỗi đã bóc tách / Triệt tiêu |
|---|---|---|
| • **`122 / 122`** luật *Tử Vi Hàm Số* thỏa được (`30055` cực hiếm `4/720 = 0.56%`); cắt nhánh chết `30094` (`0/144`).<br/>• Sổ **`101` dị bản *Toàn Thư*** đầy đủ định lượng.<br/>• `hop_hon.py`: `Dual Barnum` **`95.92% → 33.98%`**, `ha_lac r = 0.0 → 0.16979`.<br/>• `cdk_cung_analyzer.py` đồng bộ `tuổi mụ` cả 3 chỗ và sạch import thừa. | • Nếu tín hiệu cổ nhân tồn tại nhưng cực nhẹ (`AUROC <= 0.55`), cần **`N >= 2.119`** hồ sơ có giờ sinh hộ tịch chuẩn (mẫu Wikidata chưa có giờ sinh).<br/>• Lưu ý `hop_hon.py` vẫn nhạy mạnh với lệch giờ (`46.6%` nhảy bậc ở `+1` canh giờ) — **bắt buộc cảnh báo rõ khi người dùng không chắc giờ sinh**. | • **Ảo ảnh Đợt 5 `L6 = 0.712` / `BT = 0.756` tan biến hoàn toàn** trên `N = 600` cân bằng (`p_Fisher = 1.0`): `L6 = 0.46467`, `L5 = 0.49918`, `YEAR_10 = 0.47132`.<br/>• **`9` (+`Q1-13` soát mắt) dị bản đảo cực cát/hung** trong *Toàn Thư* — cấm dựa mù vào 1 bản quét duy nhất. |
