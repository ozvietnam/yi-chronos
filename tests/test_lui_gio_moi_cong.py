"""Người sinh 1943–1975: MỌI cổng lập lá đều lùi giờ đồng hồ, và lùi như nhau (ADR-0040).

Phép thử không cần biết từng môn tính ra gì. Sinh ở Sài Gòn 7:30 ngày 15/6/1970, đồng hồ đang chạy sớm một giờ, thì lá phải Y HỆT
lá của người sinh 6:30 ở nơi đồng hồ chưa bao giờ bị vặn (Bangkok, luôn ở múi giờ thứ 7). Danh sách cổng lấy thẳng từ máy chủ, nên
cổng mới nhận ngày sinh mà quên lùi giờ thì bài này đỏ ngay.
"""
from __future__ import annotations

import copy
import inspect
import json
import re
from datetime import datetime, timezone

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from pydantic import BaseModel

from core import doi_gio

# (giờ trên giấy khai sinh, cùng khoảnh khắc ấy đọc theo múi giờ thứ 7). Ca thứ hai vượt mốc 23 giờ nên đổi cả
# trụ ngày, ngày âm; ca thứ ba là đêm giao thừa Canh Tuất nên đổi cả năm âm lịch.
CAC_CA = [("1970-06-15T07:30:00", "1970-06-15T06:30:00"), ("1970-06-15T23:30:00", "1970-06-15T22:30:00"),
          ("1970-02-05T23:30:00", "1970-02-05T22:30:00")]
_SINH = re.compile(r"^(birth(_datetime_local|_iso|_solar|1|2|_con|_a_iso|_b_iso)?|spouse_birth_iso|person_[ab]_birth|(bo|me)_birth|at)$")
_MUI = re.compile(r"timezone")
_O_ROI = ("year", "month", "day", "hour", "minute")    # cổng nhận ngày giờ rời từng ô (Kỳ Môn)

# Cổng nhận ngày sinh mà không so ở đây, kèm lý do. Cổng mới thì KHÔNG thêm vào đây cho qua: hãy cho nó lùi giờ.
MAY_VIET = "gọi máy viết; lá số lấy từ các hàm đã so ở các cổng khác và ở test_nguon_cho_may_viet"
LUU = "chỉ lưu hồ sơ, không lập lá"
BO_QUA = {
    "/api/auth/setup-profile": LUU, "/api/auth/my/persons": LUU, "/api/yi-hermes/persons": LUU, "/api/sync/persons": LUU,
    "/api/sync/upsert-from-firebase": LUU, "/api/ai/council/kanban/consult": MAY_VIET, "/api/tu-vi/3-layer/gia-vi": MAY_VIET,
    "/api/yi-wiki/nhat-ky/create": "ghi nhật ký vào kho; cùng phép với /luu-van/snapshot",
    "/api/tu-vi/3-layer/narrative": MAY_VIET, "/api/tu-vi/3-layer/chu-de": MAY_VIET, "/api/tu-vi/3-layer/chu-de-sau": MAY_VIET,
    "/api/tu-vi/duyen-tho": MAY_VIET, "/api/tu-vi/q4/cdk/luan-cung": MAY_VIET, "/api/tu-vi/q4/cdk/luan-noi-tam": MAY_VIET,
    "/api/tu-vi/q4/cdk/luan-luu-nien": MAY_VIET, "/api/tu-vi/q4/cdk/luan-dai-han": MAY_VIET, "/api/tu-vi/q4/cdk/luan-toan-bo": MAY_VIET,
    "/api/tu-vi/phe-menh-sau": MAY_VIET, "/api/yi-wiki/luu-van/llm-tong-doc": MAY_VIET, "/api/bat-tu/ai-chat": MAY_VIET,
    "/api/bat-tu/bao-menh-pdf": "trả tệp PDF; bên trong là cast_bat_tu và cast_ha_lac",
}
# Kết quả chỉ dựa vào năm hay tháng sinh, lùi một giờ giữa tháng 6 không đổi được gì: không đòi khác người Hà Nội.
KHONG_THEO_GIO = {
    "/api/dong-y/ngu-van-luc-khi": "vận khí tính theo năm",
    "/api/thiet-ban/kao-khac": "phép này lấy trụ năm",
    "/api/thiet-ban/thap-nhi-tich": "phép này lấy trụ năm và số tuổi",
    "/api/phong-thuy/duong-trach": "Bát Trạch Cung Phi tính theo tiết Lập Xuân",
}

