"""Bộ khâu câu, cổng chất lượng 5 lớp & ưu tiên nguồn sạch cho Dịch sách (PR #149).

Thuần Python, 0đ LLM, 0 thư viện ngoài. Giải quyết trực tiếp các điểm nghẽn đã bắt sống
trên `kinhdich.online`:
  - #1: `MinerU block.lines` chặt đôi từ/câu giữa dòng (定局, 魁钺, 片火) → khâu theo `。！？；`
        và giữ nguyên danh sách `source_line_ids` để đối chiếu bounding box ảnh quét.
  - #2: Phiên âm Hán-Việt thô đội lốt bản dịch tiếng Việt (`overlap >= 0.70`), lặp lời bình
        qua nhiều dòng liên tiếp, rác giá bìa (`定价`, `188,00元`, `định giá: 188,00 nguyên`).
  - #3a: Nhận diện mảnh thử nghiệm (`q3-first5`, `q3-pages6-15`) và hỗ trợ áp tệp hiệu đính
        `_sua_han.jsonl`.
  - #6: Xếp hạng nguồn sạch `lop_chu > markitdown > ocr+gemma/tesseract` để OCR hỏng không đè bản sạch.
"""
from __future__ import annotations

import json
import logging
import re
import unicodedata
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

# Dấu kết thúc một câu cổ văn (giữ lại cùng câu trước).
_SENTENCE_END_RE = re.compile(r"([。！？；])")
_NOISE_PATTERNS = (
    re.compile(r"定\s*价(?:\s*[:：]\s*|\s+)(?<!\d)\d", re.I),
    re.compile(r"(?<!\d)\d+[.,]\d{2}\s*元"),
    re.compile(
        r"(?:định\s+giá|giá\s+bìa|giá\s+bán|tổng\s+giá)(?:\s*[:：]\s*|\s+)(?<!\d)\d+(?:[.,]\d+)?(?:\s+(?:nguyên|tệ|đồng)\b)?",
        re.I,
    ),
    re.compile(r"\bISBN(?:\s*[:：]\s*|\s+)[\d\-Xx]+", re.I),
    re.compile(r"全套\s*定\s*价|toàn\s+bộ\s+định\s+giá", re.I),
)
_TEST_FRAGMENT_RE = re.compile(
    r"(?:^test-|[-_]first\d+$|[-_]pages?\d+[-_]\d+$|[-_]sample\d*$|[-_]demo\d*$)",
    re.I,
)
_FORTUNE_TELLING_RE = re.compile(
    r"(chắc chắn sẽ|đại gia|giàu nứt vách|chết yểu|không qua khỏi|đoản thọ|bạo tử|tự vẫn|tự sát)",
    re.I,
)
_FORTUNE_DISCLAIMER_RE = re.compile(
    r"(?:không|đừng|tránh|chẳng|cấm)\s+(?:nên\s+)?(?:phán|nói|đoán|kết luận|hứa)[^.?!;]{0,24}$",
    re.I,
)
_SOURCE_PRIORITY = {
    "lop_chu": 3,
    "lop-chu": 3,
    "text_layer": 3,
    "text-layer": 3,
    "markitdown": 2,
    "ocr+gemma": 1,
    "ocr": 1,
    "gemma": 1,
    "tesseract": 1,
    "mineru": 1,
}


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _word_tokens(text: str) -> list[str]:
    clean = _strip_accents((text or "").lower())
    return [w for w in re.findall(r"[a-z0-9]+", clean) if w]


def _safe_int(val: Any) -> int:
    if isinstance(val, bool) or val is None:
        return 0
    if isinstance(val, int):
        return val
    m = re.match(r"^\s*(\d+)", str(val))
    return int(m.group(1)) if m else 0


def _has_fortune_telling(text: str) -> bool:
    for m in _FORTUNE_TELLING_RE.finditer(text or ""):
        prefix = (text or "")[max(0, m.start() - 36):m.start()]
        if _FORTUNE_DISCLAIMER_RE.search(prefix):
            continue
        return True
    return False


def is_noise_line(text: str) -> bool:
    """Phát hiện dòng rác bìa / giá tiền / mã ISBN không phải nội dung sách."""
    s = (text or "").strip()
    if not s:
        return True
    return any(pat.search(s) for pat in _NOISE_PATTERNS)


def is_test_fragment_book(book_id: str) -> bool:
    """Nhận diện mảnh sách cắt ra để thử nghiệm (vd `q3-first5`, `q3-pages6-15`)."""
    return bool(_TEST_FRAGMENT_RE.search((book_id or "").strip()))


