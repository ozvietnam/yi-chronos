"""Xuất dữ liệu thật của máy Tứ Trụ cho một lá mẫu, để test giao diện dựng trang bằng đúng khuôn dữ liệu ấy.

    .venv/bin/python3 scripts/xuat_mau_giao_dien_bat_tu.py

Ghi `client/webapp/src/components/__fixtures__/batTuMau.json`. Test `tests/test_bat_tu_so_doi_song.py` đòi tệp
này khớp với kết quả máy đang cho; đổi khuôn dữ liệu của mục nào thì chạy lại lệnh trên trong cùng commit.
"""
from __future__ import annotations

import json
import pathlib
import sys

GOC = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))

NGAY_SINH, GIOI, NAM_XET, TUOI = "1990-03-15T08:20", "nữ", 2026, 36
TEP = GOC / "client" / "webapp" / "src" / "components" / "__fixtures__" / "batTuMau.json"


def dung() -> dict:
    from engine.bat_tu import (analyze_hon_nhan, analyze_luc_than, analyze_luu_nien, analyze_su_nghiep,
                               analyze_suc_khoe, analyze_tai_van, cast_bat_tu)

    # Lá số có ghi tuổi đang đi tính theo "bây giờ": ghim mốc để tệp mẫu không đổi theo ngày chạy.
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from engine.bat_tu import dai_van

    that = dai_van._bay_gio
    dai_van._bay_gio = lambda: datetime(2026, 12, 24, 12, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    from engine.bat_tu.luan_giai import compose_luan_giai

    try:
        st = cast_bat_tu(birth_datetime_local=NGAY_SINH, gender=GIOI)
        bai_luan = compose_luan_giai(st)
    finally:
        dai_van._bay_gio = that
    from engine.ha_lac import cast_ha_lac, compose_ha_lac_luan_giai, tuoi_ha_lac

    hl = cast_ha_lac(birth_datetime_local=NGAY_SINH, gender=GIOI)
    return {
        "ngay_sinh": NGAY_SINH, "gioi": GIOI,
        "ha_lac_state": hl,
        "ha_lac_luan": compose_ha_lac_luan_giai(hl, current_age=tuoi_ha_lac(hl, "2026-12-24T12:00")),
        "bat_tu_state": st,
        "luan_giai": bai_luan,
        "luu_nien": analyze_luu_nien(st, target_year=NAM_XET, current_age=TUOI),
        "hon_nhan": analyze_hon_nhan(st),
        "su_nghiep": analyze_su_nghiep(st),
        "tai_van": analyze_tai_van(st),
        "suc_khoe": analyze_suc_khoe(st),
        "luc_than": analyze_luc_than(st),
    }


def chuoi() -> str:
    return json.dumps(dung(), ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    TEP.parent.mkdir(parents=True, exist_ok=True)
    TEP.write_text(chuoi(), encoding="utf-8")
    print(TEP, TEP.stat().st_size, "byte")
