"""Chỗ các sách gặp nhau và chỗ nói khác, trong từng cung (ADR-0019).

CEO 23/12: "Tinh thần của anh là học đồng dạng. Ý kiến di biệt thì bổ sung." Vậy mỗi cung mở đầu bằng điều nhiều sách
cùng nói, bên cạnh là ý nói khác, không bỏ ý nào (các câu vẫn đủ ở danh sách bên dưới).

Không dùng AI, cũng không để máy tự đoán theo chữ: bắt theo chữ sai chừng một phần tư. Bảng `data/tu_vi/dong_dang.json` là
các mệnh đề đã ĐỌC TAY và xếp vào một ý; mệnh đề không có trong bảng thì không tính. Lúc đọc lá, mỗi mệnh đề còn phải
tự nó hợp lá. Nhiều sách cùng nói KHÔNG có nghĩa là đúng: sách sau thường chép sách trước.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from engine.tinh_hoa.goc_khi import _MA as _MA_SAO
from engine.tinh_hoa.goc_khi import vi_sao
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI, KHOP, doc_cau, khop

TEP = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "dong_dang.json"
# cung → [(ý, ý trái lại hoặc None)]
Y: dict[str, list[tuple[str, str | None]]] = {
    "menh": [
        ("thông minh, học nhanh", None),
        ("hiền hòa, nhân hậu", "nóng tính, cương"),
        ("nóng tính, cương", "hiền hòa, nhân hậu"),
        ("có tố chất dẫn dắt người khác", None),
        ("giỏi việc tiền bạc", None),
        ("có tài ăn nói, hợp nghề dùng lời nói", None),
        ("hay lo nghĩ, sống nội tâm", None),
        ("có sức hút, duyên với người khác phái", None),
        ("thích đổi mới, không chịu ngồi yên", "thích sự ổn định"),
        ("thích sự ổn định", "thích đổi mới, không chịu ngồi yên"),
        ("tuổi trẻ vất vả, về sau khá dần", None),
        ("thích giúp người", None),
        ("dễ thấy cô đơn", None),
        ("ngay thẳng, giữ lời, có trách nhiệm", None),
        ("có danh phận, địa vị", "danh phận vừa phải, khó lên cao"),
        ("danh phận vừa phải, khó lên cao", "có danh phận, địa vị"),
        ("sống lâu", None),
        ("có khiếu văn chương, yêu cái đẹp", None),
    ],
    "phu_the": [
        ("nên cưới muộn, hoặc duyên đến muộn", None),
        ("vợ chồng dễ cãi nhau", "vợ chồng hòa thuận"),
        ("vợ chồng hòa thuận", "vợ chồng dễ cãi nhau"),
        ("dễ dang dở, chia tay hoặc cưới hơn một lần", "lứa đôi bền lâu"),
        ("lứa đôi bền lâu", "dễ dang dở, chia tay hoặc cưới hơn một lần"),
        ("người bạn đời giỏi giang, lo được việc", None),
        ("người bạn đời có ngoại hình", None),
        ("người bạn đời cứng cỏi, thích quyết", "người bạn đời hiền, mềm mỏng"),
        ("người bạn đời hiền, mềm mỏng", "người bạn đời cứng cỏi, thích quyết"),
        ("người bạn đời khá giả, có vị thế", None),
        ("hai người chênh tuổi", None),
        ("lấy người ở xa, hoặc hay phải xa nhau", None),
        ("dễ có người thứ ba xen vào", None),
        ("người bạn đời đứng chủ, giỏi hơn mình", None),
    ],
    "tu_tuc": [
        ("ít con", "đông con (từ ba người)"),
        ("đông con (từ ba người)", "ít con"),
        ("có con muộn", None),
        ("con thông minh, học khá", None),
        ("con ngoan, gần gũi cha mẹ", "con cứng đầu, khó gần"),
        ("con cứng đầu, khó gần", "con ngoan, gần gũi cha mẹ"),
        ("con ở xa, ít kề cận", None),
        ("nghiêng về con gái", "nghiêng về con trai"),
        ("nghiêng về con trai", "nghiêng về con gái"),
        ("có con riêng, con nuôi hoặc con hai dòng", None),
        ("con sau này có tiếng, có nghề", None),
    ],
    "quan_loc": [
        ("hợp kinh doanh, buôn bán, tiền bạc", None),
        ("hợp việc quân đội, công an, kỷ luật cao", None),
        ("hợp nghề kỹ thuật, khéo tay", None),
        ("hợp việc chữ nghĩa, dạy học, truyền thông", None),
        ("hợp làm việc công, tổ chức lớn", None),
        ("dễ lên vị trí quản lý", None),
        ("hay đổi việc, đổi hướng", "công việc ổn định"),
        ("công việc ổn định", "hay đổi việc, đổi hướng"),
        ("phải tự gây dựng, đi lên bằng sức mình", None),
        ("có chức quyền, được trọng", "công danh trắc trở, lên xuống"),
        ("công danh trắc trở, lên xuống", "có chức quyền, được trọng"),
    ],
    "tai_bach": [
        ("tự tay làm ra tiền, trước khó sau dễ", None),
        ("tiền vào rồi ra, khó giữ", "giữ được tiền, tích lũy dần"),
        ("giữ được tiền, tích lũy dần", "tiền vào rồi ra, khó giữ"),
        ("dư dả, khá giả", None),
        ("kiếm tiền từ kinh doanh, buôn bán", None),
        ("tiền đến bất ngờ, nhanh", None),
        ("kiếm tiền bằng lời nói, đầu óc, tay nghề", None),
        ("dễ vướng tranh giành, kiện tụng vì tiền", None),
    ],
    "thien_di": [
        ("ra ngoài có người giúp", None),
        ("hợp đi xa, xa quê lập nghiệp", "ở yên một chỗ thì hơn"),
        ("ở yên một chỗ thì hơn", "hợp đi xa, xa quê lập nghiệp"),
        ("ra ngoài nhiều việc, bôn ba", None),
        ("ra ngoài kiếm được tiền", None),
        ("dễ gặp cãi cọ, điều tiếng khi ra ngoài", None),
        ("nên giữ mình khi đi đường", None),
    ],
    "phuc_duc": [
        ("sống thảnh thơi, biết hưởng", "hay lo, khó yên lòng"),
        ("hay lo, khó yên lòng", "sống thảnh thơi, biết hưởng"),
        ("phúc nhà dày, được che chở", None),
    ],
    "phu_mau": [
        ("gần gũi, được cha mẹ lo cho", "khó gần hoặc xa cha mẹ sớm"),
        ("khó gần hoặc xa cha mẹ sớm", "gần gũi, được cha mẹ lo cho"),
        ("cha mẹ khá giả, có tiếng", None),
    ],
    "dien_trach": [
        ("có nhà đất, được thừa hưởng hoặc tự mua", "nhà cửa hay đổi, khó giữ"),
        ("nhà cửa hay đổi, khó giữ", "có nhà đất, được thừa hưởng hoặc tự mua"),
        ("nhà ở sáng sủa, chỗ ở tốt", None),
    ],
    "no_boc": [
        ("có bạn, có người làm giúp sức", "dễ bị bạn bè, người làm phụ lòng"),
        ("dễ bị bạn bè, người làm phụ lòng", "có bạn, có người làm giúp sức"),
        ("quen biết rộng", None),
    ],
    "huynh_de": [
        ("anh chị em hòa thuận, đỡ nhau", "anh chị em khó hợp hoặc ở xa nhau"),
        ("anh chị em khó hợp hoặc ở xa nhau", "anh chị em hòa thuận, đỡ nhau"),
        ("đông anh chị em", "ít anh chị em"),
        ("ít anh chị em", "đông anh chị em"),
    ],
    "tat_ach": [
        ("gan, mật", None),
        ("tim mạch, huyết áp", None),
        ("dạ dày, tiêu hóa", None),
        ("thận, bàng quang, tiết niệu", None),
        ("phổi, đường thở", None),
        ("thần kinh, giấc ngủ", None),
        ("mắt", None),
        ("đầu, chứng đau đầu", None),
        ("da, mụn nhọt, dị ứng", None),
        ("tay chân, xương khớp, thương tích", None),
        ("sinh sản, phụ khoa", None),
        ("đường trong máu, phù thũng", None),
    ],
}
TACH = re.compile(r"(?<=[.;!?])\s+|\s+[·|]\s+")
# Điều kiện nói chung chung thì máy không kiểm được trên lá.
_MO_HO = re.compile(r"(?<!\w)(?:sao (?:dữ|tốt|ác|đôi|lẻ|trợ giúp|duyên tình|tiền bạc|kỵ|khoa văn)|trợ giúp|phụ,? tá|các sao|tình hình (?:xấu|tốt)|nếu không|"
                    r"đi kèm|trừ phi|ban (?:đêm|ngày)|kẹp hai bên|mới)(?!\w)", re.I)
_SANG = re.compile(r"(?<!\w)(?:sáng(?! sủa| lập| dạ| tạo)|miếu|vượng địa)(?!\w)")
_TOI = re.compile(r"(?<!\w)(?:tối|hãm)(?!\w)")
_MOT_MINH = re.compile(r"(?<!\w)(?:một mình|đơn thủ|độc tọa)(?!\w)", re.I)
_NOI_TIEP = re.compile(r"(?:Thì|Nhưng|Mà|Cũng|Đều|Do đó|Vì vậy|Cho nên|Có điều|Nếu không|Là dấu hiệu|Mang ý nghĩa này|Sẽ là)(?!\w)")
_DAU_SAO = re.compile(r"((?:[A-ZĐ]\w+ ?){1,2}(?:, (?:[A-ZĐ]\w+ ?){1,2})*):")
_VO_CHONG = re.compile(r"vợ chồng|(?:vợ|chồng) (?:hay|hoặc) (?:vợ|chồng)", re.I)
_VO = re.compile(r"(?<!\w)(?:vợ|thê|bà nội trợ)(?!\w)", re.I)


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[tuple[str, bool]]]:
    ra: dict[tuple[str, str], list[tuple[str, bool]]] = {}
    try:
        for d in json.loads(TEP.read_text(encoding="utf-8"))["cau"]:
            ra.setdefault((d["cung"], d["cau"]), []).append((d["y"], bool(d.get("chac"))))
    except (OSError, KeyError, json.JSONDecodeError):
        return {}
    return ra


@lru_cache(maxsize=4096)
def _doc(md: str) -> dict:
    return doc_cau(md)


def _goc_phai(nguon: str) -> str:
    """Tên phái; các bản dịch của Toàn Thư là một sách nên tính một."""
    ten = re.split(r", (?:trang|video)", nguon)[0]
    return "Trần Đoàn" if ten.startswith(("Trần Đoàn", "Toàn Thư")) else ten


def _sach_sang(nguon: str) -> str:
    """Câu của sách nào thì sáng, tối xét theo bảng của sách ấy; sách chưa có bảng riêng thì theo bảng của trang (ADR-0041)."""
    phai = _goc_phai(nguon)
    return "toan_thu" if phai == "Trần Đoàn" else "trung_chau" if phai.startswith("Trung Châu") else ""


def _hop(md: str, sao: str | None, la: dict, chi: str, bo_sang_toi: bool = False, sach: str = "") -> bool:
    """Riêng đoạn này có đúng lá không. Cả câu hợp lá chưa đủ: câu dài hay kể nhiều trường hợp."""
    from engine.tu_vi.nguyet_do import _do_sang
    if _MO_HO.search(md):
        return False
    o = IDX_TO_CHI.index(chi)
    if _MOT_MINH.search(md) and sum(1 for s in _CHINH if (la.get("vi_tri") or {}).get(s) == o) != 1:
        return False
    dau = _DAU_SAO.match(md)     # "Tham Lang: sức hút…" là lời về đúng sao ấy, sao ấy phải đứng ở cung này
    if dau and not any((la.get("vi_tri") or {}).get(ma) == o for ten, ma in _MA_SAO.items() if ten in dau.group(1)):
        return False
    sang, toi = bool(_SANG.search(md)), bool(_TOI.search(md))
    if (sang or toi) and not bo_sang_toi:
        ke = {ma for ten, ma in _MA_SAO.items() if ten in md}
        if sang and toi or not sao or ke - {sao} or _do_sang(sao, o, sach) != ("sang" if sang else "toi"):
            return False
    return khop(_doc(md), la, sao_chinh=sao, chi_goc=o)[0] == KHOP


def _dung_gioi(
    md: str,
    cung: str,
    la: dict,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
) -> bool:
    """Lời riêng cho nam / nữ mệnh (kèm khóa tuổi `tuoi_mu`/`tuoi_duong`); và ở cung Phu Thê, tách lời vợ/chồng."""
    from engine.tinh_hoa.lens_0060 import _la_tuoi_tre_em_duong, khop_gioi_va_tuoi_0060

    g = la.get("gioi")
    if g or tuoi_mu is not None or _la_tuoi_tre_em_duong(tuoi_duong):
        if not khop_gioi_va_tuoi_0060(md, g, tuoi_mu, tuoi_duong):
            return False
    if not g:
        return True
    if _doc(md)["gioi"] not in (None, g):
        return False
    if cung != "phu_the":
        return True
    con = _VO_CHONG.sub("", md)
    vo, chong = bool(_VO.search(con)), "chồng" in con.lower()
    return not (vo if g == "F" else chong and not vo)


def _doan(loi: str) -> list[tuple[str, str]]:
    """[(mệnh đề, đoạn phải đọc kèm)]: mệnh đề nối tiếp ("thì…", "nhưng…", viết thường đầu câu) giữ cả phần đứng trước nó."""
    ra, truoc = [], ""
    for md in (x.strip() for x in TACH.split(loi)):
        noi = bool(truoc) and (md[:1].islower() or bool(_NOI_TIEP.match(md)))
        truoc = f"{truoc} {md}" if noi else md
        ra.append((md, truoc))
    return ra


def gom(
    cau: list[dict],
    cung: str,
    la: dict,
    chi: str,
    *,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
) -> list[dict]:
    """[{y, phai, trich, vi_sao, khac}]: ý có từ hai phái trở lên cùng nói, hoặc hai phái nói trái nhau. Nhiều phái nhất đứng trước."""
    from engine.tinh_hoa.lens_0060 import _la_tuoi_tre_em_duong, khop_gioi_va_tuoi_0060

    trai = dict(Y.get(cung, []))
    g = la.get("gioi")
    khoa_tre = tuoi_mu is not None or _la_tuoi_tre_em_duong(tuoi_duong)
    theo: dict[str, dict[str, dict]] = {}
    for c in cau:
        if c["chua_chac"] or c["muon"]:
            continue
        for y, doan in c.get("y_dong") or ():       # Toàn Thư quyển 3: từng câu đã xếp tay và đã xét điều kiện (ADR-0030)
            if khoa_tre and not (
                khop_gioi_va_tuoi_0060(y, g, tuoi_mu, tuoi_duong)
                and khop_gioi_va_tuoi_0060(doan, g, tuoi_mu, tuoi_duong)
            ):
                continue
            for n in c["nguon"]:
                theo.setdefault(y, {}).setdefault(_goc_phai(n), {"loi": doan, "nguon": n, "atom_id": c["atom_id"], "sao": c["sao"], "nhan": ""})
        for md, ca_doan in _doan(c["loi"]):
            ys = _bang().get((cung, md))
            for y, chac in ys or ():
                if khoa_tre and not (
                    khop_gioi_va_tuoi_0060(y, g, tuoi_mu, tuoi_duong)
                    and khop_gioi_va_tuoi_0060(ca_doan, g, tuoi_mu, tuoi_duong)
                ):
                    continue
                if not _dung_gioi(md, cung, la, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong):
                    continue
                # Nguyệt Đồ đã đối chiếu từng nhánh ở `nguyet_do.py`, không cần đọc lại điều kiện từ chữ.
                if not (c["nguon"][0].startswith("Nguyệt Đồ") or _hop(ca_doan, _MA_SAO.get(c["sao"]), la, chi, chac, _sach_sang(c["nguon"][0]))):
                    continue
                for n in c["nguon"]:
                    theo.setdefault(y, {}).setdefault(_goc_phai(n), {"loi": ca_doan, "nguon": n, "atom_id": c["atom_id"], "sao": c["sao"], "nhan": c.get("nhan", "")})
    def goc(y: str, ben: dict) -> list[dict]:       # vì sao: một lời cho mỗi sao đã nói ra ý này (ADR-0020)
        return [v for s in dict.fromkeys(t["sao"] for t in ben.values()) if (v := vi_sao(s, cung, y, la, IDX_TO_CHI.index(chi)))]

    ra, da = [], set()
    for y in sorted(theo, key=lambda y: -len(theo[y])):      # sorted giữ thứ tự gặp khi bằng nhau
        ben_kia = theo.get(trai.get(y)) or {}
        if y in da or (len(theo[y]) < 2 and not set(ben_kia) - set(theo[y])):
            continue
        da |= {y, trai[y]} if ben_kia else {y}
        ra.append({"y": y, "phai": list(theo[y]), "trich": [{"phai": p, **v} for p, v in theo[y].items()], "vi_sao": goc(y, theo[y]),
                   "khac": {"y": trai[y], "phai": list(ben_kia), "vi_sao": goc(trai[y], ben_kia), "trich": [{"phai": p, **v} for p, v in ben_kia.items()]} if ben_kia else None})
    return ra
