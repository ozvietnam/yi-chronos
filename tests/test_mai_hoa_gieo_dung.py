"""Gieo quẻ theo năm tháng ngày giờ: đúng quẻ ví dụ của sách, đúng lịch, và ai được đọc sổ quẻ (ADR-0043).

Mốc so là «Đồ giải Mai Hoa Dịch Số» (bản chữ Hán), không so máy với chính nó:
- tr. 85: "年、月、日都要以农历为准" (năm, tháng, ngày đều theo âm lịch), kèm một ví dụ làm trọn;
- tr. 194–195 quẻ xem hoa mai, tr. 197 quẻ hoa mẫu đơn;
- tr. 157 ví dụ ghi cả hai lịch: 6/6/2008, 17 giờ = năm Mậu Tý, tháng 5, ngày 3, giờ Dậu;
- tr. 283: "乾坤无互,互其变卦" (Càn, Khôn không có quẻ hỗ, lấy hỗ của quẻ biến).
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from core.chronos import calculate_chronos_state
from core.yi64.derivations.derived_hexagrams import compute_all_derived, compute_nuclear
from core.yi64.derivations.mai_hoa_nntt import derive_inputs_from_chronos
from engine.yi_wiki.cast import (
    CHI_NUMBER, QUE_TO_LINES, Hexagram, _build_bien_quai, cast_by_time, gieo_luc, ho_quai_cua,
)


@pytest.mark.parametrize("vao, chinh, hao, ho, bien", [
    (("Thìn", 12, 17, "Thân"), "Đoài / Ly", 1, "Càn / Tốn", "Đoài / Cấn"),      # xem hoa mai: Cách, hỗ Cấu, biến Hàm
    (("Tỵ", 3, 16, "Mão"), "Càn / Tốn", 5, "Càn / Càn", "Ly / Tốn"),            # hoa mẫu đơn: Cấu, hỗ Càn, biến Đỉnh
    (("Tỵ", 10, 12, "Thìn"), "Chấn / Càn", 3, "Đoài / Càn", "Chấn / Đoài"),     # tr. 85: Chấn trên, Càn dưới, hào 3
])
def test_que_vi_du_cua_sach(vao, chinh, hao, ho, bien):
    r = cast_by_time(*vao)
    assert (r.chinh_quai.name, r.moving_line, r.ho_quai.name, r.bien_quai.name) == (chinh, hao, ho, bien)


@pytest.mark.parametrize("luc, am", [
    ("2008-06-06T17:00", ("Tý", 5, 3, "Dậu")),       # tr. 157, sách ghi cả hai lịch
    ("2026-12-24T09:00", ("Ngọ", 11, 16, "Tỵ")),
    ("2027-02-05T09:00", ("Ngọ", 12, 29, "Tỵ")),     # đã qua Lập Xuân mà chưa Tết: vẫn là năm Ngọ
    ("2027-02-06T09:00", ("Mùi", 1, 1, "Tỵ")),       # mùng Một Tết Đinh Mùi
    ("2025-07-30T09:00", ("Tỵ", 6, 6, "Tỵ")),        # tháng 6 nhuận
    ("2027-02-05T23:30", ("Mùi", 1, 1, "Tý")),       # từ 23 giờ là giờ Tý của ngày sau
])
def test_gio_dong_ho_doi_sang_am_lich(luc, am):
    r = gieo_luc(luc)
    assert tuple(r.inputs[k] for k in ("year_chi", "month", "day", "hour_chi")) == am
    assert r.chinh_quai.name == cast_by_time(*am).chinh_quai.name


def test_trang_dau_va_trang_mai_hoa_ra_cung_mot_que():
    """Hai máy đổi lịch riêng; hai năm liền, mỗi năm giờ một lần, phải ra cùng con số."""
    chi, t = list(CHI_NUMBER), datetime(2026, 1, 1, 0, 30)
    while t < datetime(2028, 1, 1):
        n = derive_inputs_from_chronos(calculate_chronos_state(t.isoformat(), "Asia/Ho_Chi_Minh"))
        r = gieo_luc(t.strftime("%Y-%m-%dT%H:%M")).inputs
        assert (chi[n.year_branch_idx - 1], n.lunar_month, n.lunar_day, chi[n.hour_branch_idx - 1]) == \
            (r["year_chi"], r["month"], r["day"], r["hour_chi"]), t
        t += timedelta(hours=5)


def test_khong_noi_nao_lay_tru_nam_de_gieo():
    """Trụ năm đổi ở Lập Xuân; quẻ theo năm tháng ngày giờ thì năm đổi ở Tết. Từng có năm nơi tính năm kiểu."""
    goc = Path(__file__).resolve().parent.parent
    for tep in [*(goc / "core/yi64").rglob("*.py"), *(goc / "engine/yi_wiki").glob("*.py")]:
        ma = re.sub(r"#.*", "", tep.read_text(encoding="utf-8"))
        assert not re.search(r"_branch_idx_from_pillar\(\s*state\.ganzhi\.year|= *\w+\.getYearGZ\(\)", ma), tep


def test_can_khon_lay_ho_cua_que_bien():
    def ho(que, hao):
        q = Hexagram(que, que, 0, 0)
        return ho_quai_cua(q, _build_bien_quai(q, hao))
    assert [ho("Càn", h)[0].name for h in range(1, 7)] == \
        ["Càn / Càn", "Càn / Tốn", "Tốn / Ly", "Ly / Đoài", "Đoài / Càn", "Càn / Càn"]
    assert [ho("Khôn", h)[0].name for h in (1, 6)] == ["Khôn / Khôn"] * 2      # hào ngoài động thì hỗ không đổi
    assert compute_all_derived("111111", (3,))["ho"].binary_code == compute_nuclear("111011")    # trang đầu cũng vậy
    # Chỉ Càn và Khôn phải mượn, 62 quẻ kia có quẻ hỗ của mình.
    muon = [(a, b) for a in QUE_TO_LINES for b in QUE_TO_LINES
            if ho_quai_cua(q := Hexagram(a, b, 0, 0), _build_bien_quai(q, 3))[1]]
    assert sorted(muon) == [("Càn", "Càn"), ("Khôn", "Khôn")]


def test_ba_cong_nhan_gio_dong_ho():
    from api.main import app
    c = TestClient(app)
    r = c.post("/api/yi-wiki/interpret", json={"luc": "2008-06-06T17:00", "intent": "cau_tai"})
    assert r.status_code == 200, r.text
    d = r.json()["cast"]
    assert (d["inputs"]["month"], d["inputs"]["day"], d["inputs"]["nam_am_lich"]) == (5, 3, "Mậu Tý")
    tay = c.post("/api/yi-wiki/cast/niennguyetnhatthoi", json={"year_chi": "Tý", "month": 5, "day": 3, "hour_chi": "Dậu"}).json()
    assert tay["chinh_quai"]["name"] == d["chinh_quai"]["name"]
    assert c.post("/api/yi-wiki/interpret", json={"luc": "hôm qua"}).status_code == 400
    assert c.post("/api/yi-wiki/interpret", json={"year_chi": "Chuột", "month": 5, "day": 3, "hour_chi": "Dậu"}).status_code == 400


def test_so_que_va_may_viet_co_khoa(users_db):
    """Sổ quẻ có câu hỏi và ghi chú riêng: từng mở cho mọi người đọc và sửa tới 24/12/2026."""
    from api.main import app
    c = TestClient(app)
    assert c.get("/api/yi-wiki/predictions").status_code == 401
    assert c.patch("/api/yi-wiki/predictions/1", json={"tam_note": "x"}).status_code == 401
    assert c.post("/api/yi-wiki/cast/niennguyetnhatthoi", json={"save_prediction": True}).status_code == 401
    assert c.post("/api/yi-wiki/maihoa/luan-sau-kinhdich", json={}).status_code == 401
    assert c.post("/api/yi-wiki/luu-van/llm-tong-doc", json={"birth_solar": "1990-03-15 08:00"}).status_code == 401
