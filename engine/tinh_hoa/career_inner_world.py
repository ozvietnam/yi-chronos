"""Bộ dịch thế giới nội tâm nghề nghiệp 6 vị thế × 6 nhóm ngành Ngũ hành (`decisions/0061`).

0đ LLM, tất định, `< 1ms`:
- Không đoán nghề nếu khách chưa khai: `dich_noi_tam_nghe(career_context, la_so)` trả `None` khi thiếu cả `role` lẫn `industry`.
- Không phán số phận giàu nghèo hay hứa hẹn kết quả: dịch cấu trúc lá số sang đúng áp lực ngày thường,
  vai trò sinh lộc (`Người mở đường` / `Người giữ kho` / `Cố vấn chuyên môn`), tín hiệu quá tải, và
  một nước đi cụ thể trong tuần.
"""
from __future__ import annotations

import re
import unicodedata

ROLES_6: dict[str, str] = {
    "chu_dn": "Chủ DN / Tự kinh doanh",
    "quan_ly": "Quản lý / Trưởng nhóm",
    "chuyen_gia": "Chuyên gia / Kỹ thuật",
    "nhan_vien_vp": "Nhân viên văn phòng",
    "sinh_vien_chuyen_nghe": "Sinh viên / Chuyển nghề",
    "tu_do_noi_tro": "Tự do / Nội trợ",
}

INDUSTRIES_6: dict[str, dict[str, str]] = {
    "thuong_mai_xnk": {"label": "Thương mại – Xuất nhập khẩu", "elements": "Thủy · Kim"},
    "tai_chinh_bds": {"label": "Tài chính – Bất động sản", "elements": "Kim · Thổ"},
    "cong_nghe_san_xuat": {"label": "Công nghệ – Sản xuất", "elements": "Kim · Hỏa"},
    "y_duoc_giao_duc_tu_van": {"label": "Y dược – Giáo dục – Tư vấn", "elements": "Mộc · Thủy"},
    "nghe_thuat_truyen_thong": {"label": "Nghệ thuật – Truyền thông", "elements": "Hỏa · Mộc"},
    "dich_vu_doi_song": {"label": "Dịch vụ – Đời sống", "elements": "Thổ · Thủy"},
}

WEALTH_ROLES: dict[str, dict[str, str]] = {
    "nguoi_mo_duong": {
        "label": "Người mở đường",
        "mo_ta": "Tạo giá trị mạnh nhất khi mở mối mới, kết nối cơ hội và khởi xướng hướng đi chưa ai làm rõ.",
    },
    "nguoi_giu_kho": {
        "label": "Người giữ kho",
        "mo_ta": "Tạo giá trị mạnh nhất khi khóa quy trình, giữ biên lợi nhuận, kiểm soát rủi ro và bảo toàn thành quả.",
    },
    "co_van_chuyen_mon": {
        "label": "Cố vấn chuyên môn",
        "mo_ta": "Tạo giá trị mạnh nhất khi giải bài toán khó bằng chiều sâu nghề, uy tín và khả năng soi đúng bản chất.",
    },
}

_ROLE_DEFAULT_WEALTH: dict[str, str] = {
    "chu_dn": "nguoi_mo_duong",
    "quan_ly": "nguoi_giu_kho",
    "chuyen_gia": "co_van_chuyen_mon",
    "nhan_vien_vp": "nguoi_giu_kho",
    "sinh_vien_chuyen_nghe": "co_van_chuyen_mon",
    "tu_do_noi_tro": "nguoi_mo_duong",
}

_STAR_WEALTH_GROUP: dict[str, str] = {
    "that_sat": "nguoi_mo_duong",
    "pha_quan": "nguoi_mo_duong",
    "tham_lang": "nguoi_mo_duong",
    "liem_trinh": "nguoi_mo_duong",
    "thai_duong": "nguoi_mo_duong",
    "thien_phu": "nguoi_giu_kho",
    "vu_khuc": "nguoi_giu_kho",
    "thien_tuong": "nguoi_giu_kho",
    "thai_am": "nguoi_giu_kho",
    "tu_vi": "nguoi_giu_kho",
    "thien_co": "co_van_chuyen_mon",
    "thien_luong": "co_van_chuyen_mon",
    "cu_mon": "co_van_chuyen_mon",
    "thien_dong": "co_van_chuyen_mon",
}

