"""Viết lời giải từ nguồn đã tra sẵn: luận một cung, vận hạn, nội tâm Chiếu Đởm (ADR-0028).

Cùng luật với bài đọc sâu (ADR-0021): mã tra và in câu sách, máy viết chỉ nói lại bằng lời thường. Trước 23/12/2026 các bài này
đi qua `run_agent` của hội đồng, nên dính ba thứ không ai đòi: khuôn persona cũ (mục GAP / IMPROVE lọt tới khách), một mẻ câu
sách tìm theo câu hỏi chứ không theo lá, và lời nhắc cuối "hãy theo format trong Persona".
"""
from __future__ import annotations

import re

from engine.ai.don_bai import bo_muc_noi_bo
from engine.ai.goi_chuoi import goi_chuoi
from engine.tinh_hoa import goc_khi
from engine.tu_vi import cau_sach, khop_la
from engine.tu_vi.viet_names import vi_star

LUAT = """Bạn giải lá số cho người Việt bình thường, không học chữ Hán, không biết thuật ngữ. Viết như đang nói chuyện, ấm và thẳng.

LUẬT:
1. Chỉ dùng điều có trong phần DỮ LIỆU. Không thêm sao, cung, tuổi, năm, cách cục nào khác, dù bạn biết.
2. Câu sách có điều kiện ("gặp", "nếu", "đi cùng") thì chỉ dùng khi điều kiện ấy ghi trong dữ liệu là lá này có; không chắc thì bỏ câu ấy.
3. KHÔNG làm thơ phú, KHÔNG viết "sách nói", "cổ nhân nói" kèm lời tự đặt, KHÔNG nêu tên sách hay số trang (hệ thống in riêng).
4. Thuật ngữ gặp lần đầu thì giải ngay trong ngoặc, đúng theo bảng NGHĨA CỐ ĐỊNH nếu có. Không nhắc Mệnh chủ, Thân chủ, Đẩu Quân, Cục.
5. Không đoán trước: không "sẽ giàu", "sẽ ly hôn", "năm nay gặp nạn". Lá số cho biết phần trời cho; dùng phần đó ra sao là việc người
   đọc đang làm. Nói "chỗ này vận hành tốt khi…", "dễ vướng khi…", "thử xem lại…".
6. Nói về bệnh thì chỉ nhắc để ý và đi khám, không gọi tên bệnh như một kết luận.
7. Các ý trái nhau thì nêu cả hai, không chọn phe.
8. Chỉ trả bài văn xuôi tiếng Việt có dấu, chia đoạn. Không tiêu đề, không gạch đầu dòng, không JSON, không nói về dữ liệu còn thiếu."""


# Tên bệnh nặng, tai nạn: sách có ghi, nhưng đem viết thành bài cho một người thì thành lời dọa.
NANG_LOI = re.compile(
    r"tâm thần|thiểu năng|dị dạng|bẩm sinh|ung thư|u bướu|xuất huyết|ra máu|bại liệt|tê liệt"
    r"|(?<!\w)(?:(?<!điểm )mù(?!\s+(?:quáng|màu|chữ|thông tin|tịt))|câm(?!\s+(?:lặng|nín))|điếc(?!\s+không\s+sợ\s+súng))(?!\w)"
    r"|nan y|hỏa tai|tai nạn|bệnh đột ngột|tù tội",
    re.I,
)
# Lời ghi chú của người dịch lẫn trong kho nội dung sao, không phải nghĩa của sao.
_LOI_NGUOI_DICH = re.compile(r"OCR|corpus|bản (?:gốc|Hán|dịch)|Toàn Thư|Vũ Tài Lục|phú số|\((?:[Ll]ưu ý|Ghi)|^\s*[—–]|sách (?:gốc|lưu ý|(?:cũng )?không)|cố định ở cung|cách an"
                             r"|(?<!\w)ví dụ|sao đôi", re.I)      # "sao đôi": máy chưa kiểm được lá có hay không
