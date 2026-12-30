# -*- coding: utf-8 -*-
"""Trọn bộ 160 hư từ cổ văn *Kinh Truyện Thích Từ* (經傳釋詞 — Vương Dẫn Chi, 1798, 10 quyển, PUBLIC-DOMAIN).

Tách bạch hoàn toàn với `YI_CLASSICAL_PARTICLE_AST_GRAMMAR` (`36` hư từ lõi trong `char_etymology.py`)
để bảo toàn tương thích ngược 100%, đồng thời cung cấp đầy đủ 160 mục hư từ bẻ mệnh đề từ nguyên tác
`https://zh.wikisource.org/wiki/經傳釋詞` (`0-LLM`, fail-closed `PUBLIC-DOMAIN`).
"""
from __future__ import annotations

import copy
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Sequence

DEFAULT_KINH_TRUYEN_160_PATH = Path(__file__).resolve().parent / "data" / "kinh_truyen_160_particles.json"
MAX_LIMIT = 100

# Mặt nạ từ ghép hiện đại / danh từ chuyên ngành tránh nhận nhầm hư từ đơn âm (đồng bộ Mũi 1 + mở rộng cổ văn)
_COMPOUND_WORD_MASKS: tuple[str, ...] = (
    "夫婦", "夫妻", "夫君", "夫人", "大丈夫", "農夫", "漁夫", "車夫", "老夫", "夫子", "匹夫",
    "克夫", "旺夫", "夫宮", "夫星", "夫位", "亡夫",
    "第一", "第二", "第三", "第幾", "次第", "宅第", "門第",
    "特別", "特殊", "特意", "特此", "特質",
    "使者", "使命", "使喚", "天使", "大使", "差使", "指使", "使令",
    "自如", "不如", "如此", "如果", "如何", "如實", "如意", "如初",
    "故人", "故事", "故意", "故鄉", "緣故", "事故", "變故",
    "立即", "即使", "即便", "隨即",
    "陳設", "設立", "設施", "設備", "設計", "假設",
    "縱使", "無奈", "無聊", "無事", "無妨", "無數", "無窮", "無雙", "無常",
    "一切", "一致", "一般", "一向", "一共", "一旦", "一齊",
    "自然", "當然", "偶然", "忽然", "居然", "竟然", "依然", "仍然", "雖然", "雖然如此",
    "所以", "以為", "可以", "於是", "之間", "之中", "之後", "之前", "之上", "之下", "之內", "之外",
    "東西", "南北", "左右", "天地", "是非", "大小", "多少", "早晚", "薄弱", "微小", "些微",
    "居宅", "居住", "居處", "居民", "家居", "起居", "居然",
    "空亡", "用神", "原神", "忌神", "仇神", "世爻", "應爻", "飛神", "伏神",
    "月破", "日破", "旬空", "暗動", "貴人", "太陽", "太陰", "太歲", "天德", "月德", "太極", "八卦",
)
_CONCESSIVE_SHIH_PREFIXES: tuple[str, ...] = ("即使", "縱使")
_OPERATOR_LABELS_VI: Mapping[str, str] = {
    "UNIVERSAL_SCOPE": "Phạm vi phổ quát (phàm / đều / khắp)",
    "WHEN_CONDITION": "Điều kiện / giả thiết (nếu / ví thử)",
    "CONCESSIVE_PIVOT": "Nhượng bộ bẻ mạch (tuy / dẫu)",
    "UNLESS_REVERSAL": "Ngoại lệ / đảo chiều (duy / chỉ trừ)",
    "CAUSAL_INFERENCE": "Nhân quả / suy luận (tất / bèn / do đó)",
    "INVARIANT_OVERRIDE": "Phủ định điều kiện bất biến (bất luận / dù cho)",
    "NEGATIVE_MODAL": "Phủ định / cấm đoán / vắng mặt (chẳng / đừng / không)",
    "INTERROGATIVE_RHETORICAL": "Nghi vấn / phản vấn (sao / há / nào)",
    "TEMPORAL_ASPECT": "Thì thời / chuyển tiếp (bèn / mới / đã / sắp)",
    "COORDINATING_CONNECTOR": "Liên kết đẳng lập / dẫn giới (cùng / lấy / tại / đối với)",
    "EMPHATIC_PARTICLE": "Ngữ khí / nhấn mạnh / mở đầu câu (vậy / thay / ô hô)",
}


def _fold_vi(text: Any) -> str:
    if text is None:
        return ""
    raw = str(text).strip().lower().replace("đ", "d").replace("Đ", "d")
    if not raw:
        return ""
    decomposed = unicodedata.normalize("NFD", raw)
    stripped = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(stripped.split())


def _is_pd(spdx: Any) -> bool:
    return isinstance(spdx, str) and spdx.strip().upper() == "PUBLIC-DOMAIN"