# Góc áp lực nội tâm & đòn bẩy theo từng vị thế (6)
_ROLE_INNER: dict[str, dict[str, str]] = {
    "chu_dn": {
        "ap_luc": "Tự gánh cả đầu ra, dòng tiền lẫn tâm lý đội ngũ nên dễ mất ngủ vì quyết định chậm một nhịp.",
        "don_bay": "Tách rõ khâu mở khách và khâu giữ kỷ luật tài chính để không vừa chạy vừa vá.",
        "qua_tai": "Ôm việc vặt của cấp dưới và ngại chốt ranh giới chi phí với người quen.",
        "hanh_dong": "Rà 1 khoản chi hoặc 1 đầu việc lặp lại đang ngốn giờ vàng để giao hẳn cho người chịu trách nhiệm.",
    },
    "quan_ly": {
        "ap_luc": "Đứng giữa kỳ vọng của cấp trên và nhịp sức của đội ngũ nên dễ căng vì phải làm vừa lòng hai đầu.",
        "don_bay": "Rõ mục tiêu đầu tuần, minh bạch tiêu chí đánh giá và để đội tự chịu trách nhiệm phần thực thi.",
        "qua_tai": "Nhảy vào sửa thay việc nhân sự khi trễ hạn thay vì chỉnh lại cách giao việc.",
        "hanh_dong": "Chọn 1 cuộc họp ngắn đầu tuần để chốt lại 3 ưu tiên duy nhất và cắt bớt báo cáo trùng.",
    },
    "chuyen_gia": {
        "ap_luc": "Chuẩn mực nghề cao nên hay bứt rứt khi tiến độ gấp buộc phải chọn giải pháp tạm hoặc thiếu dữ liệu.",
        "don_bay": "Biến kinh nghiệm sâu thành khuôn mẫu dễ hiểu để người không cùng chuyên môn vẫn tin tưởng hợp tác.",
        "qua_tai": "Đào sâu thêm 10% độ hoàn hảo khi bài toán đã đạt ngưỡng đủ dùng để ra giá trị.",
        "hanh_dong": "Đóng gói 1 giải pháp bạn đã làm tốt nhất tuần này thành tài liệu ngắn 1 trang để nhân rộng.",
    },
    "nhan_vien_vp": {
        "ap_luc": "Dễ thấy công sức đều đặn nhưng ít được ghi nhận rõ khi công việc bị cắt vụn bởi tin nhắn và việc phát sinh.",
        "don_bay": "Chủ động gom việc theo cụm giờ tập trung và báo cáo kết quả bằng con số hoặc mốc hoàn thành cụ thể.",
        "qua_tai": "Nhận thêm việc gấp ngoài phạm vi mà không thỏa thuận lại thời hạn cho việc đang làm.",
        "hanh_dong": "Khóa 1 khung 90 phút không thông báo mỗi sáng để giải quyết xong việc khó nhất trong ngày.",
    },
    "sinh_vien_chuyen_nghe": {
        "ap_luc": "Đứng trước quá nhiều lựa chọn nên dễ so sánh mình với người đi trước rồi nghi ngờ hướng đang đi.",
        "don_bay": "Thử nghiệm nhỏ nhưng đều, đo lại năng lượng thật sau mỗi đầu việc thay vì chỉ đọc nhận xét bên ngoài.",
        "qua_tai": "Học gom quá nhiều khóa cùng lúc nhưng thiếu 1 sản phẩm thực tế để kiểm chứng năng lực.",
        "hanh_dong": "Hoàn thành 1 bài mẫu hoặc dự án nhỏ có thể gửi cho người thật góp ý ngay cuối tuần này.",
    },
    "tu_do_noi_tro": {
        "ap_luc": "Ranh giới giữa giờ làm, giờ nghỉ và việc gia đình dễ mờ đi khiến bạn bận cả ngày nhưng vẫn thấy thiếu khoảng lặng.",
        "don_bay": "Giữ nhịp sinh hoạt cố định và định giá rõ công sức của mình thay vì nhận việc theo cảm tính.",
        "qua_tai": "Chi tiêu năng lượng cho yêu cầu đột xuất của người xung quanh mà quên nạp lại sức cho bản thân.",
        "hanh_dong": "Đặt cố định 1 khung nghỉ trọn vẹn không màn hình mỗi ngày và nói trước với người nhà để được tôn trọng.",
    },
}

