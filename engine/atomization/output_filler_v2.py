"""OutputFiller v2 — render 3-Layer cho lá số bất kỳ.

3-Layer paradigm (Anh chốt):
- Lớp 1: **Chuyện về anh** — narrative cá nhân hóa
- Lớp 2: **Vì sao** — paradigm warnings explain
- Lớp 3: **Sách cổ nói** — citation 4 hệ phái có agree/disagree

Output: dict structured để render UI hoặc compose LLM prompt.
Em CHƯA wire LLM call ở v2 vì test text-only trước.

Built 2026-06-10 Phase B.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from engine.tu_vi.cross_school import (
    luan_sao_cung, luan_to_hop_cung, detect_paradigm_warnings, SCHOOL_NAMES
)
from engine.tu_vi.viet_names import vi_star, vi_chi, vi_can, vi_palace

_log = logging.getLogger(__name__)


def render_per_palace(palace: str, stars: list[str],
                      phu_tinh: list[str] | None = None,
                      chi: str | None = None, gender: str | None = None,
                      same_stars: set | None = None,
                      tu_chinh_stars: set | None = None, la: dict | None = None) -> dict:
    """Render 1 cung: chính tinh (3 atoms/hệ phái) + phụ tinh/Tứ Hóa (2 atoms/hệ phái).

    chi = vị trí địa chi thật của cung → đối chiếu miếu-hãm (Việc 2).
    gender = giới user → lọc atom khác giới (precision 2026-06-13).
    same_stars/tu_chinh_stars = sao đồng cung / hội chiếu → lọc atom combo (lỗ #6).
    """
    cross_views = {}
    for star in stars:
        cv = luan_sao_cung(star, palace, limit_per_school=3, chi=chi, gender=gender,
                           same_stars=same_stars, tu_chinh_stars=tu_chinh_stars, la=la)
        cross_views[star] = cv
    phu_views = {}
    for star in (phu_tinh or []):
        cv = luan_sao_cung(star, palace, limit_per_school=2, chi=chi, gender=gender,
                           same_stars=same_stars, tu_chinh_stars=tu_chinh_stars, la=la)
        if cv["total_atoms"]:
            phu_views[star] = cv
    # Một câu nhắc hai sao cùng cung sẽ được kéo ra dưới cả hai sao → chỉ giữ lần đầu.
    da_neu: set[int] = set()
    for cv in list(cross_views.values()) + list(phu_views.values()):
        for sc, atoms in cv["schools"].items():
            giu = [a for a in atoms if a["atom_id"] not in da_neu]
            da_neu.update(a["atom_id"] for a in giu)
            cv["schools"][sc] = giu
        cv["schools_present"] = [sc for sc, atoms in cv["schools"].items() if atoms]
        cv["total_atoms"] = sum(len(a) for a in cv["schools"].values())
    phu_views = {s: cv for s, cv in phu_views.items() if cv["total_atoms"]}
    return {
        "palace": palace,
        "stars": stars,
        "phu_tinh": list(phu_views.keys()),
        "cross_views": cross_views,
        "phu_tinh_views": phu_views,
    }


def _them_nguyet_do(per_palace: dict, la_so: dict) -> dict[str, list]:
    """Đặt các ý Nguyệt Đồ đúng lá vào ô của sao mà ý ấy nói tới (ADR-0019). Trả lại mọi ý theo cung, gồm cả ý nói về
    cả cung chứ không về sao nào, để phần "Mười hai cung" dùng."""
    from engine.tu_vi.nguyet_do import PHAI, La, y_theo_cung
    la = La(la_so)
    ra = {}
    for cung in la.cung:
        ra[cung] = y_theo_cung(cung, la)
        o = per_palace.get(cung)
        if not o:
            continue
        for sao, y in ra[cung]:
            cv = o["cross_views"].get(sao) or o["phu_tinh_views"].get(sao)
            if cv is None or len(cv["schools"].get(PHAI) or []) >= 3:
                continue
            cv["schools"].setdefault(PHAI, []).append(y)
            cv["schools_present"] = [sc for sc, ds in cv["schools"].items() if ds]
            cv["total_atoms"] += 1
    return ra


def _them_sach_bang(per_palace: dict, la_so: dict) -> dict[str, list]:
    """Lời các sách đã chép thành bảng điều kiện, đặt lên đầu ô của từng sao: Toàn Thư dịch từ chữ Hán (Mệnh ở quyển 2, ADR-0029; các cung
    kia ở quyển 3, ADR-0030), Tân Biên, và lời Trung Châu quyển 1 (bốn sao đổi tính, ADR-0030; mười hai cung, ADR-0038). Lời nặng không vào đây, để máy viết
    khỏi kể lại; phần "Mười hai cung" nhận đủ và xếp lời nặng vào mục để riêng."""
    from engine.tu_vi.nguyet_do import La
    from engine.tu_vi import hoa_dieu, tan_bien, toan_thu_q1, toan_thu_q3, toan_thu_q3_sau, trung_chau_q1
    from engine.tu_vi.toan_thu_q2 import PHAI, y_menh
    la = La(la_so)
    ra = {"menh": y_menh(la)}
    for cung in toan_thu_q3.DONG:
        ra[cung] = [(s, {**y, "phai": phai, "muon": muon}) for sach, phai in ((toan_thu_q3, PHAI), (tan_bien, tan_bien.PHAI))
                    for muon in (False, True) for s, y in sach.y_cung(la, cung, muon=muon)]
    for cung in ra:
        ra[cung] = [*ra[cung], *((s, {**y, "phai": PHAI}) for sach in (toan_thu_q3_sau.y_the, toan_thu_q1.y_cung) for s, y in sach(la, cung))]
        ra[cung] += [(s, {**y, "phai": trung_chau_q1.PHAI}) for s, y in trung_chau_q1.y_cung(la, cung)]
    for cung, ds in hoa_dieu.cac_y(la_so, la).items():
        ra.setdefault(cung, []).extend((s, {**y, "phai": hoa_dieu.PHAI}) for s, y in ds)
    for cung, ds in ra.items():
        o = per_palace.get(cung) or per_palace.get((la_so.get("fn_to_chi") or {}).get(cung))
        for sao, y in reversed(ds):            # xếp ngược để Toàn Thư đứng đầu ô
            cv = o and (o["cross_views"].get(sao) or o["phu_tinh_views"].get(sao))
            if not cv or y["vi_rieng"] or y.get("muon"):
                continue
            phai = y.get("phai", PHAI)
            cv["schools"] = {phai: [y, *cv["schools"].get(phai, [])], **{k: a for k, a in cv["schools"].items() if k != phai}}
            cv["schools_present"] = [sc for sc, a in cv["schools"].items() if a]
            cv["total_atoms"] += 1
    return ra


TEN_SACH_HAN = {"toan_thu_han": "Toàn Thư", "ham_so": "Hàm Số"}


def _van_theo_sach(van_views: dict, la_so: dict, chi: str) -> list[dict]:
    """Lời Toàn Thư và Hàm Số nói riêng cho sao gặp trong hạn, thêm vào ô của sao; trả về lời nặng để màn hình đặt ở mục riêng."""
    from engine.tu_vi.khop_la import IDX_TO_CHI
    from engine.tu_vi.nguyet_do import La
    from engine.tu_vi.loi_han import cac_loi
    nang = []
    for phai, sao, y in reversed(cac_loi(La(la_so), IDX_TO_CHI.index(chi))):      # xếp ngược để cổ văn đứng đầu ô
        if y["vi_rieng"]:
            nang.insert(0, {"sao": sao, "sach": TEN_SACH_HAN[phai], **y})
            continue
        cv = van_views.setdefault(sao, {"schools": {}, "schools_present": [], "total_atoms": 0})
        cv["schools"] = {phai: [y, *cv["schools"].pop(phai, [])], **cv["schools"]}
        cv["schools_present"] = list(cv["schools"])
        cv["total_atoms"] += 1
    return nang


# Việc 2 — lọc điều kiện miếu-hãm: sách nói "nhập miếu thì X / hãm thì Y",
# phải đối chiếu trạng thái sao THẬT của lá số. KHÔNG xóa atom (giữ đủ 2 vế
# bám sách) — chỉ annotate khớp/lệch + đẩy atom lệch điều kiện xuống cuối.
_MIEU_WORDS = ("nhập miếu", "miếu địa", "miếu vượng", "tại miếu", "đắc địa", "vượng địa")
_HAM_WORDS = ("hãm địa", "lạc hãm", "bị hãm", "cư hãm", "gặp hãm")
_GOOD_LEVELS = ("miếu", "vượng", "đắc")
_BAD_LEVELS = ("hãm", "lạc")


def _build_star_levels(chinh_tinh_per_palace: dict) -> dict[str, dict]:
    """Map sao → {level, palace_chi} từ vị trí chi thật (bảng chỉ phủ 14 chính tinh)."""
    from engine.tu_vi.mieu_vuong_ham import level_at
    from engine.tu_vi.viet_names import vi_star, vi_chi
    from engine.tu_vi.paradigm.to_hop_cung import CHI_RING

    chi_set = set(CHI_RING)
    out: dict[str, dict] = {}
    for chi, stars in (chinh_tinh_per_palace or {}).items():
        if chi not in chi_set:
            continue
        for s in stars:
            lv = level_at(vi_star(s), vi_chi(chi))
            if lv:
                out[s] = {"level": lv, "palace_chi": chi}
    return out


def _annotate_mieu_ham(per_palace: dict, star_levels: dict) -> int:
    """Gắn cờ điều kiện miếu-hãm vào atoms. Returns số atom LỆCH điều kiện."""
    lech = 0
    for v in per_palace.values():
        for star, cv in (v.get("cross_views") or {}).items():
            info = star_levels.get(star)
            if not info:
                continue
            lv = info["level"]
            cv["mieu_ham"] = lv
            is_good = any(g in lv for g in _GOOD_LEVELS)
            is_bad = any(b in lv for b in _BAD_LEVELS)
            if not (is_good or is_bad):
                continue  # bình — không đủ căn cứ phán khớp/lệch
            for atoms in (cv.get("schools") or {}).values():
                for a in atoms:
                    text = f"{a.get('question_text', '')} {a.get('source_quote', '')}".lower()
                    cond = ("mieu" if any(w in text for w in _MIEU_WORDS)
                            else "ham" if any(w in text for w in _HAM_WORDS) else None)
                    if cond is None:
                        continue
                    khop = (cond == "mieu") == is_good
                    a["dieu_kien"] = cond
                    a["dieu_kien_khop"] = khop
                    if not khop:
                        lech += 1
                        a["dieu_kien_note"] = (
                            f"Sách nói điều kiện {'nhập miếu/đắc' if cond == 'mieu' else 'hãm địa'} "
                            f"— sao trong lá số này đang {lv}"
                        )
                atoms.sort(key=lambda a: a.get("dieu_kien_khop") is False)
    return lech


# Nghĩa thường ngày của tên cung — chỉ là dịch tên, không phải lời luận.
_CUNG_LA_GI = {
    "menh": "con người mình", "phu_mau": "cha mẹ", "phuc_duc": "phúc phần, đời sống tinh thần",
    "dien_trach": "nhà cửa", "quan_loc": "công việc", "no_boc": "bạn bè, người làm cùng",
    "thien_di": "ra ngoài, giao tiếp", "tat_ach": "sức khỏe", "tai_bach": "tiền bạc", "tu_tuc": "con cái",
    "phu_the": "vợ chồng", "huynh_de": "anh chị em",
}
_HOA_VI = {
    "hoa_loc": "tăng thuận lợi",
    "hoa_quyen": "tăng chủ động",
    "hoa_khoa": "tăng hỗ trợ",
    "hoa_ky": "dễ vướng bận",
}


def _ten_cung_lop1(fn: str | None) -> str:
    """Hiển thị tên cung thân thiện trên Lớp 1 (tránh từ phong kiến 'Nô Bộc')."""
    if fn == "no_boc":
        return "Cộng sự"
    return vi_palace(fn)


def _loi_mo_dau(la_so: dict, xung: str) -> str:
    """Lớp 1 — bản đồ lá số bằng lời thường: Mệnh ở đâu, có sao gì, ba cung chiếu về, Tứ Hóa, đang ở vận nào.

    Chỉ nêu CẤU TRÚC của lá (điều máy tính ra được), không luận tốt xấu. Trước 22/12 chỗ này là ba dòng
    thuật ngữ của một phái ("Bậc tuổi 2: Can = Chi…", "KHÔNG thuộc tam hợp… → không hưởng Lộc Tồn") — khách
    đọc không hiểu, và giọng phán. Ba ghi chú đó vẫn còn ở mục ghi chú của lớp 2, có tên sách đi kèm.
    """
    x = xung.lower()
    ct = la_so.get("chinh_tinh_per_palace") or {}
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi_to_fn = {c: f for f, c in fn_to_chi.items()}

    def sao_o(chi: str | None) -> str:
        ds = [vi_star(s) for s in (ct.get(chi) or [])] if chi else []
        return ", ".join(ds) if ds else "không có chính tinh"

    dong = [f"## Chuyện về {x}", "",
            f"{xung} sinh năm {vi_can(la_so['can'])} {vi_chi(la_so['chi'])} (tính theo năm âm lịch). "
            "Lá số Tử Vi xếp các sao vào 12 cung; mỗi cung nói về một mặt của đời sống."]
    la_tre_em_0060 = False
    try:
        from engine.tinh_hoa.lens_0060 import xac_dinh_thau_kinh
        tk = xac_dinh_thau_kinh(la_so)
        la_tre_em_0060 = bool(tk.get("la_tre_em") or (tk.get("co_du_lieu_tuoi") and (tk.get("tuoi_mu") or 0) < 18))
        if tk.get("co_du_lieu_tuoi"):
            chu_xung = tk["xung_ho"] if tk["nhom_tuoi"] == "chung" else x
            dong += ["", f"**Góc đọc riêng cho {chu_xung} ({tk['khoang_tuoi']}, {tk['ten_giai_doan']}):**"]
            dong += [f"- {d}" for d in tk["ba_diem_cham"]]
            dong += ["", f"**Năm {tk['nam_am_xem']} {tk['nam_xem']}:** {tk['loi_ich_2027']}"]
            dong += [f"**Một việc áp dụng ngay tuần này:** {tk['nuoc_di_tuan_nay']}"]
    except Exception as exc:
        _log.warning("lỗi dựng thấu kính decisions/0060 ở lớp 1 (%s)", type(exc).__name__)
    try:
        if la_so.get("career_context") and not la_tre_em_0060:
            from engine.tinh_hoa.career_inner_world import dich_noi_tam_nghe
            nghe = dich_noi_tam_nghe(la_so.get("career_context"), la_so)
            if nghe:
                dong += ["", f"**Góc nghề đang làm:** {nghe['loi_dich_lop_1']}"]
                dong += [f"**Một việc nghề tuần này:** {nghe['nuoc_di_nghe_tuan_nay']}"]
    except Exception as exc:
        _log.warning("lỗi dịch cầu nối nghề nghiệp decisions/0062 ở lớp 1 (%s)", type(exc).__name__)
    try:
        if la_so.get("numerology_context"):
            from engine.tinh_hoa.menh_numerology_resonance import giao_thoa_menh_than_so
            gt = giao_thoa_menh_than_so(
                la_so.get("numerology_context"),
                la_so,
                career_context=la_so.get("career_context"),
                la_tre_em=la_tre_em_0060,
            )
            if gt:
                dong += ["", f"**Giao thoa Chủ tinh Mệnh × Khát Tâm/Nhân Cách:** {gt['loi_giao_thoa_lop_1']}"]
                dong += [f"**Điểm cân bằng trong–ngoài tuần này:** {gt['nuoc_di_can_bang']}"]
    except Exception as exc:
        _log.warning("lỗi giao thoa Mệnh × Thần Số decisions/0063 ở lớp 1 (%s)", type(exc).__name__)
    menh, than = la_so.get("menh_palace"), la_so.get("than_palace")
    if menh:
        cau = f"**Cung Mệnh** ({_CUNG_LA_GI['menh']}) ở {vi_chi(menh)}: {sao_o(menh)}."
        if than and than == menh:
            cau += " **Cung Thân** cũng nằm ở đó — Mệnh và Thân cùng một cung."
        elif than:
            ten = chi_to_fn.get(than)
            cau += (f" **Cung Thân** nằm ở {vi_chi(than)}"
                    + (f", trùng với cung {_ten_cung_lop1(ten)} ({_CUNG_LA_GI.get(ten, '')})" if ten else "")
                    + f": {sao_o(than)}.")
        dong += ["", cau]
    ba = [(f, fn_to_chi.get(f)) for f in ("tai_bach", "quan_loc", "thien_di") if fn_to_chi.get(f)]
    if ba:
        dong += ["", "**Ba mặt đời sống luôn nhìn về bản thân** (phải đọc liền mạch cùng nhau):"]
        dong += [f"- {vi_palace(f)} ({_CUNG_LA_GI[f]}) ở {vi_chi(c)}: {sao_o(c)}" for f, c in ba]
    hoa = [h for h in (la_so.get("tu_hoa") or []) if isinstance(h, dict) and h.get("star")]
    if hoa:
        ds = [f"{vi_star(h['star'])} {_HOA_VI.get(h.get('hoa'), h.get('hoa'))}"
              + (f" (ở cung {_ten_cung_lop1(h['palace_fn'])})" if h.get("palace_fn") else "") for h in hoa]
        dong += ["", f"**Bốn sắc thái đổi tính theo năm sinh** (năm {vi_can(la_so['can'])}): " + "; ".join(ds) + "."]
    dv = la_so.get("dai_van_hien_tai") or {}
    if dv.get("start_age") is not None and dv.get("age_mu"):
        cung = dv.get("fn") or chi_to_fn.get(dv.get("chi"))
        dong += ["", f"**Hiện nay** {x} {dv['age_mu']} tuổi (tuổi âm), đang ở đại vận {dv['start_age']}–{dv['end_age']} tuổi"
                 + (f", đi qua cung {_ten_cung_lop1(cung)} ({_CUNG_LA_GI.get(cung, '')})" if cung else "")
                 + (f" ở {vi_chi(dv['chi'])}" if dv.get("chi") else "") + "."]
    dong += ["", f"Lá số cho biết phần trời cho. Dùng phần đó thế nào là việc của {x} — các phần dưới để {x} soi lại mình, "
             "không phải để đoán trước chuyện sẽ xảy ra."]
    return "\n".join(dong)


def render_3_layer(la_so: dict) -> dict:
    """Main entry — render 3-Layer cho cả lá số.

    Args:
        la_so: dict (xem schema trong cross_school.detect_paradigm_warnings)

    Returns:
        {
          "lop_1_chuyen_ve_anh": text (narrative tổng)
          "lop_2_vi_sao": text (paradigm explain)
          "lop_3_sach_co": dict (per palace cross-school)
          "warnings": list (paradigm warnings)
          "metadata": {...}
        }
    """
    # Paradigm warnings
    warnings = detect_paradigm_warnings(la_so)

    # Render per palace (chính tinh + phụ tinh/sát tinh/Tứ Hóa cùng cung)
    # fn_to_chi: cung chức năng → chi thật, để đối chiếu miếu-hãm
    from engine.tu_vi.paradigm.to_hop_cung import CHI_RING as _CHI_RING
    fn_to_chi = la_so.get("fn_to_chi") or {}
    phu_map = la_so.get("phu_tinh_per_palace") or {}

    def _chi_of(palace: str) -> str | None:
        return palace if palace in _CHI_RING else fn_to_chi.get(palace)

    # Sao đồng cung + hội chiếu của mỗi chi → lọc atom combo (lỗ #6)
    from engine.tu_vi.paradigm.to_hop_cung import to_hop_cung as _to_hop
    ct_chi = {k: v for k, v in (la_so.get("chinh_tinh_per_palace") or {}).items() if k in _CHI_RING}
    for k, v in (phu_map or {}).items():
        if k in _CHI_RING:
            ct_chi.setdefault(k, [])
            ct_chi[k] = list(ct_chi[k]) + list(v)

    def _star_sets(palace: str):
        chi = _chi_of(palace)
        if not chi:
            return None, None
        same = set(ct_chi.get(chi) or [])
        try:
            tc = set(_to_hop(chi, ct_chi)["hoi_chieu_stars"])
        except Exception:
            tc = same
        return same, tc

    gender = la_so.get("gender")  # "M" | "F"
    from engine.tu_vi.khop_la import la_tu_input
    la_may = la_tu_input(la_so)  # lá số dạng máy đối chiếu câu sách (ADR-0010)
    per_palace = {}
    for palace, stars in (la_so.get("chinh_tinh_per_palace") or {}).items():
        if stars:
            same, tc = _star_sets(palace)
            per_palace[palace] = render_per_palace(
                palace, stars, phu_map.get(palace), chi=_chi_of(palace), gender=gender,
                same_stars=same, tu_chinh_stars=tc, la=la_may)
    # Cung chỉ có phụ tinh (vô chính diệu) vẫn render phần phụ tinh
    for palace, pstars in phu_map.items():
        if palace not in per_palace and pstars:
            same, tc = _star_sets(palace)
            per_palace[palace] = render_per_palace(
                palace, [], pstars, chi=_chi_of(palace), gender=gender,
                same_stars=same, tu_chinh_stars=tc, la=la_may)

    try:
        nguyet_do = _them_nguyet_do(per_palace, la_so)
    except Exception as exc:  # một phái hỏng thì các phái khác vẫn phải hiện
        _log.warning("lỗi nối bộ Nguyệt Đồ: %s", type(exc).__name__)
        nguyet_do = {}
    try:
        sach_bang = _them_sach_bang(per_palace, la_so)
    except Exception as exc:
        _log.warning("lỗi nối các sách đã chép thành bảng: %s", type(exc).__name__)
        sach_bang = {}

    # Việc 2 — đối chiếu miếu-hãm: annotate atoms khớp/lệch điều kiện
    star_levels = _build_star_levels(la_so.get("chinh_tinh_per_palace") or {})
    lech_count = _annotate_mieu_ham(per_palace, star_levels)

    # Tổ hợp cung (việc D — tam phương tứ chính / giáp / mượn sao).
    # Chỉ tính cho key là 12 chi (key chức năng menh/tai_bach không có vị trí vòng).
    from engine.tu_vi.paradigm.to_hop_cung import CHI_RING
    ct = la_so.get("chinh_tinh_per_palace") or {}
    # Mỗi câu tổ hợp chỉ nêu MỘT lần trên cả lá: cung Mệnh chọn trước, rồi đi tiếp theo vòng.
    thu_tu = list(CHI_RING)
    menh_chi_ = la_so.get("menh_palace")
    if menh_chi_ in thu_tu:
        i_ = thu_tu.index(menh_chi_)
        thu_tu = thu_tu[i_:] + thu_tu[:i_]
    da_neu_to_hop: set[int] = set()
    to_hop_tam = {}
    for chi in thu_tu:
        if chi not in per_palace:
            continue
        try:
            th_ = luan_to_hop_cung(chi, ct, bo_qua=da_neu_to_hop, la=la_may)
        except Exception:
            continue  # tổ hợp là lớp bổ sung — lỗi không được chặn render chính
        for atoms_ in th_["schools"].values():
            da_neu_to_hop.update(a["atom_id"] for a in atoms_)
        to_hop_tam[chi] = th_
    to_hop_per_palace = {chi: to_hop_tam[chi] for chi in CHI_RING if chi in to_hop_tam}

    # ADR-0010: gom mã các câu đã bỏ (một câu có thể bị bỏ ở nhiều cung → đếm không trùng), rồi gỡ khỏi kết quả.
    bo_kk: set[int] = set()
    bo_tv: set[int] = set()
    bo_th: set[int] = set()
    for v_ in per_palace.values():
        for nhom_ in ("cross_views", "phu_tinh_views"):
            for cv_ in (v_.get(nhom_) or {}).values():
                ma_ = (cv_.get("da_loc") or {}).pop("ma", None) or {}
                bo_kk.update(ma_.get("khong_khop") or [])
                bo_tv.update(ma_.get("tuy_van") or [])
    for th_ in to_hop_per_palace.values():
        bo_th.update(th_.pop("da_loc_ma", None) or [])

    # Compose lớp 1 (narrative tổng — simple template)
    nhan_cung_warnings = [w for w in warnings if w["type"] == "nhan_cung"]

    xung = "Chị" if la_so.get("gender") == "F" else "Anh"
    lop_1 = _loi_mo_dau(la_so, xung)

    # Compose lớp 2
    lop_2_parts = ["## Vì sao\n"]
    if nhan_cung_warnings:
        lop_2_parts.append(
            f"**Nhàn cung** — sách Tử Vi Đẩu Số Toàn Thư (quyển 2) ghi "
            f"{len(nhan_cung_warnings)} chính tinh của lá số này đứng ở «nhàn cung», "
            f"bản Vũ Tài Lục giải là «thất vị» (sao không ở đúng chỗ của mình):\n"
        )
        for w in nhan_cung_warnings:
            lv = (star_levels.get(w["star"]) or {})
            kem = (f" (bảng độ sáng đang dùng ghi: {lv['level']})"
                   if lv.get("palace_chi") == w["palace"] and lv.get("level") else "")
            lop_2_parts.append(f"- **{vi_star(w['star'])}** ở **{vi_chi(w['palace'])}**{kem}")
        lop_2_parts.append(
            "\nĐây là ghi nhận của một bản sách. Nên đọc cùng độ sáng và các sao hội chiếu, "
            "không kết luận riêng từ dòng này."
        )
    else:
        lop_2_parts.append("Không có chính tinh nào đứng ở nhàn cung (theo bảng 8 sao của Toàn Thư).")
    lop_2 = "\n".join(lop_2_parts)

    # Việc 3 — đại vận hiện tại (BIẾN): cung vận = "Mệnh của 10 năm" → pull atoms
    # sao tọa cung vận luận như Mệnh + đối chiếu miếu-hãm tại cung vận.
    # Phú Thái Vi: "Cẩu hoặc bất sát kỳ cơ, cánh vong kỳ biến, tắc số chi tạo hóa viễn hĩ."
    dai_van_view = None
    dv = la_so.get("dai_van_hien_tai")
    if dv:
        from engine.tu_vi.mieu_vuong_ham import level_at
        from engine.tu_vi.viet_names import vi_star as _vs, vi_chi as _vc
        from engine.tu_vi.paradigm.to_hop_cung import muon_sao as _muon_sao
        # Cung vận vô chính diệu → mượn sao đối cung (phép tá tinh, việc B)
        van_stars = list(dv.get("stars") or [])
        muon_info = None
        if not van_stars:
            m = _muon_sao(dv["chi"], la_so.get("chinh_tinh_per_palace") or {})
            if m["vo_chinh_dieu"] and m["stars"]:
                van_stars = m["stars"]
                muon_info = m
        dv = {**dv, "stars": van_stars, "muon_sao": muon_info}
        van_views = {}
        for star in van_stars:
            cv = luan_sao_cung(star, "menh", limit_per_school=2, la=la_may, giu_cau_van=True)
            if cv["total_atoms"]:
                lv = level_at(_vs(star), _vc(dv["chi"]))
                if lv:
                    cv["mieu_ham"] = lv
                van_views[star] = cv
        loi_nang = []
        try:
            loi_nang = _van_theo_sach(van_views, la_so, dv["chi"])
        except Exception as exc:
            _log.warning("lỗi nối lời sách về hạn: %s", type(exc).__name__)
        dai_van_view = {
            **dv,
            "loi_nang": loi_nang,
            "cross_views": van_views,
            "total_atoms": sum(cv["total_atoms"] for cv in van_views.values()),
            "vo_chinh_dieu": muon_info is not None,
            "citation": ("Phú Thái Vi: 'quên biến hóa thì tạo hóa của số vuột mất' — "
                         "cung đại vận luận như Mệnh tạm trong 10 năm; "
                         "'Chư tinh cát phùng hung dã cát, chư tinh hung phùng cát dã hung'"),
        }

    # Cách cục CÓ TÊN RIÊNG (truy quét thuật ngữ 2026-06-11) — match rule chính xác
    cach_cuc_named = []
    try:
        from engine.tu_vi.cach_cuc_named import match_named_cach_cucs, atoms_for_cach_cuc
        for cc in match_named_cach_cucs(la_so):
            atoms = (atoms_for_cach_cuc(cc.get("tag") or cc["slug"], cc["aliases"], la=la_may)
                     if cc["aliases"] else {"schools": {}, "total_atoms": 0})
            cach_cuc_named.append({
                "slug": cc["slug"], "ten": cc["ten"], "loai": cc["loai"],
                "dieu_kien": cc["dieu_kien"], "aliases": cc["aliases"],
                **{k: cc[k] for k in ("loi_sach", "loi_doc", "do_hiem", "nguon", "di_biet", "bi_pha") if k in cc},
                **atoms,
            })
    except Exception as exc:  # lớp bổ sung: không chặn render chính, nhưng phải để lại dấu
        _log.warning("lỗi lấy cách cục có tên: %s", type(exc).__name__)

    # Bộ phụ tinh + THẾ (đồng/giáp/hội/xung chiếu) cho 12 cung — Anh chốt 2026-06-13
    bo_phu_tinh_per_palace = {}
    try:
        from engine.tu_vi.bo_phu_tinh import luan_bo_phu_tinh, build_all_stars, atoms_for_bo, BO_PHU_TINH
        _all_stars = build_all_stars(la_so)
        _bo_map = {b[0]: (b[1], b[2]) for b in BO_PHU_TINH}
        menh_chi = la_so.get("menh_palace")
        for chi in _CHI_RING:
            bos = luan_bo_phu_tinh(chi, _all_stars)
            if not bos:
                continue
            # Pull atoms cho cung Mệnh (để feed narrative + hiển thị sâu)
            if chi == menh_chi:
                for bo in bos[:5]:
                    a, b = _bo_map[bo["slug"]]
                    bo.update(atoms_for_bo(a, b, la=la_may, chi=chi, the=bo["the"]))
            bo_phu_tinh_per_palace[chi] = bos
    except Exception as exc:
        _log.warning("lỗi lấy bộ phụ tinh: %s", type(exc).__name__)

    # Compose lớp 3 (per palace cross-school + tổ hợp cung)
    lop_3 = {
        "per_palace": per_palace,
        "to_hop_per_palace": to_hop_per_palace,
        "cach_cuc_named": cach_cuc_named,
        "bo_phu_tinh_per_palace": bo_phu_tinh_per_palace,
        "dai_van_hien_tai": dai_van_view,
        "schools_summary": {
            sc_code: SCHOOL_NAMES[sc_code]
            for sc_code in SCHOOL_NAMES
        }
    }

    # Phần đọc chính theo 12 cung, bằng lời thường (ADR-0017). Hỏng thì phần dẫn chứng bên dưới vẫn còn.
    try:
        from engine.tinh_hoa.doc_cung import muoi_hai_cung
        muoi_hai = muoi_hai_cung(per_palace, la_so, la_may, nguyet_do, sach_bang)
    except Exception as exc:
        _log.warning("lỗi dựng phần mười hai cung: %s", type(exc).__name__)
        muoi_hai = []

    # 4 thẻ kết quả đời thường tức thì ở đầu trang (0đ LLM, không phá hợp đồng cũ)
    try:
        from engine.tinh_hoa.tom_tat_doi_thuong import dung_tom_tat
        tom_tat = dung_tom_tat(la_so, muoi_hai)
    except Exception as exc:
        _log.warning("lỗi dựng 4 thẻ tóm tắt đời thường: %s", type(exc).__name__)
        tom_tat = None

    return {
        "muoi_hai_cung": muoi_hai,
        "tom_tat_doi_thuong": tom_tat,
        "lop_1_chuyen_ve_anh": lop_1,
        "lop_2_vi_sao": lop_2,
        "lop_3_sach_co": lop_3,
        "star_levels": star_levels,
        "warnings": warnings,
        "metadata": {
            "atoms_pulled": sum(
                v["cross_views"][s]["total_atoms"]
                for v in per_palace.values()
                for s in v["stars"]
            ),
            "to_hop_atoms": sum(v["total_atoms"] for v in to_hop_per_palace.values()),
            "dieu_kien_lech_atoms": lech_count,
            # ADR-0010: số câu (không đếm trùng) máy đã bỏ vì nói về cấu hình lá này không có / nói theo năm-vận.
            "cau_bo_khong_khop": len(bo_kk),
            "cau_bo_theo_van": len(bo_tv),
            "cau_to_hop_bo": len(bo_th),
            "phu_tinh_atoms": sum(
                cv["total_atoms"]
                for v in per_palace.values()
                for cv in v.get("phu_tinh_views", {}).values()
            ),
            "schools_count": len({sc for v in per_palace.values() for nhom in ("cross_views", "phu_tinh_views")
                                  for cv in (v.get(nhom) or {}).values() for sc in cv.get("schools_present") or []}),
        }
    }


if __name__ == "__main__":

    # E2E test với lá số founder
    la_so_founder = {
        "can": "mau",
        "chi": "thin",
        "menh_palace": "ty",
        "than_palace": "than",
        "cuc": "thuy_nhi_cuc",
        "gender": "M",
        "chinh_tinh_per_palace": {
            "ty": ["thien_dong"],          # Cung Mệnh
            "than": ["vu_khuc"],            # Cung Thân
            "thin": ["tu_vi"],
            "hoi": ["thien_co"],
            "dau": ["thai_am"],
        }
    }

    out = render_3_layer(la_so_founder)
    print("===== OUTPUT FILLER V2 — FOUNDER TEST =====\n")
    print(out["lop_1_chuyen_ve_anh"])
    print()
    print(out["lop_2_vi_sao"])
    print()
    print(f"--- Metadata ---")
    print(f"Atoms pulled: {out['metadata']['atoms_pulled']}")
    print(f"Schools: {out['metadata']['schools_count']}")
    print()
    print(f"--- Per palace cross-school view ---")
    for p, data in out["lop_3_sach_co"]["per_palace"].items():
        for s, cv in data["cross_views"].items():
            print(f"  {s} × {p}: {cv['total_atoms']} atoms ({len(cv['schools_present'])} schools)")
            for sc, atoms in cv["schools"].items():
                if atoms:
                    sample = atoms[0]
                    quote = (sample["source_quote"] or "")[:80]
                    print(f"    [{sc}] {quote}...")
