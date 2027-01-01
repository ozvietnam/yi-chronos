# -*- coding: utf-8 -*-
"""Nghiên cứu chuyên sâu 0-LLM cho Tháp 12 Tầng (Mốc 3 Chặng 6).

Cung cấp 3 năng lực chỉ-đọc, 100% `PUBLIC-DOMAIN` (fail-closed):
1. `search_lexicon_4col`: gộp & khử trùng toàn bộ từ điển 4 cột từ `corpus_waves` (`W01..W04`)
   và `lexicon_4col` của `get_merged_monographs()` (`W00..W05`), tìm kiếm tức thì theo chữ Hán
   (phồn/giản), âm Hán-Việt có/không dấu, nghĩa Việt và lọc trường phái.
2. `build_debate_graph`: dựng đồ thị mạch lập luận từ `discourse_claims × discourse_edges`,
   nút bối cảnh học giả (`author_context`) và trích dẫn gốc; nếu chuyên khảo chưa khai cạnh
   tường minh thì suy tuyến tính an toàn và gắn cờ `inferred: True` (không bịa luận điểm).
3. `render_monograph_pdf`: xuất PDF kiểu sách nghiên cứu Sơn Mài / Giấy Dó qua WeasyPrint
   (import lười, thoát HTML 100%, chặn mọi tài nguyên ngoài qua `url_fetcher`).
"""
from __future__ import annotations

import copy
import errno
import hashlib
import html
import inspect
import logging
import os
import re
import stat
import tempfile
import threading
import unicodedata
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Sequence

from engine.yi_lexicon.corpus_waves import DEFAULT_CORPUS_DIR, load_wave_lexicon
from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
from engine.yi_wiki.strata12_packs import DEFAULT_PACKS_DIR, get_merged_monographs, get_monograph_detail

logger = logging.getLogger(__name__)
MAX_QUERY_LEN = 120
MAX_LIMIT = 100
MIN_LIMIT = 1
MAX_DISK_CACHE_FILES = 200
MAX_DISK_CACHE_BYTES = 160 * 1024 * 1024
_PDF_TEMPLATE_VERSION = "v2"


def _compute_pdf_renderer_digest() -> str:
    """Băm SHA-256 nội dung bộ dựng PDF + bộ lọc công khai để tự vô hiệu cache cũ khi đổi mã."""
    h = hashlib.sha256()
    here = Path(__file__).resolve()
    for p in (here, here.parents[2] / "api" / "wiki_strata12.py"):
        h.update(p.name.encode("utf-8"))
        try:
            h.update(p.read_bytes())
        except OSError:
            h.update(b"<missing>")
    return h.hexdigest()[:12]


_PDF_RENDERER_DIGEST = _compute_pdf_renderer_digest()
_SAFE_SLUG_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,127}$")
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_CSS_URL_RE = re.compile(r"url\s*\(([^)]*)\)", re.IGNORECASE)
_SVG_NS_URI = "http://www.w3.org/2000/svg"
ET.register_namespace("", _SVG_NS_URI)
# BoundedSemaphore(1) tuần tự hóa render PDF để bảo vệ singleton FontConfiguration (PangoFcFontMap không thread-safe).
_PDF_RENDER_SEMAPHORE = threading.BoundedSemaphore(1)
_PDF_FONT_CONFIG_LOCK = threading.Lock()
_PDF_FONT_CONFIG: Any | None = None
_SAFE_SVG_TAGS = frozenset(
    {
        "svg",
        "g",
        "rect",
        "circle",
        "ellipse",
        "line",
        "path",
        "polyline",
        "polygon",
        "text",
        "tspan",
        "defs",
        "marker",
        "title",
        "desc",
    }
)
_EXTRA_SCHOOL_LABELS_VI: Mapping[str, str] = {
    "than_so": "Thần Số (Cổ học số lý)",
    "trach_nhat": "Trạch Nhật (Chọn ngày)",
    "dai_luc_nham": "Đại Lục Nhâm (Tam Thức)",
    "thai_at": "Thái Ất Thần Số (Tam Thức)",
}
_CHAR_ETYMOLOGY_PACK_NAME = "pack_tu_dien_luc_thu_hu_tu.json"
_LUC_THU_LABELS_FALLBACK: Mapping[str, str] = {
    "TUONG_HINH": "Tượng hình",
    "CHI_SU": "Chỉ sự",
    "HOI_Y": "Hội ý",
    "HINH_THANH": "Hình thanh",
    "CHUYEN_CHU": "Chuyển chú",
    "GIA_TA": "Giả tá",
}


def _load_char_etymology_module() -> Any | None:
    """Nạp mềm `engine.yi_wiki.char_etymology` (xanh CI độc lập cả trước lẫn sau khi PR #222 gộp)."""
    try:
        from engine.yi_wiki import char_etymology as mod  # type: ignore[import-not-found]
        return mod
    except ImportError:
        return None


def _load_classical_particles_160_module() -> Any | None:
    """Nạp mềm `engine.yi_wiki.classical_particles_160` (trọn 160 hư từ *Kinh Truyện Thích Từ*)."""
    try:
        from engine.yi_wiki import classical_particles_160 as mod  # type: ignore[import-not-found]
        return mod
    except ImportError:
        return None


def _load_shuowen_15vols_module() -> Any | None:
    """Nạp mềm `engine.yi_wiki.shuowen_15vols` (15 quyển & 540 bộ thủ *Thuyết Văn Giải Tự*)."""
    try:
        from engine.yi_wiki import shuowen_15vols as mod  # type: ignore[import-not-found]
        return mod
    except ImportError:
        return None