# Ngữ cảnh đặc thù theo 6 nhóm ngành Ngũ hành
_INDUSTRY_WORLD: dict[str, dict[str, str]] = {
    "thuong_mai_xnk": {
        "ap_luc": "Nhịp giao hàng, tỷ giá, chứng từ và tiến độ đối tác đổi liên tục khiến đầu óc luôn trong trạng thái canh mốc.",
        "cach_sinh_loc": "Giữ dòng lưu thông sạch bằng cách kiểm chặt chứng từ đầu nguồn, rõ điều kiện thanh toán và giữ uy tín lịch giao.",
        "qua_tai": "Xử lý phát sinh phút chót bằng kinh nghiệm miệng thay vì chốt sẵn phương án dự phòng tuyến vận chuyển.",
        "tuan_nay": "Soát lại 1 lô hàng hoặc hợp đồng sát hạn để khóa sớm điểm nghẽn giấy tờ trước giờ cắt.",
    },
    "tai_chinh_bds": {
        "ap_luc": "Áp lực giữ kỷ luật vốn giữa chu kỳ thị trường biến động dễ kéo theo tâm lý sốt ruột hoặc giữ hàng quá lâu.",
        "cach_sinh_loc": "Dựa trên pháp lý sạch, biên an toàn và khả năng thanh khoản thật thay vì tin đồn ngắn hạn.",
        "qua_tai": "Cân nhắc thêm đòn bẩy khi tinh thần đang mệt hoặc chưa có kịch bản dự phòng 6 tháng.",
        "tuan_nay": "Kiểm lại 1 danh mục chi phí hoặc pháp lý tài sản và ghi rõ ngưỡng dừng trước khi quyết định tiếp.",
    },
    "cong_nghe_san_xuat": {
        "ap_luc": "Đứt gãy nhỏ trong chuỗi kỹ thuật, lỗi hệ thống hoặc độ lệch quy trình dễ dồn toàn bộ gánh nặng về khâu vận hành.",
        "cach_sinh_loc": "Ổn định nền chuẩn bằng cách tự động hóa việc lặp lại, đo lỗi tận gốc và ưu tiên độ bền trước tốc độ ngắn hạn.",
        "qua_tai": "Cứu cháy liên tiếp bằng sức người mà không ghi lại nguyên nhân gốc để khóa lặp lại.",
        "tuan_nay": "Chọn 1 lỗi lặp nhiều nhất tuần qua và chốt 1 bước kiểm tra tự động hoặc bảng kiểm cố định.",
    },
    "y_duoc_giao_duc_tu_van": {
        "ap_luc": "Dễ thấm cảm xúc và nỗi lo của người tìm đến mình nên hết ca vẫn còn mang nặng câu chuyện của người khác.",
        "cach_sinh_loc": "Sinh uy tín từ sự lắng nghe chuẩn mực, quy trình giải thích rõ ràng và giữ ranh giới chuyên môn lành mạnh.",
        "qua_tai": "Hứa theo sát quá sức hoặc nhận trách nhiệm thay cho lựa chọn của người học hay khách tư vấn.",
        "tuan_nay": "Viết lại 1 ranh giới giờ phản hồi rõ ràng và dành 20 phút xả căng thẳng sau mỗi ca nặng.",
    },
    "nghe_thuat_truyen_thong": {
        "ap_luc": "Biên độ cảm hứng lên xuống mạnh lại bị đặt cạnh hạn chót và đánh giá công khai nên dễ tự bào mòn tinh thần.",
        "cach_sinh_loc": "Kết hợp kỷ luật lịch sản xuất với bản sắc riêng rõ nét, để mỗi đợt sáng tạo đều ra sản phẩm hoàn chỉnh.",
        "qua_tai": "Chạy theo phản hồi ngắn hạn từng giờ khiến mất mạch gốc và kiệt ý tưởng.",
        "tuan_nay": "Tách riêng 1 buổi sáng tạo không mở số liệu lượt xem để hoàn thiện 1 bản nháp đúng chất của bạn.",
    },
    "dich_vu_doi_song": {
        "ap_luc": "Phục vụ trực tiếp con người khiến cảm xúc dễ bị bào mòn bởi những yêu cầu nhỏ lặp đi lặp lại mỗi ngày.",
        "cach_sinh_loc": "Giữ trải nghiệm đều tay, thái độ ấm nhưng có khung quy tắc rõ để khách quay lại vì sự tin cậy.",
        "qua_tai": "Cố chiều ngoài phạm vi phục vụ đến mức hụt năng lượng cho chính gia đình và sức khỏe mình.",
        "tuan_nay": "Rà 1 điểm khách hay hỏi lặp và chuẩn bị sẵn quy trình trả lời ngắn gọn, lịch sự để đỡ tốn sức.",
    },
}