THEM = {
    "relationship": "self", "name": "Thử", "gender": "nam", "gender1": "nam", "gender2": "nữ", "tang": "dai_van", "cycle_index": 3, "want_llm": False,
    "target_year": 2027, "target_month": 3, "start_date": "2027-03-01", "end_date": "2027-03-10", "year": 2027, "include_interpretation": True,
    "chu_de": "su_nghiep", "auto_load_user": False, "now_solar": "2027-03-01 09:00", "span_months": 2, "name_a": "A", "name_b": "B",
    "from_age": 1, "to_age": 5, "year_chi_list": ["Tý", "Mão"], "facing_deg": 180.0,
    "question_text": "Thử", "number_right_hand": 3, "number_left_hand": 5,
    "card_id": "mo_rong_lam_an", "as_of_iso": "2027-02-10T09:30:00",
}


def _cong() -> list[tuple[str, type[BaseModel]]]:
    # FastAPI 0.137 gom mỗi include_router thành một nút, nên app.routes thiếu cổng nằm trong nhóm: kê thêm từng nhóm.
    from api.main import app
    from test_route_inventory import _ROUTERS
    nut = {r.path: r for nhom in (app, *_ROUTERS.values()) for r in nhom.routes
           if isinstance(r, APIRoute) and "POST" in r.methods}
    ra = []
    for r in nut.values():
        for p in r.dependant.body_params:
            t = p.field_info.annotation
            if inspect.isclass(t) and issubclass(t, BaseModel) and (
                    any(_SINH.match(f) for f in t.model_fields) or set(_O_ROI) <= set(t.model_fields)):
                ra.append((r.path, t))
    return sorted(ra, key=lambda x: x[0])


def _than(mau: type[BaseModel], sinh: str, mui: str) -> dict:
    ra = {}
    for f in mau.model_fields:
        if _SINH.match(f):
            ra[f] = sinh.replace("T", " ")[:16] if f == "birth_solar" else sinh
        elif _MUI.search(f):
            ra[f] = mui
        elif f in THEM:
            ra[f] = THEM[f]
    if set(_O_ROI) <= set(mau.model_fields):
        luc = datetime.fromisoformat(sinh)
        ra |= {o: getattr(luc, o) for o in _O_ROI}
    return ra


def _gon(d) -> str:
    """Bỏ chỗ nhắc lại giờ khách nhập và tên múi giờ, giữ mọi thứ tính ra được."""
    s = json.dumps(d, ensure_ascii=False, sort_keys=True)
    s = re.sub(r"1970-0(?:6-1[456]|2-0[56])[T ]\d\d:\d\d(:\d\d)?([+-]\d\d:\d\d|Z)?", "GIO", s)
    s = re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?[+-]\d\d:\d\d", lambda m: datetime.fromisoformat(m[0]).astimezone(timezone.utc).isoformat(), s)
    s = re.sub(r'"(generated_at|started_at|finished_at|elapsed_seconds|elapsed_ms|latency_ms)": [\d.]+', "LUC", s)   # lúc tạo bài, theo đồng hồ thật
    s = re.sub(r"p_[0-9a-f]{12}", "MA", s)            # mã câu hỏi rút ngẫu nhiên
    s = re.sub(r'(birth_profile_hash": |profile_hash": )"[^"]*"|user_[0-9a-f]{32}|adhoc_\d+', "MA", s)
    return re.sub(r"Etc/GMT-[78]|Asia/Bangkok", "MUI", s)


@pytest.fixture
def khach(as_owner, monkeypatch, tmp_path):
    import api.main as m
    from api.service_auth import optional_caller, require_caller
    from engine.tu_vi import analyzer
    monkeypatch.setattr(analyzer, "CACHE_ROOT", tmp_path)
    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    # Kho sách không có ở máy chạy thử: thay phần tra sách bằng cách trả lại y nguyên thứ đem đi tra, so vậy còn chặt hơn.
    from engine.thiet_ban import lap_so
    monkeypatch.setattr(lap_so, "tra_dieu_van", lambda so, **kw: {"so": so, "zh": str(so), "vi": str(so)})
    monkeypatch.setattr("api.tu_vi_3layer.render_3_layer", lambda vao, *a, **kw: {"da_vao": copy.deepcopy(vao)})
    for dep in (require_caller, optional_caller):
        m.app.dependency_overrides[dep] = lambda: {"source": "test", "user_id": "1", "is_owner": True}
    with_client = TestClient(m.app)
    yield with_client
    for dep in (require_caller, optional_caller):
        m.app.dependency_overrides.pop(dep, None)