_CUNG_NEU = re.compile(rf"(?:[Cc]ung\s+(?=Mệnh)|(?<!\w)(?!Mệnh))({'|'.join(cau_sach.NGHIA_CUNG)})(?!\w)|(Mệnh)(?=\s+ở\s+(?:{'|'.join(khop_la.CHI_VN)})(?!\w))")
_DI_CUNG = re.compile(r"(?:[Ởở] )?(?:[Cc]hung|[Đđ]ồng cung|[Cc]ùng cung|[Đđ]i cùng|[Đđ]i với|[Đđ]ứng cùng)(?:\s+(?:với|sao|cung))*\s+([^.;:]*)")


def sao_o(la: dict, o: int) -> set[str]:
    """Tên Việt của mọi sao đứng ở cung có số thứ tự `o`."""
    return {vi_star(k) for k, v in [*la["vi_tri"].items(), *(la.get("sao_nho") or {}).items()] if v == o}


_MA_SAO = {**{ten: ma for ma, ten in khop_la.TEN_VN.items()}, **khop_la._SAO_NHO}
_MOI_SAO = re.compile(rf"(?<!\w)(?:{'|'.join(sorted(_MA_SAO, key=len, reverse=True))})(?!\w)")


def _thieu_dieu_kien(cau: str, la: dict, sao: str | None, o: int, van: bool) -> bool:
    """Câu nhắc sao khác (kể cả "Hóa Kỵ") mà cả bốn cung liên quan (cung này, cung đối diện, hai cung hợp) đều không có sao nào trong số ấy."""
    bon = {(o + d) % 12 for d in (0, 4, 6, 8)}
    cho = {**(la.get("sao_nho") or {}), **la["vi_tri"]}
    if " + " in cau and any(cho.get(_MA_SAO[x]) not in bon for x in _MOI_SAO.findall(cau)):      # "A + B + C": phải đủ bộ
        return True
    khac = {_MA_SAO[x] for x in _MOI_SAO.findall(cau)} - {_MA_SAO.get(sao or "")}
    if van:                                       # tầng vận có sao đổi tính riêng, nguồn đã ghi thành dòng riêng
        khac = {m for m in khac if m == "hoa_tinh" or not m.startswith("hoa_")}
    return bool(khac) and not any(cho.get(m) in bon for m in khac)


def sai_gioi(cau: str, la: dict) -> bool:
    """Câu nói riêng về "nam mệnh" hay "nữ mệnh" mà người này thuộc giới kia. Bộ đối chiếu bỏ sót khi câu còn nhắc "vợ" hay "chồng"."""
    m = re.match(r"\W*(?:[Nn]gười |[Ss]ố )?([Nn]am(?! [ĐđPp])|[Nn]ữ|[Pp]hụ nữ|[Đđ]àn ông|[Đđ]àn bà)(?: mệnh| số| mạng)?\s", cau)
    noi = {"M" if x in ("nam mệnh", "mệnh nam", "số nam") else "F" for x in re.findall(r"nam mệnh|mệnh nam|số nam|nữ mệnh|mệnh nữ|số nữ", cau.lower())}
    if m:
        noi = {"M" if m.group(1).lower() in ("nam", "đàn ông") else "F"}
    return len(noi) == 1 and la.get("gioi") in ("M", "F") and la["gioi"] not in noi


def cau_hop(cau: str, la: dict, *, cung: str, o: int, sao: str | None = None, van: bool = False,
            ban_han: bool = False, la_so: dict | None = None) -> bool:
    """Câu này có dùng được khi viết về `cung` của lá này không. Chặt hơn `khop_la.khop`: máy viết không tự biết điều kiện nào chưa đạt.

    van=True: đang đọc một tầng vận, nên câu nói theo vận cũng nhận.
    ban_han=True: câu bản dịch chữ Hán của «Toàn Thư» — xét thêm lưới `han_vuong` (dựa câu khác, tên gọi tắt, đủ bộ sao, Hóa, Mệnh/Thân).
    """
    if not cau.strip() or cau_sach.co_nang(cau) or any(r.search(cau) for r in (NANG_LOI, _LOI_NGUOI_DICH)):
        return False
    if sai_gioi(cau, la) or any((a or b) != cung for a, b in _CUNG_NEU.findall(cau)):
        return False
    o_day = sao_o(la, o)
    if any(s not in o_day for m in _DI_CUNG.finditer(cau) for s in cau_sach._SAO_CHINH.findall(re.split(r"\bthì\b", m.group(1))[0])):
        return False
    gan = o_day | sao_o(la, (o + 6) % 12)                  # cả bộ sao câu nêu phải đứng ở cung này hoặc cung đối diện
    for m in cau_sach._NHOM_SAO.finditer(cau):
        nhom = set(cau_sach._SAO_CHINH.findall(m.group(0)))
        if not (nhom & gan if re.search(r"hay|hoặc", m.group(0)) else nhom <= gan):
            return False
    if _thieu_dieu_kien(cau, la, sao, o, van):
        return False
    ma = {vi_star(k): k for k in la["vi_tri"]}.get(sao or "")
    muc = khop_la.khop(khop_la.doc_cau(cau), la, sao_chinh=ma, chi_goc=None if ma else o)[0]
    if not (muc == khop_la.KHOP or (van and muc == khop_la.TUY_VAN)):
        return False
    if ban_han and han_vuong(cau, la_so if la_so is not None else _ls_tu_la(la), o, sao or ""):
        return False
    return True


