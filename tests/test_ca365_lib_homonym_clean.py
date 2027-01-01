"""Khóa hồi quy Ca 365 ([365-LIB-01]): sạch ghi chú nội bộ ở homonym_warnings/lexicon_4cot và Đông Y–Hoàng Cực."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_BAD_RE = re.compile(
    r"16 URL|khóa URL đợt này|đợt 3|Đợt 1|đợt 1|ghim sống|W0[1-4]|rev 2099804|"
    r"tu-vi-cung-chieu|tu-vi-dai-han|bat-tu-truong-sinh|luc-hao-luc-hop|ky-mon-luc-hop|"
    r"Khuyến Nghị Kỹ Thuật \(Đợt Sau\)|đợt sau|đợt biên soạn"
)

_AFFECTED_BOOKS = (
    "ha-lac-thai-tram-hong-pham-hoang-cuc-pd",
    "ha-lac-tu-ma-quang-tiem-hu-luan-pd",
    "tuong-so-huyen-vi-con-so-westcott-1911-pd",
    "ky-mon-dai-luc-nham-chi-nam-pd",
    "ky-mon-don-giap-dien-nghia-pd",
    "ky-mon-don-giap-thong-tong-yen-ba-pd",
    "ky-mon-luc-nham-dai-toan-quyen-1-2-pd",
    "ky-mon-luc-nham-dai-toan-quyen-3-4-pd",
    "ky-mon-luc-nham-dai-toan-quyen-5-6-pd",
    "luc-hao-hoa-chau-lam-tang-san-boc-dich-pd",
    "luc-hao-tang-san-boc-dich-kinh-dien-pd",
    "dong-y-hoang-cuc-thuc-chung-tong-hop",
)


def test_ca365_restored_books_human_fields_clean() -> None:
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    leaks: list[tuple[str, str, list[str]]] = []
    for bid in _AFFECTED_BOOKS:
        resp = client.get(f"/api/library/restored-books/{bid}/content")
        assert resp.status_code == 200, (bid, resp.status_code)
        j = resp.json()
        fields: list[tuple[str, str]] = [("content_md", j.get("content_md") or "")]
        for i, item in enumerate(j.get("lexicon_4cot") or []):
            hw = item.get("homonymWarning") or {}
            for k in ("titleVi", "boundaryRuleVi", "otherSchoolMeaningVi", "forbiddenConfusionVi"):
                fields.append((f"lex[{i}].hw.{k}", hw.get(k) or ""))
            vg = item.get("vietGiaiNghia") or {}
            for k in ("domainMeaningVi", "falseFriendVi", "modernMechanismBridgeVi"):
                fields.append((f"lex[{i}].vg.{k}", vg.get(k) or ""))
        for i, w in enumerate(j.get("homonym_warnings") or []):
            for k in ("titleVi", "boundaryRuleVi", "forbiddenConfusionVi"):
                fields.append((f"warn[{i}].{k}", w.get(k) or ""))
            for side in ("currentSchool", "otherSchool"):
                fields.append((f"warn[{i}].{side}.domainMeaningVi", (w.get(side) or {}).get("domainMeaningVi") or ""))
        for label, txt in fields:
            hits = _BAD_RE.findall(txt)
            if hits:
                leaks.append((bid, label, hits))
    assert leaks == [], f"Còn rò ghi chú nội bộ: {leaks}"

    book_dir = ROOT / "data/restored_books/dong-y-hoang-cuc-thuc-chung-tong-hop"
    md = (book_dir / "content.md").read_text(encoding="utf-8")
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    assert "## 3. Lưu Ý Học Thuật & Cách Đọc Hiểu" in md
    assert "Khuyến Nghị Kỹ Thuật (Đợt Sau)" not in md
    assert manifest["bytes_utf8"] == len(md.encode("utf-8"))
