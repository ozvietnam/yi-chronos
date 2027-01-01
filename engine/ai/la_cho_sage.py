"""Dữ liệu đưa cho từng sage của hội đồng: đúng lá của môn mình, gọn, đủ (ADR-0028).

Trước 23/12/2026 cả bốn trụ, lá Tử Vi và lá Chiếu Đởm được dồn thành một khối JSON rồi cắt ở 6.000 ký tự. Riêng bốn trụ đã dài 15.000, nên sage
Tử Vi và Chiếu Đởm chưa bao giờ thấy lá của khách và phải tự đặt sao (bài thử: "Kình Dương + Lộc Tồn ở Mệnh", hai sao không bao giờ chung
cung). Các môn gieo quẻ thì không có quẻ nào trong dữ liệu mà vẫn được mời.

Luật: môn nào không dựng được dữ liệu từ giờ sinh thì `cho_sage` trả rỗng, và hội đồng không mời môn ấy.
"""
from __future__ import annotations

import logging
import re
from functools import lru_cache

from core.doi_gio import gio_chuan
from core.loi_kinh import bang as bang_kinh

logger = logging.getLogger(__name__)

CHI_12 = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

# Câu hỏi nhắc chuyện gì thì đọc kỹ cung nào. Xếp theo thứ tự ưu tiên; không khớp gì thì đọc cung Mệnh.
# 26/12/2026: câu "Bao giờ thì tôi giàu" không trúng chữ nào, nên sage đọc cung Mệnh và không được đưa vận đang đi. Thêm chữ người
# ta hay dùng thật ("giàu", "nghèo", "làm ăn", "duyên", "cưới", "bao giờ"…). Không thêm chữ "lương": trùng tên sao Thiên Lương.
_HOI_CUNG = (
    ("Phu Thê", r"tình duyên|duyên|tình cảm|hôn nhân|vợ|chồng|người yêu|yêu đương|lấy ai|kết hôn|cưới|ly hôn|chuyện yêu|bạn đời|độc thân"),
    ("Tài Bạch", r"tiền|tài chính|tài lộc|tài sản|của cải|thu nhập|tăng lương|mức lương|lương bổng|giàu|nghèo|phát tài|làm ăn|đầu tư|vốn|nợ"
                 r"|chi tiêu|buôn bán|kinh doanh"),
    ("Quan Lộc", r"sự nghiệp|công việc|công danh|nghề|đổi việc|chuyển việc|thăng tiến|khởi nghiệp|kinh doanh|sếp"),
    ("Tật Ách", r"sức kh[ỏo][eẻ]|bệnh|thân thể|mệt|mất ngủ"),
    ("Tử Tức", r"con cái|con trai|con gái|sinh con|nuôi con|dạy con|(?:đứa|các) con"),
    ("Phụ Mẫu", r"cha mẹ|bố mẹ|cha tôi|mẹ tôi|bố tôi|học hành|thi cử"),
    ("Huynh Đệ", r"anh em|chị em|anh chị"),
    ("Nô Bộc", r"bạn bè|đồng nghiệp|nhân viên|cộng sự|đối tác|hợp tác"),
    ("Điền Trạch", r"nhà cửa|mua nhà|đất đai|chỗ ở|chuyển nhà"),
    ("Thiên Di", r"đi xa|ra nước ngoài|du học|xuất ngoại|di chuyển|định cư"),
    ("Phúc Đức", r"tâm hồn|bình an|lo âu|nội tâm|phúc|ý nghĩa"),
)
_HOI_THOI = re.compile(r"năm nay|năm tới|năm sau|năm nào|mấy năm|tháng|vận|giai đoạn|thời gian|sắp tới|hiện tại|bây giờ|dạo này|lúc nào|khi nào"
                       r"|bao giờ|chừng nào|bao lâu|tuổi nào|mấy tuổi|tương lai|sau này|mai sau|20\d\d", re.I)


def cung_hoi(cau_hoi: str) -> list[str]:
    """Tối đa hai cung mà câu hỏi nhắm tới."""
    q = (cau_hoi or "").lower()
    ra = [ten for ten, mau in _HOI_CUNG if re.search(rf"(?<!\w)(?:{mau})(?!\w)", q)]
    return (ra or ["Mệnh"])[:2]


# ─── Tử Vi ───────────────────────────────────────────────────────────────────

