"""Phần "Mười hai cung" cho khách đọc (ADR-0017): mỗi cung vài câu lời thường, câu đúng lá xếp trước.

Không gọi AI lúc khách mở trang. Câu nào hợp lá là do `khop_la` (ADR-0010) quyết, lời là chính câu sách đã đổi
chữ nghề thành lời thường (`loi_de`). Câu không xếp vào phần chính thì KHÔNG mất: nằm
nguyên văn trong "câu khác" của chính cung đó, kèm lý do.
"""
from __future__ import annotations

import re

from engine.tinh_hoa.dong_dang import gom
from engine.tinh_hoa.goc_khi import khung
from engine.tinh_hoa.kiem import CUNG_GIU_DU_LOI_SACH
from engine.tinh_hoa.loi_de import CON_NGHE, de_doc, nhan
from engine.tinh_hoa.trinh_bay import TEN_NGAN
from engine.tu_vi.cross_school import _CHINH_TINH, co_benh_nang, luan_sao_cung
from engine.tu_vi.khop_la import _SAO_NHO, IDX_TO_CHI, TEN_VN
from engine.tu_vi.provenance import cho_trong
from engine.tu_vi.viet_names import vi_palace, vi_star

# Thứ tự đọc: mình trước, rồi nền nhà, người thân, việc ngoài đời. Mỗi cung: nói về gì, và một câu để tự soi.
CUNG = (
    ("menh", "tính cách và lối sống của mình", "Khi phải tự quyết một việc lớn, mình thường dựa vào điều gì trước tiên?"),
    ("phuc_duc", "nếp nghĩ, sự thảnh thơi, phúc nhà", "Lúc không phải làm gì cho ai, mình thấy yên hay thấy bồn chồn?"),
    ("phu_mau", "cha mẹ, bề trên, giấy tờ học hành", "Điều gì mình vẫn đang làm theo ý cha mẹ mà chưa từng hỏi lại?"),
    ("dien_trach", "nhà cửa, nơi ăn chốn ở", "Nơi mình ở đang giúp mình nghỉ, hay bắt mình phải lo thêm?"),
    ("quan_loc", "công việc, sự nghiệp", "Phần việc nào làm mình say mê quên cả thời gian, phần nào khiến mình thấy đuối sức?"),
    ("no_boc", "bạn bè, đồng nghiệp, người giúp việc cho mình", "Mình hay giữ ai lại bên cạnh vì quý, và ai vì ngại nói?"),
    ("thien_di", "việc đi xa, ra ngoài, gặp người lạ", "Ra khỏi chỗ quen, mình là người khác hay vẫn là mình?"),
    ("tat_ach", "thân thể, chỗ nên chăm sóc", "Lần gần nhất mình nghe thân mình báo mệt, mình đã làm gì?"),
    ("tai_bach", "tiền bạc, cách kiếm và giữ tiền", "Khi có tiền dư, việc đầu tiên mình nghĩ tới là gì?"),
    ("tu_tuc", "con cái", "Mình muốn con nhớ điều gì nhất về những lúc ở bên mình?"),
    ("phu_the", "vợ chồng, chuyện lứa đôi", "Điều mình cần nhất ở người bên cạnh, mình đã nói ra chưa?"),
    ("huynh_de", "anh chị em, người ngang vai", "Với anh chị em, mình đang giữ vai nào từ nhỏ tới giờ?"),
)
NHAC = {
    "tat_ach": "Sách cổ gắn mỗi sao với một phần cơ thể. Đây là lời sách về một cấu hình sao, không phải chẩn đoán; "
               "chuyện sức khỏe thì hỏi thầy thuốc.",
    "tu_tuc": "Sách cổ có nói về số con, con trai con gái. Đây là lời sách về một cấu hình sao, không phải điều sẽ xảy ra.",
}
PHIEN_AM = "tu-vi-dau-so-toan-thu-zh"
TRANG_QUYEN_3 = range(140, 165)      # trang tệp phần "các sao ở mười hai cung", quyển 3
SO_CAU_HIEN = 5
LAY_MOI_PHAI = 10
_CHU = re.compile(r"\w+")
_TEN_SAO = re.compile(r"(?<!\w)(" + "|".join(sorted({*TEN_VN.values(), *_SAO_NHO}, key=len, reverse=True)) + r")(?!\w)")


def _tu(x: str) -> set[str]:
    return set(_CHU.findall(x.lower()))


def _gan_trung(a: set[str], b: set[str]) -> bool:
    return len(a & b) >= 0.8 * max(1, min(len(a), len(b))) and abs(len(a) - len(b)) <= 0.5 * max(len(a), len(b))


def _nguon(a: dict, phai: str) -> str:
    ten = TEN_NGAN.get(phai, phai)
    cho = cho_trong(a.get("book_corpus_id"), a.get("page_start"))
    return f"{ten}, {cho}" if cho else ten


