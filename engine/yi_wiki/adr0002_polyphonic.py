# -*- coding: utf-8 -*-
"""Lớp đối chiếu Đa Thanh & Tỷ Lệ Nền theo ADR-0002 (0-LLM, chỉ đọc, PUBLIC-DOMAIN).

Nguyên tắc ADR-0002:
- Kinh nghiệm cổ nhân có tính xác suất và phụ thuộc tỷ lệ xuất hiện nền (`base_rate_pct`).
- Khi nhiều trường phái / tác giả diễn giải khác nhau, trình bày song song từng tiếng nói
  kèm trích dẫn nguyên văn (`source_quote_zh`) và bối cảnh học giả (`author_context`).
- Với các câu mang sắc thái nặng (`benh_nang` trong *Tử Vi Đẩu Số Tân Biên*), cấu hình
  hiển thị mặc định an toàn: thu gọn kèm lưu ý xác suất và không phán định tuyệt đối.
"""
from __future__ import annotations

import copy
import json
import math
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

from engine.yi_wiki.strata12_packs import DEFAULT_PACKS_DIR, get_merged_monographs, get_monograph_detail

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TAN_BIEN_CUNG_PATH = PROJECT_ROOT / "data" / "tu_vi" / "tan_bien_cung.json"
EMPIRICAL_BASE_RATE_PATH = Path(__file__).resolve().parent / "base_rate_empirical.json"

_CAMPBELL_BLOCK_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)

BASE_RATE_BANDS: tuple[dict[str, Any], ...] = (
    {
        "band": "hiem",
        "label_vi": "Hiếm gặp",
        "range_label": "< 10%",
        "guidance_vi": "Cấu trúc ít gặp hơn nền chung; vẫn cần đối chiếu nhiều điều kiện đi kèm.",
    },
    {
        "band": "thuong_gap",
        "label_vi": "Thường gặp",
        "range_label": "10%–35%",
        "guidance_vi": "Xuất hiện khá đều trong không gian lá số; đọc như một khuynh hướng tham khảo.",
    },
    {
        "band": "pho_bien_nen",
        "label_vi": "Phổ biến nền",
        "range_label": "> 35%",
        "guidance_vi": "Rất phổ biến trên lá số nói chung — tránh thiên lệch xác nhận khi chỉ nhìn riêng một dấu hiệu.",
    },
)

ADR0002_AUTHOR_RESPECT_NOTE_VI = (
    "Mỗi nhận định cổ thư là kinh nghiệm đúc kết theo bối cảnh lịch sử của tác giả. "
    "Hệ thống giữ nguyên văn trích dẫn, tôn trọng khác biệt trường phái và trình bày theo hướng "
    "xác suất tham khảo — không phán quyết chắc chắn tốt hay xấu."
)

# Ngưỡng tỷ lệ nền tham chiếu theo loại cấu trúc / số lượng điều kiện kích hoạt khi chưa có đo trực tiếp.
_DISCRETE_EDGE_WEIGHTS: Mapping[str, str] = {
    "contradicts": "mau_thuan",
    "opposes": "phan_bien",
    "refutes": "phan_bien",
    "qualifies": "dieu_kien_hoa",
    "reverses": "dao_chieu",
    "reverses_under": "dao_chieu_theo_dieu_kien",
    "narrows": "thu_hep",
    "supports": "dong_thuan",
    "extends": "mo_rong",
}
_DIVERGENT_RELATIONS = frozenset(
    {"contradicts", "opposes", "refutes", "reverses", "reverses_under", "qualifies"}
)


def _is_public_domain_record(record: Mapping[str, Any]) -> bool:
    spdx = str(record.get("source_license_spdx") or "").strip().upper()
    if spdx != "PUBLIC-DOMAIN":
        return False
    blob = " ".join(
        str(record.get(k) or "")
        for k in ("slug", "title_vi", "primary_source_url", "source_note_vi", "cts_urn")
    )
    return not _CAMPBELL_BLOCK_RE.search(blob)


