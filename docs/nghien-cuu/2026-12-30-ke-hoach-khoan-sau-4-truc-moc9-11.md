# Kế Hoạch Khoan Sâu 4 Trục Tổ Yi (`Mốc 9–11`)
**Từ Điển · Tự Điển Lục Thư · Thấu Hiểu Ngữ Pháp Cổ Văn · Biện Chứng Tỷ Lệ Nền Thực Nghiệm**

**Ngày:** 2026-12-30 · **Kho đích:** `ozvietnam/yi-chronos` (`main @ d0a72aa23`) · **Bộ khung nguồn:** `ozvietnam/oz-deep-research` PR #156 (`c3dd7eb`) · **Hạt giống dữ liệu:** [`docs/nghien-cuu/du-lieu-thi-diem/yi-moc9-11-character-etymology-and-particle-seeds.json`](du-lieu-thi-diem/yi-moc9-11-character-etymology-and-particle-seeds.json)

## Thẻ quyết định
- **Câu hỏi:** Bốn trục yếu (`Tự điển`, `Từ điển`, `Thấu hiểu`, `Biện chứng`) khoan bằng nguồn nào, chia mấy mũi và khi nào khách thấy kết quả?
- **Khuyến nghị:** Chia `4` mũi độc lập không chồng tệp chạy song song `3` đợt (`30/12 23:30` · `31/12 21:00` · `01/01 12:00`) bằng `3` cổ tịch `PUBLIC-DOMAIN` + chuẩn `Wilson 95%`.
- **Chi phí/tháng:** `0 USD/tháng` biên (bộ trích `0-LLM`, không gọi `API LLM` trả phí).
- **Giấy phép:** `PUBLIC-DOMAIN` (*Thuyết Văn Giải Tự*, *Kinh Truyện Thích Từ*, *Khang Hi Tự Điển*); loại `cjkvi/cjkvi-ids` và `skishore/makemeahanzi`.
- **Rủi ro chính:** Bịa `base_rate_pct` khi thiếu mẫu (`n < 30`), đường dẫn `404` Wikisource (`/卷一`, `/卷01`, `助字辨略`), và khớp nhầm hư từ đơn (`如`, `夫`, `第`, `特`, `使`) trong từ kép.
- **Tệp áp dụng:** Tài liệu kế hoạch này + `docs/nghien-cuu/du-lieu-thi-diem/yi-moc9-11-character-etymology-and-particle-seeds.json`.
- **Trạng thái kiểm chứng:** `FACT` (đo sống `https://kinhdich.online` 19:00 30/12, kiểm sống `3` nguồn PD + `6` bẫy, đối chiếu móc mã `strata12_research.py:72-75` & `adr0002_polyphonic.py:108`).

---

## 1. Chẩn đoán `4` điểm nghẽn đo sống (`19:00` · 30/12/2026)

| Trục năng lực | Hiện trạng đo sống trên `kinhdich.online` | Mục tiêu cuối chiến dịch | Chênh lệch / Việc cần khoan |
| :--- | :---: | :---: | :--- |
| **Tự điển** *(chữ Hán đơn)* | **`13`** chữ đơn *(~10%)* | **`≥ 300`** chữ đơn *(Đợt 1: `120` → Đợt 3: `≥ 300`)* | Chiết tự Lục Thư, nghĩa gốc, biến nghĩa đa phái và bẫy dịch nhầm hiện đại |
| **Từ điển `4` cột** | **`609`** mục | **`771`** mục *(+162 mục)* | `Chiêm sự +60`, `Đại Lục Nhâm 0 → 30`, `Thái Ất 0 → 30`, `Thiết Bản 7 → 30`, `Thần Số 6 → 25` |
| **Thấu hiểu** *(ngữ pháp & chuyên khảo)* | **`158`** chuyên khảo · `0` bộ hư từ · chưa mở `P1-04` | **`213`** chuyên khảo *(+55 bài)* · **`36`** hư từ · mở xem thử & hộp tra chữ đơn | `Kỳ Môn 4 → 12`, `Mai Hoa 4 → 12`, `Lục Hào 5 → 12`, `Chu Dịch 7 → 14`, `Đại Lục Nhâm 0 → 8`, `Thái Ất 0 → 8`, `Thiết Bản 3 → 12` |
| **Biện chứng** *(tỷ lệ nền)* | **`0 / 158`** (`base_rate_pct = None`) | **`158 / 158`** (`Wilson 95%`, chặn `n < 30`) | Dùng không gian mẫu sẵn có trong kho (`N=600` Wikidata, `10.000` Kỳ Môn, `64/384` quẻ/hào, `129.600` Hoàng Cực, `60` Hoa Giáp) |

