"""Đàm Liên luận lá số sinh cá nhân — paradigm cụ thể CHẠM user.

Workflow: Cast bàn KMDG tại khoảnh khắc sinh user → analyze 9 cung →
identify pattern Đàm Liên đặc thù tác động → emit list of insights với
verbatim quote + paradigm + life application.

Paradigm: KMDG truyền thống dùng cast "now" cho task cụ thể. Bàn SINH (snapshot
khoảnh khắc ra đời) là Tử Vi paradigm. Đây là CROSS-PARADIGM: dùng KMDG đọc
cấu trúc năng lượng thời-không tại lúc user ra đời, theo Iron Rule #4 "đọc
đồng dạng" — không phải predict đời, là quan-sát structural pattern.

Source: Đàm Liên Chương I phần IV-V (pages 36-50) + Iron Rule #4/#6.
"""

from datetime import date

from .constants import (
    CAN_NGU_HANH,
    CAN_VN,
    CHI_VN,
    CUNG_DIRECTION,
    CUNG_NGU_HANH,
    CUNG_VN,
    MON_NGU_HANH,
    MON_VN,
    TAM_KY_FULL_NAME,
    THAN_VN,
    TIET_KHI_VN,
    TINH_NGU_HANH,
    TINH_VN,
)


def _cell_rating_score(cat_hung: str) -> int:
    return {"đại cát": 2, "cát": 1, "trung bình": 0, "hung": -1, "đại hung": -2}.get(cat_hung or "", 0)


def _summarize_palace(cung_vn: str, mon: dict, tinh: dict, than: dict) -> tuple[int, str]:
    m = mon.get(cung_vn, {})
    ti = tinh.get(cung_vn, {})
    th = than.get(cung_vn, {})
    parts = [p for p in (m.get("mon_vn"), ti.get("tinh_vn"), th.get("than_vn")) if p]
    score = (
        _cell_rating_score(m.get("cat_hung", ""))
        + _cell_rating_score(ti.get("cat_hung", ""))
        + _cell_rating_score(th.get("cat_hung", ""))
    )
    return score, (" + ".join(parts) if parts else "chưa có dữ liệu")


def _lookup_by_cung(items):
    """Build dict {cung_vn: cell} for fast lookup."""
    return {c.get("cung_vn", ""): c for c in (items or []) if isinstance(c, dict)}


