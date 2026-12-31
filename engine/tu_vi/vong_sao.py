"""Vòng sao / phụ tinh — danh sách đầy đủ cho Thư viện Tử Vi (B4, Anh chốt 2026-07-03).

Nguồn = kho `sao_noi_dung` lớp 'def', CHỈ dòng đã DUYỆT ĐỐI KHÁNG (founder_verified=1):
quote gốc chứng minh có trong sách (provenance) + bản dịch không bịa ý (LLM đối kháng
qwen3-30b local). Pipeline: scripts/verify_sao_noi_dung.py.

Loại 14 chính tinh (đã có hồ sơ sâu ở ChinhTinhLibraryPanel) → panel này chỉ phụ/vòng
sao: vòng Bác Sĩ, vòng Thái Tuế (Tang Môn/Bạch Hổ…), lục sát (Kình/Đà/Hỏa/Linh/Không/
Kiếp), Lộc Tồn, Thiên Mã, Tứ Hóa, cát/hung tinh lẻ…

Nguyên tắc trích nguồn rõ ràng: chỉ hiện nội dung đã duyệt kèm NGUỒN đích danh. Không có → không hiện.
"""
from __future__ import annotations

import re
import sqlite3
from functools import lru_cache
from pathlib import Path

from engine.tu_vi.ngu_uan import sanitize_public_text

_WIKI_DB = "data/yi_wiki/wiki.sqlite3"

CHINH_TINH = frozenset({
    "Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh",
    "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương",
    "Thất Sát", "Phá Quân",
})

# nguon_book (id kho) → nhãn nguồn thân thiện (attribution minh bạch).
_BOOK_LABEL = {
    "trung-chau-tu-vi-dau-so-2": "Trung Châu Tử Vi Đẩu Số",
    "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục)",
    "tu-vi-ham-so": "Tử Vi Hàm Số",
    "tuvifull-tu-vi-dau-so-tuong-te": "Tử Vi Đẩu Số Tường Tế",
    "tuvi-toan-thu-lht-zh": "Tử Vi Đẩu Số Toàn Thư (bản Hán)",
    "tuvifull-trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-conve": "Trung Châu phái (giáo trình)",
    "tuvifull-luan-giai-cac-chinh-tinh": "Luận giải các chính tinh",
    "tu-vi-nghiem-ly-toan-thu-thien-luong": "Nghiệm Lý Toàn Thư (Thiên Lương)",
    "tuvi-dao-tang-zh": "Tử Vi Đạo Tạng (Hán)",
    "tuvifull-tuvidausotoanthu-ban-full-dich": "Tử Vi Đẩu Số Toàn Thư (bản dịch)",
    "can-chi-thong-luan": "Can Chi Thống Luận",
}

_DISCLAIMER = (
    "Vòng sao/phụ tinh là 'gia vị' — chỉ có nghĩa đầy đủ khi ghép với chính tinh trên "
    "cung. Nội dung dưới đây đã qua duyệt đối kháng (nguyên văn có trong sách + dịch không "
    "bịa ý), kèm nguồn đích danh; phần chưa đủ nguồn để trống, KHÔNG suy đoán."
)


def _book_label(b: str) -> str:
    return _BOOK_LABEL.get(b, (b or "").replace("tuvifull-", "").replace("-", " "))


