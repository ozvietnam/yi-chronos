# 05 — Báo Cáo Nghiệm Thu 5 Đợt Dọn Tết · Viện Nhân Tướng Thực Chứng

> **Ngày chốt:** 30/12/2026 · **Kho:** `ozvietnam/yi-chronos` (Mode A) · **Kế hoạch gốc:** [KE-HOACH-TU-HANH-DON-TET.md](KE-HOACH-TU-HANH-DON-TET.md).
> **Nguyên tắc bất biến được bảo vệ 100%:** `Hình < Khí < Thần < Tâm`, **0 lưu ảnh / 0 lưu ghi âm / 0 dữ liệu sinh trắc cá nhân**, **0 rò mã máy**, **0 màu tím AI**, `autoResume: true`.

---

## 1. Tổng hợp kết quả 5 đợt đã gộp (`Mode A`)

| Đợt | PR | Kết quả chính & bằng chứng đo được |
|---|---|---|
| **Đợt 1** | `#233` (`6f15dd6bc`), `#237` (`623aaa15b`), `#250` (`b8fa57179`) | Dọn gọn toàn web (`360/390/1440px`, khung đầu di động `263 → 105.8 px`, `-60%`); chuẩn hóa `ThanSoPanel.vue` (`ActivePersonBar` ngoài lưới 4 cột, khôi phục `birthDate`, 0 biến legacy, Việt hóa sạch, Chu kỳ năm mới ngay sau Đường đời, `ThanSoPanel.test.js`); gỡ tím AI ở `GieoDuyenPanel.vue`, `SchoolIcon.vue` |
| **Đợt 2** | `#252` (`eead072d2`) | Xóa sạch mã máy (`card-nt-*`, `bytes_zeroized=`, `storage_persisted=`, `Zero-Storage`, `Iron Rule #3/#8/#9`, `ADR-0042`, `t_now`, `t_0`, `AU4`) khỏi giao diện & chuỗi trả về Nhân Tướng; thêm ma trận kiểm thử 5 ca ánh sáng (`26/26` pytest, `strata12_ratchet --strict ĐẠT`) |
| **Đợt 3** | `#243` (`60e58149f`), `#255` (`3564985cb`), `#261` (`f9407a594`) | Chuyển **117 biến CSS cũ** sang token `--read-*` và bỏ màu tím cuối `#7a5ab0` trên 6 component (`BatTuPanel`, `NguHanhDoHinh`, `YiTimelineNarrativePanel`, `HexagramDetailModal`, `BuocDiPanel`, `AuspiciousDayPanel`); **39/39** cặp tương phản `Lô 2` đạt WCAG AA (`5.32:1` – `15.56:1`) |
| **Đợt 4** | `#262` (`agy/tet-dot4-nhan-tuong-thanh-am-5s`) | Bộ đo nhịp giọng cục bộ 5 giây qua Web Audio API (`nhanTuongVoiceMeter.js`: thu mẫu PCM liên tục bằng `ScriptProcessorNode`, trung vị `F0`/`clarity` trên đa cửa sổ hữu thanh, `samples.fill(0)` + `AbortSignal` giải phóng micro ngay khi rời tab); dòng **Khai Xuân Dưỡng Thần** (*Băng Giám* ch.1 & ch.7); vá sạch 2 P2 `#252` |
| **Đợt 5** | Nhánh này (`agy/tet-dot5-nhan-tuong-e2e-wilson95`) | Kiểm định E2E tất định `N=64` ca qua `FastAPI TestClient` + bảng khoảng tin cậy **Wilson 95%** + kiểm độ ổn định test-retest + `0/64` rò mã máy |

---

## 2. Kết quả đo thực tế E2E `N=64` ca (`scripts/nhan_tuong_lab/kiem_chung_nhan_tuong_tet_e2e.py`)

Ma trận `4` chế độ mặt (`150 cm chuẩn`, `selfie 30 cm`, `tối`, `ngược sáng`) × `4` chế độ bàn tay (`trống`, `lo âu chỉ tay`, `tự đo 2D:4D`, `bàn tay vuông`) × `2` chế độ vân tay × `2` chế độ thần thái/giấc ngủ = **`64` ca**.

- **Bảo mật & xóa bộ nhớ RAM:** `zeroize = 64/64` (`bytes_zeroized=True`, `storage_persisted=False`, `biometric_vector_persisted=False`).
- **Header chống lưu đệm:** `Cache-Control: no-store` = **`64/64`**.
- **Rò mã máy / thuật ngữ nội bộ:** **`0/64`** (`card-nt-*`, `card-nhan-tuong-*`, `t_now`, `t_0`, `Iron Rule`, `ADR-0042`, `Zero-Storage`, `PII`, `bytes_zeroized=`, `storage_persisted=`).
- **Độ ổn định test-retest** (cự ly `150 cm`, độ sáng dịu `145 / 165 / 185`): tỷ lệ Tam Đình **`[0.24, 0.526, 0.234]`** giữ nguyên tuyệt đối (`max_retest_delta = 0.0000 < 0.03`).

### Bảng tỷ lệ nền & khoảng tin cậy Wilson 95% (`N=64`)

| Cờ / cảnh báo | Số ca / 64 | Tỷ lệ | Wilson CI 95% | Đánh giá chọn lọc (chống Barnum) |
|---|---:|---:|---:|---|
| `selfie_warning` (Ward et al., 2018) | 16/64 | 25,0% | `[16,01%, 36,82%]` | Chọn lọc đúng ca `30 cm` |
| `lighting_issue` (tối / ngược sáng) | 32/64 | 50,0% | `[38,10%, 61,90%]` | Chọn lọc đúng ca ánh sáng kém |
| `palm_anxiety_guard` (chỉ tay) | 16/64 | 25,0% | `[16,01%, 36,82%]` | Chỉ bật khi người dùng lo lắng |
| `fp_myth_guard` (hoa tay) | 32/64 | 50,0% | `[38,10%, 61,90%]` | Chỉ bật khi hỏi suy diễn hoa tay |
| `than_khi_on_dinh` (thần khí vững) | 32/64 | 50,0% | `[38,10%, 61,90%]` | Tách biệt rõ ca ngủ tốt / thiếu ngủ |
| `thieu_ngu` (`< 6 giờ`) | 32/64 | 50,0% | `[38,10%, 61,90%]` | Tự gắn nhãn lọc nhiễu mệt mỏi |

*(Ghi chú: 3 thẻ nguyên lý đảo chiều nền tảng — `card-nt-bg-c5-tu-mi-01`, `card-nt-nldt-tay-am-01`, `card-nt-xunzi-hinh-di-01` — cố ý đạt `64/64` vì luôn nhắc đặt hành vi thực tế lên trên nét mặt/bàn tay tĩnh; toàn bộ 4 cảnh báo chuyên biệt đều `< 60%`, `max_warning_rate = 50,0%`.)*

---

## 3. Lệnh tái kiểm định tất định

```bash
.venv/bin/python3 scripts/nhan_tuong_lab/kiem_chung_nhan_tuong_tet_e2e.py
.venv/bin/python3 -m pytest tests/test_nhan_tuong_*.py -q
.venv/bin/python3 -m engine.yi_wiki.strata12_ratchet --strict
```

*(Ghi chú vận hành: theo `ADR-0026`, bước đưa bản dựng mới nhất từ `main` lên máy chủ `kinhdich.online` thực hiện qua lệnh kéo image GHCR từ trạm có khóa SSH.)*