---

## 2. Sơ đồ điều phối `4` mũi × `3` đợt

```mermaid
flowchart LR
  KIT["Bộ khung chuẩn oz-deep-research PR #156 (c3dd7eb)"] --> M1["Mũi 1: yi-nhan-tuong (Tự điển Lục Thư & 36 hư từ)"]
  KIT --> M2["Mũi 2: yi-bat-tu (Tỷ lệ nền Wilson 95% & Chiêm sự)"]
  KIT --> M3["Mũi 3: yi-tu-vi (Đại Lục Nhâm, Thái Ất, Thiết Bản, Thần Số)"]
  M1 --> W1["Đợt 1 · 30/12 23:30 (Xem thử + 120 chữ + 36 hư từ + 158/158 nền)"]
  M2 --> W1
  M2 --> W2["Đợt 2 · 31/12 21:00 (+162 từ điển + 55 chuyên khảo)"]
  M3 --> W2
  M1 --> W3["Đợt 3 · 01/01 12:00 (≥300 chữ đơn + Hộp tra chữ đơn)"]
  W1 --> M4["Mũi 4: yi-chronos (Tích hợp & triển khai live)"]
  W2 --> M4
  W3 --> M4
```

---

## 3. Nguồn cổ tịch `PUBLIC-DOMAIN` (`HTTP 200`) & `6` bẫy đã loại

| Tác phẩm | URL kiểm sống (`?action=raw`) | Quy mô đo thật | Bản quyền | Bẫy cần tránh |
| :--- | :--- | :---: | :--- | :--- |
| *Thuyết Văn Giải Tự* (`/01../15`) | `https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/01` | Quyển `01`: `79.858` UTF-16 · `/02`: `19.331` · `/15`: `2.225` | `Template:PD-old` | `/卷一`, `/卷01` trả `HTTP 404` |
| *Kinh Truyện Thích Từ* | `https://zh.wikisource.org/wiki/%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E` | Nguyên khối: `130.496` ký tự | Tác giả mất `1834` | `/卷一` trả `HTTP 404`; *Trợ Tự Biện Lược* `404` |
| *Khang Hi Tự Điển* | `https://zh.wikisource.org/wiki/%E5%BA%B7%E7%86%99%E5%AD%97%E5%85%B8` | Mục lục: `3.909` ký tự (`/<bộ>/<nét>`) | `Template:PD-old` | — |

**Loại bỏ (`daBo`):** `cjkvi/cjkvi-ids` (ngưng `1.405` ngày, `spdxLicense: NONE`), `skishore/makemeahanzi` (`NOASSERTION`, trộn `LGPL`/Arphic).

---

## 4. Đặc tả kỹ thuật `4` trục & hạt giống dữ liệu

Toàn bộ dữ liệu máy đọc nằm tại [`docs/nghien-cuu/du-lieu-thi-diem/yi-moc9-11-character-etymology-and-particle-seeds.json`](du-lieu-thi-diem/yi-moc9-11-character-etymology-and-particle-seeds.json):
- **`20` chữ Hán hạt giống Lục Thư** (`YI_DIAMOND_SEED_CHARACTERS`): `氣`, `神`, `體`, `用`, `命`, `運`, `象`, `數`, `理`, `勢`, `德`, `煞`, `空`, `亡`, `墓`, `絕`, `生`, `克`, `制`, `化` — đủ `8` trường chuẩn (`char`, `hanViet`, `lucThu`, `etymologySource`, `ancientCoreSenseVi`, `eraOrSchoolShifts`, `modernFalseFriendVi`, `sourceLicenseSpdx="PUBLIC-DOMAIN"`).
- **`36` hư từ ngữ pháp cổ văn** (`YI_CLASSICAL_PARTICLE_AST_GRAMMAR`) chia `6 × 6` nhóm toán tử:
  - `UNIVERSAL_SCOPE`: `凡`, `皆`, `悉`, `俱`, `咸`, `盡`
  - `WHEN_CONDITION`: `苟`, `若`, `如`, `設`, `倘`, `使`
  - `UNLESS_REVERSAL`: `惟`, `唯`, `獨`, `但`, `特`, `第`
  - `CONCESSIVE_PIVOT`: `雖`, `縱`, `即`, `借使`, `假令`, `饒`
  - `INVARIANT_OVERRIDE`: `無論`, `不論`, `不問`, `莫論`, `勿論`, `靡論`
  - `CAUSAL_INFERENCE`: `蓋`, `夫`, `故`, `是以`, `乃`, `則`
  - *Lưu ý triển khai Python (`engine/yi_wiki/char_etymology.py`):* quét từ ghép `2` chữ trước từ đơn `1` chữ và **bổ sung rào tránh khớp nhầm ký tự đơn (`如`, `夫`, `第`, `特`, `使`) nằm bên trong từ kép hiện đại**.
