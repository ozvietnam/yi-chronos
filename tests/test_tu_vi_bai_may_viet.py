"""Bài luận do máy viết (narrative): dữ kiện đưa cho máy phải đúng lá, máy viết hỏng thì có máy khác thay (12/2026).

Không gọi máy viết thật: chỉ kiểm phần chọn dữ kiện, lời dặn và chuỗi dự phòng.
"""
import ast
import re
from pathlib import Path

import pytest

import engine.atomization.narrative_gen as ng
from engine.tu_vi.bo_phu_tinh import BO_PHU_TINH, _nhac_bo
from engine.tu_vi.khop_la import doc_cau, hop_cung, sat_la

GOC = Path(__file__).resolve().parents[1]
CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]


def _la(**them):
    """Lá mẫu: mệnh Tỵ có Thiên Tướng, Kình Đà giáp hai bên, Tử Vi – Tham Lang ở Mão, Cơ Âm ở Dần."""
    return {"vi_tri": {"thien_tuong": 5, "loc_ton": 5, "kinh_duong": 6, "da_la": 4, "tu_vi": 3, "tham_lang": 3,
                       "thien_co": 2, "thai_am": 2, "thien_phu": 1, "vu_khuc": 11, "pha_quan": 11, "dia_khong": 11, "dia_kiep": 11},
            "tu_hoa": {"hoa_loc": "tham_lang", "hoa_ky": "thien_co"}, "menh": 5, "can": "mau", "chi": "thin", **them}


@pytest.mark.parametrize("cau,dung", [
    ("nếu Kình Dương và Đà La cùng giáp Thiên Tướng cũng có tính chất không lành.", True),
    ("Người Tử Vi - Phá Quân thủ mệnh gặp thêm Kình Dương, Đà La thì hợp nghề kinh doanh.", False),
    ("Hữu Bật thủ Mệnh gặp nhiều sát tinh Dương Đà, Không Kiếp, người phải có tật.", False),
])
def test_cau_ve_bo_phu_tinh_phai_noi_ve_la_nay(cau, dung):
    assert hop_cung(doc_cau(cau), _la(), 5) is dung


@pytest.mark.parametrize("a,b,cau", [
    ("long_tri", "phuong_cac", "Tứ linh tức Phượng Các, Long Trì, Hoa Cái, Bạch Hổ."),
    ("co_than", "qua_tu", "Cô Thần, Quả Tú chủ về sự đơn côi."),
    ("co_than", "qua_tu", "gặp Cô Quả thì cô đơn"),
    ("thien_khoc", "thien_hu", "Khốc Hư là hai ác tinh."),
    ("hong_loan", "thien_hy", "Hỷ Hồng: Sớm có nhân duyên."),
    ("an_quang", "thien_quy", "Quang Quý: Thi đỗ cao."),
    ("kinh_duong", "da_la", "Dương Đà, Hỏa, Linh cánh vi hung"),
])
def test_nhan_ra_moi_loi_goi_ten_bo(a, b, cau):
    assert _nhac_bo(cau, a, b)


def test_moi_bo_deu_nhan_ra_ten_cua_chinh_no():
    for _, a, b, ten, _ in BO_PHU_TINH:
        assert _nhac_bo(ten.replace(" – ", ", "), a, b), ten
        assert not _nhac_bo("Cả hai trường hợp đều chủ về việc gì cũng phải tự mình làm.", a, b), ten


def test_sat_la_doi_du_sao_dung_hoa_dung_the():
    la = _la()
    assert sat_la({"source_quote": "Thiên Tướng có Lộc Tồn đồng cung."}, la, 5)
    # Hóa Kỵ của lá gắn với Thiên Cơ, không phải Thiên Đồng
    assert not sat_la({"source_quote": "Thiên Cơ hội Thiên Đồng Hóa Kỵ, chủ về sinh khó."}, la, 2)
    # lá có Không Kiếp xung chiếu, câu nói đồng cung
    assert not sat_la({"source_quote": "Địa Không, Địa Kiếp đồng cung thì phá sạch tổ nghiệp."}, la, 5, "xung_chieu")


