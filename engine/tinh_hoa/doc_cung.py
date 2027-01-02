"""Phần "Mười hai cung" cho khách đọc (ADR-0017): mỗi cung vài câu lời thường, câu đúng lá xếp trước.

Không gọi AI lúc khách mở trang. Câu nào hợp lá là do `khop_la` (ADR-0010) quyết, lời là chính câu sách đã đổi
chữ nghề thành lời thường (`loi_de`). Câu không xếp vào phần chính thì KHÔNG mất: nằm
nguyên văn trong "câu khác" của chính cung đó, kèm lý do.
"""
from __future__ import annotations

import re

from engine.tinh_hoa.dong_dang import gom
from engine.tinh_hoa.goc_khi import khung
from engine.tinh_hoa.hinh_tuong_hien_dai import lay_hinh_tuong_sao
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

# Tầng 1 đời thường (decisions/0052): 100% tiếng Việt bình dân, cấm thuật ngữ Hán Việt nghề & giọng phán số phận.
_DOI_THUONG_SAO: dict[str, dict[str, str]] = {
    "tu_vi": {
        "van_hanh": "hay tự đứng mũi chịu sào, thích nắm bức tranh lớn và muốn mọi việc có trật tự rõ ràng",
        "diem_cang": "dễ thấy cô đơn hoặc gồng quá sức vì ngại nhờ vả, sợ người khác làm chưa tới ý mình",
        "viec_hom_nay": "chọn một việc nhỏ giao trọn cho người đáng tin và để họ tự quyết cách làm",
        "khe_tinh_thuc": "Trước khi nhận thêm trách nhiệm, dừng một nhịp thở và tự hỏi: mình làm vì thật sự cần hay vì sợ buông tay?",
    },
    "thien_co": {
        "van_hanh": "đầu óc linh hoạt, nhìn ra nhiều hướng xoay xở và dễ thích nghi khi tình huống đổi thay",
        "diem_cang": "hay nghĩ đi nghĩ lại quá nhiều, khó yên khi chưa nắm hết các khả năng nên dễ mệt óc và do dự",
        "viec_hom_nay": "viết ra đúng hai lựa chọn khả thi nhất rồi chốt bước thử nhỏ đầu tiên trong ngày",
        "khe_tinh_thuc": "Khi suy nghĩ chạy vòng tròn, thở chậm ra ba hơi rồi hỏi: việc này cần nghĩ thêm hay chỉ cần làm thử?",
    },
    "thai_duong": {
        "van_hanh": "sống nhiệt tình, rõ ràng, hay muốn góp sức, soi sáng và lo lắng cho người xung quanh",
        "diem_cang": "dễ cạn năng lượng vì cho đi quá nhiều, hoặc chạnh lòng khi sự hết mình không được đáp lại đúng mức",
        "viec_hom_nay": "dành trước 30 phút nghỉ ngơi riêng cho bản thân trước khi nhận lời giúp thêm ai đó",
        "khe_tinh_thuc": "Trước khi đứng ra lo hộ người khác, dừng lại tự hỏi: mình đang giúp trong sức mình hay đang cố gồng?",
    },
    "vu_khuc": {
        "van_hanh": "thực tế, gọn gàng, nói đi đôi với làm và coi trọng kết quả rõ ràng cùng sự bền vững",
        "diem_cang": "dễ cứng nhắc, tự khắt khe với mình và người gần bên khi cảm thấy việc gì không theo kế hoạch",
        "viec_hom_nay": "trước khi góp ý việc gì, nói trước một điều người kia đã làm tốt rồi mới bàn chỗ cần chỉnh",
        "khe_tinh_thuc": "Khi thấy sốt ruột vì người khác chậm, dừng một nhịp: mình cần kết quả nhanh hay cần cả hai cùng bền?",
    },
    "thien_dong": {
        "van_hanh": "dễ gần, thích không khí êm ấm, biết trân trọng niềm vui giản dị và thường hòa giải tốt trong tập thể",
        "diem_cang": "dễ ngại va chạm, hay trì hoãn việc khó vì muốn giữ yên ổn trước mắt cho mình và người khác",
        "viec_hom_nay": "chọn đúng một việc đang ngại làm nhất và xử lý gọn trong 15 phút đầu ngày",
        "khe_tinh_thuc": "Lúc muốn né một cuộc nói chuyện thẳng, hít sâu và hỏi: tránh bây giờ có làm lòng mình nhẹ hơn thật không?",
    },
    "liem_trinh": {
        "van_hanh": "nhiệt huyết mạnh, trọng chữ tín, đã đặt nguyên tắc thì giữ chặt và có sức bật lớn khi gặp thử thách",
        "diem_cang": "dễ tự bó buộc hoặc nóng ruột, vướng vào cảm giác muốn đúng sai rạch ròi ngay lập tức",
        "viec_hom_nay": "viết ra một giới hạn cần giữ rõ, nhưng nói bằng giọng bình tĩnh thay vì gay gắt",
        "khe_tinh_thuc": "Khi lòng bỗng nóng lên vì thấy bất công, dừng lại đếm ba nhịp trước khi gửi tin nhắn hay trả lời.",
    },
    "thien_phu": {
        "van_hanh": "chín chắn, biết tích lũy, giữ nhịp ổn định và tạo cảm giác an toàn cho tập thể lẫn gia đình",
        "diem_cang": "dễ quá thận trọng, giữ khư khư cách cũ nên bỏ lỡ dịp đổi mới hoặc ôm nhiều chuyện lo xa",
        "viec_hom_nay": "rà lại một thói quen hoặc khoản chi đang cất giữ xem có thể tinh gọn nhẹ nhàng hơn không",
        "khe_tinh_thuc": "Khi thấy ngại thay đổi, dừng một nhịp tự hỏi: mình đang giữ điều thật sự quý hay chỉ giữ vì quen?",
    },
    "thai_am": {
        "van_hanh": "tinh tế, giàu cảm nhận, sống kín đáo và thường gom góp bền bỉ thay vì phô trương ra ngoài",
        "diem_cang": "dễ ôm chuyện trong lòng không nói ra, suy diễn nhiều khi thiếu thông tin rồi tự thấy nặng nề",
        "viec_hom_nay": "nói ra bằng một câu ngắn, rõ ràng điều mình thật sự mong đợi thay vì để người kia tự đoán",
        "khe_tinh_thuc": "Khi thấy chạnh lòng, dừng lại tách bạch: chuyện gì thật sự vừa xảy ra, và phần nào mình đang tự nghĩ thêm?",
    },
    "tham_lang": {
        "van_hanh": "giàu sức hút, ham học hỏi trải nghiệm mới, nhạy với cơ hội và dễ tạo thiện cảm trong giao tiếp",
        "diem_cang": "dễ bị cuốn theo quá nhiều mối quan tâm cùng lúc, khó dừng lại đúng lúc nên dễ phân tán sức lực",
        "viec_hom_nay": "cắt bớt một việc phân tâm để tập trung làm trọn một việc đáng giá nhất trong ngày",
        "khe_tinh_thuc": "Khi một ý tưởng mới bỗng thấy quá hấp dẫn, tạm gác 24 giờ để xem đó là nhu cầu thật hay phút hứng thú.",
    },
    "cu_mon": {
        "van_hanh": "nhạy bén, nhìn sâu vào chi tiết ẩn phía sau câu chuyện và có khả năng đặt câu hỏi trúng vấn đề",
        "diem_cang": "dễ hay ngờ vực, nói thẳng quá mức hoặc mắc kẹt trong chuyện đúng sai từ lời ra tiếng vào",
        "viec_hom_nay": "trước khi kết luận về ý định của ai, hỏi lại một câu mở để nghe trọn phía bên kia",
        "khe_tinh_thuc": "Khi chuẩn bị tranh luận tới cùng, dừng một nhịp: nói điều này giúp hiểu nhau hơn hay chỉ để thắng?",
    },
    "thien_tuong": {
        "van_hanh": "đàng hoàng, giữ lời, công bằng và hay đứng ra làm chỗ tựa đáng tin khi mọi người cần người cân đối",
        "diem_cang": "dễ chịu áp lực vì cố làm vừa lòng cả hai phía, ngại nói không dù bản thân đã quá tải",
        "viec_hom_nay": "tập nói một lời từ chối nhẹ nhàng và rõ ràng cho việc vượt quá khả năng hôm nay",
        "khe_tinh_thuc": "Trước khi gật đầu giúp thêm, hỏi mình một câu: mình nhận lời vì muốn thật hay vì sợ làm người kia buồn?",
    },
    "thien_luong": {
        "van_hanh": "ấm áp, từng trải, thích che chở và hay nhìn vấn đề bằng cái tâm muốn mọi người bớt thiệt thòi",
        "diem_cang": "dễ mang tâm lý lo thay hoặc khuyên bảo hơi nhiều, khiến cả mình lẫn người đối diện thấy nặng",
        "viec_hom_nay": "lắng nghe trọn câu chuyện của một người thân mà chưa vội đưa ra lời khuyên hay giải pháp",
        "khe_tinh_thuc": "Khi muốn nhắc nhở ai đó vì lo cho họ, dừng lại hỏi: lúc này họ đang cần người chỉ đường hay chỉ cần được nghe?",
    },
    "that_sat": {
        "van_hanh": "quyết đoán, dũng cảm, chịu được áp lực lớn và thường bật dậy nhanh nhất trong hoàn cảnh khó khăn",
        "diem_cang": "dễ làm quá nhanh, tự gánh một mình và thiếu kiên nhẫn với nhịp chậm hơn của người xung quanh",
        "viec_hom_nay": "viết ngắn ba bước trước khi bắt tay vào việc lớn thay vì lao đi ngay theo cảm giác gấp gáp",
        "khe_tinh_thuc": "Khi thấy thôi thúc phải giải quyết ngay lập tức, thở chậm một hơi để kiểm tra mình có đang bỏ sót ai không.",
    },
    "pha_quan": {
        "van_hanh": "dám bỏ lối mòn cũ để làm lại gọn gàng hơn, hợp với việc khai mở và xoay chuyển những chỗ đang ì ạch",
        "diem_cang": "dễ thấy nhanh chán khi việc đi vào guồng đều đặn, hoặc đổi hướng hơi gấp khi chưa chuẩn bị đủ nền",
        "viec_hom_nay": "trước khi đập bỏ hay thay đổi việc gì, giữ lại ít nhất một phần tốt đang chạy ổn để làm điểm tựa",
        "khe_tinh_thuc": "Khi muốn thay đổi tất cả cho nhẹ người, dừng một nhịp tự hỏi: đây là lúc cần đổi mới hay chỉ là mệt nhất thời?",
    },
}