@lru_cache(maxsize=4)
def _load_empirical_base_rate_index(path_str: str, mtime_ns: int, size: int) -> dict[str, dict[str, Any]]:
    del mtime_ns, size
    try:
        raw = json.loads(Path(path_str).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"monographs": {}, "cards": {}}
    if not isinstance(raw, Mapping):
        return {"monographs": {}, "cards": {}}
    monos = raw.get("monographs") if isinstance(raw.get("monographs"), Mapping) else {}
    cards = raw.get("cards") if isinstance(raw.get("cards"), Mapping) else {}
    return {"monographs": dict(monos), "cards": dict(cards)}


def _normalize_empirical_record(rec: Any) -> dict[str, Any] | None:
    """Fail-closed: chỉ nhận bản ghi `ok is True`, hữu hạn, `0<=pct<=100`, `low<=high`, `sample_size>=30`."""
    if not isinstance(rec, Mapping) or rec.get("ok") is not True:
        return None
    rate = rec.get("base_rate_pct")
    if not isinstance(rate, (int, float)) or isinstance(rate, bool) or not math.isfinite(float(rate)):
        return None
    rate_f = float(rate)
    if not (0.0 <= rate_f <= 100.0):
        return None
    low = rec.get("wilson95_low_pct")
    high = rec.get("wilson95_high_pct")
    low_f = float(low) if isinstance(low, (int, float)) and not isinstance(low, bool) and math.isfinite(float(low)) else None
    high_f = float(high) if isinstance(high, (int, float)) and not isinstance(high, bool) and math.isfinite(float(high)) else None
    if low_f is not None and high_f is not None and not (0.0 <= low_f <= high_f <= 100.0):
        low_f, high_f = None, None
    sample_size = rec.get("sample_size")
    hit_count = rec.get("hit_count")
    if isinstance(sample_size, int) and not isinstance(sample_size, bool) and sample_size < 30:
        return None
    if (
        isinstance(sample_size, int)
        and not isinstance(sample_size, bool)
        and isinstance(hit_count, int)
        and not isinstance(hit_count, bool)
        and (hit_count < 0 or hit_count > sample_size)
    ):
        return None
    return {
        "ok": True,
        "base_rate_pct": rate_f,
        "wilson95_low_pct": round(low_f, 2) if low_f is not None else None,
        "wilson95_high_pct": round(high_f, 2) if high_f is not None else None,
        "sample_space_id": str(rec.get("sample_space_id") or "").strip(),
        "sample_size": int(sample_size) if isinstance(sample_size, int) and not isinstance(sample_size, bool) else None,
        "hit_count": int(hit_count) if isinstance(hit_count, int) and not isinstance(hit_count, bool) else None,
    }


def _get_empirical_record_for_monograph(
    mono: Mapping[str, Any],
    *,
    empirical_path: Path | None = None,
) -> dict[str, Any] | None:
    """Đọc có cache `base_rate_empirical.json` (trả `None` êm nếu tệp chưa tồn tại trước khi PR #227 gộp)."""
    target = (empirical_path or EMPIRICAL_BASE_RATE_PATH).resolve()
    if not target.is_file():
        return None
    try:
        st = target.stat()
    except OSError:
        return None
    idx = _load_empirical_base_rate_index(str(target), st.st_mtime_ns, st.st_size)
    slug = str(mono.get("slug") or "").strip()
    if slug and slug in idx["monographs"]:
        norm = _normalize_empirical_record(idx["monographs"][slug])
        if norm is not None:
            return norm
    for c in mono.get("rule_cards") or ():
        if not isinstance(c, Mapping):
            continue
        cid = str(c.get("card_id") or "").strip()
        if cid and cid in idx["cards"]:
            norm = _normalize_empirical_record(idx["cards"][cid])
            if norm is not None:
                return norm
    return None


