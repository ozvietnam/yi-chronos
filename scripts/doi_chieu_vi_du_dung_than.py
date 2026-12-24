"""So máy vượng nhược và máy chọn dụng thần của trang Tứ Trụ với 40 lá sách tự luận (tr. 397–431).

Chạy: PYTHONPATH=. .venv/bin/python3 scripts/doi_chieu_vi_du_dung_than.py
In ra từng lá và khối `KET_QUA` để chép vào `engine/bat_tu/vi_du_dung_than.py`. Bài kiểm
`tests/test_bat_tu_vi_du_chon_dung_than.py` chạy lại và buộc các con số trùng nhau.
"""
from __future__ import annotations

import json
import pathlib
import pprint
import re
import unicodedata
from datetime import date, datetime, timedelta

from core.chronos import gio_lap_la
from core.tiet_khi import can_chi_nam_thang
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.vi_du_dung_than import (KET_QUA_CHUONG_13, VI_DU_CHUONG_13, VI_DU_CHUONG_23, doi_chieu,
                                            doi_chieu_dieu_hau)

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def lap_la(bon_tru: str, gioi: str) -> dict:
    """Tìm một ngày giờ sinh (1800–2100) cho ra đúng bốn trụ sách in, rồi lập lá bằng chính máy của trang."""
    nam, thang, ngay, gio = [tuple(x.split()) for x in bon_tru.split("|")]
    tru_moc = cast_bat_tu(birth_datetime_local="2000-01-01T12:00")["tu_tru"]["pillars"]["day"]
    so = {(CAN[i % 10], CHI[i % 12]): i for i in range(60)}
    d = date(2000, 1, 1) + timedelta(days=(so[ngay] - so[(tru_moc["stem"], tru_moc["branch"])]) % 60)
    d -= timedelta(days=60 * ((d - date(1800, 1, 1)).days // 60))
    gio_dong_ho = (2 * CHI.index(gio[1])) % 24
    can_tim = (so[nam], so[thang])
    while d.year < 2100:
        luc = datetime(d.year, d.month, d.day, gio_dong_ho, 30)
        # Trụ năm, trụ tháng tính rẻ hơn lập trọn lá hàng trăm lần: không khớp thì khỏi lập.
        if can_chi_nam_thang(gio_lap_la(luc.isoformat(), "Asia/Ho_Chi_Minh")) != can_tim:
            d += timedelta(days=60)
            continue
        st = cast_bat_tu(birth_datetime_local=luc.isoformat(timespec="minutes"), gender=gioi)
        p = st["tu_tru"]["pillars"]
        if all((p[k]["stem"], p[k]["branch"]) == v for k, v in zip(("year", "month", "day", "hour"), (nam, thang, ngay, gio))):
            return st
        d += timedelta(days=60)
    raise AssertionError(f"không tìm được ngày sinh cho bốn trụ {bon_tru}")


SACH = pathlib.Path("/Users/ozvietnamdesktop/Desktop/yi/data/yi_publishing/doc_gg/"
                    "du-doan-theo-tu-tru-thieu-vi-hoa/trang.jsonl")
# Câu sách mà lời trang dẫn hoặc dựa vào, kèm trang.
CAU_DAN = (
    ("lấy chính ấn trên trụ năm làm dụng thần, mộc là hỉ thần, kim là kị thần", 424),
    ("tương đối cân bằng", 427),
    ("vẫn được xem là cường vượng", 404),
    ("địa chi có tam hội cục, tam hợp cục hóa thuỷ, hoặc thuỷ rất nhiều", 373),
)


def kiem_cau_dan() -> None:
    """So các câu dẫn với chữ của trang sách (chỉ chạy được trên máy có bản chữ của sách)."""
    trang = {}
    for dong in SACH.open(encoding="utf-8"):
        o = json.loads(dong)
        trang[o["trang_pdf"]] = re.sub(r"\s+", " ", unicodedata.normalize("NFC", o["chu"])).lower()
    for cau, tr in CAU_DAN:
        assert cau in trang[tr], (cau, tr)
    print(f"Đã so {len(CAU_DAN)} câu dẫn với chữ của trang sách: khớp cả.")


def main() -> None:
    kiem_cau_dan()
    r = doi_chieu(lap_la)
    for x in r["tung_la"]:
        vn = "" if x["trung_vuong_nhuoc"] is None else ("trùng" if x["trung_vuong_nhuoc"] else "LỆCH")
        print(f"VD {x['so']:2d} tr.{x['trang']} {x['bon_tru']:38s} {x['vung']:8s} {x['ty_le']:5.1f}% "
              f"sách {str(x['sach_goi']):6s} máy {x['may_goi']:5s} {vn:5s} | sách dụng {'/'.join(x['sach_dung']):9s} "
              f"máy dụng {x['may_dung']} hỉ {x['may_hy']} kỵ {x['may_ky']}"
              f"{'  NGƯỢC' if x['nguoc'] else ''}{' (cả hai cách đọc)' if x['nguoc_ca_hai_cach_doc'] else ''}")
    print("\nKET_QUA = ", end="")
    pprint.pprint(r["tong"], width=110, sort_dicts=False)
    t = doi_chieu(lap_la, VI_DU_CHUONG_23)["tong"]
    print("\nKET_QUA_DIEU_HAU = ", end="")
    pprint.pprint(doi_chieu_dieu_hau(lap_la), sort_dicts=False)
    t13 = doi_chieu(lap_la, VI_DU_CHUONG_13)["tong"]
    print("\nKET_QUA_CHUONG_13 = ", end="")
    pprint.pprint({k: t13[k] for k in KET_QUA_CHUONG_13}, sort_dicts=False)
    print("\nKET_QUA_CHUONG_23 = ", end="")
    pprint.pprint({k: t[k] for k in ("so_la", "trung_vuong_nhuoc", "trung_dung", "trung_dung_hoac_hy",
                                     "trung_ca_hai_cach_doc", "nguoc")}, sort_dicts=False)


if __name__ == "__main__":
    main()
