"""Hồi quy Đợt 90: truyền đúng Ngũ hành bản mệnh Nạp Âm (hanh_menh) vào hoa_ky.o_la_goc()."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.duyen import duyen_ca_nhan
from engine.tu_vi.highlights import quet_diem_noi_bat
from engine.tu_vi.hoa_ky import hanh_menh_tu_la, o_la_goc
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.sao_q3 import BRANCHES


def _find_binh_ty_liem_hoi(target_fn: str) -> tuple[dict, str]:
    """Tìm một lá Bính Tý (Giản Hạ Thủy) có Liêm Trinh@Hợi đóng tại cung target_fn."""
    for m in range(1, 13):
        for hb in BRANCHES:
            for d in range(1, 31):
                c = cast_la_so(
                    lunar_month=m, lunar_day=d, hour_branch=hb,
                    year_stem="Bính", year_branch="Tý", gender="nam",
                )
                if c["chinh_tinh"]["Liêm Trinh"] != BRANCHES.index("Hợi"):
                    continue
                inp = build_la_so_input(c, "nam")
                if inp["fn_to_chi"].get(target_fn) == "hoi":
                    return inp, hb
    raise AssertionError(f"Không tìm thấy lá Bính Tý Liêm Trinh@Hợi tại {target_fn}")


def test_hanh_menh_tu_la_nap_am() -> None:
    assert hanh_menh_tu_la({"can": "binh", "chi": "ty"}) == "Thủy"
    assert hanh_menh_tu_la({"can": "binh", "chi": "ngo"}) == "Thủy"
    assert hanh_menh_tu_la({"can": "binh", "chi": "dan"}) == "Hỏa"
    assert hanh_menh_tu_la({}) is None


def test_highlights_fires_liem_trinh_hoi_thuy() -> None:
    inp, _ = _find_binh_ty_liem_hoi("menh")
    assert o_la_goc("Liêm Trinh", "Hợi", hanh_menh=hanh_menh_tu_la(inp))["nhe"] is True
    assert o_la_goc("Liêm Trinh", "Hợi", hanh_menh=None) is None
    hl = quet_diem_noi_bat(inp, {}, top_n=20)
    ky_hits = [h for h in hl if h["loai"] == "tu_hoa" and "Liêm Trinh" in h["mo_ta"] and "Hóa Kỵ" in h["mo_ta"]]
    assert len(ky_hits) == 1
    assert ky_hits[0]["diem"] == 60
    assert "không đáng ngại" in ky_hits[0]["mo_ta"]


def test_duyen_fires_liem_trinh_hoi_thuy_and_non_thuy_stays_default() -> None:
    inp_thuy, _ = _find_binh_ty_liem_hoi("phu_the")
    res_thuy = duyen_ca_nhan(inp_thuy)
    vuong_thuy = [t["noi_dung"] for t in res_thuy["tin_hieu"] if t["loai"] == "vuong"]
    assert len(vuong_thuy) == 1
    assert "không đáng ngại" in vuong_thuy[0]
    assert "Chuyện tình dễ vướng mắc" not in vuong_thuy[0]

    # Lá Bính Dần (Lư Trung Hỏa) cùng Liêm Trinh@Hợi -> không kích hoạt nhánh Thủy
    inp_hoa = {**inp_thuy, "chi": "dan"}
    assert hanh_menh_tu_la(inp_hoa) == "Hỏa"
    res_hoa = duyen_ca_nhan(inp_hoa)
    vuong_hoa = [t["noi_dung"] for t in res_hoa["tin_hieu"] if t["loai"] == "vuong"]
    assert len(vuong_hoa) == 1
    assert "không đáng ngại" not in vuong_hoa[0]
    assert "Chuyện tình dễ vướng mắc" in vuong_hoa[0]