def _la_doi_chieu(chart: dict) -> dict | None:
    """Lá ở khuôn của bộ đối chiếu câu sách (`khop_la`)."""
    from engine.tu_vi import khop_la
    from engine.tu_vi.from_birth import tuoi_mu
    from engine.tu_vi.la_so_input_builder import build_la_so_input
    ls, sinh = chart.get("tu_vi"), gio_chuan(chart.get("birth_datetime_local"), chart.get("timezone"))
    if not (isinstance(ls, dict) and ls.get("chinh_tinh") and sinh):
        return None
    return khop_la.la_tu_input(build_la_so_input(ls, chart.get("gender") or "nam", birth_year=int(sinh[:4]), age_mu=tuoi_mu(sinh)))


def _bang_tu_vi(ls: dict) -> str:
    from engine.tu_vi.cau_sach import NGHIA_CUNG
    nhom = [ls["chinh_tinh"], ls.get("phu_tinh") or {}, ls.get("sat_tinh") or {}]
    o = {s: v for n in nhom for s, v in n.items()}
    hai_dau = (("Tuần", "tuan"), ("Triệt", "triet"))
    hoa = {sao: h for h, sao in (ls.get("tu_hoa") or {}).items()}
    # Dòng đầu kể tên từng sao bảng chịu trách nhiệm, lấy từ chính các bảng dựng nên nó (ADR-0045, bổ sung). Mỗi lá còn hơn 80 sao nhỏ không
    # nằm ở đây mà mục đọc kỹ bên dưới có câu về chúng, nên không được nói "sao ngoài bảng là không có". Mỗi nhóm một dòng: `bien_tap.bo_hoa_la`
    # giữ câu "X hóa Lộc" khi MỘT dòng dữ liệu có cả tên X lẫn chữ "lộc", nên dòng có "Lộc Tồn" không được chứa sao nào mang được Hóa.
    dong = [f"Sinh năm {ls['year_stem']} {ls['year_branch']} (âm lịch), tháng {ls['lunar_month']}, ngày {ls['lunar_day']}, giờ {ls['hour_branch']}; "
            f"{ls['gender']}. Cung Mệnh ở {ls['menh_branch']}, cung Thân ở {ls['than_branch']}.",
            "12 cung. Bảng ghi đủ vị trí của các sao sau đây, nên sao nào trong số này không ghi ở một cung thì KHÔNG có ở cung ấy:",
            *(f"  · {', '.join(n)}" for n in (*nhom, [t for t, k in hai_dau if ls.get(k)]) if n),
            "Các sao nhỏ khác không ghi trong bảng: chỉ nhắc tới một sao nhỏ khi các phần bên dưới ghi rõ nó ở cung nào."]
    for p in ls["palaces"]:
        b = p["branch_index"]
        sao = [f"{s} hóa {hoa[s]}" if s in hoa else s for s, v in o.items() if v == b]
        them = [t for t, k in hai_dau if b in (ls.get(k) or [])]
        chinh = any(v == b for v in ls["chinh_tinh"].values())
        dong.append(f"- {p['name']} ở {p['branch']} ({NGHIA_CUNG.get(p['name'], '')}{'; cung Thân cũng ở đây' if b == ls['than_index'] else ''}): "
                    + (", ".join(sao + them) or "không có sao") + ("" if chinh else "; không có chính tinh, đọc theo cung đối diện"))
    return "\n".join(dong)


# ─── Lưới chặn câu bản dịch chữ Hán ──────────────────────────────────────────
# Đã chuyển nguồn chuẩn về `engine.tu_vi.bien_tap.han_vuong` (gọi qua `bien_tap.cau_hop(..., ban_han=True)`).
# Giữ lại các tên cũ ở đây để nơi gọi và bài kiểm không đổi giao diện.
from engine.tu_vi.bien_tap import (  # noqa: E402
    _BANG_SAO,
    _HAN_BIET_DANH,
    _HAN_CAT,
    _HAN_SAT,
    _HAN_TAT_DOI,
    _HAN_TAT_DON,
    han_vuong as _han_vuong,
)


def _cau_ban_han(ls: dict, la: dict, cung: str, da_co: str) -> list[str]:
    """Câu trong bản dịch từ chữ Hán của «Toàn Thư» nói đúng sao đang đứng ở cung này. CEO duyệt 23/12/2026: hội đồng ưu tiên bản ấy."""
    from engine.ai.expert_context import _retriever
    from engine.tu_vi import bien_tap
    r = _retriever()
    if r is None:
        return []
    o = next(p["branch_index"] for p in ls["palaces"] if p["name"] == cung)
    ra: list[str] = []
    for sao in [s for s, v in ls["chinh_tinh"].items() if v == o]:
        for a in r.tim_ban_han(f"{sao} cung {cung}", limit=6):
            cau = (a.nguyen_van or "").strip()
            if (sao in cau and cau not in da_co and not any(c in cau or cau in c for c in ra)      # kho có cả câu ngắn lẫn bản dài chứa nó
                    and bien_tap.cau_hop(cau, la, cung=cung, o=o, sao=sao, ban_han=True, la_so=ls) and not _han_vuong(cau, ls, o, sao)):
                ra.append(cau)
    return ra[:2]


