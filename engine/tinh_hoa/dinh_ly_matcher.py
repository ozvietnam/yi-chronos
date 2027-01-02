"""Bộ khớp tất định (0-LLM, Zero-PII) chọn 2–3 Định Lý Gốc Trung Đạo sát nhất với lá số.

Chỉ đọc các tín hiệu cấu trúc đã tổng hợp trong `school_details` và `overview`
(KHÔNG đọc tên, ngày sinh, email hay bất kỳ thông tin định danh cá nhân nào).
"""
from __future__ import annotations

import math
import re
from typing import Any

from .dinh_ly_goc import doc_dinh_ly_goc

MAX_THEOREMS = 3
SUPPORTED_SCHOOL_KEYS = (
    "tu_vi",
    "bat_tu",
    "ha_lac",
    "mai_hoa",
    "luc_hao",
    "lien_hoa",
    "ky_mon",
    "thai_at",
    "dai_luc_nham",
    "phong_thuy",
    "dong_y",
    "than_so",
)
_SAFE_FIELDS = (
    "id",
    "ten",
    "mon",
    "tom_tat_doi_thuong",
    "tuong_thien_nhien",
    "tuong_hien_dai_thuan",
    "tuong_hien_dai_qua_tai",
    "khe_tinh_thuc",
)


def _as_dict(val: Any) -> dict[str, Any]:
    return val if isinstance(val, dict) else {}


def _as_num(val: Any) -> float:
    if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
        return float(val)
    return 0.0


def _as_finite_num(val: Any) -> float | None:
    if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val):
        return float(val)
    return None


_INT_RE = re.compile(r"[+-]?[0-9]+")


def _as_int(val: Any) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float) and math.isfinite(val) and val.is_integer():
        return int(val)
    if isinstance(val, str):
        s = val.strip()
        if _INT_RE.fullmatch(s):
            try:
                return int(s)
            except ValueError:
                return None
    return None


def _join_lower(items: Any) -> str:
    if not isinstance(items, (list, tuple)):
        return ""
    return " ".join(str(x) for x in items if isinstance(x, str)).lower()


def _project_theorem(raw: dict[str, Any], ly_do_khop: str) -> dict[str, Any]:
    out = {k: raw.get(k) for k in _SAFE_FIELDS if raw.get(k) is not None}
    out["mon"] = out.get("mon") or "Tử Vi"
    out["ly_do_khop"] = ly_do_khop
    return out