def test_cau_doi_vang_loc_khong_dung_cho_la_co_loc():
    cau = {"source_quote": 'Thiên Phủ không có sao Lộc thì là "kho trống", chỉ thích hợp làm việc hưởng lương.'}
    assert not sat_la(cau, _la(), 1)   # Lộc Tồn ở Tỵ chiếu tới Sửu
    la = _la(tu_hoa={"hoa_loc": "liem_trinh"})
    la["vi_tri"] = {**la["vi_tri"], "loc_ton": 2}
    assert sat_la(cau, la, 1)


def test_cau_ve_cung_khac_khong_dung_cho_cung_menh():
    yc = doc_cau("Cung Tử Nữ có Hỏa Tinh, Linh Tinh cùng bay đến, hoặc gặp Thiên Mã, Lộc Tồn, chủ về con cái ở xa.")
    assert not hop_cung(yc, _la(), 5)


def _three_layer(ds, cung="menh", sao="thien_tuong"):
    return {"lop_3_sach_co": {"per_palace": {cung: {"cross_views": {sao: {"schools": {"trung_chau": ds}}}}}}}


def _ls(**them):
    ct = {"ti": ["thien_tuong"], "mao": ["tu_vi", "tham_lang"], "dan": ["thien_co", "thai_am"], "ty": ["thai_duong"]}
    return {"can": "mau", "chi": "thin", "gender": "M", "menh_palace": "ti", "than_palace": "ti", "chinh_tinh_per_palace": ct,
            "phu_tinh_per_palace": {}, "vong_sao_per_palace": {}, "fn_to_chi": {"menh": "ti", "tat_ach": "ty", "phu_the": "mao"},
            "tu_hoa": [], **them}


def _y(i, chu, **them):
    return {"atom_id": -i, "source_quote": chu, "viet_thuan": chu, "khop_la": "chung", **them}


def test_chon_trich_bo_cau_chua_ro_cau_lap_va_cau_khong_goi_ten_sao():
    ds = [_y(1, "Thiên Tướng thủ mệnh thì tính ôn hòa, trọng lễ nghĩa."),
          _y(2, "Thiên Tướng thủ mệnh thì tính ôn hòa, trọng lễ nghĩa!"),
          _y(3, "Thiên Tướng gặp nhiều cách khác nhau thì luận khác nhau.", khop_la="chua_ro"),
          _y(4, "Những bậc quý nhân đứng một địa phương thì được kính trọng.")]
    ra = ng._chon_trich(_three_layer(ds), _ls())
    assert [r[4] for r in ra] == [ds[0]["source_quote"]]


def test_khach_da_xac_nhan_thi_dung_du_chua_ro_khach_phu_nhan_thi_bo():
    ds = [_y(1, "Thiên Tướng thủ mệnh thì tính ôn hòa, trọng lễ nghĩa."),
          _y(3, "Thiên Tướng gặp nhiều cách khác nhau thì luận khác nhau.", khop_la="chua_ro")]
    ra = ng._chon_trich(_three_layer(ds), _ls(), {"validated": {-1: "khong", -3: "dung"}})
    assert [r[4] for r in ra] == [ds[1]["source_quote"]] and ra[0][0].startswith("✓")


def test_loi_doan_benh_nang_khong_dua_cho_may_ke():
    ds = [_y(5, "Đoán định trúng phong, huyết áp cao, phải lấy Thái Dương làm chủ."),
          _y(6, "Thái Dương ở Tật Ách thì nên giữ gìn đôi mắt, tránh thức khuya.")]
    ra = ng._chon_trich(_three_layer(ds, "tat_ach", "thai_duong"), _ls())
    assert [r[4] for r in ra] == [ds[1]["source_quote"]]