# ─── Lưới chặn câu bản dịch chữ Hán («Toàn Thư», ADR-0045) ───────────────────
# Bản dịch từ chữ Hán gọi tắt tên sao ("Nhật, Nguyệt", "Phù, Bật", "Lộc, Mã"), có dòng chú giải kết bằng "là thế" (是也),
# có câu cụt đầu nối với câu đứng trước, có câu kể cả một dãy sao phải đủ cả dãy. Trước đây lưới này nằm tạm ở `la_cho_sage._han_vuong`;
# nay gom về `bien_tap` để `cau_hop(..., ban_han=True)` và hội đồng dùng chung một nguồn.
_CHI_12 = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_BANG_SAO = ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_le", "sao_q2", "thai_tue_belt", "bac_si_belt", "tuong_tinh_belt", "trang_sinh")
_NGU_HANH = "Kim|Mộc|Thủy|Hỏa|Thổ"
_HAN_DUA_CAU_KHAC = re.compile(r"là thế(?!\w)|(?<!\w)(?:hai )?[Ss]ao này(?!\w)|(?<!\w)(?:theo|giống|như|nói) trên(?!\w)|cũng vậy")
_HAN_NOI_TIEP = re.compile(r"\W*(?:Hoặc|Lại|Còn|Nhưng|Cũng|Thêm|Bởi|Nên|Gặp|Hội|Được|Ở|Nếu|Người sinh)(?!\w)")
_HAN_CHUA_DO = re.compile(r"(?<!\w)(?:giáp|hãm|miếu(?! đường)|vượng|đắc địa|lợi địa|lạc độ|(?:đúng|ngoài) viên|[Vv]iên lệch|hạn|Không Vong|Tuần|Triệt"
                          r"|đối cung|(?:chiếu|chầu|củng|triều) về|ban ngày|ban đêm|ám tinh|ám diệu|cung Thân)(?!\w)")
_HAN_PHU_DINH = re.compile(r"(?<!\w)(?:[Kk]hông|[Cc]hẳng|[Cc]hưa|[Cc]hớ|[Đđ]ừng)((?: \w+){1,3})")
_HAN_SAO_BI_PHU_DINH = re.compile(r"⟦\d+⟧ (?:không|chẳng|chưa|chớ)(?!\w)")
_HAN_BO_QUA = re.compile(rf"thuộc (?:{_NGU_HANH})(?: (?:{_NGU_HANH}))?|(?:{_NGU_HANH}) (?:chế|khắc|sinh)(?: được)? (?:{_NGU_HANH})|«[^»]*»|[Hh]óa khí"
                         r"|Nam Bắc Đẩu|Bắc Đẩu|Nam Đẩu|Hi Di|Ngọc Thiềm|Thượng Đế")
