#!/usr/bin/env python3
"""Kiểm toán Đợt 29 — Mâu thuẫn độ sáng (`sang:/toi:`) giữa 5 bảng luật và 3 bảng độ sáng.

Quét toàn bộ các quy tắc có toán tử `sang`, `toi`, `sangmot`, `toimot` (tại `noi == ""`)
trong 5 bảng luật cốt lõi (`toan_thu_q1`, `toan_thu_q2`, `toan_thu_q3`, `trung_chau_q1`,
`tan_bien_cung`) đối chiếu chéo với cả 3 bảng độ sáng trong kho:
- `toan_thu` (bản khắc Toàn Thư quyển 2 — 161/168 ô, khuyết 7 ô)
- `tan_bien` (Tử Vi Đẩu Số Tân Biên — 168/168 ô, bảng mặc định)
- `trung_chau` (Trung Châu Tử Vi Đẩu Số — 168/168 ô)

100% Zero-PII, Zero-LLM, chỉ đọc dữ liệu nguồn.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import mieu_vuong_ham, nguyet_do
from engine.tu_vi.an_sao import cast_la_so

BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
STAR_VN = {
    "tu_vi": "Tử Vi", "thien_co": "Thiên Cơ", "thai_duong": "Thái Dương",
    "vu_khuc": "Vũ Khúc", "thien_dong": "Thiên Đồng", "liem_trinh": "Liêm Trinh",
    "thien_phu": "Thiên Phủ", "thai_am": "Thái Âm", "tham_lang": "Tham Lang",
    "cu_mon": "Cự Môn", "thien_tuong": "Thiên Tướng", "thien_luong": "Thiên Lương",
    "that_sat": "Thất Sát", "pha_quan": "Phá Quân",
}
STARS_LIST = list(STAR_VN.values())
CHI_IDX = {
    "ty": 0, "suu": 1, "dan": 2, "mao": 3, "thin": 4, "ti": 5,
    "ngo": 6, "mui": 7, "than": 8, "dau": 9, "tuat": 10, "hoi": 11,
}
FILES = [
    "toan_thu_q1.json",
    "toan_thu_q2.json",
    "toan_thu_q3.json",
    "trung_chau_q1.json",
    "tan_bien_cung.json",
]


def _get_12_states() -> dict[int, dict[str, int]]:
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


def _scan_brightness(states: dict[int, dict[str, int]]) -> tuple[list[dict], list[dict]]:
    table_stats = []
    for star in STARS_LIST:
        for sach in mieu_vuong_ham.SACH_CO_BANG:
            lvs = [mieu_vuong_ham.muc_theo_sach(star, b, sach) for b in BRANCHES]
            grps = [mieu_vuong_ham.nhom_sang(star, b, sach) for b in BRANCHES]
            nones = [BRANCHES[i] for i, v in enumerate(lvs) if v is None]
            if nones or grps.count("toi") == 0:
                table_stats.append({
                    "star": star,
                    "table": sach,
                    "toi_count": grps.count("toi"),
                    "missing_branches": nones,
                })

    cross_results = []
    for fn in FILES:
        rows = json.loads((ROOT / "data/tu_vi" / fn).read_text(encoding="utf-8"))["y"]
        for sach in mieu_vuong_ham.SACH_CO_BANG:
            checked = 0
            dead = []
            for r in rows:
                sao = r.get("sao")
                khi = r.get("khi", "")
                if sao not in STAR_VN or not khi:
                    continue
                dk = nguyet_do.doc_dieu_kien(khi)
                if not any(n == "" and m in ("sang", "toi", "sangmot", "toimot") for n, m, _ in dk):
                    continue
                checked += 1
                ok = False
                for tv in range(12):
                    ct = states[tv]
                    bi = ct[STAR_VN[sao]]
                    tv_ok = True
                    for n, m, ds in dk:
                        if n != "":
                            continue
                        if m == "chi" and bi not in {CHI_IDX[c] for c in ds}:
                            tv_ok = False
                            break
                        if m == "co" and any(s in STAR_VN and ct[STAR_VN[s]] != bi for s in ds):
                            tv_ok = False
                            break
                        if m == "hoi" and any(s in STAR_VN and (ct[STAR_VN[s]] - bi) % 12 not in (0, 4, 6, 8) for s in ds):
                            tv_ok = False
                            break
                        if m in ("sang", "toi"):
                            for s in ds:
                                if s in STAR_VN and mieu_vuong_ham.nhom_sang(STAR_VN[s], BRANCHES[ct[STAR_VN[s]]], sach) != m:
                                    tv_ok = False
                                    break
                        elif m in ("sangmot", "toimot"):
                            target = "sang" if m == "sangmot" else "toi"
                            chinh_ds = [s for s in ds if s in STAR_VN]
                            if chinh_ds and len(chinh_ds) == len(ds):
                                if not any(mieu_vuong_ham.nhom_sang(STAR_VN[s], BRANCHES[ct[STAR_VN[s]]], sach) == target for s in chinh_ds):
                                    tv_ok = False
                                    break
                        if not tv_ok:
                            break
                    if tv_ok:
                        ok = True
                        break
                if not ok:
                    raw = r.get("viet", r.get("trich", ""))
                    txt = " ".join(str(x) for x in raw) if isinstance(raw, list) else str(raw)
                    dead.append({
                        "id": r.get("ma", r.get("id")),
                        "cung_or_loai": r.get("cung", r.get("loai")),
                        "sao": sao,
                        "trang": r.get("trang"),
                        "khi": khi,
                        "text": txt.strip(),
                    })
            cross_results.append({
                "file": fn,
                "table": sach,
                "checked_rules": checked,
                "dead_count": len(dead),
                "dead_rules": dead,
            })
    return table_stats, cross_results


def build_report(data: dict) -> str:
    lines = [
        "# 20. Kiểm Toán Mâu Thuẫn Độ Sáng (`sang:/toi:`) Giữa 5 Bảng Luật & 3 Bảng Độ Sáng (Đợt 29)",
        "",
        "- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_29_sang_toi_3_sach.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII).",
        "- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-29-sang-toi-3-sach.json`.",
        "- **Phạm vi toán tử:** chỉ kiểm các dòng có `sao` là chính tinh và điều kiện cùng cung (`noi == \"\"`) chứa `sang`, `toi`, `sangmot`, `toimot` (tính kết hợp `chi`, `co`, `hoi` trên 12 vị trí `Tử Vi`; loại trừ đúng 1 dòng không phải chính tinh là `toan_thu_q1 #60260`, `sao=thien_khoc`, `khi=toi:*`).",
        "",
        "## 1. Ma trận luật chết (`0/12` vị trí `Tử Vi`) khi ghép chéo 5 bảng luật × 3 bảng độ sáng",
        "",
        "| Bảng luật | Số dòng kiểm | `tan_bien` (mặc định) | `toan_thu` (Q2) | `trung_chau` |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    by_pair = {(x["file"], x["table"]): x for x in data["cross_matrix"]}
    for fn in FILES:
        n_chk = by_pair[(fn, "tan_bien")]["checked_rules"]
        c_tb = by_pair[(fn, "tan_bien")]["dead_count"]
        c_tt = by_pair[(fn, "toan_thu")]["dead_count"]
        c_tc = by_pair[(fn, "trung_chau")]["dead_count"]
        lines.append(f"| `{fn}` | {n_chk} | **{c_tb}** | **{c_tt}** | **{c_tc}** |")

    lines += [
        "",
        "## 2. Những sao không có ô `toi` (`0/12`) hoặc khuyết ô trên bảng độ sáng",
        "",
        "Cột `Số ô toi / 12` tính qua `mieu_vuong_ham.nhom_sang()` (tức có dùng bổ sung lời quyển 2 `loi_quyen_2.bu` cho 7 ô khuyết trên hình khắc Q2: ví dụ `Thiên Cơ @ Mùi` = `hãm` p. 90, `Thất Sát @ Tý/Mùi` = `vượng/miếu` p. 106), trong khi cột `Ô khuyết trên bản khắc` tính trực tiếp từ `muc_theo_sach()` (chỉ đọc hình khắc gốc).",
        "",
        "| Sao | Bảng độ sáng | Số ô `toi` / 12 | Ô khuyết trên bản khắc |",
        "| --- | --- | ---: | --- |",
    ]
    for st in data["table_anomalies"]:
        miss = ", ".join(st["missing_branches"]) if st["missing_branches"] else "—"
        lines.append(f"| {st['star']} | `{st['table']}` | {st['toi_count']}/12 | {miss} |")

    lines += [
        "",
        "## 3. Chi tiết các cặp mâu thuẫn `0/12` phát hiện được",
        "",
    ]
    for x in data["cross_matrix"]:
        if x["dead_count"] == 0:
            continue
        lines.append(f"### `{x['file']}` × `{x['table']}` ({x['dead_count']} luật `0/12`)")
        lines.append("")
        for d in x["dead_rules"]:
            lines.append(f"- **`#{d['id']}`** (tr. {d['trang']}, `{d['cung_or_loai']}` · `{d['sao']}` · `{d['khi']}`): {d['text']}")
        lines.append("")

    lines += [
        "## 4. Ý nghĩa học thuật & hệ quả kỹ thuật",
        "",
        "1. **Tân Biên và Trung Châu tự nhất quán trên tập đã kiểm:** `tan_bien_cung.json × tan_bien` = `0` luật chết (lưu ý `n = 1` dòng có điều kiện độ sáng); `trung_chau_q1.json × trung_chau` = `0` luật chết (`n = 99`).",
        "2. **Toàn Thư tự mâu thuẫn giữa Quyển 2 (hình độ sáng) và Quyển 3 (lời 12 cung):** `toan_thu_q3.json × toan_thu` sinh **`6` luật chết (`#10018`, `#10341`, `#10453`, `#10700`, `#10793`, `#10921`)**, chủ yếu do bảng độ sáng Q2 (kể cả phần bổ sung lời Q2) không có bất kỳ ô `toi` nào cho `Vũ Khúc` (`0/12`) và `Thất Sát` (`0/12`, 2 ô khuyết `Tý, Mùi` được lời Q2 tr. 106 xếp `vượng/miếu`).",
        "3. **Luật `#10341` (`co:thai_am toi:thien_co` tại Tài Bạch):** cặp `Cơ + Âm` chỉ đồng cung ở `Dần` và `Thân`. Tại `Thân`, `Thiên Cơ` không `toi` ở cả 3 sách (`tan_bien`: `vượng`, `toan_thu`: `đắc`, `trung_chau`: `bình`/`\"\"`); tại `Dần`, chỉ `tan_bien` xếp `hãm`, còn `toan_thu` (`đắc`) và `trung_chau` (`vượng`) đều `sang` → `#10341` chỉ sống với `tan_bien` và `0/12` ở cả hai bảng còn lại.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    states = _get_12_states()
    anomalies, cross = _scan_brightness(states)
    data = {
        "batch": "dot_29",
        "table_anomalies": anomalies,
        "cross_matrix": cross,
        "total_dead_pairs": sum(x["dead_count"] for x in cross),
        "missing_cells_toan_thu": sum(len(x["missing_branches"]) for x in anomalies if x["table"] == "toan_thu"),
    }
    out_dir = ROOT / "docs" / "nghien-cuu-tu-vi"
    out_dir.mkdir(parents=True, exist_ok=True)
    jp = out_dir / "so-lieu-dot-29-sang-toi-3-sach.json"
    mp = out_dir / "20-MAU-THUAN-DO-SANG-TOAN-THU-Q2-VS-Q3.md"
    jp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    mp.write_text(build_report(data), encoding="utf-8")
    print(f"WROTE {jp} ({jp.stat().st_size} B)")
    print(f"WROTE {mp} ({mp.stat().st_size} B)")
    print(f"TOTAL_DEAD_PAIRS={data['total_dead_pairs']} MISSING_TOAN_THU={data['missing_cells_toan_thu']}")


if __name__ == "__main__":
    main()