def test_loi_dan_khong_cho_may_coi_dieu_hay_gap_la_chuyen_da_biet():
    ls = _ls(vong_doi={"ai_xem": "ban_than", "xung_ho": "chị", "tuoi_mu": 52, "ten": "Ngũ thập", "chu_de": "chăm cháu, sức khỏe"},
             highlights=[{"loai": "bo_phu_tinh", "vi_tri": "Tật Ách", "mo_ta": "sách cổ dặn nên để ý mảng này."},
                         {"loai": "menh_than", "vi_tri": "Mệnh", "mo_ta": "Mệnh và Thân đồng cung."}])
    p = ng._compose_user_prompt(_three_layer([]), ls)
    assert "KHÔNG phải chuyện đã biết về người này" in p
    assert "Mệnh và Thân đồng cung." in p and "nên để ý mảng này" not in p


def test_ba_loi_dan_dung_chung_luat_viet():
    for loi in (ng.SYSTEM_PROMPT, ng.CHU_DE_SYSTEM_PROMPT, ng.CHU_DE_SAU_SYSTEM_PROMPT):
        assert ng.CACH_VIET in loi and "{" not in loi
        assert "tận dụng MỌI" not in loi and "7 phần" not in loi
        assert "KHÔNG tiên tri" in loi
        assert "sắp\n  có người khác" in loi  # máy từng viết như thể khách đang nhắn tin cho người thứ ba


class _May:
    def __init__(self, ten, tra):
        self.name, self.tra, self.goi = ten, tra, []

    def chat(self, messages, model=None, temperature=0, max_tokens=0):
        self.goi.append(model)
        r = self.tra(model)
        if isinstance(r, Exception):
            raise r
        return type("R", (), {"content": r, "provider": self.name, "model": model or "mac-dinh"})()


def test_chuoi_du_phong_hieu_nha_kem_ban_may(monkeypatch):
    gem = _May("gemini", lambda m: RuntimeError("khoá hỏng"))
    mini = _May("minimax", lambda m: "bài viết" if m == "MiniMax-M2.7-highspeed" else "")
    reg = type("Reg", (), {"first_configured": lambda self, ds: {"gemini": gem, "minimax": mini}.get(ds[0], _May("mock", str))})()
    monkeypatch.setattr("engine.ai.registry.get_registry", lambda: reg)
    chu, may = ng._chat_long([{"role": "user", "content": "x"}])
    assert (chu, may) == ("bài viết", "minimax:MiniMax-M2.7-highspeed")
    assert gem.goi and mini.goi == ["MiniMax-M2.7-highspeed"]


def _cac_loi_goi(ten_ham):
    for p in [*GOC.glob("engine/**/*.py"), *GOC.glob("api/*.py")]:
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", None)) in ten_ham:
                yield p.relative_to(GOC), n


def test_khong_cho_nao_lay_cau_sach_ma_quen_loc_theo_la():
    """Đợt 2 thêm bộ lọc, mà "Đào sâu", câu hỏi gợi ý và đại vận vẫn gọi không kèm lá tới đợt 6. Quét mã để không tái diễn."""
    ham = {"luan_sao_cung", "luan_to_hop_cung", "atoms_for_bo", "atoms_for_cach_cuc"}
    sot = [f"{p}:{n.lineno}" for p, n in _cac_loi_goi(ham) if not any(k.arg == "la" for k in n.keywords)]
    assert not sot, sot


def test_api_khong_dung_ca_tien_trinh_khi_cho_may_viet():
    """Gọi máy viết mất 20–40 giây; gọi thẳng trong hàm async thì mọi khách khác phải chờ theo."""
    ham = {"generate_narrative", "generate_chu_de_narrative", "generate_chu_de_sau_narrative", "generate_duyen_narrative",
           "generate_gia_vi_questions"}
    sot = [f"{p}:{n.lineno}" for p, n in _cac_loi_goi(ham) if str(p).startswith("api/")]
    assert not sot, sot


def test_man_hinh_noi_ra_khi_may_viet_hong():
    vue = (GOC / "client/webapp/src/components/TuVi3LayerPanel.vue").read_text(encoding="utf-8")
    assert re.search(r'v-if="narrativeErr"', vue) and re.search(r'v-else-if="chuDeErr"', vue)