@lru_cache(maxsize=2)
def _load_cached(resolved_path: str) -> dict[str, Any]:
    path = Path(resolved_path)
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, Mapping) or not _is_pd(raw.get("licenseSpdx") or raw.get("sourceLicenseSpdx") or "PUBLIC-DOMAIN"):
        return {"titleZh": "經傳釋詞", "count": 0, "particles": []}
    particles: list[dict[str, Any]] = []
    for item in raw.get("particles") or ():
        if not isinstance(item, Mapping):
            continue
        if not _is_pd(item.get("source_license_spdx") or item.get("licenseSpdx")):
            continue
        particles.append(dict(item))
    return {
        "titleZh": str(raw.get("titleZh") or "經傳釋詞"),
        "titleVi": str(raw.get("titleVi") or "Kinh Truyện Thích Từ (Vương Dẫn Chi, 1798)"),
        "sourceUrl": str(raw.get("sourceUrl") or "https://zh.wikisource.org/wiki/%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E"),
        "licenseSpdx": "PUBLIC-DOMAIN",
        "count": len(particles),
        "prefaceZh": str(raw.get("prefaceZh") or ""),
        "particles": particles,
    }


def load_kinh_truyen_160_pack(path: Path | None = None) -> dict[str, Any]:
    target = (path or DEFAULT_KINH_TRUYEN_160_PATH).resolve()
    if not target.is_file():
        return {"titleZh": "經傳釋詞", "count": 0, "particles": []}
    return copy.deepcopy(_load_cached(str(target)))


def _token_index(path_str: str) -> dict[str, dict[str, Any]]:
    data = _load_cached(path_str)
    mapping: dict[str, dict[str, Any]] = {}
    for item in data["particles"]:
        for tok in item.get("tokens") or ():
            t = str(tok).strip()
            if t and t not in mapping:
                mapping[t] = item
    return mapping


def lookup_particle_160(token: str, *, path: Path | None = None) -> dict[str, Any] | None:
    target = (path or DEFAULT_KINH_TRUYEN_160_PATH).resolve()
    if not target.is_file():
        return None
    tok = str(token or "").strip()
    if not tok:
        return None
    hit = _token_index(str(target)).get(tok)
    return copy.deepcopy(hit) if hit else None


def list_particles_160(
    *,
    q: str = "",
    volume: str = "",
    operator: str = "",
    limit: int = 50,
    offset: int = 0,
    path: Path | None = None,
) -> dict[str, Any]:
    pack = load_kinh_truyen_160_pack(path)
    items: list[dict[str, Any]] = pack.get("particles") or []
    clean_q = unicodedata.normalize("NFC", str(q or "")[:120]).strip()
    q_fold = _fold_vi(clean_q)
    clean_vol = str(volume or "").strip()
    clean_op = str(operator or "").strip().upper()
    safe_limit = max(1, min(int(limit), MAX_LIMIT))
    safe_offset = max(0, int(offset))

    vol_counts: dict[str, int] = {}
    op_counts: dict[str, int] = {}
    for it in items:
        v = str(it.get("volume") or "").strip()
        o = str(it.get("operator") or "").strip().upper()
        if v:
            vol_counts[v] = vol_counts.get(v, 0) + 1
        if o:
            op_counts[o] = op_counts.get(o, 0) + 1

    filtered: list[dict[str, Any]] = []
    for it in items:
        if clean_vol and str(it.get("volume") or "").strip() != clean_vol:
            continue
        if clean_op and str(it.get("operator") or "").strip().upper() != clean_op:
            continue
        if clean_q:
            hay_zh = " ".join((str(it.get("headword_group") or ""), " ".join(it.get("tokens") or ()), str(it.get("source_quote_zh") or "")))
            hay_vi = _fold_vi(" ".join((str(it.get("han_viet") or ""), str(it.get("gloss_vi") or ""), str(it.get("false_friend_vi") or ""))))
            if clean_q not in hay_zh and (not q_fold or q_fold not in hay_vi):
                continue
        filtered.append(it)

    return {
        "title_zh": pack.get("titleZh", "經傳釋詞"),
        "title_vi": pack.get("titleVi", "Kinh Truyện Thích Từ"),
        "source_url": pack.get("sourceUrl", ""),
        "source_license_spdx": "PUBLIC-DOMAIN",
        "catalog_total": len(items),
        "total": len(filtered),
        "offset": safe_offset,
        "limit": safe_limit,
        "volumes": [{"volume": k, "count": vol_counts[k]} for k in vol_counts],
        "operators": [{"id": k, "label_vi": _OPERATOR_LABELS_VI.get(k, k), "count": op_counts[k]} for k in sorted(op_counts)],
        "items": filtered[safe_offset : safe_offset + safe_limit],
    }