- **Chuẩn tỷ lệ nền `Wilson 95%`:** chặn cứng (`fail-closed`) khi thiếu `sampleSpaceId`, số âm/không nguyên, `hitCount > sampleSize`, hoặc **`sampleSize < 30`**. Ba dải tại `engine/yi_wiki/adr0002_polyphonic.py:26-44, 93-98` (`hiem < 10.0%`, `thuong_gap <= 35.0%`, `pho_bien_nen > 35.0%`) và móc đọc dữ liệu tại dòng `108` (`_estimate_monograph_base_rate_pct`).

---

## 5. Phân công `4` mũi không chồng tệp (`A ∩ B ∩ C ∩ D = ∅`)

| Mũi | Trạm phụ trách | Tệp sở hữu độc quyền | Đầu ra theo đợt |
| :---: | :--- | :--- | :--- |
| **Mũi 1** | `yi-nhan-tuong` | `engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json`, `engine/yi_wiki/char_etymology.py`, `tests/test_char_etymology_luc_thu.py` | Đợt 1: `120` chữ đơn Lục Thư + `36` hư từ · Đợt 3: `≥ 300` chữ đơn |
| **Mũi 2** | `yi-bat-tu` | `engine/yi_wiki/packs/pack_bien_chung_chiem_su_mo_rong.json`, `scripts/measure_monograph_base_rates.py`, `engine/yi_wiki/base_rate_empirical.json`, `tests/test_base_rate_and_chiem_su_packs.py` | Đợt 1: `158/158` tỷ lệ nền (`Wilson 95%`) · Đợt 2: `Kỳ Môn 4→12`, `Mai Hoa 4→12`, `Lục Hào 5→12`, `Chu Dịch 7→14`, `+60` từ điển `4` cột |
| **Mũi 3** | `yi-tu-vi` | `engine/yi_wiki/packs/pack_tam_thuc_thiet_ban_than_so.json`, `tests/test_tam_thuc_thiet_ban_pack.py` | Đợt 2: `Đại Lục Nhâm 0→30` từ + `8` bài · `Thái Ất 0→30` từ + `8` bài · `Thiết Bản 7→30` từ + `3→12` bài · `Thần Số 6→25` từ *(giữ khóa *Campbell 1931* tới `2027-01-01`)* |
| **Mũi 4** | `yi-chronos` | `engine/yi_wiki/strata12_research.py` *(dòng `72–75`: `_EXTRA_SCHOOL_LABELS_VI`)*, `engine/yi_wiki/adr0002_polyphonic.py` *(dòng `108`)*, `client/webapp/src/components/WikiText.vue`, `client/webapp/src/components/wiki/WikiChuyenKhao12Phai.vue` | Hoàn tất cổng QA Trang Hội Tụ + `P1-04` + nối `3` mũi + hộp tra chữ đơn + deploy live `3` đợt |

---

## 6. Lịch `3` đợt lên sống & rào an toàn

| Đợt | Mốc lên sống (giờ VN) | Nội dung giao cho khách trên `kinhdich.online` |
| :---: | :---: | :--- |
| **Đợt 1** | **Đêm `30/12` · trước `23:30`** | Trang Hội Tụ (khi vượt cổng QA) + xem thử không đăng nhập (`P1-04`) + `158/158` tỷ lệ nền + `120` chữ đơn Lục Thư + `36` hư từ |
| **Đợt 2** | **Tối `31/12` · trước `21:00`** | `+162` từ điển `4` cột tối thiểu (`609 → 771`; hướng tới `≥ 780` tính cả mục đệm) + `+55` chuyên khảo (`158 → 213`) phủ kín `12/12` trường phái |
| **Đợt 3** | **Trưa `01/01/2027` · trước `12:00`** | `≥ 300` chữ đơn Lục Thư + hộp tra chữ đơn trên `WikiText.vue` / `WikiChuyenKhao12Phai.vue` + nghiệm thu tổng thể |

**Rào an toàn:** Giữ `payOS`/`SePay` **TẮT**, khóa *Florence Campbell 1931* tới hết **`2027-01-01`**, `0` khóa `API LLM` trả phí, `0` dữ liệu riêng khách hàng.