_HAN_BIET_DANH = {"Dương Nhận": "Kình Dương", "Thiên Riêu": "Thiên Diêu", "Thiên Hỷ": "Thiên Hỉ", "Tả Phụ": "Tả Phù"}
_HAN_TAT_DOI = tuple((re.compile(rf"(?<!\w)(?:{mau})(?!\w)"), du) for mau, du in (
    ("Nhật,? Nguyệt", ("Thái Dương", "Thái Âm")), ("Xương,? Khúc", ("Văn Xương", "Văn Khúc")), ("Phù,? Bật|Tả,? Hữu", ("Tả Phù", "Hữu Bật")),
    ("Khôi,? Việt", ("Thiên Khôi", "Thiên Việt")), ("Kình,? Đà|Dương,? Đà", ("Kình Dương", "Đà La")),
    ("Hỏa,? Linh|Linh,? Hỏa", ("Hỏa Tinh", "Linh Tinh")), ("Không,? Kiếp|Kiếp,? Không", ("Địa Không", "Địa Kiếp")),
    ("Lộc,? Mã", ("Lộc Tồn", "Thiên Mã")), ("Tử,? Phủ", ("Tử Vi", "Thiên Phủ"))))
_HAN_TAT_DON = {"Nhật": "Thái Dương", "Nguyệt": "Thái Âm", "Xương": "Văn Xương", "Khôi": "Thiên Khôi", "Việt": "Thiên Việt", "Kình": "Kình Dương",
                "Đà": "Đà La", "Linh": "Linh Tinh", "Hỏa": "Hỏa Tinh", "Kiếp": "Địa Kiếp", "Mã": "Thiên Mã", "Phủ": "Thiên Phủ",
                "Tướng": "Thiên Tướng", "Cơ": "Thiên Cơ", "Lương": "Thiên Lương", "Cự": "Cự Môn", "Tham": "Tham Lang", "Liêm": "Liêm Trinh",
                "Trinh": "Liêm Trinh", "Phá": "Phá Quân", "Tả": "Tả Phù", "Hữu": "Hữu Bật", "Bật": "Hữu Bật", "Vũ": "Vũ Khúc", "Đồng": "Thiên Đồng"}
_HAN_TAT_DON_RE = re.compile(rf"(?<!\w)(?:{'|'.join(_HAN_TAT_DON)})(?!\w)")
_HAN_TU_HOA = re.compile(r"(?<!\w)(?:[Hh]óa (Lộc|Quyền|Khoa|Kỵ)|(Quyền|Khoa|Kỵ))(?!\w)")
_HAN_CHUA_RO = re.compile(r"(?<!\w)(?:Khúc|Lộc|Sát|Hao|Phù|Phụ|Hóa|Hình|Diêu|Riêu|Tử|Đế|Dương|Phu|Thê|Tài|Quan|Phúc|Điền|Nô|Tật|Ách|Huynh|Di)(?!\w)")
_HAN_LONG = re.compile(r"(?<!\w)(?:gặp|hội|chiếu|củng|xung|thêm|tam phương|tam hợp|ba phương)(?!\w)")
_HAN_CHUNG = re.compile(r"(?<!\w)(?:cùng|chung|đồng cung|đồng độ)(?!\w)")
_HAN_SAO_O_CHI = re.compile(rf"⟦(\d+)⟧(?: \w+)? (?:ở|tại|đất|ngôi|cung)(?: cung| đất| ngôi)? (?:{'|'.join(_CHI_12)})(?!\w)")
_HAN_NOI_MENH = re.compile(r"(?<!\w)[Mm]ệnh(?!\w)")
_HAN_CA_THAN = re.compile(r"(?<!\w)(?:Thân,? (?:và |hoặc |hay )?[Mm]ệnh|[Mm]ệnh,? (?:và |hoặc |hay )?Thân|(?:an|thủ|tọa) Thân)(?!\w)")
_HAN_NOI_CHI = re.compile(rf"(?<!\w)(?:{'|'.join(_CHI_12)})(?!\w)")
_HAN_CAT = ("Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt", "Lộc Tồn")
_HAN_SAT = ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp")
_HAN_NOI_CAT = re.compile(r"(?<!\w)(?:cát (?:tinh|diệu|củng)|(?:hội|gặp|thêm|có) cát)(?!\w)")
_HAN_NOI_HOA_CAT = re.compile(r"(?<!\w)(?:hóa cát|cát hóa)(?!\w)")
_HAN_NOI_SAT = re.compile(r"(?<!\w)(?:hung sát|ác sát|sát tinh|sát diệu|hung tinh|ác tinh|(?:thêm|gặp|có|bị|hội|hợp|phạm|thấy) (?:hao, )?sát"
                          r"|sát (?:chồng chất|đến|xung|xâm))(?!\w)")
