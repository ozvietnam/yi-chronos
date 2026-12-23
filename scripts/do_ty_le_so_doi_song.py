"""Đo mỗi câu trong sổ đời sống khớp với bao nhiêu phần trăm lá, rồi ghi `engine/bat_tu/so_doi_song_ty_le.py`.

Chạy lại sau khi thêm, bớt hay sửa điều kiện của một câu:
    .venv/bin/python3 scripts/do_ty_le_so_doi_song.py

Mẫu: ngày giờ sinh ngẫu nhiên 1930–2020, hạt cố định, mỗi giới `SO_LA` lá. Test
`tests/test_bat_tu_so_doi_song.py` đo lại trên mẫu khác và đòi số trong tệp không lệch xa.
"""
from __future__ import annotations

import pathlib
import random
import sys
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

SO_LA = 3000
HAT = 20261224


def do(so_la: int = SO_LA, hat: int = HAT) -> dict[str, dict[str, float]]:
    from engine.bat_tu import cast_bat_tu
    from engine.bat_tu.so_doi_song import SO, BoiCanh

    rd = random.Random(hat)
    dem: dict[str, dict[str, int]] = {l.ma: {"nam": 0, "nữ": 0} for l in SO}
    for _ in range(so_la):
        dt = datetime(rd.randint(1930, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        for gioi in ("nam", "nữ"):
            b = BoiCanh(cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=gioi))
            for l in SO:
                if (not l.gioi or l.gioi == gioi) and l.xet(b):
                    dem[l.ma][gioi] += 1
    return {ma: {g: round(100.0 * n / so_la, 1) for g, n in d.items()} for ma, d in dem.items()}


def main() -> None:
    from engine.bat_tu.so_doi_song import SO

    kq = do()
    dong = ['"""Tỉ lệ (%) lá số có điều kiện của từng câu trong sổ đời sống. TỆP DO MÁY GHI:',
            f"scripts/do_ty_le_so_doi_song.py, {SO_LA} lá mỗi giới, hạt {HAT}. Đừng sửa tay.", '"""', "",
            "TY_LE: dict[str, dict[str, float]] = {"]
    for l in SO:
        d = {g: v for g, v in kq[l.ma].items() if not l.gioi or l.gioi == g}
        dong.append(f"    {l.ma!r}: {d!r},")
    dong.append("}")
    pathlib.Path(__file__).resolve().parents[1].joinpath("engine/bat_tu/so_doi_song_ty_le.py").write_text(
        "\n".join(dong) + "\n", encoding="utf-8")
    for l in SO:
        print(f"{l.ma:32s} {l.muc:10s} {kq[l.ma]}")


if __name__ == "__main__":
    main()
