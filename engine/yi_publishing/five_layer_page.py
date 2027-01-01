"""Dựng dữ liệu đọc sách 5 lớp cho `/api/yi-publishing/pages/{book_id}/{page_num}`.

Nối 4 nguồn có sẵn trên kho (0đ LLM, thuần Python):
  1. Hiệu đính `_sua_han.jsonl` theo đúng trang trước khi khâu câu.
  2. Bộ khâu câu & cổng chất lượng 5 lớp `semantic_reflow.py`.
  3. 4 đoạn mẫu 5 lớp chuẩn (`fiveLayerReaderPilot`) + bản dịch lại `dich_lai/<book_id>/pNNNN.json`.
  4. Kho Từ điển 4 cột `PUBLIC-DOMAIN` (lọc ĐÚNG trường phái của `book_id` — Iron Rule #3).
"""
from __future__ import annotations

import difflib
import json
import logging
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from .semantic_reflow import (
    apply_sua_han_corrections,
    load_sua_han_jsonl,
    reflow_ocr_lines_to_passages,
    validate_five_layer_passage,
)

_log = logging.getLogger(__name__)

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent
_DEFAULT_DICH_LAI_ROOT = _REPO_ROOT / "data" / "yi_publishing" / "dich_lai"
_PILOT_DIR = _REPO_ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
_PILOT_FILE = _PILOT_DIR / "vong-thu-go-nghen-dich-sach-thu-vien.json"
_LEXICON_FILES = (
    _PILOT_DIR / "trich-thien-tuy-tu-dien-4-cot-full.json",
    _PILOT_DIR / "yi-corpus-w01-lexicon-4-cot.json",
    _PILOT_DIR / "yi-corpus-w02-lexicon-4-cot.json",
    _PILOT_DIR / "yi-corpus-w03-lexicon-4-cot.json",
)

# Chuẩn hóa để so khớp chữ Hán giữa các nguồn (bỏ dấu câu, khoảng trắng, ô vuông thiếu chữ).
_MATCH_STRIP_RE = re.compile(r"[\s。！？；，、,.?!;：:“”\"'‘’（）()\[\]【】《》<>·—–\-…□■◯○]+")

# Bảng quy đổi phổ biến Phồn → Giản bổ sung cho các ký tự hay lệch giữa pilot và OCR.
_EXTRA_TRAD_TO_SIMP = str.maketrans({
    "諸": "诸",
    "惡": "恶",
    "數": "数",
    "前": "前",
    "後": "后",
    "兩": "两",
    "神": "神",
    "謂": "谓",
    "鄰": "邻",
    "撐": "撑",
    "與": "与",
    "謀": "谋",
    "難": "难",
    "鉞": "钺",
    "鈴": "铃",
    "無": "无",
    "傷": "伤",
    "爲": "为",
    "為": "为",
    "貴": "贵",
    "順": "顺",
    "則": "则",
    "氣": "气",
    "勢": "势",
    "極": "极",
    "機": "机",
    "殺": "杀",
    "宮": "宫",
    "陰": "阴",
    "會": "会",
    "祿": "禄",
    "貪": "贪",
    "門": "门",
    "曜": "曜",
    "圍": "围",
    "書": "书",
    "卷": "卷",
    "臺": "台",
    "體": "体",
    "動": "动",
    "靜": "静",
    "變": "变",
    "化": "化",
    "應": "应",
    "當": "当",
    "時": "时",
    "運": "运",
    "命": "命",
    "財": "财",
    "學": "学",
    "問": "问",
    "開": "开",
    "關": "关",
    "見": "见",
    "觀": "观",
    "說": "说",
    "論": "论",
    "傳": "传",
    "記": "记",
    "義": "义",
    "禮": "礼",
    "德": "德",
    "經": "经",
    "緯": "纬",
    "陽": "阳",
    "乾": "乾",
    "坤": "坤",
    "歸": "归",
    "從": "从",
    "達": "达",
    "進": "进",
    "遠": "远",
    "處": "处",
    "實": "实",
    "虛": "虚",
    "轉": "转",
    "輪": "轮",
    "點": "点",
    "條": "条",
    "業": "业",
    "興": "兴",
    "舉": "举",
    "總": "总",
    "斷": "断",
    "定": "定",
    "局": "局",
    "贏": "赢",
    "羸": "羸",
    "廟": "庙",
    "馬": "马",
    "華": "华",
    "節": "节",
    "歲": "岁",
    "龜": "龟",
    "龍": "龙",
    "鳳": "凤",
})


