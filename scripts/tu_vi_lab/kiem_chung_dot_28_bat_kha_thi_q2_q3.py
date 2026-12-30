#!/usr/bin/env python3
"""Kiểm toán hình học 14 chính tinh trên 4.117 luật của 6 bảng Tử Vi cốt lõi (Đợt 28).

Quét toàn bộ 6 bảng:
- `toan_thu_q1.json` (289 dòng)
- `toan_thu_q2.json` (464 dòng)
- `toan_thu_q3.json` (1.054 dòng)
- `trung_chau_q1.json` (1.172 dòng)
- `nguyet_do_dieu_kien.json` (371 dòng)
- `tan_bien_cung.json` (767 dòng)

Tìm mọi luật bất khả thi về mặt toán học (`0 / 12` vị trí `Tử Vi` = `0 / 518.400` lá số)
dưới phép đặt cố định 14 chính tinh, và xác minh các bất biến đồng dư mod 12
đứng sau cả 4 ngoại lệ cổ tịch (`Q2 #175`, `Q2 #270`, `Q3 #10228`, `Q3 #10229`).

100% Zero-PII, Zero-LLM, chỉ đọc dữ liệu nguồn.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import nguyet_do
from engine.tu_vi.an_sao import cast_la_so

BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
STAR_VN = {
    "tu_vi": "Tử Vi", "thien_co": "Thiên Cơ", "thai_duong": "Thái Dương",
    "vu_khuc": "Vũ Khúc", "thien_dong": "Thiên Đồng", "liem_trinh": "Liêm Trinh",
    "thien_phu": "Thiên Phủ", "thai_am": "Thái Âm", "tham_lang": "Tham Lang",
    "cu_mon": "Cự Môn", "thien_tuong": "Thiên Tướng", "thien_luong": "Thiên Lương",
    "that_sat": "Thất Sát", "pha_quan": "Phá Quân",
}
CHI_IDX = {
    "ty": 0, "suu": 1, "dan": 2, "mao": 3, "thin": 4, "ti": 5,
    "ngo": 6, "mui": 7, "than": 8, "dau": 9, "tuat": 10, "hoi": 11,
}
FILES = [
    "toan_thu_q1.json",
    "toan_thu_q2.json",
    "toan_thu_q3.json",
    "trung_chau_q1.json",
    "nguyet_do_dieu_kien.json",
    "tan_bien_cung.json",
]


def _get_12_tu_vi_states() -> dict[int, dict[str, int]]:
    seen: dict[int, dict[str, int]] = {}
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch="Tý",
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            tv = ls["chinh_tinh"]["Tử Vi"]
            if tv not in seen:
                seen[tv] = dict(ls["chinh_tinh"])
    assert len(seen) == 12
    return seen


def _scan_table(fn: str, states: dict[int, dict[str, int]]) -> dict:
    rows = json.loads((ROOT / "data/tu_vi" / fn).read_text(encoding="utf-8"))["y"]
    impossibles = []
    checked_rows = 0
    for r in rows:
        khi = r.get("khi", "")
        if not khi:
            continue
        dk = nguyet_do.doc_dieu_kien(khi)
        base_sao = r.get("sao")
        if base_sao not in STAR_VN:
            base_sao = next(
                (s for n, m, ds in dk if n == "" and m == "co" for s in ds if s in STAR_VN),
                None,
            )
        if not base_sao:
            continue
        has_checked_op = any(
            n == "" and (
                (m in ("co", "hoi", "khong") and any(s in STAR_VN for s in ds))
                or m == "chi"
                or (m == "hoimot" and ds and all(s in STAR_VN for s in ds))
            )
            for n, m, ds in dk
        )
        if has_checked_op:
            checked_rows += 1
        ok = False
        for tv in range(12):
            ct = states[tv]
            bi = ct[STAR_VN[base_sao]]
            tv_ok = True
            for n, m, ds in dk:
                if n != "":
                    continue
                if m == "co":
                    if any(s in STAR_VN and ct[STAR_VN[s]] != bi for s in ds):
                        tv_ok = False
                        break
                elif m == "hoi":
                    if any(s in STAR_VN and (ct[STAR_VN[s]] - bi) % 12 not in (0, 4, 6, 8) for s in ds):
                        tv_ok = False
                        break
                elif m == "hoimot":
                    if ds and all(s in STAR_VN for s in ds):
                        if not any((ct[STAR_VN[s]] - bi) % 12 in (0, 4, 6, 8) for s in ds):
                            tv_ok = False
                            break
                elif m == "chi":
                    if bi not in {CHI_IDX[c] for c in ds}:
                        tv_ok = False
                        break
                elif m == "khong":
                    if any(s in STAR_VN and ct[STAR_VN[s]] == bi for s in ds):
                        tv_ok = False
                        break
            if tv_ok:
                ok = True
                break
        if not ok:
            raw_txt = r.get("viet", r.get("trich", ""))
            clean_txt = " ".join(str(x) for x in raw_txt) if isinstance(raw_txt, list) else str(raw_txt)
            impossibles.append({
                "id": r.get("ma", r.get("id")),
                "sao": r.get("sao"),
                "cung_or_loai": r.get("cung", r.get("loai")),
                "trang": r.get("trang"),
                "khi": khi,
                "han": r.get("han", ""),
                "text": clean_txt.strip(),
            })
    return {
        "file": fn,
        "total_rows": len(rows),
        "checked_ge1_cond": checked_rows,
        "impossible_count": len(impossibles),
        "impossibles": impossibles,
    }


def _vn_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def build_report(data: dict) -> str:
    inv = data["modular_invariants"]
    lines = [
        "# 19. Kiểm Toán Hình Học 14 Chính Tinh Trên 4.117 Luật Cốt Lõi & 4 Ngoại Lệ Cổ Tịch `0 / 518.400` (Đợt 28)",
        "",
        "- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_28_bat_kha_thi_q2_q3.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII).",
        "- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-28-bat-kha-thi-q2-q3.json`.",
        "- **Thái độ học thuật:** Giữ nguyên văn bản cổ và chỉ ra mâu thuẫn hình học bằng chứng minh đồng dư `mod 12`, tôn trọng tác giả cổ nhân (không tự ý xóa dữ liệu cổ tịch).",
        "",
        f"## 1. Kết quả quét {_vn_int(data['total_rows_scanned'])} dòng ({_vn_int(data['total_checked_ge1_cond'])} dòng thực kiểm `≥1` điều kiện) trên 6 bảng cốt lõi",
        "",
        "Phạm vi bộ quét chỉ xét ràng buộc cùng cung (`noi == \"\"`) với 5 toán tử thuần hình học 14 chính tinh (`co`, `hoi`, `hoimot` thuần chính tinh, `chi`, `khong`); bộ quét bỏ qua các dòng `khi=\"\"`, dòng thiếu `base_sao` chính tinh, `noi != \"\"`, `tai:`, `sang:/toi:`, `hoa:`, `mot`, `khonghoi`, `it2`, `vcd/cochinh/don/hai`.",
        "",
        "| Bảng dữ liệu | Tổng số dòng | Dòng thực kiểm | Số luật bất khả thi (`0/12` vị trí `Tử Vi`) |",
        "| --- | ---: | ---: | ---: |",
    ]
    for tbl in data["tables"]:
        lines.append(f"| `{tbl['file']}` | {_vn_int(tbl['total_rows'])} | {_vn_int(tbl['checked_ge1_cond'])} | **{tbl['impossible_count']}** |")

    lines += [
        "",
        "## 2. Năm bất biến đồng dư `mod 12` chứng minh trên cả 12 vị trí `Tử Vi`",
        "",
        f"- `(Thiên Phủ − Phá Quân) mod 12`: **`{inv['thien_phu_minus_pha_quan_mod12']}`** (luôn bằng `2`, không bao giờ thuộc `{{0, 4, 6, 8}}` đồng cung / tam hợp / xung chiếu).",
        f"- `(Thiên Lương − Phá Quân) mod 12`: **`{inv['thien_luong_minus_pha_quan_mod12']}`** (luôn bằng `7`, không bao giờ thuộc `{{0, 4, 6, 8}}`).",
        f"- `(Thái Dương − Thiên Đồng) mod 12`: **`{inv['thai_duong_minus_thien_dong_mod12']}`** (luôn bằng `2`, không bao giờ thuộc `{{0, 4, 6, 8}}`).",
        f"- Cung đồng cung của `Thiên Cơ` và `Thiên Lương`: **`{inv['co_luong_co_palace_branches']}`** (không bao giờ ở `Dần/Thân`).",
        f"- Cung đồng cung của `Thiên Đồng` và `Thiên Lương`: **`{inv['dong_luong_co_palace_branches']}`** (đúng ở `Dần/Thân`!).",
        "",
        "## 3. Phân tích 4 luật `0 / 518.400` phát hiện trong *Toàn Thư* Quyển 2 và Quyển 3",
        "",
        "### 3.1. `toan_thu_q2.json #175` (tr. 108) — `pha_quan`, `hoimot:thien_luong,thien_phu`",
        "- **Câu dẫn:** \"Thiên Lương, Thiên Phủ chế được cái ác của nó\".",
        "- **Chứng minh:** Vì `(Thiên Phủ − Phá Quân) ≡ 2 (mod 12)` và `(Thiên Lương − Phá Quân) ≡ 7 (mod 12)`, nên `Phá Quân` không bao giờ đồng cung, tam hợp hay xung chiếu với `Thiên Phủ` hoặc `Thiên Lương` (`0 / 518.400`). Chữ \"chế\" trong cổ văn chỉ có thể hiểu theo nghĩa tượng/tính chất hoặc nằm ở cung lân cận (nhị hợp/giáp), không phải hội chiếu `tam phương tứ chính`.",
        "",
        "### 3.2. `toan_thu_q2.json #270` (tr. 122) — `hoa_loc`, `co:thien_dong hoi:thai_duong`",
        "- **Câu dẫn:** \"Lộc chủ, Thiên Đồng gặp Thái Dương, thường dân đại phú, ruộng vườn đầy đủ...\".",
        "- **Chứng minh:** Vì `(Thái Dương − Thiên Đồng) ≡ 2 (mod 12)`, hai sao này luôn cách nhau đúng 2 cung (không bao giờ đồng cung, tam hợp hay xung chiếu: `0 / 518.400`). Do đó nếu hiểu chữ \"gặp\" là hội chiếu `tam phương tứ chính` thì mệnh đề không bao giờ kích hoạt.",
        "",
        "### 3.3. `toan_thu_q3.json #10228` & `#10229` (tr. 131, cung Tử Tức) — Nghi nhầm `Thiên Cơ` ↔ `Thiên Đồng`",
        "- **`#10228`:** `sao=thien_co`, `khi=co:thien_luong chi:dan`, Hán văn: `天梁同,在寅宫,有二、三人` (\"hai, ba con\").",
        "- **`#10229`:** `sao=thien_co`, `khi=co:thien_luong chi:than`, Hán văn: `在申宫,女多男少,只可一子` (\"gái nhiều trai ít, chỉ một con trai\").",
        "- **Chứng minh:** Trên cả 12 vị trí `Tử Vi`, `Thiên Cơ + Thiên Lương` chỉ đồng cung tại **`Thìn, Tuất`** (`0 / 518.400` tại `Dần, Thân`), trong khi cặp đồng cung tại **`Dần, Thân`** chính là **`Thiên Đồng + Thiên Lương`**. Nhiều khả năng đây là lỗi khắc nhầm hoặc xếp lạc dòng ở chính bản in cổ *Toàn Thư* quyển 3 (tr. 131) — minh chứng thực nghiệm rõ nét của hiện tượng *tam sao thất bản* (lưu ý mục `thien_dong` cùng trang đã có sẵn `#10247`, `#10248`, `#10249` với lời văn khác).",
        "",
        "## 4. Kết luận ứng dụng",
        "",
        "1. Bốn bảng `toan_thu_q1.json` (289), `trung_chau_q1.json` (1.172), `nguyet_do_dieu_kien.json` (371) và `tan_bien_cung.json` (767) đều **không có luật bất khả thi dưới phạm vi 5 toán tử cùng cung (`co/hoi/hoimot/chi/khong`) đã quét** (kiểm tra chéo khác cung `noi != \"\"` được xử lý lúc chạy trong `engine/tu_vi/nguyet_do.py`, không thuộc bộ quét này; kiểm tra độ sáng `sang:/toi:` theo bảng riêng từng sách có thể tách sang đợt kiểm toán tiếp theo).",
        "2. Giữ nguyên văn bản cổ 4 mục `#175`, `#270`, `#10228`, `#10229` trong kho dữ liệu để bảo toàn chứng cứ văn bản học; chỉ ghi chú rõ ràng khi bình giải để không suy diễn sai lệch.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    states = _get_12_tu_vi_states()
    tables = [_scan_table(fn, states) for fn in FILES]
    data = {
        "batch": "dot_28",
        "total_rows_scanned": sum(t["total_rows"] for t in tables),
        "total_checked_ge1_cond": sum(t["checked_ge1_cond"] for t in tables),
        "total_impossibles": sum(t["impossible_count"] for t in tables),
        "modular_invariants": {
            "thien_phu_minus_pha_quan_mod12": sorted({(states[tv]["Thiên Phủ"] - states[tv]["Phá Quân"]) % 12 for tv in range(12)}),
            "thien_luong_minus_pha_quan_mod12": sorted({(states[tv]["Thiên Lương"] - states[tv]["Phá Quân"]) % 12 for tv in range(12)}),
            "thai_duong_minus_thien_dong_mod12": sorted({(states[tv]["Thái Dương"] - states[tv]["Thiên Đồng"]) % 12 for tv in range(12)}),
            "co_luong_co_palace_branches": sorted(BRANCHES[states[tv]["Thiên Cơ"]] for tv in range(12) if states[tv]["Thiên Cơ"] == states[tv]["Thiên Lương"]),
            "dong_luong_co_palace_branches": sorted(BRANCHES[states[tv]["Thiên Đồng"]] for tv in range(12) if states[tv]["Thiên Đồng"] == states[tv]["Thiên Lương"]),
        },
        "tables": tables,
    }
    out_dir = ROOT / "docs" / "nghien-cuu-tu-vi"
    out_dir.mkdir(parents=True, exist_ok=True)
    jp = out_dir / "so-lieu-dot-28-bat-kha-thi-q2-q3.json"
    mp = out_dir / "19-CHUNG-MINH-4-LUAT-BAT-KHA-THI-Q2-Q3.md"
    jp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mp.write_text(build_report(data), encoding="utf-8")
    print(f"WROTE {jp} ({jp.stat().st_size} B)")
    print(f"WROTE {mp} ({mp.stat().st_size} B)")
    print(f"SCANNED={data['total_rows_scanned']} IMPOSSIBLES={data['total_impossibles']}")


if __name__ == "__main__":
    main()