_HAN_KHONG = re.compile(r"(?<!\w)(?:[Kk]hông|[Cc]hẳng|[Cc]hưa|[Cc]hớ|[Đđ]ừng|[Vv]ô)(?: \w+){0,3} $")
_HAN_KHONG_SAU = re.compile(r"(?: \w+)? (?:không|chẳng|chưa)(?!\w)")
_TEN_HAN_RIENG = {"ta_phu": "Tả Phù", "thien_hy": "Thiên Hỉ", "thien_rieu": "Thiên Diêu"}
_HOA_HAN_MAP = {"hoa_loc": "Lộc", "hoa_quyen": "Quyền", "hoa_khoa": "Khoa", "hoa_ky": "Kỵ"}


def _ls_tu_la(la: dict) -> dict:
    """Dựng khung lá tối thiểu từ khuôn `khop_la.la_tu_input` khi người gọi `cau_hop(..., ban_han=True)` không truyền `la_so`.

    Lưu ý: `la_so` thô từ `cast_la_so` còn giữ hai khóa trùng `"Quan Phù"` ở `thai_tue_belt`/`bac_si_belt` nên `han_vuong` đặt `cho["Quan Phù"]=None`
    khi khác cung; còn khi `la_so=None`, `_ls_tu_la` dùng mã đã tách `quan_phu` (`"Quan Phù"`, 官符) và `quan_phu_bs` (`"Quan Phủ"`, 官府).
    """
    sao: dict[str, int] = {}
    for nguon in (la.get("vi_tri") or {}, la.get("sao_nho") or {}):
        for ma, vi in nguon.items():
            if ma in _HOA_HAN_MAP:
                continue
            sao[_TEN_HAN_RIENG.get(ma, vi_star(ma))] = vi
    tu_hoa = {_HOA_HAN_MAP[h]: _TEN_HAN_RIENG.get(s, vi_star(s)) for h, s in (la.get("tu_hoa") or {}).items() if h in _HOA_HAN_MAP}
    return {"chinh_tinh": sao, "tu_hoa": tu_hoa, "menh_index": la.get("menh"), "than_index": la.get("than")}


