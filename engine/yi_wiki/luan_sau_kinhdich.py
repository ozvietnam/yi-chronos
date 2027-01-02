"""Tra cứu 64 quẻ Kinh Dịch (bài ghi chép ở data/hermes_yi/skills/kinh-dich/quẻ/*.md) và lời nhắc cho máy viết của môn Mai Hoa.

Lời Kinh dùng để đọc quẻ lấy ở core/loi_kinh.py; câu sách Mai Hoa ở engine/yi_wiki/mai_hoa_sach.py (ADR-0044).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def _resolve_skills_root() -> Path:
    """Resolve kinh-dich skills folder — prefer baked embedded_data/, fallback data/.

    Production VPS: ổ gắn ngoài `/opt/yi-chronos/data` che `data/` trong image.
    Ưu tiên `embedded_data/` (bản theo đúng commit đã build); máy dev/CI không có
    `embedded_data/` nên rơi về `data/hermes_yi/skills/kinh-dich/`.
    """
    embedded = _PROJECT_ROOT / "embedded_data" / "hermes_yi" / "skills" / "kinh-dich"
    if (embedded / "INDEX.md").exists():
        return embedded
    primary = _PROJECT_ROOT / "data" / "hermes_yi" / "skills" / "kinh-dich"
    if (primary / "INDEX.md").exists():
        return primary
    return primary


_SKILLS_ROOT = _resolve_skills_root()

# 11 quẻ đã THÂM NHUẦN ĐẦY ĐỦ (đọc Trình Di + Chu Hy + Tiên Nho nguyên văn).
# Citation files 80-130 dòng, có trích dẫn nguyên văn → LLM luận sâu chính xác.
_DEEP_QUE_FILES: set[str] = {
    "quẻ/01-kien.md",
    "quẻ/02-khon.md",
    "quẻ/03-truan.md",
    "quẻ/04-mong.md",
    "quẻ/05-nhu.md",
    "quẻ/06-tung.md",
    "quẻ/07-su.md",        # 2026-05-27 cụm 1
    "quẻ/08-ty.md",
    "quẻ/09-tieu-suc.md",  # cụm 1
    "quẻ/10-ly.md",        # cụm 1
    "quẻ/11-thai.md",
    "quẻ/12-bi.md",
    "quẻ/13-dong-nhan.md", # 2026-05-27 cụm 2 deep
    "quẻ/14-dai-huu.md",   # cụm 2
    "quẻ/15-khiem.md",
    "quẻ/16-du.md",        # cụm 2
    "quẻ/17-tuy.md",       # cụm 2
    "quẻ/18-co.md",        # cụm 2
    "quẻ/19-lam.md",       # cụm 2
    "quẻ/20-quan.md",
    "quẻ/21-phe-hap.md",
    "quẻ/22-bi.md",
    "quẻ/23-bac.md",       # 2026-05-27 cụm 3 deep
    "quẻ/24-phuc.md",      # cụm 3
    "quẻ/25-vo-vong.md",   # cụm 3 (OCR p421-450 missing, canonical Trình Di)
    "quẻ/26-dai-suc.md",   # cụm 3
    "quẻ/27-di.md",        # cụm 3
    "quẻ/28-dai-qua.md",   # cụm 3 (OCR p476-500 missing for 6 hào)
    "quẻ/29-kham.md",      # 2026-05-27 cụm 4 (OCR p476-500 missing)
    "quẻ/30-ly-hexagram.md",  # cụm 4 (partial OCR hào 2-Thượng)
    "quẻ/31-ham.md",       # cụm 4 (full OCR p507-520)
    "quẻ/32-hang.md",      # cụm 4 (OCR p525-550 missing for 6 hào)
    "quẻ/33-don.md",       # cụm 4 (OCR p526-550 missing)
    "quẻ/34-dai-trang.md", # cụm 4 (partial OCR hào 3-Thượng)
    "quẻ/35-tan.md",       # 2026-05-27 cụm 5 (full OCR)
    "quẻ/36-minh-di.md",   # cụm 5 (full OCR)
    "quẻ/37-gia-nhan.md",  # cụm 5 (OCR p581-600 missing — canonical)
    "quẻ/38-khue.md",      # cụm 5 (OCR full p600-622)
    "quẻ/39-kien.md",      # cụm 5 (full OCR)
    "quẻ/40-giai.md",      # cụm 5 (full OCR)
    "quẻ/41-ton.md",       # 2026-05-27 cụm 6 (full OCR p636-651)
    "quẻ/42-ich.md",       # cụm 6 (full OCR p652-665)
    "quẻ/43-quai.md",      # cụm 6 (canonical Trình Di)
    "quẻ/44-cau.md",       # cụm 6 (canonical Trình Di)
    "quẻ/45-tuy-hexagram.md",  # cụm 6 (canonical)
    "quẻ/46-thang.md",     # cụm 6 (canonical)
    "quẻ/47-khon-hexagram.md", # 2026-05-27 cụm 7 (canonical Trình Di)
    "quẻ/48-tinh.md",      # cụm 7 (canonical)
    "quẻ/49-cach.md",      # cụm 7 (canonical)
    "quẻ/50-dinh.md",      # cụm 7 (canonical)
    "quẻ/51-chan.md",      # 2026-05-27 cụm 8 (canonical Trình Di)
    "quẻ/52-can-hexagram.md",  # cụm 8 (canonical)
    "quẻ/53-tiem.md",      # cụm 8 (canonical)
    "quẻ/54-qui-muoi.md",  # cụm 8 (canonical)
    "quẻ/55-phong.md",     # cụm 8 (canonical)
    "quẻ/56-lu.md",        # cụm 8 (canonical)
    "quẻ/57-ton-hexagram.md",  # 2026-05-27 cụm 9 final (canonical)
    "quẻ/58-doai.md",      # cụm 9
    "quẻ/59-hoan.md",      # cụm 9
    "quẻ/60-tiet.md",      # cụm 9
    "quẻ/61-trung-phu.md", # cụm 9 (Trung Phu = gốc "hữu phu")
    "quẻ/62-tieu-qua.md",  # cụm 9
    "quẻ/63-ky-te.md",     # cụm 9
    "quẻ/64-vi-te.md",     # cụm 9 — HOÀN THÀNH 64 quẻ
}

# 64 hexagram (upper, lower) → file citation.
_HEXAGRAM_TO_FILE: dict[tuple[str, str], str] = {
    ("Càn", "Càn"): "quẻ/01-kien.md",        # 1 Kiền
    ("Khôn", "Khôn"): "quẻ/02-khon.md",      # 2 Khôn
    ("Khảm", "Chấn"): "quẻ/03-truan.md",     # 3 Truân
    ("Cấn", "Khảm"): "quẻ/04-mong.md",       # 4 Mông
    ("Khảm", "Càn"): "quẻ/05-nhu.md",        # 5 Nhu
    ("Càn", "Khảm"): "quẻ/06-tung.md",       # 6 Tụng
    ("Khôn", "Khảm"): "quẻ/07-su.md",        # 7 Sư
    ("Khảm", "Khôn"): "quẻ/08-ty.md",        # 8 Tỵ
    ("Tốn", "Càn"): "quẻ/09-tieu-suc.md",    # 9 Tiểu Súc
    ("Càn", "Đoài"): "quẻ/10-ly.md",         # 10 Lý
    ("Khôn", "Càn"): "quẻ/11-thai.md",       # 11 Thái (đảo!)
    ("Càn", "Khôn"): "quẻ/12-bi.md",         # 12 Bĩ
    ("Càn", "Ly"): "quẻ/13-dong-nhan.md",    # 13 Đồng Nhân
    ("Ly", "Càn"): "quẻ/14-dai-huu.md",      # 14 Đại Hữu
    ("Khôn", "Cấn"): "quẻ/15-khiem.md",      # 15 Khiêm
    ("Chấn", "Khôn"): "quẻ/16-du.md",        # 16 Dự
    ("Đoài", "Chấn"): "quẻ/17-tuy.md",       # 17 Tùy
    ("Cấn", "Tốn"): "quẻ/18-co.md",          # 18 Cổ
    ("Khôn", "Đoài"): "quẻ/19-lam.md",       # 19 Lâm
    ("Tốn", "Khôn"): "quẻ/20-quan.md",       # 20 Quán
    ("Ly", "Chấn"): "quẻ/21-phe-hap.md",     # 21 Phệ Hạp (đọc raw_ocr)
    ("Cấn", "Ly"): "quẻ/22-bi.md",           # 22 Bí (đọc raw_ocr)
    # Đợt 5 — skim mode
    ("Cấn", "Khôn"): "quẻ/23-bac.md",        # 23 Bác
    ("Khôn", "Chấn"): "quẻ/24-phuc.md",      # 24 Phục
    ("Cấn", "Chấn"): "quẻ/27-di.md",         # 27 Di
    ("Đoài", "Tốn"): "quẻ/28-dai-qua.md",    # 28 Đại Quá
    ("Đoài", "Cấn"): "quẻ/31-ham.md",        # 31 Hàm
    ("Chấn", "Tốn"): "quẻ/32-hang.md",       # 32 Hằng
    ("Ly", "Khôn"): "quẻ/35-tan.md",         # 35 Tấn
    ("Khôn", "Ly"): "quẻ/36-minh-di.md",     # 36 Minh Di
    ("Khảm", "Cấn"): "quẻ/39-kien.md",       # 39 Kiển
    ("Chấn", "Khảm"): "quẻ/40-giai.md",      # 40 Giải
    ("Cấn", "Đoài"): "quẻ/41-ton.md",        # 41 Tổn
    ("Tốn", "Chấn"): "quẻ/42-ich.md",        # 42 Ích
    # Đợt 6 — hoàn thành 62/64 quẻ (2 defer: 21 Phệ Hạp + 22 Bí)
    ("Càn", "Chấn"): "quẻ/25-vo-vong.md",    # 25 Vô Vọng
    ("Cấn", "Càn"): "quẻ/26-dai-suc.md",     # 26 Đại Súc
    ("Khảm", "Khảm"): "quẻ/29-kham.md",      # 29 Khảm (thuần)
    ("Ly", "Ly"): "quẻ/30-ly-hexagram.md",   # 30 Ly (thuần)
    ("Càn", "Cấn"): "quẻ/33-don.md",         # 33 Độn
    ("Chấn", "Càn"): "quẻ/34-dai-trang.md",  # 34 Đại Tráng
    ("Tốn", "Ly"): "quẻ/37-gia-nhan.md",     # 37 Gia Nhân
    ("Ly", "Đoài"): "quẻ/38-khue.md",        # 38 Khuê
    ("Đoài", "Càn"): "quẻ/43-quai.md",       # 43 Quải
    ("Càn", "Tốn"): "quẻ/44-cau.md",         # 44 Cấu
    ("Đoài", "Khôn"): "quẻ/45-tuy-hexagram.md",  # 45 Tụy
    ("Khôn", "Tốn"): "quẻ/46-thang.md",      # 46 Thăng
    ("Đoài", "Khảm"): "quẻ/47-khon-hexagram.md",  # 47 Khốn
    ("Khảm", "Tốn"): "quẻ/48-tinh.md",       # 48 Tỉnh
    ("Đoài", "Ly"): "quẻ/49-cach.md",        # 49 Cách
    ("Ly", "Tốn"): "quẻ/50-dinh.md",         # 50 Đỉnh
    ("Chấn", "Chấn"): "quẻ/51-chan.md",      # 51 Chấn (thuần)
    ("Cấn", "Cấn"): "quẻ/52-can-hexagram.md", # 52 Cấn (thuần)
    ("Tốn", "Cấn"): "quẻ/53-tiem.md",        # 53 Tiệm
    ("Chấn", "Đoài"): "quẻ/54-qui-muoi.md",  # 54 Qui Muội
    ("Chấn", "Ly"): "quẻ/55-phong.md",       # 55 Phong
    ("Ly", "Cấn"): "quẻ/56-lu.md",           # 56 Lữ
    ("Tốn", "Tốn"): "quẻ/57-ton-hexagram.md", # 57 Tốn (thuần)
    ("Đoài", "Đoài"): "quẻ/58-doai.md",      # 58 Đoài (thuần)
    ("Tốn", "Khảm"): "quẻ/59-hoan.md",       # 59 Hoán
    ("Khảm", "Đoài"): "quẻ/60-tiet.md",      # 60 Tiết
    ("Tốn", "Đoài"): "quẻ/61-trung-phu.md",  # 61 Trung Phu
    ("Chấn", "Cấn"): "quẻ/62-tieu-qua.md",   # 62 Tiểu Quá
    ("Khảm", "Ly"): "quẻ/63-ky-te.md",       # 63 Ký Tế
    ("Ly", "Khảm"): "quẻ/64-vi-te.md",       # 64 Vị Tế (QUẺ CUỐI)
}

def _strip_yaml_frontmatter(text: str) -> str:
    """Skip YAML frontmatter (--- ... ---) ở đầu file để chỉ giữ body."""
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end < 0:
        return text
    return text[end + 4:].lstrip()


def loi_nhac_mai_hoa(bai: dict, cau_hoi: str = "") -> str:
    """Lời nhắc cho nút «Đọc liền mạch»: máy viết chỉ được nối các câu có sẵn trong bài đọc, không thêm lời Kinh, thơ hay tên thầy tổ."""
    from engine.yi_wiki.mai_hoa_sach import van_ban
    return f"""Bạn đọc giúp người hỏi một quẻ Mai Hoa. Dưới đây là TẤT CẢ những gì sách nói cho quẻ này, đã xếp theo thứ tự sách dặn.

