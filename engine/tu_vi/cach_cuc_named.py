"""Cách cục CÓ TÊN RIÊNG — match rule-based + pull atoms theo tag cach_cuc.

Từ truy quét thuật ngữ 2026-06-11 (Anh duyệt): 38 cách cục có tên trong sách
(Phiếm thủy đào hoa, Thạch trung ẩn ngọc, Hỏa Tham, Lộc Mã giao trì...).
- Cách nào «Toàn Thư» quyển 1 có điều kiện thì lấy theo sách ấy (THEO_SACH)
- Các cách còn lại: điều kiện, trang sách (`nguon`) và chỗ sách khác nói khác (`di_biet`) ghi trong tệp dữ liệu;
  đối chiếu từng trang ngày 2026-12-23. match_rule=null → chỉ để tra cứu, lý do ghi ở `di_biet`

Khác máy cũ đã bỏ (545 cách match mờ theo overlap sao): lớp này match
CHÍNH XÁC điều kiện sao × chi × tứ hóa.
"""
from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Ưu tiên embedded_data/ (bản trong image theo commit mới), máy dev/CI rơi về data/
_CANDIDATES = [
    PROJECT_ROOT / "embedded_data" / "tu_vi" / "cach_cuc_named.json",
    PROJECT_ROOT / "data" / "tu_vi" / "cach_cuc_named.json",
]
DATA_PATH = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[0])
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

_log = logging.getLogger(__name__)

CHI_RING = ["ty", "suu", "dan", "mao", "thin", "ti",
            "ngo", "mui", "than", "dau", "tuat", "hoi"]

_DATA: list[dict] | None = None


def load_named_cach_cucs() -> list[dict]:
    global _DATA
    if _DATA is None:
        _DATA = json.loads(DATA_PATH.read_text())["cach_cucs"]
    return _DATA


def _star_chis(star: str, all_stars: dict[str, list[str]]) -> list[str]:
    """Các chi mà sao đang tọa (all_stars: chi → list sao, CHỈ key 12 chi)."""
    return [chi for chi in CHI_RING if star in (all_stars.get(chi) or [])]