def interpret_personal_chart(
    state: dict,
    *,
    birth_year: int | None = None,
    cross_context: dict | None = None,
) -> list[dict]:
    """Đọc bàn KMDG sinh user theo Đàm Liên, return list of insights.

    Args:
        state: ky_mon_state output từ cast()
        birth_year: tùy chọn năm sinh thật (ưu tiên hơn `state["input"]["year"]`)
        cross_context: tùy chọn dữ liệu liên môn thật (`tu_vi`, `bat_tu`, `kinh_dich`);
            mặc định None (không gắn cứng dữ liệu mẫu của bất kỳ cá nhân nào).

    Returns:
        List of insight dicts:
        {
            "id": short_id,
            "title": Việt title,
            "cung": vị trí cung,
            "category": cát|hung|trung|paradox,
            "dam_lien_quote": verbatim Đàm Liên,
            "elements": list of (label, value) tuples cho UI display,
            "paradigm": Iron Rule #4 đọc đồng dạng — em interpret,
            "life_application": modern translation cho user thực hành,
        }
    """
    insights = []
    thien = _lookup_by_cung(state.get("thien_ban", []))
    dia = _lookup_by_cung(state.get("dia_ban", []))
    mon = _lookup_by_cung(state.get("mon", []))
    tinh = _lookup_by_cung(state.get("tinh", []))
    than = _lookup_by_cung(state.get("than", []))

    cach_cuc_list = state.get("cach_cuc_detected") or []
    cach_cuc_names = {cc.get("name") for cc in cach_cuc_list if isinstance(cc, dict)}

    # ─── Insight 1: Hình Cách detected (đại hung cách cục) ───
    if "Hình Cách" in cach_cuc_names:
        hc_cell = next((c for c in cach_cuc_list if isinstance(c, dict) and c.get("name") == "Hình Cách"), {})
        cung_hc_zh = hc_cell.get("cung_phat_hien", "")
        cung_hc = CUNG_VN.get(cung_hc_zh, cung_hc_zh)  # map zh → vn
        insights.append({
            "id": "hinh_cach",
            "title": f"⚔️ Hình Cách (đại hung) — sinh trong khoảnh khắc khởi binh cực hung",
            "cung": cung_hc,
            "category": "hung",
            "dam_lien_quote": "Hình Cách: Thiên Bàn Lục Canh, Địa Bàn Lục Kỷ. Khởi binh cực hung, xuất hành gặp nhiều khó khăn cản trở, muôn việc đều không tốt. (Đàm Liên tr. 50)",
            "elements": [
                ("Cung phát hiện", cung_hc),
                ("Thiên Bàn", "Canh"),
                ("Địa Bàn", "Kỷ"),
            ],
            "paradigm": (
                "Bạn sinh ra trong khoảnh khắc cung "
                f"{cung_hc} mang khí 'khởi binh cực hung'. Đây là một trong những "
                "hung cách nặng nhất Kỳ Môn. Không dự đoán đời bạn — đây là cấu trúc "
                "năng lượng thời-không tại lúc bạn ra đời. Đọc đồng dạng: hướng "
                f"{cung_hc} là điểm không nên 'khởi binh' (hành động lớn) của bạn."
            ),
            "life_application": (
                "Khi cần quyết định hành động lớn (khởi nghiệp / mở rộng mạo hiểm), "
                f"nên thận trọng với hướng {cung_hc} khi gặp Hình Cách trên bàn hiện hành. "
                "Đọc đồng dạng theo tinh, môn, thần cùng cung để chọn cách phối hợp an toàn "
                "thay vì hành động đơn độc."
            ),
        })

    # ─── Insight 2: 2 Tam Kỳ cùng 1 cung (rare auspicious pattern) ───
    TAM_KY_ZHS = {"乙", "丙", "丁"}
    for cung_vn, t_cell in thien.items():
        d_cell = dia.get(cung_vn, {})
        thien_can = t_cell.get("can_zh", "")
        dia_can = d_cell.get("can_zh", "")
        if thien_can in TAM_KY_ZHS and dia_can in TAM_KY_ZHS and thien_can != dia_can:
            tam_ky_names = {"乙": "Nhật kỳ", "丙": "Nguyệt kỳ", "丁": "Tinh kỳ"}
            mon_cell = mon.get(cung_vn, {})
            insights.append({
                "id": f"hai_tam_ky_{cung_vn}",
                "title": f"☀️🌙 Hai Tam Kỳ hội tụ — Cung {cung_vn} là điểm tỏa sáng đặc thù",
                "cung": cung_vn,
                "category": "đại cát",
                "dam_lien_quote": (
                    "Tam Kỳ = 3 thiên thể sáng (Nhật/Nguyệt/Tinh kỳ). "
                    "Khi 2 Tam Kỳ hội tụ cùng 1 cung trên Thiên + Địa Bàn — cấu trúc "
                    "ánh sáng đặc thù, hiếm. Cộng Khai môn (Tứ thông bát đạt — may "
                    "mắn mọi đường) thành CÁT KÉP. (Đàm Liên tr. 38, 41)"
                ),
                "elements": [
                    ("Cung", cung_vn),
                    ("Thiên Bàn", f"{tam_ky_names.get(thien_can, thien_can)}"),
                    ("Địa Bàn", f"{tam_ky_names.get(dia_can, dia_can)}"),
                    ("Môn", mon_cell.get("mon_vn", "-")),
                ],
                "paradigm": (
                    f"Cung {cung_vn} của bạn có 2 Tam Kỳ hội tụ ({tam_ky_names[thien_can]} + "
                    f"{tam_ky_names[dia_can]}) — đây là cấu trúc 'ánh sáng đôi'. Cộng "
                    f"môn {mon_cell.get('mon_vn', '?')} → đây là hướng khởi đầu tỏa sáng "
                    "đặc thù của bạn trong cấu trúc bẩm sinh."
                ),
                "life_application": (
                    f"Hướng {cung_vn} ({t_cell.get('direction', '')}) là hướng bạn nên "
                    f"'khai mở' những việc cần tỏa sáng (lập danh, ra mắt, trình bày, "
                    f"công bố). Khi cần năng lượng 'ánh sáng đôi' — hướng về cung "
                    f"{cung_vn} cả về không gian làm việc lẫn sự tập trung."
                ),
            })

    # ─── Insight 3: Trị Phù trú cung nào (trục vận khí) ───
    for cung_vn, th_cell in than.items():
        if th_cell.get("than_zh") == "符":
            t_cell = thien.get(cung_vn, {})
            m_cell = mon.get(cung_vn, {})
            ti_cell = tinh.get(cung_vn, {})
            insights.append({
                "id": "tri_phu_cung",
                "title": f"👑 Trị Phù ở cung {cung_vn} — trục vận khí + điểm cứu cấp của bạn",
                "cung": cung_vn,
                "category": "đại cát",
                "dam_lien_quote": (
                    "Trị Phù là thần Thiên Ất, là thân đầu tiên trong các vị thần, "
                    "đi đến BẤT KÌ NƠI NÀO mọi điều xấu đều XOÁ TAN HẾT. CÓ VIỆC GẤP "
                    "nên xuất phát từ đây. (Đàm Liên tr. 43)"
                ),
                "elements": [
                    ("Cung", cung_vn),
                    ("Hướng", t_cell.get("direction", "")),
                    ("Thiên Bàn", t_cell.get("can_vn", "")),
                    ("Môn", m_cell.get("mon_vn", "")),
                    ("Tinh", ti_cell.get("tinh_vn", "")),
                ],
                "paradigm": (
                    f"Trị Phù (thần đầu Bát thần — chủ tể vận khí) trú cung {cung_vn} "
                    f"({t_cell.get('direction', '')}) trong bàn sinh của bạn. Đây là "
                    "điểm cứu cấp — Đàm Liên dạy 'có việc gấp xuất phát từ đây'. "
                    "Cung này là trục bảo vệ bẩm sinh."
                ),
                "life_application": (
                    f"Khi bạn gặp khủng hoảng gấp (công việc, gia đình, "
                    f"sức khỏe khẩn cấp): hướng về cung {cung_vn} ({t_cell.get('direction', '')}). "
                    f"Không gian: bàn làm việc quay hướng {t_cell.get('direction', '')}. Quan hệ: tìm hỗ "
                    f"trợ từ người ở hướng {t_cell.get('direction', '')}. "
                    "Tâm thức: tâm tĩnh + chân thật = Trị Phù tự kích hoạt."
                ),
            })
            break  # Trị Phù chỉ ở 1 cung

    # ─── Insight 4: Nhật Kỳ (Ất) + Thương môn cùng cung — paradox ánh sáng + tổn thương ───
    for cung_vn, t_cell in thien.items():
        if t_cell.get("can_zh") == "乙":  # Nhật Kỳ
            m_cell = mon.get(cung_vn, {})
            ti_cell = tinh.get(cung_vn, {})
            th_cell = than.get(cung_vn, {})
            if m_cell.get("mon_zh") == "傷":  # Thương môn
                insights.append({
                    "id": "nhat_ky_thuong_mon",
                    "title": f"☀️⚔️ Nhật Kỳ + Thương môn ở {cung_vn} — ánh sáng song hành tổn thương",
                    "cung": cung_vn,
                    "category": "paradox",
                    "dam_lien_quote": (
                        "Thương môn chính là HUNG MÔN XẤU NHẤT. Khi đi ra ngoài dễ "
                        "gặp xấu như mắc bệnh, tai nạn thương vong, gây nên thị phi. "
                        "NHƯNG nếu đòi nợ thì lại đạt được kết quả cao, dễ bắt được "
                        "tội phạm đã trốn thoát. (Đàm Liên tr. 39)"
                    ),
                    "elements": [
                        ("Cung", cung_vn),
                        ("Thiên Bàn", "Ất (Nhật Kỳ — mặt trời)"),
                        ("Môn", f"{m_cell.get('mon_vn', '-')} ({m_cell.get('cat_hung', '-')})"),
                        ("Tinh", f"{ti_cell.get('tinh_vn', '-')} ({ti_cell.get('cat_hung', '-')})"),
                        ("Thần", f"{th_cell.get('than_vn', '-')} ({th_cell.get('cat_hung', '-')})"),
                    ],
                    "paradigm": (
                        f"Nhật Kỳ (Ất — mặt trời, ánh sáng cao nhất Tam Kỳ) rơi vào "
                        f"cung {cung_vn} có Thương môn (hung môn xấu nhất). Đây là cấu "
                        "trúc 'ánh sáng đi kèm tổn thương'. Bạn có danh tiếng và tài năng "
                        "(Nhật Kỳ) nhưng dễ phải đi qua thị phi, tranh đấu hoặc va chạm."
                    ),
                    "life_application": (
                        "Bạn ít khi có hành trình 'phẳng lặng'. Mỗi bước tiến dễ đi "
                        "kèm thị phi hoặc va chạm. Nghịch lý của Thương môn là vẫn hợp "
                        "cho việc đối kháng trực diện chính đáng như đòi lại công bằng hay xử lý tồn đọng. "
                        "Đừng trốn xung đột cần thiết — hãy chọn cách xử lý minh bạch và đối chiếu thêm "
                        "thần, tinh cùng cung để cân bằng."
                    ),
                })
            break

    # ─── Insight 5: Tử môn + Thiên Anh cùng cung (cha/vua bị thương) ───
    for cung_vn, m_cell in mon.items():
        if m_cell.get("mon_zh") == "死":  # Tử môn
            ti_cell = tinh.get(cung_vn, {})
            t_cell = thien.get(cung_vn, {})
            d_cell = dia.get(cung_vn, {})
            th_cell = than.get(cung_vn, {})
            if ti_cell.get("tinh_zh") == "英":  # Thiên Anh
                insights.append({
                    "id": "tu_thien_anh",
                    "title": f"⚰️ Tử môn + Thiên Anh ở {cung_vn} — hai yếu tố hung cùng hội tụ",
                    "cung": cung_vn,
                    "category": "hung",
                    "dam_lien_quote": (
                        "Tử môn là một trong những môn có mức độ HUNG HIỂM CAO. Kiêng "
                        "không xuất hành, xây dựng hay đi tìm việc, nếu không sẽ thiệt "
                        "hại người + của, dễ bị hành hình, gặp tang tóc. (tr. 39)\n\n"
                        "Thiên Anh — KHÔNG nên kết hôn, đi xa hay di dời. Cầu danh, cầu "
                        "tài đều không có kết quả gì. Đây là SAO XẤU nên mọi việc đều "
                        "KHÔNG MAY MẮN. (tr. 42)"
                    ),
                    "elements": [
                        ("Cung", f"{cung_vn} ({'Tây Bắc - Càn' if cung_vn=='Càn' else t_cell.get('direction', '')})"),
                        ("Môn", "Tử (cửa tĩnh / cần thận trọng)"),
                        ("Tinh", "Thiên Anh (sao cần giữ bình tĩnh)"),
                        ("Cứu chuộc", f"Thần {th_cell.get('than_vn', '?')} + Địa Bàn {d_cell.get('can_vn', '?')}"),
                    ],
                    "paradigm": (
                        f"Cung {cung_vn} hội tụ đồng thời Tử môn và Thiên Anh (2 yếu tố bất lợi "
                        "trong phép đọc Kỳ Môn). Đọc đồng dạng như lời nhắc giữ thận trọng, "
                        "không phán định sự cố cố định."
                    ),
                    "life_application": (
                        "Bạn có thể chiêm nghiệm cách tự xây dựng điểm tựa nội tâm khi gặp "
                        "cấu trúc hai yếu tố hung cùng hội tụ ở cung này. Đối chiếu thêm "
                        f"thần {th_cell.get('than_vn', '?')} và thiên can địa bàn {d_cell.get('can_vn', '?')} "
                        "để tìm điểm cân bằng khi đọc lá số."
                    ),
                })
            break

    # ─── Insight 6: Sinh môn + Thiên Bồng paradox ───
    for cung_vn, m_cell in mon.items():
        if m_cell.get("mon_zh") == "生":  # Sinh môn
            ti_cell = tinh.get(cung_vn, {})
            t_cell = thien.get(cung_vn, {})
            if ti_cell.get("tinh_zh") == "蓬":  # Thiên Bồng
                has_bp_same_cung = (
                    thien.get(cung_vn, {}).get("can_zh") in {"丙", "丁"}
                    or dia.get(cung_vn, {}).get("can_zh") in {"丙", "丁"}
                )
                is_spring_summer = state.get("tiet_khi_zh") in {
                    "立春", "雨水", "驚蟄", "春分", "清明", "穀雨",
                    "立夏", "小滿", "芒種", "夏至", "小暑", "大暑",
                }
                insights.append({
                    "id": "sinh_thien_bong",
                    "title": f"🌱⚠️ Sinh môn + Thiên Bồng ở {cung_vn} — nghịch lý 'sinh sôi kèm rủi ro'",
                    "cung": cung_vn,
                    "category": "paradox",
                    "dam_lien_quote": (
                        "Thiên Bồng là THỦY TẶC, bởi thế nếu ở vào cung này thì KHÔNG "
                        "NÊN kết hôn, xây dựng, hay di dời... NHƯNG nếu gặp Sinh môn "
                        "kết hợp với Bính Kỳ, Đinh Kỳ thì lại có thể làm những việc "
                        "trên, mùa xuân và mùa hè có thể áp dụng nhưng không thể vào "
                        "mùa thu và mùa đông. (Đàm Liên tr. 41)"
                    ),
                    "elements": [
                        ("Cung", cung_vn),
                        ("Môn", "Sinh (cửa mở / thuận)"),
                        ("Tinh", "Thiên Bồng (sao dễ biến động)"),
                        ("Bính/Đinh đồng cung", "Có" if has_bp_same_cung else "Không"),
                        ("Mùa tiết khí", "Xuân/Hạ (có thể xét ngoại lệ)" if is_spring_summer else "Thu/Đông (không áp ngoại lệ)"),
                    ],
                    "paradigm": (
                        f"Cung {cung_vn} có Sinh môn (đại cát) gặp Thiên Bồng (đại hung) — "
                        "hai yếu tố đối lập ngay trên cùng một cung. "
                        + ("Cung này có Bính/Đinh kỳ đi kèm." if has_bp_same_cung else "Cung này chưa có Bính/Đinh kỳ đi kèm.")
                        + (" Tiết khí thuộc mùa xuân/hạ nên sách cho xét ngoại lệ." if is_spring_summer else " Tiết khí thuộc mùa thu/đông nên sách dặn thận trọng.")
                    ),
                    "life_application": (
                        f"Hướng {cung_vn} vừa mang khí sinh sôi vừa có cảnh báo rủi ro bất ngờ. "
                        "Nên chuẩn bị kế hoạch kiểm soát rủi ro và đồng minh đáng tin thay vì đi một mình."
                    ),
                })
            break

    # ─── Insight 7: Bài cục + tiết khí (vận khí thời điểm sinh) ───
    bai_cuc = state.get("bai_cuc") or {}
    tiet_khi_vn_local = state.get("tiet_khi_vn") or ""
    cuc_so = bai_cuc.get("cuc_so")
    duong_am = bai_cuc.get("duong_am") or ""
    nguyen = bai_cuc.get("nguyen") or ""
    if cuc_so is not None:
        pha_note = (
            "Giai đoạn Dương độn (Đông Chí đến trước Hạ Chí): theo sách là chiều dương khí tăng dần."
            if "Dương" in duong_am
            else "Giai đoạn Âm độn (Hạ Chí đến trước Đông Chí): theo sách là chiều âm khí tăng dần."
        )
        nguyen_note = {
            "Thượng nguyên": "đầu chu kỳ 15 ngày (Thượng nguyên).",
            "Trung nguyên": "giữa chu kỳ 15 ngày (Trung nguyên).",
            "Hạ nguyên": "cuối chu kỳ 15 ngày (Hạ nguyên).",
        }.get(nguyen, f"{nguyen}.")
        insights.append({
            "id": "bai_cuc_birth",
            "title": f"🌅 Sinh trong {duong_am} {cuc_so} {nguyen} — {tiet_khi_vn_local}",
            "cung": "(tổng thể)",
            "category": "structural",
            "dam_lien_quote": (
                "Dương độn từ Đông Chí đến Hạ Chí, Âm độn từ Hạ Chí đến Đông Chí. "
                "Mỗi tiết khí chia 3 nguyên (Thượng/Trung/Hạ), gồm 9 cục tuần hoàn. "
                "(Đàm Liên Chương II tr. 51–56)"
            ),
            "elements": [
                ("Tiết khí", tiet_khi_vn_local),
                ("Dương/Âm độn", duong_am),
                ("Cục số", f"{cuc_so}/9"),
                ("Nguyên", nguyen),
            ],
            "paradigm": f"{pha_note} Bàn này lập tại cục {cuc_so}/9, {nguyen_note} Đọc đồng dạng như nền nhịp thời-không lúc lập bàn.",
            "life_application": (
                "Dùng nhịp cục số và nguyên (đầu / giữa / cuối) để quan sát xu hướng "
                "mở rộng hay thu gọn của từng giai đoạn — không coi là lời phán cố định."
            ),
        })

    # ─── Insight 8: Đinh Kỳ + Hưu môn + Thiên Tâm (gần Nhân Độn) ───
    for cung_vn, t_cell in thien.items():
        if t_cell.get("can_zh") == "丁":  # Đinh Kỳ (Tinh kỳ)
            m_cell = mon.get(cung_vn, {})
            ti_cell = tinh.get(cung_vn, {})
            if m_cell.get("mon_zh") == "休" and ti_cell.get("tinh_zh") == "心":
                has_thai_am = than.get(cung_vn, {}).get("than_zh") == "陰"
                nhan_don_state = (
                    "Đủ bộ Nhân Độn (có Thái Âm cùng cung)"
                    if has_thai_am
                    else "Gần Nhân Độn (chưa có Thái Âm cùng cung)"
                )
                direction_label = t_cell.get("direction") or cung_vn
                insights.append({
                    "id": "dinh_huu_tam",
                    "title": f"⭐💊 Tinh kỳ + Hưu môn + Thiên Tâm ở {cung_vn} — y-dược chính nghĩa",
                    "cung": cung_vn,
                    "category": "đại cát",
                    "dam_lien_quote": (
                        "Nhân Độn: Thiên Bàn Đinh, Trung Bàn Hưu Môn, Thần Bàn Thái "
                        "Âm. Nên Ẩn giấu, tập kích, thám thính, gặp người quyền quý, "
                        "cưới gả, giao dịch. (Đàm Liên tr. 45)\n\n"
                        "Thiên Tâm gặp TIÊN NHÂN CHO THUỐC QUÝ... chữa bệnh NHANH "
                        "CHÓNG. VẠN SỰ ĐỀU MAY MẮN, CÁT TƯỜNG. (tr. 41)"
                    ),
                    "elements": [
                        ("Cung", cung_vn),
                        ("Thiên Bàn", "Đinh (Tinh kỳ)"),
                        ("Môn", "Hưu"),
                        ("Tinh", "Thiên Tâm (sao y dược & gỡ rối)"),
                        ("Trạng thái", nhan_don_state),
                    ],
                    "paradigm": (
                        f"Cung {cung_vn} hội Đinh Kỳ + Hưu môn + Thiên Tâm "
                        f"({nhan_don_state})."
                    ),
                    "life_application": (
                        f"Hướng {cung_vn} ({direction_label}) mang tượng tĩnh dưỡng và chữa lành "
                        "cả về thân lẫn tâm theo phép đọc đồng dạng Kỳ Môn."
                    ),
                })
            break

    # ─── Insight 9: Hai sao đại cát kề nhau (Phụ + Tâm + Cầm pattern) ───
    cat_tinh_zh = {"輔", "心", "禽"}
    cat_cungs = [cung_vn for cung_vn, ti in tinh.items()
                 if ti.get("tinh_zh") in cat_tinh_zh and ti.get("cat_hung") == "đại cát"]
    if len(cat_cungs) >= 3:
        insights.append({
            "id": "tam_dai_cat_tinh",
            "title": f"🌟 Ba sao đại cát hội tụ: {', '.join(cat_cungs)}",
            "cung": " + ".join(cat_cungs),
            "category": "đại cát",
            "dam_lien_quote": (
                "3 đại cát tinh = Phụ, Cầm, Tâm. Thiên Phụ 'vì vạn vật vì dân chúng' "
                "(cát mọi việc). Thiên Cầm 'rất dễ đi xa, làm ăn buôn bán nhiều lợi "
                "lộc'. Thiên Tâm 'VẠN SỰ MAY MẮN, CÁT TƯỜNG'. (Đàm Liên tr. 42–43)"
            ),
            "elements": [
                ("Số sao đại cát trong bàn", str(len(cat_cungs))),
                ("Vị trí", ", ".join(cat_cungs)),
            ],
            "paradigm": (
                f"Bàn sinh bạn có {len(cat_cungs)} sao đại cát (Phụ/Cầm/Tâm) phân bố ở "
                f"{len(cat_cungs)} cung khác nhau. Trong Kỳ Môn, đây là cấu trúc 'rải "
                "đại cát' — vận khí có nhiều hướng hỗ trợ khi gặp trở ngại."
            ),
            "life_application": (
                "Bạn có sức dự phòng thuận lợi: một hướng gặp khó không có nghĩa toàn bộ "
                "bàn đều tắc. Khi một hướng vướng, vẫn có thể tham khảo hướng cát khác."
            ),
        })

    # ─── Insight 10: Cộng hưởng 4 TRỤC Bát Quái (tính ĐỘNG từ đúng bàn đang xét) ───
    axes_spec = (
        ("Trục Bắc–Nam (Khảm–Ly)", "Khảm", "Ly"),
        ("Trục Đông Bắc–Tây Nam (Cấn–Khôn)", "Cấn", "Khôn"),
        ("Trục Đông–Tây (Chấn–Đoài)", "Chấn", "Đoài"),
        ("Trục Đông Nam–Tây Bắc (Tốn–Càn)", "Tốn", "Càn"),
    )
    axis_elements = []
    axis_scores: list[tuple[int, str]] = []
    for axis_label, c_a, c_b in axes_spec:
        s_a, txt_a = _summarize_palace(c_a, mon, tinh, than)
        s_b, txt_b = _summarize_palace(c_b, mon, tinh, than)
        total_s = s_a + s_b
        axis_scores.append((total_s, axis_label))
        axis_elements.append((axis_label, f"{c_a}: {txt_a} | {c_b}: {txt_b} (điểm cân bằng: {total_s:+d})"))
    axis_scores.sort(key=lambda x: x[0], reverse=True)
    best_axis = axis_scores[0][1]
    weak_axis = axis_scores[-1][1]
    insights.append({
        "id": "4_truc_resonance",
        "title": "🧭 Bốn trục Bát Quái cộng hưởng — bản đồ năng lượng thực tế của bàn",
        "cung": "4 trục (Bắc–Nam, Đông Bắc–Tây Nam, Đông–Tây, Đông Nam–Tây Bắc)",
        "category": "structural",
        "dam_lien_quote": (
            "Lạc Thư 9 cung tổ chức theo 4 trục đối xứng. Đọc đồng dạng từng cặp "
            "cung đối diện theo môn, tinh và thần thực có trên bàn. (Đàm Liên Chương II tr. 51–53)"
        ),
        "elements": axis_elements,
        "paradigm": (
            f"Trên chính bàn này, trục có nhiều yếu tố cát nhất là {best_axis} "
            f"({axis_scores[0][0]:+d}); trục cần thận trọng nhất là {weak_axis} "
            f"({axis_scores[-1][0]:+d})."
        ),
        "life_application": (
            f"Dùng {best_axis} làm trục tham khảo ưu tiên khi bố trí công việc theo "
            f"Kỳ Môn, và giữ cẩn trọng khi lập kế hoạch hướng về {weak_axis}. "
            "(Tách bạch từng môn: không trộn sẵn dữ liệu Tử Vi/Bát Tự khi chưa lập kèm.)"
        ),
    })

    # Cross-ref liên môn: CHỈ sinh khi caller truyền `cross_context` thật (quote-or-silence).
    if isinstance(cross_context, dict):
        tv = cross_context.get("tu_vi")
        if isinstance(tv, dict) and tv:
            insights.append({
                "id": "cross_ref_tu_vi",
                "title": "🔮 Đối chiếu liên môn Tử Vi (từ dữ liệu thật truyền vào)",
                "cung": str(tv.get("cung") or "(liên môn)"),
                "category": "structural",
                "dam_lien_quote": "Đối chiếu cấu trúc Tử Vi thật với bàn Kỳ Môn đang xét.",
                "elements": [(str(k), str(v)) for k, v in tv.items()],
                "paradigm": "Đọc đồng dạng giữa dữ liệu Tử Vi thật và bàn Kỳ Môn hiện hành.",
                "life_application": "Chỉ dùng thông tin có trong lá số Tử Vi thật đã lập kèm.",
            })
        bt = cross_context.get("bat_tu")
        if isinstance(bt, dict) and bt:
            insights.append({
                "id": "cross_ref_bat_tu",
                "title": "💧🌳 Đối chiếu liên môn Bát Tự (từ dữ liệu thật truyền vào)",
                "cung": str(bt.get("cung") or "(liên môn)"),
                "category": "structural",
                "dam_lien_quote": "Đối chiếu hành Dụng/Hỷ/Kỵ thật của Bát Tự với ngũ hành 9 cung Kỳ Môn.",
                "elements": [(str(k), str(v)) for k, v in bt.items()],
                "paradigm": "Đọc đồng dạng giữa dữ liệu Bát Tự thật và bàn Kỳ Môn hiện hành.",
                "life_application": "Chỉ dùng ngũ hành trích từ lá Bát Tự thật đã lập kèm.",
            })
        kd = cross_context.get("kinh_dich")
        if isinstance(kd, dict) and kd:
            insights.append({
                "id": "cross_ref_kinh_dich",
                "title": "📿 Đối chiếu liên môn Kinh Dịch (từ dữ liệu thật truyền vào)",
                "cung": str(kd.get("cung") or "(liên môn)"),
                "category": "structural",
                "dam_lien_quote": "Đối chiếu quẻ Kinh Dịch thật với bàn Kỳ Môn đang xét.",
                "elements": [(str(k), str(v)) for k, v in kd.items()],
                "paradigm": "Đọc đồng dạng giữa quẻ Kinh Dịch thật và bàn Kỳ Môn hiện hành.",
                "life_application": "Chỉ dùng lời quẻ từ dữ liệu thật đã lập kèm.",
            })

    # ─── Insight 14: Trung cung Quý-Quý ĐÔI ───
    trung_thien = thien.get("Trung", {})
    trung_dia = dia.get("Trung", {})
    if trung_thien.get("can_zh") == "癸" and trung_dia.get("can_zh") == "癸":
        insights.append({
            "id": "trung_cung_quy_doi",
            "title": "💧💧 Trung cung Quý-Quý đôi — trục tinh thần Thủy âm sâu",
            "cung": "Trung cung số 5",
            "category": "structural",
            "dam_lien_quote": (
                "Trung cung là 'gửi vào Khôn số 2' (Đàm Liên tr. 33) vì 3 tầng "
                "dưới che lấp. Khi Trung cung có cùng thiên can Quý trên Thiên và Địa "
                "Bàn → cấu trúc nội tâm sâu theo tượng Thủy âm."
            ),
            "elements": [
                ("Trung cung Thiên Bàn", "Quý (Thủy âm)"),
                ("Trung cung Địa Bàn", "Quý (Thủy âm)"),
                ("Ngũ hành", "Thủy âm đôi tại Trung cung"),
            ],
            "paradigm": (
                "Quý Thiên + Quý Địa cùng Trung cung là hình tượng Thủy âm đôi "
                "ở tâm bàn — đọc đồng dạng là chiều sâu nội tâm, lắng và quan sát kỹ."
            ),
            "life_application": (
                "Khi mất hướng, dành thời gian tĩnh lặng để rà soát lại các giả định gốc "
                "trước khi hành động vội."
            ),
        })

    # ─── Insight 15: Tỉ lệ Bát thần cát/hung ───
    cat_than_count = sum(1 for c in than.values() if c.get("cat_hung") in {"cát", "đại cát"})
    hung_than_count = sum(1 for c in than.values() if c.get("cat_hung") in {"hung", "đại hung"})
    insights.append({
        "id": "than_ratio",
        "title": f"⚖️ Bát thần: {cat_than_count} cát / {hung_than_count} hung — bạn có gì",
        "cung": "(tổng thể)",
        "category": "structural" if cat_than_count == hung_than_count else ("đại cát" if cat_than_count > hung_than_count else "hung"),
        "dam_lien_quote": (
            "8 thần Kỳ Môn: Trị Phù + Cửu Thiên + Cửu Địa + Thái Âm + Lục Hợp (5 cát) "
            "đối chiếu Đằng Xà + Câu Trần (Âm Cục: Bạch Hổ) + Chu Tước (Âm Cục: Huyền Vũ) (3 hung). "
            "Tỉ lệ cát/hung gốc = 5:3. "
            "Nhưng phân bố trong bàn bạn có thể khác — Đàm Liên (tr. 43): 'mỗi cung "
            "có 1 thần đặc thù, đọc đồng dạng theo vị trí'."
        ),
        "elements": [
            ("Cát thần trong bàn", f"{cat_than_count}/5 cát thần (Trị Phù/Cửu Thiên/Cửu Địa/Thái Âm/Lục Hợp)"),
            ("Hung thần trong bàn", f"{hung_than_count}/3 hung thần (Đằng Xà/Câu Trần-Bạch Hổ/Chu Tước-Huyền Vũ)"),
            ("Cát thần tại đâu", ", ".join([f"{c}={t.get('than_vn', '?')}" for c, t in than.items() if t.get("cat_hung") in {"cát", "đại cát"}])),
            ("Hung thần tại đâu", ", ".join([f"{c}={t.get('than_vn', '?')}" for c, t in than.items() if t.get("cat_hung") in {"hung", "đại hung"}])),
        ],
        "paradigm": (
            f"Bàn có {cat_than_count} cát thần + {hung_than_count} hung thần. "
            f"Cấu trúc nghiêng về '{'cát ưu' if cat_than_count > hung_than_count else 'hung ưu' if hung_than_count > cat_than_count else 'cân bằng'}'. "
            "Cát thần chỉ hướng thuận lợi; hung thần nhắc giữ tỉnh táo và phòng ngừa rủi ro."
        ),
        "life_application": (
            f"Tỉ lệ cát/hung thần trên bàn là {cat_than_count}:{hung_than_count}. "
            + (
                "Bàn nghiêng về bảo hộ hơn cảnh báo."
                if cat_than_count > hung_than_count
                else "Bàn nghiêng về cảnh báo hơn bảo hộ."
                if hung_than_count > cat_than_count
                else "Số lượng cát thần và hung thần cân bằng."
            )
            + " Khi xét từng hướng, đối chiếu đúng thần trú tại cung đó."
        ),
    })

    # ─── Insight 16: Mang Chủng — sinh ngưỡng tiết khí ───
    if state.get("tiet_khi_zh") == "芒種":
        cuc_desc = f"{duong_am} {cuc_so}".strip() if cuc_so is not None else duong_am
        if nguyen:
            cuc_desc = f"{cuc_desc} ({nguyen})" if cuc_desc else nguyen
        mc_title = (
            f"🌾 Mang Chủng + {cuc_desc} — gần ngưỡng chuyển Hạ Chí"
            if cuc_so is not None
            else "🌾 Mang Chủng — gần ngưỡng chuyển Hạ Chí"
        )
        mc_elements = [
            ("Tiết khí sinh", "Mang Chủng (lúa trổ đòng)"),
            ("Cách Hạ Chí", "Khoảng nửa tháng (trước mốc chuyển Âm độn)"),
        ]
        if cuc_desc:
            mc_elements.append(("Cục / Nguyên", cuc_desc))
        insights.append({
            "id": "mang_chung_threshold",
            "title": mc_title,
            "cung": "(thời gian)",
            "category": "structural",
            "dam_lien_quote": (
                "Mang Chủng (Tiết) là tiết khí đứng trước Hạ Chí khoảng nửa tháng "
                "(lúc sắp chuyển từ Dương độn sang Âm độn trong chu kỳ năm)."
            ),
            "elements": mc_elements,
            "paradigm": (
                f"Bàn lập vào tiết Mang Chủng{f' ({cuc_desc})' if cuc_desc else ''}, "
                "giai đoạn chuyển tiếp giữa cuối Dương độn và đầu Âm độn."
            ),
            "life_application": (
                "Đọc đồng dạng mốc giao mùa: chú ý chuẩn bị bước chuyển giữa nhịp "
                "mở rộng và nhịp củng cố nền tảng theo đúng cục số và nguyên trên bàn."
            ),
        })

    # ─── Insight 17: Trục Đông 3 cung Cấn-Chấn-Tốn HỢP LỰC (đọc ĐỘNG từ bàn thật) ───
    if (mon.get("Cấn", {}).get("mon_zh") == "開" and
        mon.get("Chấn", {}).get("mon_zh") == "休" and
        mon.get("Tốn", {}).get("mon_zh") == "生"):
        def _east_detail(cung_vn: str) -> str:
            t_c = thien.get(cung_vn, {}).get("can_vn", "")
            d_c = dia.get(cung_vn, {}).get("can_vn", "")
            _, summary = _summarize_palace(cung_vn, mon, tinh, than)
            pair = f" · Thiên {t_c} / Địa {d_c}" if (t_c or d_c) else ""
            return f"{summary}{pair}"

        insights.append({
            "id": "truc_dong_hop_luc",
            "title": "🌅 Trục Đông hợp lực — Khai + Hưu + Sinh (3 cát môn liên kề)",
            "cung": "Cấn (ĐB) + Chấn (Đ) + Tốn (ĐN)",
            "category": "đại cát",
            "dam_lien_quote": (
                "3 cát môn Kỳ Môn = Khai (mở đầu), Hưu (sum họp), Sinh (sinh sôi) "
                "(Đàm Liên tr. 38). Khi cả 3 cát môn nằm liên tiếp ở Cấn–Chấn–Tốn, "
                "bàn xuất hiện cụm cát môn phía Đông."
            ),
            "elements": [
                ("Cấn (Đông Bắc)", _east_detail("Cấn")),
                ("Chấn (Đông)", _east_detail("Chấn")),
                ("Tốn (Đông Nam)", _east_detail("Tốn")),
                ("Tổng", "3 cát môn liên kề bao trùm phía Đông"),
            ],
            "paradigm": (
                "Trục Đông (Cấn + Chấn + Tốn) của bàn này hội đủ 3 cát môn liên kề "
                "(Khai → Hưu → Sinh) — có thể đọc đồng dạng như một mạch mở đầu, "
                "tập hợp nguồn lực và nuôi dưỡng tăng trưởng."
            ),
            "life_application": (
                "Có thể dùng trình tự Cấn (mở đầu) → Chấn (hợp lực, nghỉ dưỡng) → "
                "Tốn (tăng trưởng) như khung tham khảo sắp xếp các bước triển khai."
            ),
        })

    # ─── Insight 18: Cycle Đại Vận KMDG (tính động từ năm sinh truyền vào hoặc state) ───
    eff_birth_year = birth_year if isinstance(birth_year, int) else (state.get("input") or {}).get("year")
    current_year = date.today().year
    if isinstance(eff_birth_year, int) and 1900 <= eff_birth_year <= current_year:
        age = current_year - eff_birth_year
        current_cycle = (age // 9) + 1   # 1-based
        cycle_name_map = {1: "Khảm (Bắc)", 2: "Khôn (Tây Nam)", 3: "Chấn (Đông)",
                          4: "Tốn (Đông Nam)", 5: "Trung", 6: "Càn (Tây Bắc)",
                          7: "Đoài (Tây)", 8: "Cấn (Đông Bắc)", 9: "Ly (Nam)"}
        current_cung = cycle_name_map.get(current_cycle % 9 if current_cycle % 9 else 9, "?")
        next_cycle = current_cycle + 1
        next_cung = cycle_name_map.get(next_cycle % 9 if next_cycle % 9 else 9, "?")
        next_year = eff_birth_year + current_cycle * 9
        insights.append({
            "id": "dai_van_cycle",
            "title": f"🔄 Chu kỳ 9 năm Lạc Thư — {age} tuổi ({current_year}), chu kỳ {current_cycle}, cung {current_cung}",
            "cung": current_cung,
            "category": "structural",
            "dam_lien_quote": (
                "9 năm = 1 chu kỳ tuần hoàn theo Lạc Thư 9 cung (tham khảo lối vận dụng "
                f"thời gian Đàm Liên Chương II). Với năm sinh {eff_birth_year}, năm {current_year} "
                f"ứng tuổi {age}, chu kỳ {current_cycle} tại cung {current_cung}."
            ),
            "elements": [
                (f"Tuổi hiện tại ({current_year})", f"{age} tuổi"),
                ("Chu kỳ hiện tại", f"{current_cycle} ({age - (current_cycle - 1) * 9} tuổi trong chu kỳ)"),
                ("Cung tham chiếu hiện tại", current_cung),
                ("Cung kế tiếp", f"{next_cung} (từ năm {next_year})"),
            ],
            "paradigm": (
                f"Năm {current_year} bàn tham chiếu cung {current_cung} trong chu kỳ {current_cycle}. "
                "Đây chỉ là khung bối cảnh theo vòng 9 cung Lạc Thư, KHÔNG phải tiên tri cát hung."
            ),
            "life_application": (
                f"Đối chiếu các yếu tố môn/tinh/thần đang trú cung {current_cung} trên bàn của bạn. "
                f"Mốc chuyển chu kỳ sang cung {next_cung} là khoảng năm {next_year}."
            ),
        })

    # ─── Insight 19: Cấu trúc fingerprint tổng thể (tính ĐỘNG từ đúng bàn đang xét) ───
    cat_mon_count = sum(1 for c in mon.values() if c.get("cat_hung") in {"cát", "đại cát"})
    hung_mon_count = sum(1 for c in mon.values() if c.get("cat_hung") in {"hung", "đại hung"})
    cat_tinh_count = sum(1 for c in tinh.values() if c.get("cat_hung") in {"cát", "đại cát"})
    hung_tinh_count = sum(1 for c in tinh.values() if c.get("cat_hung") in {"hung", "đại hung"})
    hai_tam_ky_cungs = [ins["cung"] for ins in insights if ins["id"].startswith("hai_tam_ky_")]
    tri_phu_cung = next((ins["cung"] for ins in insights if ins["id"] == "tri_phu_cung"), "—")
    cach_cuc_str = ", ".join(sorted({cc.get("name", "?") for cc in cach_cuc_list if isinstance(cc, dict)})) or "chưa có cách cục đơn giản"
    insights.append({
        "id": "fingerprint_summary",
        "title": "🧬 Dấu vân tay cấu trúc bàn Kỳ Môn đang xem",
        "cung": "(tổng thể)",
        "category": "structural",
        "dam_lien_quote": (
            "Mỗi bàn Kỳ Môn phản chiếu một tổ hợp riêng của môn, tinh, thần và "
            "cách cục theo 9 cung Lạc Thư (Đàm Liên Chương II). Đọc đồng dạng dựa "
            "trên chính cấu trúc bàn này."
        ),
        "elements": [
            ("Tỉ lệ Môn", f"{cat_mon_count} cát / {hung_mon_count} hung"),
            ("Tỉ lệ Tinh", f"{cat_tinh_count} cát / {hung_tinh_count} hung"),
            ("Tỉ lệ Thần", f"{cat_than_count} cát / {hung_than_count} hung"),
            ("Cách cục phát hiện", cach_cuc_str),
            ("Cung có Trị Phù", tri_phu_cung),
            ("Cung hội 2 Tam Kỳ", ", ".join(hai_tam_ky_cungs) if hai_tam_ky_cungs else "không có"),
            ("Trục cát / trục cần lưu ý", f"{best_axis} / {weak_axis}"),
        ],
        "paradigm": (
            f"Trục nổi trội nhất của bàn này là {best_axis}; trục cần lưu ý nhất là {weak_axis}. "
            f"Trị Phù trú tại {tri_phu_cung}. Số cách cục ghi nhận: {cach_cuc_str}."
        ),
        "life_application": (
            f"Khi tra cứu bàn này, ưu tiên đọc kỹ cung Trị Phù ({tri_phu_cung}) và trục {best_axis}, "
            f"đồng thời kiểm soát rủi ro đối với các yếu tố bất lợi ở trục {weak_axis}."
        ),
    })

    # ─── Dệt luận sâu Đàm Liên vào từng insight (nối 2026-07-16) ───
    # Audit "hút mà chưa nối": deep_readings (MON/TINH/THAN_DEEP + 14 combo)
    # trước đây chỉ lộ qua endpoint tra cứu, luận cá nhân không dùng.
    # Additive + grounded: insight có cung → attach deep reading của đúng cell
    # (môn + tinh + thần tại cung đó); cung không có trong bàn → bỏ qua.
    from .deep_readings import interpret_cell_deep

    for insight in insights:
        cung = insight.get("cung", "")
        if not cung or cung not in {**mon, **tinh, **than}:
            continue
        cell_deep = interpret_cell_deep(
            cung_vn=cung,
            mon_vn=mon.get(cung, {}).get("mon_vn"),
            tinh_vn=tinh.get(cung, {}).get("tinh_vn"),
            than_vn=than.get(cung, {}).get("than_vn"),
        )
        # Chỉ attach khi tra được ít nhất 1 tầng (quote-or-silence)
        if cell_deep["mon_deep"] or cell_deep["tinh_deep"] or cell_deep["than_deep"]:
            insight["cell_deep"] = cell_deep

    # ─── Dệt cấu trúc 3 tầng đời thường 2027 theo giờ (bổ sung, tương thích ngược) ───
    hourly_3layer = build_ky_mon_hourly_3layer_reading(state)
    for insight in insights:
        if insight.get("id") == "fingerprint_summary":
            insight["hourly_3layer"] = hourly_3layer
            break

    return insights


# ─── Kỳ Môn theo giờ: cấu trúc 3 tầng đời thường 2027 (0-LLM, tất định) ───

_NGU_HANH_SINH = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_NGU_HANH_KHAC = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

_CHI_TO_CUNG_VN = {
    "子": "Khảm",
    "丑": "Cấn",
    "寅": "Cấn",
    "卯": "Chấn",
    "辰": "Tốn",
    "巳": "Tốn",
    "午": "Ly",
    "未": "Khôn",
    "申": "Khôn",
    "酉": "Đoài",
    "戌": "Càn",
    "亥": "Càn",
}

_CUU_CUNG_ORDER = ("Khảm", "Khôn", "Chấn", "Tốn", "Trung", "Càn", "Đoài", "Cấn", "Ly")

_METHOD_LABELS_VN = {
    "chabu": "Sách Bổ",
    "zhirun": "Đặt Nhuận",
    "minute": "Khắc gia",
    "gpan": "Kim Hàm Ngọc Kính",
}

_MON_PLAIN_2027 = {
    "Hưu": {
        "nhan": "nhịp nghỉ và kết nối",
        "mo_ta": "Ưu tiên hồi phục năng lượng, trò chuyện nhẹ nhàng và làm ấm lại các mối liên hệ.",
        "uu_tien": "Hẹn cà phê trao đổi, rà lại lịch nghỉ ngơi và sắp xếp nhịp làm việc bền hơn trong tuần.",
        "cham_lai": "Tránh ép tiến độ gấp hoặc tranh cãi thắng thua ngay trong khung giờ này.",
    },
    "Sinh": {
        "nhan": "nhịp gieo mầm và tạo đà",
        "mo_ta": "Thích hợp khởi động bước nhỏ, trồng ý tưởng mới và nuôi dưỡng kế hoạch dài hơn.",
        "uu_tien": "Mở bản nháp dự án, gửi lời mời cộng tác hoặc thử nghiệm quy mô nhỏ có mốc đo rõ.",
        "cham_lai": "Chưa nên dồn toàn bộ ngân sách hay nhân lực khi bước thử chưa có phản hồi thực tế.",
    },
    "Thương": {
        "nhan": "nhịp gỡ vướng thẳng thắn",
        "mo_ta": "Hợp đối diện trực tiếp với việc tồn đọng, đối chiếu số liệu và nói rõ ranh giới công việc.",
        "uu_tien": "Chốt lại khoản công nợ cũ, rà lại điều khoản chưa rõ hoặc xử lý dứt điểm lỗi vận hành.",
        "cham_lai": "Giữ giọng bình tĩnh khi góp ý và hạn chế di chuyển vội vã trong tâm trạng nóng nảy.",
    },
    "Đỗ": {
        "nhan": "nhịp rà soát kín kẽ",
        "mo_ta": "Phù hợp làm sâu phía sau màn hình, bảo vệ thông tin riêng tư và khóa chặt chi tiết kỹ thuật.",
        "uu_tien": "Dọn lại tệp lưu trữ, hoàn thiện tài liệu nội bộ và kiểm tra kỹ quyền truy cập dữ liệu.",
        "cham_lai": "Chưa cần công bố rộng rãi kế hoạch khi bản nháp còn thiếu bước kiểm thử cuối.",
    },
    "Cảnh": {
        "nhan": "nhịp trình bày và truyền thông",
        "mo_ta": "Dễ tạo sự chú ý cho nội dung rõ ràng, hình ảnh chỉn chu và thông điệp ngắn gọn.",
        "uu_tien": "Hoàn thiện bản trình bày, viết ghi chú chia sẻ hoặc gửi báo cáo tóm tắt dễ đọc.",
        "cham_lai": "Tránh hứa vượt quá năng lực thực tế chỉ để tạo ấn tượng nhanh trong buổi trao đổi.",
    },
    "Tử": {
        "nhan": "nhịp khép lại và dọn gọn",
        "mo_ta": "Thuận để dừng các đầu việc kém hiệu quả, thu hồi nguồn lực và giải phóng chỗ trống tinh thần.",
        "uu_tien": "Gác lại mục tiêu đã lỗi thời, dọn gọn bàn làm việc và đóng dứt điểm các luồng tin đã xong.",
        "cham_lai": "Hạn chế mở thêm cam kết mới ngay lúc chưa hoàn tất bước bàn giao việc cũ.",
    },
    "Kinh": {
        "nhan": "nhịp kiểm chứng và trao đổi rõ ràng",
        "mo_ta": "Nhắc bạn nghe kỹ cả hai phía, hỏi thẳng chỗ còn mơ hồ và xác nhận bằng văn bản ngắn.",
        "uu_tien": "Đọc lại lịch hẹn, đối chiếu thông báo mới nhận và ghi rõ người phụ trách từng đầu việc.",
        "cham_lai": "Tránh kết luận vội chỉ qua một tin nhắn rời rạc khi chưa nghe đủ bối cảnh.",
    },
    "Khai": {
        "nhan": "nhịp mở lối và triển khai",
        "mo_ta": "Thuận cho bước đi thẳng thắn, mở đầu cuộc trò chuyện mới và tháo gỡ nút thắt quy trình.",
        "uu_tien": "Chủ động gửi đề xuất rõ mục tiêu, bắt đầu đầu việc trọng tâm và phân công người phối hợp.",
        "cham_lai": "Đừng bỏ qua bước kiểm tra lịch và nguồn lực tối thiểu dù cảm hứng đang lên cao.",
    },
}

_TINH_PLAIN_2027 = {
    "Thiên Bồng": {
        "nhan": "góc nhìn táo bạo có khung giữ an toàn",
        "mo_ta": "Dễ nảy ra hướng đi khác lối mòn nhưng cần đặt sẵn giới hạn thời gian và chi phí.",
        "uu_tien": "Thử ý tưởng mới ở phạm vi nhỏ, ghi rõ điều kiện dừng nếu kết quả đi lệch dự kiến.",
    },
    "Thiên Nhậm": {
        "nhan": "góc nhìn bền bỉ, chắc từng bước",
        "mo_ta": "Hợp xây nền dài hạn, giữ cam kết đều đặn và hoàn tất việc đòi hỏi sự kiên nhẫn.",
        "uu_tien": "Chia mục tiêu lớn thành các chặng nhỏ và xử lý trọn từng phần không bỏ lửng.",
    },
    "Thiên Xung": {
        "nhan": "góc nhìn nhanh gọn, dứt khoát",
        "mo_ta": "Hợp tháo gỡ việc bị kẹt lâu, tăng tốc khâu chuẩn bị và giảm bớt khâu vòng vo.",
        "uu_tien": "Chọn một đầu việc tồn đọng quan trọng nhất để giải quyết gọn trong khung giờ.",
    },
    "Thiên Phụ": {
        "nhan": "góc nhìn học hỏi, nâng đỡ",
        "mo_ta": "Thuận cho trao đổi kiến thức, hướng dẫn đồng nghiệp mới và hoàn thiện kỹ năng nghề.",
        "uu_tien": "Dành thời gian đọc tài liệu chuẩn, nhờ người có kinh nghiệm góp ý hoặc kèm cặp nhóm nhỏ.",
    },
    "Thiên Cầm": {
        "nhan": "góc nhìn cân bằng từ điểm giữa",
        "mo_ta": "Giúp nhìn đủ các bên liên quan trước khi điều phối lịch hoặc dung hòa ý kiến trái chiều.",
        "uu_tien": "Tóm tắt chung mục tiêu của các bên để mọi người đồng thuận trên cùng một mặt bằng.",
    },
    "Thiên Tâm": {
        "nhan": "góc nhìn mạch lạc, chăm sóc",
        "mo_ta": "Hợp tổ chức lại quy trình, sắp xếp ưu tiên và chú ý sức khỏe thể chất lẫn tinh thần.",
        "uu_tien": "Lập bảng việc gọn theo thứ tự quan trọng và nhắc mình nghỉ ngắn giữa các phiên tập trung.",
    },
    "Thiên Trụ": {
        "nhan": "góc nhìn phản biện để làm vững",
        "mo_ta": "Dễ phát hiện chỗ hổng trong kế hoạch, câu chữ chưa chặt hoặc giả định chưa được kiểm tra.",
        "uu_tien": "Rà lại các điểm dễ phát sinh sai sót và chuẩn bị phương án dự phòng thực tế.",
    },
    "Thiên Anh": {
        "nhan": "góc nhìn sáng ý, giàu cảm hứng",
        "mo_ta": "Hợp phác thảo ý tưởng mới, thiết kế bố cục và diễn đạt câu chuyện cho dễ nhớ.",
        "uu_tien": "Ghi lại các ý tưởng thoáng qua vào sổ chung rồi chọn lọc lại khi đầu óc dịu xuống.",
    },
    "Thiên Nhuế": {
        "nhan": "góc nhìn soi chi tiết, bảo trì",
        "mo_ta": "Phù hợp kiểm tra chất lượng, sửa lỗi nhỏ tích tụ và chăm sóc lại các khâu vận hành quen.",
        "uu_tien": "Dọn lại các đầu việc lặt vặt còn bỏ sót và lắng nghe tín hiệu mệt mỏi của cơ thể.",
    },
}

_THAN_PLAIN_2027 = {
    "Trị Phù": {
        "nhan": "tác phong điềm đạm, dẫn dắt bằng sự rõ ràng",
        "mo_ta": "Giữ vai trò neo ổn định cho cả nhóm khi cần quyết định gọn và công bằng.",
        "phoi_hop": "Nói rõ mục tiêu chung trước khi giao việc, ưu tiên cách giải quyết minh bạch và tôn trọng.",
    },
    "Đằng Xà": {
        "nhan": "tác phong linh hoạt nhưng nên xác nhận lại",
        "mo_ta": "Nhạy với chi tiết thay đổi nhanh, dễ đổi ý nếu chưa chốt văn bản cụ thể.",
        "phoi_hop": "Sau mỗi cuộc gọi hay trao đổi nhanh, gửi lại ba dòng tóm tắt để cả hai phía cùng khớp.",
    },
    "Thái Âm": {
        "nhan": "tác phong lặng lẽ, ưu tiên chuẩn bị hậu trường",
        "mo_ta": "Hợp làm sâu trong yên tĩnh, quan sát tinh tế trước khi phát biểu trước tập thể.",
        "phoi_hop": "Trao đổi một đối một khi cần nói chuyện tế nhị và giữ kín thông tin chưa đến lúc công bố.",
    },
    "Lục Hợp": {
        "nhan": "tác phong phối hợp, đồng thuận",
        "mo_ta": "Thuận cho kết nối đối tác, ghép nhóm làm chung và tìm điểm gặp nhau giữa hai đề xuất.",
        "phoi_hop": "Lắng nghe nhu cầu chính của người đối diện rồi cùng thống nhất phần việc mỗi bên.",
    },
    "Câu Trần": {
        "nhan": "tác phong kiên nhẫn với khâu nhiều bước",
        "mo_ta": "Các thủ tục dễ kéo dài hơn dự kiến nên cần chừa sẵn thời gian đệm.",
        "phoi_hop": "Theo sát từng mốc bàn giao nhỏ thay vì chờ đến sát hạn mới kiểm tra toàn bộ.",
    },
    "Chu Tước": {
        "nhan": "tác phong diễn đạt gãy gọn, tránh lan man",
        "mo_ta": "Nhịp trao đổi bằng lời nói và tin nhắn khá sôi nổi, cần lọc bớt câu chữ dư.",
        "phoi_hop": "Kiểm tra lại giọng điệu trước khi gửi tin nhắn và giữ nội dung bám sát sự việc.",
    },
    "Cửu Địa": {
        "nhan": "tác phong vững vàng, hướng về đường dài",
        "mo_ta": "Ưu tiên giải pháp chắc chắn, tích lũy đều và giữ nền nếp sinh hoạt ổn định.",
        "phoi_hop": "Chọn cách làm ít ồn ào nhưng bền bỉ, xây dựng lòng tin qua việc hoàn thành đúng hẹn.",
    },
    "Cửu Thiên": {
        "nhan": "tác phong nhìn xa, đặt khung mục tiêu rộng",
        "mo_ta": "Dễ thấy bức tranh toàn cảnh và kết nối các việc rời rạc thành định hướng rõ.",
        "phoi_hop": "Chia sẻ tầm nhìn ngắn gọn trước rồi chốt lại một bước làm ngay trong hôm nay.",
    },
    "Huyền Vũ": {
        "nhan": "tác phong kín đáo, kiểm chứng kỹ nguồn tin",
        "mo_ta": "Thông tin dễ bị nhiễu hoặc hiểu lệch nếu chỉ truyền miệng, nên bám chứng từ rõ ràng.",
        "phoi_hop": "Xác nhận lại nguồn tin chính thức và lưu lại ghi chú ngắn sau mỗi thỏa thuận.",
    },
    "Bạch Hổ": {
        "nhan": "tác phong dứt khoát, giữ nhịp kiểm soát",
        "mo_ta": "Nhịp xử lý nhanh và mạnh, dễ tạo áp lực nếu không có bước giảm tốc hợp lý.",
        "phoi_hop": "Nói thẳng trọng tâm bằng giọng điềm tĩnh và chừa khoảng nghỉ giữa các phần việc căng.",
    },
}

_EXTRA_THAN_VN = {
    "玄": "Huyền Vũ",
    "虎": "Bạch Hổ",
    "五符": "Ngũ Phù",
    "六賊": "Lục Tặc",
    "唐符": "Đường Phù",
    "國印": "Quốc Ấn",
    "地符": "Địa Phù",
    "地籥": "Địa Thược",
    "天曹": "Thiên Tào",
    "天關": "Thiên Quan",
    "雨師": "Vũ Sư",
    "雷公": "Lôi Công",
    "風伯": "Phong Bá",
    "風雲": "Phong Vân",
}

_EXTRA_TINH_VN = {
    "咸池": "Hàm Trì",
    "天乙": "Thiên Ất",
    "天符": "Thiên Phù",
    "太乙": "Thái Ất",
    "太陰": "Thái Âm",
    "招搖": "Chiêu Dao",
    "攝提": "Nhiếp Đề",
    "軒轅": "Hiên Viên",
    "青龍": "Thanh Long",
}

_MON_CUNG_PLAIN_2027 = {
    "tỷ hòa": "nhịp tự thân đồng điệu với bối cảnh nên dễ giữ tốc độ ổn định.",
    "môn sinh cung": "bước chủ động của bạn dễ được xung quanh tiếp nhận êm và tạo thiện cảm.",
    "cung sinh môn": "bối cảnh xung quanh sẵn sàng nâng đỡ, thích hợp tận dụng đà sẵn có.",
    "môn khắc cung": "ý định đi khá mạnh so với bối cảnh, nên giảm bớt sự gắt khi trao đổi để giữ hòa khí.",
    "cung khắc môn": "bối cảnh đang đặt ra nhiều ràng buộc, nên chia nhỏ mục tiêu thay vì dồn hết một lượt.",
}

_NGUYEN_PLAIN_2027 = {
    "Thượng nguyên": "đầu đợt — hợp lên khung và thử bước nhỏ",
    "Trung nguyên": "giữa đợt — hợp duy trì nhịp và phối hợp đều",
    "Hạ nguyên": "cuối đợt — hợp tổng kết, khép gọn việc dở",
}

_FOCUS_ANGLES_2027 = {
    "cong_viec": "Áp dụng cho công việc: giữ một đầu việc chính thật rõ rồi mới chuyển sang việc phụ.",
    "hop_tac": "Áp dụng cho hợp tác: chốt rõ vai trò, hạn phản hồi và tiêu chí hoàn thành bằng ghi chú ngắn.",
    "tai_chinh": "Áp dụng cho chi tiêu cá nhân: đối chiếu dòng tiền thực có trước khi mở thêm khoản cam kết mới.",
    "suc_khoe": "Áp dụng cho nhịp sinh hoạt: xen kẽ nghỉ ngắn, uống đủ nước và giữ giờ ngủ đều đặn.",
    "di_chuyen": "Áp dụng cho đi lại: chừa thêm thời gian đệm và kiểm tra lại địa điểm trước khi xuất phát.",
    "hoc_tap": "Áp dụng cho học tập: đọc chậm một phần cốt lõi rồi tự ghi lại bằng lời của chính mình.",
}


def _ngu_hanh_relation(mon_nh: str, cung_nh: str) -> str:
    if not mon_nh or not cung_nh:
        return ""
    if mon_nh == cung_nh:
        return "tỷ hòa"
    if _NGU_HANH_SINH.get(mon_nh) == cung_nh:
        return "môn sinh cung"
    if _NGU_HANH_SINH.get(cung_nh) == mon_nh:
        return "cung sinh môn"
    if _NGU_HANH_KHAC.get(mon_nh) == cung_nh:
        return "môn khắc cung"
    if _NGU_HANH_KHAC.get(cung_nh) == mon_nh:
        return "cung khắc môn"
    return ""


def _translate_can_chi_zh(raw: str) -> str:
    if not raw:
        return ""
    parts = []
    for ch in raw:
        if ch in CAN_VN:
            parts.append(CAN_VN[ch])
        elif ch in CHI_VN:
            parts.append(CHI_VN[ch])
        elif ch in CUNG_VN:
            parts.append(CUNG_VN[ch])
    return " ".join(parts)


def _translate_chi_list(raw: str) -> list[str]:
    return [CHI_VN[ch] for ch in (raw or "") if ch in CHI_VN]


def _is_real_int(val) -> bool:
    return isinstance(val, int) and not isinstance(val, bool)


def _resolve_than_vn(than_zh, than_vn="") -> str:
    zh = _strip_empty_or_none_text(than_zh)
    vn = _strip_empty_or_none_text(than_vn)
    if zh in THAN_VN:
        return THAN_VN[zh]
    if zh in _EXTRA_THAN_VN:
        return _EXTRA_THAN_VN[zh]
    if vn in THAN_VN:
        return THAN_VN[vn]
    if vn in _EXTRA_THAN_VN:
        return _EXTRA_THAN_VN[vn]
    return vn


def _resolve_tinh_vn(tinh_zh, tinh_vn="") -> str:
    zh = _strip_empty_or_none_text(tinh_zh)
    vn = _strip_empty_or_none_text(tinh_vn)
    if zh in TINH_VN:
        return TINH_VN[zh]
    if zh in _EXTRA_TINH_VN:
        return _EXTRA_TINH_VN[zh]
    if vn in TINH_VN:
        return TINH_VN[vn]
    if vn in _EXTRA_TINH_VN:
        return _EXTRA_TINH_VN[vn]
    return vn


def _format_input_timestamp_vn(inp: dict) -> str:
    year = inp.get("year")
    month = inp.get("month")
    day = inp.get("day")
    hour = inp.get("hour")
    minute = inp.get("minute", 0)
    if all(_is_real_int(v) for v in (year, month, day, hour)):
        mm = minute if _is_real_int(minute) else 0
        return f"{hour:02d}:{mm:02d} ngày {day:02d}/{month:02d}/{year}"
    return "thời điểm chưa ghi rõ"


def _strip_empty_or_none_text(val) -> str:
    return val.strip() if isinstance(val, str) else ""


def build_ky_mon_hourly_3layer_reading(
    state: dict | None,
    *,
    focus: str | None = None,
) -> dict:
    """Dựng bản đọc Kỳ Môn Độn Giáp theo giờ gồm 3 tầng đời thường 2027 (0-LLM, tất định).

    Tương thích ngược 100%: không sửa cấu trúc trả về của `cast()` và không thay đổi
    các khóa sẵn có của `interpret_personal_chart()`.

    Args:
        state: kết quả trả về từ `engine.ky_mon.cast(...)` (hoặc dict tối thiểu).
        focus: tùy chọn mã chủ đề đời sống (`cong_viec`, `hop_tac`, `tai_chinh`,
            `suc_khoe`, `di_chuyen`, `hoc_tap`).

    Returns:
        dict có 3 tầng:
        - `layer_1_doi_thuong`: ngôn ngữ đời thường Việt Nam bình dân (0 chữ Hán,
          0 nhãn đánh giá tốt xấu cực đoan hay hù dọa).
        - `layer_2_cau_truc`: phân tích cấu trúc Cung / Môn / Tinh / Thần / Can–Chi /
          Tuần Không tất định từ kết quả thật của `engine/ky_mon/`.
        - `layer_3_co_truyen`: khung tham chiếu Kỳ Môn Độn Giáp cổ thuộc phạm vi
          công cộng, không bịa tên sách hiện đại hay số trang.
    """
    st = state if isinstance(state, dict) else {}
    method = _strip_empty_or_none_text(st.get("method")) or "chabu"
    method_vn = _METHOD_LABELS_VN.get(method, method)
    inp = st.get("input") if isinstance(st.get("input"), dict) else {}
    time_label = _format_input_timestamp_vn(inp)

    thien = _lookup_by_cung(st.get("thien_ban"))
    dia = _lookup_by_cung(st.get("dia_ban"))
    mon = _lookup_by_cung(st.get("mon"))
    tinh = _lookup_by_cung(st.get("tinh"))
    than = _lookup_by_cung(st.get("than"))

    bai_cuc = st.get("bai_cuc") if isinstance(st.get("bai_cuc"), dict) else {}
    duong_am = _strip_empty_or_none_text(bai_cuc.get("duong_am"))
    cuc_so = bai_cuc.get("cuc_so") if _is_real_int(bai_cuc.get("cuc_so")) else None
    nguyen = _strip_empty_or_none_text(bai_cuc.get("nguyen"))
    tiet_khi_zh = _strip_empty_or_none_text(st.get("tiet_khi_zh"))
    tiet_khi_vn = _strip_empty_or_none_text(st.get("tiet_khi_vn")) or TIET_KHI_VN.get(tiet_khi_zh, "")

    # ─── Tứ trụ (Can–Chi) ───
    raw_tu_tru = st.get("tu_tru") if isinstance(st.get("tu_tru"), dict) else {}
    tu_tru_vn: dict[str, dict] = {}
    for key in ("year", "month", "day", "hour"):
        p = raw_tu_tru.get(key)
        if not isinstance(p, dict):
            continue
        can = p.get("can") if isinstance(p.get("can"), dict) else {}
        chi = p.get("chi") if isinstance(p.get("chi"), dict) else {}
        can_vn = _strip_empty_or_none_text(can.get("vn")) or CAN_VN.get(_strip_empty_or_none_text(can.get("zh")), "")
        chi_vn = _strip_empty_or_none_text(chi.get("vn")) or CHI_VN.get(_strip_empty_or_none_text(chi.get("zh")), "")
        tu_tru_vn[key] = {
            "zh": _strip_empty_or_none_text(p.get("zh")),
            "can_vn": can_vn,
            "chi_vn": chi_vn,
            "can_chi_vn": f"{can_vn} {chi_vn}".strip(),
            "can_ngu_hanh": _strip_empty_or_none_text(can.get("ngu_hanh")),
        }

    # ─── Tuần Thủ & Tuần Không ───
    tuan_thu_zh = _strip_empty_or_none_text(st.get("tuan_thu"))
    tuan_thu_vn = _translate_can_chi_zh(tuan_thu_zh)
    raw_tk = st.get("tuan_khong") if isinstance(st.get("tuan_khong"), dict) else {}
    ngay_khong_zh = _strip_empty_or_none_text(raw_tk.get("日空"))
    gio_khong_zh = _strip_empty_or_none_text(raw_tk.get("時空"))
    ngay_khong_vn = _translate_chi_list(ngay_khong_zh)
    gio_khong_vn = _translate_chi_list(gio_khong_zh)
    cung_gio_khong = list(dict.fromkeys(_CHI_TO_CUNG_VN[ch] for ch in gio_khong_zh if ch in _CHI_TO_CUNG_VN))
    huong_gio_khong = [
        CUNG_DIRECTION.get(next((z for z, v in CUNG_VN.items() if v == c_vn), ""), c_vn)
        for c_vn in cung_gio_khong
    ]

    # ─── Trực Phù / Trực Sử / Thiên Ất / Mã tinh ───
    tpts = st.get("tri_phu_tri_su") if isinstance(st.get("tri_phu_tri_su"), dict) else {}
    tp_can_raw = tpts.get("tri_phu_can") if isinstance(tpts.get("tri_phu_can"), list) else []
    tp_can_zh = " / ".join(str(x) for x in tp_can_raw if x)
    tp_can_vn_parts = [_translate_can_chi_zh(str(x)) for x in tp_can_raw if x]
    tp_can_vn = " (ẩn " + tp_can_vn_parts[1] + ")" if len(tp_can_vn_parts) >= 2 and tp_can_vn_parts[1] else ""
    tp_can_vn = (tp_can_vn_parts[0] + tp_can_vn) if tp_can_vn_parts else ""

    tp_tinh_cung = tpts.get("tri_phu_tinh_cung") if isinstance(tpts.get("tri_phu_tinh_cung"), list) else []
    tp_tinh_zh = str(tp_tinh_cung[0]) if len(tp_tinh_cung) >= 1 and tp_tinh_cung[0] else ""
    tp_cung_goc_zh = str(tp_tinh_cung[1]) if len(tp_tinh_cung) >= 2 and tp_tinh_cung[1] else ""
    tp_tinh_vn = _resolve_tinh_vn(tp_tinh_zh)
    tp_cung_goc_vn = CUNG_VN.get(tp_cung_goc_zh, "")

    tp_landing_vn = next((c_vn for c_vn, cell in than.items() if cell.get("than_zh") == "符"), "")
    tp_landing_dir = than.get(tp_landing_vn, {}).get("direction", "") if tp_landing_vn else ""

    ts_mon_cung = tpts.get("tri_su_mon_cung") if isinstance(tpts.get("tri_su_mon_cung"), list) else []
    ts_mon_zh = str(ts_mon_cung[0]) if len(ts_mon_cung) >= 1 and ts_mon_cung[0] else ""
    ts_cung_zh = str(ts_mon_cung[1]) if len(ts_mon_cung) >= 2 and ts_mon_cung[1] else ""
    ts_mon_vn = MON_VN.get(ts_mon_zh, "")
    ts_cung_vn = CUNG_VN.get(ts_cung_zh, "")
    ts_dir = CUNG_DIRECTION.get(ts_cung_zh, "")

    ts_lookup_cung = ts_cung_vn if ts_cung_vn and ts_cung_vn != "Trung" else ("Khôn" if "Khôn" in mon else ts_cung_vn)
    if not ts_mon_vn and ts_lookup_cung in mon:
        ts_mon_vn = _strip_empty_or_none_text(mon[ts_lookup_cung].get("mon_vn"))
        ts_mon_zh = _strip_empty_or_none_text(mon[ts_lookup_cung].get("mon_zh"))

    ts_than_cell = than.get(ts_lookup_cung, {})
    ts_than_vn = _resolve_than_vn(ts_than_cell.get("than_zh"), ts_than_cell.get("than_vn"))
    ts_tinh_cell = tinh.get(ts_cung_vn, {})
    ts_tinh_fallback_cell = tinh.get(ts_lookup_cung, {})
    ts_tinh_vn = _resolve_tinh_vn(ts_tinh_cell.get("tinh_zh"), ts_tinh_cell.get("tinh_vn")) or _resolve_tinh_vn(
        ts_tinh_fallback_cell.get("tinh_zh"), ts_tinh_fallback_cell.get("tinh_vn")
    )
    ts_mon_nh = MON_NGU_HANH.get(ts_mon_zh, "") or _strip_empty_or_none_text(mon.get(ts_lookup_cung, {}).get("ngu_hanh"))
    ts_cung_nh = CUNG_NGU_HANH.get(ts_cung_zh, "") or _strip_empty_or_none_text(mon.get(ts_lookup_cung, {}).get("cung_ngu_hanh"))
    ts_relation = _ngu_hanh_relation(ts_mon_nh, ts_cung_nh)

    # Nếu chưa có Trực Sử (ví dụ bàn ngày hoặc dict rút gọn), lấy môn/tinh/thần đầu tiên nếu có
    fallback_cung_vn = tp_landing_vn or next(iter(mon.keys()), "")
    fb_tinh_cell = tinh.get(fallback_cung_vn, {})
    fb_than_cell = than.get(fallback_cung_vn, {})
    eff_mon_vn = ts_mon_vn or _strip_empty_or_none_text(mon.get(fallback_cung_vn, {}).get("mon_vn"))
    eff_tinh_vn = tp_tinh_vn or ts_tinh_vn or _resolve_tinh_vn(fb_tinh_cell.get("tinh_zh"), fb_tinh_cell.get("tinh_vn"))
    eff_than_vn = ts_than_vn or _resolve_than_vn(fb_than_cell.get("than_zh"), fb_than_cell.get("than_vn"))

    thien_at_zh = _strip_empty_or_none_text(st.get("thien_at"))
    thien_at_vn = _resolve_tinh_vn(thien_at_zh)

    raw_ma = st.get("ma_tinh") if isinstance(st.get("ma_tinh"), dict) else {}
    ma_tinh_struct = {
        "dich_ma_zh": _strip_empty_or_none_text(raw_ma.get("驛馬")),
        "dich_ma_vn": _translate_can_chi_zh(_strip_empty_or_none_text(raw_ma.get("驛馬"))),
        "thien_ma_zh": _strip_empty_or_none_text(raw_ma.get("天馬")),
        "thien_ma_vn": _translate_can_chi_zh(_strip_empty_or_none_text(raw_ma.get("天馬"))),
        "dinh_ma_zh": _strip_empty_or_none_text(raw_ma.get("丁馬")),
        "dinh_ma_vn": _translate_can_chi_zh(_strip_empty_or_none_text(raw_ma.get("丁馬"))),
    }

    # ─── Bản đồ 9 cung + Tam Kỳ + Cách cục ───
    cung_vn_to_zh = {v: k for k, v in CUNG_VN.items()}
    cuu_cung_struct: list[dict] = []
    tam_ky_thien: list[dict] = []
    for c_vn in _CUU_CUNG_ORDER:
        t_cell = thien.get(c_vn, {})
        d_cell = dia.get(c_vn, {})
        m_cell = mon.get(c_vn, {})
        ti_cell = tinh.get(c_vn, {})
        th_cell = than.get(c_vn, {})
        c_zh = (
            _strip_empty_or_none_text(t_cell.get("cung_zh"))
            or _strip_empty_or_none_text(d_cell.get("cung_zh"))
            or _strip_empty_or_none_text(ti_cell.get("cung_zh"))
            or cung_vn_to_zh.get(c_vn, "")
        )
        direction = (
            _strip_empty_or_none_text(t_cell.get("direction"))
            or _strip_empty_or_none_text(ti_cell.get("direction"))
            or CUNG_DIRECTION.get(c_zh, "")
        )
        c_nh = (
            _strip_empty_or_none_text(t_cell.get("cung_ngu_hanh"))
            or _strip_empty_or_none_text(ti_cell.get("cung_ngu_hanh"))
            or CUNG_NGU_HANH.get(c_zh, "")
        )
        thien_can_zh = _strip_empty_or_none_text(t_cell.get("can_zh"))
        thien_can_vn = _strip_empty_or_none_text(t_cell.get("can_vn")) or CAN_VN.get(thien_can_zh, "")
        dia_can_zh = _strip_empty_or_none_text(d_cell.get("can_zh"))
        dia_can_vn = _strip_empty_or_none_text(d_cell.get("can_vn")) or CAN_VN.get(dia_can_zh, "")
        m_vn = _strip_empty_or_none_text(m_cell.get("mon_vn"))
        m_nh = _strip_empty_or_none_text(m_cell.get("ngu_hanh")) or MON_NGU_HANH.get(_strip_empty_or_none_text(m_cell.get("mon_zh")), "")
        ti_vn = _resolve_tinh_vn(ti_cell.get("tinh_zh"), ti_cell.get("tinh_vn"))
        ti_nh = _strip_empty_or_none_text(ti_cell.get("ngu_hanh")) or TINH_NGU_HANH.get(_strip_empty_or_none_text(ti_cell.get("tinh_zh")), "")
        th_vn = _resolve_than_vn(th_cell.get("than_zh"), th_cell.get("than_vn"))

        if thien_can_zh in TAM_KY_FULL_NAME:
            tam_ky_thien.append({
                "cung_vn": c_vn,
                "direction": direction,
                "can_vn": thien_can_vn,
                "ten_ky": TAM_KY_FULL_NAME[thien_can_zh]["vn"],
            })

        cuu_cung_struct.append({
            "cung_vn": c_vn,
            "direction": direction,
            "cung_ngu_hanh": c_nh,
            "thien_can_vn": thien_can_vn,
            "thien_can_ngu_hanh": _strip_empty_or_none_text(t_cell.get("ngu_hanh")) or CAN_NGU_HANH.get(thien_can_zh, ""),
            "dia_can_vn": dia_can_vn,
            "dia_can_ngu_hanh": _strip_empty_or_none_text(d_cell.get("ngu_hanh")) or CAN_NGU_HANH.get(dia_can_zh, ""),
            "mon_vn": m_vn,
            "mon_ngu_hanh": m_nh,
            "tinh_vn": ti_vn,
            "tinh_ngu_hanh": ti_nh,
            "than_vn": th_vn,
            "is_tuan_khong_gio": c_vn in cung_gio_khong,
            "is_tri_phu_landing": bool(tp_landing_vn and c_vn == tp_landing_vn),
            "is_tri_su_landing": bool(ts_cung_vn and c_vn == ts_cung_vn),
            "mon_cung_relation": _ngu_hanh_relation(m_nh, c_nh) if m_vn else "",
        })

    cach_cuc_list = st.get("cach_cuc_detected") if isinstance(st.get("cach_cuc_detected"), list) else []
    cach_cuc_struct = []
    for cc in cach_cuc_list:
        if not isinstance(cc, dict):
            continue
        c_raw = _strip_empty_or_none_text(cc.get("cung_phat_hien"))
        cach_cuc_struct.append({
            "name": _strip_empty_or_none_text(cc.get("name")),
            "cung_vn": CUNG_VN.get(c_raw, c_raw),
            "chi_tiet": _strip_empty_or_none_text(cc.get("chi_tiet")),
            "loai": _strip_empty_or_none_text(cc.get("loai")),
        })

    # ─── Tầng 1: Ngôn ngữ đời thường 2027 (0 chữ Hán, 0 nhãn đánh giá hù dọa) ───
    if "Dương" in duong_am:
        polarity_label = "giai đoạn mở rộng theo nhịp tiến dần"
        polarity_short = "mở rộng từng bước"
    elif "Âm" in duong_am:
        polarity_label = "giai đoạn thu gọn, tinh chỉnh và hoàn thiện"
        polarity_short = "thu gọn và tinh chỉnh"
    else:
        polarity_label = "nhịp điều phối cân bằng theo thời điểm hiện tại"
        polarity_short = "giữ nhịp cân bằng"

    nhip_nen_parts = [polarity_label]
    if cuc_so is not None:
        nhip_nen_parts.append(f"mức {cuc_so}/9")
    if nguyen in _NGUYEN_PLAIN_2027:
        nhip_nen_parts.append(_NGUYEN_PLAIN_2027[nguyen])
    nhip_nen = ", ".join(nhip_nen_parts) + "."

    mon_info = _MON_PLAIN_2027.get(eff_mon_vn)
    tinh_info = _TINH_PLAIN_2027.get(eff_tinh_vn)
    than_info = _THAN_PLAIN_2027.get(eff_than_vn)

    hanh_dong_chinh = (
        f"Trọng tâm giờ này là {mon_info['nhan']}. {mon_info['mo_ta']}"
        if mon_info
        else "Chưa đủ dữ liệu nhịp hành động riêng của giờ này; nên đi chậm và làm rõ mục tiêu trước."
    )
    phong_cach_nhin_nhan = (
        f"Góc nhìn nổi bật là {tinh_info['nhan']}. {tinh_info['mo_ta']}"
        if tinh_info
        else "Giữ góc nhìn bình tĩnh, kiểm chứng thông tin từ nguồn tin cậy trước khi chốt."
    )
    if than_info:
        cach_phoi_hop = f"Phong cách phối hợp gợi ý: {than_info['nhan']}. {than_info['phoi_hop']}"
    else:
        cach_phoi_hop = "Ưu tiên trao đổi rõ ràng, ghi ngắn gọn người phụ trách và thời điểm phản hồi."
    if tp_landing_dir and tp_landing_vn and tp_landing_vn != ts_lookup_cung:
        cach_phoi_hop += f" Khi cần điểm neo bình tĩnh để bàn bạc, có thể quay về hướng {tp_landing_dir}."

    quan_he_cua_cung = (
        f"Độ khớp giữa nhịp hành động và bối cảnh: {_MON_CUNG_PLAIN_2027[ts_relation]}"
        if ts_relation in _MON_CUNG_PLAIN_2027
        else "Độ khớp với bối cảnh phụ thuộc nhiều vào cách bạn sắp xếp thứ tự ưu tiên ngay lúc bắt đầu."
    )

    huong_tham_khao: list[dict] = []
    if tp_landing_dir:
        huong_tham_khao.append({
            "huong": tp_landing_dir,
            "vai_tro": "điểm neo trao đổi bình tĩnh",
            "co_khoang_dem": tp_landing_vn in cung_gio_khong,
        })
    if ts_dir and ts_dir != tp_landing_dir:
        huong_tham_khao.append({
            "huong": ts_dir,
            "vai_tro": "trọng tâm hành động của khung giờ",
            "co_khoang_dem": ts_lookup_cung in cung_gio_khong,
        })
    open_role_map = {
        "Khai": "mở đầu và triển khai",
        "Hưu": "nghỉ ngơi và kết nối",
        "Sinh": "gieo mầm và tạo đà",
    }
    seen_dirs = {item["huong"] for item in huong_tham_khao}
    for c_vn in _CUU_CUNG_ORDER:
        m_cell = mon.get(c_vn, {})
        m_vn = _strip_empty_or_none_text(m_cell.get("mon_vn"))
        d_txt = _strip_empty_or_none_text(m_cell.get("direction"))
        if m_vn in open_role_map and d_txt and d_txt not in seen_dirs:
            seen_dirs.add(d_txt)
            huong_tham_khao.append({
                "huong": d_txt,
                "vai_tro": f"hướng gợi ý để {open_role_map[m_vn]}",
                "co_khoang_dem": c_vn in cung_gio_khong,
            })

    if huong_gio_khong:
        khoang_dem_kiem_tra = (
            f"Khung giờ này có khoảng đệm cần rà lại ở hướng {', '.join(huong_gio_khong)}. "
            "Trước khi chốt lịch, gửi tệp hoặc thống nhất chi phí liên quan, bạn nên kiểm tra lại một lượt."
        )
    else:
        khoang_dem_kiem_tra = (
            "Không có hướng nào trùng khoảng đệm của giờ trong dữ liệu hiện có; vẫn nên rà lại thông tin trước khi chốt."
        )

    viec_nen_uu_tien = []
    if mon_info:
        viec_nen_uu_tien.append(mon_info["uu_tien"])
    if tinh_info:
        viec_nen_uu_tien.append(tinh_info["uu_tien"])
    if than_info:
        viec_nen_uu_tien.append(than_info["phoi_hop"])
    if not viec_nen_uu_tien:
        viec_nen_uu_tien.append("Ưu tiên hoàn tất một đầu việc nhỏ, rõ tiêu chí và dễ kiểm tra ngay.")

    viec_nen_de_nhip_cham = []
    if mon_info:
        viec_nen_de_nhip_cham.append(mon_info["cham_lai"])
    if huong_gio_khong:
        viec_nen_de_nhip_cham.append(
            f"Hạn chế chốt gấp các cam kết xoay quanh hướng {', '.join(huong_gio_khong)} khi chưa kiểm tra đủ thông tin."
        )
    elif nguyen == "Hạ nguyên":
        viec_nen_de_nhip_cham.append("Tránh mở đồng loạt nhiều việc mới khi các việc cũ của đợt trước chưa khép gọn.")
    else:
        viec_nen_de_nhip_cham.append("Tránh quyết định dựa vào cảm tính nhanh mà bỏ qua bước đối chiếu lịch thực tế.")

    gio_head = (
        f"{inp['hour']:02d}:{inp.get('minute', 0) if _is_real_int(inp.get('minute')) else 0:02d}"
        if _is_real_int(inp.get("hour"))
        else "hiện tại"
    )
    tiet_suffix = f" ({tiet_khi_vn})" if tiet_khi_vn else ""
    tieu_de_nhan = mon_info["nhan"] if mon_info else polarity_short
    tieu_de = f"Gợi ý khung giờ {gio_head}{tiet_suffix}: {tieu_de_nhan.capitalize()}"

    tom_tat_parts = []
    if mon_info:
        tom_tat_parts.append(f"Khung giờ này hợp {mon_info['nhan']}, đi theo mạch {polarity_short}.")
    else:
        tom_tat_parts.append(f"Khung giờ này đi theo mạch {polarity_short}.")
    if tinh_info and than_info:
        tom_tat_parts.append(
            f"Bạn nên giữ {tinh_info['nhan']} và {than_info['nhan']}."
        )
    elif tinh_info:
        tom_tat_parts.append(f"Bạn nên giữ {tinh_info['nhan']}.")

    cau_goi_y = (
        f"Làm một bước vừa sức theo {mon_info['nhan']}, kiểm tra lại trước khi chốt."
        if mon_info
        else "Giữ nhịp rõ ràng, làm gọn từng việc và rà lại thông tin trước khi chốt."
    )

    layer_1: dict = {
        "tieu_de": tieu_de,
        "tom_tat_gio": " ".join(tom_tat_parts),
        "nhip_nen": nhip_nen,
        "hanh_dong_chinh": hanh_dong_chinh,
        "phong_cach_nhin_nhan": phong_cach_nhin_nhan,
        "cach_phoi_hop": cach_phoi_hop,
        "quan_he_cua_cung": quan_he_cua_cung,
        "huong_tham_khao": huong_tham_khao,
        "khoang_dem_kiem_tra": khoang_dem_kiem_tra,
        "viec_nen_uu_tien": viec_nen_uu_tien,
        "viec_nen_de_nhip_cham": viec_nen_de_nhip_cham,
        "cau_goi_y_mot_cau": cau_goi_y,
        "luu_y_su_dung": (
            "Đây là khung gợi ý tự quan sát và sắp xếp nhịp làm việc đời thường, "
            "không phải lời khẳng định cố định về kết quả."
        ),
    }
    focus_key = _strip_empty_or_none_text(focus).lower()
    if focus_key in _FOCUS_ANGLES_2027:
        layer_1["goc_theo_chu_de"] = _FOCUS_ANGLES_2027[focus_key]

    # ─── Tầng 2: Phân tích cấu trúc tất định ───
    da_thanh_note = _strip_empty_or_none_text(st.get("da_thanh_ghi_chu"))
    layer_2 = {
        "phuong_phap": {
            "ma": method,
            "ten_vn": method_vn,
            "ghi_chu_da_thanh": da_thanh_note,
        },
        "thoi_diem": {
            "year": inp.get("year"),
            "month": inp.get("month"),
            "day": inp.get("day"),
            "hour": inp.get("hour"),
            "minute": inp.get("minute"),
            "tiet_khi_vn": tiet_khi_vn,
            "tiet_khi_zh": tiet_khi_zh,
        },
        "bai_cuc": {
            "duong_am": duong_am,
            "cuc_so": cuc_so,
            "nguyen": nguyen,
            "raw_zh": _strip_empty_or_none_text(bai_cuc.get("raw_zh")),
        },
        "tu_tru": tu_tru_vn,
        "tuan_thu": {
            "zh": tuan_thu_zh,
            "vn": tuan_thu_vn,
        },
        "tuan_khong": {
            "ngay_zh": ngay_khong_zh,
            "ngay_vn": ngay_khong_vn,
            "gio_zh": gio_khong_zh,
            "gio_vn": gio_khong_vn,
            "cung_gio_khong": cung_gio_khong,
        },
        "truc_dieu_hanh": {
            "tri_phu_can_zh": tp_can_zh,
            "tri_phu_can_vn": tp_can_vn,
            "tri_phu_tinh_zh": tp_tinh_zh,
            "tri_phu_tinh_vn": tp_tinh_vn,
            "tri_phu_cung_goc_zh": tp_cung_goc_zh,
            "tri_phu_cung_goc_vn": tp_cung_goc_vn,
            "tri_phu_cung_hien_tai_vn": tp_landing_vn,
            "tri_su_mon_zh": ts_mon_zh,
            "tri_su_mon_vn": ts_mon_vn,
            "tri_su_cung_zh": ts_cung_zh,
            "tri_su_cung_vn": ts_cung_vn,
            "tri_su_huong": ts_dir,
            "tri_su_than_cung_vn": ts_than_vn,
            "tri_su_tinh_cung_vn": ts_tinh_vn,
            "tri_su_quan_he_ngu_hanh": ts_relation,
            "thien_at_zh": thien_at_zh,
            "thien_at_vn": thien_at_vn,
        },
        "ma_tinh": ma_tinh_struct,
        "cung_tam_ky_thien": tam_ky_thien,
        "cuu_cung": cuu_cung_struct,
        "cach_cuc_phat_hien": cach_cuc_struct,
        "ghi_chu_ky_thuat": (
            "Bàn ngày tham chiếu (Kim Hàm Ngọc Kính) không chia Tứ trụ giờ, Tuần Không giờ hay cặp Trị Phù / Trực Sử như bàn giờ."
            if method == "gpan"
            else (
                "Trung cung (số 5) theo quy thức chuyển bàn không mang Bát Môn và Bát Thần riêng; "
                "khi đối chiếu cấu trúc bàn giờ thường xét kèm cung Khôn (số 2)."
            )
        ),
    }

    # ─── Tầng 3: Nguồn cổ truyền phạm vi công cộng ───
    is_gpan = method == "gpan"
    chart_kind_l3 = "bàn ngày tham chiếu" if is_gpan else "bàn giờ"
    source_kind_l3 = "bàn ngày tham chiếu" if is_gpan else "hệ chuyển bàn theo giờ"
    cuc_part = (
        f"số {cuc_so}"
        if (cuc_so is not None and "cục" in duong_am.lower())
        else (f"cục {cuc_so}" if cuc_so is not None else "")
    )
    cuc_desc_l3 = " ".join(x for x in (duong_am, cuc_part) if x).strip()
    if nguyen:
        cuc_desc_l3 = f"{cuc_desc_l3} ({nguyen})" if cuc_desc_l3 else nguyen
    l3_facts = []
    if cuc_desc_l3:
        l3_facts.append(cuc_desc_l3)
    if tiet_khi_vn:
        l3_facts.append(f"tiết {tiet_khi_vn}")
    if tp_tinh_vn and tp_landing_vn:
        l3_facts.append(f"Trị Phù theo sao {tp_tinh_vn} đóng tại cung {tp_landing_vn}")
    if ts_mon_vn and ts_cung_vn:
        l3_facts.append(f"Trực Sử là cửa {ts_mon_vn} tại cung {ts_cung_vn}")
    if gio_khong_vn:
        l3_facts.append(f"Tuần Không giờ tại {', '.join(gio_khong_vn)}")
    if tam_ky_thien:
        l3_facts.append(f"{len(tam_ky_thien)} cung Thiên Bàn mang Tam Kỳ")

    tom_tat_tu_tuong_goc = (
        f"Theo khung Kỳ Môn Độn Giáp cổ, {chart_kind_l3} đang xét ghi nhận "
        + ("; ".join(l3_facts) if l3_facts else f"dữ liệu cơ bản chưa đầy đủ các tầng {chart_kind_l3}")
        + ". Phép cổ truyền xem đây là bản đồ tương quan thời–không để người đọc tự soi nhịp ứng xử, "
        "không xem là định mệnh cố định."
    )

    thu_tu_doc_co_dien = (
        [
            "Xác định Dương Độn hay Âm Độn của ngày đang xét theo lịch Can–Chi ngày.",
            "Định đại hướng tham chiếu từ bố cục Bát Môn, sao và thần của bàn ngày tham chiếu.",
            "Đối chiếu tương quan Ngũ Hành giữa cửa và cung để chọn nhịp sắp xếp đại cục trong ngày.",
            "Ghi rõ đây là bàn ngày tham chiếu (không chi tiết theo từng khung hai giờ như bàn giờ).",
        ]
        if is_gpan
        else [
            "Xác định tiết khí, Dương Độn hay Âm Độn, cục số và nguyên (Thượng, Trung, Hạ) từ Can–Chi ngày giờ.",
            "Định Tuần Thủ, cặp Tuần Không ngày–giờ, sao Trị Phù và cửa Trực Sử làm trục theo dõi của bàn giờ.",
            "Đối chiếu tương quan Ngũ Hành giữa cửa và cung, cùng Thiên Bàn, Địa Bàn, Cửu Tinh, Bát Thần và cách cục nổi lên.",
            "Luôn ghi rõ phái lập bàn vì giữa phái Sách Bổ và phái Đặt Nhuận có thể khác cục tại cùng một mốc lịch.",
        ]
    )

    layer_3 = {
        "nguon_co_truyen": f"Kỳ Môn Độn Giáp cổ (tài liệu công cộng truyền thống, {source_kind_l3})",
        "he_quy_chieu": "Cửu Cung Lạc Thư · Tam Kỳ Lục Nghi · Bát Môn · Cửu Tinh · Bát Thần · Dương Độn / Âm Độn theo tiết khí",
        "thu_tu_doc_co_dien": thu_tu_doc_co_dien,
        "tom_tat_tu_tuong_goc": tom_tat_tu_tuong_goc,
        "pham_vi_va_gioi_han": (
            "Nội dung tầng này giữ ở phạm vi khung tham chiếu Kỳ Môn Độn Giáp cổ thuộc tài sản công cộng; "
            "không viện dẫn sách in hiện đại, không gán trích dẫn ấn bản giả và không đưa lời khẳng định vận mệnh tuyệt đối."
        ),
        "la_nguon_cong_cong": True,
        "khong_doan_van_cung": True,
    }

    return {
        "version": "ky_mon_hourly_3layer_2027_v1",
        "mon_hoc": "ky_mon_don_giap",
        "loai_ban": "ban_ngay_tham_chieu" if method == "gpan" else "ban_gio",
        "method": method,
        "thoi_diem_nhan": time_label,
        "layer_1_doi_thuong": layer_1,
        "layer_2_cau_truc": layer_2,
        "layer_3_co_truyen": layer_3,
    }


def list_founder_data() -> dict:
    """Founder hardcoded data — used by /api/ky-mon/personal-reading default."""
    return {
        "year": 1988, "month": 6, "day": 5, "hour": 23, "minute": 30,
        "name": "Founder (CEO ngantin.vn)",
        "note": "Birth confirmed via Birth Hour Quiz v2 + qualitative early-Tý profile.",
    }
