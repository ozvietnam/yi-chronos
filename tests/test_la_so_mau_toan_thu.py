"""Lá số mẫu trong «紫微斗数全书» quyển 4 làm bộ thử cho phép an Mệnh, định Cục, an Tử Vi của máy (engine/tu_vi/an_sao.py).

Dữ liệu: data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json (chép từ ảnh trang sách, xem khoá «nguon»).
Nếu bài này đỏ sau khi đổi phép an sao: máy đang lệch với chính các lá số in trong sách gốc — xem lại bản sửa trước khi sửa số ở đây.
"""
import collections
import json
from pathlib import Path

from engine.tu_vi import an_sao as A

GOC = Path(__file__).resolve().parents[1]
D = json.loads((GOC / "data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json").read_text(encoding="utf-8"))
CAN = dict(zip("甲乙丙丁戊己庚辛壬癸", A.STEMS_TVI))
CHI_HAN = "子丑寅卯辰巳午未申酉戌亥"
CHI = dict(zip(CHI_HAN, A.BRANCHES_TVI))
TEN_CUC = {2: "水二局", 3: "木三局", 4: "金四局", 5: "土五局", 6: "火六局"}


def tinh(r: dict, **sua) -> tuple[str, str]:
    """(chi cung Mệnh, tên Cục) máy tính từ dòng sinh của một lá; `sua` thay một dữ kiện theo «sua_de_xuat»."""
    r = {**r, **sua}
    menh = A.cung_menh_index(r["thang"], A.hour_index_from_branch(CHI[r["gio"]]))
    return CHI_HAN[menh], TEN_CUC[A.cuc_so(CAN[r["nam_can"]], A.BRANCHES_TVI[menh])]


def test_du_114_la_mot_la_ban_in_khuyet():
    la = D["la"]
    assert len(la) == 114 and len({(r["trang_tep"], r["ben"]) for r in la}) == 114
    assert [r["trang_tep"] for r in la if "khuyet" in r] == [230]
    assert collections.Counter(r["am_duong_gioi"] for r in la) == {"陽男": 61, "陰男": 48, "陽女": 3, "陰女": 2}
    for r in la:
        if "khuyet" not in r:
            assert r["nam_can"] in CAN and r["nam_chi"] in CHI and 1 <= r["thang"] <= 12 and 1 <= r["ngay"] <= 30 and r["gio"] in CHI
            # phép thử độc lập cho bản chép: chữ 陽/陰 ở ô giữa phải khớp can năm (甲丙戊庚壬 là dương)
            assert (r["am_duong_gioi"][0] == "陽") == (r["nam_can"] in "甲丙戊庚壬"), (r["trang_tep"], r["ten"])
            # can và chi năm phải cùng tính âm dương (không có năm 甲丑)
            assert ("甲乙丙丁戊己庚辛壬癸".index(r["nam_can"]) - CHI_HAN.index(r["nam_chi"])) % 2 == 0, (r["trang_tep"], r["ten"])


def test_cuc_may_tinh_trung_cuc_sach_in_o_100_tren_113_la():
    du = [r for r in D["la"] if "khuyet" not in r]
    khac = [(r["trang_tep"], r["ben"]) for r in du if tinh(r)[1] != r["cuc_in"]]
    assert len(du) == 113 and len(khac) == 13
    # 13 lá khác đều đã có mục phân xử, và chỉ 13 lá ấy có
    assert khac == [(r["trang_tep"], r["ben"]) for r in D["la"] if "phan_xu" in r]
    assert collections.Counter(r["phan_xu"]["loai"] for r in D["la"] if "phan_xu" in r) == {
        "nhan_cuc_in_lam": 4, "nhan_cuc_in_sai": 2, "dong_sinh_in_sai": 4, "chua_phan_xu": 3}


def test_bon_nhan_cuc_in_lam_deu_trung_mot_nua_voi_cuc_may_tinh():
    """«木二局», «水三局» không phải tên Cục nào: hoặc chữ hành, hoặc chữ số của nhãn trùng với Cục máy tính."""
    for r in D["la"]:
        if r.get("phan_xu", {}).get("loai") == "nhan_cuc_in_lam":
            assert r["cuc_in"] not in TEN_CUC.values()
            may = tinh(r)[1]
            assert (r["cuc_in"][0] == may[0]) != (r["cuc_in"][1] == may[1]), (r["ten"], r["cuc_in"], may)


def test_hai_la_nhan_cuc_in_sai_thi_tu_vi_ve_trong_la_dung_cho_may_an():
    """Khổng Tử (tr.201): Tử Vi vẽ ở Dậu; Trần Bình (tr.208): Tử Vi vẽ ở Thìn — đúng chỗ máy an theo Cục máy tính."""
    ve = {(201, "phai"): ("子", "酉"), (208, "phai"): ("子", "辰")}
    for r in D["la"]:
        k = (r["trang_tep"], r["ben"])
        if k in ve:
            menh, cuc = tinh(r)
            so_cuc = next(s for s, t in TEN_CUC.items() if t == cuc)
            assert (menh, CHI_HAN[A.tu_vi_position(so_cuc, r["ngay"])]) == ve[k]