@lru_cache(maxsize=1)
def _db() -> "sqlite3.Connection | None":
    p = Path(_WIKI_DB)
    if not p.exists():
        return None
    try:
        return sqlite3.connect(f"{p.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
    except Exception:
        return None


def _words(s: str) -> set:
    return set(re.sub(r"[^\w\s]", " ", (s or "").lower()).split())


_VONG_SAO_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    # An toàn tâm lý P0: giữ nguyên ngữ cảnh sao cổ, không hiển thị phát ngôn tự sát/tự hại (không chạm thuật ngữ 'Tự tử' = con nuôi)
    (re.compile(r"chủ về nhảy sông tự tử\.\s*\.\.\.\s*Liêm Phá Hỏa Tinh hãm địa vô cát tới cứu gia kị tự sát thân vong\.?", re.I),
     "sách cổ cảnh báo giai đoạn áp lực tâm lý rất mạnh khi thiếu cát tinh hỗ trợ; cần giữ cân bằng tinh thần và tìm chia sẻ chuyên môn khi cần."),
    (re.compile(r"\(theo cách cổ có thể chủ tự vẫn/đầu sông\)", re.I),
     "(theo cách cổ ghi nhận rủi ro áp lực tâm lý nặng; cần lắng nghe, giữ an toàn và tìm hỗ trợ chuyên môn khi cần)"),
    (re.compile(r"(?<![(;—–,])\s+theo cách cổ có thể chủ tự vẫn/đầu sông", re.I),
     ", theo cách cổ ghi nhận rủi ro áp lực tâm lý nặng; cần lắng nghe, giữ an toàn và tìm hỗ trợ chuyên môn khi cần"),
    (re.compile(r"theo cách cổ có thể chủ tự vẫn/đầu sông", re.I),
     "theo cách cổ ghi nhận rủi ro áp lực tâm lý nặng; cần lắng nghe, giữ an toàn và tìm hỗ trợ chuyên môn khi cần"),
    (re.compile(r"có ý gieo mình xuống sông\s*\(cảnh báo tự hủy\)", re.I),
     "dễ rơi vào áp lực tâm lý nặng theo cách ghi cổ điển (cần giữ an toàn tinh thần)"),
    (re.compile(r"\(gieo mình/chết đuối\)", re.I),
     "(cách ghi cổ cảnh báo rủi ro nặng, cần giữ an toàn)"),
    (re.compile(r"\bgieo mình xuống sông\b", re.I),
     "trải qua biến cố nặng theo điển cổ"),
    (re.compile(r"\bgieo mình\b", re.I),
     "áp lực tâm lý rất nặng"),
    (re.compile(r"\bnguy cơ tự hủy\b", re.I),
     "áp lực tâm lý rất mạnh (cần chăm sóc tinh thần kịp thời)"),
    (re.compile(r"\btự hủy\b", re.I),
     "áp lực tâm lý nặng"),
    (re.compile(r"\btự hại\b", re.I),
     "áp lực tâm lý nặng"),
    (re.compile(r"\bchán sống\b", re.I),
     "suy giảm động lực sống (cần chia sẻ kịp thời)"),
    (re.compile(r"hạn chủ đầu sông\b", re.I),
     "hạn ghi nhận rủi ro áp lực tâm lý nặng theo cách diễn đạt cổ điển (cần giữ an toàn tinh thần)"),
    (re.compile(r"\bđầu sông\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(r",?\s*hoặc tự sát\b", re.I),
     ", hoặc trải qua áp lực tâm lý nặng (cần quan tâm, chia sẻ kịp thời)"),
    (re.compile(r"nếu hội Tang Môn \+ \(Thiên\) Kỷ thì cảnh báo tự sát\b", re.I),
     "nếu hội Tang Môn + (Thiên) Kỷ thì sách cổ cảnh báo áp lực tâm lý mạnh (cần chăm sóc tinh thần kịp thời)"),
    (re.compile(r"Khách Tang Kỷ:\s*Tự sát\.?", re.I),
     "Khách Tang Kỷ: cảnh báo áp lực tâm lý nặng theo cách ghi cổ điển."),
    (re.compile(r"\bnhảy sông tự tử\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(r"\btự sát thân vong\b", re.I), "áp lực tâm lý rất nặng"),
    (re.compile(r"\btự sát\b", re.I), "áp lực tâm lý nặng"),
    (re.compile(r"\btự vẫn\b", re.I), "áp lực tâm lý nặng"),
    # Dọn các vết nội bộ đặc thù của bảng sao_noi_dung (trước sanitize_public_text để không cụt 'của.')
    (re.compile(r"\s+của\s+Iron(?:\s+Rule)?\s*#?\d+\b", re.I), ""),
    (re.compile(r"(^|[.!?]\s+)Paradigm\b"), r"\1Góc nhìn"),
    (re.compile(r"\bCross-ref\s+trực tiếp với bản Hán\s+passage\s+\d+\.?", re.I), ""),
    (re.compile(r"\bpassage\s+\d+\.?", re.I), ""),
    (re.compile(r"\bengine gọi tắt\b", re.I), "tên gọi tắt"),
    # Dọn các ghi chú biên tập nội bộ (restored / gap / OCR) mà vẫn giữ nguyên ý học thuật (không dùng \s* đầu regex)
    (re.compile(r"\.\.\.\s*\[nguyên văn restored bị cắt ở đây\s*[—–-]\s*xem gap_note\]\.", re.I),
     "... (bản gốc còn lược đoạn tiếp theo)."),
    (re.compile(r"chênh lệch nguồn về mốc đếm\s*[—–-]\s*quote cả hai,\s*KHÔNG tự sửa\.", re.I),
     "chênh lệch nguồn về mốc đếm; xin giữ song song hai cách ghi, không tự sửa."),
    (re.compile(r"ngữ cảnh quanh câu này trong bản OCR không đủ rõ để diễn giải chắc chắn\s*\(xem gap\)\.", re.I),
     "ngữ cảnh quanh câu này trong bản in cũ chưa đủ rõ để diễn giải chắc chắn."),
    (re.compile(r"\(Con số cung của Đường Phù trong bản gốc bị mờ/lỗi ký tự '§' nên không trích chắc\s*[—–-]\s*ghi gap\.\)", re.I),
     "(Con số cung của Đường Phù trong bản in gốc bị mờ nên chưa thể trích dẫn chắc chắn.)"),
    (re.compile(r"\(Chữ 'Lãng' trước 'Đường Phù' nhiều khả năng là lỗi OCR/dư ký tự,\s*trích nguyên văn để giữ trung thực;\s*ghi gap\.\)", re.I),
     "(Chữ 'Lãng' trước 'Đường Phù' nhiều khả năng là lỗi in dư ký tự; giữ nguyên văn để đối chiếu.)"),
    (re.compile(r"\['Hỏa Tĩnh' là lỗi OCR của Hỏa Tinh\.\]", re.I), ""),
    (re.compile(r"\('Thệ' = lỗi OCR của 'Thê'\.\)", re.I), ""),
    (re.compile(r"\('Bạo' = lỗi OCR của 'Bào'\.\)", re.I), ""),
    (re.compile(r"bản OCR ghi 'quan tài',\s*nhiều khả năng là 'quan tước/quan tài lộc'\s*[—–-]\s*cần đối chiếu thêm;", re.I),
     "một bản in cũ ghi 'quan tài', nhiều khả năng là 'quan tước/quan tài lộc';"),
    (re.compile(r"\(sách in 'qui'\s*[—–-]\s*gần như chắc là lỗi OCR của chữ 'quý'\)", re.I),
     "(bản in cũ ghi 'qui', tức chữ 'quý')"),
    (re.compile(r"\(Bản gốc OCR ghi 'thiếu bên bị' = thiếu bền bỉ\.\)", re.I), ""),
    (re.compile(r"\(Bản dịch Việt của chính câu phú Toàn Thư trên\s*[—–-]\s*'chú cò' là OCR sai của 'chủ cô'\)", re.I), ""),
    (re.compile(r"\(Lưu ý có nguồn khác xếp Mộc\s*[—–-]\s*xem gaps về xung đột ngũ hành\.\)", re.I),
     "(Lưu ý: một số nguồn khác xếp hành Mộc.)"),
    (re.compile(r"\(Lưu ý: 'hồng việc phía tây' là lỗi OCR của 'hỏng việc phía tây'\.\)", re.I), ""),
    (re.compile(r"do ngắt trang OCR\)", re.I), "do ngắt trang ở bản in cũ)"),
    (re.compile(r"[;—–-]\s*xem(?:\s+mục)?\s+gaps?\.", re.I), "."),
    (re.compile(r"\('mỗi ngày khôi' là lỗi OCR của 天魁 Thiên Khôi\.\)", re.I), ""),
    (re.compile(r"\(Lưu ý OCR: 'đứng đừng' có thể là 'đứng ngồi'\.\)", re.I), ""),
    (re.compile(r"\('ngỡ nghịch' = ngỗ nghịch, lỗi OCR\.\)", re.I), ""),
)

def _clean_vong_sao_text(text: str) -> str:
    out = text or ""
    for pat, repl in _VONG_SAO_REPLACEMENTS:
        out = pat.sub(repl, out)
    out = sanitize_public_text(out)
    # Làm sạch dấu câu sau khi cắt 'Iron Rule #...' hoặc 'Cross-ref...'
    out = re.sub(r"\(\s*[—–-]\s*theo\s*\.\s*\)", "", out)
    out = re.sub(r"[—–-]\s*\.\s*$", ".", out)
    out = re.sub(r" +([.,;:])", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def _dedup_add(bucket: list, seen: list, dich: str, quote: str, book: str, cap: int, *, cung: str | None = None) -> bool:
    """Thêm 1 trích vào bucket nếu chưa TRÙNG nội dung (overlap>0.6) và chưa đầy cap."""
    if len(bucket) >= cap:
        return False
    w = _words(dich)
    if any(len(w & ws) / max(1, min(len(w), len(ws))) > 0.6 for ws in seen):
        return False
    seen.append(w)
    item = {
        "dich": _clean_vong_sao_text(dich),
        "quote_goc": _clean_vong_sao_text(quote),
        "nguon": _book_label(book),
    }
    if cung is not None:
        item["cung"] = cung
    bucket.append(item)
    return True


def list_vong_sao(*, per_star: int = 4, per_star_cung: int = 16, per_star_ket_hop: int = 6) -> dict:
    """Roster phụ/vòng sao có nội dung ĐÃ DUYỆT, gộp 3 lớp: def (định nghĩa chung),
    cung (nghĩa theo TỪNG cung an — cột `cung`), ket_hop (nghĩa khi kết hợp sao khác).
    Mỗi lớp dedup theo overlap nội dung (>0.6 coi là trùng) + cap riêng."""
    conn = _db()
    if conn is None:
        return {"stars": [], "total": 0, "disclaimer": _DISCLAIMER}
    try:
        rows = conn.execute(
            """SELECT sao_vi, sao_zh, lop, cung, quote_goc, dich_thuan_viet, nguon_book
               FROM sao_noi_dung
               WHERE lop IN ('def', 'cung', 'ket_hop') AND founder_verified=1
               ORDER BY sao_vi, lop, length(dich_thuan_viet) DESC""",
        ).fetchall()
    except Exception:
        return {"stars": [], "total": 0, "disclaimer": _DISCLAIMER}

    by_sao: dict[str, dict] = {}
    seen_words: dict[str, dict[str, list]] = {}
    for sao_vi, sao_zh, lop, cung, quote, dich, book in rows:
        if sao_vi in CHINH_TINH:                 # chính tinh có panel riêng → bỏ khỏi vòng sao
            continue
        dich = (dich or "").strip()
        if not dich:
            continue
        entry = by_sao.setdefault(sao_vi, {
            "sao_vi": sao_vi, "sao_zh": sao_zh or "",
            "items": [], "cung_items": [], "ket_hop_items": [],
        })
        seen = seen_words.setdefault(sao_vi, {"def": [], "cung": [], "ket_hop": []})
        if lop == "def":
            _dedup_add(entry["items"], seen["def"], dich, quote, book, per_star)
        elif lop == "cung":
            _dedup_add(entry["cung_items"], seen["cung"], dich, quote, book, per_star_cung, cung=cung)
        elif lop == "ket_hop":
            _dedup_add(entry["ket_hop_items"], seen["ket_hop"], dich, quote, book, per_star_ket_hop)

    stars = [s for s in by_sao.values() if s["items"] or s["cung_items"] or s["ket_hop_items"]]
    stars.sort(key=lambda s: s["sao_vi"])
    return {
        "stars": stars,
        "total": len(stars),
        "disclaimer": _DISCLAIMER,
    }