def _tao_doi_thuong(cung: str, noi_ve: str, sao_ma: list[str], muon: bool) -> dict[str, str]:
    """Dựng 3 ý đời thường + khe tỉnh thức cho Tầng 1 mở sẵn (`<= 30s`, 0 thuật ngữ nghề, 0 giọng phán)."""
    chu_de = noi_ve.removesuffix(" của mình")
    muc = [_DOI_THUONG_SAO[s] for s in sao_ma if s in _DOI_THUONG_SAO]
    if not muc:
        return {
            "van_hanh": f"Mảng {chu_de} của bạn rất linh hoạt, thay đổi theo môi trường sống và những người bạn đồng hành.",
            "diem_cang": "Dễ bối rối hoặc bị cuốn theo ý kiến xung quanh khi chưa tự đặt rõ điều mình ưu tiên.",
            "viec_hom_nay": f"Dành 5 phút viết ra một điều bạn thật sự coi trọng nhất trong mảng {chu_de} lúc này.",
            "khe_tinh_thuc": "Khi thấy lung lay theo nhận xét của người ngoài, dừng một nhịp thở rồi quay về hỏi điều mình đang cần.",
        }
    dau = muc[0]
    if len(muc) == 1:
        van_hanh = (
            f"Mảng {chu_de} vốn mềm dẻo, tùy hoàn cảnh mà đổi sắc; tham khảo nét mượn: bạn {dau['van_hanh']}."
            if muon
            else f"Trong mảng {chu_de}, bạn {dau['van_hanh']}."
        )
        cang_txt = dau["diem_cang"]
        diem_cang = f"Chỗ dễ mỏi: {cang_txt[0].upper() + cang_txt[1:]}."
    else:
        hai = muc[1]
        van_hanh = (
            f"Mảng {chu_de} vốn mềm dẻo, tùy hoàn cảnh mà đổi sắc; tham khảo nét mượn: bạn {dau['van_hanh']}, đồng thời {hai['van_hanh']}."
            if muon
            else f"Trong mảng {chu_de}, bạn {dau['van_hanh']}; đồng thời cũng {hai['van_hanh']}."
        )
        diem_cang = f"Hai nét này dễ kéo qua lại: vừa {dau['diem_cang']}, vừa {hai['diem_cang']}."
    viec = dau["viec_hom_nay"]
    return {
        "van_hanh": van_hanh,
        "diem_cang": diem_cang,
        "viec_hom_nay": viec[0].upper() + viec[1:] + ("" if viec.endswith(".") else "."),
        "khe_tinh_thuc": dau["khe_tinh_thuc"],
    }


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