_ROLE_ALIASES: dict[str, str] = {
    "chu_dn": "chu_dn", "chu doanh nghiep": "chu_dn", "tu kinh doanh": "chu_dn", "founder": "chu_dn", "ceo": "chu_dn",
    "quan_ly": "quan_ly", "quan ly": "quan_ly", "quan ly dieu hanh": "quan_ly", "truong nhom": "quan_ly", "manager": "quan_ly",
    "chuyen_gia": "chuyen_gia", "chuyen gia": "chuyen_gia", "ky thuat": "chuyen_gia", "specialist": "chuyen_gia",
    "nhan_vien_vp": "nhan_vien_vp", "nhan vien": "nhan_vien_vp", "nhan vien van phong": "nhan_vien_vp", "office": "nhan_vien_vp",
    "sinh_vien_chuyen_nghe": "sinh_vien_chuyen_nghe", "sinh vien": "sinh_vien_chuyen_nghe", "chuyen nghe": "sinh_vien_chuyen_nghe", "student": "sinh_vien_chuyen_nghe",
    "tu_do_noi_tro": "tu_do_noi_tro", "tu do": "tu_do_noi_tro", "noi tro": "tu_do_noi_tro", "freelancer": "tu_do_noi_tro",
}

_INDUSTRY_ALIASES: dict[str, str] = {
    "thuong_mai_xnk": "thuong_mai_xnk", "thuong mai xnk": "thuong_mai_xnk", "thuong mai": "thuong_mai_xnk", "xnk": "thuong_mai_xnk", "xuat nhap khau": "thuong_mai_xnk", "logistics": "thuong_mai_xnk",
    "tai_chinh_bds": "tai_chinh_bds", "tai chinh": "tai_chinh_bds", "bds": "tai_chinh_bds", "bat dong san": "tai_chinh_bds",
    "cong_nghe_san_xuat": "cong_nghe_san_xuat", "cong nghe sx": "cong_nghe_san_xuat", "cong nghe": "cong_nghe_san_xuat", "san xuat": "cong_nghe_san_xuat", "it": "cong_nghe_san_xuat",
    "y_duoc_giao_duc_tu_van": "y_duoc_giao_duc_tu_van", "y duoc giao duc": "y_duoc_giao_duc_tu_van", "y duoc": "y_duoc_giao_duc_tu_van", "giao duc": "y_duoc_giao_duc_tu_van", "tu van": "y_duoc_giao_duc_tu_van",
    "nghe_thuat_truyen_thong": "nghe_thuat_truyen_thong", "nghe thuat tt": "nghe_thuat_truyen_thong", "nghe thuat": "nghe_thuat_truyen_thong", "truyen thong": "nghe_thuat_truyen_thong", "media": "nghe_thuat_truyen_thong",
    "dich_vu_doi_song": "dich_vu_doi_song", "dich vu": "dich_vu_doi_song", "doi song": "dich_vu_doi_song", "fnb": "dich_vu_doi_song",
}


