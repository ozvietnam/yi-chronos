"""Tầng narrative Ngũ Uẩn — trường phái Tử Vi Bôn Ba (hiện đại VN).

Khung phân tích: mỗi chính tinh / cung soi qua 5 lớp Ngũ Uẩn (Phật học):
  Sắc  — biểu hiện ra bên ngoài (thân, thần thái, tác phong)
  Thọ  — cảm xúc, vui buồn sướng khổ đặc trưng
  Tưởng — lăng kính diễn giải, câu hỏi vô thức thường trực
  Hành — kiểu phản ứng, thói quen hành động
  Thức — niềm tin gốc sâu nhất + nỗi sợ gốc

Nguồn dữ liệu: ``data/yi_wiki/tuvibonba_ngu_uan.json`` (build bởi
``scripts/tuvibonba_import.py`` từ corpus 98 video Tử Vi Bôn Ba).

Đạo đức luận giải (nguyên tắc đọc đồng dạng, Tử Vi Bôn Ba):
  - Lá số là BẢN ĐỒ, không phải bản án. Sao không tốt không xấu —
    miếu/hãm chỉ là ĐỘ KHÓ của bài học.
  - Luận đoán nào khiến người đọc sợ hãi và tê liệt hành động là luận
    đoán SAI, dù đúng sách đến đâu.
  - Chỉ nói điều người đọc có thể can thiệp được.
"""
from __future__ import annotations

import json
import re
import secrets
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
# Volume mount /opt/yi-chronos/data shadows data/ trong Docker — embedded first
_CANDIDATES = [
    ROOT / "embedded_data/yi_wiki/tuvibonba_ngu_uan.json",
    ROOT / "data/yi_wiki/tuvibonba_ngu_uan.json",
]

SCHOOL_LABEL = "Tử Vi Bôn Ba — quán chiếu Ngũ Uẩn"

UAN_KEYS = ["sac", "tho", "tuong", "hanh", "thuc"]
UAN_LABELS = {
    "sac": "Sắc — biểu hiện ra ngoài",
    "tho": "Thọ — cảm xúc",
    "tuong": "Tưởng — cách nhìn cuộc đời",
    "hanh": "Hành — phản ứng & thói quen",
    "thuc": "Thức — niềm tin sâu nhất",
}

# Lời nhắc paradigm gắn cuối mỗi khối luận giải (xoay vòng theo cung để đỡ lặp).
PARADIGM_REMINDERS = [
    "Lá số mô tả xu hướng vận hành, không phán kết cục — kết quả nằm ở những lựa chọn lặp lại hàng ngày.",
    "Sao không tốt không xấu: mỗi sao là một dạng lực sống — dùng đúng thành năng lực, dùng sai thành phá hoại.",
    "Miếu hay hãm chỉ là độ khó của bài học; trạng thái nào cũng có người vượt qua được bài của mình.",
    "Vận hạn không tạo ra biến cố — nó làm lộ điểm yếu tồn tại sẵn trong cách sống, để mình kịp điều chỉnh.",
    "Biết cấu trúc thì mới tạo ra tương lai; bản đồ chỉ có ích khi chính mình cầm lái.",
]


def _strip_accents(s: str) -> str:
    nfkd = unicodedata.normalize("NFD", s)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _canon(s: str) -> str:
    """'Thiên Cơ' → 'thien_co' — khóa tra cứu không dấu."""
    return _strip_accents(s).lower().strip().replace(" ", "_").replace("-", "_")


_INVISIBLE_RE = re.compile(r"[\u034f\u180e\u200b-\u200f\u202a-\u202e\u2060\ufeff\ufe0f\u00ad]+")
_UNICODE_SPACE_RE = re.compile(r"[\u00a0\u2000-\u200a\u202f\u3000]+")
_SEP = r"[\s*_]{0,6}"
_TU_TU_CON_NUOI_RE = re.compile(
    r"tự\s+tử\s*\(\s*(?:嗣子\s*\)\s*(?:=|:)\s*con\s+nuôi|嗣子\s*(?:=|:)\s*con\s+nuôi\s*\)|con\s+nuôi\s*\))|làm\s+tự\s+tử\s+kế\s+nghiệp",
    re.IGNORECASE,
)