def _collect_candidates(
    school_details: dict[str, Any],
    overview: dict[str, Any],
) -> list[tuple[str, int, str]]:
    """Trả danh sách `(theorem_id, score, ly_do_khop)` theo tín hiệu cấu trúc lá số trên đủ 12 môn."""
    tv = _as_dict(school_details.get("tu_vi"))
    bt = _as_dict(school_details.get("bat_tu"))
    hl = _as_dict(school_details.get("ha_lac"))
    mh = _as_dict(school_details.get("mai_hoa"))
    lh = _as_dict(school_details.get("luc_hao"))
    lho = _as_dict(school_details.get("lien_hoa"))
    km = _as_dict(school_details.get("ky_mon"))
    ta = _as_dict(school_details.get("thai_at"))
    dln = _as_dict(school_details.get("dai_luc_nham"))
    pt = _as_dict(school_details.get("phong_thuy"))
    dy = _as_dict(school_details.get("dong_y")) or _as_dict(school_details.get("dong_y_van_khi"))
    ts = _as_dict(school_details.get("than_so"))
    hc = _as_dict(school_details.get("hoang_cuc"))
    tb = _as_dict(school_details.get("thiet_ban"))
    axes = overview.get("axes_active") if isinstance(overview.get("axes_active"), list) else []

    candidates: list[tuple[str, int, str]] = []

    # ── Tử Vi ──
    if tv:
        raw_stars = tv.get("menh_stars")
        stars_txt = _join_lower(raw_stars)
        sat_txt = _join_lower(tv.get("sat_at_menh"))
        sat_cnt = _as_num(tv.get("sat_count_at_menh"))

        if isinstance(raw_stars, list) and len(raw_stars) == 0:
            candidates.append((
                "vo_chinh_dieu",
                95,
                "Cung chính không có chính tinh tọa cố định nên hợp giữ độ linh hoạt và mượn điểm tựa từ đối cung.",
            ))
        if any(k in stars_txt for k in ("thất sát", "phá quân", "tham lang")) or sat_cnt >= 2:
            candidates.append((
                "tu_phu_sat_pha",
                90,
                "Cấu trúc hiện có lực đẩy đổi mới mạnh hoặc nhiều sao cảnh giác, cần giữ trục nền đi song song với bước xoay.",
            ))
        if any(k in stars_txt for k in ("thiên cơ", "thái âm", "thiên đồng", "thiên lương", "nguyệt")):
            candidates.append((
                "co_nguyet_dong_luong",
                84,
                "Trục chính thiên về bồi đắp đều tay, thích hợp tiến từng nấc nhỏ thay vì dồn hết sức vào một bước.",
            ))
        if "cự môn" in stars_txt or "thái dương" in stars_txt:
            candidates.append((
                "cu_nhat_ngon_tu",
                82,
                "Nổi bật trục diễn đạt và phản biện; giữ lời rõ mà êm sẽ mở được nhiều sự đồng thuận hơn.",
            ))
        if "liêm trinh" in stars_txt or "tham lang" in stars_txt:
            candidates.append((
                "tham_liem_kiem_soat",
                80,
                "Năng lượng mong muốn mở rộng đang sáng; đặt trước điểm dừng tỉnh táo giúp đi xa mà không quá đà.",
            ))
        if "địa không" in sat_txt or "địa kiếp" in sat_txt:
            candidates.append((
                "khong_kiep",
                76,
                "Có nhịp nhắc bỏ bớt kỳ vọng dàn trải để tập trung vào phần thật sự chắc tay.",
            ))
        if "hỏa tinh" in sat_txt or "linh tinh" in sat_txt:
            candidates.append((
                "hoa_linh",
                75,
                "Năng lượng bật nhanh hoặc ủ lâu đều cần một van xả lành mạnh để khỏi căng ngầm.",
            ))
        candidates.append((
            "tu_hoa_tong_khong",
            55,
            "Nhắc quy luật cân bằng tự nhiên: mọi điểm mở mới đều đi kèm phần cần giữ và điều tiết tương ứng.",
        ))

    # ── Bát Tự ──
    if bt:
        bt_dir = str(bt.get("direction") or "")
        if bt.get("adr0042_extreme") is True or bt_dir in ("can_tiet_giam", "tiet_giam"):
            candidates.append((
                "bat_tu_thap_than_can_bang",
                92,
                "Năng lượng nền đang ở ngưỡng cao, ưu tiên van xả và làm gọn việc chính để giữ sức bền.",
            ))
        elif bt.get("adr0042_weak_zone") is True or bt_dir in ("can_boi_duong", "boi_duong"):
            candidates.append((
                "bat_tu_dung_than",
                92,
                "Nền lực đang cần được nâng đỡ đúng điểm thay vì gồng thêm việc phụ.",
            ))
        else:
            candidates.append((
                "bat_tu_dieu_hau",
                74,
                "Nhịp năng lượng tương đối cân bằng; giữ sinh hoạt đều và môi trường hài hòa giúp phát huy bền.",
            ))
        if (
            bt.get("has_clash") is True
            or _as_num(bt.get("luc_xung_count")) >= 1
            or _as_num(bt.get("clash_count")) >= 1
        ):
            candidates.append((
                "bat_tu_hinh_xung_hop",
                79,
                "Cấu trúc có tín hiệu đối lưu rõ, hợp đón nhận góc nhìn khác để tháo chỗ đang đóng cứng.",
            ))
        if bt.get("month_branch") or bt.get("season"):
            candidates.append((
                "bat_tu_mo_kho_tich_tru",
                72,
                "Nhịp mùa sinh gợi ý mở phần tích lũy đúng thời điểm thay vì dồn hết sức quanh năm.",
            ))
        if bt.get("hidden_stems") or bt.get("tang_can"):
            candidates.append((
                "bat_tu_tang_can_an_sau",
                71,
                "Phần năng lượng ẩn bên trong nhắc chăm bồi thói quen nền bền bỉ phía sau công việc nổi.",
            ))
        if bt.get("dm_element") or bt.get("elements"):
            candidates.append((
                "bat_tu_thong_quan",
                69,
                "Bước đệm chuyển tiếp mượt giữa nghĩ, làm và nghỉ giúp năng lượng không kẹt ở một góc.",
            ))

    # ── Liên môn & trục hành động ──
    if overview.get("concordance_tied") is True:
        candidates.append((
            "lien_mon_hoi_tu_da_chieu",
            88,
            "Các góc nhìn đang ngang nhịp như hai bản đồ song song, rất đáng đối chiếu thêm với thực tế của bạn.",
        ))

    if hl:
        hl_match = str(hl.get("menh_hop_cach") or "")
        hl_line = _as_int(hl.get("moving_line") if "moving_line" in hl else hl.get("hao_dong"))
        if hl_match == "khong_hop_cach":
            candidates.append((
                "ha_lac_so_bien_gioi_han",
                83,
                "Cấu trúc nền có nét lệch pha nhẹ, nên chia nhỏ mục tiêu và dừng đúng biên độ ở từng chặng.",
            ))
        if hl_line is not None and 1 <= hl_line <= 6:
            candidates.append((
                "ha_lac_diem_chuyen_tu_tu",
                78,
                "Điểm chuyển hiện tại nằm gọn ở một mắt xích rõ, đi chậm từng nhịp để hai pha kịp khớp nhau.",
            ))
        if hl.get("nguyen_duong") or hl.get("ban_the"):
            candidates.append((
                "ha_lac_nhip_co_gian_tu_nhien",
                73,
                "Vốn nền ban đầu cần cả nhịp gom rễ lắng xuống lẫn nhịp mở rộng bền bỉ mỗi ngày.",
            ))
        if hl.get("tieu_van"):
            candidates.append((
                "ha_lac_thu_tu_khong_nhay_coc",
                72,
                "Nhịp từng năm là từng nấc thứ tự nhỏ; đi vững từng bước bền hơn nhảy tắt nhiều khâu.",
            ))
        if hl_match != "khong_hop_cach":
            candidates.append((
                "ha_lac_tien_hau_thien",
                70,
                "Gợi nhớ tinh thần tiên thiên gặp rèn luyện hậu thiên: nền tốt chỉ nở hoa khi giữ thói quen đều.",
            ))

    if mh:
        mh_line = _as_int(mh.get("moving_line"))
        mh_chinh = str(mh.get("chinh_quai") or "")
        mh_bien = str(mh.get("bien_quai") or "")
        mh_rel = str(mh.get("the_dung_rel") or mh.get("the_dung") or "").lower()
        if mh_line in (1, 6):
            candidates.append((
                "mai_hoa_do_xa_mo_khung",
                79,
                "Điểm động rơi ở đầu hoặc cuối mạch, nên giữ phương án mở và nhịp nhẹ tay ở hai đầu việc.",
            ))
        elif mh_line is not None and 1 <= mh_line <= 6:
            if mh_chinh and mh_bien and mh_bien != mh_chinh:
                candidates.append((
                    "mai_hoa_dong_tinh",
                    77,
                    "Có chuyển biến rõ giữa phần gốc và phần biến, hợp quan sát kỹ xu hướng đổi nhịp.",
                ))
            else:
                candidates.append((
                    "mai_hoa_mot_vat_nhieu_nghia",
                    75,
                    "Diễn biến đang nằm ở khâu giữa, một đặc điểm đổi bối cảnh có thể mang vai trò khác.",
                ))
        if any(k in mh_rel for k in ("khắc", "tiết", "sinh", "tỷ")):
            candidates.append((
                "mai_hoa_luc_that_theo_mua",
                76,
                "Quan hệ thuận cản đang rõ, cân đối bước tiến theo đúng lúc thuận giúp đỡ hao sức vô ích.",
            ))
        if mh_chinh and (not mh_bien or mh_bien == mh_chinh):
            candidates.append((
                "mai_hoa_hoi_tinh_khong_roi",
                73,
                "Tình thế tương đối tĩnh, giữ lòng lắng dịu giúp nhìn rõ thông tin thật trước mắt.",
            ))
        candidates.append((
            "mai_hoa_ngoai_ung_quan_sat",
            67,
            "Những tín hiệu nhỏ xung quanh nhắc quay lại kiểm sự chú tâm của mình trước khi kết luận.",
        ))

    if lh:
        mv_raw = lh.get("moving_lines")
        mv_list = mv_raw if isinstance(mv_raw, list) else []
        p_hex = str(lh.get("primary_hexagram") or "")
        t_hex = str(lh.get("transformed_hexagram") or "")
        if lh.get("khong_vong"):
            candidates.append((
                "luc_hao_khong_vong_doi_ky",
                79,
                "Có khoảng thông tin chưa rõ ràng, chừa thêm thời gian kiểm chứng trước khi ép chốt.",
            ))
        if len(mv_list) >= 2:
            candidates.append((
                "luc_hao_nhieu_dong_kho_doan",
                77,
                "Nhiều điểm cùng chuyển động một lúc, gom về một việc lõi giúp dễ thấy gốc vấn đề hơn.",
            ))
        elif len(mv_list) == 1:
            candidates.append((
                "luc_hao_tinh_dong_bien",
                76,
                "Một tín hiệu chuyển động nổi bật gợi ý theo dõi sát điểm biến chính trước khi mở thêm việc.",
            ))
        if lh.get("the_ung") or lh.get("ung_yao"):
            candidates.append((
                "luc_hao_the_ung_hai_phia",
                74,
                "Soi rõ vai mình và vai đối phương trước khi cam kết giúp tránh hiểu nhầm giữa chừng.",
            ))
        if lh.get("month_branch") or lh.get("day_branch") or lh.get("nhat_nguyet"):
            candidates.append((
                "luc_hao_tien_thoai_nhip_buoc",
                73,
                "Kế hoạch chín mượt hơn khi rõ lúc nào nên tiến và lúc nào nên lùi chỉnh thế theo bối cảnh.",
            ))
        if (p_hex and t_hex and p_hex == t_hex) or (isinstance(mv_raw, list) and len(mv_list) == 0):
            candidates.append((
                "luc_hao_hop_xung_gan_bo",
                72,
                "Nhịp việc hiện ít xáo trộn, hợp đi chậm để củng cố phần bền và khép gọn việc cũ.",
            ))
        candidates.append((
            "luc_hao_quan_he_nguon",
            69,
            "Nhìn rõ nguồn nâng đỡ và phần tiêu hao trong từng bước giúp quyết định cân bằng hơn.",
        ))

    if lho:
        lho_dot = _as_int(lho.get("dot_count"))
        lho_kt = _as_int(lho.get("khong_thoi_count"))
        if lho.get("completed") is False:
            candidates.append((
                "lien_mon_lech_nhau_moi_dang_soi",
                78,
                "Chuỗi diễn biến chưa khép vòng cuối; chỗ còn lệch mở ra điểm mù đáng xem trước khi kết luận.",
            ))
        if (lho_kt is not None and lho_kt >= 13) or (lho_dot is not None and lho_dot >= 3):
            candidates.append((
                "lien_mon_tu_hanh_dong_nho",
                76,
                "Hành trình gồm nhiều chặng nối tiếp, chuyển thành từng việc nhỏ vừa sức giúp đi tới đích êm.",
            ))
        elif lho_dot == 1 or lho_kt == 5:
            candidates.append((
                "lien_mon_ngon_ngu_khac_cung_goc",
                75,
                "Phạm vi diễn biến gọn ngắn, chạm đúng điểm kẹt cốt lõi giúp xử lý dứt khoát và nhẹ đầu.",
            ))
        if lho.get("ta_reference_trigram") or lho.get("ta_reference_element"):
            candidates.append((
                "lien_mon_trung_dung_khong_chon_phe",
                74,
                "Giữa nhiều luồng kéo ngược nhau, giữ trục giữa rõ ràng giúp thích nghi không lệch hướng.",
            ))
        candidates.append((
            "lien_mon_khong_cong_don_noi_lo",
            66,
            "Dùng góc nhìn tham chiếu để nhẹ lòng và sáng rõ hơn, không gom thêm lo lắng mang theo.",
        ))

    if km:
        km_cnt = _as_num(km.get("cach_cuc_count"))
        km_bc = str(km.get("bai_cuc") or "").lower()
        if km_cnt >= 1:
            candidates.append((
                "ky_mon_mon_cua_sang",
                85,
                "Bối cảnh câu hỏi có dấu hiệu đa chiều — luôn còn một cửa sáng gọn nhẹ để thử bước nhỏ an toàn.",
            ))
        if km.get("phuc_ngam") is True or km.get("phan_ngam") is True or "phục ngâm" in km_bc or "phản ngâm" in km_bc:
            candidates.append((
                "ky_mon_nhip_cho_dung_luc",
                80,
                "Tình thế mang dấu hiệu lặp lại hoặc đảo chiều; đứng yên giữ lực đúng lúc giúp giảm va đập.",
            ))
        if "âm" in km_bc or "dương" in km_bc:
            candidates.append((
                "ky_mon_chu_khach_thoi_co",
                72,
                "Nhịp chủ động và lắng theo luân phiên đều đặn, nắm đúng pha hiện tại giúp dùng sức trúng chỗ.",
            ))
        if km.get("tiet_khi"):
            candidates.append((
                "ky_mon_phan_bo_trong_tam",
                70,
                "Mốc chuyển tiết khí là dịp gọn để dồn lực về một điểm tựa thay vì rải mỏng mọi hướng.",
            ))
        candidates.append((
            "ky_mon_chuan_bi_hau_can",
            68,
            "Giữ sẵn một phương án lùi êm khi kế hoạch đổi gió giúp bạn chủ động hơn.",
        ))

    if ta:
        chu_val = _as_num(ta.get("chu_toan"))
        khach_val = _as_num(ta.get("khach_toan"))
        nam_cung = _as_int(ta.get("nam_trong_cung"))
        palace = _as_int(ta.get("thai_at_palace"))
        if chu_val > 16 or khach_val > 16:
            candidates.append((
                "hoang_cuc_bon_pha_sinh_truong",
                77,
                "Chu kỳ rộng trải đủ bốn pha gieo, lớn, thu và cất — ưu tiên giữ sức bền đều thay vì vội gộp bước.",
            ))
        if nam_cung in (1, 3):
            candidates.append((
                "hoang_cuc_binh_do_chuyen_pha",
                75,
                "Đang chạm đầu hoặc cuối một nhịp ngắn, coi giai đoạn giao mùa là vùng đệm bình thường giúp bớt vội.",
            ))
        if chu_val > 0 and khach_val > 0:
            candidates.append((
                "hoang_cuc_nhat_phan_vi_nhi",
                74,
                "Mỗi bước mở ra đều có cả hai mặt chủ động và ứng biến đi liền, đối chiếu cả hai giúp chọn đúng nhịp.",
            ))
        if palace == 5:
            candidates.append((
                "hoang_cuc_dung_tam_trung_truc",
                73,
                "Giữ tâm ở trục trung tâm yên ổn giúp cân đúng tỷ lệ và thời điểm cho các hướng xung quanh.",
            ))
        candidates.append((
            "hoang_cuc_nguyen_hoi_van_the",
            65,
            "Đặt biến động trước mắt vào khung chu kỳ nhiều năm giúp đầu óc dịu lại và bớt vội vàng.",
        ))

    if dln:
        tm_low = str(dln.get("tong_mon") or "").lower()
        tam_list = dln.get("tam_truyen") if isinstance(dln.get("tam_truyen"), list) else []
        if dln.get("phuc_ngam") is True or dln.get("phan_ngam") is True or "phục ngâm" in tm_low or "phản ngâm" in tm_low:
            candidates.append((
                "ky_mon_tin_hieu_nhieu_thong_tin",
                78,
                "Có tín hiệu lặp lại hoặc đảo chiều, rất hợp tách nhiễu khỏi tín hiệu gốc trước khi đi tiếp.",
            ))
        elif any(k in tm_low for k in ("tặc khắc", "trọng thẩm", "tỷ dụng")):
            candidates.append((
                "ky_mon_nut_giao_hoa_giai",
                76,
                "Điểm khởi đầu lộ rõ nút nghẽn chính, tháo căng thẳng bằng điểm chung nhỏ giúp chuỗi sau nhẹ hơn.",
            ))
        elif any(k in tm_low for k in ("thiệp hại", "dao khắc")):
            candidates.append((
                "ky_mon_dia_the_va_nguon_luc",
                75,
                "Diễn biến đang nhấn vào chặng giữa, rà lại nền đất và nguồn lực thật giúp chỉnh hướng kịp lúc.",
            ))
        if len(tam_list) >= 3:
            candidates.append((
                "lien_mon_tu_hanh_dong_nho",
                73,
                "Nhìn trọn ba chặng đầu, giữa và khép rồi đổi thành một việc nhỏ giúp giảm hẳn sốt ruột giữa đường.",
            ))
        candidates.append((
            "ky_mon_nhip_cho_dung_luc",
            65,
            "Khoảng dữ kiện chưa rõ nhắc đứng yên giữ lực đúng lúc trước khi cam kết sâu.",
        ))

    if ts:
        py = ts.get("personal_year")
        py_raw = py.get("value") if isinstance(py, dict) else py
        py_int = _as_int(py_raw)
        if py_int in (1, 9):
            candidates.append((
                "than_so_chu_ky_chin_nam",
                81,
                "Nhịp năm đang chạm mốc khép vòng hoặc khởi đầu mới, hợp dọn gọn việc cũ trước khi gieo hạt.",
            ))
        elif py_int in (4, 5, 6):
            candidates.append((
                "than_so_lap_lai_de_qua_tai",
                71,
                "Nhịp giữa chu kỳ nhắc giữ đều sức bền và tránh lặp quá tay một thói quen quen thuộc.",
            ))
        elif py_int in (2, 7):
            candidates.append((
                "than_so_mat_na_va_nhu_cau_that",
                70,
                "Nhịp năm gợi ý chừa khoảng lắng để phân biệt điều mình tỏ ra bên ngoài với nhu cầu thật bên trong.",
            ))
        elif py_int in (3, 8):
            candidates.append((
                "than_so_cau_noi_giua_hai_cuc",
                69,
                "Kết nối ý tưởng lớn với một nhịp nhỏ đều đặn giúp giao tiếp và hành động ăn khớp hơn.",
            ))
        else:
            candidates.append((
                "than_so_chi_so_doi_thuong",
                62,
                "Nhắc coi các chỉ số như thói quen ưu tiên để tự hiểu mình, không đóng khung con người.",
            ))

    if "t_query" in axes:
        candidates.append((
            "chu_dich_thoi_vi",
            79,
            "Bạn đang soi một câu hỏi quyết định cụ thể: đúng việc nhưng chọn đúng thời điểm sẽ đỡ tốn công hơn.",
        ))

    if pt:
        dt_info = _as_dict(pt.get("duong_trach"))
        c_score = _as_finite_num(dt_info.get("climate_score"))
        if c_score is not None and c_score < 60:
            candidates.append((
                "phong_thuy_anh_sang_thong_khi",
                72,
                "Môi trường đang có dấu hiệu cần thêm thoáng sáng, dọn gọn giúp đầu óc đỡ hao sức.",
            ))
        elif c_score is not None and c_score >= 60:
            candidates.append((
                "phong_thuy_dong_tinh_phan_vung",
                69,
                "Điều kiện khí hậu không gian khá dễ chịu, hợp phân vùng gọn giữa góc làm và góc nghỉ.",
            ))
        if pt.get("cung_phi") or pt.get("primary_cat_directions"):
            candidates.append((
                "phong_thuy_minh_duong_tam_nhin",
                67,
                "Giữ khoảng mở thoáng trước mặt hỗ trợ tập trung, đi song hành cùng thói quen làm việc đều.",
            ))
        elif pt.get("auspicious_count") or pt.get("hoang_dao_rate"):
            candidates.append((
                "phong_thuy_nguong_cua_chuyen_tiep",
                67,
                "Chừa khoảng đệm gọn khi bắt đầu việc mới giúp tâm kịp đổi vai nhẹ nhàng hơn.",
            ))
        candidates.append((
            "phong_thuy_tang_phong_tu_khi",
            66,
            "Không gian sống và làm việc gọn thoáng có điểm tựa giúp đầu óc bớt hao sức.",
        ))

    if dy:
        tq_bc = str(dy.get("thai_qua_bat_cap") or "").lower()
        if "thái quá" in tq_bc:
            candidates.append((
                "dong_y_han_nhiet",
                76,
                "Nhịp vận khí thiên về cường độ cao, giữ mát dịu và ngủ nghỉ đủ giúp cơ thể cân lại sớm.",
            ))
        elif "bất cập" in tq_bc:
            candidates.append((
                "dong_y_thu_sinh_tam",
                75,
                "Nền sinh lực gợi ý ưu tiên bồi dưỡng nhẹ nhàng và giữ ấm đều thay vì ép chạy nhanh.",
            ))
        if dy.get("luc_khi") or dy.get("trung_van"):
            candidates.append((
                "dong_y_tu_thoi_thuan_mua",
                71,
                "Điều chỉnh ăn ngủ nương theo mùa tiết giúp cơ thể đỡ phải gồng chống sự lệch nhịp.",
            ))
        candidates.append((
            "dong_y_tinh_chi_khien_khi",
            67,
            "Lắng nghe sớm dấu hiệu mỏi và cảm xúc nén giúp giải tỏa nhẹ trước khi cơ thể quá tải.",
        ))

    if hc:
        candidates.append((
            "hoang_cuc_nguyen_hoi_van_the",
            64,
            "Nhắc đặt việc trước mắt vào chu kỳ dài hơn để bớt sốt ruột với biến động ngắn hạn.",
        ))
    if tb:
        candidates.append((
            "thiet_ban_luong_chinh_goc",
            60,
            "Khớp chắc dữ kiện thật trước khi đi xa giúp giảm suy diễn không cần thiết.",
        ))

    # Dự phòng đa môn đảm bảo luôn có >= 2 định lý gốc hữu ích kể cả khi payload tối giản
    candidates.extend([
        (
            "lien_mon_doi_chieu_thuc_te",
            40,
            "Mọi góc nhìn tham chiếu đều nên đặt lại trước trải nghiệm thực tế của chính bạn.",
        ),
        (
            "tu_hoa_tong_khong",
            35,
            "Nhắc cân bằng tự nhiên giữa phần mở rộng và phần giữ nền trong mọi quyết định.",
        ),
        (
            "bat_tu_dieu_hau",
            30,
            "Nhiệt ẩm và nhịp nghỉ hài hòa luôn là nền đỡ bền nhất cho ngày làm việc.",
        ),
    ])
    return candidates