def han_vuong(cau: str, ls: dict, o: int, sao: str = "") -> str:
    """Vì sao KHÔNG đưa câu bản dịch chữ Hán này cho sage; rỗng nếu đưa được. `o`: chi của cung đang đọc; `sao`: chính tinh đứng ở cung ấy."""
    if (re.sub(r"^\W+", "", cau)[:1].islower() or _HAN_NOI_TIEP.match(cau) or _HAN_DUA_CAU_KHAC.search(cau)
            or (bool(sao) and re.match(rf"\W*(?:Sao )?{re.escape(sao)},? nếu(?!\w)", cau))):
        return "dựa vào câu khác"
    if _HAN_CHUA_DO.search(cau):
        return "điều kiện chưa đo"
    if any(w[:1].isupper() for m in _HAN_PHU_DINH.finditer(cau) for w in m.group(1).split()):
        return "phủ định một sao"
    cho: dict[str, int | None] = {}
    for k in _BANG_SAO:
        for ten, vi in (ls.get(k) or {}).items():
            if " " in ten and "Hao" not in ten:
                cho[ten] = vi if cho.get(ten, vi) == vi else None
    ten = sorted(cho, key=len, reverse=True)
    dau = {t: f"⟦{i}⟧" for i, t in enumerate(ten)}
    con = _HAN_BO_QUA.sub(" ", cau)
    ca_than, noi_menh, cung_khac = bool(_HAN_CA_THAN.search(con)), bool(_HAN_NOI_MENH.search(con)), False
    for t in cau_sach.NGHIA_CUNG:
        con, n = re.subn(rf"(?<!\w){re.escape(t)}(?!\w)", " ", con)
        cung_khac = cung_khac or bool(n and t != "Mệnh")
    for cu, moi in _HAN_BIET_DANH.items():
        con = con.replace(cu, moi)
    for t in ten:
        con = re.sub(rf"(?<!\w){re.escape(t)}(?!\w)", dau[t], con)
    hoa = {a or b for a, b in _HAN_TU_HOA.findall(con)}
    con = _HAN_TU_HOA.sub(" ", con)
    for mau, du in _HAN_TAT_DOI:
        con = mau.sub(", ".join(dau.get(t, "Sát") for t in du), con)
    con = _HAN_TAT_DON_RE.sub(lambda m: dau.get(_HAN_TAT_DON[m.group(0)], "Sát"), con)
    if _HAN_CHUA_RO.search(con):
        return "tên gọi tắt chưa rõ"
    if _HAN_SAO_BI_PHU_DINH.search(con):
        return "phủ định một sao"
    can = {ten[int(i)] for i in re.findall(r"⟦(\d+)⟧", con)} | ({sao} if sao else set())
    khac = can - ({sao} if sao else set())
    if any(ten[int(i)] != sao for i in _HAN_SAO_O_CHI.findall(con)):
        return "điều kiện chưa đo"
    menh, than = ls.get("menh_index"), ls.get("than_index")
    if ca_than or (not noi_menh and (khac or _HAN_NOI_CHI.search(con)) and not cung_khac):
        if o not in (menh, than):
            return "câu nói về Mệnh, Thân"
    elif noi_menh and o != menh:
        return "câu nói về Mệnh, Thân"
    bon = {(o + d) % 12 for d in (0, 4, 6, 8)}
    gan = bon if _HAN_LONG.search(cau) and not _HAN_CHUNG.search(cau) else {o}
    tu = ls.get("tu_hoa") or {}
    if any(cho.get(t) not in gan for t in khac) or any(tu.get(h) not in can for h in hoa):
        return "thiếu sao câu nêu"
    mang = [tu[h] for h in ("Lộc", "Quyền", "Khoa") if h in tu]
    for mau, nhom in ((_HAN_NOI_CAT, [t for t in (*_HAN_CAT, *mang) if t not in can]), (_HAN_NOI_HOA_CAT, mang),
                      (_HAN_NOI_SAT, [t for t in _HAN_SAT if t not in can])):
        co = any(cho.get(t) in bon for t in nhom)
        for m in mau.finditer(cau):
            phu = _HAN_KHONG.search(re.split(r"[,.;:!?]", cau[:m.start()])[-1]) or _HAN_KHONG_SAU.match(cau[m.end():])
            if co == bool(phu):
                return "thiếu điều kiện chung"
    return ""


# Câu nói tiếp câu trước: câu trước không hợp lá thì câu này cũng mất chỗ đứng.
_NOI_TIEP = re.compile(r"\W*(?:Người (?:này|ấy)|Ở (?:các )?(?:cung|chỗ) khác|Nặng thì|Nếu không(?!\s+(?:có|gặp|bị))|Khi ấy|Lúc ấy|Trường hợp (?:này|ấy)|Còn|Nhưng|Tuy nhiên|Vì (?:vậy|thế)|Do đó|Cho nên)(?!\w)", re.I)


def loc_y(y: str, la: dict, nguon: list[str] | None = None, **kw) -> str:
    """Một ý gồm nhiều câu: giữ những câu dùng được. Bỏ ngoặc ghi phái ở đầu, bỏ câu nối tiếp một câu đã bị bỏ, bỏ câu nói cho lúc sao tối mà sao đang sáng."""
    y = re.sub(r"^[\s.]*(?:\([^()]{0,60}\)|→|\w\))?\s*", "", y or "")
    giu, truoc_bo = [], False
    for c in cau_sach._tach_cau(y):
        if not c.strip():
            continue
        truoc_bo = (not cau_hop(c, la, **kw) or (truoc_bo and bool(_NOI_TIEP.match(c)))
                    or bool(kw.get("sao") and cau_sach._trai_do_sang(c, kw["sao"], khop_la.IDX_TO_CHI[kw["o"]], nguon)))
        if not truoc_bo:
            giu.append(c.strip())
    ra = " ".join(giu)
    return ra if len(ra) >= 40 else ""