def _eval_condition(cond: dict, ctx: dict) -> bool:
    """ctx: {all_stars: {chi: [sao]}, menh_chi, tu_hoa: [{hoa, star}], hoa_chis: {hoa: chi}}"""
    t = cond["type"]
    all_stars = ctx["all_stars"]

    if t == "star_at_chi":
        return bool(set(_star_chis(cond["star"], all_stars)) & set(cond["chi_in"]))

    if t == "same_palace":
        sets = [set(_star_chis(s, all_stars)) for s in cond["stars"]]
        if any(not s for s in sets):
            return False
        common = set.intersection(*sets)
        return bool(common)

    if t == "same_palace_any":
        base_chis = set(_star_chis(cond["star"], all_stars))
        if not base_chis:
            return False
        for other in cond["any_of"]:
            if base_chis & set(_star_chis(other, all_stars)):
                return True
        return False

    if t == "same_or_opposite":
        a, b = cond["stars"]
        ca = set(_star_chis(a, all_stars))
        cb = set(_star_chis(b, all_stars))
        if not ca or not cb:
            return False
        if ca & cb:
            return True
        opposite_of_a = {CHI_RING[(CHI_RING.index(c) + 6) % 12] for c in ca}
        return bool(opposite_of_a & cb)

    if t == "any":
        return any(_eval_condition(c, ctx) for c in cond["of"])

    if t == "menh_or_than_has":
        return any(cond["star"] in (all_stars.get(ctx.get(k)) or []) for k in ("menh_chi", "than_chi"))

    if t == "menh_than_co_hoa":
        return any(th.get("hoa") in cond["hoa_in"] and th.get("palace_chi") in (ctx.get("menh_chi"), ctx.get("than_chi"))
                   for th in ctx.get("tu_hoa") or [])

    if t in ("star_tu_chinh_has_all", "star_giap_lacks_all"):
        chis = _star_chis(cond["star"], all_stars)
        if not chis:
            return False
        if t == "star_giap_lacks_all":
            i = CHI_RING.index(chis[0])
            ke = {CHI_RING[(i - 1) % 12], CHI_RING[(i + 1) % 12]}
            return not any(set(_star_chis(s, all_stars)) & ke for s in cond["all_of"])
        from .paradigm.to_hop_cung import tam_phuong_tu_chinh
        tu_chinh = set(tam_phuong_tu_chinh(chis[0])["tu_chinh"])
        return all(set(_star_chis(s, all_stars)) & tu_chinh for s in cond["all_of"])

    if t == "menh_has":
        menh = ctx.get("menh_chi")
        return menh is not None and cond["star"] in (all_stars.get(menh) or [])

    if t == "menh_chi_in":
        return ctx.get("menh_chi") in cond["chi_in"]

    if t == "hoa_any":
        for th in ctx.get("tu_hoa") or []:
            if th.get("star") == cond["star"] and th.get("hoa") in cond["hoa_in"]:
                return True
        return False

    if t == "tuan_triet_at_chi":
        # Tuần hoặc Triệt án ngữ tại 1 trong các chi
        tt = set(ctx.get("tuan_chi") or []) | set(ctx.get("triet_chi") or [])
        return bool(tt & set(cond["chi_in"]))

    if t == "tuan_triet_at_star":
        # Sao bị Tuần/Triệt án ngữ (cung sao đó nằm trong vùng tuần/triệt)
        tt = set(ctx.get("tuan_chi") or []) | set(ctx.get("triet_chi") or [])
        return bool(set(_star_chis(cond["star"], all_stars)) & tt)

    if t == "tuan_triet_at_menh":
        return ctx.get("menh_chi") in set(ctx.get("tuan_chi") or []) | set(ctx.get("triet_chi") or [])

    if t == "menh_vo_chinh_dieu":
        menh = ctx.get("menh_chi")
        if menh is None:
            return False
        chinh = ctx.get("chinh_tinh") or {}
        return not (chinh.get(menh) or [])

    if t == "stars_in_menh_tu_chinh":
        # Tất cả các sao đều nằm trong tứ chính (tam phương + xung) của cung Mệnh
        menh = ctx.get("menh_chi")
        if menh is None:
            return False
        from .paradigm.to_hop_cung import tam_phuong_tu_chinh
        tu_chinh = set(tam_phuong_tu_chinh(menh)["tu_chinh"])
        for s in cond["stars"]:
            if not (set(_star_chis(s, all_stars)) & tu_chinh):
                return False
        return True

    if t == "star_level":
        # Trạng thái miếu-hãm của sao tại vị trí thật
        from .cross_school import _mieu_ham_level
        chis = _star_chis(cond["star"], all_stars)
        if not chis:
            return False
        lv = _mieu_ham_level(cond["star"], chis[0])
        return lv in cond["level_in"]

    if t == "star_tu_chinh_has_any":
        # Tứ chính của cung sao X chứa ít nhất 1 sao trong any_of
        from .paradigm.to_hop_cung import tam_phuong_tu_chinh
        for chi in _star_chis(cond["star"], all_stars):
            tu_chinh = set(tam_phuong_tu_chinh(chi)["tu_chinh"])
            for other in cond["any_of"]:
                if set(_star_chis(other, all_stars)) & tu_chinh:
                    return True
        return False

    if t == "star_tu_chinh_lacks_all":
        # Tứ chính của cung sao X KHÔNG chứa sao nào trong all_of (Tại Dã Cô Quân)
        from .paradigm.to_hop_cung import tam_phuong_tu_chinh
        chis = _star_chis(cond["star"], all_stars)
        if not chis:
            return False
        tu_chinh = set(tam_phuong_tu_chinh(chis[0])["tu_chinh"])
        for other in cond["all_of"]:
            if set(_star_chis(other, all_stars)) & tu_chinh:
                return False
        return True

    if t == "hoa_all_in_tu_chinh_of_star":
        # TẤT CẢ các hóa trong hoa_in đóng trong tứ chính của cung sao X
        from .paradigm.to_hop_cung import tam_phuong_tu_chinh
        chis = _star_chis(cond["star"], all_stars)
        if not chis:
            return False
        tu_chinh = set(tam_phuong_tu_chinh(chis[0])["tu_chinh"])
        hoa_chi = {th["hoa"]: th.get("palace_chi") for th in ctx.get("tu_hoa") or []}
        return all(hoa_chi.get(h) in tu_chinh for h in cond["hoa_in"])

    if t == "giap_2_ben":
        # Sao X bị kẹp: 1 cung kề có sao nhóm A, cung kề KIA có sao nhóm B
        # (Hình kỵ giáp ấn / Tài ấm giáp ấn). Nhóm hỗ trợ "__hoa_ky__" =
        # cung kề là nơi đóng của sao hóa Kỵ năm sinh.
        from .paradigm.to_hop_cung import giap_cung
        hoa_ky_chi = next((th.get("palace_chi") for th in ctx.get("tu_hoa") or []
                           if th.get("hoa") == "hoa_ky"), None)

        def _side_has(chi: str, group: list[str]) -> bool:
            for g in group:
                if g == "__hoa_ky__":
                    if chi == hoa_ky_chi:
                        return True
                elif g in (all_stars.get(chi) or []):
                    return True
            return False

        for chi in _star_chis(cond["star"], all_stars):
            left, right = giap_cung(chi)
            if (_side_has(left, cond["ben_a"]) and _side_has(right, cond["ben_b"])) or \
               (_side_has(right, cond["ben_a"]) and _side_has(left, cond["ben_b"])):
                return True
        return False

    if t == "tam_hoa_lien_chau":
        chis = []
        for th in ctx.get("tu_hoa") or []:
            if th.get("hoa") in ("hoa_loc", "hoa_quyen", "hoa_khoa") and th.get("palace_chi"):
                chis.append(CHI_RING.index(th["palace_chi"]))
        if len(set(chis)) != 3:
            return False
        chis = sorted(set(chis))
        # 3 cung liền kề (kể cả vòng qua Hợi-Tý)
        spans = [chis[2] - chis[0], 12 - chis[2] + chis[1], 12 - chis[1] + chis[0]]
        return min(spans) == 2

    raise ValueError(f"loại điều kiện chưa có trong máy: {t}")   # trước 2026-12-23 trả False: hai cách cục im lặng suốt nhiều tháng


