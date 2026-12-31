"""Đo mỗi câu trong sổ đời sống khớp với bao nhiêu phần trăm lá, rồi ghi `engine/bat_tu/so_doi_song_ty_le.py`.

Chạy lại sau khi thêm, bớt hay sửa điều kiện của một câu:
    .venv/bin/python3 scripts/do_ty_le_so_doi_song.py

Mẫu: ngày giờ sinh phân bố đều trên toàn bộ lịch thật 1930-01-01..2020-12-31 (gồm đủ
ngày 29, 30, 31 và năm nhuận — khắc phục lỗi cũ bỏ sót 8,01% số ngày), hạt cố định,
mỗi giới `SO_LA` lá. Test `tests/test_bat_tu_so_doi_song.py` đo lại trên mẫu khác và đòi
số trong tệp không lệch xa.
"""
from __future__ import annotations

import pathlib
import random
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

SO_LA = 15000
HAT = 20261224
_NGAY_DAU = date(1930, 1, 1)
_NGAY_CUOI = date(2020, 12, 31)
_TONG_SO_NGAY = (_NGAY_CUOI - _NGAY_DAU).days + 1


def _lam_tron_ty_le(n: int, so_la: int) -> float:
    p = 100.0 * n / so_la
    return round(p, 2) if 0.0 < p < 1.0 else round(p, 1)


def do(so_la: int = SO_LA, hat: int = HAT, theo_ve: dict | None = None) -> dict[str, dict[str, float]]:
    from engine.bat_tu import cast_bat_tu
    from engine.bat_tu.so_doi_song import SO, BoiCanh

    rd = random.Random(hat)
    dem: dict[str, dict[str, int]] = {l.ma: {"nam": 0, "nữ": 0} for l in SO}
    for _ in range(so_la):
        d = _NGAY_DAU + timedelta(days=rd.randint(0, _TONG_SO_NGAY - 1))
        dt = datetime(d.year, d.month, d.day, rd.randint(0, 23), rd.randint(0, 59))
        for gioi in ("nam", "nữ"):
            b = BoiCanh(cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=gioi))
            for l in SO:
                if (not l.gioi or l.gioi == gioi) and l.xet(b):
                    dem[l.ma][gioi] += 1
                    if theo_ve is not None and l.ve:
                        o = theo_ve.setdefault(l.ma, {}).setdefault(gioi, {})
                        o[l.ve(b)] = o.get(l.ve(b), 0) + 1
    for theo_gioi in (theo_ve or {}).values():
        for o in theo_gioi.values():
            o.update({v: _lam_tron_ty_le(n, so_la) for v, n in sorted(o.items())})
    return {ma: {g: _lam_tron_ty_le(n, so_la) for g, n in d.items()} for ma, d in dem.items()}


def main() -> None:
    from engine.bat_tu.so_doi_song import SO

    theo_ve: dict = {}
    kq = do(theo_ve=theo_ve)
    dong = ['"""Tỉ lệ (%) lá số có điều kiện của từng câu trong sổ đời sống. TỆP DO MÁY GHI:',
            f"scripts/do_ty_le_so_doi_song.py, {SO_LA} lá mỗi giới, hạt {HAT}. Đừng sửa tay.", '"""', "",
            "TY_LE: dict[str, dict[str, float]] = {"]
    for l in SO:
        d = {g: v for g, v in kq[l.ma].items() if not l.gioi or l.gioi == g}
        dong.append(f"    {l.ma!r}: {d!r},")
    dong += ["}", "", "# Câu nhiều vế: tỉ lệ lá thuộc từng vế (trang ghi số này, không ghi số gộp của cả câu).",
             "TY_LE_VE: dict[str, dict[str, dict[str, float]]] = {"]
    dong += [f"    {l.ma!r}: {theo_ve[l.ma]!r}," for l in SO if l.ve]
    dong.append("}")
    pathlib.Path(__file__).resolve().parents[1].joinpath("engine/bat_tu/so_doi_song_ty_le.py").write_text(
        "\n".join(dong) + "\n", encoding="utf-8")
    for l in SO:
        print(f"{l.ma:32s} {l.muc:10s} {kq[l.ma]}")


if __name__ == "__main__":
    main()