def chu_cua_sao(sao: list[str], cung_ma: str | None = None) -> list[str]:
    """Chữ sách gốc đặt cho từng sao chính, và những điều dẫn được từ chữ ấy ở cung này (ADR-0020). Nền chung cho cung ít câu sách."""
    ra = []
    for ten in sao:
        s = goc_khi.bang().get(goc_khi._MA.get(ten, ""))
        if not s:
            continue
        if cung_ma == "tat_ach" and not any(d["cung"] == cung_ma for d in s["dan"]):
            continue                              # tính nết của sao không nói gì về thân thể
        y = [d["y"] + (f" ({d['khi']})" if d.get("khi") else "") for d in s["dan"] if d["cung"] == cung_ma]
        ra.append(f"- {ten}: chất của sao là {s['nghia']}." + (f" Ở cung này thường thấy: {'; '.join(y)}." if y else ""))
    return ra


_HOA_SAO_TEN = r"(?:" + "|".join(sorted([*cau_sach._CHINH_TINH_VN, "Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật"], key=len, reverse=True)) + r")"
_HOA_SAO_RE = re.compile(_HOA_SAO_TEN)
_HOA_TEN = r"([Ll]ộc|[Qq]uyền|[Kk]hoa|[Kk][ỵị])"
_HOA_KHONG_PHAI_CUA_SAO = re.compile(r"(?<!\w)(?:tứ|gặp|hội|kèm|xung|không|chưa|chẳng|nhờ|bất kể|đồng cung|cùng cung)(?!\w)", re.I)
_HOA_TRONG_NGOAC = re.compile(rf"({_HOA_SAO_TEN})\s*\(([^()\n]*)\)")
_HOA_NGOAC_SAO_TU = re.compile(rf"(?:tự\s+)?hóa\s+{_HOA_TEN}\s*\(\s*({_HOA_SAO_TEN})\s*\)", re.I)
_HOA_DAU_BANG = re.compile(rf"(?<!\w)[Hh]óa\s+{_HOA_TEN}\s*[:=]\s*({_HOA_SAO_TEN})(?!\w)")
_HOA_NGOAC_SAO_MUI_TEN = re.compile(rf"(?:^|(?<!\w)[-•*])\s*(Lộc|Quyền|Khoa|K[ỵị])\s*\(\s*({_HOA_SAO_TEN})\s*\)\s*(?:→|->|$)")
_HOA_DONG_TANG = re.compile(
    rf"^\s*[-•*]?\s*(?:[^:\n]*?:\s*)?(?:sao\s+)?({_HOA_SAO_TEN})\s+"
    rf"(?:(?:ở|tại)\s+cung\s+[^:(\n—–]+?(?:\s*\(([^()\n]*)\))?|\(cung\s+[^()\n]*?\))\s*[:—–-]\s*([^\n.]*)",
    re.I,
)
_HOA_TANG_VE = re.compile(
    rf"^\s*(?:(?:năm\s+sinh|nguyên\s+cục|đại\s+vận|lưu\s+niên|lưu\s+nguyệt|lưu\s+nhật|lưu\s+tuần|tầng\s+[\w\s]+?)\s+)?[Hh]óa\s+{_HOA_TEN}\s*$",
    re.I,
)
_HOA_LE = re.compile(rf"(?<!\w)[Hh]óa\s+{_HOA_TEN}(?!\w)")


def _chuan_hoa(hoa: str) -> str:
    h = hoa.lower()
    return "kỵ" if h.startswith("k") and h != "khoa" else h


def _cac_cap_hoa(nguon: str) -> set[tuple[str, str]]:
    """Rút đúng các cặp (sao, hóa) ghi tường minh trong `nguon`, không ghép bừa theo dòng (tránh 'Quan Lộc', 'Lộc Tồn' hay sao khác cùng dòng)."""
    cap: set[tuple[str, str]] = set()
    for m in cau_sach._SAO_HOA.finditer(nguon):
        cap.add((m.group(1).lower(), _chuan_hoa(m.group(2))))
    for m in _HOA_TRONG_NGOAC.finditer(nguon):
        sao = m.group(1).lower()
        for ve in re.split(r"[;,]", m.group(2)):
            if _HOA_KHONG_PHAI_CUA_SAO.search(ve) or _HOA_SAO_RE.search(ve):
                continue
            for mh in _HOA_LE.finditer(ve):
                cap.add((sao, _chuan_hoa(mh.group(1))))
    for m in _HOA_NGOAC_SAO_TU.finditer(nguon):
        cap.add((m.group(2).lower(), _chuan_hoa(m.group(1))))
    for m in _HOA_DAU_BANG.finditer(nguon):
        truoc = nguon[max(0, m.start() - 20):m.start()]
        if re.search(rf"{_HOA_SAO_TEN}\s*$", truoc):
            continue
        cap.add((m.group(2).lower(), _chuan_hoa(m.group(1))))
    for dong in nguon.split("\n"):
        if m := _HOA_NGOAC_SAO_MUI_TEN.search(dong):
            cap.add((m.group(2).lower(), _chuan_hoa(m.group(1))))
        if m := _HOA_DONG_TANG.match(dong):
            ngoac_cung = m.group(2) or ""
            if _HOA_SAO_RE.search(ngoac_cung):
                continue
            sao_dau = m.group(1).lower()
            for ve in re.split(r"[,+;]", m.group(3)):
                if mv := _HOA_TANG_VE.match(ve):
                    cap.add((sao_dau, _chuan_hoa(mv.group(1))))
    return cap