def test_bon_dong_sinh_in_sai_sua_theo_sao_trong_la_thi_ra_dung_cuc_sach_in():
    n = 0
    for r in D["la"]:
        px = r.get("phan_xu", {})
        if px.get("loai") == "dong_sinh_in_sai":
            assert tinh(r, **px["sua_de_xuat"])[1] == r["cuc_in"], r["ten"]
            n += 1
    assert n == 4


def _may(r: dict, **sua) -> tuple[str, str, int]:
    """(chi cung Mệnh, chi ô Tử Vi, số Cục) máy tính từ dòng sinh."""
    r = {**r, **sua}
    menh = A.cung_menh_index(r["thang"], A.hour_index_from_branch(CHI[r["gio"]]))
    cuc = A.cuc_so(CAN[r["nam_can"]], A.BRANCHES_TVI[menh])
    return CHI_HAN[menh], CHI_HAN[A.tu_vi_position(cuc, r["ngay"])], cuc


def test_nhan_cung_menh_ve_trong_la_nam_dung_o_may_an():
    """Soát bằng mắt 113 lá: ô máy chỉ có nhãn 命垣 / 命宫 hay không. Theo dòng in: 107 lá; thêm 3 lá sau khi đọc theo «sua_de_xuat»."""
    du = [r for r in D["la"] if "khuyet" not in r]
    assert all("la_ve" in r for r in du)
    co = [r for r in du if r["la_ve"]["menh"]]
    theo_in = [r for r in co if _may(r)[0] == r["la_ve"]["menh"]]
    assert (len(du), len(co), len(theo_in)) == (113, 110, 107)
    con = [r for r in co if r not in theo_in]
    assert sorted((r["trang_tep"], r["ben"]) for r in con) == [(223, "phai"), (229, "trai"), (257, "phai")]
    for r in con:  # ba lá dòng sinh in sai giờ hoặc tháng: đọc theo đề xuất thì nhãn Mệnh về đúng ô
        assert _may(r, **r["phan_xu"]["sua_de_xuat"])[0] == r["la_ve"]["menh"]
    assert all(r["phan_xu"]["loai"] == "chua_phan_xu" for r in du if not r["la_ve"]["menh"])


def test_hai_chu_tu_vi_ve_trong_la_so_voi_o_may_an():
    """97 lá in 紫微 đúng ô máy chỉ theo dòng in; 3 lá nữa sau «sua_de_xuat»; 4 lá không in hai chữ ấy; 6 lá lệch ngày; 3 lá chưa phân xử."""
    du = [r for r in D["la"] if "khuyet" not in r]
    dem = collections.Counter()
    for r in du:
        v, sua = r["la_ve"], r.get("phan_xu", {}).get("sua_de_xuat", {})
        if v["menh"] is None:
            dem["chua"] += 1
        elif v.get("khuyet_chu_tu_vi"):
            # không in 紫微, nhưng 天府 nằm đúng chỗ đối với ô Tử Vi máy chỉ
            assert v["tu_vi"] is None
            assert CHI_HAN[A.thien_phu_position(CHI_HAN.index(_may(r)[1]))] == v["thien_phu"], r["ten"]
            dem["khuyet_chu"] += 1
        elif "lech_ngay" in v:
            _, tv, cuc = _may(r)
            assert tv == v["lech_ngay"]["theo_dong_in"] != v["tu_vi"] and TEN_CUC[cuc] == r["cuc_in"]
            hop = [n for n in range(1, 31) if CHI_HAN[A.tu_vi_position(cuc, n)] == v["tu_vi"]]
            assert hop == v["lech_ngay"]["ngay_hop"] and r["ngay"] not in hop
            dem["lech_ngay"] += 1
        elif _may(r)[1] == v["tu_vi"]:
            dem["trung_theo_dong_in"] += 1
        else:
            assert _may(r, **sua)[1] == v["tu_vi"] and sua, r["ten"]
            dem["trung_sau_khi_sua"] += 1
    assert dem == {"trung_theo_dong_in": 97, "trung_sau_khi_sua": 3, "khuyet_chu": 4, "lech_ngay": 6, "chua": 3}
    # sáu lá lệch ngày: Cục in vẫn trùng Cục máy, nên phép thử Cục không thấy được chỗ lệch này
    assert sorted((r["trang_tep"], r["ben"]) for r in du if "lech_ngay" in r["la_ve"]) == [
        (202, "phai"), (203, "phai"), (210, "phai"), (237, "phai"), (239, "phai"), (249, "trai")]