# Cách nào «Toàn Thư» quyển 1 có điều kiện rõ thì lấy theo sách (`cach_cuc_sach`), bỏ luật máy tự đặt ở tệp này. Đo 1.200 lá:
# "Đào hoa phạm chủ" luật cũ báo 210 lá, theo sách 33, vì luật cũ tính cả khi hai sao ở cung bất kỳ. slug cũ → mã trong sách.
THEO_SACH = {
    "dao_hoa_pham_chu": "dao_hoa_pham_chu", "quan_than_khanh_hoi": "quan_than_khanh_hoi", "phiem_thuy_dao_hoa": "phiem_thuy_dao_hoa",
    "hoa_tham_cach": "tham_hoa", "linh_tham_cach": "tham_linh", "ma_dau_doi_kiem": "ma_dau_doi_kiem", "phan_boi": "thien_dong_tuat_dinh",
    "thach_trung_an_ngoc": "thach_trung_an_ngoc", "anh_tinh_nhap_mieu": "pha_quan_ty_ngo", "nguyet_lang_thien_mon": "nguyet_lang_thien_mon",
    "minh_chau_xuat_hai": "minh_chau_xuat_hai", "that_sat_trieu_dau": "that_sat_trieu_dau", "loc_ma_giao_tri": "loc_ma_giao_tri",
    "linh_xuong_da_vu": "linh_xuong_da_vu", "co_cu_dong_lam": "co_cu_mao", "vong_ma": "ma_ngo_khong_vong",
    "phong_luu_thai_truong": "phong_luu_thai_truong",
}
# Hai thế này theo định nghĩa ở Trung Châu quyển 2, trang 539 (`khop_la.giap_an`).
THEO_KHOP_LA = {"tai_am_giap_an": "tai_am", "hinh_ky_giap_an": "hinh_ky"}


def cach_theo_sach(la_so: dict) -> list[dict]:
    """Các cách theo điều kiện của sách, dạng dùng chung với `match_named_cach_cucs`. la_so: lá số thô từ `an_sao`."""
    from .cach_cuc_sach import SACH, do_hiem, ghep, loi_doc
    from .ngu_uan import sanitize_public_text
    cu = {ma: next(c for c in load_named_cach_cucs() if c["slug"] == slug) for slug, ma in THEO_SACH.items()}
    return [{"slug": k["ma"], "ten": k["ten"], "loai": "trung_tinh" if k["loai"] == "trung" else k["loai"], "dieu_kien": k["dieu_kien"],
             "aliases": (cu.get(k["ma"]) or {}).get("aliases") or [], "tag": (cu.get(k["ma"]) or {}).get("slug"),
             "loi_sach": sanitize_public_text(str(k["vi"])), "loi_doc": loi_doc(k), "do_hiem": do_hiem(k["tan_suat"]), "nguon": f"{SACH}, trang {k['trang_in']}",
             "bi_pha": k["bi_pha"], "o_cung": k["o_cung"]} for k in ghep(la_so)]