def bo_hoa_la(van: str, nguon: str) -> str:
    """Bỏ câu gán bốn Hóa sai: "Thái Dương hóa Lộc" chỉ giữ khi dữ liệu ghi tường minh đúng sao ấy với đúng Hóa ấy.

    Máy viết hay lấy Hóa của năm sinh gán cho năm đang xem (bài thử 23/12: "Năm Bính Ngọ… Thái Dương hóa Lộc", đúng là Thiên Đồng).
    """
    cap = _cac_cap_hoa(nguon)
    ra = []
    for d in van.split("\n"):
        giu = "".join(c for c in cau_sach._tach_cau(d) if all((m.group(1).lower(), _chuan_hoa(m.group(2))) in cap for m in cau_sach._SAO_HOA.finditer(c)))
        if giu.strip() or not d.strip():
            ra.append(giu.strip())
    return "\n".join(ra)


def _bot_lap(van: str) -> str:
    """Mỗi cung chỉ giải nghĩa trong ngoặc ở lần nhắc đầu."""
    da: set[str] = set()

    def thay(m: re.Match) -> str:
        if m.group(1) in da:
            return m.group(1)
        da.add(m.group(1))
        return m.group(0)
    return re.sub(rf"((?:[Cc]ung )?(?:{'|'.join(cau_sach.NGHIA_CUNG)})) \([^()\n]{{2,80}}\)", lambda m: thay(m), van)


def loc(van: str, nguon: str) -> str:
    """Lưới chặn sau khi viết. Lọc xong không còn chữ nào thì trả rỗng để nơi gọi báo lỗi và hoàn xu."""
    van = bo_muc_noi_bo(van)
    van = re.sub(r"^\s*#{1,6}\s+.*$", "", van, flags=re.M)
    van = re.sub(r"([Dd])ữ liệu (?:cũng |còn )?(?:lưu ý|cho biết|cho thấy|ghi|nói|nhắc)(?: rằng| là)?", lambda m: "Sách ghi" if m.group(1) == "D" else "sách ghi", van)
    van = _bot_lap(cau_sach._dung_nghia_cung(bo_hoa_la(cau_sach.loc_bai(van, nguon), nguon)))
    return re.sub(r"\n{3,}", "\n\n", van).strip()


def chu_de_chep(nguon: str) -> str:
    """Đổi chữ máy viết hay chép hỏng sang chữ cùng nghĩa: "lường gạt" hai lần thử 23/12 đều thành "lười gạt"."""
    return nguon.replace("lường gạt", "lừa gạt")


def viet(nguon: str, de_bai: str, *, them_luat: str = "", max_tokens: int = 2500, temperature: float = 0.6) -> str:
    """Một bài văn xuôi viết từ `nguon`. Mọi nhà cung cấp hỏng thì ném ProviderError (không bao giờ trả bài mẫu)."""
    nguon = chu_de_chep(nguon)
    r = goi_chuoi([{"role": "system", "content": LUAT + (f"\n\n{them_luat}" if them_luat else "")},
                   {"role": "user", "content": f"=== DỮ LIỆU ===\n{nguon}\n\n=== VIỆC CẦN VIẾT ===\n{de_bai}"}],
                  temperature=temperature, max_tokens=max_tokens)
    return loc(r.content, nguon)