def _tu_vi(chart: dict, cau_hoi: str) -> str:
    ls = chart.get("tu_vi")
    if not (isinstance(ls, dict) and ls.get("chinh_tinh") and ls.get("palaces")):
        return ""
    phan = [_bang_tu_vi(ls)]
    sinh, gioi = gio_chuan(chart.get("birth_datetime_local"), chart.get("timezone")), chart.get("gender") or "nam"
    if not sinh:
        return phan[0]
    try:
        from engine.tu_vi import deep_cung
        for ten in cung_hoi(cau_hoi):
            nguon, _ = deep_cung._grounded_block(sinh, gioi, ten)
            nguon = nguon.split("=== NGHĨA CỐ ĐỊNH")[0].strip()
            han = _cau_ban_han(ls, _la_doi_chieu(chart), ten, nguon)
            if nguon or han:
                phan.append(f"=== ĐỌC KỸ CUNG {ten.upper()} (câu hỏi nhắm tới) ===\n" + nguon
                            + ("\n\nCâu «Tử Vi Đẩu Số Toàn Thư», bản dịch từ chữ Hán (được dẫn y nguyên, đọc trước):\n" + "\n".join(f"- {c}" for c in han) if han else ""))
    except Exception as e:  # thiếu kho sách: vẫn còn bảng 12 cung
        logger.warning("la_cho_sage: không lấy được câu sách theo cung: %s", type(e).__name__)
    try:
        from engine.tu_vi import van_han
        from engine.tu_vi.from_birth import nam_am_lich_hien_tai, tuoi_mu
        la, tuoi, nam = _la_doi_chieu(chart), tuoi_mu(sinh), nam_am_lich_hien_tai()
        van = next((d["cycle_index"] for d in ls.get("dai_van") or [] if d["start_age"] <= tuoi <= d["end_age"]), None)
        tang = [("dai_van", {"cycle_index": van})] if van else []          # chưa tới tuổi vào vận đầu thì chưa có
        if _HOI_THOI.search(cau_hoi or ""):
            tang.append(("luu_nien", {"year": nam}))
        for ten, kw in tang:
            blk = van_han.build_block(ls, ten, **kw)
            if blk.get("available") and blk.get("cung_the"):
                phan.append("=== VẬN ĐANG ĐI ===\n" + van_han._nguon_gon(blk, la, ls).split("=== NGHĨA CỐ ĐỊNH")[0].strip())
    except Exception as e:
        logger.warning("la_cho_sage: không tính được vận đang đi: %s", type(e).__name__)
    return "\n\n".join(phan)


# ─── Bát Tự ──────────────────────────────────────────────────────────────────

