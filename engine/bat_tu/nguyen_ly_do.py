"""Phép đo cho phần nguyên lý gốc của trang Tứ Trụ (ADR-0042).

Bộ đo: `van_trich_thien_tuy.json`, 386 lời bình của Nhậm Thiết Tiều nói một vận cụ thể tốt hay xấu cho một lá cụ thể.
Máy trích từ bản chữ Hán, sau đó đọc tay từng câu (sửa chiều 7 câu, bỏ 5 câu nói nước đôi). Lá in sai phép can chi bị loại.

Câu hỏi của phép đo: hành nào giúp lá, hành nào hại lá, và lẽ ấy có đổi theo độ vượng không. Đây là lời của MỘT nhà,
viết ra khi đã biết đời người ta; nó cho biết nhà ấy đọc theo lẽ nào, không chứng minh lá số đúng với đời người.

Trang không đọc tệp JSON này; chỉ kịch bản `scripts/do_nguyen_ly_tu_tru.py` và bài kiểm đọc.
"""
from __future__ import annotations

import json
import random
from functools import lru_cache
from pathlib import Path

from .constants import STEM_ELEMENT
from .do_vuong import CAC_TRU, TANG_CAN_DO, tinh_do_vuong

HANH = ("mộc", "hỏa", "thổ", "kim", "thủy")
VAI = ("ti_kiep", "thuc_thuong", "tai", "quan_sat", "an")       # theo vòng sinh, tính từ nhật chủ
KHOANG = ((0, 20), (20, 40), (40, 60), (60, 80), (80, 101))      # phần trăm phe mình


def vai_cua(hanh: str, nhat_chu: str) -> str:
    return VAI[(HANH.index(hanh) - HANH.index(nhat_chu)) % 5]


@lru_cache(maxsize=1)
def doc_bo_do() -> list[list]:
    return json.loads((Path(__file__).parent / "van_trich_thien_tuy.json").read_text(encoding="utf-8"))["dong"]


@lru_cache(maxsize=None)
def _la(bon_tru: str) -> tuple[float, str]:
    """(phần trăm phe mình, hành nhật chủ) theo phép tính điểm của trang."""
    tru = {k: dict(zip(("stem", "branch"), t.split())) for k, t in zip(CAC_TRU, bon_tru.split(" | "))}
    return tinh_do_vuong(tru)["ty_le_phe_minh"], STEM_ELEMENT[tru["day"]["stem"]]


def _hanh_cua_van(moc: list[str]) -> dict[str, float]:
    """Tỉ trọng năm hành của một mốc vận: can tính 1, chi tính 1,5 chia theo can tàng (chi đứng riêng thì tính 1)."""
    w = dict.fromkeys(HANH, 0.0)
    for m in moc:
        chu = m.split()
        for c in chu:
            if c in STEM_ELEMENT:
                w[STEM_ELEMENT[c]] += 1
                continue
            tang = TANG_CAN_DO[c]
            tong = sum(d for _, d in tang)
            for can, d in tang:
                w[STEM_ELEMENT[can]] += (1.5 if len(chu) == 2 else 1.0) * d / tong
    tong = sum(w.values())
    return {h: v / tong for h, v in w.items()}


def _quan_sat() -> list[tuple[str, float, dict[str, float], int]]:
    """(lá, phần trăm phe mình, tỉ trọng theo vai, tốt = 1)."""
    ra = []
    for tru, moc, tot, _ in doc_bo_do():
        phe, nc = _la(tru)
        ra.append((tru, phe, {vai_cua(h, nc): v for h, v in _hanh_cua_van(moc).items()}, tot))
    return ra


def _phe(vai: dict[str, float]) -> str | None:
    minh = vai["ti_kiep"] + vai["an"]
    return "minh" if minh > 0.6 else "kia" if minh < 0.4 else None


def _hieu(ds, trong) -> float:
    """Tỉ lệ vận phe mình tốt trừ tỉ lệ vận phe kia tốt, trong khoảng `trong`."""
    dem = {"minh": [0, 0], "kia": [0, 0]}
    for _t, phe, vai, tot in ds:
        p = _phe(vai)
        if p and trong(phe):
            dem[p][0] += tot
            dem[p][1] += 1
    if not dem["minh"][1] or not dem["kia"][1]:
        return 0.0
    return dem["minh"][0] / dem["minh"][1] - dem["kia"][0] / dem["kia"][1]


def do(so_lan_xao: int = 2000) -> dict:
    ds = _quan_sat()
    kq: dict = {"so_loi_binh": len(ds), "so_la": len({d[0] for d in ds}), "so_tot": sum(d[3] for d in ds)}
    kq["theo_vai"] = {}
    kq["theo_phe"] = {}
    for a, b in KHOANG:
        trong = [d for d in ds if a <= d[1] < b]
        khoa = f"{a}-{min(b, 100)}"
        kq["theo_vai"][khoa] = {v: [sum(d[3] for d in trong if d[2][v] > 0.5), sum(d[2][v] > 0.5 for d in trong)]
                                for v in VAI}
        kq["theo_phe"][khoa] = {p: [sum(d[3] for d in trong if _phe(d[2]) == p), sum(_phe(d[2]) == p for d in trong)]
                                for p in ("minh", "kia")}
    # Một mình lẽ «mạnh thì ghìm, yếu thì đỡ» (mốc 50%) đoán đúng chiều bao nhiêu.
    dung = sum((((50 - d[1]) * (d[2]["ti_kiep"] + d[2]["an"] - 0.5)) > 0) == bool(d[3]) for d in ds)
    kq["chi_can_bang"] = [dung, len(ds)]

    # Chỗ đảo chiều ở lá quá vượng: xáo độ vượng giữa các lá rồi xem ngẫu nhiên ra được mức ấy mấy lần.
    # Dò cả sáu mốc và lấy mức lớn nhất, để việc chọn mốc 80% sau khi đã xem số cũng bị tính vào.
    def lon_nhat(d):
        return max(_hieu(d, lambda x, m=m: x >= m) - _hieu(d, lambda x, m=m: 50 <= x < m)
                   for m in (60, 65, 70, 75, 80, 85))
    that = lon_nhat(ds)
    la = sorted({d[0] for d in ds})
    phe = [_la(t)[0] for t in la]
    rd, vuot = random.Random(1), 0
    for _ in range(so_lan_xao):
        rd.shuffle(phe)
        gan = dict(zip(la, phe))
        vuot += lon_nhat([(t, gan[t], v, x) for t, _p, v, x in ds]) >= that
    kq["dao_chieu"] = {"so_lan_xao": so_lan_xao, "ngau_nhien_vuot": vuot}
    return kq