def match_named_cach_cucs(la_so_input: dict, sach: list[dict] | None = None) -> list[dict]:
    """Match cách cục có tên với lá số.

    la_so_input cần: chinh_tinh_per_palace + phu_tinh_per_palace (key 12 chi),
    menh_palace, tu_hoa (list {hoa, star, palace_chi}).
    sach: kết quả `cach_theo_sach` (mặc định lấy `la_so_input["cach_sach"]`). Không có thì các cách trong THEO_SACH để trống,
    không quay về luật cũ.
    """
    from .khop_la import giap_an, la_tu_input
    the_giap = giap_an(la_tu_input(la_so_input))
    # Gộp chính tinh + phụ tinh + vòng sao theo chi (bỏ key chức năng)
    all_stars: dict[str, list[str]] = {}
    for src in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for k, stars in (la_so_input.get(src) or {}).items():
            if k in CHI_RING:
                all_stars.setdefault(k, []).extend(stars)

    chinh_tinh_chi = {
        k: v for k, v in (la_so_input.get("chinh_tinh_per_palace") or {}).items()
        if k in CHI_RING
    }
    ctx = {
        "all_stars": all_stars,
        "chinh_tinh": chinh_tinh_chi,
        "menh_chi": la_so_input.get("menh_palace"),
        "than_chi": la_so_input.get("than_palace"),
        "tu_hoa": la_so_input.get("tu_hoa") or [],
        "tuan_chi": la_so_input.get("tuan_chi") or [],
        "triet_chi": la_so_input.get("triet_chi") or [],
    }

    matched = sorted(sach if sach is not None else la_so_input.get("cach_sach") or [], key=lambda c: c["bi_pha"])
    for cc in load_named_cach_cucs():
        if cc["slug"] in THEO_SACH:
            continue
        if cc["slug"] in THEO_KHOP_LA:
            if THEO_KHOP_LA[cc["slug"]] in the_giap:
                matched.append(cc)
            continue
        rule = cc.get("match_rule")
        if not rule:
            continue
        try:
            if all(_eval_condition(c, ctx) for c in rule):
                matched.append(cc)
        except Exception as exc:
            _log.warning("lỗi xét cách cục %s: %s", cc["slug"], type(exc).__name__)
    return matched


def atoms_for_cach_cuc(slug: str, aliases: list[str], limit_per_school: int = 2, la: dict | None = None) -> dict:
    """Pull atoms về cách cục: ưu tiên tag cach_cuc, bù bằng tên trong text. la: bỏ câu không hợp lá."""
    from .cross_school import SCHOOL_MAP, _fetch_atom_details, _lay_chu
    from .khop_la import hop_cung, yeu_cau_cua_y

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Tag trước, text sau
    name_conds = " OR ".join(
        ["a.subject_identifiers LIKE ?"] +
        ["a.question_text LIKE ?" for _ in aliases] +
        ["a.source_quote LIKE ?" for _ in aliases]
    )
    params = [f'%cach_cuc%{slug}%'] + [f"%{a}%" for a in aliases] * 2
    rows = conn.execute(f"""
        SELECT a.atom_id, c.book_corpus_id, a.confidence
        FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
        WHERE ({name_conds}) AND a.founder_verified >= 0
          AND a.subject_identifiers NOT LIKE '%"anti_paradigm"%'
          AND a.subject_identifiers NOT LIKE '%"quan_diem"%'
        ORDER BY a.confidence DESC, a.atom_id LIMIT 80
    """, params).fetchall()
    if la is not None:
        chu = _lay_chu(conn, [r["atom_id"] for r in rows])
        rows = [r for r in rows if hop_cung(yeu_cau_cua_y(r["atom_id"], chu.get(r["atom_id"], "")), la, None)]

    by_school: dict[str, list[int]] = {}
    for r in rows:
        sc = SCHOOL_MAP.get(r["book_corpus_id"])
        if sc and len(by_school.setdefault(sc, [])) < limit_per_school:
            by_school[sc].append(r["atom_id"])

    schools_atoms = {}
    for sc, ids in by_school.items():
        schools_atoms[sc] = _fetch_atom_details(conn, ids)
    conn.close()
    return {
        "schools": schools_atoms,
        "total_atoms": sum(len(v) for v in schools_atoms.values()),
    }