def _resolve_dich_lai_root(dich_lai_root: Path | None = None) -> Path:
    if dich_lai_root is not None:
        return Path(dich_lai_root)
    env_root = os.environ.get("YI_DICH_LAI_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    return _DEFAULT_DICH_LAI_ROOT


def _safe_book_dir(root: Path, book_id: str) -> Path | None:
    bid = (book_id or "").strip()
    if not bid or bid in (".", "..") or "/" in bid or "\\" in bid or ".." in bid:
        return None
    try:
        resolved_root = root.resolve()
        book_dir = (resolved_root / bid)
        resolved_dir = book_dir.resolve()
    except OSError:
        return None
    if resolved_dir.parent != resolved_root or not resolved_dir.is_dir():
        return None
    return resolved_dir


def dich_lai_stats(book_id: str, *, dich_lai_root: Path | None = None) -> tuple[bool, int]:
    """Đếm nhanh số tệp `p*.json` trong `dich_lai/<book_id>/`.

    Trả về `(has_dich_lai, pages_count)`; `(False, 0)` nếu thiếu thư mục.
    """
    root = _resolve_dich_lai_root(dich_lai_root)
    book_dir = _safe_book_dir(root, book_id)
    if book_dir is None:
        return (False, 0)
    try:
        count = sum(1 for p in book_dir.glob("p*.json") if p.is_file())
    except OSError:
        return (False, 0)
    return (count > 0, count)


def resolve_book_schools(book_id: str) -> frozenset[str]:
    """Ánh xạ `book_id` sang tập trường phái hợp lệ (Iron Rule #3: cấm trộn nghĩa chéo phái)."""
    bid = (book_id or "").strip().lower()
    if not bid:
        return frozenset()
    if any(k in bid for k in ("tuvidauso", "tu-vi", "tu_vi", "tuvi", "tvds")):
        return frozenset({"tu_vi"})
    if any(k in bid for k in ("hoang-cuc", "hoang_cuc", "ha-lac", "ha_lac")):
        return frozenset({"ha_lac", "chu_dich"})
    if any(k in bid for k in ("chu-dich", "chu_dich", "kinh-dich", "kinh_dich", "tu-thu", "tu_thu", "dich-hoc")):
        return frozenset({"chu_dich"})
    if any(k in bid for k in ("trich-thien-tuy", "trich_thien_tuy", "bat-tu", "bat_tu", "tu-binh", "tu_binh", "tu-tru", "tam-menh")):
        return frozenset({"bat_tu", "tu_binh"})
    if any(k in bid for k in ("mai-hoa", "mai_hoa")):
        return frozenset({"mai_hoa"})
    if any(k in bid for k in ("luc-hao", "luc_hao")):
        return frozenset({"luc_hao"})
    if any(k in bid for k in ("ky-mon", "ky_mon")):
        return frozenset({"ky_mon"})
    return frozenset()


@lru_cache(maxsize=1)
def _load_lexicon_entries() -> tuple[dict[str, Any], ...]:
    """Nạp toàn bộ mục Từ điển 4 cột `PUBLIC-DOMAIN` từ các tệp thí điểm đã commit."""
    entries: list[dict[str, Any]] = []
    for path in _LEXICON_FILES:
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            _log.warning("five_layer_page: lỗi đọc lexicon %s (%s)", path.name, type(exc).__name__)
            continue
        raw_entries = data.get("entries") if isinstance(data, dict) else None
        if not isinstance(raw_entries, list):
            continue
        for item in raw_entries:
            if not isinstance(item, dict):
                continue
            spdx = str(item.get("licenseSpdx") or data.get("licenseSpdx") or "").strip().upper()
            if spdx != "PUBLIC-DOMAIN":
                continue
            han_co_obj = item.get("hanCo") or {}
            han_thuong_obj = item.get("hanThuong") or {}
            viet_obj = item.get("viet") or {}
            giai_obj = item.get("vietGiaiNghia") or {}
            trad = str(han_co_obj.get("glyphTraditional") or "").strip()
            simp = str(han_co_obj.get("glyphSimplified") or "").strip()
            if not trad and not simp:
                continue
            school_tags = frozenset(
                str(t).strip().lower() for t in (item.get("schoolTags") or []) if str(t).strip()
            )
            viet_label = str(viet_obj.get("hanViet") or "").strip()
            thuan_viet = str(viet_obj.get("thuanVietNgan") or "").strip()
            if viet_label and thuan_viet:
                viet_display = f"{viet_label} ({thuan_viet})"
            else:
                viet_display = viet_label or thuan_viet
            han_thuong = str(han_thuong_obj.get("modernMandarin") or "").strip()
            false_friend = str(han_thuong_obj.get("modernFalseFriendZh") or "").strip()
            if false_friend:
                han_thuong = f"{han_thuong} — Dễ nhầm: {false_friend}" if han_thuong else f"Dễ nhầm: {false_friend}"
            entries.append({
                "id": str(item.get("id") or ""),
                "school_tags": school_tags,
                "trad": trad,
                "simp": simp,
                "han_co": trad or simp,
                "han_thuong": han_thuong,
                "viet": viet_display,
                "giai_nghia": str(giai_obj.get("domainMeaningVi") or "").strip(),
                "source_urn": str(han_co_obj.get("sourceUrn") or "").strip(),
            })
    return tuple(entries)


@lru_cache(maxsize=1)
def _load_trad_to_simp_table() -> dict[int, int]:
    """Dựng bảng đổi ký tự Phồn → Giản từ chính từ điển + bảng bổ sung."""
    mapping: dict[int, int] = dict(_EXTRA_TRAD_TO_SIMP)
    for entry in _load_lexicon_entries():
        trad = entry["trad"]
        simp = entry["simp"]
        if len(trad) == len(simp):
            for ct, cs in zip(trad, simp):
                if ct != cs and ord(ct) not in mapping:
                    mapping[ord(ct)] = ord(cs)
    return mapping


def _norm_han(text: str) -> str:
    if not text:
        return ""
    stripped = _MATCH_STRIP_RE.sub("", text)
    return stripped.translate(_load_trad_to_simp_table())


@lru_cache(maxsize=1)
def _load_pilot_passages() -> tuple[dict[str, Any], ...]:
    """Nạp 4 đoạn mẫu 5 lớp (`fiveLayerReaderPilot`) từ tệp thí điểm."""
    if not _PILOT_FILE.exists():
        return ()
    try:
        data = json.loads(_PILOT_FILE.read_text(encoding="utf-8"))
    except Exception as exc:
        _log.warning("five_layer_page: lỗi đọc pilot %s (%s)", _PILOT_FILE.name, type(exc).__name__)
        return ()
    raw_list = data.get("fiveLayerReaderPilot")
    if not isinstance(raw_list, list):
        return ()
    out: list[dict[str, Any]] = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        pid = str(item.get("passageId") or "").strip()
        if pid.startswith("tvtt-"):
            schools = frozenset({"tu_vi"})
        elif pid.startswith("ttt-"):
            schools = frozenset({"bat_tu", "tu_binh"})
        else:
            schools = frozenset()
        page_match = re.search(r"-p(\d+)-", pid)
        pilot_page = int(page_match.group(1)) if page_match else None
        out.append({
            **item,
            "_schools": schools,
            "_page": pilot_page,
            "_norm_han": _norm_han(str(item.get("layer1HanCo") or "")),
        })
    return tuple(out)


def _load_dich_lai_page(book_dir: Path | None, page_num: int) -> tuple[bool, list[dict[str, Any]]]:
    if book_dir is None:
        return (False, [])
    page_file = book_dir / f"p{page_num:04d}.json"
    if not page_file.exists():
        return (False, [])
    try:
        data = json.loads(page_file.read_text(encoding="utf-8"))
    except Exception as exc:
        _log.warning("five_layer_page: lỗi đọc %s (%s)", page_file.name, type(exc).__name__)
        return (False, [])
    doan = data.get("doan") if isinstance(data, dict) else None
    if not isinstance(doan, list):
        return (False, [])
    return (True, [d for d in doan if isinstance(d, dict)])


def _is_strong_han_match(a: str, b: str, *, min_ratio: float = 0.65, min_sub_len: int = 6) -> tuple[bool, float]:
    """So khớp có kiểm soát giữa 2 đoạn chữ Hán (chặn khớp giả tập ký tự rải rác)."""
    if not a or not b:
        return (False, 0.0)
    if a == b:
        return (True, 1.0)
    short_len = min(len(a), len(b))
    long_len = max(len(a), len(b))
    len_ratio = short_len / long_len
    if a in b or b in a:
        if len_ratio >= 0.45 or short_len >= min_sub_len:
            return (True, round(0.85 + len_ratio * 0.14, 4))
    seq_ratio = difflib.SequenceMatcher(None, a, b).ratio()
    if seq_ratio >= min_ratio:
        return (True, round(seq_ratio, 4))
    return (False, round(seq_ratio, 4))


def _match_pilot(
    passage_norm: str,
    book_schools: frozenset[str],
    page_num: int,
) -> dict[str, Any] | None:
    if not passage_norm or len(passage_norm) < 4:
        return None
    best: dict[str, Any] | None = None
    best_score = 0.0
    for p in _load_pilot_passages():
        p_schools = p["_schools"]
        # Fail-closed (Iron Rule #3): sách không rõ trường phái không được mượn pilot phái khác.
        if not book_schools or not p_schools or not (book_schools & p_schools):
            continue
        p_norm = p["_norm_han"]
        if not p_norm:
            continue
        matched, score = _is_strong_han_match(passage_norm, p_norm)
        if matched and score > best_score:
            if p["_page"] == page_num or (passage_norm in p_norm or p_norm in passage_norm):
                best_score = score
                best = p
    return best


def _match_dich_lai(passage_norm: str, doan_list: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not passage_norm or not doan_list:
        return None
    best: dict[str, Any] | None = None
    best_score = 0.0
    for d in doan_list:
        zh = str(d.get("zh") or "").strip()
        vi = str(d.get("vi") or "").strip()
        if not zh or not vi:
            continue
        d_norm = _norm_han(zh)
        if not d_norm:
            continue
        matched, score = _is_strong_han_match(passage_norm, d_norm)
        if matched and score > best_score:
            best_score = score
            best = d
    return best


def _collect_legacy_translations(regions: list[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Tạo bảng tra bản dịch dòng cũ theo `line_id` và `region_id`."""
    by_line: dict[str, dict[str, Any]] = {}
    by_region: dict[str, dict[str, Any]] = {}
    for raw in regions or []:
        if not isinstance(raw, dict):
            continue
        rid = str(raw.get("region_id") or raw.get("regionId") or "").strip()
        reg_trans = raw.get("region_translation")
        if rid and isinstance(reg_trans, dict) and str(reg_trans.get("text_vi") or "").strip():
            by_region[rid] = reg_trans
        for line in raw.get("lines") or []:
            if not isinstance(line, dict):
                continue
            lid = str(line.get("line_id") or line.get("lineId") or "").strip()
            if not lid:
                continue
            trans = line.get("translation")
            vi = ""
            hv = str(line.get("han_viet") or line.get("hanVietRef") or "").strip()
            if isinstance(trans, dict):
                vi = str(trans.get("text_vi") or "").strip()
                hv = hv or str(trans.get("han_viet") or trans.get("hanVietRef") or "").strip()
            elif isinstance(trans, str):
                vi = trans.strip()
            if not vi:
                vi = str(line.get("viShownAsMain") or line.get("vi") or "").strip()
            if vi or hv:
                by_line[lid] = {"text_vi": vi, "han_viet": hv}
    return by_line, by_region


def _match_lexicon_terms(
    han_text: str,
    book_schools: frozenset[str],
    pilot_terms: list[dict[str, Any]] | None = None,
) -> list[dict[str, str]]:
    """Đối sánh chữ Hán trong câu với kho Từ điển 4 cột `PUBLIC-DOMAIN` đúng trường phái."""
    matched: list[dict[str, str]] = []
    seen_keys: set[str] = set()

    # Giữ thuật ngữ đã biên tập từ pilot trước (nếu có).
    for pt in pilot_terms or []:
        if not isinstance(pt, dict):
            continue
        han_co = str(pt.get("hanCo") or pt.get("han_co") or "").strip()
        if not han_co:
            continue
        key = _norm_han(han_co) or han_co
        if key in seen_keys:
            continue
        seen_keys.add(key)
        matched.append({
            "han_co": han_co,
            "han_thuong": str(pt.get("hanThuong") or pt.get("han_thuong") or "").strip(),
            "viet": str(pt.get("viet") or "").strip(),
            "giai_nghia": str(pt.get("giaiNghia") or pt.get("giai_nghia") or "").strip(),
            "source_urn": str(pt.get("sourceUrn") or pt.get("source_urn") or "").strip(),
        })

    if not han_text or not book_schools:
        return matched

    norm_sentence = _norm_han(han_text)
    for entry in _load_lexicon_entries():
        if not (entry["school_tags"] & book_schools):
            continue
        trad = entry["trad"]
        simp = entry["simp"]
        # Chỉ tự động khớp từ >= 2 ký tự để tránh dương tính giả trên chữ đơn phổ thông.
        if max(len(trad), len(simp)) < 2:
            continue
        hit = (
            (trad and len(trad) >= 2 and trad in han_text)
            or (simp and len(simp) >= 2 and simp in han_text)
            or (len(_norm_han(trad)) >= 2 and _norm_han(trad) in norm_sentence)
        )
        if not hit:
            continue
        dedupe_key = entry["source_urn"] or _norm_han(entry["han_co"])
        if dedupe_key in seen_keys:
            continue
        norm_key = _norm_han(entry["han_co"])
        if norm_key in seen_keys:
            continue
        seen_keys.add(dedupe_key)
        seen_keys.add(norm_key)
        matched.append({
            "han_co": entry["han_co"],
            "han_thuong": entry["han_thuong"],
            "viet": entry["viet"],
            "giai_nghia": entry["giai_nghia"],
            "source_urn": entry["source_urn"],
        })
    return matched


def build_five_layer_page(
    book_id: str,
    page_num: int,
    regions: list[dict[str, Any]],
    *,
    dich_lai_root: Path | None = None,
) -> dict[str, Any]:
    """Dựng cấu trúc đọc 5 lớp cho một trang sách (tái dùng `semantic_reflow.py`)."""
    root = _resolve_dich_lai_root(dich_lai_root)
    book_dir = _safe_book_dir(root, book_id)
    book_schools = resolve_book_schools(book_id)

    # 1. Áp hiệu đính `_sua_han.jsonl` đúng `page_num` trước khi khâu câu.
    sua_han_applied = 0
    corrected_regions = regions or []
    if book_dir is not None:
        sua_han_file = book_dir / "_sua_han.jsonl"
        errata_entries = load_sua_han_jsonl(sua_han_file, page_num=page_num)
        if errata_entries:
            corrected_regions, sua_han_applied = apply_sua_han_corrections(
                corrected_regions, errata_entries, page_num=page_num
            )

    # 2. Khâu câu từ dòng OCR đã hiệu đính, giữ `source_line_ids` và `region_id`.
    reflowed = reflow_ocr_lines_to_passages(corrected_regions)
    raw_passages = reflowed["passages"]

    # 3. Nạp `dich_lai` (nếu có) và bảng dịch cũ theo dòng/region.
    dich_lai_available, doan_list = _load_dich_lai_page(book_dir, page_num)
    legacy_by_line, legacy_by_region = _collect_legacy_translations(corrected_regions)

    passages_out: list[dict[str, Any]] = []
    clean_count = 0
    translit_warnings = 0
    prev_rule = ""
    prev_pilot_id = ""

    for p in raw_passages:
        han_text = str(p.get("han_co_text") or "").strip()
        p_norm = _norm_han(han_text)
        line_ids = list(p.get("source_line_ids") or [])
        region_id = str(p.get("region_id") or "")

        # Ưu tiên ghép bản dịch: (1) pilot 5 lớp, (2) dich_lai pNNNN.json, (3) dịch dòng cũ.
        pilot = _match_pilot(p_norm, book_schools, page_num)
        cur_pilot_id = str(pilot.get("passageId") or "") if pilot is not None else ""
        translation_source = "none"
        vi_text = ""
        han_viet_ref = ""
        layer4_rule = ""
        layer5_modern = ""
        pilot_terms: list[dict[str, Any]] = []

        if pilot is not None:
            translation_source = "pilot"
            vi_text = str(pilot.get("layer3DichNghiaVi") or "").strip()
            han_viet_ref = str(pilot.get("layer2AmHanViet") or "").strip()
            layer4_rule = str(pilot.get("layer4QuyLuatNgan") or "").strip()
            layer5_modern = str(pilot.get("layer5UngDungHienDai") or "").strip()
            pilot_terms = list(pilot.get("layer4Terms") or [])
        else:
            dl_hit = _match_dich_lai(p_norm, doan_list) if dich_lai_available else None
            if dl_hit is not None:
                translation_source = "dich_lai"
                vi_text = str(dl_hit.get("vi") or "").strip()
                han_viet_ref = str(dl_hit.get("han_viet") or dl_hit.get("am_han_viet") or "").strip()
            else:
                legacy_parts: list[str] = []
                hv_parts: list[str] = []
                for lid in line_ids:
                    item = legacy_by_line.get(lid)
                    if item:
                        if item["text_vi"]:
                            legacy_parts.append(item["text_vi"])
                        if item["han_viet"]:
                            hv_parts.append(item["han_viet"])
                if not legacy_parts and region_id in legacy_by_region:
                    reg_vi = str(legacy_by_region[region_id].get("text_vi") or "").strip()
                    if reg_vi:
                        legacy_parts.append(reg_vi)
                if legacy_parts:
                    translation_source = "legacy"
                    vi_text = " ".join(legacy_parts).strip()
                if hv_parts:
                    han_viet_ref = " ".join(hv_parts).strip()

        # 4. Cổng kiểm chất lượng 5 lớp.
        # Không báo lặp lời bình khi nhiều câu tách ra cùng thuộc 1 đoạn mẫu pilot.
        effective_prev_rule = "" if (cur_pilot_id and cur_pilot_id == prev_pilot_id) else prev_rule
        val = validate_five_layer_passage(
            {
                "layer3DichNghiaVi": vi_text,
                "layer2AmHanViet": han_viet_ref,
                "layer4QuyLuatNgan": layer4_rule,
                "layer5UngDungHienDai": layer5_modern,
            },
            prev_commentary=effective_prev_rule,
        )
        if layer4_rule:
            prev_rule = layer4_rule
            prev_pilot_id = cur_pilot_id

        is_translit = "TRANSLITERATION_POSING_AS_TRANSLATION" in val["codes"]
        is_clean = bool(val["ok"])
        if is_clean:
            clean_count += 1
        if is_translit:
            translit_warnings += 1

        # 5. Đối sánh Từ điển 4 cột `PUBLIC-DOMAIN` đúng trường phái.
        layer4_terms = _match_lexicon_terms(han_text, book_schools, pilot_terms=pilot_terms)

        passages_out.append({
            "passage_id": p.get("passage_id"),
            "region_id": region_id,
            "type": p.get("type"),
            "source_line_ids": line_ids,
            "han_co_text": han_text,
            "am_han_viet": han_viet_ref,
            "vi_text": vi_text,
            "translation_source": translation_source,
            "layer4_terms": layer4_terms,
            "layer4_rule": layer4_rule,
            "layer5_modern": layer5_modern,
            "is_transliteration_only": is_translit,
            "transliteration_overlap": val["transliteration_overlap"],
            "quality_codes": val["codes"],
            "is_clean_translation": is_clean,
        })

    return {
        "passages": passages_out,
        "dich_lai_available": dich_lai_available,
        "sua_han_applied": sua_han_applied,
        "summary": {
            "total_passages": len(passages_out),
            "clean_passages": clean_count,
            "transliteration_warnings": translit_warnings,
        },
    }