def test_danh_sach_cong_con_song():
    duong = {p for p, _ in _cong()}
    assert len(duong) > 60
    assert not set(BO_QUA) - duong, f"cổng không còn: {set(BO_QUA) - duong}"


@pytest.mark.parametrize("duong,mau", [c for c in _cong() if c[0] not in BO_QUA], ids=lambda x: x if isinstance(x, str) else "")
def test_moi_cong_lui_gio_nhu_nhau(khach, duong, mau):
    assert any(_MUI.search(f) for f in mau.model_fields), f"{duong} nhận ngày sinh mà không có chỗ ghi đồng hồ nơi sinh (timezone)"
    kieu = duong.replace("{kind}", "cach_cuc")

    def goi(ai):
        r = khach.post(kieu, json=_than(mau, *ai))
        assert r.status_code == 200, f"{duong}: {r.status_code} {r.text[:300]}"
        d = r.json()
        assert not (isinstance(d, dict) and (d.get("error") or d.get("status") == "error")), f"{duong}: {str(d)[:300]}"
        return _gon(d)

    khac = False
    for giay, bay in CAC_CA:
        that = goi((giay, doi_gio.MUI_TAM))
        assert that == goi((bay, "Asia/Bangkok")), f"{duong} không lùi giờ đồng hồ 1943–1975 (sinh {giay})"
        khac = khac or that != goi((giay, doi_gio.MUI_BAY))
    assert khac != (duong in KHONG_THEO_GIO), f"{duong}: khác người Hà Nội = {khac}; xem lại KHONG_THEO_GIO"


# ───────────── hai người trong một phép: mỗi người theo đồng hồ nơi mình sinh ─────────────

def test_hai_nguoi_sinh_hai_mien(khach):
    """Chồng sinh Sài Gòn, vợ sinh Hà Nội, cùng 1970: chỉ lùi giờ người ở Sài Gòn."""
    def goi(d, **kw):
        r = khach.post(d, json=kw)
        assert r.status_code == 200, r.text[:300]
        return _gon(r.json())

    giay, bay = CAC_CA[0]
    chung = {"gender1": "nam", "birth2": giay, "gender2": "nữ"}
    hai_bay = {"timezone1": doi_gio.MUI_BAY, "timezone2": doi_gio.MUI_BAY}
    for d in ("/api/tu-vi/hop-hon", "/api/tu-vi/gia-dao"):
        assert goi(d, birth1=giay, timezone1=doi_gio.MUI_TAM, timezone2=doi_gio.MUI_BAY, **chung) == goi(d, birth1=bay, **hai_bay, **chung)
    assert goi("/api/bat-tu/compatibility", person_a_birth=giay, person_b_birth=giay, person_a_timezone=doi_gio.MUI_TAM,
               person_b_timezone=doi_gio.MUI_BAY) == goi("/api/bat-tu/compatibility", person_a_birth=bay, person_b_birth=giay,
                                                         timezone=doi_gio.MUI_BAY)
    ong = {"gender": "nam", "ten": "A"}
    assert goi("/api/tu-vi/so-sanh-duyen", me={"birth": giay, "timezone": doi_gio.MUI_TAM, **ong},
               others=[{"birth": giay, "gender": "nữ", "ten": "B", "timezone": doi_gio.MUI_BAY}]) \
        == goi("/api/tu-vi/so-sanh-duyen", me={"birth": bay, **ong}, others=[{"birth": giay, "gender": "nữ", "ten": "B"}], timezone=doi_gio.MUI_BAY)


def test_chua_hoi_mien_thi_y_nhu_truoc(khach):
    """Hồ sơ cũ chưa nói miền, sinh 1970: chưa lùi (màn hình hỏi trước), nên lá không tự đổi khi máy chủ lên bản mới."""
    def goi(d, m):
        return khach.post(d, json={"birth_datetime_local": "1970-06-15T07:30:00", "gender": "nam", "timezone": m}).json()

    assert goi("/api/tu-vi/3-layer/from-birth", doi_gio.MUI_CHUNG) == goi("/api/tu-vi/3-layer/from-birth", doi_gio.MUI_BAY)
    tru = [goi("/api/bat-tu/cast", m)["bat_tu_state"]["tu_tru"]["pillars"] for m in (doi_gio.MUI_CHUNG, doi_gio.MUI_BAY)]
    assert tru[0] == tru[1] and tru[0]["hour"]["branch"] == "Thìn"