def extract_particles_160(han_text: str, *, limit: int = 24, path: Path | None = None) -> list[dict[str, Any]]:
    """Tách các hư từ trong bộ 160 mục *Kinh Truyện Thích Từ* có rào che từ ghép chống khớp nhầm."""
    src = unicodedata.normalize("NFC", str(han_text or ""))
    if not src:
        return []
    target = (path or DEFAULT_KINH_TRUYEN_160_PATH).resolve()
    if not target.is_file():
        return []

    tmap = _token_index(str(target))
    if not tmap:
        return []

    n = len(src)
    consumed = [False] * n
    hits: list[dict[str, Any]] = []

    for pair in _CONCESSIVE_SHIH_PREFIXES:
        start = 0
        while start <= n - 2:
            idx = src.find(pair, start)
            if idx == -1:
                break
            if not consumed[idx] and not consumed[idx + 1] and pair[0] in tmap:
                consumed[idx] = True
                consumed[idx + 1] = True
                item = tmap[pair[0]]
                hits.append({
                    "token": pair[0],
                    "index": idx,
                    "order": item["order"],
                    "volume": item["volume"],
                    "headwordGroup": item["headword_group"],
                    "operator": item["operator"],
                    "hanViet": item["han_viet"],
                    "glossVi": item["gloss_vi"],
                    "falseFriendVi": item["false_friend_vi"],
                    "sourceOrigin": "經傳釋詞",
                })
            start = idx + 2

    shih_consumed = list(consumed)
    for comp in _COMPOUND_WORD_MASKS:
        clen = len(comp)
        start = 0
        while start <= n - clen:
            idx = src.find(comp, start)
            if idx == -1:
                break
            if not any(shih_consumed[i] for i in range(idx, idx + clen)):
                for i in range(idx, idx + clen):
                    consumed[i] = True
            start = idx + 1

    # Quét từng ký tự/từ khóa theo độ dài giảm dần
    sorted_tokens = sorted(tmap.keys(), key=lambda t: (-len(t), t))
    for tok in sorted_tokens:
        tlen = len(tok)
        start = 0
        while start <= n - tlen:
            idx = src.find(tok, start)
            if idx == -1:
                break
            if not any(consumed[i] for i in range(idx, idx + tlen)):
                for i in range(idx, idx + tlen):
                    consumed[i] = True
                item = tmap[tok]
                hits.append({
                    "token": tok,
                    "index": idx,
                    "order": item["order"],
                    "volume": item["volume"],
                    "headwordGroup": item["headword_group"],
                    "operator": item["operator"],
                    "hanViet": item["han_viet"],
                    "glossVi": item["gloss_vi"],
                    "falseFriendVi": item["false_friend_vi"],
                    "sourceOrigin": "經傳釋詞",
                })
            start = idx + tlen

    hits.sort(key=lambda h: h["index"])
    return hits[: max(1, min(int(limit), 64))]


def to_lexicon_4col_rows_160(*, path: Path | None = None) -> list[dict[str, Any]]:
    """Xuất 160 hư từ sang lược đồ từ điển 4 cột PUBLIC-DOMAIN để tra chung trên `/lexicon/search`."""
    pack = load_kinh_truyen_160_pack(path)
    out: list[dict[str, Any]] = []
    for item in pack.get("particles") or ():
        order = item.get("order")
        head_group = str(item.get("headword_group") or item.get("primary_token") or "").strip()
        if not head_group:
            continue
        op = str(item.get("operator") or "EMPHATIC_PARTICLE")
        out.append({
            "id": f"kttt-160:{order:03d}:{item.get('primary_token', '')}",
            "han_co": head_group,
            "han_co_gian": str(item.get("primary_token") or head_group),
            "han_thuong": f"經傳釋詞 · {item.get('volume', '')}",
            "viet_han_viet": f"{item.get('han_viet', '')} (Hư từ · {item.get('volume', '')})",
            "thuan_viet_ngan": _OPERATOR_LABELS_VI.get(op, op),
            "viet_giai_nghia": str(item.get("gloss_vi") or ""),
            "false_friend_vi": str(item.get("false_friend_vi") or ""),
            "modern_bridge_vi": _OPERATOR_LABELS_VI.get(op, ""),
            "school": "chu_dich",
            "school_label_vi": "Chu Dịch",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_urn": f"urn:yi:wikisource:kinh-truyen-thich-tu:{order:03d}",
            "source_quote_zh": str(item.get("source_quote_zh") or ""),
            "source_origin": f"經傳釋詞 — Vương Dẫn Chi ({item.get('volume', '')})",
            "origin_kind": "kinh_truyen_160",
            "waves": ["KTTT-160"],
            "monograph_slugs": [],
        })
    return out