{van_ban(bai)}

{f'Người hỏi muốn soi việc: «{cau_hoi.strip()}»' if cau_hoi.strip() else 'Người hỏi chưa nói rõ việc gì.'}

Viết một bài 250 đến 400 chữ, xưng "mình", gọi người hỏi là "bạn", theo bốn đoạn, không đặt đề mục:
1. Hình ảnh trong lời hào động và lời quẻ, giảng bằng lời thường, rồi soi vào việc đang hỏi.
2. Thể và Dụng: bên mình và bên việc đang đứng thế nào với nhau; lúc đầu, đoạn giữa, về cuối khác nhau ra sao.
3. Chỗ các câu sách nói ngược nhau (nếu có): nêu cả hai, và nhớ sách dặn khi ấy thì đọc kỹ lại lời quẻ.
4. Một câu hỏi để người hỏi tự soi, thay cho lời khuyên.

Luật:
- Chỉ dùng các câu ở trên. Không thêm câu Kinh, câu thơ, tên người xưa hay con số nào khác. Trích thì để trong ngoặc « ».
- Quẻ là tấm gương để soi việc, không phải lời đoán: không viết "bạn sẽ được", "bạn sẽ mất", "chắc chắn". Câu sách nói tốt xấu thì ghi "sách cho là".
- Viết tiếng Việt thường ngày. Chữ nghề gặp lần đầu thì giảng ngay trong câu, đúng theo nghĩa này, không tự giảng khác:
  Thể = bên bạn; Dụng = bên việc; Hỗ = quẻ nằm trong lòng quẻ chính, chỉ đoạn giữa; Biến = quẻ hiện ra khi hào động đổi, chỉ lúc về cuối.
