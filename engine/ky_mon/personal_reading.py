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

from .constants import CUNG_VN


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
    return {c.get("cung_vn", ""): c for c in items or []}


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
                ("Thiên Bàn", "Canh 庚"),
                ("Địa Bàn", "Kỷ 己"),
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
            tam_ky_names = {"乙": "Nhật kỳ 日奇", "丙": "Nguyệt kỳ 月奇", "丁": "Tinh kỳ 星奇"}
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
                        ("Thiên Bàn", "Ất 乙 (Nhật Kỳ — mặt trời)"),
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
                        ("Môn", "Tử 死 (đại hung)"),
                        ("Tinh", "Thiên Anh 英 (hung — sao xấu)"),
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
                        ("Môn", "Sinh 生 (đại cát)"),
                        ("Tinh", "Thiên Bồng 蓬 (đại hung — thủy tặc)"),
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
                        ("Thiên Bàn", "Đinh 丁 (Tinh kỳ)"),
                        ("Môn", "Hưu 休"),
                        ("Tinh", "Thiên Tâm 心 (đại cát — y dược)"),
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
                ("Trung cung Thiên Bàn", "Quý 癸 (Thủy âm)"),
                ("Trung cung Địa Bàn", "Quý 癸 (Thủy âm)"),
                ("Ngũ hành", "Thủy âm đôi tại Trung cung"),
            ],
            "paradigm": (
                "Quý 癸 Thiên + Quý 癸 Địa cùng Trung cung là hình tượng Thủy âm đôi "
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
            "đối chiếu Đằng Xà + Câu Trần + Chu Tước (3 hung). Tỉ lệ cát/hung gốc = 5:3. "
            "Nhưng phân bố trong bàn bạn có thể khác — Đàm Liên (tr. 43): 'mỗi cung "
            "có 1 thần đặc thù, đọc đồng dạng theo vị trí'."
        ),
        "elements": [
            ("Cát thần trong bàn", f"{cat_than_count}/5 cát thần (Trị Phù/Cửu Thiên/Cửu Địa/Thái Âm/Lục Hợp)"),
            ("Hung thần trong bàn", f"{hung_than_count}/3 hung thần (Đằng Xà/Câu Trần/Chu Tước)"),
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

    return insights


def list_founder_data() -> dict:
    """Founder hardcoded data — used by /api/ky-mon/personal-reading default."""
    return {
        "year": 1988, "month": 6, "day": 5, "hour": 23, "minute": 30,
        "name": "Founder (CEO ngantin.vn)",
        "note": "Birth confirmed via Birth Hour Quiz v2 + qualitative early-Tý profile.",
    }
