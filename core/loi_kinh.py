"""Lời quẻ, lời Tượng và 384 lời hào: chữ Hán, bản Ngô Tất Tố (có số trang) và bản dịch lời nay của trang.

Bảng: data/kinh_dich/loi_kinh.json (dựng bằng scripts/tach_loi_kinh.py) và data/kinh_dich/loi_nay.json."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
TEN_HAO = {1: "hào đầu (dưới cùng)", 2: "hào hai", 3: "hào ba", 4: "hào tư", 5: "hào năm", 6: "hào trên cùng"}


def tep_tinh(*phan: str) -> Path:
    """Tệp bảng đi kèm mã. Trên máy chủ `data/` là ổ gắn ngoài, che mất bản trong ảnh, nên lấy bản ở `embedded_data/` trước (Dockerfile)."""
    trong_anh = GOC.joinpath("embedded_data", *phan)
    return trong_anh if trong_anh.exists() else GOC.joinpath("data", *phan)


@lru_cache(maxsize=1)
def bang() -> dict[int, dict]:
    """{số quẻ: {ten, que, tuong, hao: {1..6}}}, mỗi mục {han, am, nghia, trang, nay}. Thiếu tệp thì báo lỗi, không trả rỗng."""
    que = json.loads(tep_tinh("kinh_dich", "loi_kinh.json").read_text(encoding="utf-8"))["que"]
    nay = json.loads(tep_tinh("kinh_dich", "loi_nay.json").read_text(encoding="utf-8"))["que"]
    ra = {}
    for r in que:
        n = nay[str(r["so"])]
        ra[r["so"]] = {"so": r["so"], "ten": r["ten"], "que": {**r["que"], "nay": n[0]}, "tuong": {**r["tuong"], "nay": n[1]},
                       "hao": {v: {**r["hao"][str(v)], "nay": n[v + 1]} for v in range(1, 7)}}
    return ra


@lru_cache(maxsize=1)
def _so_theo_quai() -> dict[tuple[str, str], int]:
    from core.hexagram import list_hexagrams
    return {(h.upper_trigram, h.lower_trigram): h.king_wen_index for h in list_hexagrams()}


def so_que(tren: str, duoi: str) -> int:
    doi = {"Kiền": "Càn", "Đoái": "Đoài"}
    return _so_theo_quai()[(doi.get(tren, tren), doi.get(duoi, duoi))]