_PUNCT_SEP = re.compile(r"[-–—_/,.!&:;]+")


def _slug_plain(raw: object) -> str:
    if not isinstance(raw, str):
        return ""
    txt = unicodedata.normalize("NFKD", raw.strip().lower())
    txt = "".join(ch for ch in txt if not unicodedata.combining(ch))
    txt = _PUNCT_SEP.sub(" ", txt.replace("đ", "d"))
    return " ".join(txt.split())


for _rk, _rv in ROLES_6.items():
    _ROLE_ALIASES.setdefault(_slug_plain(_rv), _rk)
for _ik, _im in INDUSTRIES_6.items():
    _INDUSTRY_ALIASES.setdefault(_slug_plain(_im["label"]), _ik)


def _lower_lead(text: str) -> str:
    """Hạ chữ cái đầu khi nối câu nếu không phải từ viết tắt toàn hoa (vd XNK, OKR, CV)."""
    if len(text) >= 2 and text[0].isupper() and text[1].isupper():
        return text
    return text[0].lower() + text[1:] if text else text


def chuan_hoa_vi_the(raw: object) -> str | None:
    s = _slug_plain(raw)
    if not s:
        return None
    if s in ROLES_6:
        return s
    under = s.replace(" ", "_")
    if under in ROLES_6:
        return under
    return _ROLE_ALIASES.get(s)


def chuan_hoa_nganh(raw: object) -> str | None:
    s = _slug_plain(raw)
    if not s:
        return None
    if s in INDUSTRIES_6:
        return s
    under = s.replace(" ", "_")
    if under in INDUSTRIES_6:
        return under
    return _INDUSTRY_ALIASES.get(s)


def _chon_vai_tro_sinh_loc(role: str | None, la_so: dict | None) -> str | None:
    votes: dict[str, int] = {"nguoi_mo_duong": 0, "nguoi_giu_kho": 0, "co_van_chuyen_mon": 0}
    if isinstance(la_so, dict):
        fn_to_chi = la_so.get("fn_to_chi")
        fn_map = fn_to_chi if isinstance(fn_to_chi, dict) else {}
        ct = la_so.get("chinh_tinh_per_palace")
        ct_map = ct if isinstance(ct, dict) else {}
        for cung, w in (("quan_loc", 2), ("tai_bach", 2), ("menh", 1)):
            chi_raw = fn_map.get(cung)
            chi = chi_raw if isinstance(chi_raw, str) and chi_raw else cung
            stars = ct_map.get(chi)
            if not isinstance(stars, (list, tuple, set)):
                continue
            for sao in stars:
                wr = _STAR_WEALTH_GROUP.get(str(sao))
                if wr:
                    votes[wr] += w
    best_val = max(votes.values())
    if best_val > 0:
        leaders = [k for k, v in votes.items() if v == best_val]
        default_for_role = _ROLE_DEFAULT_WEALTH.get(role or "")
        if default_for_role in leaders:
            return default_for_role
        for key in ("nguoi_mo_duong", "nguoi_giu_kho", "co_van_chuyen_mon"):
            if key in leaders:
                return key
    return _ROLE_DEFAULT_WEALTH.get(role or "") if role else None