def chon_dinh_ly_van_hanh(
    school_details: dict[str, Any] | None = None,
    overview: dict[str, Any] | None = None,
    limit: int = MAX_THEOREMS,
    *,
    max_per_mon: int = 1,
) -> list[dict[str, Any]]:
    """Chọn tất định 2–3 Định Lý Gốc sát nhất với cấu trúc lá số.

    `max_per_mon=1` (mặc định) giữ đa dạng đa môn trên Trang Hội Tụ; màn chuyên
    một môn (như Tử Vi 3 lớp) có thể truyền `max_per_mon=3` để tránh rơi về dự
    phòng tĩnh của môn khác khi chỉ truyền dữ liệu một môn.
    """
    sd = _as_dict(school_details)
    ov = _as_dict(overview)
    if isinstance(limit, bool) or limit is None:
        cap = 0 if limit is False else MAX_THEOREMS
    elif isinstance(limit, (int, float)):
        if not math.isfinite(limit):
            cap = MAX_THEOREMS
        else:
            cap = min(int(limit), MAX_THEOREMS)
    else:
        try:
            cap = min(int(limit), MAX_THEOREMS)
        except (TypeError, ValueError):
            cap = MAX_THEOREMS
    if cap <= 0:
        return []

    per_mon = max(1, int(max_per_mon)) if isinstance(max_per_mon, int) and not isinstance(max_per_mon, bool) else 1

    by_id = {d["id"]: d for d in doc_dinh_ly_goc() if isinstance(d, dict) and d.get("id")}
    if not by_id:
        return []

    ranked = sorted(_collect_candidates(sd, ov), key=lambda item: -item[1])
    picked: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    mon_counts: dict[str, int] = {}

    # Lượt 1: tôn trọng trần `max_per_mon` mỗi nhóm môn
    for tid, _score, reason in ranked:
        if len(picked) >= cap:
            break
        raw = by_id.get(tid)
        if not raw or tid in used_ids:
            continue
        mon = str(raw.get("mon") or "Tử Vi")
        if mon_counts.get(mon, 0) >= per_mon:
            continue
        used_ids.add(tid)
        mon_counts[mon] = mon_counts.get(mon, 0) + 1
        picked.append(_project_theorem(raw, reason))

    # Lượt 2: nếu vẫn thiếu dưới 2 định lý thì bù theo điểm cao nhất còn lại
    if len(picked) < min(2, cap):
        for tid, _score, reason in ranked:
            if len(picked) >= cap:
                break
            raw = by_id.get(tid)
            if not raw or tid in used_ids:
                continue
            used_ids.add(tid)
            picked.append(_project_theorem(raw, reason))

    return picked


__all__ = ["MAX_THEOREMS", "SUPPORTED_SCHOOL_KEYS", "chon_dinh_ly_van_hanh"]