def source_priority_rank(extractor: str) -> int:
    """Trả bậc ưu tiên nguồn: `lop_chu`/`text-layer` (3) > `markitdown` (2) > `ocr`/`gemma`/`tesseract` (1) > khác (0)."""
    key = (extractor or "").strip().lower()
    if key in _SOURCE_PRIORITY:
        return _SOURCE_PRIORITY[key]
    if "lop_chu" in key or "lop-chu" in key or "text_layer" in key or "text-layer" in key:
        return 3
    if "markitdown" in key:
        return 2
    if any(tok in key for tok in ("ocr", "gemma", "mineru", "tesseract")):
        return 1
    return 0


def select_cleanest_source(candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Chọn bản sách sạch nhất trong các ứng viên cùng tựa; không để OCR đè `lop_chu`."""
    valid = [c for c in candidates if isinstance(c, dict)]
    if not valid:
        return None
    return max(
        valid,
        key=lambda c: (
            source_priority_rank(
                str(c.get("extractor") or c.get("primaryExtractor") or c.get("source") or "")
            ),
            _safe_int(c.get("total_pages")),
            _safe_int(c.get("chars")),
        ),
    )


def load_errata_jsonl(path: Path) -> list[dict[str, str]]:
    """Đọc tệp hiệu đính `_sua_han.jsonl` (mỗi dòng có `wrong`/`from` và `right`/`to`).

    Dòng JSON lỗi sẽ được ghi cảnh báo kèm số dòng (không nuốt lỗi âm thầm).
    """
    if not path.exists():
        return []
    out: list[dict[str, str]] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError as exc:
            _log.warning("load_errata_jsonl: bỏ qua dòng hỏng %s:%d (%s)", path.name, lineno, type(exc).__name__)
            continue
        if not isinstance(item, dict):
            _log.warning("load_errata_jsonl: bỏ qua dòng không phải dict %s:%d", path.name, lineno)
            continue
        wrong = str(item.get("wrong") or item.get("from") or "").strip()
        right = str(item.get("right") or item.get("to") or "").strip()
        if wrong and right and wrong != right:
            out.append({"wrong": wrong, "right": right})
    return out


def load_sua_han_jsonl(path: Path, *, page_num: int | None = None) -> list[dict[str, Any]]:
    """Đọc tệp hiệu đính `_sua_han.jsonl` theo định dạng thật `{"trang", "may", "nguoi", "quanh"}`
    hoặc định dạng rút gọn `{"wrong"/"from", "right"/"to"}`.

    Nếu truyền `page_num`, chỉ trả về các dòng đúng trang đó (hoặc không ghi `trang`).
    """
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError as exc:
            _log.warning("load_sua_han_jsonl: bỏ qua dòng hỏng %s:%d (%s)", path.name, lineno, type(exc).__name__)
            continue
        if not isinstance(item, dict):
            _log.warning("load_sua_han_jsonl: bỏ qua dòng không phải dict %s:%d", path.name, lineno)
            continue

        trang_raw = item.get("trang")
        trang = _safe_int(trang_raw) if trang_raw is not None and str(trang_raw).strip() != "" else None
        if page_num is not None and trang is not None and trang != page_num:
            continue

        if "may" in item or "nguoi" in item:
            wrong = str(item.get("may") or "")
            right = str(item.get("nguoi") or "")
            quanh = str(item.get("quanh") or "")
        else:
            wrong = str(item.get("wrong") or item.get("from") or "").strip()
            right = str(item.get("right") or item.get("to") or "").strip()
            quanh = str(item.get("quanh") or "")

        if wrong == right:
            continue
        if not wrong and not (quanh and right and f"[{right}]" in quanh):
            continue
        out.append({"trang": trang, "may": wrong, "nguoi": right, "quanh": quanh})
    return out


def _replace_with_context(text: str, entry: dict[str, Any]) -> tuple[str, bool]:
    """Áp 1 hiệu đính `_sua_han` ưu tiên neo ngữ cảnh `quanh` chứa `[nguoi]` để tránh sửa nhầm ký tự 1 chữ."""
    wrong = str(entry.get("may") or "")
    right = str(entry.get("nguoi") or "")
    quanh = str(entry.get("quanh") or "")
    if not text or wrong == right:
        return text, False

    marker = f"[{right}]"
    if quanh and marker in quanh:
        before, _, after = quanh.partition(marker)
        for win in (6, 4, 2):
            pre = before[-win:] if win <= len(before) else before
            suf = after[:win] if win <= len(after) else after
            if not pre and not suf:
                continue
            needle = f"{pre}{wrong}{suf}"
            if needle and needle in text:
                replacement = f"{pre}{right}{suf}"
                return text.replace(needle, replacement, 1), True

    # Cấm thay mù khi chuỗi sai rỗng, khi xóa chữ không neo ngữ cảnh, hoặc chỉ có 1 ký tự.
    if wrong and right and len(wrong) >= 2 and wrong in text:
        return text.replace(wrong, right, 1), True
    return text, False


def apply_sua_han_corrections(
    regions: list[dict[str, Any]],
    errata_entries: list[dict[str, Any]],
    *,
    page_num: int | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Áp các bản vá `_sua_han.jsonl` lên bản sao `regions` (không làm bẩn dữ liệu gốc).

    Trả về `(corrected_regions, applied_count)`.
    """
    applicable = [
        e for e in (errata_entries or [])
        if isinstance(e, dict) and (page_num is None or e.get("trang") is None or _safe_int(e.get("trang")) == page_num)
    ]
    if not applicable:
        return [dict(r) if isinstance(r, dict) else r for r in (regions or [])], 0

    copied: list[dict[str, Any]] = []
    applied_total = 0
    remaining = list(applicable)

    for raw in regions or []:
        if not isinstance(raw, dict):
            continue
        reg = dict(raw)
        if isinstance(raw.get("lines"), list):
            new_lines = []
            for line in raw["lines"]:
                if not isinstance(line, dict):
                    new_lines.append(line)
                    continue
                nl = dict(line)
                field = "source_text" if "source_text" in nl else ("zh" if "zh" in nl else None)
                if field and isinstance(nl.get(field), str) and nl[field]:
                    txt = nl[field]
                    next_remaining = []
                    for entry in remaining:
                        new_txt, hit = _replace_with_context(txt, entry)
                        if hit:
                            txt = new_txt
                            applied_total += 1
                        else:
                            next_remaining.append(entry)
                    remaining = next_remaining
                    nl[field] = txt
                new_lines.append(nl)
            reg["lines"] = new_lines
        else:
            field = "source_text" if "source_text" in reg else ("zh" if "zh" in reg else None)
            if field and isinstance(reg.get(field), str) and reg[field]:
                txt = reg[field]
                next_remaining = []
                for entry in remaining:
                    new_txt, hit = _replace_with_context(txt, entry)
                    if hit:
                        txt = new_txt
                        applied_total += 1
                    else:
                        next_remaining.append(entry)
                remaining = next_remaining
                reg[field] = txt
        copied.append(reg)

    return copied, applied_total


def _apply_errata(text: str, errata: list[dict[str, str]]) -> tuple[str, list[dict[str, str]]]:
    applied: list[dict[str, str]] = []
    cur = text
    for e in errata:
        if e["wrong"] in cur:
            cur = cur.replace(e["wrong"], e["right"])
            applied.append(e)
    return cur, applied


def _make_line_id(region_id: str, idx: int, explicit: Any) -> str:
    s = str(explicit or "").strip()
    return s if s else f"{region_id}-l{idx:03d}"


def reflow_ocr_lines_to_passages(
    regions: list[dict[str, Any]],
    *,
    errata: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Khâu các dòng OCR bị chặt trong `regions` thành câu/đoạn hoàn chỉnh theo `。！？；`.

    Khóa nhóm theo `(region_id, type)` và sinh `auto-###` cho bản ghi thiếu `region_id`
    để không va chạm với `region_id` thật (`r001`, `r002`...).
    """
    rules = errata or []
    grouped: list[tuple[str, str, list[tuple[str, str]]]] = []
    index_by_key: dict[tuple[str, str], int] = {}

    for pos, raw in enumerate(regions or []):
        if not isinstance(raw, dict):
            continue
        explicit_rid = str(raw.get("region_id") or raw.get("regionId") or "").strip()
        rid = explicit_rid if explicit_rid else f"auto-{pos + 1:03d}"
        rtype = str(raw.get("type") or "text")
        key = (rid, rtype)
        if key not in index_by_key:
            index_by_key[key] = len(grouped)
            grouped.append((rid, rtype, []))
        bucket = grouped[index_by_key[key]][2]

        lines = raw.get("lines")
        if isinstance(lines, list):
            for line in lines:
                if not isinstance(line, dict):
                    continue
                txt = str(line.get("source_text") or line.get("zh") or "").strip()
                lid_prefix = rid if rtype == "text" else f"{rid}-{rtype}"
                lid = _make_line_id(lid_prefix, len(bucket) + 1, line.get("line_id") or line.get("lineId"))
                if txt:
                    bucket.append((lid, txt))
        else:
            txt = str(raw.get("source_text") or raw.get("zh") or "").strip()
            lid_prefix = rid if rtype == "text" else f"{rid}-{rtype}"
            lid = _make_line_id(lid_prefix, len(bucket) + 1, raw.get("line_id") or raw.get("lineId"))
            if txt:
                bucket.append((lid, txt))

    passages: list[dict[str, Any]] = []
    dropped_noise = 0
    errata_count = 0
    seq = 0

    for rid, rtype, line_items in grouped:
        clean_items: list[tuple[str, str]] = []
        for lid, txt in line_items:
            if is_noise_line(txt):
                dropped_noise += 1
                continue
            clean_items.append((lid, txt))
        if not clean_items:
            continue

        if rtype == "title":
            merged = "".join(t for _, t in clean_items).strip()
            merged, applied = _apply_errata(merged, rules)
            errata_count += len(applied)
            seq += 1
            passages.append({
                "passage_id": f"{rid}-p{seq:02d}",
                "region_id": rid,
                "type": "title",
                "han_co_text": merged,
                "source_line_ids": [lid for lid, _ in clean_items],
                "applied_errata": applied,
                "merged_line_count": len(clean_items),
            })
            continue

        # Khâu dòng theo dấu kết câu cổ văn nhưng giữ nguyên bản đồ vị trí từng ký tự → line_id
        joined_parts: list[str] = []
        char_owner: list[str] = []
        for lid, txt in clean_items:
            joined_parts.append(txt)
            char_owner.extend([lid] * len(txt))
        full = "".join(joined_parts)

        cursor = 0
        for m in _SENTENCE_END_RE.finditer(full):
            end = m.end()
            piece = full[cursor:end].strip()
            if piece:
                owners = list(dict.fromkeys(char_owner[cursor:end]))
                piece, applied = _apply_errata(piece, rules)
                errata_count += len(applied)
                seq += 1
                passages.append({
                    "passage_id": f"{rid}-p{seq:02d}",
                    "region_id": rid,
                    "type": "sentence",
                    "han_co_text": piece,
                    "source_line_ids": owners,
                    "applied_errata": applied,
                    "merged_line_count": len(owners),
                })
            cursor = end

        if cursor < len(full):
            tail = full[cursor:].strip()
            if tail:
                owners = list(dict.fromkeys(char_owner[cursor:]))
                tail, applied = _apply_errata(tail, rules)
                errata_count += len(applied)
                seq += 1
                passages.append({
                    "passage_id": f"{rid}-p{seq:02d}",
                    "region_id": rid,
                    "type": "fragment",
                    "han_co_text": tail,
                    "source_line_ids": owners,
                    "applied_errata": applied,
                    "merged_line_count": len(owners),
                })

    return {
        "passages": passages,
        "stats": {
            "input_regions": len(grouped),
            "output_passages": len(passages),
            "dropped_noise_count": dropped_noise,
            "errata_applied_count": errata_count,
        },
    }


def measure_transliteration_overlap(candidate_vi: str, han_viet_ref: str) -> float:
    """Đo tỷ lệ từ của bản dịch trùng âm Hán-Việt gốc (0.0 → 1.0)."""
    cand = _word_tokens(candidate_vi)
    ref = set(_word_tokens(han_viet_ref))
    if not cand or not ref:
        return 0.0
    hits = sum(1 for tok in cand if tok in ref)
    return round(hits / len(cand), 3)


def validate_five_layer_passage(
    passage: dict[str, Any],
    *,
    prev_commentary: str = "",
    overlap_threshold: float = 0.70,
) -> dict[str, Any]:
    """Cổng kiểm 0đ LLM chặn phiên âm đội lốt bản dịch, lặp lời bình, rác bìa, cụt câu & tiên tri."""
    vi_text = str(
        passage.get("layer3DichNghiaVi")
        or passage.get("dich_nghia_vi")
        or passage.get("viShownAsMain")
        or ""
    ).strip()
    han_viet = str(
        passage.get("layer2AmHanViet")
        or passage.get("am_han_viet")
        or passage.get("hanVietRef")
        or ""
    ).strip()
    commentary = str(
        passage.get("layer4QuyLuatNgan")
        or passage.get("luanGiai")
        or ""
    ).strip()
    modern = str(passage.get("layer5UngDungHienDai") or "").strip()

    codes: list[str] = []
    overlap = measure_transliteration_overlap(vi_text, han_viet) if (vi_text and han_viet) else 0.0

    if not vi_text:
        codes.append("EMPTY_TRANSLATION")
    elif han_viet and overlap >= overlap_threshold:
        codes.append("TRANSLITERATION_POSING_AS_TRANSLATION")

    if vi_text and is_noise_line(vi_text):
        codes.append("PRICE_OR_BOILERPLATE_NOISE")

    if vi_text and vi_text.endswith((",", "，", "、", ";", "；")):
        codes.append("TRUNCATED_SENTENCE")

    if commentary and prev_commentary and commentary.strip() == prev_commentary.strip():
        codes.append("DUPLICATE_COMMENTARY")

    if any(_has_fortune_telling(part) for part in (vi_text, commentary, modern) if part):
        codes.append("FORTUNE_TELLING_TONE")

    return {
        "ok": len(codes) == 0,
        "codes": codes,
        "transliteration_overlap": overlap,
    }