def danh_muc_nghe_6x6() -> dict:
    """Trả về danh mục chuẩn 6 vị thế × 6 nhóm ngành Ngũ hành & 3 vai trò sinh lộc."""
    return {
        "roles": [{"id": k, "label": v} for k, v in ROLES_6.items()],
        "industries": [{"id": k, **v} for k, v in INDUSTRIES_6.items()],
        "wealth_roles": [{"id": k, **v} for k, v in WEALTH_ROLES.items()],
    }


def dich_noi_tam_nghe(career_context: dict | None, la_so: dict | None = None) -> dict | None:
    """Dịch bối cảnh nghề (`role` × `industry`) thành góc nội tâm thực chiến cho Tử Vi.

    Trả `None` khi không có thông tin nghề hợp lệ (tuyệt đối không đoán mò nghề của người đọc).
    """
    if not isinstance(career_context, dict):
        return None
    role = chuan_hoa_vi_the(career_context.get("role")) or chuan_hoa_vi_the(career_context.get("vi_the"))
    industry = chuan_hoa_nganh(career_context.get("industry")) or chuan_hoa_nganh(career_context.get("nganh"))
    if not role and not industry:
        return None

    r_data = _ROLE_INNER[role] if role else None
    i_data = _INDUSTRY_WORLD[industry] if industry else None
    i_meta = INDUSTRIES_6[industry] if industry else None
    w_key = _chon_vai_tro_sinh_loc(role, la_so)
    w_meta = WEALTH_ROLES[w_key] if w_key else None

    nhan_vi_the = ROLES_6[role] if role else ""
    nhan_nganh = i_meta["label"] if i_meta else ""
    ap_luc = f"{r_data['ap_luc']} {i_data['ap_luc']}" if (r_data and i_data) else (r_data["ap_luc"] if r_data else i_data["ap_luc"])
    cach_sinh_loc = f"{r_data['don_bay']} {i_data['cach_sinh_loc']}" if (r_data and i_data) else (r_data["don_bay"] if r_data else i_data["cach_sinh_loc"])
    qua_tai = f"{r_data['qua_tai']} {i_data['qua_tai']}" if (r_data and i_data) else (r_data["qua_tai"] if r_data else i_data["qua_tai"])
    if r_data and i_data:
        tuan_nay = f"{r_data['hanh_dong']} Về đặc thù ngành, {_lower_lead(i_data['tuan_nay'])}"
    else:
        tuan_nay = i_data["tuan_nay"] if i_data else r_data["hanh_dong"]

    boi_canh_parts = [p for p in (nhan_vi_the, nhan_nganh) if p]
    boi_canh = " · ".join(boi_canh_parts)
    if w_meta:
        loi_dich = (
            f"Ở vai trò {w_meta['label']} ({boi_canh}), "
            f"điểm dễ bào mòn nhất là {_lower_lead(ap_luc)} "
            f"Hướng sinh lộc bền: {_lower_lead(cach_sinh_loc)}"
        )
    else:
        loi_dich = (
            f"Trong bối cảnh {boi_canh}, "
            f"điểm dễ bào mòn nhất là {_lower_lead(ap_luc)} "
            f"Hướng sinh lộc bền: {_lower_lead(cach_sinh_loc)}"
        )

    return {
        "role": role,
        "role_label": nhan_vi_the,
        "industry": industry,
        "industry_label": nhan_nganh,
        "element_pair": i_meta["elements"] if i_meta else "",
        "wealth_role": w_key,
        "wealth_role_label": w_meta["label"] if w_meta else "Chưa rõ vai trò",
        "wealth_role_desc": w_meta["mo_ta"] if w_meta else "",
        "ap_luc_noi_tam": ap_luc,
        "cach_sinh_loc": cach_sinh_loc,
        "tin_hieu_qua_tai": qua_tai,
        "nuoc_di_nghe_tuan_nay": tuan_nay,
        "loi_dich_lop_1": loi_dich,
    }