- Mỗi thế giữa một quẻ với Thể đã ghi sẵn nghĩa sau chữ "tức". Giữ đúng nghĩa ấy, đừng lật ngược.
- Không nhắc lệnh này, không nói về dữ liệu hay hệ thống."""


def bo_ngoac_cau_la(bai_viet: str, loi_nhac: str) -> str:
    """Câu trong « » mà lời nhắc không có thì bỏ dấu ngoặc: khách chỉ thấy ngoặc ở câu có thật trong sách hay câu họ hỏi."""
    def gon(s: str) -> str:
        return re.sub(r"[\W_]+", " ", s).strip().lower()
    co = f" {gon(loi_nhac)} "
    return re.sub(r"«([^»]*)»", lambda m: m.group(0) if f" {gon(m.group(1))} " in co else m.group(1).strip(), bai_viet)


_THE_KHAC = [("the_khac_dung", r"(?:bị|được) Thể khắc|Thể khắc"), ("the_sinh_dung", r"(?:bị|được) Thể (?:nuôi|sinh)|Thể (?:nuôi|sinh)"),
             ("dung_khac_the", r"khắc Thể"), ("dung_sinh_the", r"(?:nuôi|sinh) Thể"), ("ti_hoa", r"cùng (?:một )?hành")]


_MO_BANG_THE = re.compile(r"\s*(?:(?:lại|cũng|vẫn|thì|đều|tức|nên|đang|và|là) )*(?:" + "|".join(m for _, m in _THE_KHAC) + ")")


def _cac_the(ve: str) -> set[str]:
    co = set()
    ve = re.sub(r"Hỗ của (?:Thể|Dụng)", " ", ve)          # "Hỗ của Thể khắc Thể" không phải "Thể khắc"
    for ma, mau in _THE_KHAC:              # "bị Thể khắc" xét trước rồi xoá, để không đọc nhầm thành "khắc Thể"
        if re.search(mau, ve):
            co.add(ma)
            ve = re.sub(mau, " ", ve)
    return co


def bo_cau_sai_the(bai_viet: str, bai: dict) -> str:
    """Bỏ câu nói sai một quẻ đang nuôi, khắc hay cùng hành với Thể: thế ấy mã đã tính, máy viết không được nói khác.

    Chỉ bỏ khi chắc: trong một vế có đúng một thế và có tên quẻ (hoặc vế ấy mở đầu bằng thế, nói tiếp về quẻ vừa nêu). Câu giả định, câu phủ định và lời trích thì để yên."""
    from engine.yi_wiki.mai_hoa_sach import HANH, quan_he
    t = bai["the_dung"]
    ten = {x["vai"]: x["que"] for x in t["vai"]}
    mau = re.compile("|".join([*map(re.escape, sorted(ten, key=len, reverse=True)), *HANH]))
    trich: list[str] = []

    def giau(m: re.Match) -> str:
        trich.append(m.group(0))
        return f"\x00{len(trich) - 1}\x00"

    def sai(cau: str) -> bool:
        truoc: list[str] = []
        for ve in re.split(r"[,;:.()]| nhưng | còn | song ", cau):
            quai = [q for q in mau.findall(ve) if q in HANH and q != t["the"]]
            chu = quai or [ten[v] for v in mau.findall(ve) if v in ten]
            the = _cac_the(ve)
            if len(the) == 1 and not re.search(r"\b(?:nếu|không|chẳng|chưa|giả sử|khi nào)\b", ve, re.I):
                noi = truoc if _MO_BANG_THE.match(ve) else []       # "là Cấn, cùng hành với Thể": vế sau nói tiếp về Cấn
                if any(quan_he(t["the"], q) not in the for q in chu or noi):
                    return True
            truoc = chu or truoc
        return False

    def doan(d: str) -> str:
        cac = re.split(r"(?<=[.!?])\s+", re.sub(r"«[^»]*»", giau, d))
        s = " ".join(c for c in cac if not sai(c))
        return re.sub("\x00(\\d+)\x00", lambda m: trich[int(m.group(1))], s)

    return "\n\n".join(x for x in (doan(d).strip() for d in re.split(r"\n+", bai_viet)) if x)


def call_llm_luan_sau(prompt: str) -> dict:
    """Gọi LLM (chuỗi chung engine/ai/goi_chuoi.py, cuối cùng là Ollama; không bao giờ trả bài mẫu).

    Returns:
        {"narrative": str, "provider": str, "model": str, "tokens_used": int}
    """
    from engine.ai.goi_chuoi import CHUOI, goi_chuoi

    # Hết nhà cung cấp → ProviderError (là RuntimeError), nơi gọi trả 503. Model do sage_model chọn: loại ít nghĩ ẩn, vì
    # loại suy luận ăn sạch token → bài RỖNG (đo prod 2026-06-24).
    r = goi_chuoi([{"role": "user", "content": prompt}], chuoi=[*CHUOI, "ollama"], temperature=0.65, max_tokens=2000)
    return {
        "narrative": r.content.strip(),
        "provider": r.provider,
        "model": r.model,
        "tokens_used": r.total_tokens,
    }


# ============================================================================
# Hexagram Browser API helpers (2026-05-27 — feature: tra cứu trực tiếp 64 quẻ)
# ============================================================================

# Metadata cho 64 quẻ — derived từ _HEXAGRAM_TO_FILE + parse filename
# Format: {slug: {number, name_vi, name_zh, upper, lower, structure_unicode, file}}

_BAT_QUAI_UNICODE = {
    "Càn": "☰", "Khôn": "☷", "Khảm": "☵", "Ly": "☲",
    "Chấn": "☳", "Tốn": "☴", "Cấn": "☶", "Đoài": "☱",
}

_HEXAGRAM_META: list[dict] = [
    # (number, slug, name_vi, name_zh, upper, lower)
    (1, "kien", "Kiền", "乾", "Càn", "Càn"),
    (2, "khon", "Khôn", "坤", "Khôn", "Khôn"),
    (3, "truan", "Truân", "屯", "Khảm", "Chấn"),
    (4, "mong", "Mông", "蒙", "Cấn", "Khảm"),
    (5, "nhu", "Nhu", "需", "Khảm", "Càn"),
    (6, "tung", "Tụng", "訟", "Càn", "Khảm"),
    (7, "su", "Sư", "師", "Khôn", "Khảm"),
    (8, "ty", "Tỵ", "比", "Khảm", "Khôn"),
    (9, "tieu-suc", "Tiểu Súc", "小畜", "Tốn", "Càn"),
    (10, "ly", "Lý", "履", "Càn", "Đoài"),
    (11, "thai", "Thái", "泰", "Khôn", "Càn"),
    (12, "bi", "Bĩ", "否", "Càn", "Khôn"),
    (13, "dong-nhan", "Đồng Nhân", "同人", "Càn", "Ly"),
    (14, "dai-huu", "Đại Hữu", "大有", "Ly", "Càn"),
    (15, "khiem", "Khiêm", "謙", "Khôn", "Cấn"),
    (16, "du", "Dự", "豫", "Chấn", "Khôn"),
    (17, "tuy", "Tùy", "隨", "Đoài", "Chấn"),
    (18, "co", "Cổ", "蠱", "Cấn", "Tốn"),
    (19, "lam", "Lâm", "臨", "Khôn", "Đoài"),
    (20, "quan", "Quán", "觀", "Tốn", "Khôn"),
    (21, "phe-hap", "Phệ Hạp", "噬嗑", "Ly", "Chấn"),
    (22, "bi-son-hoa", "Bí", "賁", "Cấn", "Ly"),
    (23, "bac", "Bác", "剝", "Cấn", "Khôn"),
    (24, "phuc", "Phục", "復", "Khôn", "Chấn"),
    (25, "vo-vong", "Vô Vọng", "無妄", "Càn", "Chấn"),
    (26, "dai-suc", "Đại Súc", "大畜", "Cấn", "Càn"),
    (27, "di", "Di", "頤", "Cấn", "Chấn"),
    (28, "dai-qua", "Đại Quá", "大過", "Đoài", "Tốn"),
    (29, "kham", "Khảm (thuần)", "坎", "Khảm", "Khảm"),
    (30, "ly-hexagram", "Ly (thuần)", "離", "Ly", "Ly"),
    (31, "ham", "Hàm", "咸", "Đoài", "Cấn"),
    (32, "hang", "Hằng", "恆", "Chấn", "Tốn"),
    (33, "don", "Độn", "遯", "Càn", "Cấn"),
    (34, "dai-trang", "Đại Tráng", "大壯", "Chấn", "Càn"),
    (35, "tan", "Tấn", "晉", "Ly", "Khôn"),
    (36, "minh-di", "Minh Di", "明夷", "Khôn", "Ly"),
    (37, "gia-nhan", "Gia Nhân", "家人", "Tốn", "Ly"),
    (38, "khue", "Khuê", "睽", "Ly", "Đoài"),
    (39, "kien-thuy-son", "Kiển", "蹇", "Khảm", "Cấn"),
    (40, "giai", "Giải", "解", "Chấn", "Khảm"),
    (41, "ton", "Tổn", "損", "Cấn", "Đoài"),
    (42, "ich", "Ích", "益", "Tốn", "Chấn"),
    (43, "quai", "Quải", "夬", "Đoài", "Càn"),
    (44, "cau", "Cấu", "姤", "Càn", "Tốn"),
    (45, "tuy-hexagram", "Tụy", "萃", "Đoài", "Khôn"),
    (46, "thang", "Thăng", "升", "Khôn", "Tốn"),
    (47, "khon-hexagram", "Khốn", "困", "Đoài", "Khảm"),
    (48, "tinh", "Tỉnh", "井", "Khảm", "Tốn"),
    (49, "cach", "Cách", "革", "Đoài", "Ly"),
    (50, "dinh", "Đỉnh", "鼎", "Ly", "Tốn"),
    (51, "chan", "Chấn (thuần)", "震", "Chấn", "Chấn"),
    (52, "can-hexagram", "Cấn (thuần)", "艮", "Cấn", "Cấn"),
    (53, "tiem", "Tiệm", "漸", "Tốn", "Cấn"),
    (54, "qui-muoi", "Quy Muội", "歸妹", "Chấn", "Đoài"),
    (55, "phong", "Phong", "豐", "Chấn", "Ly"),
    (56, "lu", "Lữ", "旅", "Ly", "Cấn"),
    (57, "ton-hexagram", "Tốn (thuần)", "巽", "Tốn", "Tốn"),
    (58, "doai", "Đoài (thuần)", "兌", "Đoài", "Đoài"),
    (59, "hoan", "Hoán", "渙", "Tốn", "Khảm"),
    (60, "tiet", "Tiết", "節", "Khảm", "Đoài"),
    (61, "trung-phu", "Trung Phu", "中孚", "Tốn", "Đoài"),
    (62, "tieu-qua", "Tiểu Quá", "小過", "Chấn", "Cấn"),
    (63, "ky-te", "Ký Tế", "既濟", "Khảm", "Ly"),
    (64, "vi-te", "Vị Tế", "未濟", "Ly", "Khảm"),
]


def _parse_yaml_frontmatter(text: str) -> dict:
    """Trích lightweight metadata từ frontmatter — không cần PyYAML.

    Chỉ parse `description:` và `routing_keys: [...]` (đủ cho list view).
    """
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    fm = text[3:end]
    out: dict = {}
    # description: lấy dòng đầu của trường (có thể wrap)
    for line in fm.splitlines():
        s = line.strip()
        if s.startswith("description:"):
            out["description"] = s.split(":", 1)[1].strip()
        elif "routing_keys:" in s:
            # routing_keys: [a, b, c] — extract giữa []
            i = s.find("[")
            j = s.rfind("]")
            if i >= 0 and j > i:
                out["routing_keys"] = [k.strip() for k in s[i + 1:j].split(",") if k.strip()]
    return out


_PUBLIC_DESCRIPTION_OVERRIDES: dict[int, str] = {
    4: 'Quẻ Mông 蒙 — thầy trò khai sáng, giữ tâm thành kính và nguyên tắc "một việc chỉ hỏi một lần".',
    18: 'Quẻ Cổ 蠱 — nát hỏng cần chấn chỉnh. "Tiên giáp tam nhật, hậu giáp tam nhật": xét căn nguyên trước và lường hậu quả sau.',
    36: 'Quẻ Minh Di 明夷 — ánh sáng bị che khuất. Khôn trên Ly dưới là mặt trời lặn vào đất: "lợi gian trinh", giữ chính đạo trong gian khó.',
}

_KEEP_CLASSICAL_HEADING_RE = re.compile(
    r"^(?:Lời\s+(?:Kinh|Tượng|Thoán)|Trình\s+Di|Chu\s+Hy|Tóm\s+cốt|6\s+[Hh]ào|Hào\s+)",
    re.I,
)
_DROP_SECTION_HEADING_RE = re.compile(
    r"(?:^|\b)(?:Cross-ref|Bookflow|YI-CHRONOS|Iron\s+Rule|Mai\s+Hoa\s+Sage\s+SOUL|"
    r"User\s*\+\s*YI-CHRONOS|Engine\s+(?:vs|output|cảnh\s+báo|có\s+quyền|tech\s+debt|lesson|debug))",
    re.I,
)
_INTERNAL_LINE_RE = re.compile(
    r"(?:Bookflow|YI-CHRONOS|Iron\s+Rule|Cross-ref|engine/[a-z0-9_./]+|"
    r"\bEngine\s+(?:lesson|output|external_omen|phe_menh_sau|cảnh\s+báo|vs\s+Engine|tech\s+debt|có\s+quyền|debug|architecture)|"
    r"\bengine\s+(?:interpret\.py|sage|tu_vi|bat_tu|ha_lac|ky_mon|mai_hoa|luc_hao|LLM)\b|"
    r"Anh\s*\+\s*em|Anh\s+chọn|Q3\s+v\d|yi_lexicon|ho_warning|phe_menh_sau|"
    r"external_omen|interpret\.py|safety_check\.py|filler\s+rác|"
    r"\bMaster-Apprentice\b|\bPrivacy\s+paradigm\b|\brefactor\s+paradigm\b|"
    r"\bSoul\s+refactor\b|\bSAGE\b|\brouting_key\b|"
    r"privacy\s+incident|audit\s+privacy|Privacy:\s+thông\s+báo|blame-free\s+postmortem|"
    r"PR\s+approved|ticket\s+linked|hot\s+feature|pre-prod\s+check|double-test|"
    r"layout-aware\s+OCR|retry-loop|fix\s+root\s+cause|LLM\s+output|Trị\s+bug|"
    r"Áp\s+dụng\s+debug|Áp\s+dụng\s+listener|"
    r"Áp\s+dụng\s+modern|newbie\s+engineer|co-founder|\bfounder\b|\bCEO\b|"
    r"bug\s+(?:recurring|nhỏ|fix\s+delay)|open\s+source|family-business|"
    r"series\s+f|crisis\s+comms|vc\s+seed|\bengineer(?:ing)?\b|code\s+review|"
    r"critic\s+agent|security\s+audit|on-call|\bC-level\b|\bSLA\b)",
    re.I,
)


def _clean_public_phrase(text: str) -> str:
    s = str(text or "")
    s = re.sub(r"cho\s+engine\s*\+\s*", "cho ", s, flags=re.I)
    s = re.sub(r"\s*\(engine,\s*advisor\)", " (cố vấn)", s, flags=re.I)
    s = re.sub(r"\s*[-—–]\s*gốc\s+Iron\s+Rule\s*#[0-9/#,\s]+", "", s, flags=re.I)
    s = re.sub(r"\s*\((?:gốc|theo)\s+Iron\s+Rule\s*#[0-9/#,\s]+\)", "", s, flags=re.I)
    s = re.sub(r"\bIron\s+Rule\s*#[0-9/#,\s]+", "nguyên tắc đọc đồng dạng", s, flags=re.I)
    s = re.sub(r"([—–-]\s*(?:Trình Di|Chu Hy))\s+paradigm\b", r"\1", s, flags=re.I)
    s = re.sub(r"\bparadigm\b", "nguyên tắc", s, flags=re.I)
    s = re.sub(r"\brefactor\b", "chỉnh lý", s, flags=re.I)
    s = re.sub(r"\bMaster-Apprentice\b", "đạo thầy trò", s, flags=re.I)
    s = re.sub(r"\bCross-ref\b", "tham chiếu", s, flags=re.I)
    # Làm sạch nhãn "Insight" & thuật ngữ khởi nghiệp tiếng Anh ([373-KD64-01])
    s = re.sub(r"\bInsight\s+CỐT\s+NHẤT\b", "Điểm cốt lõi nhất", s, flags=re.I)
    s = re.sub(r"\bInsight\s+CỐT\b", "Điểm cốt lõi", s, flags=re.I)
    s = re.sub(r"\bInsight\s+CHẤN\s+ĐỘNG\s+NHẤT\b", "Góc nhìn nổi bật nhất", s, flags=re.I)
    s = re.sub(r"\bInsight\s+CHẤN\s+ĐỘNG\b", "Góc nhìn nổi bật", s, flags=re.I)
    s = re.sub(r"\bInsight\s+modern\b", "Góc nhìn hiện đại", s, flags=re.I)
    s = re.sub(r"\bInsight\s+đắt\s+nhất\b", "Điểm sâu sắc nhất", s)
    s = re.sub(r"\bInsight\s+ĐẮT\s+NHẤT\b", "Điểm sâu sắc nhất", s)
    s = re.sub(r"\binsight\s+đắt\s+nhất\b", "điểm sâu sắc nhất", s)
    s = re.sub(r"\bInsight\s+đắt\b", "Điểm sâu sắc", s)
    s = re.sub(r"\bInsight\s+ĐẮT\b", "Điểm sâu sắc", s)
    s = re.sub(r"\binsight\s+đắt\b", "điểm sâu sắc", s)
    s = re.sub(r"\bInsight\s+tâm-pháp\b", "Tâm pháp cốt lõi", s, flags=re.I)
    s = re.sub(r"\bInsight\b", "Góc nhìn cốt lõi", s)
    s = re.sub(r"\binsight\b", "góc nhìn cốt lõi", s)
    s = re.sub(r"\bStartup\s+phải\s+tan\s+founding\s+team\s+không\s+scale\s*(?:→|->)\s*hire\s+enterprise\s*(?:→|->)\s*lớn\s+hơn\b", "Tổ chức non trẻ khi vượt quy mô ban đầu cần tái sắp xếp đội ngũ sáng lập và tuyển người phù hợp để trưởng thành", s, flags=re.I)
    s = re.sub(r"\bfounding\s+team\b", "đội ngũ sáng lập", s, flags=re.I)
    s = re.sub(r"\bhire\s+enterprise\b", "tuyển đội ngũ chuyên nghiệp", s, flags=re.I)
    s = re.sub(r"\bStartup\b", "tổ chức khởi sự", s, flags=re.I)
    s = re.sub(r"\bStock\s+crash\b", "Thị trường lao dốc", s, flags=re.I)
    s = re.sub(r"\bunderlying\s+tốt\b", "nền tảng vững", s, flags=re.I)
    s = re.sub(r"\bunderlying\b", "nền tảng", s, flags=re.I)
    s = re.sub(r"\bnguyên\s+tắc\s+feedback\s+loop\s+cốt\b", "nguyên tắc vòng phản hồi cốt lõi", s, flags=re.I)
    s = re.sub(r"\bfeedback\s+loop\b", "vòng phản hồi", s, flags=re.I)
    s = re.sub(r"\bproject\s+AI-led\b", "công việc ứng dụng công nghệ", s, flags=re.I)
    s = re.sub(r"\bproject\s+dài\s+hơi\b", "công việc dài hơi", s, flags=re.I)
    s = re.sub(r"\bproject\b", "công việc", s, flags=re.I)
    s = re.sub(r"\(mentor,\s*leader,\s*organizer\)", "(người dẫn dắt, lãnh đạo, tổ chức)", s, flags=re.I)
    s = re.sub(r"\bmentor\b", "người dẫn dắt", s, flags=re.I)
    s = re.sub(r"\bleader\b", "người lãnh đạo", s, flags=re.I)
    s = re.sub(r"\borganizer\b", "người tổ chức", s, flags=re.I)
    s = re.sub(r"\bNewbie\b", "Người mới", s)
    s = re.sub(r"\bnewbie\b", "người mới", s)
    s = re.sub(r"\bngươi\s+tin\b", "người đáng tin", s)
    s = re.sub(r"\bsponsor\b", "người bảo trợ", s, flags=re.I)
    s = re.sub(r"\bkhông\s+bán\s+panic\b", "không bán tháo vì hoảng loạn", s, flags=re.I)
    s = re.sub(r"\bpanic\b", "hoảng loạn", s, flags=re.I)
    s = re.sub(r"\bclique,\s*faction\b", "phe nhóm, bè phái", s, flags=re.I)
    s = re.sub(r"\bclique\b", "phe nhóm", s, flags=re.I)
    s = re.sub(r"\bfaction\b", "bè phái", s, flags=re.I)
    s = re.sub(r"\bintern\b", "thực tập sinh", s, flags=re.I)
    s = re.sub(r"\bguest\b", "khách vãng lai", s, flags=re.I)
    s = re.sub(r"\bđược\s+hire\s+lớn\b", "được mời hợp tác dài hạn", s, flags=re.I)
    s = re.sub(r"\bhire\b", "tuyển dụng", s, flags=re.I)
    s = re.sub(r"\bCommunication\b", "Giao tiếp", s)
    s = re.sub(r"\bcommunication\b", "giao tiếp", s)
    s = re.sub(r"\bLoyal\b", "Trung thành", s)
    s = re.sub(r"\bloyal\b", "trung thành", s)
    s = re.sub(r"\bSCOPE\b", "phạm vi vừa sức", s)
    s = re.sub(r"\bscope\b", "phạm vi", s)
    s = re.sub(r"\bFreelancer\b", "Người làm tự do", s)
    s = re.sub(r"\bfreelancer\b", "người làm tự do", s)
    s = re.sub(r"\bdemo\b", "bản thử", s, flags=re.I)
    s = re.sub(r"\brepetition\b", "lặp lại đều đặn", s, flags=re.I)
    s = re.sub(r"\bscale\b", "mở rộng quy mô", s, flags=re.I)
    s = re.sub(r"\bIPO\b", "niêm yết đại chúng", s, flags=re.I)
    s = re.sub(r" {2,}", " ", s)
    return s.strip()


def _clean_public_description(number: int, desc: str) -> str:
    if number in _PUBLIC_DESCRIPTION_OVERRIDES:
        return _PUBLIC_DESCRIPTION_OVERRIDES[number]
    cleaned = _clean_public_phrase(desc)
    if _INTERNAL_LINE_RE.search(cleaned):
        # Cắt bỏ vế chứa ghi chú nội bộ
        parts = [p.strip() for p in re.split(r"[.;]", cleaned) if p.strip() and not _INTERNAL_LINE_RE.search(p)]
        cleaned = ". ".join(parts)
    return cleaned


def _clean_public_table_row(line: str) -> str:
    if not _INTERNAL_LINE_RE.search(line):
        return _clean_public_phrase(line)
    # Tách theo ô bảng; trong từng ô bỏ câu/mảnh chứa ghi chú nội bộ để giữ trọn cột Hào & Lời Kinh
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return ""
    cells = stripped[1:-1].split("|")
    clean_cells: list[str] = []
    for idx, cell in enumerate(cells):
        c = cell.strip()
        if idx == 0:
            clean_cells.append(_clean_public_phrase(c))
            continue
        if not _INTERNAL_LINE_RE.search(c):
            clean_cells.append(_clean_public_phrase(c))
            continue
        # Chỉ giữ phần câu sạch trong ô ghi chú/tâm pháp
        sents = [p.strip() for p in re.split(r"(?:<br\s*/?>|\s+·\s+|\s+—\s+|\.\s+)", c) if p.strip()]
        kept = [_clean_public_phrase(p) for p in sents if not _INTERNAL_LINE_RE.search(p)]
        clean_cells.append(" · ".join(kept) if kept else "—")
    return "| " + " | ".join(clean_cells) + " |"


def _clean_public_hexagram_markdown(body: str) -> str:
    """Lọc sạch ghi chú nội bộ/dev khỏi bài đọc 64 quẻ trước khi trả ra giao diện người đọc."""
    out: list[str] = []
    skip_level = 0
    for raw_line in body.splitlines():
        m_hdr = re.match(r"^(#{1,6})\s+(.*)$", raw_line)
        if m_hdr:
            lvl = len(m_hdr.group(1))
            title = m_hdr.group(2).strip()
            if skip_level and lvl <= skip_level:
                skip_level = 0
            if skip_level:
                continue
            if _DROP_SECTION_HEADING_RE.search(title) and not _KEEP_CLASSICAL_HEADING_RE.search(title):
                skip_level = lvl
                continue
            clean_title = _clean_public_phrase(title)
            clean_title = re.sub(r"\s*[-—–]\s*nguyên tắc\s+.*$", "", clean_title, flags=re.I).strip()
            out.append(f"{m_hdr.group(1)} {clean_title or title}")
            continue

        if skip_level:
            continue

        s = raw_line.strip()
        if s.startswith("|") and s.endswith("|"):
            cleaned_row = _clean_public_table_row(raw_line)
            if cleaned_row:
                out.append(cleaned_row)
            continue

        if _INTERNAL_LINE_RE.search(raw_line):
            # Giữ câu sạch cùng dòng nếu là câu bình có dính chú thích ngắn cuối dòng
            raw_s = raw_line.strip()
            if re.match(r"^(?:→|->|[-*]\s*→?)\s*\*\*Áp\s+dụng\b", raw_s, flags=re.I) or re.match(r"^[-*]\s+(?:Engineer|Founder|CEO|Co-founder|Bug\s+|Engineering)", raw_s, flags=re.I):
                continue
            if re.search(r"[-—–]\s*như\s+privacy\s+incident.*$", raw_s, flags=re.I):
                cleaned_s = re.sub(r"\s*[-—–]\s*như\s+privacy\s+incident[^.]*\.?", ".", raw_s, flags=re.I)
                parts_c = [p.strip() for p in re.split(r"(?<=[.!?])\s+", cleaned_s) if p.strip()]
                kept_c = [_clean_public_phrase(p) for p in parts_c if not _INTERNAL_LINE_RE.search(p)]
                if kept_c:
                    prefix = raw_line[: len(raw_line) - len(raw_line.lstrip())]
                    out.append(prefix + " ".join(kept_c))
                continue
            parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", raw_s) if p.strip()]
            kept = [_clean_public_phrase(p) for p in parts if not _INTERNAL_LINE_RE.search(p)]
            if kept and not raw_line.lstrip().startswith(("- **Gốc", "* **Gốc", "> **")):
                prefix = raw_line[: len(raw_line) - len(raw_line.lstrip())]
                out.append(prefix + " ".join(kept))
            continue

        out.append(_clean_public_phrase(raw_line) if raw_line.strip() else "")

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


_SLUG_FILE_OVERRIDES: dict[str, str] = {
    "bi-son-hoa": "quẻ/22-bi.md",
    "kien-thuy-son": "quẻ/39-kien.md",
}


def _hexagram_slug_to_filename(slug: str, number: int) -> str:
    """Map (number, slug) → filename trong quẻ/. Format: NN-slug.md (zero-padded)."""
    return _SLUG_FILE_OVERRIDES.get(slug, f"quẻ/{number:02d}-{slug}.md")


def list_hexagrams() -> list[dict]:
    """Liệt kê 64 quẻ với metadata cơ bản + description từ frontmatter.

    Returns:
        List 64 dict, mỗi dict có: number, slug, name_vi, name_zh, upper, lower,
        structure_unicode, file, description (parsed).
    """
    out: list[dict] = []
    for number, slug, name_vi, name_zh, upper, lower in _HEXAGRAM_META:
        filename = _hexagram_slug_to_filename(slug, number)
        # Parse description từ frontmatter
        f = _SKILLS_ROOT / filename
        description = ""
        if f.exists():
            try:
                text = f.read_text(encoding="utf-8")
                fm = _parse_yaml_frontmatter(text)
                description = _clean_public_description(number, fm.get("description", ""))
            except Exception:
                pass
        out.append({
            "number": number,
            "slug": slug,
            "name_vi": name_vi,
            "name_zh": name_zh,
            "upper": upper,
            "lower": lower,
            "structure_unicode": _BAT_QUAI_UNICODE.get(upper, "") + _BAT_QUAI_UNICODE.get(lower, ""),
            "file": filename,
            "description": description,
            "has_deep": filename in _DEEP_QUE_FILES,
        })
    return out


def extract_loi_kinh_and_hao_brief(upper: str, lower: str, hao_num: int) -> dict:
    """Trích 'Lời Kinh' + dòng hào động + 1-2 insight cốt cho 1 quẻ.

    Output dùng cho UI LuuVanDashboard hiển thị tóm tắt mỗi vòng quẻ.

    Args:
        upper: bát quái thượng (vd "Cấn")
        lower: bát quái hạ (vd "Khôn")
        hao_num: hào động 1-6

    Returns:
        {
            "number": 23, "name_vi": "Bác", "name_zh": "剝",
            "loi_kinh": "Bác bất lợi hữu du vãng.",
            "loi_kinh_dich": "Bác không lợi có thừa đi.",
            "hao_brief": "**Lục Nhị**: Bác sàng dĩ biện, miệt trinh, hung — đẽo bằng bễ...",
            "insight_cot": "Bác xuất hiện do gốc dưới mỏng. Cứu Bác = dày cho gốc.",
            "tom_cot": "Bác = đẽo gọt rụng. 5 Âm gọt 1 Dương cuối...",
        }
    """
    file_rel = _HEXAGRAM_TO_FILE.get((upper, lower))
    if not file_rel:
        return {
            "number": 0, "name_vi": f"{upper}/{lower}", "name_zh": "?",
            "loi_kinh": "", "loi_kinh_dich": "",
            "hao_brief": "", "insight_cot": "",
            "tom_cot": "Quẻ chưa có trong corpus.",
        }
    # Find number from filename: "quẻ/23-bac.md" → 23
    import re as _re
    m = _re.match(r"quẻ/(\d+)-", file_rel)
    if not m:
        return {"number": 0, "name_vi": f"{upper}/{lower}", "name_zh": "?",
                "loi_kinh": "", "loi_kinh_dich": "", "hao_brief": "",
                "insight_cot": "", "tom_cot": ""}
    number = int(m.group(1))
    detail = get_hexagram(str(number))
    if not detail:
        return {"number": number, "name_vi": f"{upper}/{lower}", "name_zh": "?",
                "loi_kinh": "", "loi_kinh_dich": "", "hao_brief": "",
                "insight_cot": "", "tom_cot": ""}

    body = detail["body_markdown"]

    # 1) Tóm cốt = section "## Tóm cốt" (first paragraph)
    tom_cot = ""
    m1 = re.search(r"##\s+Tóm cốt\s*\n+(.+?)(?=\n##\s|\n>\s|\Z)", body, re.S)
    if m1:
        tom_cot = m1.group(1).strip()[:400]

    # 2) Lời quẻ và lời hào động: lấy ở bảng đủ 64 quẻ, 384 hào (core/loi_kinh.py), không dò trong bài ghi chép
    from core.loi_kinh import TEN_HAO, bang
    kinh = bang()[number]
    loi_kinh, loi_kinh_dich = kinh["que"]["han"], kinh["que"]["nay"]
    hao_brief = f"**{TEN_HAO[hao_num].capitalize()}**: {kinh['hao'][hao_num]['nay']} ({kinh['hao'][hao_num]['han']})" if hao_num in TEN_HAO else ""

    # 4) Insight cốt — section bắt đầu "## Insight CỐT" / "## Điểm cốt lõi" hoặc "→ **Điểm cốt lõi..."
    insight_cot = ""
    m5 = re.search(r"##\s+(?:Insight\s+(?:CỐT|cốt)|Điểm\s+cốt\s+lõi)[^\n]*\n(.+?)(?=\n##\s|\Z)", body, re.S)
    if m5:
        insight_cot = m5.group(1).strip()[:400]
    else:
        # Fallback: tìm dòng "→ **Insight cốt**" hoặc "→ **Điểm cốt lõi**" trong body
        m5b = re.search(r"→\s+\*\*(?:Insight\s+[Cc]ốt|Điểm\s+cốt\s+lõi)[^*]*\*\*[:\s]*(.+?)(?=\n\n|\n→|\Z)", body, re.S)
        if m5b:
            insight_cot = m5b.group(1).strip()[:400]

    return {
        "number": number,
        "name_vi": detail.get("name_vi", "?"),
        "name_zh": detail.get("name_zh", "?"),
        "loi_kinh": loi_kinh,
        "loi_kinh_dich": loi_kinh_dich,
        "hao_brief": hao_brief,
        "insight_cot": insight_cot,
        "tom_cot": tom_cot,
    }


_BOLD_MD_RE = re.compile(r"\*\*([^*]{1,200})\*\*")
_ITALIC_STAR_MD_RE = re.compile(r"(?<!\*)\*([^*\n]{1,200})\*(?!\*)")


def _strip_markdown_stars(text: str) -> str:
    """Xóa dấu Markdown **...** và *...* cho dữ liệu API công khai, giữ nguyên nội dung chữ (tuyến tính, 0 ReDoS)."""
    s = str(text or "")
    s = _BOLD_MD_RE.sub(r"\1", s)
    s = _ITALIC_STAR_MD_RE.sub(r"\1", s)
    return s


def extract_hao_cards() -> list[dict]:
    """Extract 384 cards (64 quẻ × 6 hào) cho spaced repetition learning.

    Mỗi card = 1 hào với:
    - front: tên hào (Sơ Cửu / Lục Nhị / ...) + tên quẻ
    - back: nội dung hào (Lời + tâm pháp) parse từ table "## 6 hào"

    Returns:
        list of {card_id, hexagram_num, hexagram_name, hao_num, hao_name, front, back, lookup_key}
    """
    items = list_hexagrams()
    cards: list[dict] = []
    card_id = 0

    for h in items:
        detail = get_hexagram(str(h["number"]))
        if not detail:
            continue
        body = detail.get("body_markdown", "")
        # Find "## 6 hào" table (case-insensitive — vài file viết "6 Hào")
        m = re.search(r"##\s+6\s+hào[^\n]*\n(.*?)(?=\n##\s|\Z)", body, re.S | re.IGNORECASE)

        # Fallback: parse "## Hào XXX" sections individually (file cũ format Kiền/Khôn/Thái)
        if not m:
            hao_section_matches = list(re.finditer(
                r"##\s+(?:Hào\s+)?(Sơ Cửu|Sơ Lục|Cửu Nhị|Lục Nhị|Cửu Tam|Lục Tam|Cửu Tứ|Lục Tứ|Cửu Ngũ|Lục Ngũ|Thượng Cửu|Thượng Lục)[^\n]*\n(.*?)(?=\n##\s|\Z)",
                body, re.S
            ))
            if hao_section_matches:
                hao_order = ["Sơ Cửu", "Sơ Lục", "Cửu Nhị", "Lục Nhị", "Cửu Tam", "Lục Tam",
                             "Cửu Tứ", "Lục Tứ", "Cửu Ngũ", "Lục Ngũ", "Thượng Cửu", "Thượng Lục"]
                for sec_m in hao_section_matches:
                    hao_name_raw = sec_m.group(1).strip()
                    hao_content = sec_m.group(2).strip()
                    # Determine hao_num
                    name_to_num = {
                        "Sơ Cửu": 1, "Sơ Lục": 1, "Cửu Nhị": 2, "Lục Nhị": 2,
                        "Cửu Tam": 3, "Lục Tam": 3, "Cửu Tứ": 4, "Lục Tứ": 4,
                        "Cửu Ngũ": 5, "Lục Ngũ": 5, "Thượng Cửu": 6, "Thượng Lục": 6,
                    }
                    hao_num = name_to_num.get(hao_name_raw, 0)
                    if hao_num == 0:
                        continue
                    card_id += 1
                    cards.append({
                        "card_id": card_id,
                        "hexagram_num": h["number"],
                        "hexagram_name": h["name_vi"],
                        "hexagram_zh": h["name_zh"],
                        "hexagram_structure": h["structure_unicode"],
                        "hao_num": hao_num,
                        "hao_name": hao_name_raw,
                        "front": _strip_markdown_stars(f"Quẻ {h['number']} {h['name_vi']} · {hao_name_raw}"),
                        "back": _strip_markdown_stars(hao_content)[:1000],  # cap
                        "lookup_key": f"{h['number']}.{hao_num}",
                    })
            continue
        section = m.group(1)
        # Parse table rows. Format: | Hào | ... | ... |
        rows = []
        in_table = False
        for ln in section.split("\n"):
            ls = ln.strip()
            if ls.startswith("|"):
                if not in_table:
                    in_table = True
                    continue  # skip header
                if re.match(r"^\|\s*[-:]+", ls):
                    continue  # skip separator
                cells = [c.strip() for c in ls.strip("|").split("|")]
                rows.append(cells)
            elif in_table and ls == "":
                break

        # Map row → hào
        hao_order = ["Sơ", "Cửu Nhị", "Cửu Tam", "Cửu Tứ", "Cửu Ngũ", "Thượng"]
        hao_order_alt = ["Sơ", "Lục Nhị", "Lục Tam", "Lục Tứ", "Lục Ngũ", "Thượng"]
        for row in rows[:6]:  # cap 6
            if len(row) < 2:
                continue
            hao_name = _strip_markdown_stars(row[0]).replace("**", "").strip()
            # Determine hao number (1-6)
            hao_num = 0
            for i, name in enumerate(hao_order, 1):
                if name in hao_name:
                    hao_num = i
                    break
            if hao_num == 0:
                for i, name in enumerate(hao_order_alt, 1):
                    if name in hao_name:
                        hao_num = i
                        break
            if hao_num == 0:
                continue

            # Build front/back
            front = _strip_markdown_stars(f"Quẻ {h['number']} {h['name_vi']} · {hao_name}")
            # Back: tất cả cells còn lại (Lời + tâm pháp)
            back_parts = []
            for cell in row[1:]:
                cell_clean = _strip_markdown_stars(cell).replace("**", "").strip()
                if cell_clean:
                    back_parts.append(cell_clean)
            back = "\n\n".join(back_parts)

            card_id += 1
            cards.append({
                "card_id": card_id,
                "hexagram_num": h["number"],
                "hexagram_name": h["name_vi"],
                "hexagram_zh": h["name_zh"],
                "hexagram_structure": h["structure_unicode"],
                "hao_num": hao_num,
                "hao_name": hao_name,
                "front": front,
                "back": back,
                "lookup_key": f"{h['number']}.{hao_num}",  # vd "1.2" = Kiền Cửu Nhị
            })

    return cards


def build_hexagram_graph() -> dict:
    """Build cross-reference graph cho 64 quẻ.

    Edges:
    1. **Sequential** — 1→2, 2→3, ..., 63→64 (chu kỳ Kinh Dịch)
    2. **Đối ngẫu/Cặp** — quẻ đảo theo Tự quái:
       - Cặp Thái-Bĩ (11-12), Lâm-Quán (19-20), Bác-Phục (23-24), v.v.
    3. **Cùng quẻ thuần** — 8 quẻ thuần: Càn-Khôn, Khảm-Ly, Chấn-Cấn, Tốn-Đoài
    4. **Cross-ref từ frontmatter** — refs khai báo trong từng quẻ (vd Bác→Phục)

    Returns:
        {"nodes": [...], "edges": [...]}
        node = {id, number, name_vi, name_zh, upper, lower, group}
        edge = {source, target, type, label}
    """
    items = list_hexagrams()
    nodes = []
    edges = []

    # === Nodes ===
    # Group by thượng kinh (1-30) vs hạ kinh (31-64)
    for h in items:
        group = "thuong-kinh" if h["number"] <= 30 else "ha-kinh"
        # Special groups: thuần (Càn/Khôn/Khảm/Ly/Chấn/Cấn/Tốn/Đoài)
        if h["upper"] == h["lower"]:
            group = "thuan"
        nodes.append({
            "id": h["number"],
            "number": h["number"],
            "name_vi": h["name_vi"],
            "name_zh": h["name_zh"],
            "upper": h["upper"],
            "lower": h["lower"],
            "structure_unicode": h["structure_unicode"],
            "group": group,
        })

    # === Edges ===
    # 1. Sequential (64 → 1 cycle)
    for i in range(1, 65):
        nxt = (i % 64) + 1
        edges.append({"source": i, "target": nxt, "type": "sequential", "label": "tiếp"})

    # 2. Cặp Tự quái — quẻ chẵn-lẻ tiếp nhau là cặp đối ngẫu (1-2, 3-4, ..., 63-64)
    # Đa số là đối ngẫu nghĩa (Tống-Sư, Thái-Bĩ, Khiêm-Dự, ...)
    pair_labels = {
        (1, 2): "trời-đất",
        (3, 4): "khó-mở",
        (5, 6): "chờ-tranh",
        (7, 8): "đánh-gần",
        (9, 10): "chứa-bước",
        (11, 12): "thái-bĩ (giao-cách)",
        (13, 14): "đồng-hữu",
        (15, 16): "khiêm-dự",
        (17, 18): "tùy-cổ",
        (19, 20): "lâm-quán",
        (21, 22): "phệ-bí",
        (23, 24): "bác-phục",
        (25, 26): "vọng-súc",
        (27, 28): "di-đại quá",
        (29, 30): "khảm-ly (thuần)",
        (31, 32): "hàm-hằng (vợ chồng)",
        (33, 34): "độn-tráng",
        (35, 36): "tấn-minh di",
        (37, 38): "gia-khuê",
        (39, 40): "kiển-giải",
        (41, 42): "tổn-ích",
        (43, 44): "quải-cấu",
        (45, 46): "tụy-thăng",
        (47, 48): "khốn-tỉnh",
        (49, 50): "cách-đỉnh",
        (51, 52): "chấn-cấn",
        (53, 54): "tiệm-quy muội",
        (55, 56): "phong-lữ",
        (57, 58): "tốn-đoài",
        (59, 60): "hoán-tiết",
        (61, 62): "trung phu-tiểu quá",
        (63, 64): "ký tế-vị tế",
    }
    for (a, b), lbl in pair_labels.items():
        edges.append({"source": a, "target": b, "type": "pair", "label": lbl})

    # 3. Quẻ thuần — 8 quẻ thuần liên kết với nhau (1, 2, 29, 30, 51, 52, 57, 58)
    thuan_ids = [1, 2, 29, 30, 51, 52, 57, 58]
    for a in thuan_ids:
        for b in thuan_ids:
            if a < b:
                edges.append({"source": a, "target": b, "type": "thuan", "label": "thuần"})

    # 4. Cross-ref từ frontmatter (dùng bản raw nội bộ để giữ trọn cạnh đồ thị)
    for h in items:
        detail = _get_hexagram_raw(str(h["number"]))
        if not detail:
            continue
        body = detail.get("body_markdown", "")
        # Tìm mentions của quẻ khác trong cross-ref section
        # Pattern: 'quẻ NN' or '(quẻ NN ...)' or '[NN-name]'
        crossref_section = ""
        m = re.search(r"##\s+Cross-ref[^\n]*\n(.*?)(?=\n##\s|\Z)", body, re.S)
        if m:
            crossref_section = m.group(1)
        ref_numbers = set()
        for m2 in re.finditer(r"\(quẻ\s+(\d+)\)|\[(\d+)-", crossref_section):
            n = m2.group(1) or m2.group(2)
            if n:
                ref_numbers.add(int(n))
        for ref in ref_numbers:
            if ref != h["number"] and 1 <= ref <= 64:
                # Check duplicate with sequential/pair edges
                edge_key = (min(h["number"], ref), max(h["number"], ref))
                already = any(
                    (e["source"], e["target"]) in [edge_key, (edge_key[1], edge_key[0])]
                    and e["type"] in ("sequential", "pair")
                    for e in edges
                )
                if not already:
                    edges.append({
                        "source": h["number"], "target": ref,
                        "type": "crossref", "label": "cross-ref",
                    })

    return {"nodes": nodes, "edges": edges}


def get_daily_hexagram(date_iso: str) -> dict:
    """1 quẻ/ngày — deterministic hash từ YYYY-MM-DD → 1 trong 64.

    Paradigm: KHÔNG random thật — cùng ngày = cùng quẻ (cho user check lại).

    Args:
        date_iso: 'YYYY-MM-DD'

    Returns:
        Full hexagram data (như get_hexagram) + extra:
        - daily_date: ngày input
        - daily_seed: hash debug
        - daily_excerpt: 1-2 paragraph cốt cho morning brief
    """
    # Hash đơn giản: sum (year*10000 + month*100 + day) → mod 64
    try:
        y, m, d = date_iso.split("-")
        seed = int(y) * 10000 + int(m) * 100 + int(d)
    except Exception:
        # Fallback
        import hashlib
        seed = int(hashlib.md5(date_iso.encode()).hexdigest()[:8], 16)
    # Deterministic shuffle so consecutive days don't follow 1→2→3 pattern.
    # Multiply by large prime (61) + offset → spread across 64.
    hex_num = ((seed * 61 + 7) % 64) + 1
    detail = get_hexagram(str(hex_num))
    if detail is None:
        # Should not happen — fallback to Kiền
        detail = get_hexagram("1")
    # Extract excerpt: first paragraph of "Tóm cốt" + "Insight CỐT" if found
    body = detail.get("body_markdown", "")
    excerpt = _extract_daily_excerpt(body)
    detail["daily_date"] = date_iso
    detail["daily_seed"] = seed
    detail["daily_excerpt"] = excerpt
    return detail


def _extract_daily_excerpt(body: str, max_chars: int = 800) -> str:
    """Trích 1-2 đoạn cốt từ body cho morning brief.

    Strategy:
    - Tìm section '## Tóm cốt' → giữ đoạn đầu
    - Tìm 1 blockquote đầu tiên (Lời Kinh nguyên văn)
    - Cap max_chars
    """
    lines = body.split("\n")
    out = []
    in_tom_cot = False
    found_first_quote = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("## Tóm cốt"):
            in_tom_cot = True
            continue
        if in_tom_cot:
            if s.startswith("##"):
                # Next section reached — stop
                in_tom_cot = False
                continue
            if s:
                out.append(ln)
            if len("\n".join(out)) > 400:
                in_tom_cot = False
        # First blockquote outside tom-cot (Lời Kinh)
        if not in_tom_cot and not found_first_quote and s.startswith("> ") and not s.startswith("> _"):
            found_first_quote = True
            out.append("")
            out.append(ln)
            # Also grab next 1-2 lines if they're continuation
        if found_first_quote and len("\n".join(out)) > 700:
            break

    text = _strip_markdown_stars("\n".join(out).strip())
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
    return text


def _get_hexagram_raw(slug_or_number: str) -> Optional[dict]:
    """Đọc nguyên bản markdown 1 quẻ (nội bộ — chỉ dùng cho đồ thị cross-ref)."""
    target_meta = None
    # Try parse số trước
    try:
        num = int(slug_or_number)
        for meta in _HEXAGRAM_META:
            if meta[0] == num:
                target_meta = meta
                break
    except ValueError:
        pass
    # Fallback: match by slug
    if target_meta is None:
        for meta in _HEXAGRAM_META:
            if meta[1] == slug_or_number:
                target_meta = meta
                break
    if target_meta is None:
        return None

    number, slug, name_vi, name_zh, upper, lower = target_meta
    filename = _hexagram_slug_to_filename(slug, number)
    f = _SKILLS_ROOT / filename
    if not f.exists():
        return None
    try:
        text = f.read_text(encoding="utf-8")
    except Exception:
        return None
    fm = _parse_yaml_frontmatter(text)
    body = _strip_yaml_frontmatter(text)
    return {
        "number": number,
        "slug": slug,
        "name_vi": name_vi,
        "name_zh": name_zh,
        "upper": upper,
        "lower": lower,
        "structure_unicode": _BAT_QUAI_UNICODE.get(upper, "") + _BAT_QUAI_UNICODE.get(lower, ""),
        "file": filename,
        "description": fm.get("description", ""),
        "routing_keys": fm.get("routing_keys", []),
        "body_markdown": body,
        "has_deep": filename in _DEEP_QUE_FILES,
    }


def get_hexagram(slug_or_number: str) -> Optional[dict]:
    """Đọc 1 quẻ theo slug (vd: 'kien', 'thai') hoặc số (vd: '1', '63') — đã lọc sạch ghi chú nội bộ cho người đọc."""
    raw = _get_hexagram_raw(slug_or_number)
    if raw is None:
        return None
    return {
        **raw,
        "description": _clean_public_description(raw["number"], raw["description"]),
        "routing_keys": [],
        "body_markdown": _clean_public_hexagram_markdown(raw["body_markdown"]),
    }
