"""«Tử Vi Đẩu Số Toàn Thư» quyển 2: các sao vào Mệnh nam, Mệnh nữ, vào hạn (ADR-0029).

Tác giả đã chia sẵn từng sao thành lời chung, bảng "ở cung nào hợp người sinh năm nào", lời cho nam, lời cho nữ, lời khi vào
hạn. Bảng `data/tu_vi/toan_thu_q2.json` ghi từng đoạn ĐÚNG CHỮ trong bản dịch từ chữ Hán, kèm điều kiện sách nêu; lá có đúng thế
sao thì mới hiện. Không dùng AI. Điều kiện viết theo lối của `nguyet_do.py`.

Lời nặng thì KHÔNG bỏ (CEO 23/12), nhưng để riêng, có nói rõ là lời xưa: lời về sống chết, bệnh nặng; lời chê thân phận.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.cross_school import co_benh_nang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien

TEP = resolve_tu_vi_data("toan_thu_q2.json")
PHAI = "toan_thu_han"
CORPUS = "tu-vi-toan-thu-han"
_SONG_CHET = re.compile(r"suối vàng|Nam Kha|cõi âm|mất mạng|mạng phải dứt|chết dữ|không được chết lành|thọ (?:lại )?(?:chẳng|không) dài|tìm đường chết", re.I)
# Lời hạn nói tới tang tóc, tù tội, tan nhà: chỉ xét ở phần hạn, vì ở phần Mệnh các chữ này tả tính của sao.
_HAN_NANG = re.compile(r"chịu tang|tang tóc|máu mủ|hình thương|người mất|hình vợ|hại lục thân|tội đồ|giam cầm|nhà tan|đổ nhà|ách nạn|bệnh ách", re.I)
_CHE = re.compile(r"(?<!\w)(?:dâm|đĩ|kỹ nữ|(?<!suy )(?<!xét )(?<!cho )kỹ|gái hát|con hát|con đòi|con hầu|hầu gái|hầu thiếp|vợ lẽ|thị nữ|tỳ thiếp|hạ tiện|hèn|hèn hạ|lang dạ chó|trộm cắp|liêm sỉ"
                  r"|lòng độc|hiểm ác|gian trá|không đoan chính)(?!\w)", re.I)
# Chữ riêng của cuốn này, đổi thành lời thường trước khi qua bảng chung của `loi_de`.
_DOI = [(re.compile(rf"(?<!\w)(?:{a})(?!\w)"), b) for a, b in (
    (r"cát xương", "tốt đẹp"), (r"cách tài quan văn võ", "thế hợp cho công danh, văn hay võ đều được"), (r"cách tài quan", "thế hợp cho tiền bạc và công danh"), (r"cách tài", "thế hợp cho tiền bạc"),
    (r"quý cách|cách quý", "thế được người trọng"), (r"cách hợp lộc", "thế hợp cho tiền bạc"), (r"cục hạng dưới", "thế kém"), (r"cục hạng giữa", "thế trung bình"),
    (r"(?:cục|cách) hạng trên", "thế tốt nhất"), (r"(?:đất|cung) hãm", "chỗ tối"), (r"đắc địa", "là chỗ sáng"),
    (r"vào miếu", "ở chỗ sáng"), (r"(?:đất|cung) (?:miếu|vượng)", "chỗ sáng"), (r"ác tinh", "sao dữ"), (r"tam hợp thủ chiếu", "chiếu tới"), (r"thủ, chiếu", "đứng đó hoặc chiếu tới"), (r"[Mm]iếu, vượng", "ở chỗ sáng"),
    (r"(?:rơi vào|rơi|vào) cung nhàn", "đứng ở chỗ yếu"), (r"[Nn]gười năm ngắn", "người thấp nhỏ, thân và tay chân đều ngắn"), (r"làm mệnh phụ", "làm vợ người có chức tước"),
    (r"cát tinh củng, chiếu|cát tinh củng", "sao tốt chiếu tới"), (r"hình khắc", "xung khắc, chia lìa"), (r"quan cao tột phẩm", "làm quan tới bậc cao nhất"), (r"bị giáng trích", "bị giáng chức"), (r"quan tai", "tai vạ cửa quan"),
    (r"vượng phu ích tử", "có ích cho chồng con"), (r"sáu năm", "năm"), (r"bốn cung mộ", "bốn cung Thìn, Tuất, Sửu, Mùi"), (r"năm bốn mộ", "năm Thìn, Tuất, Sửu, Mùi"),
    (r"hai hạn", "đại hạn và tiểu hạn"), (r"Thiên Không", "Thiên Không (tức Địa Không)"), (r"cửa [Kk]hông", "cửa chùa"),
)]


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["loai"], d["sao"]), []).append({**d, "dk": doc_dieu_kien(d["khi"])})
    for ds in ra.values():      # lời chung về sao, rồi cung và năm sinh, rồi các trường hợp riêng
        ds.sort(key=lambda d: (bool(d["khi"]), "can:" not in d["khi"]))
    return ra


def _cau(d: dict) -> str:
    chu = ", ".join(x[:1].upper() + x[1:] if i == 0 else x for i, x in enumerate(t.strip(" .;,") for t in d["trich"])) + "."
    for dich, dung in (d.get("sua") or {}).items():      # bản dịch lệch ảnh trang sách: đã mở ảnh phân xử
        chu = chu.replace(dich, dung)
    return chu


def _nang(chu: str, loai: str = "") -> str:
    return "benh_nang" if co_benh_nang(chu) or _SONG_CHET.search(chu) or (loai == "han" and _HAN_NANG.search(chu)) else "loi_che" if _CHE.search(chu) else ""


def _doc(chu: str) -> str:
    for r, b in _DOI:
        chu = r.sub(b, chu)
    chu = re.sub(r"(?<!\w)([Ởở]) ở(?!\w)", r"\1", chu)
    return re.sub(r"(^|[.!?] )(\w)", lambda m: m.group(1) + m.group(2).upper(), chu)


_CHE_NAM = re.compile(r"khốn|không hợp|không (?:bền|ưa|giàu|lâu)|chẳng bền|kém|cô (?:đơn|quả)|thành (?:có )?bại|có bại|mang bệnh|hối tiếc|hạng dưới|phá|yểu|thị phi|ân hận")


def vi_nam(chu: str, sao: str, la: La, i: int) -> str:
    """Vì sao sách nhắc riêng người sinh năm này: sao đặt theo can năm chiếu về đúng cung đang xét (nhật ký quyển 2, mục 2; ADR-0032).

    Lời khen: Lộc Tồn chiếu tới, hoặc chính sao ấy hóa Lộc, Quyền, Khoa. Lời chê: Kình Dương ở ngay cung hay cung đối, hoặc chính sao
    ấy hóa Kỵ. Không thấy thì để trống: đo từng cặp năm và cung, 19% lời khen và 38% lời chê chưa giải được."""
    from engine.tu_vi.khop_la import IDX_TO_CHI
    from engine.tu_vi.viet_names import vi_can, vi_chi, vi_star
    che = bool(_CHE_NAM.search(chu))
    doi = {0: "ngay ở cung này", 6: "chiếu thẳng từ cung đối", 4: "chiếu tới từ tam hợp", 8: "chiếu tới từ tam hợp"}
    dau = f"người sinh năm {vi_can(la.can)}" if la.can else ""
    if not dau:
        return ""
    for k in ((0, 6) if che else (0, 6, 4, 8)):
        if ("kinh_duong" if che else "loc_ton") in la.cho[(i + k) % 12]:
            return f"{dau} có {'Kình Dương' if che else 'Lộc Tồn'} đứng ở {vi_chi(IDX_TO_CHI[(i + k) % 12])}, {doi[k]}"
    from engine.tu_vi.an_sao import TU_HOA_TABLE
    hoa = next((h for h, ten in (TU_HOA_TABLE.get(vi_can(la.can)) or {}).items() if ten == vi_star(sao)), None)
    return f"{dau} thì {vi_star(sao)} hóa {hoa}" if hoa and (hoa == "Kỵ") == che else ""


def _y(loai: str, sao: str, la: La, i: int) -> list[dict]:
    """Các đoạn đúng lá của một sao, ghép lại thành một lời theo thứ tự trong sách; lời nặng tách thành mục riêng."""
    dung = [d for d in _bang().get((loai, sao), []) if la.dung(d["dk"], i) is not None]
    ra = []
    for muc in ("", "loi_che", "benh_nang"):
        ds = [d for d in dung if _nang(_cau(d), loai) == muc]
        if not ds:
            continue
        goc = " ".join(dict.fromkeys(_cau(d) for d in ds))
        nam = next((v for d in ds if any(m == "can" for _, m, _ in d["dk"]) and (v := vi_nam(_cau(d), sao, la, i))), "")
        ra.append({**({"vi_nam": nam} if nam else {}), "atom_id": -(ds[0]["ma"]), "book_corpus_id": CORPUS, "page_start": ds[0]["trang"], "cho_trong": f"quyển 2, trang in {ds[0]['trang']}",
                   "source_quote": _doc(goc), "nguyen_van": goc, "viet_thuan": "", "la_loi_sach": True, "vi_rieng": muc,
                   "khop_la": "rieng" if any(muc_ not in ("gioi",) for d in ds for _, muc_, _ in d["dk"]) else "chung"})
    return ra


def y_menh(la: La) -> list[tuple[str, dict]]:
    """[(sao, ý)] các sao đứng ở cung Mệnh."""
    i = la.cung.get("menh")
    return [] if i is None else [(s, y) for s in sorted(la.cho[i]) for y in _y("menh", s, la, i)]


def y_han(la: La, i: int) -> list[tuple[str, dict]]:
    """[(sao, ý)] các sao gặp ở cung thứ i khi hạn đi tới."""
    from engine.tinh_hoa.loi_de import de_doc
    return [(s, {**y, "source_quote": de_doc(y["source_quote"])}) for s in sorted(la.cho[i % 12]) for y in _y("han", s, la, i % 12)]