def nhan_loi(a: dict) -> str:
    """Nhãn đứng ngay cạnh câu KHÔNG chắc là nguyên văn sách (ADR-0022). Rỗng: là lời sách, hoặc kho chưa ghim."""
    if a.get("la_loi_sach") is not False or a.get("book_corpus_id") == PHIEN_AM:   # bản phiên âm đã nói rõ ở tên nguồn
        return ""
    if a.get("ghim") == "rut_gon":
        return "Rút gọn từ sách"
    return "Diễn giải" if a.get("ghim") == "dien_giai" else "Chưa đối chiếu được với trang sách"


def _cau(cv: dict, sao: str, muon: bool = False):
    for phai, ds in (cv.get("schools") or {}).items():
        for a in ds:
            yield a, phai, sao, muon


def _chieu_toi(la: dict, chi: str) -> set[str]:
    g = IDX_TO_CHI.index(chi)
    return {s for s, i in la["vi_tri"].items() if i in {g, (g + 4) % 12, (g + 8) % 12, (g + 6) % 12}}


def _noi_ve_sao(loi: str, sao: str, cung: str) -> bool:
    """Câu tả thẳng sao này: tên sao đầu tiên trong câu là chính nó (hoặc câu không nêu tên sao), không nhắc cung khác."""
    ten = _TEN_SAO.search(loi)
    return (not ten or ten.group(1) == sao) and not any(re.search(rf"(?<!\w){vi_palace(c)}(?!\w)", loi) for c, *_ in CUNG if c != cung)


def _gom_cau(cac: list, cung: str) -> tuple[list[dict], list[dict], list[dict]]:
    """(câu chính, câu để riêng, câu phiên âm chỉ dùng làm chứng cho ý nhiều sách cùng nói)."""
    ra, thay, lam_chung = [], [], []
    khac: list[dict] = []
    da: set[int] = set()
    for a, phai, sao, muon in cac:
        if a["atom_id"] in da:
            continue
        da.add(a["atom_id"])
        goc = a.get("nguyen_van") or a.get("source_quote") or ""
        if a.get("vi_rieng") in ("loi_che", "chuyen_rieng", "tu_hai"):       # giữ, nhưng để riêng, không trộn vào lời tả người (ADR-0029, 0038)
            khac.append({"vi": a["vi_rieng"], "nguyen_van": goc, "nguon": _nguon(a, phai), "nhan": nhan_loi(a), "atom_id": a["atom_id"]})
            continue
        benh = a.get("vi_rieng") == "benh_nang" or co_benh_nang(f"{goc} {a.get('viet_thuan') or ''}")
        if benh and cung not in CUNG_GIU_DU_LOI_SACH:
            khac.append({"vi": "benh_nang", "nguyen_van": goc, "nguon": _nguon(a, phai), "nhan": nhan_loi(a), "atom_id": a["atom_id"]})
            continue
        ve = nhan(a["atom_id"], a.get("source_quote") or "")
        phien_am = a.get("book_corpus_id") == PHIEN_AM      # âm Hán Việt: với người đọc hôm nay câu nào cũng là phú cổ
        if phien_am and ve == "nguoi":                      # vẫn làm chứng cho ý nhiều sách cùng nói (ADR-0019)
            lam_chung.append({"loi": de_doc(a.get("source_quote") or ""), "nguon": [_nguon(a, phai)], "chua_chac": a.get("khop_ghi_chu") or "",
                              "muon": muon, "sao": vi_star(sao), "atom_id": a["atom_id"], "nhan": nhan_loi(a)})
        if phien_am or ve != "nguoi":               # chỉ nói cách xem, hay phú cổ: người ngoài nghề không rút ra được gì về mình
            khac.append({"vi": "phu_co" if phien_am or ve != "nghe" else "cach_xem", "nguyen_van": goc, "nguon": _nguon(a, phai), "nhan": nhan_loi(a), "atom_id": a["atom_id"]})
            continue
        loi = de_doc(a.get("source_quote") or "")
        tu = _tu(loi)
        trung = next((c for c, t in thay if _gan_trung(t, tu)), None)
        if trung:                       # hai sách nói gần như một câu: gộp nguồn, không bắt khách đọc hai lần
            if (n := _nguon(a, phai)) not in trung["nguon"]:
                trung["nguon"].append(n)
            continue
        c = {"loi": loi, "nguon": [_nguon(a, phai)], "la_loi_sach": a.get("la_loi_sach") is not False, "nhan": nhan_loi(a), "nguyen_van": goc,
             "rieng": a.get("khop_la") == "rieng", "chua_chac": a.get("khop_ghi_chu") or "", "sao": vi_star(sao) if sao else f"Cả cung {vi_palace(cung)}", "atom_id": a["atom_id"],
             "muon": muon, "chinh": sao in _CHINH_TINH, "benh_nang": benh and cung == "tat_ach", "y_dong": a.get("y_dong") or [], "vi_nam": a.get("vi_nam") or ""}
        ra.append(c)
        thay.append((c, tu))
    # Sao chính trước; trong đó câu đúng cấu hình của lá, rồi câu chung, rồi câu máy chưa chắc.
    ra.sort(key=lambda c: (not c["chinh"], bool(c["chua_chac"]), bool(CON_NGHE.search(c["loi"])), not c["rieng"], c["sao"] not in c["loi"], len(c["loi"]) > 320))
    # Mở đầu bằng một câu tả chung về sao, để người đọc biết đang nói về kiểu người nào, rồi mới tới câu riêng của lá.
    chung = [c for c in ra if c["chinh"] and not c["rieng"] and not c["chua_chac"] and not c["benh_nang"] and not CON_NGHE.search(c["loi"])
             and 120 <= len(c["loi"]) <= 900 and _noi_ve_sao(c["loi"], c["sao"], cung)]
    if chung:
        mo = max(chung, key=lambda c: len(c["loi"]))
        ra.remove(mo)
        ra.insert(0, mo)
    return ra, khac, lam_chung


