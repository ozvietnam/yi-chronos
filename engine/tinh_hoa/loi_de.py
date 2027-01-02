"""Lời dễ hiểu cho từng câu sách (ADR-0017): giữ nguyên câu, chỉ thay chữ nghề bằng lời thường theo bảng cố định.

Đã thử cho máy viết lại từng câu (23/12): sau ba lớp soát vẫn còn khoảng 8 trên 26 câu sai nghĩa, nên bỏ. Các bản sách
trong kho vốn là tiếng Việt đọc được; chỗ làm khách vướng là vài chục chữ nghề lặp đi lặp lại. Thay theo bảng thì không
thêm được ý nào vào sách, chạy ngay lúc mở trang, và mọi câu mới nạp vào kho tự được hưởng.

Sách ghi thì GIỮ (CEO 23/12): bảng này không có dòng nào bỏ hay làm nhẹ lời sách; nguyên văn luôn mở ra được.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from engine.tu_vi.public_sanitize import fix_van_nien_ocr
from engine.tu_vi.viet_names import PALACE_VI, STAR_VI

TEP = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "nhan_cau_sach.json"

# Tên ghép viết tắt -> tên đủ. Chỉ áp dụng sau khi đã che các tên đủ, nên "Thái Dương, Đà La" không bị đọc thành "Dương Đà".
GHEP = {
    "Tử Phủ Vũ Tướng": "Tử Vi, Thiên Phủ, Vũ Khúc, Thiên Tướng", "Sát Phá Liêm Tham": "Thất Sát, Phá Quân, Liêm Trinh, Tham Lang",
    "Sát Phá Tham": "Thất Sát, Phá Quân, Tham Lang", "Cơ Nguyệt Đồng Lương": "Thiên Cơ, Thái Âm, Thiên Đồng, Thiên Lương",
    "Khoa Quyền Lộc": "Hóa Khoa, Hóa Quyền, Hóa Lộc", "Lộc Quyền Khoa": "Hóa Lộc, Hóa Quyền, Hóa Khoa",
    "Quyền Lộc": "Hóa Quyền, Hóa Lộc", "Khoa Quyền": "Hóa Khoa, Hóa Quyền", "Khoa Lộc": "Hóa Khoa, Hóa Lộc",
    "Nhật Nguyệt": "Thái Dương, Thái Âm", "Cự Nhật": "Cự Môn, Thái Dương", "Xương Khúc": "Văn Xương, Văn Khúc",
    "Khôi Việt": "Thiên Khôi, Thiên Việt", "Tả Hữu": "Tả Phù, Hữu Bật", "Phụ Bật": "Tả Phù, Hữu Bật",
    "Không Kiếp": "Địa Không, Địa Kiếp", "Kình Đà": "Kình Dương, Đà La", "Dương Đà": "Kình Dương, Đà La",
    "Hỏa Linh": "Hỏa Tinh, Linh Tinh", "Linh Hỏa": "Linh Tinh, Hỏa Tinh", "Tử Phủ": "Tử Vi, Thiên Phủ", "Tử Tham": "Tử Vi, Tham Lang",
    "Tử Phá": "Tử Vi, Phá Quân", "Vũ Tham": "Vũ Khúc, Tham Lang", "Vũ Sát": "Vũ Khúc, Thất Sát", "Vũ Phá": "Vũ Khúc, Phá Quân",
    "Vũ Tướng": "Vũ Khúc, Thiên Tướng", "Liêm Tham": "Liêm Trinh, Tham Lang", "Liêm Sát": "Liêm Trinh, Thất Sát",
    "Liêm Phá": "Liêm Trinh, Phá Quân", "Cơ Lương": "Thiên Cơ, Thiên Lương", "Cơ Cự": "Thiên Cơ, Cự Môn", "Đồng Lương": "Thiên Đồng, Thiên Lương",
    "Đồng Âm": "Thiên Đồng, Thái Âm", "Cự Đồng": "Cự Môn, Thiên Đồng", "Khốc Hư": "Thiên Khốc, Thiên Hư", "Long Phượng": "Long Trì, Phượng Các",
}
# Một chữ tắt chỉ mở ra khi đứng riêng (hai bên không phải chữ hoa) và không ở đầu câu. Các chữ hai nghĩa (Sát, Phá, Lộc…) để nguyên.
DON = {"Nhật": "Thái Dương", "Nguyệt": "Thái Âm", "Cự": "Cự Môn", "Kình": "Kình Dương", "Đà": "Đà La", "Liêm": "Liêm Trinh",
       "Tham": "Tham Lang", "Đồng": "Thiên Đồng", "Lương": "Thiên Lương", "Cơ": "Thiên Cơ", "Xương": "Văn Xương", "Khúc": "Văn Khúc",
       "Khôi": "Thiên Khôi", "Tả": "Tả Phù", "Hữu": "Hữu Bật"}

# Chữ nghề -> lời thường. Viết theo thứ tự: cụm dài và có ngữ cảnh trước, chữ trơ sau.
_BANG = [
    # tên cách của Thiên Tướng: giữ tên, thêm một lời giải
    (r"[\"“”‘’']?tài ấm giáp ấn[\"“”‘’']?", "“Tài Ấm giáp Ấn” (Thiên Tướng được sao tốt kẹp hai bên)"),
    (r"[\"“”‘’']?hình k[ỵị] giáp ấn[\"“”‘’']?", "“Hình Kỵ giáp Ấn” (Thiên Tướng bị sao xấu kẹp hai bên)"),
    (r"[\"“”‘’']?lộc mã giao trì[\"“”‘’']?", "“Lộc Mã giao trì” (sao tiền bạc gặp Thiên Mã)"),
    # cung và lá số
    (r"cung tử nữ", "cung Tử Tức"), (r"cung giao hữu", "cung Nô Bộc"), (r"cung sự nghiệp", "cung Quan Lộc"), (r"mệnh cung", "cung Mệnh"),
    (r"(?:cung )?tam phương,? tứ chính", "các cung chiếu tới"), (r"(?:ở |cung )?tam phương", "các cung chiếu tới"),
    (r"cung tam hợp", "cung chiếu tới"), (r"đối cung", "cung đối diện"), (r"b[ảổ]n cung", "chính cung đó"), (r"nguyên cục", "lá số gốc"),
    (r"mệnh tạo", "người có lá số"), (r"vô chính diệu", "không có sao chính"), (r"chính diệu", "sao chính"),
    # đứng cùng, đứng một mình
    (r"(?:cùng )?(?:đồng độ|đồng cung) (?:ở|tại)", "cùng đứng ở"), (r"(?:đồng độ|đồng cung) hai cung", "cùng đứng ở hai cung"), (r"(?:cùng )?(?:đồng độ|đồng cung) với", "ở cùng cung với"),
    (r"(?:đồng độ|đồng cung)", "ở cùng cung"), (r"độc (?:tọa|thủ)", "đứng một mình"), (r"(?:trấn |tọa )?thủ cung", "ở cung"), (r"tọa thủ (?:ở|tại)", "đứng ở"), (r"tọa thủ", "đứng ở đó"),
    (r"thủ mệnh", "ở cung Mệnh"),
    # chiếu
    (r"(?:hội hợp|hội chiếu|tương hội|tụ hội|hội tụ) (?:với|cùng)", "gặp"),
    (r"(?:đồng độ|ở cùng cung) hoặc (?:hội hợp|hội chiếu|tương hội|vây chiếu)", "ở cùng cung hoặc chiếu tới"),
    (r"(?:hội hợp|hội chiếu|tương hội|tụ hội|vây chiếu|củng chiếu|hợp chiếu|triều củng)", "cùng chiếu tới"),
    (r"xung hội|đến hội|giao hội", "cùng chiếu tới"),
    (r"xung chiếu", "chiếu thẳng từ cung đối diện"), (r"đối nhau với", "ở đối diện với"),
    (r"giáp cung", "kẹp hai bên"), (r"giáp mệnh", "kẹp hai bên cung Mệnh"),
    (r"không,? kiếp", "Địa Không, Địa Kiếp"),
    # sáng tối — đặt các cụm ghép có ngữ cảnh trước chữ đơn lẻ để tránh "ở sáng hay chỗ sáng"
    (r"(?:tất cả )?đều (?:nhập )?miếu,?\s*vượng\s*(?:hay|hoặc|,)\s*(?:đắc|miếu)\s*địa", "đều ở chỗ sáng, thuận thế"),
    (r"cũng (?:nhập )?miếu,?\s*vượng\s*(?:hay|hoặc|,)\s*(?:đắc|vượng)\s*địa", "cũng ở chỗ sáng, thuận thế"),
    (r"ở (?:nhập )?miếu,?\s*vượng\s*(?:hay|hoặc|,)\s*(?:đắc|vượng)\s*địa", "ở chỗ sáng, thuận thế"),
    (r"cũng (?:nhập )?miếu\s*(?:hay|hoặc|,)\s*(?:đắc|vượng)\s*địa", "cũng ở chỗ sáng"),
    (r"ở (?:nhập )?miếu\s*(?:hay|hoặc)\s*(?:đắc|vượng)\s*địa", "ở chỗ sáng"),
    (r"là nhập miếu", "ở thế sáng sủa"),
    (r"là lạc hãm", "bị hãm tối"),
    (r"nhập miếu", "sáng"), (r"miếu,? vượng(?: địa)?", "sáng"), (r"(?:miếu|vượng|đắc) địa", "chỗ sáng"), (r"hãm địa", "chỗ tối"),
    (r"lạc hãm", "tối"), (r"bình cung", "chỗ không sáng không tối"),
    # loại sao
    (r"tứ sát(?: tinh)?", "bốn sao dữ (Kình Dương, Đà La, Hỏa Tinh, Linh Tinh)"), (r"lục sát(?: tinh)?", "sáu sao dữ"),
    (r"(?:sát tinh|sát diệu|hung sát tinh)", "sao dữ"), (r"(?:hung tinh|hung diệu)", "sao xấu"), (r"(?:cát tinh|cát diệu)", "sao tốt"),
    (r"sao phụ,? tá cát|sao phụ,? tá", "sao trợ giúp"), (r"sao sát, k[ỵị], hình", "sao dữ, Hóa Kỵ, Thiên Hình"),
    (r"sao sát,? k[ỵị]", "sao dữ và Hóa Kỵ"), (r"sao sát", "sao dữ"), (r"sao cát hóa", "sao có Hóa Lộc, Hóa Quyền hay Hóa Khoa"), (r"sao cát", "sao tốt"), (r"sao hung", "sao xấu"),
    (r"sao lộc", "sao tiền bạc (Hóa Lộc, Lộc Tồn)"), (r"[\"“]sao không[\"”]", "sao Không (như Địa Không)"), (r"các sao không", "các sao Không (như Địa Không)"),
    (r"sao đào hoa", "sao duyên tình"), (r"(?:cát hóa|hóa cát)", "Hóa Lộc, Hóa Quyền hay Hóa Khoa đi kèm"),
    # lành dữ
    (r"xu cát t[ịh]?ị hung", "tìm lành tránh dữ"), (r"cát hung", "tốt xấu"), (r"cát (?:lợi|tường)", "tốt lành"), (r"cát", "tốt"),
    (r"tình hình hung", "tình hình xấu"), (r"rất hung", "rất xấu"),
    # lời đoán
    (r"(?:tổ hợp )?tinh hệ", "nhóm sao"),
    (r"nam mệnh chủ về", "với nam giới thường thấy"),
    (r"nữ mệnh chủ về", "với nữ giới thường thấy"),
    (r"chính tinh chủ về", "sao chính gắn với"),
    (r"không chủ về", "không phải là dấu hiệu"), (r"chủ về", "là dấu hiệu"),
    (r"hình khắc", "xung khắc, chia lìa"), (r"lục thân", "người thân"), (r"nhị phòng (?:hay|hoặc) kế thất", "vợ hai, vợ sau"), (r"nhị phòng|kế thất", "vợ sau"), (r"chính thất", "vợ cả"),
    (r"tổ nghiệp", "cơ nghiệp cha ông"), (r"khuynh bại", "sụp đổ"), (r"hoành phát", "phát nhanh"), (r"hậu bối", "người kế tục"),
]
BANG = [(re.compile(rf"(?<!\w)(?:{a})(?!\w)" if not a.startswith("[") and not a.endswith(" )?") else a, re.I), b) for a, b in _BANG]
# Còn chữ nào trong số này thì câu xếp sau các câu đã sạch chữ nghề.
CON_NGHE = re.compile(r"(?<!\w)(chủ về|đồng độ|hội hợp|tam hợp|miếu|(?<!k[iì]m )hãm|chính diệu|sát tinh|cát tinh|xung phá|chế hóa|thủ|tọa|diệu|"
                      r"ám củng|tính hệ|nhập hạn)(?!\w)", re.I)
# Chữ bản in gõ sai, thấy nhiều lần trong kho; nguyên văn mở ra vẫn giữ như bản in.
IN_SAI = {"Thiên Tường": "Thiên Tướng", "Linh Tỉnh": "Linh Tinh", "Hỏa Tỉnh": "Hỏa Tinh", "Hỏa Tịnh": "Hỏa Tinh", "Hóa Quyển": "Hóa Quyền",
          "Hóa Kị": "Hóa Kỵ", "Hoá Kỵ": "Hóa Kỵ", "Hóa Kỷ": "Hóa Kỵ", "chính điệu": "chính diệu", "đông độ": "đồng độ", "đồng đô": "đồng độ", "đổng độ": "đồng độ", "sát tính": "sát tinh", "cát tính": "cát tinh",
          "Tài Ất giáp ấn": "Tài Ấm giáp ấn", "Tử Vị": "Tử Vi", "Hỏa Tình": "Hỏa Tinh", "Hỏa Tượng": "Hỏa Tinh",
          "Có điểu": "Có điều", "có điểu": "có điều", "nhiểu": "nhiều",
          "vợ chổng": "vợ chồng", "Vợ chổng": "Vợ chồng",
          "Có nhân nói": "Cổ nhân nói", "đính tới": "dính tới", "tạp điệu": "tạp diệu", "Vương Đình " + "Chỉ": "Vương Đình Chi", "Vương Đình " + "Chị": "Vương Đình Chi"}
_IN_SAI_RE = re.compile(r"(?<!\w)(" + "|".join(IN_SAI) + r")(?!\w)")
_TEN = sorted({*STAR_VI.values(), *PALACE_VI.values(), "Tả Phụ", "Nguyệt Đức", "Thiên Nguyệt", "Âm Dương", "Dương Nhận", "Hình Tinh"}, key=len, reverse=True)
_TEN_RE = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, _TEN)) + r")(?!\w)")
_GHEP_RE = [(re.compile(r"(?<!\w)" + r",? ".join(k.split()) + r"(?!\w)"), v) for k, v in sorted(GHEP.items(), key=lambda x: -len(x[0]))]
_DON_RE = re.compile(r"(?<!\w)(" + "|".join(DON) + r")(?!\w)")


def _nfc(x: str | None) -> str:
    return unicodedata.normalize("NFC", x or "")


def van_tay(cau: str) -> str:
    return hashlib.sha1(" ".join(_nfc(cau).split()).encode()).hexdigest()[:10]


def _mo_ten(chu: str) -> str:
    """Mở tên sao viết tắt; tên đủ được che trước để không bị cắt ngang."""
    giu: list[str] = []

    def che(x: str) -> str:
        giu.append(x)
        return f"\x00{len(giu) - 1}\x01"

    chu = _TEN_RE.sub(lambda m: che(m.group(1)), chu)
    for r, v in _GHEP_RE:
        chu = r.sub(lambda m, v=v: che(v), chu)

    def don(m: re.Match) -> str:
        truoc, sau = chu[:m.start()].rstrip(" "), chu[m.end():].lstrip(" ")
        dau_cau = not truoc or truoc[-1] in ".:;!?(\"“/-"
        canh = re.search(r"(\w+)$", truoc)
        ke = re.match(r"\w+", sau)
        if dau_cau or (canh and canh.group(1)[0].isupper()) or (ke and ke.group(0)[0].isupper()):
            return m.group(0)
        return che(DON[m.group(1)])

    chu = _DON_RE.sub(don, chu)
    return re.sub(r"\x00(\d+)\x01", lambda m: giu[int(m.group(1))], chu)


def de_doc(cau: str) -> str:
    """Câu sách với chữ nghề đã đổi thành lời thường. Không thêm, không bớt ý."""
    chu = " ".join(_nfc(cau).partition("⟪")[0].replace("**", "").split())   # sau ⟪ là bản chép lại để đối chiếu
    chu = re.sub(r"(?<!\w)Kinh Dương(?! Minh)(?!\w)", "Kình Dương", chu)   # "Kinh Dương Minh" là đường kinh trong y học
    chu = re.sub(r"(?<!quấy )(?<!\w)nhiễu(?!\w| loạn)", "nhiều", re.sub(r"(?<!\w)tính thần(?!\w| kinh)", "tinh thần", chu))   # lỗi quét chữ
    chu = re.sub(r"(?<!cơn )(?<!\w)mưa thêm (?=nhà|đất|ruộng|cửa)", "mua thêm ", chu, flags=re.I)
    chu = re.sub(
        r"(?<!\w)(?<![Bb]ản )(?<![Tt]huộc )([Tt])[íị]nh hệ(?!\s+(?:thống|quả|lụy|trọng|số)\b)(?!\w)",
        lambda m: ("T" if m.group(1) == "T" else "t") + "inh hệ",
        chu,
    )
    chu = _mo_ten(fix_van_nien_ocr(_IN_SAI_RE.sub(lambda m: IN_SAI[m.group(1)], chu)))
    for r, thay in BANG:
        chu = r.sub(lambda m, t=thay: t[0].upper() + t[1:] if m.group(0)[:1].isupper() and (m.start() == 0 or m.string[:m.start()].rstrip()[-1:] in ".!?") else t, chu)
    chu = re.sub(r"(?<!\w)hội (?=[A-ZĐ]|(?:các |những )?sao )", "gặp ", chu)
    chu = re.sub(r"(?<!\w)là là(?!\w)", "là", re.sub(r"\.\.(?!\.)", ".", re.sub(r"\.{3,}", "…", chu)))
    chu = re.sub(r"cùng chiếu tới (?:hay|hoặc) cùng chiếu tới", "cùng chiếu tới", chu).replace("nghiệp cha ông của cha ông", "nghiệp cha ông")
    chu = re.sub(r"\bsáng,\s*vượng\s+(?:hay|hoặc)\s+chỗ sáng\b", "đều ở chỗ sáng", chu)
    chu = re.sub(r"^(?:Miếu|Sáng):\s+(?=Người sinh|Đối với)", "Khi sao sáng: ", chu)
    chu = re.sub(r"\s+([,.;:)])", r"\1", re.sub(r"\s*\[?…\]?\s*", " … ", chu)).strip(" /,;")
    return chu[:1].upper() + chu[1:]


@lru_cache(maxsize=1)
def _bang() -> dict[str, dict]:
    try:
        return json.loads(TEP.read_text(encoding="utf-8"))["y"]
    except (OSError, KeyError, json.JSONDecodeError):
        return {}


def nhan(atom_id: int, cau: str) -> str:
    """"nguoi" (nói về người) | "nghe" (chỉ nói cách xem) | "phu" (phú cổ khó đọc). Chưa có nhãn thì coi là "nguoi"."""
    m = _bang().get(str(atom_id))
    return m["ve"] if m and m.get("van") == van_tay(cau) else "nguoi"
