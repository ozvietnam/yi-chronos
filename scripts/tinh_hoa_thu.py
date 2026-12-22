"""Thử trang tinh hoa (2026-12-20): soạn trang cho các cặp sao × cung của MỘT lá số, in báo cáo trước/sau.

    .venv/bin/python3 scripts/tinh_hoa_thu.py --sinh 1990-01-01T08:00 --gioi nam
    .venv/bin/python3 scripts/tinh_hoa_thu.py --sinh ... --chi thien_tuong:menh --lam-lai

- Trang là trang CHUNG theo sao × cung → lưu `data/tinh_hoa/trang/<sao>__<cung>.json`, lần sau dùng lại.
- Báo cáo có lá số người thật → `data/tinh_hoa/bao_cao_*.md|.html` (thư mục đã gitignore; KHÔNG commit).
- Soạn bằng mô hình miễn phí / rẻ (`engine/tinh_hoa/soan.py`), không gọi Claude.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.tinh_hoa.dieu_kien import CHINH_TINH, DAT, IDX_TO_CHI, KHONG_DAT, TUY_VAN, danh_gia_trang  # noqa: E402
from engine.tinh_hoa.rieng import y_khop_the, y_rieng_la  # noqa: E402
from engine.tinh_hoa.kiem import CHAN, bi_chan  # noqa: E402
from engine.tinh_hoa.nguyen_lieu import lay_nguyen_lieu  # noqa: E402
from engine.tinh_hoa.soan import CHUOI_MAC_DINH, soan_trang  # noqa: E402
from engine.tinh_hoa.trinh_bay import ve_hien_nay, ve_trang  # noqa: E402

THU_MUC = ROOT / "data" / "tinh_hoa"


def doc_la_so(sinh: str, gioi: str, tz: str) -> dict:
    from api.tu_vi_3layer import BirthInput, render_from_birth
    return asyncio.run(render_from_birth(BirthInput(birth_datetime_local=sinh, timezone=tz, gender=gioi)))


def la_cho_may(r: dict) -> dict:
    """Lá số dạng máy kiểm điều kiện cần: vị trí từng sao, mức sáng tối, giới."""
    inp = r["la_so_input"]
    vi_tri: dict[str, int] = {}
    for bang in ("chinh_tinh_per_palace", "phu_tinh_per_palace"):
        for khoa, ds in (inp.get(bang) or {}).items():
            if khoa in IDX_TO_CHI:
                for s in ds:
                    vi_tri.setdefault(s, IDX_TO_CHI.index(khoa))
    muc = {s: v.get("level") for s, v in (r.get("star_levels") or {}).items() if v.get("level")}
    g = str(inp.get("gender") or "").lower()
    gioi = "F" if g in ("f", "nu", "nữ", "female") else ("M" if g in ("m", "nam", "male") else None)
    return {"vi_tri": vi_tri, "muc": muc, "gioi": gioi}


def cac_cap(r: dict) -> list[tuple[str, str, str]]:
    """(sao, cung chức năng, chi) cho mỗi chính tinh trên lá."""
    inp = r["la_so_input"]
    chi_ve_cung = {c: f for f, c in (inp.get("fn_to_chi") or {}).items()}
    out = []
    for chi, ds in (inp.get("chinh_tinh_per_palace") or {}).items():
        if chi in IDX_TO_CHI and chi in chi_ve_cung:
            out += [(s, chi_ve_cung[chi], chi) for s in ds if s in CHINH_TINH]
    thu_tu = ["menh", "phu_mau", "phuc_duc", "dien_trach", "quan_loc", "no_boc", "thien_di",
              "tat_ach", "tai_bach", "tu_tuc", "phu_the", "huynh_de"]
    return sorted(out, key=lambda x: (thu_tu.index(x[1]) if x[1] in thu_tu else 99, x[0]))


def lam_mot(sao: str, cung: str, lam_lai: bool, chuoi: list[str]) -> tuple[dict, list[dict], float]:
    tep = THU_MUC / "trang" / f"{sao}__{cung}.json"
    nl = lay_nguyen_lieu(sao, cung)
    if tep.exists() and not lam_lai:
        return json.loads(tep.read_text()), nl, 0.0
    t = time.time()
    trang = soan_trang(sao, cung, nl, chuoi=chuoi)
    tep.write_text(json.dumps(trang, ensure_ascii=False, indent=1))
    return trang, nl, time.time() - t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sinh", required=True, help="giờ sinh địa phương, vd 1990-01-01T08:00")
    ap.add_argument("--gioi", default="nam", help="nam | nu")
    ap.add_argument("--tz", default="Asia/Ho_Chi_Minh")
    ap.add_argument("--chi", default="", help="chỉ làm các cặp này, vd thien_tuong:menh,tu_vi:phu_the")
    ap.add_argument("--lam-lai", action="store_true", help="soạn lại kể cả khi đã có trang")
    ap.add_argument("--chuoi", default=",".join(CHUOI_MAC_DINH), help="chuỗi mô hình, cách nhau dấu phẩy")
    ap.add_argument("--song-song", type=int, default=3)
    ap.add_argument("--ten", default="bao_cao_truoc_sau")
    a = ap.parse_args()

    (THU_MUC / "trang").mkdir(parents=True, exist_ok=True)
    r = doc_la_so(a.sinh, a.gioi, a.tz)
    la = la_cho_may(r)
    cap = cac_cap(r)
    if a.chi:
        muon = {tuple(x.split(":")) for x in a.chi.split(",") if ":" in x}
        cap = [c for c in cap if (c[0], c[1]) in muon]
    chuoi = [x.strip() for x in a.chuoi.split(",") if x.strip()]
    print(f"{len(cap)} trang · chuỗi {chuoi}", flush=True)

    ket: dict[tuple[str, str], tuple] = {}
    with ThreadPoolExecutor(max_workers=max(1, a.song_song)) as ex:
        tuong_lai = {ex.submit(lam_mot, s, c, a.lam_lai, chuoi): (s, c) for s, c, _ in cap}
        for f in tuong_lai:
            s, c = tuong_lai[f]
            try:
                ket[(s, c)] = f.result()
                trang, _, giay = ket[(s, c)]
                chan = sum(x["muc_do"] == CHAN for x in trang.get("kiem_may") or [])
                print(f"  {s} × {c}: {trang.get('nguon_model')} {giay:.0f}s, máy chặn {chan}", flush=True)
            except Exception as e:  # noqa: BLE001 — một trang hỏng không chặn cả báo cáo
                print(f"  {s} × {c}: HỎNG {str(e)[:200]}", flush=True)

    per_palace = (r.get("lop_3_sach_co") or {}).get("per_palace") or {}
    dau = ["# Trang tinh hoa — bản thử, so trước / sau", "",
           "Mỗi cặp sao × cung: **Trước** = phần dẫn chứng sách người đọc đang thấy hôm nay; "
           "**Sau** = trang tinh hoa máy soạn từ đúng các ý đó, máy kiểm, điều kiện đối chiếu lá số.", "",
           "> Tử Vi MƯỢN khung chẩn-nhân-dứt-đạo của nhà Phật để soi tâm — KHÔNG phải giáo lý Phật giáo "
           "chính thống; lá số không thay tu học hay y tế.", ""]
    tong = {"trang": 0, "bi_chan": 0, "dk": 0, "dk_dat": 0, "dk_khong": 0, "dk_van": 0, "rieng": 0, "rieng_giu": 0, "y_dung": 0, "y_nl": 0}
    than = []
    for s, c, chi in cap:
        if (s, c) not in ket:
            than += [f"## {s} × {c}", "", "*(soạn hỏng — xem nhật ký)*", ""]
            continue
        trang, nl, _ = ket[(s, c)]
        kq = danh_gia_trang(trang, la, nl)
        da_dan = {m for dk in trang.get("dieu_kien") or [] for m in dk.get("atom_ids") or []}
        rieng = y_rieng_la(nl, s, la, da_dan, cung=c)
        tong["rieng"] += len(rieng[0])
        tong["rieng_giu"] += len(rieng[1])
        tong["trang"] += 1
        tong["bi_chan"] += bi_chan(trang.get("kiem_may") or [])
        tong["dk"] += len(kq)
        tong["dk_dat"] += kq.count(DAT)
        tong["dk_khong"] += kq.count(KHONG_DAT)
        tong["dk_van"] += kq.count(TUY_VAN)
        tong["y_nl"] += len(nl)
        tong["y_dung"] += len({m for o in (trang.get("cac_phai") or []) + (trang.get("dieu_kien") or [])
                               + [trang.get("mot_cau") or {}, trang.get("van_hanh") or {}]
                               for m in (o or {}).get("atom_ids") or []})
        cv = ((per_palace.get(chi) or per_palace.get(c) or {}).get("cross_views") or {}).get(s) or {}
        than += ["---", "", f"## {s} × {c} (chi {chi}, mức {la['muc'].get(s, '?')})", "",
                 "#### Trước", "", ve_hien_nay(cv) if cv else "*(hôm nay không có dẫn chứng)*", "",
                 "#### Sau", "", ve_trang(trang, nl, kq, rieng, y_khop_the(nl, s, la))]
        xem = [x for x in trang.get("kiem_may") or [] if x["muc_do"] != CHAN]
        if xem:
            than += ["<details><summary>Máy kiểm — cần người duyệt xem</summary>", ""] + \
                    [f"- {x['o']}: {x['loi']}" for x in xem] + ["", "</details>", ""]
    tom = [f"**Tổng:** {tong['trang']} trang · {tong['bi_chan']} trang máy chặn · dùng {tong['y_dung']}/"
           f"{tong['y_nl']} ý nguyên liệu · {tong['dk']} điều kiện, lá này có {tong['dk_dat']}, "
           f"không có {tong['dk_khong']}, tùy năm/vận {tong['dk_van']}, "
           f"chưa kiểm được {tong['dk'] - tong['dk_dat'] - tong['dk_khong'] - tong['dk_van']}. "
           f"Mục \"Riêng lá này\": {tong['rieng']} câu khớp lá, {tong['rieng_giu']} câu để người duyệt.", ""]
    md = THU_MUC / f"{a.ten}.md"
    md.write_text("\n".join(dau + tom + than))
    print("báo cáo:", md, flush=True)
    if shutil.which("pandoc"):
        html = md.with_suffix(".html")
        subprocess.run(["pandoc", str(md), "-s", "-o", str(html), "--metadata", "title=Trang tinh hoa — thử",
                        "-c", "https://cdn.jsdelivr.net/npm/water.css@2/out/light.css"], check=False)
        print("html:", html, flush=True)


if __name__ == "__main__":
    main()