def _bat_tu(chart: dict, cau_hoi: str) -> str:
    b = chart.get("bat_tu")
    if not (isinstance(b, dict) and (b.get("tu_tru") or {}).get("pillars")):
        return ""
    tru, nghia = b["tu_tru"]["pillars"], b.get("thap_than_meanings") or {}
    ts = (b.get("truong_sinh") or {}).get("pillars") or {}
    gioi = chart.get("gender") or "nam"
    dong, thay = [f"Người hỏi là {gioi}. Bốn trụ (năm và tháng theo tiết khí):"], []
    for k, ten in (("year", "Năm"), ("month", "Tháng"), ("day", "Ngày"), ("hour", "Giờ")):
        t = tru[k]
        an = [f"{x['stem']} ({x['thap_than']})" for x in t.get("hidden_stems_with_thap_than") or []]
        vai = "chính mình (nhật chủ)" if k == "day" else t.get("stem_thap_than") or ""
        thay += [vai, *(x["thap_than"] for x in t.get("hidden_stems_with_thap_than") or [])]
        dong.append(f"- Trụ {ten}: {t['stem']} {t['branch']} ({t['stem_element']}, {t['branch_element']}); can là {vai}; ẩn trong chi: {', '.join(an) or 'không có'}"
                    + (f"; thế {ts[k]['phase']}" if k in ts else ""))
    ngu, dg = b.get("ngu_hanh") or {}, (b.get("ngu_hanh") or {}).get("day_master_assessment") or {}
    if ngu.get("counts"):
        dong.append("Ngũ hành (điểm): " + ", ".join(f"{h} {v}" for h, v in ngu["counts"].items()) + f". Nhật chủ {dg.get('day_master_element', '')}: {dg.get('strength_label', '')}.")
    if (cc := b.get("cach_cuc") or {}).get("cach_name"):
        dong.append(f"Cách cục: {cc['cach_name']}, lấy theo {cc.get('based_on', '')}. {cc.get('essence', '')} {cc.get('favorable', '')}")
    if (dt := b.get("dung_than") or {}).get("dung_than_element"):
        dong.append(f"Dụng thần theo độ mạnh yếu: {dt['dung_than_element']} ({dt.get('dung_than_role_vi', '')})."
                    + (f" Theo khí hậu tháng sinh thì cần {dt['climate_dung_than']} ({dt.get('climate_reason', '')})." if dt.get("climate_dung_than") else "")
                    + (" Hai phép không cùng ý: nêu cả hai, đừng chốt một." if dt.get("strength_climate_agree") is False else ""))
        if (hai := dt.get("cach_doc_thu_hai")):
            dong.append(f"Lá này sách đọc được hai cách: nếu coi nhật chủ là {hai['coi_nhat_chu_la']} thì dụng thần là "
                        f"{hai['dung_than_element']} ({hai.get('dung_than_role_vi', '')}), kỵ thần {hai['ky_than_element']}. "
                        "Nêu cả hai cách đọc, đừng chốt một.")
    if than := b.get("than_sat"):
        dong.append("Thần sát: " + ", ".join(dict.fromkeys(f"{x['name']} (trụ {dict(year='năm', month='tháng', day='ngày', hour='giờ').get(x.get('found_at_pillar'), '?')})" for x in than)) + ".")
    dv = b.get("dai_van") or {}
    for ten, k in (("Vận đang đi", "current_dai_van"), ("Vận kế tiếp", "next_dai_van")):
        if v := dv.get(k):
            dong.append(f"{ten}: {v['stem']} {v['branch']}, tuổi {v['start_age']}–{v['end_age']}.")
    if co := [x for x in dict.fromkeys(thay) if x in nghia]:
        kia = "Nữ" if gioi == "nam" else "Nam"        # "chồng (Nữ)", "vợ chính (Nam)": bỏ phần của giới kia
        dong += ["Nghĩa của các vai:", *(f"- {x}: {re.sub(rf',? ?[^,]*[(]{kia}[)]', '', nghia[x])}" for x in co)]
    ty_le = ((dg.get("do_vuong") or {}) if isinstance(dg, dict) else {}).get("ty_le_phe_minh")
    if isinstance(ty_le, (int, float)) and not isinstance(ty_le, bool) and ty_le >= 80.0:
        try:
            from engine.yi_wiki.strata12 import route_progressive_reading
            from engine.yi_wiki.strata12_grounding import _strip_cjk
            from engine.yi_wiki.strata12_packs import load_all_published_cards

            routed = route_progressive_reading(
                "bat_tu",
                {"school_active": True, "self_party_pct": float(ty_le)},
                load_all_published_cards(school="bat_tu"),
                is_paid_reading=True,
            )
            if routed["tier"] == "TIER_1_12STRATA" and routed["tier1_cards"][0]["is_reversed"]:
                stmt = _strip_cjk(routed["tier1_cards"][0]["active_statement_vi"])
                dong.append(f"Lưu ý nguyên lý cực biên (phe mình {ty_le:g}% >= 80%): {stmt}")
        except Exception as e:
            logger.debug("la_cho_sage _bat_tu strata12 skip: %s", type(e).__name__)
    return "\n".join(dong)


# ─── Chiếu Đởm, Hà Lạc ───────────────────────────────────────────────────────

def _chieu_dom(chart: dict, cau_hoi: str) -> str:
    c = chart.get("chieu_dom")
    if not (isinstance(c, dict) and c.get("stars") and c.get("menh_branch")):
        return ""
    from engine.tu_vi import cdk_noi_tam
    return cdk_noi_tam.nguon(c)


