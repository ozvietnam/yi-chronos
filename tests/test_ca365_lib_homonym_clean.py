"""Khóa hồi quy Ca 365 ([365-LIB-01]): sạch ghi chú nội bộ ở homonym_warnings/lexicon_4cot trên toàn bộ sách mở."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_BAD_RE = re.compile(
    r"16 URL|khóa URL đợt này|đợt 3|Đợt 1|đợt 1|ghim sống|W0[1-4]|rev 2099804|"
    r"tu-vi-cung-chieu|tu-vi-dai-han|bat-tu-truong-sinh|luc-hao-luc-hop|ky-mon-luc-hop|"
    r"trach-nhat-luc-hop|trach-nhat-truong-sinh|phong-thuy-sinh-vuong|trach-nhat-tam-hop|"
    r"bat-tu-tam-hop|bat-tu-thien-duc|trach-nhat-thien-duc|phong-thuy-son-hoa-huyen-vu|"
    r"Phân giới chéo đợt|Khuyến Nghị Kỹ Thuật \(Đợt Sau\)|đợt biên soạn|"
    r"\((?:phong_thuy|bat_tu|chu_dich|luc_hao|ky_mon|trach_nhat|tu_vi)\)"
)


def test_ca365_all_public_restored_books_human_fields_clean() -> None:
    from fastapi.testclient import TestClient
    from api.main import app

    bids = sorted(
        p.parent.name
        for p in (ROOT / "data/restored_books").glob("*/manifest.json")
        if json.loads(p.read_text(encoding="utf-8")).get("public_domain") is True
    )
    assert len(bids) >= 279

    client = TestClient(app)
    leaks: list[tuple[str, str, list[str]]] = []
    checked = 0
    for bid in bids:
        resp = client.get(f"/api/library/restored-books/{bid}/content")
        if resp.status_code == 403:
            # Sách có rào khoá bản quyền (vd Cheiro) phải giữ 403, bỏ qua quét nội dung.
            continue
        assert resp.status_code == 200, (bid, resp.status_code)
        checked += 1
        j = resp.json()
        fields: list[tuple[str, str]] = []
        if bid == "dong-y-hoang-cuc-thuc-chung-tong-hop":
            fields.append(("content_md", j.get("content_md") or ""))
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
    assert checked >= 275, f"Quá ít sách mở trả 200: {checked}"
    assert leaks == [], f"Còn rò ghi chú nội bộ trên {len(leaks)} vị trí: {leaks[:10]}"

    book_dir = ROOT / "data/restored_books/dong-y-hoang-cuc-thuc-chung-tong-hop"
    md = (book_dir / "content.md").read_text(encoding="utf-8")
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    assert "## 3. Lưu Ý Học Thuật & Cách Đọc Hiểu" in md
    assert "Khuyến Nghị Kỹ Thuật (Đợt Sau)" not in md
    assert manifest["bytes_utf8"] == len(md.encode("utf-8"))
