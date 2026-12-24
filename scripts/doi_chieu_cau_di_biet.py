"""So từng câu trích của `engine/bat_tu/di_biet_sach.py` với chữ của trang sách.

Chạy: PYTHONPATH=. .venv/bin/python3 scripts/doi_chieu_cau_di_biet.py [thư mục doc_gg]
Chữ các trang nằm ngoài kho mã (thư viện đã đọc, ADR-0011) nên việc này là kịch bản, không phải bài kiểm của cổng.
Có câu không tìm thấy ở trang đã ghi thì thoát mã 1.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from engine.bat_tu.di_biet_sach import SACH_CHUAN, SACH_KHAC, SACH_TTT, SACH_TTT_CHU, moi_cau_trich

TEP = {
    SACH_CHUAN: ("du-doan-theo-tu-tru-thieu-vi-hoa", "trang_in"),
    SACH_KHAC: ("du-bao-theo-tu-binh", "trang_pdf"),
    SACH_TTT: ("trich-thien-tuy-binh-chu-full-nham-thiet-tieu", "trang_pdf"),
    SACH_TTT_CHU: ("trich-thien-tuy-binh-chu-full-nham-thiet-tieu", "trang_pdf"),
}


def _chuan(chu: str) -> str:
    return " ".join(re.findall(r"\w+", chu.lower()))


def main() -> int:
    goc = Path(sys.argv[1] if len(sys.argv) > 1 else "data/yi_publishing/doc_gg")
    trang: dict[tuple[str, int], str] = {}
    for ten, khoa in set(TEP.values()):
        for dong in (goc / ten / "trang.jsonl").open(encoding="utf-8"):
            d = json.loads(dong)
            # Có trang máy không đọc ra số in; ở sách làm chuẩn số in trùng số trang của tệp.
            trang.setdefault((ten, d.get(khoa) or d["trang_pdf"]), _chuan(d["chu"]))
    hong = 0
    cac_cau = moi_cau_trich()
    for sach, cau, so in cac_cau:
        if _chuan(cau) not in trang.get((TEP[sach][0], so), ""):
            hong += 1
            print(f"KHÔNG THẤY  {sach} tr. {so}: {cau}")
    print(f"{len(cac_cau) - hong}/{len(cac_cau)} câu có ở đúng trang đã ghi")
    return 1 if hong or not cac_cau else 0


if __name__ == "__main__":
    raise SystemExit(main())
