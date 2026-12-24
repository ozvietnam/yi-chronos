"""So máy của trang Tứ Trụ với các lá luận trọn trong «Trích Thiên Tủy».

Chạy: PYTHONPATH=. .venv/bin/python3 scripts/doi_chieu_trich_thien_tuy.py
In khối `KET_QUA` để chép vào `engine/bat_tu/vi_du_trich_thien_tuy.py`.
"""
from __future__ import annotations

import pprint
from datetime import date, datetime, timedelta
from functools import lru_cache

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.constants import EARTHLY_BRANCHES as CHI
from engine.bat_tu.constants import HEAVENLY_STEMS as CAN

SO = {(CAN[i % 10], CHI[i % 12]): i for i in range(60)}


@lru_cache(maxsize=None)
def lap_la(bon_tru: str) -> dict:
    """Tìm một ngày giờ sinh (1600–2100) cho ra đúng bốn trụ sách in, rồi lập lá bằng chính máy của trang."""
    nam, thang, ngay, gio = [tuple(x.split()) for x in bon_tru.split("|")]
    moc = cast_bat_tu(birth_datetime_local="2000-01-01T12:00")["tu_tru"]["pillars"]["day"]
    lech = SO[ngay] - SO[(moc["stem"], moc["branch"])]
    for y in range(2100, 1599, -1):
        if (y - 4) % 60 != SO[nam]:
            continue
        dau = date(y, 2, 1) + timedelta(days=int((CHI.index(thang[1]) - 2) % 12 * 30.44))
        for k in range(42):
            d = dau + timedelta(days=k)
            if ((d - date(2000, 1, 1)).days - lech) % 60:
                continue
            st = cast_bat_tu(birth_datetime_local=datetime(d.year, d.month, d.day, 2 * CHI.index(gio[1]) % 24, 30)
                             .isoformat(timespec="minutes"), gender="nam")
            p = st["tu_tru"]["pillars"]
            if [(p[q]["stem"], p[q]["branch"]) for q in ("year", "month", "day", "hour")] == [nam, thang, ngay, gio]:
                return st
    raise AssertionError(f"không tìm được ngày sinh cho bốn trụ {bon_tru}")


if __name__ == "__main__":
    from engine.bat_tu.vi_du_trich_thien_tuy import doi_chieu
    print("KET_QUA = ", end="")
    pprint.pprint(doi_chieu(lap_la), sort_dicts=False)