def _normalize_etymology_rows(raw_rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Chuẩn hóa đầu ra `to_lexicon_4col_rows()` sang đúng lược đồ từ điển 4 cột `PUBLIC-DOMAIN`."""
    out: list[dict[str, Any]] = []
    for raw in raw_rows:
        if not isinstance(raw, Mapping):
            continue
        if not _is_public_domain(raw.get("source_license_spdx")):
            continue
        han_co = str(raw.get("han_co") or "").strip()
        han_viet = str(raw.get("viet_han_viet") or "").strip()
        if not han_co and not han_viet:
            continue
        schools_raw = raw.get("schools")
        if isinstance(schools_raw, Sequence) and not isinstance(schools_raw, (str, bytes)) and schools_raw:
            school = str(schools_raw[0] or raw.get("school") or "chung").strip().lower() or "chung"
        else:
            school = str(raw.get("school") or "chung").strip().lower() or "chung"
        luc_thu = str(raw.get("luc_thu") or "").strip().upper()
        out.append(
            {
                "id": str(raw.get("id") or f"luc-thu:{han_co}").strip(),
                "han_co": han_co,
                "han_co_gian": str(raw.get("han_co_gian") or han_co).strip(),
                "han_thuong": str(raw.get("han_thuong") or "").strip(),
                "viet_han_viet": han_viet,
                "thuan_viet_ngan": str(raw.get("thuan_viet_ngan") or "").strip(),
                "viet_giai_nghia": str(raw.get("viet_giai_nghia") or "").strip(),
                "false_friend_vi": str(raw.get("false_friend_vi") or "").strip(),
                "false_friend_zh": str(raw.get("false_friend_zh") or "").strip(),
                "modern_bridge_vi": str(raw.get("modern_bridge_vi") or "").strip(),
                "school": school,
                "school_label_vi": _school_label_vi(school),
                "luc_thu": luc_thu,
                "luc_thu_label_vi": _LUC_THU_LABELS_FALLBACK.get(luc_thu, luc_thu),
                "source_license_spdx": "PUBLIC-DOMAIN",
                "source_urn": _safe_http_url_text(raw.get("source_urn")) or str(raw.get("source_urn") or "").strip(),
                "source_quote_zh": str(raw.get("source_quote_zh") or "").strip(),
                "source_origin": str(raw.get("source_origin") or "").strip(),
                "origin_kind": str(raw.get("origin_kind") or "char_etymology_luc_thu").strip(),
                "waves": [str(w).strip() for w in (raw.get("waves") or ()) if str(w).strip()],
                "monograph_slugs": [],
            }
        )
    return out


def lookup_char_etymology_safe(text_or_char: str, *, limit: int = 8) -> list[dict[str, Any]]:
    """Tra cứu chữ đơn Lục Thư an toàn (`0-LLM`, trả `[]` nếu PR #222 chưa gộp)."""
    mod = _load_char_etymology_module()
    if mod is None or not text_or_char:
        return []
    safe_limit = max(1, min(int(limit), 24))
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    labels = getattr(mod, "LUC_THU_LABELS_VI", _LUC_THU_LABELS_FALLBACK)
    lookup_fn = getattr(mod, "lookup_character_etymology", None)
    pack_fn = getattr(mod, "load_char_etymology_pack", None)
    char_map: dict[str, Mapping[str, Any]] | None = None
    if callable(pack_fn):
        try:
            pack = pack_fn()
            char_map = {}
            for e in (pack.get("characters") or ()) if isinstance(pack, Mapping) else ():
                if not isinstance(e, Mapping):
                    continue
                for k in ("char", "simplifiedChar"):
                    val = str(e.get(k) or "").strip()
                    if val and val not in char_map:
                        char_map[val] = e
        except (OSError, ValueError, FileNotFoundError):
            return []
    elif not callable(lookup_fn):
        return []
    for ch in str(text_or_char):
        if ch in seen or not _CJK_RE.match(ch):
            continue
        seen.add(ch)
        if char_map is not None:
            entry = char_map.get(ch)
        else:
            try:
                entry = lookup_fn(ch)
            except (OSError, ValueError, FileNotFoundError):
                return []
        if not isinstance(entry, Mapping):
            continue
        if not _is_public_domain(entry.get("sourceLicenseSpdx")):
            continue
        lt = str(entry.get("lucThu") or "").strip().upper()
        shifts_raw = entry.get("eraOrSchoolShifts")
        shifts = [str(s).strip() for s in (shifts_raw or ()) if str(s).strip()] if isinstance(shifts_raw, Sequence) and not isinstance(shifts_raw, (str, bytes)) else []
        out.append(
            {
                "char": str(entry.get("char") or ch).strip(),
                "simplifiedChar": str(entry.get("simplifiedChar") or ch).strip(),
                "hanViet": str(entry.get("hanViet") or "").strip(),
                "radical": str(entry.get("radical") or "").strip(),
                "lucThu": lt,
                "lucThuLabelVi": str(labels.get(lt, lt)),
                "etymologySource": str(entry.get("etymologySource") or "").strip(),
                "ancientCoreSenseVi": str(entry.get("ancientCoreSenseVi") or "").strip(),
                "eraOrSchoolShifts": shifts,
                "modernFalseFriendVi": str(entry.get("modernFalseFriendVi") or "").strip(),
                "sourceUrl": _safe_http_url_text(entry.get("sourceUrl")),
                "sourceLicenseSpdx": "PUBLIC-DOMAIN",
            }
        )
        if len(out) >= safe_limit:
            break
    return out


def extract_particles_safe(han_text: str) -> list[dict[str, Any]]:
    """Tách hư từ bẻ mệnh đề cổ văn an toàn (`0-LLM`, gộp 36 AST lõi + bổ sung 160 *Kinh Truyện Thích Từ*)."""
    mod = _load_char_etymology_module()
    if mod is None or not han_text:
        return []
    fn = getattr(mod, "extract_classical_particle_operators", None)
    if not callable(fn):
        return []
    try:
        hits = fn(str(han_text))
    except (OSError, ValueError):
        return []
    merged = [dict(h) for h in (hits or ()) if isinstance(h, Mapping)]
    # Chỉ bổ sung 160 mục *Kinh Truyện Thích Từ* khi đang nạp mô-đun thật (giữ cô lập unit-test giả lập).
    if hasattr(mod, "DEFAULT_CHAR_ETYMOLOGY_PACK_PATH"):
        mod160 = _load_classical_particles_160_module()
        ext_fn = getattr(mod160, "extract_particles_160", None) if mod160 is not None else None
        if callable(ext_fn):
            try:
                extra_hits = ext_fn(str(han_text))
            except (OSError, ValueError):
                extra_hits = []
            seen_spans = {(h.get("index"), h.get("token")) for h in merged}
            taken_spans: set[int] = set()
            for h in merged:
                hidx = h.get("index")
                htok = str(h.get("token") or "")
                if isinstance(hidx, int):
                    for pos in range(hidx, hidx + max(1, len(htok))):
                        taken_spans.add(pos)
            for eh in extra_hits or ():
                if not isinstance(eh, Mapping):
                    continue
                eidx = eh.get("index")
                etok = str(eh.get("token") or "")
                if not isinstance(eidx, int) or (eidx, etok) in seen_spans:
                    continue
                if any(pos in taken_spans for pos in range(eidx, eidx + max(1, len(etok)))):
                    continue
                merged.append(dict(eh))
                seen_spans.add((eidx, etok))
                for pos in range(eidx, eidx + max(1, len(etok))):
                    taken_spans.add(pos)
            merged.sort(key=lambda h: int(h.get("index") or 0))
    return merged


def list_kinh_truyen_160_safe(
    *,
    q: str = "",
    volume: str = "",
    operator: str = "",
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """Tra cứu an toàn trọn bộ 160 hư từ *Kinh Truyện Thích Từ* (`0-LLM`)."""
    mod160 = _load_classical_particles_160_module()
    if mod160 is None or not callable(getattr(mod160, "list_particles_160", None)):
        return {"catalog_total": 0, "total": 0, "offset": 0, "limit": limit, "items": []}
    return mod160.list_particles_160(q=q, volume=volume, operator=operator, limit=limit, offset=offset)


def get_shuowen_overview_safe() -> dict[str, Any]:
    """Tổng quan 15 quyển & 540 bộ thủ *Thuyết Văn Giải Tự* (`0-LLM`)."""
    mod_sw = _load_shuowen_15vols_module()
    if mod_sw is None or not callable(getattr(mod_sw, "get_shuowen_overview", None)):
        return {"volumes_total": 0, "radicals_total": 0, "entries_total": 0, "volumes": [], "luc_thu_postface": {}}
    return mod_sw.get_shuowen_overview()


def search_shuowen_safe(
    *,
    q: str = "",
    volume: int | None = None,
    radical: str = "",
    limit: int = 40,
    offset: int = 0,
) -> dict[str, Any]:
    """Tra cứu 0-LLM trên 540 bộ thủ & ~9.823 mục chữ *Thuyết Văn Giải Tự*."""
    mod_sw = _load_shuowen_15vols_module()
    if mod_sw is None or not callable(getattr(mod_sw, "search_shuowen", None)):
        return {"radicals_total_catalog": 0, "entries_total_catalog": 0, "radicals": [], "entries": []}
    return mod_sw.search_shuowen(q=q, volume=volume, radical=radical, limit=limit, offset=offset)
_FONT_SERIF_STACK = (
    '"Georgia", "Noto Serif", "Times New Roman", "Songti TC", "Songti SC", '
    '"Noto Serif CJK TC", "Noto Serif CJK SC", "PingFang TC", "Arial Unicode MS", serif'
)
_FONT_SANS_STACK = (
    '"Avenir Next", "Noto Sans", "Helvetica Neue", "Arial", "Heiti TC", '
    '"PingFang TC", "Noto Sans CJK TC", "Noto Sans CJK SC", "Arial Unicode MS", sans-serif'
)


def _fold_vi(text: Any) -> str:
    """Chuẩn hóa chữ thường, bỏ dấu tiếng Việt (gồm đ/Đ) và thu gọn khoảng trắng."""
    if text is None:
        return ""
    raw = str(text).strip().lower().replace("đ", "d").replace("Đ", "d")
    if not raw:
        return ""
    decomposed = unicodedata.normalize("NFD", raw)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.split())


def _norm_lower(text: Any) -> str:
    if text is None:
        return ""
    return " ".join(unicodedata.normalize("NFC", str(text)).strip().lower().split())


def _is_public_domain(spdx: Any) -> bool:
    """Fail-closed: chỉ chấp nhận đúng `PUBLIC-DOMAIN` sạch thương mại."""
    return isinstance(spdx, str) and spdx.strip().upper() == "PUBLIC-DOMAIN"


def _row_license_allowed(row: Mapping[str, Any]) -> bool:
    """Fail-closed: chỉ kế thừa giấy phép chuyên khảo khi cả hai khóa đều vắng hoặc đều `None`."""
    present_vals = [
        row[k] for k in ("source_license_spdx", "licenseSpdx") if k in row and row[k] is not None
    ]
    if not present_vals:
        return True
    return all(_is_public_domain(v) for v in present_vals)


def _is_safe_slug(slug: Any) -> bool:
    return isinstance(slug, str) and bool(_SAFE_SLUG_RE.fullmatch(slug))


def _school_label_vi(school: str) -> str:
    if school in SCHOOL_PROJECTION_REGISTRY:
        return str(SCHOOL_PROJECTION_REGISTRY[school]["label_vi"])
    return _EXTRA_SCHOOL_LABELS_VI.get(school, school)


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def _css_str(val: Any) -> str:
    """Làm sạch chuỗi trước khi đặt trong `content: "..."` của CSS `@page`."""
    cleaned = str(val or "").replace("\\", "").replace('"', "").replace("\r", " ").replace("\n", " ")
    return html.escape(" ".join(cleaned.split())[:80], quote=True)


def _safe_http_url_text(url: Any) -> str:
    """Chỉ giữ URL dạng http(s) để tránh hiển thị scheme nguy hiểm (`javascript:`, `file:`)."""
    raw = str(url or "").strip()
    if raw.lower().startswith(("https://", "http://")):
        return raw
    return ""


def _dir_sig(directory: Path, pattern: str) -> tuple[tuple[str, int, int], ...]:
    if not directory.exists():
        return ()
    rows: list[tuple[str, int, int]] = []
    for path in sorted(directory.glob(pattern)):
        try:
            st = path.stat()
        except OSError:
            continue
        rows.append((path.name, st.st_mtime_ns, st.st_size))
    return tuple(rows)


def _append_unique(target: list[str], value: str) -> None:
    v = value.strip()
    if v and v not in target:
        target.append(v)


def _normalize_wave_entry(raw: Mapping[str, Any]) -> list[dict[str, Any]]:
    lic = raw.get("licenseSpdx")
    if not _is_public_domain(lic):
        return []
    han_co = raw.get("hanCo") if isinstance(raw.get("hanCo"), Mapping) else {}
    han_thuong = raw.get("hanThuong") if isinstance(raw.get("hanThuong"), Mapping) else {}
    viet = raw.get("viet") if isinstance(raw.get("viet"), Mapping) else {}
    viet_giai = raw.get("vietGiaiNghia") if isinstance(raw.get("vietGiaiNghia"), Mapping) else {}

    glyph_trad = str(han_co.get("glyphTraditional") or "").strip()
    glyph_simp = str(han_co.get("glyphSimplified") or "").strip()
    primary_glyph = glyph_trad or glyph_simp
    han_viet = str(viet.get("hanViet") or "").strip()
    if not primary_glyph and not han_viet:
        return []

    schools_raw = raw.get("schoolTags")
    schools = [str(s).strip().lower() for s in (schools_raw or ()) if str(s).strip()]
    if not schools:
        schools = ["chung"]

    waves_raw = raw.get("waves")
    waves = [str(w).strip() for w in (waves_raw or ()) if str(w).strip()]
    single_wave = str(raw.get("wave") or "").strip()
    if single_wave and single_wave not in waves:
        waves.append(single_wave)

    out: list[dict[str, Any]] = []
    for school in schools:
        base_id = str(raw.get("id") or f"wave-{school}-{_fold_vi(han_viet)}").strip()
        out.append(
            {
                "id": base_id if len(schools) == 1 else f"{base_id}:{school}",
                "han_co": primary_glyph,
                "han_co_gian": glyph_simp or primary_glyph,
                "han_thuong": str(han_thuong.get("modernMandarin") or "").strip(),
                "viet_han_viet": han_viet,
                "thuan_viet_ngan": str(viet.get("thuanVietNgan") or "").strip(),
                "viet_giai_nghia": str(viet_giai.get("domainMeaningVi") or "").strip(),
                "false_friend_vi": str(viet_giai.get("falseFriendVi") or "").strip(),
                "false_friend_zh": str(han_thuong.get("modernFalseFriendZh") or "").strip(),
                "modern_bridge_vi": str(viet_giai.get("modernMechanismBridgeVi") or "").strip(),
                "school": school,
                "school_label_vi": _school_label_vi(school),
                "source_license_spdx": "PUBLIC-DOMAIN",
                "source_urn": str(han_co.get("sourceUrn") or "").strip(),
                "source_quote_zh": str(han_co.get("sourceQuote") or "").strip(),
                "source_origin": str(han_co.get("sourceOrigin") or "").strip(),
                "origin_kind": "corpus_wave",
                "waves": list(waves),
                "monograph_slugs": [],
            }
        )
    return out


def _normalize_mono_rows(mono: Mapping[str, Any]) -> list[dict[str, Any]]:
    mono_lic = mono.get("source_license_spdx")
    if not _is_public_domain(mono_lic):
        return []
    slug = str(mono.get("slug") or "").strip()
    school = str(mono.get("school") or "chung").strip().lower() or "chung"
    title_zh = str(mono.get("title_zh") or "").strip()
    mono_urn = str(mono.get("cts_urn") or "").strip()
    mono_quote = str(mono.get("source_quote_zh") or "").strip()

    out: list[dict[str, Any]] = []
    for idx, row in enumerate(mono.get("lexicon_4col") or ()):
        if not isinstance(row, Mapping):
            continue
        if not _row_license_allowed(row):
            continue
        han_co = str(row.get("han_co") or "").strip()
        han_viet = str(row.get("viet_han_viet") or "").strip()
        if not han_co and not han_viet:
            continue
        out.append(
            {
                "id": f"mono:{slug}:{idx}",
                "han_co": han_co,
                "han_co_gian": han_co,
                "han_thuong": str(row.get("han_thuong") or "").strip(),
                "viet_han_viet": han_viet,
                "thuan_viet_ngan": "",
                "viet_giai_nghia": str(row.get("viet_giai_nghia") or "").strip(),
                "false_friend_vi": "",
                "false_friend_zh": "",
                "modern_bridge_vi": "",
                "school": school,
                "school_label_vi": _school_label_vi(school),
                "source_license_spdx": "PUBLIC-DOMAIN",
                "source_urn": str(row.get("source_urn") or mono_urn).strip(),
                "source_quote_zh": str(row.get("source_quote_zh") or mono_quote).strip(),
                "source_origin": title_zh or slug,
                "origin_kind": "monograph",
                "waves": [],
                "monograph_slugs": [slug] if slug else [],
            }
        )
    return out


def _merge_lexicon_row(target: dict[str, Any], incoming: dict[str, Any]) -> None:
    if target["origin_kind"] != incoming["origin_kind"]:
        target["origin_kind"] = "merged"
    for w in incoming["waves"]:
        _append_unique(target["waves"], w)
    for s in incoming["monograph_slugs"]:
        _append_unique(target["monograph_slugs"], s)
    for field in (
        "han_co_gian",
        "han_thuong",
        "thuan_viet_ngan",
        "viet_giai_nghia",
        "false_friend_vi",
        "false_friend_zh",
        "modern_bridge_vi",
        "source_urn",
        "source_quote_zh",
        "source_origin",
    ):
        if not target.get(field) and incoming.get(field):
            target[field] = incoming[field]
    # Nếu cả hai đều từ chuyên khảo và bản sau giải nghĩa đầy đủ hơn thì bổ sung
    if (
        target["origin_kind"] == "monograph"
        and len(incoming.get("viet_giai_nghia") or "") > len(target.get("viet_giai_nghia") or "")
    ):
        target["viet_giai_nghia"] = incoming["viet_giai_nghia"]


def _build_lexicon_index(
    *,
    wave_entries: Sequence[Mapping[str, Any]],
    monographs: Sequence[Mapping[str, Any]],
    etymology_rows: Sequence[Mapping[str, Any]] = (),
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Gộp, lọc `PUBLIC-DOMAIN` fail-closed và khử trùng theo `(han_co, _fold_vi(han_viet), school)`."""
    by_key: dict[tuple[str, str, str], dict[str, Any]] = {}
    ordered: list[dict[str, Any]] = []

    for raw in wave_entries:
        for row in _normalize_wave_entry(raw):
            key = (row["han_co"].strip(), _fold_vi(row["viet_han_viet"]), _fold_vi(row["school"]))
            if key in by_key:
                _merge_lexicon_row(by_key[key], row)
            else:
                by_key[key] = row
                ordered.append(row)

    for mono in monographs:
        for row in _normalize_mono_rows(mono):
            key = (row["han_co"].strip(), _fold_vi(row["viet_han_viet"]), _fold_vi(row["school"]))
            if key in by_key:
                _merge_lexicon_row(by_key[key], row)
            else:
                by_key[key] = row
                ordered.append(row)

    for row in _normalize_etymology_rows(etymology_rows):
        key = (row["han_co"].strip(), _fold_vi(row["viet_han_viet"]), _fold_vi(row["school"]))
        if key in by_key:
            _merge_lexicon_row(by_key[key], row)
        else:
            by_key[key] = row
            ordered.append(row)

    school_counts: dict[str, int] = {}
    for row in ordered:
        s = row["school"]
        school_counts[s] = school_counts.get(s, 0) + 1

    schools = [
        {"id": s, "label_vi": _school_label_vi(s), "count": school_counts[s]}
        for s in sorted(school_counts.keys())
    ]
    return ordered, schools


def _precompute_search_fields(entries: list[dict[str, Any]]) -> list[tuple[dict[str, Any], dict[str, str]]]:
    prepared: list[tuple[dict[str, Any], dict[str, str]]] = []
    for row in entries:
        zh_primary = " ".join(x for x in (row["han_co"], row["han_co_gian"]) if x).lower()
        zh_extra = " ".join(x for x in (row["han_thuong"], row["source_quote_zh"]) if x).lower()
        hv_norm = _norm_lower(row["viet_han_viet"])
        hv_fold = _fold_vi(row["viet_han_viet"])
        tv_fold = _fold_vi(row["thuan_viet_ngan"])
        meaning_norm = _norm_lower(row["viet_giai_nghia"])
        meaning_fold = _fold_vi(
            " ".join(
                (
                    row["viet_giai_nghia"],
                    row["false_friend_vi"],
                    row["modern_bridge_vi"],
                    row["source_origin"],
                    row["school_label_vi"],
                )
            )
        )
        all_fold = " ".join((hv_fold, tv_fold, meaning_fold))
        prepared.append(
            (
                row,
                {
                    "zh_primary": zh_primary,
                    "zh_extra": zh_extra,
                    "hv_norm": hv_norm,
                    "hv_fold": hv_fold,
                    "tv_fold": tv_fold,
                    "meaning_norm": meaning_norm,
                    "meaning_fold": meaning_fold,
                    "all_fold": all_fold,
                },
            )
        )
    return prepared


_COPYRIGHT_LOCK_NOTE_RE = re.compile(
    r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered|cheiro\s*1959",
    re.IGNORECASE,
)


def _strip_copyright_lock_sentences(text: str) -> str:
    if not text or not _COPYRIGHT_LOCK_NOTE_RE.search(text):
        return text
    parts = re.split(r"(?<=[.!?;])\s+|(?<=[。！？；])\s*", text.strip())
    kept = [p for p in parts if not _COPYRIGHT_LOCK_NOTE_RE.search(p)]
    return " ".join(kept).strip()


def _sanitize_public_lexicon_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for raw in entries:
        if any(
            _COPYRIGHT_LOCK_NOTE_RE.search(str(raw.get(k) or ""))
            for k in ("id", "han_co", "han_co_gian", "source_origin", "source_urn", "source_quote_zh")
        ):
            continue
        row = dict(raw)
        for field in (
            "false_friend_vi",
            "false_friend_zh",
            "viet_giai_nghia",
            "viet_han_viet",
            "han_thuong",
            "modern_bridge_vi",
            "thuan_viet_ngan",
        ):
            val = row.get(field)
            if isinstance(val, str) and _COPYRIGHT_LOCK_NOTE_RE.search(val):
                row[field] = _strip_copyright_lock_sentences(val)
        cleaned.append(row)
    return cleaned


@lru_cache(maxsize=4)
def _cached_default_lexicon_index(
    corpus_dir_str: str,
    corpus_sig: tuple[tuple[str, int, int], ...],
    packs_dir_str: str,
    packs_sig: tuple[tuple[str, int, int], ...],
    etymology_sig: tuple[tuple[str, int, int], ...] = (),
    extra_data_sig: tuple[tuple[str, int, int], ...] = (),
) -> tuple[list[tuple[dict[str, Any], dict[str, str]]], list[dict[str, Any]]]:
    del corpus_sig, packs_sig, etymology_sig, extra_data_sig
    wave_entries = load_wave_lexicon(dedup=True, nguyen_van_only=True, corpus_dir=Path(corpus_dir_str))
    packs_path = Path(packs_dir_str)
    monos = get_merged_monographs(packs_path)
    etymology_rows: list[dict[str, Any]] = []
    mod = _load_char_etymology_module()
    if mod is not None and callable(getattr(mod, "to_lexicon_4col_rows", None)):
        try:
            etym_pack = packs_path / _CHAR_ETYMOLOGY_PACK_NAME
            etymology_rows = list(mod.to_lexicon_4col_rows(etym_pack if etym_pack.is_file() else None))
        except (OSError, ValueError, FileNotFoundError):
            etymology_rows = []
    mod160 = _load_classical_particles_160_module()
    if mod160 is not None and callable(getattr(mod160, "to_lexicon_4col_rows_160", None)):
        try:
            etymology_rows.extend(mod160.to_lexicon_4col_rows_160())
        except (OSError, ValueError, FileNotFoundError):
            pass
    entries, schools = _build_lexicon_index(
        wave_entries=wave_entries,
        monographs=monos,
        etymology_rows=etymology_rows,
    )
    return _precompute_search_fields(_sanitize_public_lexicon_entries(entries)), schools


def _search_prepared(
    prepared: Sequence[tuple[dict[str, Any], dict[str, str]]],
    schools: Sequence[dict[str, Any]],
    *,
    query: str = "",
    school: str = "",
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    clean_q = unicodedata.normalize("NFC", str(query or "")[:MAX_QUERY_LEN]).strip()
    clean_school = str(school or "").strip().lower()[:40]
    safe_limit = max(MIN_LIMIT, min(int(limit), MAX_LIMIT))
    safe_offset = max(0, int(offset))

    q_norm = _norm_lower(clean_q)
    q_fold = _fold_vi(clean_q)
    has_cjk = bool(_CJK_RE.search(clean_q))
    q_tokens = q_fold.split() if (q_fold and not has_cjk) else []

    scored: list[tuple[int, int, dict[str, Any]]] = []
    for idx, (row, hay) in enumerate(prepared):
        if clean_school and row["school"] != clean_school:
            continue
        if not clean_q:
            scored.append((0, idx, row))
            continue

        rank: int | None = None
        if q_norm == row["han_co"].lower() or q_norm == row["han_co_gian"].lower() or (q_norm and q_norm == hay["hv_norm"]):
            rank = 0
        elif q_fold and q_fold == hay["hv_fold"]:
            rank = 1
        elif (has_cjk and q_norm in hay["zh_primary"]) or (q_norm and q_norm in hay["hv_norm"]):
            rank = 2
        elif (q_fold and q_fold in hay["hv_fold"]) or (q_fold and q_fold in hay["tv_fold"]):
            rank = 3
        elif (q_norm and q_norm in hay["zh_extra"]) or (q_norm and q_norm in hay["meaning_norm"]):
            rank = 4
        elif q_fold and q_fold in hay["meaning_fold"]:
            rank = 5
        elif len(q_tokens) >= 2 and all(tok in hay["all_fold"] for tok in q_tokens):
            rank = 6

        if rank is not None:
            scored.append((rank, idx, row))

    scored.sort(key=lambda item: (item[0], item[1]))
    total = len(scored)
    page = [copy.deepcopy(item[2]) for item in scored[safe_offset : safe_offset + safe_limit]]
    return {
        "query": clean_q,
        "school": clean_school,
        "total": total,
        "total_corpus": len(prepared),
        "offset": safe_offset,
        "limit": safe_limit,
        "items": page,
        "schools": copy.deepcopy(list(schools)),
    }


def search_lexicon_4col(
    query: str = "",
    school: str = "",
    limit: int = 50,
    offset: int = 0,
) -> dict[str, Any]:
    """Tìm kiếm 0-LLM trên toàn bộ từ điển 4 cột `PUBLIC-DOMAIN` (`corpus_waves` + `W00..W05`)."""
    corpus_dir = DEFAULT_CORPUS_DIR.resolve()
    packs_dir = DEFAULT_PACKS_DIR.resolve()
    extra_data_dir = (Path(__file__).resolve().parent / "data").resolve()
    prepared, schools = _cached_default_lexicon_index(
        str(corpus_dir),
        _dir_sig(corpus_dir, "yi-corpus-w*-lexicon-4-cot.json"),
        str(packs_dir),
        _dir_sig(packs_dir, "*.json"),
        _dir_sig(packs_dir, _CHAR_ETYMOLOGY_PACK_NAME),
        _dir_sig(extra_data_dir, "kinh_truyen_160_particles.json"),
    )
    return _search_prepared(
        prepared,
        schools,
        query=query,
        school=school,
        limit=limit,
        offset=offset,
    )


def _build_debate_graph_from_mono(mono: Mapping[str, Any]) -> dict[str, Any]:
    slug = str(mono.get("slug") or "")
    school = str(mono.get("school") or "")
    epistemic_tier = str(mono.get("epistemic_tier") or "")
    ctx = mono.get("author_context") if isinstance(mono.get("author_context"), Mapping) else {}
    author_node = {
        "id": f"author:{slug}",
        "node_type": "AUTHOR",
        "authors_vi": str(ctx.get("authors_vi") or "").strip(),
        "era_vi": str(ctx.get("era_vi") or "").strip(),
        "foundational_axioms_vi": str(ctx.get("foundational_axioms_vi") or "").strip(),
        "polemical_target_vi": str(ctx.get("polemical_target_vi") or "").strip(),
    }

    citations: list[dict[str, Any]] = []
    seen_cite_keys: set[tuple[str, str]] = set()
    title_zh = str(mono.get("title_zh") or "").strip()
    cts_urn = str(mono.get("cts_urn") or "").strip()
    source_quote_zh = str(mono.get("source_quote_zh") or "").strip()
    source_license_spdx = str(mono.get("source_license_spdx") or "").strip()
    primary_source_url = _safe_http_url_text(mono.get("primary_source_url"))
    source_note_vi = str(mono.get("source_note_vi") or "").strip()

    if any((title_zh, cts_urn, source_quote_zh, primary_source_url)):
        citations.append(
            {
                "citation_id": f"cite:{slug}:primary",
                "title_zh": title_zh,
                "cts_urn": cts_urn,
                "source_license_spdx": source_license_spdx,
                "source_quote_zh": source_quote_zh,
                "primary_source_url": primary_source_url,
                "source_note_vi": source_note_vi,
                "kind": "primary",
            }
        )
        seen_cite_keys.add((cts_urn, source_quote_zh))

    claims_out: list[dict[str, Any]] = []
    claim_ids: set[str] = set()
    for raw_c in mono.get("discourse_claims") or ():
        if not isinstance(raw_c, Mapping):
            continue
        cid = str(raw_c.get("claim_id") or "").strip()
        if not cid or cid in claim_ids:
            continue
        claim_ids.add(cid)
        c_urn = str(raw_c.get("source_urn") or "").strip()
        c_quote = str(raw_c.get("source_quote_zh") or "").strip()
        claims_out.append(
            {
                "claim_id": cid,
                "claim_type": str(raw_c.get("claim_type") or "CLAIM").strip(),
                "school": str(raw_c.get("school") or school).strip(),
                "statement_vi": str(raw_c.get("statement_vi") or "").strip(),
                "source_urn": c_urn,
                "source_quote_zh": c_quote,
                "epistemic_tier": str(raw_c.get("epistemic_tier") or epistemic_tier).strip(),
            }
        )
        if (c_urn or c_quote) and (c_urn, c_quote) not in seen_cite_keys:
            seen_cite_keys.add((c_urn, c_quote))
            citations.append(
                {
                    "citation_id": f"cite:{slug}:{cid}",
                    "title_zh": title_zh,
                    "cts_urn": c_urn,
                    "source_license_spdx": source_license_spdx,
                    "source_quote_zh": c_quote,
                    "primary_source_url": "",
                    "source_note_vi": "",
                    "kind": "claim_evidence",
                }
            )

    edges_out: list[dict[str, Any]] = []
    for idx, raw_e in enumerate(mono.get("discourse_edges") or ()):
        if not isinstance(raw_e, Mapping):
            continue
        frm = str(raw_e.get("from_claim_id") or "").strip()
        to = str(raw_e.get("to_claim_id") or "").strip()
        if frm not in claim_ids or to not in claim_ids:
            continue
        rel = str(raw_e.get("relation") or "SUPPORTS").strip()
        edges_out.append(
            {
                "edge_id": f"edge:{idx}:{frm}->{to}",
                "from_claim_id": frm,
                "to_claim_id": to,
                "relation": rel,
                "rationale_vi": str(raw_e.get("rationale_vi") or "").strip(),
                "inferred": False,
            }
        )

    inferred_mode = False
    if not edges_out and len(claims_out) >= 2:
        inferred_mode = True
        for idx in range(len(claims_out) - 1):
            frm = claims_out[idx]["claim_id"]
            to = claims_out[idx + 1]["claim_id"]
            edges_out.append(
                {
                    "edge_id": f"edge:inferred:{idx}:{frm}->{to}",
                    "from_claim_id": frm,
                    "to_claim_id": to,
                    "relation": "SEQUENCES",
                    "rationale_vi": (
                        "Nối tuyến tính theo thứ tự trình bày trong chuyên khảo "
                        "(chưa khai cạnh tường minh — không tự suy luận thêm luận điểm)."
                    ),
                    "inferred": True,
                }
            )

    return {
        "slug": slug,
        "title_vi": str(mono.get("title_vi") or "").strip(),
        "title_zh": title_zh,
        "school": school,
        "school_label_vi": str(mono.get("school_label_vi") or _school_label_vi(school)).strip(),
        "axis_id": str(mono.get("axis_id") or "").strip(),
        "epistemic_tier": epistemic_tier,
        "epistemic_stop_boundary_vi": str(mono.get("epistemic_stop_boundary_vi") or "").strip(),
        "source_license_spdx": source_license_spdx,
        "is_commercial_clean": _is_public_domain(source_license_spdx),
        "author_node": author_node,
        "citations": citations,
        "claims": claims_out,
        "edges": edges_out,
        "inferred_edges": inferred_mode,
        "counts": {
            "claims": len(claims_out),
            "edges": len(edges_out),
            "inferred_edges": sum(1 for e in edges_out if e["inferred"]),
            "citations": len(citations),
        },
    }


def build_debate_graph(slug: str) -> dict[str, Any] | None:
    """Trả đồ thị lập luận tương tác cho 1 chuyên khảo `PUBLIC-DOMAIN`, hoặc `None` nếu slug lạ/không hợp lệ.

    Ném `PermissionError` nếu nguồn không thuộc `PUBLIC-DOMAIN` (fail-closed, đồng bộ với `render_monograph_pdf`).
    """
    if not _is_safe_slug(slug):
        return None
    mono = get_monograph_detail(slug)
    if mono is None:
        return None
    if not _is_public_domain(mono.get("source_license_spdx")):
        raise PermissionError("Chỉ cho phép xem đồ thị lập luận đối với chuyên khảo PUBLIC-DOMAIN.")
    return _build_debate_graph_from_mono(mono)


def _sanitize_inline_svg(svg_text: Any) -> str:
    """Chỉ nhúng SVG nội tuyến đã qua danh sách trắng thẻ XML, không `style`, chỉ `url(#...)` và tuần tự hóa lại."""
    if not isinstance(svg_text, str):
        return ""
    stripped = svg_text.strip()
    if not stripped or not stripped.startswith("<svg"):
        return ""
    low = stripped.lower()
    if "<script" in low or "foreignobject" in low or "javascript:" in low or "<!" in low:
        return ""
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError:
        return ""
    for elem in root.iter():
        tag = elem.tag.split("}", 1)[-1].lower() if isinstance(elem.tag, str) else ""
        if tag not in _SAFE_SVG_TAGS:
            return ""
        for attr_name, attr_val in elem.attrib.items():
            aname = attr_name.split("}", 1)[-1].lower()
            aval = str(attr_val or "").strip()
            aval_low = aval.lower()
            if aname.startswith("on") or aname == "style":
                return ""
            if aname in {"href", "src"} and aval and not aval.startswith("#"):
                return ""
            if "javascript:" in aval_low or "data:" in aval_low:
                return ""
            for match in _CSS_URL_RE.finditer(aval):
                arg = match.group(1).strip().strip("'\"").strip()
                if not arg.startswith("#") or len(arg) < 2:
                    return ""
    _ensure_svg_namespace()
    return ET.tostring(root, encoding="unicode")


def _blocked_url_fetcher(url: str, *args: Any, **kwargs: Any) -> Any:
    """Chặn tuyệt đối mọi yêu cầu tải tài nguyên ngoài (chống SSRF / đọc tệp cục bộ)."""
    del args, kwargs
    raise ValueError(f"Chặn tải tài nguyên ngoài khi dựng PDF: {url}")


def _build_monograph_html(mono: Mapping[str, Any], debate: Mapping[str, Any]) -> str:
    """Dựng HTML/CSS Sơn Mài – Giấy Dó cho WeasyPrint; mọi trường động đều qua `_esc()`."""
    title_vi = _esc(mono.get("title_vi"))
    title_zh = _esc(mono.get("title_zh"))
    summary_vi = _esc(mono.get("summary_vi"))
    school_label = _esc(mono.get("school_label_vi") or _school_label_vi(str(mono.get("school") or "")))
    school_label_css = _css_str(mono.get("school_label_vi") or _school_label_vi(str(mono.get("school") or "")))
    _TIER_LABELS_VI = {
        "TIER_A_DERIVABLE": "Suy diễn toán học kiểm chứng được",
        "TIER_B_MEASURED_CORPUS": "Đối chiếu kho cổ thư",
        "TIER_C_HERITAGE_CONSENSUS": "Đồng thuận truyền thừa cổ điển",
        "TIER_C_HEURISTIC": "Kinh nghiệm truyền thừa",
    }
    _LICENSE_LABELS_VI = {
        "PUBLIC-DOMAIN": "Tư liệu công cộng",
    }
    raw_tier = str(mono.get("epistemic_tier") or "")
    raw_lic = str(mono.get("source_license_spdx") or "")
    epistemic_tier = _esc(_TIER_LABELS_VI.get(raw_tier, raw_tier))
    license_spdx = _esc(_LICENSE_LABELS_VI.get(raw_lic.upper(), raw_lic))
    raw_urn = str(mono.get("cts_urn") or "")
    cts_urn = "" if raw_urn.startswith("urn:yi:repo:") else _esc(raw_urn)
    raw_quote = str(mono.get("source_quote_zh") or "")
    if ".json" in raw_quote or ".py" in raw_quote or ".md" in raw_quote or "urn:yi:repo:" in raw_quote:
        from api.wiki_strata12 import _clean_public_overview_text
        raw_quote = _clean_public_overview_text(raw_quote)
    source_quote_zh = _esc(raw_quote)
    source_note_vi = _esc(mono.get("source_note_vi"))
    raw_source_url = _safe_http_url_text(mono.get("primary_source_url"))
    if (
        "github.com/ozvietnam/yi-chronos" in raw_source_url.lower()
        or raw_source_url.lower().endswith((".py", ".md", ".json"))
    ):
        raw_source_url = ""
    source_url = _esc(raw_source_url)
    stop_boundary = _esc(mono.get("epistemic_stop_boundary_vi"))

    author = debate.get("author_node") if isinstance(debate.get("author_node"), Mapping) else {}
    author_html = ""
    if any(author.get(k) for k in ("authors_vi", "era_vi", "foundational_axioms_vi", "polemical_target_vi")):
        author_html = f"""
        <section class="card">
          <h2>Bối cảnh học giả &amp; thời kỳ</h2>
          <table class="meta-table">
            <tr><th>Tác giả / nguồn</th><td>{_esc(author.get("authors_vi"))}</td></tr>
            <tr><th>Thời kỳ</th><td>{_esc(author.get("era_vi"))}</td></tr>
            <tr><th>Tiên đề nền tảng</th><td>{_esc(author.get("foundational_axioms_vi"))}</td></tr>
            <tr><th>Đối tượng phản biện</th><td>{_esc(author.get("polemical_target_vi"))}</td></tr>
          </table>
        </section>
        """

    raw_svg = mono.get("rendered_svg")
    safe_svg = ""
    if _sanitize_inline_svg(raw_svg):
        from api.wiki_strata12 import _clean_public_svg
        safe_svg = _sanitize_inline_svg(_clean_public_svg(raw_svg))
    svg_html = (
        f'<section class="card"><h2>Sơ đồ hình tượng cấu trúc</h2>'
        f'<div class="svg-wrap">{safe_svg}</div></section>'
        if safe_svg
        else ""
    )

    lex_rows_html = []
    for row in mono.get("lexicon_4col") or ():
        if not isinstance(row, Mapping):
            continue
        if not _row_license_allowed(row):
            continue
        row_urn = _esc(row.get("source_urn"))
        urn_line = f'<div class="muted tiny">URN: {row_urn}</div>' if row_urn else ""
        lex_rows_html.append(
            "<tr>"
            f'<td class="han">{_esc(row.get("han_co"))}</td>'
            f'<td class="han-sub">{_esc(row.get("han_thuong"))}</td>'
            f'<td class="hv">{_esc(row.get("viet_han_viet"))}</td>'
            f'<td>{_esc(row.get("viet_giai_nghia"))}{urn_line}</td>'
            "</tr>"
        )
    lexicon_section = (
        "<section><h2>Bảng từ điển 4 cột</h2>"
        '<table class="lex-table"><thead><tr>'
        "<th>Hán cổ</th><th>Hán thường</th><th>Hán-Việt</th><th>Giải nghĩa chuyên ngành</th>"
        f'</tr></thead><tbody>{"".join(lex_rows_html)}</tbody></table></section>'
        if lex_rows_html
        else ""
    )

    _RHETORIC_OPERATOR_VI = {
        "CAUSAL_INFERENCE": "Suy luận nhân quả",
        "CA_QUYET_KHOA_VAN": "Ca quyết khoa văn",
        "CONCESSIVE_PIVOT": "Nhượng bộ chuyển ý",
        "CU_DAU_DA_NGHIA": "Cú đọc đa nghĩa",
        "DOI_NGAU_BIEN_PHAP": "Đối ngẫu biện pháp",
        "HO_VAN": "Hỗ văn (ẩn hiện chéo)",
        "INVARIANT_OVERRIDE": "Quy luật bất biến",
        "LIET_KE_SO_BO": "Liệt kê sơ bộ",
        "PHAN_LOAI_BIEN": "Phân loại biện chứng",
        "SO_SANH_HAI_CUM": "So sánh hai cụm",
        "TA_TUONG_NGON_LY": "Tả tượng ngôn lý",
        "TIEN_HAU_TUONG_PHAN": "Tiền hậu tương phản",
        "TINH_LUOC": "Tỉnh lược",
        "UNIVERSAL_SCOPE": "Phạm vi phổ quát",
        "UNLESS_REVERSAL": "Ngoại lệ đảo chiều",
        "WHEN_CONDITION": "Điều kiện kích hoạt",
    }
    _CLAIM_TYPE_VI = {
        "QUESTION": "Câu hỏi gốc",
        "CLAIM": "Luận điểm",
        "CONTEXT": "Bối cảnh",
        "EVIDENCE": "Bằng chứng sách",
        "COUNTER": "Phản biện",
        "REVERSAL_BOUNDARY": "Biên đảo chiều",
    }
    _RELATION_VI = {
        "SUPPORTS": "Hỗ trợ",
        "QUALIFIES": "Giới hạn điều kiện",
        "OPPOSES": "Đối lập",
        "REVERSES_UNDER": "Đảo chiều khi",
        "SEQUENCES": "Thứ tự lập luận",
    }

    rhetoric_items = []
    for item in mono.get("rhetoric_unpacking") or ():
        if not isinstance(item, Mapping):
            continue
        raw_op = str(item.get("operator") or "").strip()
        op_vi = _RHETORIC_OPERATOR_VI.get(raw_op, raw_op)
        rhetoric_items.append(
            '<div class="sub-card">'
            f'<div class="eyebrow">{_esc(op_vi)}</div>'
            f'<div class="han-quote">{_esc(item.get("han_snippet"))}</div>'
            f'<p><strong>Tiền đề ngầm:</strong> {_esc(item.get("implicit_premise_vi"))}</p>'
            f'<p><strong>Diễn giải hiện đại:</strong> {_esc(item.get("modern_meaning_vi"))}</p>'
            "</div>"
        )
    rhetoric_section = (
        f'<section><h2>Giải mã tu từ nguyên văn</h2>{"".join(rhetoric_items)}</section>'
        if rhetoric_items
        else ""
    )

    claim_by_id: dict[str, Mapping[str, Any]] = {}
    claim_label_by_id: dict[str, str] = {}
    claim_items = []
    for idx, clm in enumerate(debate.get("claims") or (), 1):
        if not isinstance(clm, Mapping):
            continue
        cid = str(clm.get("claim_id") or "")
        claim_by_id[cid] = clm
        short_lbl = f"M{idx}"
        claim_label_by_id[cid] = short_lbl
        raw_ct = str(clm.get("claim_type") or "").strip()
        ct_vi = _CLAIM_TYPE_VI.get(raw_ct, raw_ct)
        c_quote = _esc(clm.get("source_quote_zh"))
        quote_html = f'<div class="han-quote tiny">{c_quote}</div>' if c_quote else ""
        claim_items.append(
            '<li class="claim-item">'
            f'<span class="badge">{_esc(ct_vi)}</span> '
            f'<span class="muted tiny">[{_esc(short_lbl)}]</span> '
            f'{_esc(clm.get("statement_vi"))}{quote_html}'
            "</li>"
        )

    edge_rows = []
    for edge in debate.get("edges") or ():
        if not isinstance(edge, Mapping):
            continue
        from_id = str(edge.get("from_claim_id") or "")
        to_id = str(edge.get("to_claim_id") or "")
        from_lbl = claim_label_by_id.get(from_id, from_id)
        to_lbl = claim_label_by_id.get(to_id, to_id)
        raw_rel = str(edge.get("relation") or "").strip()
        rel_vi = _RELATION_VI.get(raw_rel, raw_rel)
        inferred_tag = ' <span class="badge-soft">suy tuyến tính</span>' if edge.get("inferred") else ""
        edge_rows.append(
            "<tr>"
            f'<td class="mono">{_esc(from_lbl)}</td>'
            f'<td><strong>{_esc(rel_vi)}</strong>{inferred_tag}</td>'
            f'<td class="mono">{_esc(to_lbl)}</td>'
            f'<td>{_esc(edge.get("rationale_vi"))}</td>'
            "</tr>"
        )
    debate_section = ""
    if claim_items or edge_rows:
        edges_table = (
            '<table class="edge-table"><thead><tr>'
            "<th>Từ mệnh đề</th><th>Quan hệ</th><th>Tới mệnh đề</th><th>Lý giải</th>"
            f'</tr></thead><tbody>{"".join(edge_rows)}</tbody></table>'
            if edge_rows
            else ""
        )
        debate_section = (
            "<section><h2>Mạch lập luận &amp; phản biện</h2>"
            f'<ul class="claim-list">{"".join(claim_items)}</ul>'
            f"{edges_table}</section>"
        )

    urn_line = f'<div><strong>CTS URN:</strong> {cts_urn}</div>' if cts_urn else ""
    url_line = f'<div><strong>Liên kết gốc:</strong> {source_url}</div>' if source_url else ""
    note_line = f'<div><strong>Ghi chú nguồn:</strong> {source_note_vi}</div>' if source_note_vi else ""
    stop_html = f'<p>{stop_boundary}</p>' if stop_boundary else ""

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>{title_vi}</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
    background: #FAF6EE;
    @top-left {{
      content: "YI-CHRONOS · CHUYÊN KHẢO 12 TẦNG";
      font-family: {_FONT_SANS_STACK};
      font-size: 7.5pt;
      letter-spacing: 0.08em;
      color: #8C2D19;
    }}
    @top-right {{
      content: "{school_label_css}";
      font-family: {_FONT_SANS_STACK};
      font-size: 7.5pt;
      color: #5C4A3D;
    }}
    @bottom-left {{
      content: "Tư liệu công cộng · Dữ liệu kinh nghiệm xác suất";
      font-family: {_FONT_SANS_STACK};
      font-size: 7.5pt;
      color: #6B584A;
    }}
    @bottom-right {{
      content: "Trang " counter(page) " / " counter(pages);
      font-family: {_FONT_SANS_STACK};
      font-size: 7.5pt;
      color: #5C4A3D;
    }}
  }}
  body {{
    font-family: {_FONT_SERIF_STACK};
    color: #231B16;
    background: #FAF6EE;
    font-size: 10pt;
    line-height: 1.5;
    margin: 0;
  }}
  .cover {{
    border-top: 3px solid #8C2D19;
    border-bottom: 1px solid #C8B69A;
    padding: 12pt 0 14pt 0;
    margin-bottom: 14pt;
  }}
  .eyebrow {{
    font-family: {_FONT_SANS_STACK};
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #8C2D19;
    text-transform: uppercase;
  }}
  h1 {{
    font-size: 18pt;
    line-height: 1.25;
    color: #231B16;
    margin: 6pt 0 4pt 0;
  }}
  .title-zh {{
    font-size: 13pt;
    color: #5C4A3D;
    margin-bottom: 6pt;
  }}
  .pills {{
    font-family: {_FONT_SANS_STACK};
    font-size: 8pt;
    color: #5C4A3D;
    margin-bottom: 8pt;
  }}
  .pill {{
    display: inline-block;
    border: 1px solid #C8B69A;
    background: #F3ECE0;
    padding: 1.5pt 6pt;
    margin-right: 5pt;
    border-radius: 3pt;
  }}
  .summary {{
    font-size: 10.2pt;
    color: #3A2E25;
    margin: 0;
  }}
  h2 {{
    font-family: {_FONT_SANS_STACK};
    font-size: 11pt;
    color: #8C2D19;
    border-bottom: 1px solid #DFD3C0;
    padding-bottom: 3pt;
    margin: 14pt 0 7pt 0;
    page-break-after: avoid;
  }}
  .card {{
    background: #F3ECE0;
    border: 1px solid #DFD3C0;
    border-radius: 4pt;
    padding: 9pt 11pt;
    margin-bottom: 11pt;
    page-break-inside: avoid;
  }}
  .quote-box {{
    border-left: 3px solid #8C2D19;
    background: #F3ECE0;
    padding: 8pt 12pt;
    margin: 6pt 0;
    page-break-inside: avoid;
  }}
  .han-quote {{
    font-size: 11.5pt;
    color: #231B16;
    margin-bottom: 4pt;
  }}
  .meta-line {{
    font-family: {_FONT_SANS_STACK};
    font-size: 8.2pt;
    color: #5C4A3D;
    line-height: 1.45;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 10pt;
    font-size: 8.8pt;
  }}
  th, td {{
    border: 1px solid #DFD3C0;
    padding: 5pt 6pt;
    vertical-align: top;
    text-align: left;
  }}
  th {{
    font-family: {_FONT_SANS_STACK};
    background: #EDE2CF;
    color: #3A2E25;
    font-size: 8.2pt;
  }}
  .meta-table th {{ width: 26%; }}
  .lex-table .han {{ width: 13%; font-size: 11pt; font-weight: 700; color: #8C2D19; }}
  .lex-table .han-sub {{ width: 22%; color: #3A2E25; }}
  .lex-table .hv {{ width: 16%; font-weight: 700; }}
  .svg-wrap svg {{ max-width: 100%; height: auto; display: block; margin: 0 auto; }}
  .sub-card {{
    border: 1px solid #DFD3C0;
    background: #FBF8F2;
    padding: 7pt 9pt;
    margin-bottom: 7pt;
    border-radius: 3pt;
    page-break-inside: avoid;
  }}
  .sub-card p {{ margin: 3pt 0; }}
  .claim-list {{ list-style: none; padding: 0; margin: 0 0 8pt 0; }}
  .claim-item {{
    padding: 4pt 0;
    border-bottom: 1px dotted #DFD3C0;
    font-size: 9.1pt;
    page-break-inside: avoid;
  }}
  .badge {{
    font-family: {_FONT_SANS_STACK};
    font-size: 7.2pt;
    font-weight: 700;
    color: #FAF6EE;
    background: #8C2D19;
    padding: 1pt 4pt;
    border-radius: 2pt;
  }}
  .badge-soft {{
    font-family: {_FONT_SANS_STACK};
    font-size: 7pt;
    color: #7A5820;
    background: #EFE4CE;
    border: 1px solid #D3BA8A;
    padding: 0.5pt 3.5pt;
    border-radius: 2pt;
  }}
  .muted {{ color: #6B584A; }}
  .tiny {{ font-size: 7.6pt; }}
  .mono {{ font-family: monospace; font-size: 7.4pt; word-break: break-all; }}
  .boundary {{
    border-left: 3px solid #A17A38;
    background: #F6EFE2;
    padding: 8pt 11pt;
    margin-top: 12pt;
    font-size: 8.8pt;
    page-break-inside: avoid;
  }}
  .boundary p {{ margin: 3pt 0; }}
</style>
</head>
<body>
  <header class="cover">
    <div class="eyebrow">YI-Chronos · Chuyên khảo 12 tầng · {school_label}</div>
    <h1>{title_vi}</h1>
    {f'<div class="title-zh">{title_zh}</div>' if title_zh else ''}
    <div class="pills">
      <span class="pill">Giấy phép: {license_spdx}</span>
      <span class="pill">Tầng chứng cứ: {epistemic_tier}</span>
      <span class="pill">Mệnh đề: {len(debate.get("claims") or ())}</span>
    </div>
    <p class="summary">{summary_vi}</p>
  </header>

  <section>
    <h2>Trích dẫn nguyên văn &amp; xuất xứ</h2>
    <div class="quote-box">
      <div class="han-quote">{source_quote_zh}</div>
      <div class="meta-line">
        {urn_line}
        {url_line}
        {note_line}
      </div>
    </div>
  </section>

  {author_html}
  {svg_html}
  {lexicon_section}
  {rhetoric_section}
  {debate_section}

  <footer class="boundary">
    <div class="eyebrow">Điểm dừng trung thực &amp; phạm vi sử dụng</div>
    {stop_html}
    <p>
      Tài liệu xuất từ nguồn <strong>{license_spdx}</strong> thuộc thư viện cổ học YI-Chronos.
      Nội dung phục vụ đối chiếu văn bản lịch sử và tư duy xác suất theo truyền thống; không
      phải lời tiên tri tất định và không thay thế tư vấn y khoa, pháp lý hay tài chính.
    </p>
  </footer>
</body>
</html>"""


def _pdf_cache_dir() -> Path:
    """Thư mục disk cache PDF dùng chung giữa các Gunicorn worker (ngoài repo)."""
    raw = (os.environ.get("YI_WIKI12_PDF_CACHE_DIR") or "").strip()
    if raw:
        return Path(raw)
    return Path(tempfile.gettempdir()) / "yi_wiki12_pdf_cache"


def _pdf_cache_filename(slug: str, packs_sig: tuple[tuple[str, ...], ...]) -> str:
    key_payload = f"{_PDF_TEMPLATE_VERSION}:{_PDF_RENDERER_DIGEST}:{packs_sig}".encode("utf-8")
    sig_hash = hashlib.sha256(key_payload).hexdigest()[:16]
    return f"{slug}-{sig_hash}.pdf"


@lru_cache(maxsize=8)
def _packs_content_sig_cached(
    packs_dir_str: str,
    stat_sig: tuple[tuple[str, int, int], ...],
) -> tuple[tuple[str, int | str, ...], ...]:
    """Đổi dấu vân tay `mtime_ns` sang băm nội dung SHA-256 để cache PDF sống xuyên Docker deploy."""
    packs_dir = Path(packs_dir_str)
    rows: list[tuple[str, int | str, ...]] = []
    for name, mtime_ns, size in stat_sig:
        path = packs_dir / name
        if not path.is_file():
            rows.append((name, mtime_ns, size))
            continue
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        except OSError:
            rows.append((name, mtime_ns, size))
            continue
        rows.append((name, digest))
    return tuple(rows)


def _is_owned_by_current_user(st: os.stat_result) -> bool:
    return (not hasattr(os, "geteuid")) or st.st_uid == os.geteuid()


def _has_group_or_other_perms(st: os.stat_result) -> bool:
    return (stat.S_IMODE(st.st_mode) & 0o077) != 0


def _is_safe_cache_dir(cache_dir: Path) -> bool:
    try:
        st = os.lstat(cache_dir)
    except FileNotFoundError:
        return False
    except OSError as exc:
        logger.warning("Không thể kiểm tra thư mục PDF disk cache (%s): %s", cache_dir, exc)
        return False
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        logger.warning("Bỏ qua PDF disk cache vì đường dẫn không phải thư mục an toàn: %s", cache_dir)
        return False
    if not _is_owned_by_current_user(st):
        logger.warning("Bỏ qua PDF disk cache vì sai chủ sở hữu thư mục: %s", cache_dir)
        return False
    if _has_group_or_other_perms(st):
        logger.warning("Bỏ qua PDF disk cache vì quyền thư mục mở cho group/other: %s", cache_dir)
        return False
    return True


def _ensure_pdf_cache_dir(cache_dir: Path) -> bool:
    try:
        st = os.lstat(cache_dir)
    except FileNotFoundError:
        try:
            cache_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
            st = os.lstat(cache_dir)
        except OSError as exc:
            logger.warning("Không thể tạo thư mục PDF disk cache (%s): %s", cache_dir, exc)
            return False
    except OSError as exc:
        logger.warning("Không thể truy cập thư mục PDF disk cache (%s): %s", cache_dir, exc)
        return False
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode):
        logger.warning("Bỏ qua PDF disk cache vì đường dẫn không phải thư mục an toàn: %s", cache_dir)
        return False
    if not _is_owned_by_current_user(st):
        logger.warning("Bỏ qua PDF disk cache vì sai chủ sở hữu thư mục: %s", cache_dir)
        return False
    if _has_group_or_other_perms(st):
        try:
            os.chmod(cache_dir, 0o700)
        except OSError as exc:
            logger.warning("Không thể đặt quyền 0700 cho thư mục PDF disk cache (%s): %s", cache_dir, exc)
            return False
        try:
            st = os.lstat(cache_dir)
        except OSError as exc:
            logger.warning("Không thể kiểm lại thư mục PDF disk cache (%s): %s", cache_dir, exc)
            return False
        if (
            stat.S_ISLNK(st.st_mode)
            or not stat.S_ISDIR(st.st_mode)
            or not _is_owned_by_current_user(st)
            or _has_group_or_other_perms(st)
        ):
            logger.warning("Bỏ qua PDF disk cache vì thư mục không đạt chuẩn chủ sở hữu/quyền 0700: %s", cache_dir)
            return False
    return True


def _read_pdf_disk_cache(
    cache_dir: Path,
    slug: str,
    packs_sig: tuple[tuple[str, int, int], ...],
) -> bytes | None:
    if not _is_safe_slug(slug) or not _is_safe_cache_dir(cache_dir):
        return None
    target = cache_dir / _pdf_cache_filename(slug, packs_sig)
    try:
        st = os.lstat(target)
    except OSError:
        return None
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
        logger.warning("Bỏ qua mục PDF disk cache không phải tệp thường: %s", target.name)
        return None
    if not _is_owned_by_current_user(st):
        logger.warning("Bỏ qua mục PDF disk cache vì sai chủ sở hữu: %s", target.name)
        return None
    if st.st_size <= 0 or st.st_size > MAX_DISK_CACHE_BYTES:
        return None
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(target, flags)
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            logger.warning("Bỏ qua symlink trong PDF disk cache: %s", target.name)
        return None
    try:
        fh = os.fdopen(fd, "rb")
    except Exception:
        os.close(fd)
        raise
    try:
        with fh:
            fst = os.fstat(fh.fileno())
            if (
                not stat.S_ISREG(fst.st_mode)
                or not _is_owned_by_current_user(fst)
                or fst.st_size <= 0
                or fst.st_size > MAX_DISK_CACHE_BYTES
            ):
                return None
            data = fh.read(MAX_DISK_CACHE_BYTES + 1)
    except OSError:
        return None
    if not data or len(data) > MAX_DISK_CACHE_BYTES:
        return None
    if not data.startswith(b"%PDF-"):
        logger.warning("Bỏ qua mục PDF disk cache thiếu header %%PDF-: %s", target.name)
        return None
    return data


def _evict_pdf_disk_cache(cache_dir: Path) -> None:
    max_files = max(0, int(MAX_DISK_CACHE_FILES))
    max_bytes = max(0, int(MAX_DISK_CACHE_BYTES))
    entries: list[tuple[int, int, Path]] = []
    try:
        with os.scandir(cache_dir) as it:
            for entry in it:
                name = entry.name
                if name.startswith(".tmp-") or not name.endswith(".pdf"):
                    continue
                try:
                    st = entry.stat(follow_symlinks=False)
                except OSError:
                    continue
                if not stat.S_ISREG(st.st_mode):
                    continue
                entries.append((st.st_mtime_ns, st.st_size, Path(entry.path)))
    except OSError as exc:
        logger.warning("Không thể quét PDF disk cache để dọn dẹp: %s", exc)
        return

    remaining_files = len(entries)
    remaining_bytes = sum(size for _, size, _ in entries)
    if remaining_files <= max_files and remaining_bytes <= max_bytes:
        return

    entries.sort(key=lambda item: (item[0], item[2].name))
    for _, size, path in entries:
        if remaining_files <= max_files and remaining_bytes <= max_bytes:
            break
        try:
            path.unlink()
        except FileNotFoundError:
            remaining_files -= 1
            remaining_bytes -= size
        except OSError as exc:
            logger.warning("Không thể xóa tệp PDF disk cache cũ (%s): %s", path.name, exc)
        else:
            remaining_files -= 1
            remaining_bytes -= size


def _write_pdf_disk_cache(
    cache_dir: Path,
    slug: str,
    packs_sig: tuple[tuple[str, int, int], ...],
    pdf_bytes: bytes,
) -> None:
    if not _is_safe_slug(slug) or not pdf_bytes.startswith(b"%PDF-"):
        return
    if len(pdf_bytes) > MAX_DISK_CACHE_BYTES:
        return
    if not _ensure_pdf_cache_dir(cache_dir):
        return
    target = cache_dir / _pdf_cache_filename(slug, packs_sig)
    tmp_path: str | None = None
    fd: int | None = None
    wrote = False
    try:
        fd, tmp_path = tempfile.mkstemp(dir=cache_dir, prefix=".tmp-", suffix=".pdf")
        try:
            fh = os.fdopen(fd, "wb")
        except Exception:
            os.close(fd)
            fd = None
            raise
        fd = None
        with fh:
            fh.write(pdf_bytes)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, target)
        tmp_path = None
        wrote = True
    except OSError as exc:
        logger.warning("Không thể ghi PDF disk cache (%s): %s", target.name, exc)
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        if tmp_path is not None:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
    if wrote:
        _evict_pdf_disk_cache(cache_dir)


def _get_pdf_font_config() -> Any | None:
    """Khởi tạo lười `FontConfiguration` singleton cấp module (an toàn khi thiếu/không hỗ trợ)."""
    global _PDF_FONT_CONFIG
    if _PDF_FONT_CONFIG is not None:
        return _PDF_FONT_CONFIG
    with _PDF_FONT_CONFIG_LOCK:
        if _PDF_FONT_CONFIG is not None:
            return _PDF_FONT_CONFIG
        try:
            from weasyprint.text.fonts import FontConfiguration
        except (ImportError, OSError, AttributeError):
            return None
        try:
            _PDF_FONT_CONFIG = FontConfiguration()
        except (OSError, RuntimeError, TypeError, ValueError):
            return None
        return _PDF_FONT_CONFIG


def _write_pdf_supports_font_config(write_pdf_fn: Any) -> bool:
    try:
        sig = inspect.signature(write_pdf_fn)
    except (TypeError, ValueError):
        return False
    return "font_config" in sig.parameters or any(
        param.kind == inspect.Parameter.VAR_KEYWORD for param in sig.parameters.values()
    )


def _sanitize_monograph_pair_for_pdf(
    mono: Mapping[str, Any],
    debate: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Làm sạch `mono` và `debate` dùng chung cho xuất PDF và kiểm thử (tái dùng bộ lọc PR #1192)."""
    from api.wiki_strata12 import _clean_public_obj, _clean_public_overview_text

    mono_pub = _clean_public_obj(mono)
    debate_pub = _clean_public_obj(debate)

    def _clean_quote(rq: str) -> str:
        out = rq
        if ".json" in out or ".py" in out or ".md" in out or "urn:yi:repo:" in out:
            out = _clean_public_overview_text(out)
        if "hien=48, phuc_than=12, missing=0" in out:
            out = out.replace("hien=48, phuc_than=12, missing=0", "48 hiện, 12 phục thần, 0 thiếu")
        return out

    for container in (mono_pub, debate_pub):
        if not isinstance(container, dict):
            continue
        if isinstance(container.get("source_quote_zh"), str):
            container["source_quote_zh"] = _clean_quote(container["source_quote_zh"])
        if isinstance(container.get("source_note_vi"), str):
            sn = _clean_quote(container["source_note_vi"])
            sn = sn.replace("Số liệu tái lập từ (`48 hiện, 12 phục thần, 0 thiếu`)", "Số liệu tái lập (48 hiện, 12 phục thần, 0 thiếu)")
            container["source_note_vi"] = sn
        for key in ("discourse_claims", "claims", "citations"):
            items = container.get(key)
            if not isinstance(items, list):
                continue
            for row in items:
                if not isinstance(row, dict):
                    continue
                if isinstance(row.get("source_quote_zh"), str):
                    row["source_quote_zh"] = _clean_quote(row["source_quote_zh"])
                if isinstance(row.get("source_note_vi"), str):
                    sn = _clean_quote(row["source_note_vi"])
                    sn = sn.replace("Số liệu tái lập từ (`48 hiện, 12 phục thần, 0 thiếu`)", "Số liệu tái lập (48 hiện, 12 phục thần, 0 thiếu)")
                    row["source_note_vi"] = sn
    return mono_pub, debate_pub


def _ensure_svg_namespace() -> None:
    """Bảo đảm prefix rỗng của SVG không bị mất do thư viện khác (như WeasyPrint) ghi đè ET._namespace_map."""
    if ET._namespace_map.get(_SVG_NS_URI) != "":
        ET.register_namespace("", _SVG_NS_URI)


@lru_cache(maxsize=160)
def _cached_render_pdf(
    slug: str,
    packs_sig: tuple[tuple[str, int, int], ...],
) -> tuple[bytes, str]:
    if not _is_safe_slug(slug):
        raise FileNotFoundError(slug)
    mono = get_monograph_detail(slug)
    if mono is None:
        raise FileNotFoundError(slug)
    if not _is_public_domain(mono.get("source_license_spdx")):
        raise PermissionError("Chỉ cho phép xuất PDF đối với chuyên khảo PUBLIC-DOMAIN.")

    cache_dir = _pdf_cache_dir()
    cached_pdf = _read_pdf_disk_cache(cache_dir, slug, packs_sig)
    if cached_pdf is not None:
        _ensure_svg_namespace()
        return cached_pdf, f"yi-chronos-{slug}.pdf"

    debate = _build_debate_graph_from_mono(mono)
    mono_pub, debate_pub = _sanitize_monograph_pair_for_pdf(mono, debate)
    html_doc = _build_monograph_html(mono_pub, debate_pub)

    with _PDF_RENDER_SEMAPHORE:
        try:
            import weasyprint  # import lười: không chặn khởi động API khi thiếu Pango/Cairo
        except (ImportError, OSError) as exc:
            raise RuntimeError(f"Thiếu thư viện dựng PDF WeasyPrint trên máy chủ: {exc}") from exc
        # WeasyPrint ghi đè ET._namespace_map[""] khi import, làm mất prefix rỗng của SVG toàn cục.
        _ensure_svg_namespace()
        try:
            html_obj = weasyprint.HTML(
                string=html_doc,
                url_fetcher=_blocked_url_fetcher,
            )
            font_config = _get_pdf_font_config()
            if font_config is not None and _write_pdf_supports_font_config(html_obj.write_pdf):
                pdf_bytes = html_obj.write_pdf(font_config=font_config)
            else:
                pdf_bytes = html_obj.write_pdf()
        except (OSError, RuntimeError, ValueError) as exc:
            raise RuntimeError(f"Không thể kết xuất PDF bằng WeasyPrint: {exc}") from exc

    if not isinstance(pdf_bytes, (bytes, bytearray)) or not bytes(pdf_bytes).startswith(b"%PDF-"):
        raise RuntimeError("Kết quả xuất PDF không hợp lệ.")
    out_bytes = bytes(pdf_bytes)
    _write_pdf_disk_cache(cache_dir, slug, packs_sig, out_bytes)
    return out_bytes, f"yi-chronos-{slug}.pdf"


def render_monograph_pdf(slug: str) -> tuple[bytes, str] | None:
    """Dựng PDF sách nghiên cứu cho 1 chuyên khảo `PUBLIC-DOMAIN`.

    Trả `(pdf_bytes, safe_filename)` hoặc `None` nếu slug lạ / không hợp lệ.
    Ném `PermissionError` nếu nguồn không thuộc `PUBLIC-DOMAIN`.
    Ném `RuntimeError` nếu môi trường thiếu thư viện/phông chữ WeasyPrint (để API trả `503`).
    """
    if not _is_safe_slug(slug):
        return None
    mono = get_monograph_detail(slug)
    if mono is None:
        return None
    if not _is_public_domain(mono.get("source_license_spdx")):
        raise PermissionError("Chỉ cho phép xuất PDF đối với chuyên khảo PUBLIC-DOMAIN.")
    packs_dir = DEFAULT_PACKS_DIR.resolve()
    packs_sig = _packs_content_sig_cached(str(packs_dir), _dir_sig(packs_dir, "*.json"))
    try:
        return _cached_render_pdf(slug, packs_sig)
    except FileNotFoundError:
        return None