def muoi_hai_cung(per_palace: dict, la_so: dict, la: dict, nguyet_do: dict | None = None, sach_bang: dict | None = None) -> list[dict]:
    """`per_palace` của lớp 3 (đã lọc theo lá), `la_so` = la_so_input, `la` = lá dạng máy đối chiếu,
    `nguyet_do` = {cung: [(sao, ý)]} các ý Nguyệt Đồ đúng lá (ADR-0019),
    `sach_bang` = {cung: [(sao, ý)]} lời các sách đã chép thành bảng điều kiện: Toàn Thư dịch từ chữ Hán, Tân Biên (ADR-0029, 0030)."""
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chinh = la_so.get("chinh_tinh_per_palace") or {}
    ra = []
    for cung, noi_ve, tu_soi in CUNG:
        chi = fn_to_chi.get(cung)
        if chi not in IDX_TO_CHI:
            continue
        sao = [s for s in chinh.get(chi) or [] if s in _CHINH_TINH]
        cac, muon_tu = [(y, y.get("phai") or "toan_thu_han", s, bool(y.get("muon"))) for s, y in (sach_bang or {}).get(cung) or []], None
        cung_cho = {s for s, i in la["vi_tri"].items() if i == IDX_TO_CHI.index(chi)}
        # Sách gắn thẻ theo tên cung hoặc theo vị trí ("Nhật ở Tý: người tài giỏi…"). Câu theo vị trí nói về người có
        # sao ấy ở cung MỆNH, nên chỉ đọc ở cung Mệnh; để ở cung Tật Ách thì thành lạc đề.
        for khoa in (cung, chi) if cung == "menh" else (cung,):
            for s in sao:
                cac += _cau(luan_sao_cung(s, khoa, limit_per_school=LAY_MOI_PHAI, chi=chi, gender=la_so.get("gender"),
                                          same_stars=cung_cho, tu_chinh_stars=_chieu_toi(la, chi), la=la), s)
            for s, cv in ((per_palace.get(khoa) or {}).get("phu_tinh_views") or {}).items():
                cac += _cau(cv, s)
        if not sao:                     # cung không có sao chính: sách dạy mượn sao của cung đối diện
            doi = IDX_TO_CHI[(IDX_TO_CHI.index(chi) + 6) % 12]
            sao_muon = [s for s in chinh.get(doi) or [] if s in _CHINH_TINH]
            if sao_muon:
                muon_tu = doi
                la_muon = {**la, "vi_tri": {**la["vi_tri"], **{s: IDX_TO_CHI.index(chi) for s in sao_muon}}}
                for s in sao_muon:
                    cac = list(_cau(luan_sao_cung(s, cung, limit_per_school=LAY_MOI_PHAI, chi=chi, gender=la_so.get("gender"),
                                                  same_stars=cung_cho | set(sao_muon), tu_chinh_stars=_chieu_toi(la_muon, chi),
                                                  la=la_muon), s, True)) + cac
                sao = sao_muon
        # Nguyệt Đồ là lời thời nay, để sau các sách; câu nói về cả cung thì lấy tên cung làm nhãn.
        cac += [(y, "nguyet_do_so_menh", s, False) for s, y in (nguyet_do or {}).get(cung) or []]
        if cung != "menh" and (sach_bang or {}).get(cung):     # đã có lời dịch từ chữ Hán thì thôi bản phiên âm của đúng những trang ấy
            cac = [x for x in cac if not (x[0].get("book_corpus_id") == PHIEN_AM and (x[0].get("page_start") or 0) in TRANG_QUYEN_3)]
        cau, khac, lam_chung = _gom_cau(cac, cung)
        ra.append({"cung": cung, "ten": vi_palace(cung), "noi_ve": noi_ve, "chi": chi, "sao": [vi_star(s) for s in sao],
                   "muon_sao": bool(muon_tu), "nhac": NHAC.get(cung, ""), "dong_dang": gom(cau + lam_chung, cung, la, chi),
                   "cau": cau, "hien": SO_CAU_HIEN,
                   "tu_soi": tu_soi, "khac": khac, **({"khung": khung(la)} if cung == "menh" else {})})
    return ra