def classify_base_rate(
    base_rate_pct: float | int | None,
    *,
    empirical: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Phân loại tỷ lệ xuất hiện nền (`base_rate_pct`) sang 3 bậc đọc dễ hiểu theo ADR-0002."""
    if base_rate_pct is None or isinstance(base_rate_pct, bool):
        return {
            "base_rate_pct": None,
            "band": "chua_do",
            "label_vi": "Chưa đo tỷ lệ nền",
            "range_label": "—",
            "guidance_vi": "Chưa có số đo trên không gian mẫu đầy đủ; hãy đọc như một giả thuyết mở của cổ thư.",
            "measured": False,
        }
    pct = max(0.0, min(100.0, float(base_rate_pct)))
    if pct < 10.0:
        meta = BASE_RATE_BANDS[0]
    elif pct <= 35.0:
        meta = BASE_RATE_BANDS[1]
    else:
        meta = BASE_RATE_BANDS[2]
    out: dict[str, Any] = {
        "base_rate_pct": round(pct, 2),
        "band": meta["band"],
        "label_vi": meta["label_vi"],
        "range_label": meta["range_label"],
        "guidance_vi": meta["guidance_vi"],
    }
    if isinstance(empirical, Mapping) and empirical.get("ok") is True:
        out["measured"] = True
        out["wilson95_low_pct"] = empirical.get("wilson95_low_pct")
        out["wilson95_high_pct"] = empirical.get("wilson95_high_pct")
        out["sample_space_id"] = empirical.get("sample_space_id") or ""
        out["sample_size"] = empirical.get("sample_size")
        out["hit_count"] = empirical.get("hit_count")
    else:
        out["measured"] = False
    return out


def _estimate_monograph_base_rate_pct(
    mono: Mapping[str, Any],
    *,
    empirical_path: Path | None = None,
) -> float | None:
    """Lấy `base_rate_pct` đo trực tiếp nếu có; nối `base_rate_empirical.json` fail-closed."""
    raw = mono.get("base_rate_pct")
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return float(raw)
    cards = mono.get("rule_cards") or ()
    vals = [
        float(c["base_rate_pct"])
        for c in cards
        if isinstance(c, Mapping)
        and isinstance(c.get("base_rate_pct"), (int, float))
        and not isinstance(c.get("base_rate_pct"), bool)
    ]
    if vals:
        return sum(vals) / len(vals)
    emp = _get_empirical_record_for_monograph(mono, empirical_path=empirical_path)
    if emp is not None:
        return float(emp["base_rate_pct"])
    return None


def _build_polyphonic_voices(mono: Mapping[str, Any]) -> tuple[list[dict[str, Any]], bool]:
    """Rút khung Đối chiếu Đa Thanh (`da_thanh_truong_phai`) từ `discourse_claims`, `discourse_edges` và `author_context`."""
    author_ctx = mono.get("author_context") if isinstance(mono.get("author_context"), Mapping) else {}
    default_author = str(
        author_ctx.get("authors_vi")
        or author_ctx.get("author_vi")
        or author_ctx.get("author")
        or ""
    ).strip()
    default_era = str(author_ctx.get("era_vi") or author_ctx.get("era") or "").strip()
    default_school = str(mono.get("school") or "").strip()
    default_school_label = str(mono.get("school_label_vi") or default_school).strip()

    claims = [c for c in (mono.get("discourse_claims") or ()) if isinstance(c, Mapping)]
    edges = [e for e in (mono.get("discourse_edges") or ()) if isinstance(e, Mapping)]

    edge_relations: dict[str, list[str]] = {}
    divergent_ids: set[str] = set()
    for e in edges:
        rel_raw = str(e.get("relation") or e.get("edge_type") or "").strip().lower()
        rel_vi = _DISCRETE_EDGE_WEIGHTS.get(rel_raw, rel_raw or "lien_he")
        for key in ("from_claim_id", "to_claim_id", "source", "target"):
            cid = str(e.get(key) or "").strip()
            if cid:
                edge_relations.setdefault(cid, []).append(rel_vi)
                if rel_raw in _DIVERGENT_RELATIONS:
                    divergent_ids.add(cid)

    voices: list[dict[str, Any]] = []
    schools_seen: set[str] = set()
    for clm in claims:
        cid = str(clm.get("claim_id") or "").strip()
        school = str(clm.get("school") or default_school).strip()
        if school:
            schools_seen.add(school)
        voices.append(
            {
                "claim_id": cid,
                "school": school,
                "school_label_vi": default_school_label if school == default_school else school,
                "author_vi": str(clm.get("authors_vi") or clm.get("author_vi") or default_author or "Cổ thư khuyết danh").strip(),
                "era_vi": str(clm.get("era_vi") or default_era).strip(),
                "claim_type": str(clm.get("claim_type") or "nhan_dinh").strip(),
                "statement_vi": str(clm.get("statement_vi") or "").strip(),
                "source_quote_zh": str(clm.get("source_quote_zh") or "").strip(),
                "source_urn": str(clm.get("source_urn") or mono.get("cts_urn") or "").strip(),
                "epistemic_tier": str(clm.get("epistemic_tier") or mono.get("epistemic_tier") or "").strip(),
                "relations": sorted(set(edge_relations.get(cid, []))),
                "diverges": cid in divergent_ids,
            }
        )

    if not voices and mono.get("source_quote_zh"):
        schools_seen.add(default_school)
        voices.append(
            {
                "claim_id": f"{mono.get('slug')}:primary",
                "school": default_school,
                "school_label_vi": default_school_label,
                "author_vi": default_author or "Cổ thư khuyết danh",
                "era_vi": default_era,
                "claim_type": "nguyen_van",
                "statement_vi": str(mono.get("summary_vi") or "").strip(),
                "source_quote_zh": str(mono.get("source_quote_zh") or "").strip(),
                "source_urn": str(mono.get("cts_urn") or "").strip(),
                "epistemic_tier": str(mono.get("epistemic_tier") or "").strip(),
                "relations": [],
                "diverges": False,
            }
        )

    has_divergence = bool(divergent_ids) or len(schools_seen) > 1
    return voices, has_divergence


def build_adr0002_context_for_monograph(
    mono: Mapping[str, Any],
    *,
    empirical_path: Path | None = None,
) -> dict[str, Any]:
    """Dựng khối `adr0002_context` (tỷ lệ nền + Wilson 95% + khung Đa Thanh) cho 1 chuyên khảo."""
    voices, has_divergence = _build_polyphonic_voices(mono)
    manual_rate = mono.get("base_rate_pct")
    has_manual_rate = isinstance(manual_rate, (int, float)) and not isinstance(manual_rate, bool)
    card_vals = [
        float(c["base_rate_pct"])
        for c in (mono.get("rule_cards") or ())
        if isinstance(c, Mapping)
        and isinstance(c.get("base_rate_pct"), (int, float))
        and not isinstance(c.get("base_rate_pct"), bool)
    ]
    if has_manual_rate or card_vals:
        rate_val = float(manual_rate) if has_manual_rate else (sum(card_vals) / len(card_vals))
        emp = None
    else:
        emp = _get_empirical_record_for_monograph(mono, empirical_path=empirical_path)
        rate_val = float(emp["base_rate_pct"]) if emp is not None else None
    base_rate_info = classify_base_rate(rate_val, empirical=emp)
    schools_count = len({v["school"] for v in voices if v["school"]})
    return {
        "policy": "ADR-0002",
        "base_rate": base_rate_info,
        "base_rate_bands": [dict(b) for b in BASE_RATE_BANDS],
        "has_divergence": has_divergence,
        "schools_count": schools_count,
        "da_thanh_truong_phai": voices,
        "author_respect_note_vi": ADR0002_AUTHOR_RESPECT_NOTE_VI,
    }


def get_monograph_adr0002_context(
    slug: str,
    *,
    packs_dir: Path | None = None,
) -> dict[str, Any] | None:
    """Lấy `adr0002_context` cho 1 chuyên khảo theo `slug` (chỉ trả `PUBLIC-DOMAIN`)."""
    detail = get_monograph_detail(slug, packs_dir=packs_dir)
    if detail is None:
        return None
    if not _is_public_domain_record(detail):
        raise PermissionError("Chuyên khảo chưa đạt chuẩn PUBLIC-DOMAIN cho đối chiếu Đa Thanh.")
    return {
        "slug": detail["slug"],
        "title_vi": detail.get("title_vi") or "",
        "school": detail.get("school") or "",
        **build_adr0002_context_for_monograph(detail),
    }


def list_polyphonic_topics(
    *,
    school: str = "",
    only_divergent: bool = False,
    limit: int = 50,
    packs_dir: Path | None = None,
) -> dict[str, Any]:
    """Liệt kê các chuyên khảo `PUBLIC-DOMAIN` kèm khung Đa Thanh và bậc tỷ lệ nền ADR-0002."""
    clean_school = str(school or "").strip().lower()[:40]
    safe_limit = max(1, min(int(limit), 200))
    items: list[dict[str, Any]] = []
    total_divergent = 0
    for mono in get_merged_monographs(packs_dir=packs_dir):
        if not _is_public_domain_record(mono):
            continue
        if clean_school and str(mono.get("school") or "").strip().lower() != clean_school:
            continue
        ctx = build_adr0002_context_for_monograph(mono)
        if ctx["has_divergence"]:
            total_divergent += 1
        if only_divergent and not ctx["has_divergence"]:
            continue
        items.append(
            {
                "slug": mono["slug"],
                "title_vi": mono.get("title_vi") or "",
                "title_zh": mono.get("title_zh") or "",
                "school": mono.get("school") or "",
                "school_label_vi": mono.get("school_label_vi") or "",
                **ctx,
            }
        )
    return {
        "policy": "ADR-0002",
        "school": clean_school,
        "only_divergent": bool(only_divergent),
        "total": len(items),
        "total_divergent": total_divergent,
        "items": items[:safe_limit],
        "author_respect_note_vi": ADR0002_AUTHOR_RESPECT_NOTE_VI,
    }


@lru_cache(maxsize=4)
def _load_tan_bien_benh_nang_guard(path_str: str, mtime_ns: int, size: int) -> dict[str, Any]:
    del mtime_ns, size
    data = json.loads(Path(path_str).read_text(encoding="utf-8"))
    rows = data.get("y") if isinstance(data, Mapping) else []
    if not isinstance(rows, list):
        rows = []
    guarded_ids: list[Any] = []
    by_palace: dict[str, int] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            continue
        if row.get("nang") == "benh_nang":
            guarded_ids.append(row.get("ma"))
            cung = str(row.get("cung") or "khac")
            by_palace[cung] = by_palace.get(cung, 0) + 1
    return {
        "policy": "ADR-0002",
        "source_file": "data/tu_vi/tan_bien_cung.json",
        "total_rules": len(rows),
        "benh_nang_count": len(guarded_ids),
        "default_display_mode": "collapsed_with_base_rate",
        "force_probabilistic_framing": True,
        "hide_raw_absolutist_headline": True,
        "by_palace": dict(sorted(by_palace.items())),
        "guarded_rule_ids": guarded_ids,
        "adr0002_disclaimer_vi": (
            "Câu sách cổ *Tử Vi Đẩu Số Tân Biên* dùng lối viết ẩn dụ nghiêm khắc thời trước. "
            "Đây chỉ là kinh nghiệm xác suất chưa kiểm chứng độc lập trên người sống; "
            "tuyệt đối không hiểu như lời phán bệnh tật, tai họa hay tuổi thọ."
        ),
    }


def get_tan_bien_benh_nang_guard(path: Path | None = None) -> dict[str, Any]:
    """Trả cấu hình hiển thị mặc định an toàn ADR-0002 cho các luật `benh_nang` của *Tân Biên*."""
    target = (path or TAN_BIEN_CUNG_PATH).resolve()
    if not target.is_file():
        return {
            "policy": "ADR-0002",
            "source_file": str(target.name),
            "total_rules": 0,
            "benh_nang_count": 0,
            "default_display_mode": "collapsed_with_base_rate",
            "force_probabilistic_framing": True,
            "hide_raw_absolutist_headline": True,
            "by_palace": {},
            "guarded_rule_ids": [],
            "adr0002_disclaimer_vi": (
                "Đang bật chế độ hiển thị an toàn mặc định ADR-0002 cho các câu cổ thư mang sắc thái nặng."
            ),
        }
    st = target.stat()
    return copy.deepcopy(_load_tan_bien_benh_nang_guard(str(target), st.st_mtime_ns, st.st_size))