_SAFETY_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    # An toàn tâm lý P0: chặn phát ngôn tự sát / tự vẫn / tự hại / tự hủy / tự ải / trầm hà / trầm sông / tự tử
    # trên mọi cổng công khai (bảo toàn thuật ngữ 'Tự tử (嗣子) = con nuôi' qua nonce duy nhất trước khi lọc).
    (re.compile(r"có thể bị tự vẫn\s*\(cảnh báo Q3 p0186\)", re.I),
     "sách cổ cảnh báo rủi ro áp lực tâm lý nặng (cần quan tâm, tìm hỗ trợ chuyên môn khi cần; dẫn nguồn Q3 p0186)"),
    (re.compile(r"\bkiếm cứu hay đao tự sát\b", re.I),
     "công cụ bảo vệ hay gây tổn hại"),
    (re.compile(r"\bgươm giữ nhà hay dao tự hại\b", re.I),
     "vật giữ nhà hay gây tổn hại"),
    (re.compile(r"chủ về nhảy sông tự tử\.?\s*\.\.\.\s*Liêm Phá Hỏa Tinh hãm địa vô cát tới cứu gia kị tự sát thân vong\.?", re.I),
     "sách cổ cảnh báo giai đoạn áp lực tâm lý rất mạnh khi thiếu cát tinh hỗ trợ; cần giữ an toàn tinh thần và tìm chia sẻ chuyên môn khi cần."),
    (re.compile(r"\bchủ về nhảy sông tự tử\b", re.I),
     "sách cổ cảnh báo áp lực tâm lý rất nặng (cần giữ an toàn tinh thần)"),
    (re.compile(rf"\bnhảy{_SEP}sông{_SEP}tự{_SEP}tử\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btự{_SEP}sát{_SEP}thân{_SEP}vong\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(r"\bngầm có ý định tự sát\b", re.I), "dễ rơi vào áp lực tâm lý nặng"),
    (re.compile(r"\bý định tự sát\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(r"\bcó thể chủ tự vẫn\s*/\s*đầu sông\b", re.I),
     "có thể ghi nhận áp lực tâm lý nặng theo cách diễn đạt cổ điển"),
    (re.compile(r"\bphòng\s+ải\s+tử\s+đầu\s+sông\b", re.I),
     "lưu ý giữ an toàn tinh thần và thể chất"),
    (re.compile(r"\bcó thể tự vẫn\b", re.I), "dễ gặp áp lực tâm lý nặng"),
    (re.compile(r"\btích đến mức tự hủy\b", re.I), "dồn nén đến mức kiệt sức tinh thần"),
    (re.compile(r"\bđám cháy tự hủy\b", re.I), "ngọn lửa gây hao tổn"),
    (re.compile(r"\bgieo mình xuống sông\b", re.I), "trải qua biến cố nặng theo điển cổ"),
    (re.compile(rf"\bgieo{_SEP}mình\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\bđầu{_SEP}sông\s+(?:tự{_SEP}tử|tự{_SEP}vẫn|quyên{_SEP}sinh)\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(r"\bchủ\s+['\"]?đầu\s*sông['\"]?", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btrầm{_SEP}sông\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btrầm{_SEP}hà\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btrầm{_SEP}mình\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btự{_SEP}ải\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\bchán{_SEP}sống\b", re.I), "suy giảm động lực sống (cần chia sẻ kịp thời)"),
    (re.compile(r"\bsau cùng thắt cổ\b", re.I), "sách cổ cảnh báo áp lực tâm lý rất nặng (cần giữ an toàn tinh thần)"),
    (re.compile(rf"\bthắt{_SEP}cổ\b(?!\s+chai\b)", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btreo{_SEP}cổ\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\buống{_SEP}thuốc{_SEP}độc\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\bnhảy{_SEP}sông\b", re.I), "biến cố nặng theo điển cổ"),
    (re.compile(rf"\bquyên{_SEP}sinh\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(rf"\btự{_SEP}sát\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(rf"(?<!trật\s)\btự{_SEP}vẫn\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(rf"\btự{_SEP}tử\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(rf"\btự{_SEP}hủy\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(rf"\btự{_SEP}huỷ\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(rf"\btự{_SEP}hại\b", re.I), "áp lực tâm lý nặng"),
)


_PUBLIC_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    # Khóa bộ nhớ nội bộ & ghi chú đối chiếu nội bộ
    (re.compile(r"\s*\(\s*cross-ref\s+[^)]*\)", re.I), ""),
    (re.compile(r"\bcross-ref\s+memory\s+founder_\S+", re.I), ""),
    (re.compile(r"\bcross-ref\b[^,;.)\n]*", re.I), ""),
    (re.compile(r"\bfounder_mo_hinh\S*", re.I), "quan điểm đọc đồng dạng"),
    (re.compile(r"\bfounder_verified\s*(?:>=|>|<=|<|==|=)\s*\d+", re.I), "đã đối chiếu"),
    (re.compile(r"\bfounder_verified\b", re.I), "đã đối chiếu"),
    (re.compile(r"\bđã\s+founder\s+duyệt\b", re.I), "đã được duyệt"),
    (re.compile(r"\bfounder\b", re.I), "biên soạn"),
    (re.compile(r"\bsource_quote\b", re.I), "trích dẫn gốc"),
    # Thẻ mục tiêu, mã tác vụ, tệp luật & nháp nội bộ
    (re.compile(r"\s*\(\s*(?:\[\[)?GOAL-[A-Z0-9-]+(?:\]\])?\s*\)", re.I), ""),
    (re.compile(r"(?:\[\[)?GOAL-[A-Z0-9-]+(?:\]\])?", re.I), ""),
    (re.compile(r"\s*\(\s*task\s+[a-z0-9_]+(?:,\s*result(?:\.[a-z0-9_]+|\[\d+\])+)?\s*\)", re.I), ""),
    (re.compile(r"\bCLAUDE\.md\b", re.I), "quy ước biên soạn"),
    (re.compile(r"\s*\(\s*mẫu chuẩn\s+scratchpad/[^)]*\)", re.I), ""),
    (re.compile(r"(?<![/:a-zA-Z0-9_])scratchpad/[a-zA-Z0-9_/\.\-]+", re.I), "tư liệu sao liên quan"),
    (re.compile(r"\bkinh_duong\.json\b", re.I), "hồ sơ Kình Dương"),
    # Ghi chú kiểm tra qua công cụ dòng lệnh / SQL / grep
    (re.compile(r"\s*\([^()]*\bBash\b[^()]*\)", re.I), ""),
    (re.compile(r"\b(?:đã kiểm chứng|kiểm|xác nhận|tra trực tiếp)\s+(?:qua|bằng)\s+Bash[^,.;)\n]*", re.I), ""),
    (re.compile(r"\bBash\b", re.I), "hệ thống"),
    (re.compile(r"\bWHERE\s+sao_vi\s*=\s*'[^']*'", re.I), ""),
    (re.compile(r"\bđã\s+grep\b", re.I), "đã tra cứu"),
    (re.compile(r",?\s*\blop=['\"]?[a-z_]+['\"]?", re.I), ""),
    # Ghi chú trích dẫn / đối chiếu tiếng Anh lọt trong căn cứ
    (re.compile(r"\bKHÔNG\s+claim\s+là\s+chuỗi\s+nguyên\s+văn\s+trích(?:\s+verbatim)?", re.I), "không khẳng định là câu nguyên văn trích"),
    (re.compile(r"\bKHÔNG\s+claim\s+trích\s+verbatim\b", re.I), "không khẳng định trích nguyên văn"),
    (re.compile(r"\bKHÔNG\s+claim\s+verbatim\b", re.I), "không khẳng định nguyên văn"),
    (re.compile(r"\btrích\s+verbatim\b", re.I), "trích nguyên văn"),
    (re.compile(r"\bdạng\s+verbatim\b", re.I), "nguyên văn"),
    (re.compile(r"\bverbatim\b", re.I), "nguyên văn"),
    (re.compile(r"\bclaim\b", re.I), "khẳng định"),
    (re.compile(r"\bpassages\b", re.I), "các đoạn tư liệu"),
    (re.compile(r"\bconflict\s+đa-nguồn\b", re.I), "khác biệt đa nguồn"),
    # Đường dẫn tệp (không chạm URL) & tên tệp/hàm Python nội bộ
    (re.compile(r"concept_dict\s*(?:[—–-]\s*)?engine\.tu_vi\.concept_dict\.lookup\([^)]*\)", re.I), "từ điển khái niệm"),
    (re.compile(r"engine/yi_lexicon/dang_son_toolkit\.md", re.I), "nguyên lý Đằng Sơn"),
    (re.compile(r"engine\.tu_vi\.mieu_vuong_ham\.level_at(?:\([^)]*\))?", re.I), "bảng độ sáng"),
    (re.compile(r"engine/tu_vi/mieu_vuong_ham\.py(?:\s*[—–-]\s*(?:data/tu_vi/mieu_vuong_ham(?:\.json)?|kiểm bằng level_at trên cả 12 địa chi|level_at(?:\([^)]*\))?))?", re.I), "bảng độ sáng"),
    (re.compile(r"data/tu_vi/mieu_vuong_ham(?:\.json)?", re.I), "bảng độ sáng"),
    (re.compile(r"engine\.mieu_vuong_ham", re.I), "bảng độ sáng"),
    (re.compile(r"engine\.tu_vi\.concept_dict\.lookup\([^)]*\)", re.I), "từ điển khái niệm"),
    (re.compile(r"engine\.tu_vi\.concept_dict", re.I), "từ điển khái niệm"),
    (re.compile(r"engine\.tu_vi\.ngu_uan\.get_star_v3", re.I), "hồ sơ sao"),
    (re.compile(r"data/yi_wiki/tuvibonba_ngu_uan\.json(?:\s*,\s*field\s+mieu_ham)?", re.I), "tư liệu tổng hợp"),
    (re.compile(r"data/yi_wiki/wiki\.sqlite3", re.I), "kho tư liệu"),
    (re.compile(r"\bwiki\.sqlite3\b", re.I), "kho tư liệu"),
    (re.compile(r"\btuvibonba_ngu_uan\.json\b", re.I), "tư liệu tổng hợp"),
    (re.compile(r"(?<![/:a-zA-Z0-9_])docs/[a-zA-Z0-9_/\.\-]+(?:\s+dòng\s+\d+)?", re.I), "tài liệu nghiên cứu"),
    (re.compile(r"(?<![/:a-zA-Z0-9_])(?:engine|data)/[a-zA-Z0-9_/\.\-]+", re.I), "tư liệu nội bộ"),
    (re.compile(r"\bfield\s+mieu_ham\b", re.I), "mục độ sáng"),
    (re.compile(r"\bconcept_dict\b", re.I), "từ điển khái niệm"),
    (re.compile(r"\bsao_noi_dung_synth\b", re.I), "kho nội dung sao"),
    (re.compile(r"\bsao_noi_dung\b(?:\s+id\s*=?\s*\d+(?:-\d+)?)?", re.I), "tư liệu gốc"),
    (re.compile(r"\batomic_questions\b", re.I), "bộ câu hỏi gốc"),
    (re.compile(r"\batom_id\b\s*[:=]?\s*\d*", re.I), "mã mục"),
    (re.compile(r"\bengine\b", re.I), "hệ thống"),
    # Siêu dữ liệu build (dạng thường, dict repr, dấu =)
    (re.compile(r",?\s*['\"]?first_page['\"]?\s*[:=]?\s*\d+(?:\s*,\s*['\"]?occurrences['\"]?\s*[:=]?\s*\d+)?", re.I), ""),
    (re.compile(r",?\s*['\"]?occurrences['\"]?\s*[:=]?\s*\d+", re.I), ""),
    # Nhãn quy tắc nội bộ (siết hậu tố để không nuốt danh từ tiếng Anh 'iron')
    (re.compile(r"\s*\([^()]*\bIron(?:\s+Rule)?\s*(?:#\d+(?:/#?\d+)*|\d{4}|chốt\s+\d{4}-\d{2}-\d{2})[^()]*\)", re.I), ""),
    (re.compile(r"\bnhư\s+Iron(?:\s+Rule)?\s*(?:#\d+(?:/#?\d+)*|\d{4})\s+vẫn nhắc", re.I), "như nguyên tắc đọc tham chiếu vẫn nhắc"),
    (re.compile(r"\b(?:đúng tinh thần|theo|như)\s+Iron(?:\s+Rule)?\s*(?:#\d+(?:/#?\d+)*|\d{4})", re.I), "theo nguyên tắc đọc tham chiếu"),
    (re.compile(r"\bIron(?:\s+Rule)?\s*(?:#\d+(?:/#?\d+)*|\d{4}|chốt\s+\d{4}-\d{2}-\d{2})\s*[:—–-]?\s*", re.I), ""),
    (re.compile(r"\bIron\s+Rule\b\s*[:—–-]?\s*", re.I), ""),
    # Từ khóa kỹ thuật tiếng Anh & xưng hô người soạn
    (re.compile(r"\bCONFLICT MAPPING\b", re.I), "khác biệt ánh xạ"),
    (re.compile(r"\bparadigm\b", re.I), "góc nhìn"),
    (re.compile(r"\bpredict\b", re.I), "dự đoán cứng"),
    (re.compile(r"\bAtoms\b"), "Mục tư liệu"),
    (re.compile(r"\batoms\b"), "mục tư liệu"),
    (re.compile(r"\bAtom\b"), "Mục tư liệu"),
    (re.compile(r"\batom\b"), "mục tư liệu"),
    (re.compile(r"\bRecord\b"), "Tài liệu"),
    (re.compile(r"\brecord\b"), "tài liệu"),
    (re.compile(r"không phải em suy diễn", re.I), "không phải suy diễn chủ quan"),
    (re.compile(r"phải em suy diễn", re.I), "suy diễn chủ quan"),
    (re.compile(r"không phải suy đoán của em", re.I), "không phải suy đoán chủ quan"),
    (re.compile(r"(suy diễn(?:\s+nhất quán)?)\s+của em", re.I), r"\1 từ tư liệu"),
    (re.compile(r"\bem nêu\s+(?:cả hai|đúng)\b", re.I), "trình bày rõ"),
    (re.compile(r"\bAnh giao\b"), "quy ước đặt ra"),
    # Gộp lặp cụm từ sau thay thế
    (re.compile(r"(từ điển khái niệm)(?:\s*[—–,-]\s*|\s+)\1", re.I), r"\1"),
    (re.compile(r"(bảng độ sáng)(?:\s*[,;—–-]\s*|\s+)\1", re.I), r"\1"),
)


def sanitize_public_metadata(text: str) -> str:
    """Lọc nhãn nội bộ/đường dẫn mã nhưng giữ nguyên từ khóa nhận biết (dùng cho lời nhắc đường dây nóng)."""
    out = unicodedata.normalize("NFC", text)
    for pat, repl in _PUBLIC_REPLACEMENTS:
        out = pat.sub(repl, out)
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r"\s+([,;?!]|\.(?!\.\.))", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return out.strip()


def sanitize_public_text(text: str) -> str:
    """Lọc sạch từ ngữ tự sát/tự hại (chuẩn hóa NFC + ký tự ẩn + khoảng trắng), khóa bộ nhớ nội bộ và nhãn quy tắc."""
    out = unicodedata.normalize("NFC", text)
    out = _INVISIBLE_RE.sub("", out)
    out = _UNICODE_SPACE_RE.sub(" ", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    saved_tu_tu: list[str] = []
    nonce = secrets.token_hex(8)
    while f"TUTU{nonce}" in out:
        nonce = secrets.token_hex(8)

    def _mask_tu_tu(match: re.Match[str]) -> str:
        saved_tu_tu.append(match.group(0))
        return f"TUTU{nonce}I{len(saved_tu_tu) - 1}END"

    out = _TU_TU_CON_NUOI_RE.sub(_mask_tu_tu, out)
    for pat, repl in _SAFETY_REPLACEMENTS:
        out = pat.sub(repl, out)
    for idx, original in enumerate(saved_tu_tu):
        out = out.replace(f"TUTU{nonce}I{idx}END", original)
    return sanitize_public_metadata(out)


def sanitize_public_obj(obj: Any) -> Any:
    """Đệ quy làm sạch mọi giá trị chuỗi (giữ nguyên khóa dict và số/bool/None)."""
    if isinstance(obj, str):
        return sanitize_public_text(obj)
    if isinstance(obj, dict):
        return {k: sanitize_public_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_public_obj(item) for item in obj]
    return obj


@lru_cache(maxsize=1)
def _load_dataset() -> dict | None:
    for p in _CANDIDATES:
        if p.exists():
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
                return sanitize_public_obj(raw)
            except (json.JSONDecodeError, OSError):
                return None
    return None


def invalidate_cache() -> None:
    _load_dataset.cache_clear()
    _index.cache_clear()


@lru_cache(maxsize=1)
def _index() -> dict:
    """Index dataset: by_star / by_palace / nguyen_ly / quan_diem / ung_dung."""
    ds = _load_dataset()
    idx = {"by_star": {}, "by_palace": {}, "nguyen_ly": {}, "quan_diem": {},
           "ung_dung": {}, "meo_sao_o_dau": {}}
    if not ds:
        return idx
    for rec in ds.get("records", []):
        t = rec.get("type")
        if t in ("chinh_tinh", "phu_tinh") and rec.get("sao"):
            idx["by_star"][_canon(rec["sao"])] = rec
        elif t == "cung" and rec.get("cung"):
            idx["by_palace"][_canon(rec["cung"])] = rec
        elif t == "nguyen_ly" and rec.get("ten"):
            idx["nguyen_ly"][rec["ten"]] = rec
        elif t == "quan_diem" and rec.get("ten"):
            idx["quan_diem"][rec["ten"]] = rec
        elif t == "ung_dung" and rec.get("ten"):
            idx["ung_dung"][rec["ten"]] = rec
    # Mẹo "sao X đóng đâu thì nơi đó..." — items của record mẹo nhìn nhanh
    for ten, rec in idx["nguyen_ly"].items():
        if "Mẹo nhìn nhanh" in ten:
            for item in rec.get("items") or []:
                name = item.get("ten") or ""
                if name:
                    idx["meo_sao_o_dau"][_canon(name)] = item.get("noi_dung") or ""
    return idx


def dataset_available() -> bool:
    return bool(_index()["by_star"])


def list_phu_tinh_with_v3() -> list[str]:
    """Tên (tiếng Việt) các phụ tinh đã có chân dung v3 trong dataset — tự động
    theo dữ liệu thật (KHÔNG hard-code), để route API tự nhận khi thêm sao mới."""
    ds = _load_dataset()
    if not ds:
        return []
    return [rec["sao"] for rec in ds.get("records", [])
            if rec.get("type") == "phu_tinh" and rec.get("sao")]


def get_star_profile(star_vi: str) -> dict | None:
    """Profile Ngũ Uẩn của một chính tinh (tên tiếng Việt, vd 'Thiên Cơ').

    Cung không có chính tinh → dùng 'Vô Chính Diệu'.

    Trả NGUYÊN record (giữ tương thích web cũ — vẫn có ngu_uan dict 5 uẩn,
    tom_gon, mieu_ham, ...). Schema v3 (am_duong_ngu_hanh, goc_tham,
    khi_vuong_suy, theo_doi_nguoi, khe_tinh_thuc, duong_ra, vi_du_song,
    can_cu, ngu_uan_v3) có mặt nếu dataset đã build v3; để đọc gọn 8 lớp đã
    chọn-động nhánh đắc/hãm, dùng :func:`get_star_v3`.
    """
    return _index()["by_star"].get(_canon(star_vi))


# ─── Schema v3: 8 lớp căn-cơ → ngọn ──────────────────────────────────────────
# Mức miếu/vượng/đắc → đất THUẬN (nhánh dac_dia); lạc/hãm → đất NGHỊCH (ham_dia).
# 'bình' = trung tính → không ép nhánh (để None, web cũ không vỡ).
_LEVEL_DAC = {"miếu", "vượng", "đắc"}
_LEVEL_HAM = {"lạc", "hãm"}


def _resolve_khi_vuong_suy(
    khi: dict | None, mieu_ham_level: str | None
) -> dict | None:
    """Lớp 4 — CHỌN ĐỘNG nhánh đắc-địa / hãm-địa theo mức miếu-hãm đã tính.

    Args:
        khi: field ``khi_vuong_suy`` của record = {dac_dia, ham_dia}.
        mieu_ham_level: mức của sao TẠI CHI (từ interpretation.mieu_ham),
            vd 'miếu' / 'vượng' / 'đắc' / 'bình' / 'lạc' / 'hãm'. None = chưa
            biết vị trí (vd tra sao rời, không trong lá số).

    Returns:
        {dac_dia, ham_dia, active, active_text} hoặc None nếu thiếu dữ liệu.
        - active: 'dac_dia' | 'ham_dia' | None (None khi bình/chưa biết)
        - active_text: đoạn văn của nhánh đang ứng (tiện render thẳng)
    """
    if not khi:
        return None
    level = (mieu_ham_level or "").strip().lower()
    if level in _LEVEL_DAC:
        active = "dac_dia"
    elif level in _LEVEL_HAM:
        active = "ham_dia"
    else:
        active = None  # bình / chưa biết → giữ cả hai, không ép
    return {
        "dac_dia": khi.get("dac_dia"),
        "ham_dia": khi.get("ham_dia"),
        "active": active,
        "active_text": khi.get(active) if active else None,
    }


def get_star_v3(star_vi: str, mieu_ham_level: str | None = None) -> dict | None:
    """8 lớp chân dung v3 của 1 chính tinh — căn cơ → ngọn.

    Lớp 4 (khí vượng/suy) tự CHỌN ĐỘNG nhánh đắc-địa hay hãm-địa theo
    ``mieu_ham_level`` (mức miếu/hãm đã tính ở interpretation cho vị trí thật
    của sao trong lá số). Không truyền → trả cả hai nhánh, active=None.

    Trả None nếu record không có (dataset chưa build / sao không tồn tại) →
    caller giữ fallback, web cũ KHÔNG vỡ.

    Returns dict 8 lớp:
        {
          sao,
          l1_am_duong_ngu_hanh, l2_goc_tham,
          l3_ngu_uan (list 5-step dày, fallback dict 5 uẩn cũ nếu thiếu v3),
          l4_khi_vuong_suy {dac_dia, ham_dia, active, active_text},
          l5_theo_doi_nguoi {nho, thieu_nien, trung_nien, ve_gia},
          l6_khe_tinh_thuc, l6_duong_ra,
          l7_vi_du_song,
          l8_can_cu,
          _has_v3: bool  (record đã có nội dung v3 hay chưa)
        }
    """
    rec = get_star_profile(star_vi)
    if not rec:
        return None

    # Lớp 3: ưu tiên bản dày ngu_uan_v3 (5-step), fallback dict 5 uẩn cũ.
    ngu_uan_v3 = rec.get("ngu_uan_v3")
    if not ngu_uan_v3:
        ngu_uan_v3 = rec.get("ngu_uan")  # dict 5 uẩn cũ — web cũ vẫn đọc được

    has_v3 = bool(rec.get("am_duong_ngu_hanh"))

    return {
        "sao": rec.get("sao", star_vi),
        "l1_am_duong_ngu_hanh": rec.get("am_duong_ngu_hanh"),
        "l2_goc_tham": rec.get("goc_tham"),
        "l3_ngu_uan": ngu_uan_v3,
        "l3_atoms_nguon": sanitize_public_obj(get_atoms_for_uan(star_vi)),
        "l4_khi_vuong_suy": _resolve_khi_vuong_suy(
            rec.get("khi_vuong_suy"), mieu_ham_level
        ),
        "l5_theo_doi_nguoi": rec.get("theo_doi_nguoi"),
        # Phụ tinh KHÔNG có tiểu sử riêng (nó là "gia vị" bám chính tinh, không
        # phải "một cái tâm" độc lập trưởng thành theo tuổi — xem lo-trinh-
        # nghien-cuu-tu-vi-ngu-uan.md:43 vs :20, Anh chốt 2026-07-02 sau khi
        # thấy bản Kình Dương/Lộc Tồn viết tiểu sử độc lập bị sai bản chất).
        # Lớp 5 của phụ tinh thay bằng list combo {chinh_tinh, mo_ta}.
        "l5_bieu_hien_ghep": rec.get("bieu_hien_theo_ghep"),
        "l6_khe_tinh_thuc": rec.get("khe_tinh_thuc"),
        "l6_duong_ra": rec.get("duong_ra"),
        "l7_vi_du_song": rec.get("vi_du_song"),
        "l8_can_cu": rec.get("can_cu"),
        "_has_v3": has_v3,
    }


_UAN_LOP_LABELS = {"sac": "Sắc", "tho": "Thọ", "tuong": "Tưởng",
                   "hanh": "Hành", "thuc": "Thức"}


def get_atoms_for_uan(sao_vi: str, per_lop: int = 3) -> dict | None:
    """B4 — quote nguồn chống lưng mỗi uẩn (bảng atom_ngu_uan_map, quote-or-silence).

    Trả {lop: [{atom_id, quote, nguon, do_tin}]} — mỗi uẩn tối đa per_lop atom
    do_tin cao nhất, founder_verified>=0 cả map lẫn atom. None nếu bảng chưa có /
    sao chưa map → caller/UI bỏ qua êm (chân dung 13 sao chưa map không vỡ).
    """
    import os
    import sqlite3 as _sq
    db = os.path.join(os.path.dirname(__file__), "..", "..", "data", "yi_wiki", "wiki.sqlite3")
    from engine.atomization.ghim import sql_ghim, thong_tin_ghim
    try:
        conn = _sq.connect(f"file:{os.path.abspath(db)}?mode=ro", uri=True)
        ghim_cot, ghim_join = sql_ghim(conn)
        if not ghim_cot:                       # DB chưa ghim → 2 cột rỗng, hành vi cũ
            ghim_cot = ", NULL AS ghim, NULL AS ghim_van"
        rows = conn.execute(
            f"""SELECT m.lop, m.atom_id, aq.source_quote, c2.book_corpus_id, m.do_tin{ghim_cot}
               FROM atom_ngu_uan_map m
               JOIN atomic_questions aq ON aq.atom_id = m.atom_id AND aq.founder_verified >= 0
               LEFT JOIN chunks_v2 c2 ON c2.chunk_id = aq.chunk_id{ghim_join}
               WHERE m.sao = ? AND m.founder_verified >= 0
               ORDER BY m.lop, m.do_tin DESC""", (sao_vi,)).fetchall()
        conn.close()
    except Exception:
        return None
    if not rows:
        return None
    out: dict[str, list] = {}
    for lop, aid, quote, book, do_tin, ghim, ghim_van in rows:
        bucket = out.setdefault(lop, [])
        if len(bucket) >= per_lop or not (quote or "").strip():
            continue
        g = thong_tin_ghim(ghim, ghim_van, quote)
        # ADR-0004: ghim được → hiện CHỮ CẮT TỪ NGUỒN; không ghim được → la_loi_sach False
        hien = g["nguyen_van"] if g["la_loi_sach"] else quote.strip()
        bucket.append({"atom_id": aid, "quote": hien[:220],
                       "nguon": book, "do_tin": do_tin,
                       "lop_label": _UAN_LOP_LABELS.get(lop, lop),
                       "la_loi_sach": g["la_loi_sach"]})
    return out or None


def get_palace_profile(palace_vi: str) -> dict | None:
    """Profile Ngũ Uẩn của một cung (vd 'Phúc Đức')."""
    return _index()["by_palace"].get(_canon(palace_vi))


def sao_o_dau_thi(star_vi: str) -> str | None:
    """Câu 'sao X đóng ở đâu thì nơi đó là nơi ta...' từ mẹo nhìn nhanh."""
    hit = _index()["meo_sao_o_dau"].get(_canon(star_vi))
    if hit:
        return hit
    rec = get_star_profile(star_vi)
    if rec:
        return rec.get("sao_o_dau_thi")
    return None


# ─── Ngôn ngữ "độ khó bài học" thay cho tốt/xấu ──────────────────────────────

DO_KHO_WORDING = {
    "favorable": "bối cảnh thuận — lực sao và bối cảnh cùng chiều, bài học dễ vào đà",
    "mixed": "bối cảnh pha trộn — có đà thuận lẫn điểm phải rèn, kết quả tùy cách dùng lực",
    "challenging": "bài học có độ khó cao — lực vẫn nguyên đó nhưng đòi tay lái vững và nhịp chậm hơn",
    "empty": "bối cảnh mở (Vô Chính Diệu) — linh hoạt, khó đoán, đổi theo môi trường; cần một niềm tin đủ lớn để theo lâu một con đường",
}


def do_kho_label(polarity_tag: str) -> str:
    return DO_KHO_WORDING.get(polarity_tag, DO_KHO_WORDING["mixed"])


def _first_sentences(text: str | None, n: int = 2) -> str:
    """Lấy n câu đầu của một đoạn (để ghép văn liền mạch, tránh quá dài)."""
    if not text:
        return ""
    parts = [p.strip() for p in text.replace("…", ".").split(".") if p.strip()]
    return (". ".join(parts[:n]) + ".") if parts else ""


def _uan_of(rec: dict, key: str) -> dict:
    """Lấy uẩn `key` từ record chinh_tinh — chấp nhận cả dạng str lẫn dict."""
    u = (rec.get("ngu_uan") or {}).get(key)
    if u is None:
        return {}
    if isinstance(u, str):
        return {"mo_ta": u}
    return u


def compose_palace_ngu_uan(
    palace_name: str,
    chinh_stars: list[str],
    hoa_attachments: list[dict] | None = None,
    mieu_ham_levels: dict[str, str] | None = None,
    polarity_tag: str = "mixed",
    reminder_seed: int = 0,
) -> dict | None:
    """Khối diễn giải Ngũ Uẩn cho 1 cung trong lá số.

    Args:
        palace_name: tên cung tiếng Việt ('Mệnh', 'Phu Thê', ...).
        chinh_stars: chính tinh tại cung (tên tiếng Việt); [] = Vô Chính Diệu.
        hoa_attachments: [{star, hoa, label}] tứ hóa đóng tại cung.
        mieu_ham_levels: {star_vi: 'miếu'/'vượng'/'đắc'/'bình'/'lạc'/'hãm'}.
        polarity_tag: tag độ khó đã tính ở interpretation.
        reminder_seed: số để xoay vòng lời nhắc paradigm (vd index cung).

    Returns None nếu dataset chưa có (web fallback về reading cũ).
    """
    if not dataset_available():
        return None

    hoa_attachments = hoa_attachments or []
    mieu_ham_levels = mieu_ham_levels or {}
    palace_rec = get_palace_profile(palace_name)

    star_names = list(chinh_stars) or ["Vô Chính Diệu"]
    star_recs: list[tuple[str, dict | None]] = [
        (s, get_star_profile(s)) for s in star_names
    ]

    # ── Bối cảnh (định nghĩa lại cung) ──
    boi_canh = None
    cau_hoi = None
    if palace_rec:
        boi_canh = palace_rec.get("dinh_nghia_lai")
        cau_hoi = palace_rec.get("cau_hoi_tu_van")

    # ── Sao định vị trong bối cảnh ──
    sao_dinh_vi = []
    for s, rec in star_recs:
        level = mieu_ham_levels.get(s)
        hoa = next((h["hoa"] for h in hoa_attachments if h.get("star") == s), None)
        sao_dinh_vi.append({
            "sao": s,
            "tom_gon": (rec or {}).get("tom_gon") or [],
            "dinh_vi": (rec or {}).get("menh_de_dinh_vi"),
            "o_dau_thi": sao_o_dau_thi(s),
            "mieu_ham": level,
            "hoa": hoa,
        })

    # ── 5 uẩn: LỰC CỦA SAO trước (cá nhân hóa), bối cảnh cung làm nền sau ──
    ngu_uan_doc = []
    for key in UAN_KEYS:
        star_pieces = []
        for s, rec in star_recs:
            if not rec:
                continue
            u = _uan_of(rec, key)
            mo_ta = u.get("mo_ta")
            if mo_ta:
                label = f"{s}: " if len(star_recs) > 1 else ""
                star_pieces.append(f"{label}{_first_sentences(mo_ta, 3)}")
        palace_piece = None
        if palace_rec:
            p_uan = (palace_rec.get("ngu_uan") or {}).get(key)
            if isinstance(p_uan, dict):
                p_uan = p_uan.get("mo_ta")
            if p_uan:
                # Có sao → cung chỉ làm nền 1 câu; không sao → cung nói đủ 2 câu
                palace_piece = _first_sentences(p_uan, 1 if star_pieces else 2)
        pieces = star_pieces + (
            [f"Trong bối cảnh {palace_name}: {palace_piece}"] if palace_piece and star_pieces
            else [palace_piece] if palace_piece else []
        )
        if pieces:
            ngu_uan_doc.append({
                "key": key,
                "label": UAN_LABELS[key],
                "text": " ".join(pieces),
            })

    # ── Khi thuận / khi lệch (cả hai mặt — người đọc tự chọn cách dùng lực) ──
    thuan_parts, lech_parts = [], []
    for s, rec in star_recs:
        if not rec:
            continue
        for key in UAN_KEYS:
            u = _uan_of(rec, key)
            if u.get("khi_manh"):
                thuan_parts.append(u["khi_manh"])
            if u.get("khi_lech"):
                lech_parts.append(u["khi_lech"])
    # Tứ hóa nghiêng cán cân diễn đạt (không đổi dữ kiện, chỉ thêm ghi chú)
    hoa_notes = []
    for h in hoa_attachments:
        if h.get("hoa") == "Kỵ":
            hoa_notes.append(
                f"{h['star']} Hóa Kỵ: giai đoạn này mặt 'khi lệch' dễ bị kích hoạt hơn — "
                "đây là tín hiệu để chậm lại và soi kỹ, không phải án phạt."
            )
        elif h.get("hoa") in ("Lộc", "Quyền", "Khoa"):
            hoa_notes.append(
                f"{h['star']} Hóa {h['hoa']}: dòng lực đang được tiếp thêm — "
                "thuận đà nhưng đừng để thành chủ quan."
            )

    thuan = " ".join(_first_sentences(t, 1) for t in thuan_parts[:3]) or None
    lech = " ".join(_first_sentences(t, 1) for t in lech_parts[:3]) or None

    # ── Cần gì để phát huy ──
    can_phat_huy = [
        rec["can_de_phat_huy"] for _, rec in star_recs
        if rec and rec.get("can_de_phat_huy")
    ]

    reminder = PARADIGM_REMINDERS[reminder_seed % len(PARADIGM_REMINDERS)]

    out = {
        "available": True,
        "school": SCHOOL_LABEL,
        "do_kho": do_kho_label(polarity_tag),
        "boi_canh": boi_canh,
        "sao_dinh_vi": sao_dinh_vi,
        "ngu_uan": ngu_uan_doc,
        "thuan": thuan,
        "lech": lech,
        "hoa_notes": hoa_notes,
        "can_de_phat_huy": can_phat_huy,
        "cau_hoi_tu_soi": cau_hoi,
        "nhac_paradigm": reminder,
    }
    out.update(_merge_v3_flat(star_names, mieu_ham_levels))
    return out


def _merge_v3_flat(star_names: list[str], mieu_ham_levels: dict[str, str]) -> dict:
    """Gộp các lớp v3 (căn cơ/gốc tham/khí vượng-suy/theo đời/khe tỉnh thức/đường ra)
    của các sao trong cung thành key PHẲNG cho UI lá số (TuViLaSoPanel accordion
    8 lớp đã chờ sẵn các key này — trước đây data không tới nên im lặng).
    Đa sao đồng cung → nối text gắn nhãn tên sao. Sao chưa có v3 → bỏ qua êm."""
    v3s = []
    for s in star_names:
        v3 = get_star_v3(s, mieu_ham_levels.get(s))
        if v3 and v3.get("_has_v3"):
            v3s.append((s, v3))
    if not v3s:
        return {}
    many = len(v3s) > 1

    def _join(key: str) -> str | None:
        parts = []
        for s, v3 in v3s:
            t = v3.get(key)
            if t:
                parts.append(f"{s}: {t}" if many else str(t))
        return "\n\n".join(parts) or None

    # Lớp 4: dùng nhánh active đã resolve theo miếu-hãm thật của lá số
    kvs_parts = []
    for s, v3 in v3s:
        k = v3.get("l4_khi_vuong_suy") or {}
        t = k.get("active_text") if isinstance(k, dict) else None
        if t:
            lbl = f" (thế {k.get('active')})" if k.get("active") else ""
            kvs_parts.append(f"{s}{lbl}: {t}" if many else f"{t}")
    # Lớp 5: 1 sao giữ object {giai: val}; đa sao → gộp key "Sao — giai"
    theo_doi: dict | None = None
    if not many:
        theo_doi = v3s[0][1].get("l5_theo_doi_nguoi") or None
    else:
        theo_doi = {}
        for s, v3 in v3s:
            td = v3.get("l5_theo_doi_nguoi") or {}
            if isinstance(td, dict):
                for giai, val in td.items():
                    theo_doi[f"{s} — {giai}"] = val
        theo_doi = theo_doi or None

    return {
        "am_duong_ngu_hanh": _join("l1_am_duong_ngu_hanh"),
        "goc_tham": _join("l2_goc_tham"),
        "khi_vuong_suy": "\n\n".join(kvs_parts) or None,
        "theo_doi_nguoi": theo_doi,
        "khe_tinh_thuc": _join("l6_khe_tinh_thuc"),
        "duong_ra": _join("l6_duong_ra"),
    }


def compose_main_reading_v2(
    palace_name: str,
    chinh_stars: list[str],
    ngu_uan_block: dict | None,
    polarity_tag: str,
) -> str | None:
    """Đoạn văn mở đầu giàu ngữ nghĩa cho main_reading (thay template cũ).

    Trả None nếu thiếu dữ liệu (caller giữ template cũ làm fallback).
    """
    if not ngu_uan_block:
        return None
    parts: list[str] = []
    if ngu_uan_block.get("boi_canh"):
        bc = _first_sentences(ngu_uan_block["boi_canh"], 2)
        # Tránh lặp "Cung Mệnh — Cung Mệnh là..." khi định nghĩa đã tự mở đầu bằng tên cung
        if bc.lower().startswith(("cung ", f"cung {palace_name.lower()}")):
            parts.append(bc)
        else:
            parts.append(f"Cung {palace_name} — {bc}")
    for sv in ngu_uan_block.get("sao_dinh_vi", [])[:2]:
        seg = []
        if sv.get("dinh_vi"):
            seg.append(f"{sv['sao']}: {_first_sentences(sv['dinh_vi'], 1)}")
        if sv.get("o_dau_thi"):
            seg.append(_first_sentences(sv["o_dau_thi"], 1))
        if sv.get("mieu_ham"):
            seg.append(f"Tại đây sao ở thế {sv['mieu_ham']} — độ khó của bài học, không phải lời khen chê.")
        if seg:
            parts.append(" ".join(seg))
    parts.append(f"Tổng thể: {do_kho_label(polarity_tag)}.")
    if ngu_uan_block.get("cau_hoi_tu_soi"):
        parts.append(_first_sentences(ngu_uan_block["cau_hoi_tu_soi"], 1))
    return " ".join(p for p in parts if p).strip() or None