def _tuoi_tre_em(la_so: dict) -> int | None:
    """Trả tuổi mụ khi lá số thuộc trẻ em (< 18) để khóa nội dung người lớn; ngược lại None."""
    from engine.tinh_hoa.lens_0060 import _la_so_huu_han, xac_dinh_thau_kinh

    t = xac_dinh_thau_kinh(la_so).get("tuoi_mu")
    if _la_so_huu_han(t) and 0 < t < 18:
        return int(t)
    return None


def _gom_cau(
    cac: list,
    cung: str,
    *,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
) -> tuple[list[dict], list[dict], list[dict]]:
    """(câu chính, câu để riêng, câu phiên âm chỉ dùng làm chứng cho ý nhiều sách cùng nói)."""
    from engine.tinh_hoa.lens_0060 import (
        _la_tuoi_tre_em_duong,
        khop_gioi_va_tuoi_0060,
        loc_cau_theo_gioi_tuoi_0060,
    )

    khoa_tre = tuoi_mu is not None or _la_tuoi_tre_em_duong(tuoi_duong)
    ra, thay, lam_chung = [], [], []
    khac: list[dict] = []
    da: set[int] = set()
    for a, phai, sao, muon in cac:
        if a["atom_id"] in da:
            continue
        da.add(a["atom_id"])
        goc = a.get("nguyen_van") or a.get("source_quote") or ""
        sq = a.get("source_quote") or ""
        if khoa_tre and not (
            khop_gioi_va_tuoi_0060(goc, gender, tuoi_mu, tuoi_duong)
            and (not sq or sq == goc or khop_gioi_va_tuoi_0060(sq, gender, tuoi_mu, tuoi_duong))
        ):
            continue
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
            chung_loi = de_doc(a.get("source_quote") or "")
            if khoa_tre:
                chung_loi = loc_cau_theo_gioi_tuoi_0060(chung_loi, gender, tuoi_mu, tuoi_duong)
            if chung_loi:
                lam_chung.append({"loi": chung_loi, "nguon": [_nguon(a, phai)], "chua_chac": a.get("khop_ghi_chu") or "",
                                  "muon": muon, "sao": vi_star(sao), "atom_id": a["atom_id"], "nhan": nhan_loi(a)})
        if phien_am or ve != "nguoi":               # chỉ nói cách xem, hay phú cổ: người ngoài nghề không rút ra được gì về mình
            khac.append({"vi": "phu_co" if phien_am or ve != "nghe" else "cach_xem", "nguyen_van": goc, "nguon": _nguon(a, phai), "nhan": nhan_loi(a), "atom_id": a["atom_id"]})
            continue
        loi = loc_cau_theo_gioi_tuoi_0060(de_doc(a.get("source_quote") or ""), gender, tuoi_mu, tuoi_duong)
        if not loi:
            continue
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
    from engine.tinh_hoa.lens_0060 import xac_dinh_thau_kinh

    fn_to_chi = la_so.get("fn_to_chi") or {}
    chinh = la_so.get("chinh_tinh_per_palace") or {}
    tk_0060 = xac_dinh_thau_kinh(la_so)
    tuoi_mu_tre = _tuoi_tre_em(la_so)
    tuoi_duong_tre = la_so.get("tuoi_duong") if tk_0060.get("la_tre_em") else None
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
        cau, khac, lam_chung = _gom_cau(
            cac, cung, gender=la_so.get("gender"), tuoi_mu=tuoi_mu_tre, tuoi_duong=tuoi_duong_tre,
        )
        ra.append({"cung": cung, "ten": vi_palace(cung), "noi_ve": noi_ve, "chi": chi, "sao": [vi_star(s) for s in sao],
                   "muon_sao": bool(muon_tu), "nhac": NHAC.get(cung, ""),
                   "dong_dang": gom(cau + lam_chung, cung, la, chi, tuoi_mu=tuoi_mu_tre, tuoi_duong=tuoi_duong_tre),
                   "doi_thuong": _tao_doi_thuong(cung, noi_ve, sao, bool(muon_tu)),
                   "hinh_tuong": lay_hinh_tuong_sao(TEN_VN.get(sao[0], "")) if sao else None,
                   "cau": cau, "hien": SO_CAU_HIEN,
                   "tu_soi": tu_soi, "khac": khac, **({"khung": khung(la)} if cung == "menh" else {})})
    return ra