def test_ca_nuoc_cung_som_thi_lui_khong_can_hoi(khach):
    """1944 cả nước sớm một giờ, tháng 6/1945 sớm hai giờ: hồ sơ cũ chưa nói gì cũng phải lùi."""
    for giay, bay in (("1944-06-15T07:30:00", "1944-06-15T06:30:00"), ("1945-06-15T07:30:00", "1945-06-15T05:30:00")):
        tru = [khach.post("/api/bat-tu/cast", json={"birth_datetime_local": g, "gender": "nam", "timezone": m}).json()
               ["bat_tu_state"]["tu_tru"]["pillars"] for g, m in ((giay, doi_gio.MUI_CHUNG), (bay, "Asia/Bangkok"))]
        assert tru[0] == tru[1]


def test_may_viet_nhan_dung_gio_da_lui():
    """Mấy cổng gọi máy viết lấy lá ở đây: bảng gửi cho máy phải là lá đã lùi giờ."""
    from engine.ai.precast import precast_for_sages
    from engine.hermes_service import _build_chart_data
    from engine.tu_vi.analyzer import Person, TuViAnalyzer

    giay, bay = CAC_CA[1]
    nguoi = [{"birth_datetime_local": g, "gender": "nam", "timezone": m, "name": "A"}
             for g, m in ((giay, doi_gio.MUI_TAM), (bay, "Asia/Bangkok"))]
    for lam in (_build_chart_data, lambda p: precast_for_sages(["bat_tu", "ha_lac", "tu_vi"], birth=p)):
        assert _gon(lam(nguoi[0])) == _gon(lam(nguoi[1]))
    la = [TuViAnalyzer(Person(person_key="x", name="", birth_datetime_local=p["birth_datetime_local"], gender="nam", timezone=p["timezone"])).la_so
          for p in nguoi]
    assert _gon(la[0]) == _gon(la[1])


# ───────────── quét mã: không ai đi vòng qua cửa lùi giờ ─────────────

def test_khong_ai_tu_mo_mui_gio_cua_khach():
    """`timezone` của hồ sơ có thể là câu trả lời "đồng hồ năm ấy chạy sớm": mở thẳng ra làm giờ hôm nay là sai một tiếng."""
    from pathlib import Path
    goc = Path(__file__).resolve().parents[1]
    sai = []
    for thu in ("api", "core", "engine"):
        for f in (goc / thu).rglob("*.py"):
            for i, dong in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                for m in re.finditer(r"ZoneInfo\(([^\"'][^)]*)", dong):
                    if "import" not in dong and "doi_gio.mui_" not in m[1]:
                        sai.append(f"{f.relative_to(goc)}:{i}: {dong.strip()}")
    # vu_tru_luc nhận múi giờ đã qua `mui_dung` ở cổng, và chỉ vẽ mặt trời, mặt trăng của đúng khoảnh khắc ấy
    assert [x for x in sai if not x.startswith("engine/vu_tru_luc.py")] == []


def test_cong_doc_co_ngay_sinh_tren_duong_dan(khach):
    """Mấy cổng GET có múi giờ hay ô `mui`: cùng một luật."""
    giay, bay = CAC_CA[1]
    for duong, ngay, o, them in (
        ("/api/personal-quai", "birth_datetime_local", "timezone", {}),
        ("/api/van-trong-van", "birth_datetime_local", "timezone", {"start_date": "2027-03-01", "span_days": 3}),
        ("/api/gps-day", "birth_datetime_local", "timezone", {"target_date": "2027-03-01"}),
        ("/api/natal-universe", "at", "mui", {"year": 2027}),
        ("/api/tu-vi/luu-nguyet", "at", "mui", {"year_start": 2027, "year_end": 2027}),
        ("/api/hoang-cuc/do-nam.svg", "birth", "timezone", {"year": 2027}),
    ):
        ra = []
        for g, m in ((giay, doi_gio.MUI_TAM), (bay, doi_gio.MUI_BAY), (giay, doi_gio.MUI_BAY)):
            r = khach.get(duong, params={ngay: g, o: m, **them})
            assert r.status_code == 200, f"{duong}: {r.text[:200]}"
            ra.append(_gon(r.json() if "json" in r.headers["content-type"] else r.text))
        assert ra[0] == ra[1] and ra[0] != ra[2], duong