def _ha_lac(chart: dict, cau_hoi: str) -> str:
    h = chart.get("ha_lac")
    if not (isinstance(h, dict) and h.get("tien_thien_quai") and h.get("hau_thien_quai")):
        return ""
    dong = []
    for k, ten in (("tien_thien_quai", "Quẻ Tiên thiên (phần trời cho, đi trước)"), ("hau_thien_quai", "Quẻ Hậu thiên (cách vận hành, đi sau)")):
        q = h[k]
        kinh, nd = bang_kinh()[q["king_wen_index"]], int(q.get("nguyen_duong_line") or 0)
        dong.append(f"{ten}: quẻ {q['name_vi']} ({q['upper_trigram']} trên, {q['lower_trigram']} dưới).")
        dong.append(f"  > Lời quẻ (Kinh Dịch): {kinh['que']['nay']}")
        dong.append(f"  Hào chủ (nguyên đường): hào {nd}.")
        dong.append(f"  > Lời hào (Kinh Dịch): {kinh['hao'][nd]['nay']}")
    if "nam_sinh" in h:                        # Hà Lạc đếm năm sinh là tuổi 1 («Tám chữ Hà Lạc», tr. 40, 43)
        from engine.ha_lac.cast import tuoi_ha_lac
        tuoi = tuoi_ha_lac(h)
    else:
        tuoi = ((chart.get("bat_tu") or {}).get("dai_van") or {}).get("current_age")
    chang = next((x for x in h.get("decade_trajectory") or [] if isinstance(tuoi, int) and x["age_start"] <= tuoi <= x["age_end"]), None)
    if chang:
        q = h["tien_thien_quai" if chang["hexagram"] == "tien" else "hau_thien_quai"]
        loi = bang_kinh()[q["king_wen_index"]]["hao"][int(chang["line_position"])]["nay"]
        dong.append(f"Chặng đang đi: tuổi {chang['age_start']}–{chang['age_end']}, hào {chang['line_position']} của quẻ {q['name_vi']}.\n  > Lời hào: {loi}")
    return "\n".join(dong)


def _mai_hoa(chart: dict, cau_hoi: str) -> str:
    """Quẻ gieo cho đúng câu hỏi này (hermes_service đặt vào khi khách chọn môn Mai Hoa). Không có quẻ thì không có gì để đọc."""
    q = chart.get("mai_hoa")
    if not q:
        return ""
    from engine.yi_wiki.mai_hoa_sach import van_ban
    return f"Quẻ gieo theo lúc hỏi: {q['luc'].replace('T', ' ')} giờ Việt Nam.\n{van_ban(q['bai'])}"


_DUNG = {"tu_vi": _tu_vi, "bat_tu": _bat_tu, "chieu_dom": _chieu_dom, "ha_lac": _ha_lac, "mai_hoa": _mai_hoa}
CAC_MON = tuple(_DUNG)          # Mai Hoa chỉ vào khi khách chọn: hội đồng gieo một quẻ cho câu hỏi ấy (ADR-0044)
VIEC_THEO_CUNG = {"Phu Thê": "hon_nhan", "Tài Bạch": "cau_tai", "Quan Lộc": "cau_danh", "Tật Ách": "benh_tat", "Nô Bộc": "nhan_su", "Điền Trạch": "oc_xa", "Thiên Di": "xuat_hanh"}


def gieo_cho_cau_hoi(cau_hoi: str, luc: str) -> dict:
    """Một câu hỏi, một quẻ: gieo theo giờ đồng hồ lúc khách gửi, đọc theo loại việc mà câu hỏi nhắc tới."""
    from engine.yi_wiki.cast import gieo_luc
    from engine.yi_wiki.mai_hoa_sach import doc_que
    viec = VIEC_THEO_CUNG.get(cung_hoi(cau_hoi)[0], "general")
    return {"luc": luc, "bai": doc_que(gieo_luc(luc), viec=viec)}


def cho_sage(agent_id: str, chart: dict, cau_hoi: str = "") -> str:
    """Bảng dữ liệu cho một sage. Rỗng nghĩa là môn này không có gì để đọc trong `chart`."""
    ham = _DUNG.get(agent_id)
    if not ham or not isinstance(chart, dict):
        return ""
    try:
        from engine.tu_vi.bien_tap import chu_de_chep
        return chu_de_chep(ham(chart, cau_hoi))
    except Exception as e:
        logger.warning("la_cho_sage: %s: %s", agent_id, type(e).__name__)
        return ""


def chon_mon(cau_hoi: str, chart: dict, chi_dinh: list[str] | None = None) -> list[str]:
    """Các môn sẽ lên tiếng, chỉ lấy môn có dữ liệu. Khách chọn thì theo khách; không chọn thì Tử Vi và Bát Tự, thêm môn thứ ba tuỳ câu hỏi."""
    co = [m for m in CAC_MON if cho_sage(m, chart, cau_hoi)]
    if chon := [m for m in chi_dinh or [] if m in co]:
        return chon
    q = (cau_hoi or "").lower()
    ba = "chieu_dom" if re.search(r"nội tâm|cảm xúc|tâm lý|tâm hồn|buồn|cô đơn|lo âu|tính cách", q) else "ha_lac" if re.search(r"cả đời|đường đời|chặng|giai đoạn|vận", q) else ""
    return [m for m in ("tu_vi", "bat_tu", ba) if m in co]
