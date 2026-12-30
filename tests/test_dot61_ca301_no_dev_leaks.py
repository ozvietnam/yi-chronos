"""Kiểm thử Đợt 61 (QA Ca 301 & V6): chặn rò từ tiếng Anh/nội bộ trên giao diện và API Tử Vi."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TARGET_FILES = [
    "client/webapp/src/components/laso/GhiChuLaSo.vue",
    "client/webapp/src/components/laso/NetGiongLichSu.vue",
    "client/webapp/src/components/VongSaoLibraryPanel.vue",
    "client/webapp/src/components/TuViVsCDKCompare.vue",
    "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue",
    "client/webapp/src/components/ChieuDomKinhPanel.vue",
    "api/tu_vi_routes.py",
    "engine/tu_vi/thien_quan_typology.py",
    "engine/tu_vi/vong_sao.py",
]

FORBIDDEN_UI_RE = re.compile(
    r"Iron Rule #6|Iron Rule #3|Iron #4/#6/#8|Paradigm tension|match score|roster đầy đủ|"
    r"Cảnh báo paradigm|Paradigm CHUNG|Paradigm Bắc phái|paradigm note|"
    r"Paradigm kết quyển|archetype CHUNG|KHÔNG predict|cùng birth|chi raw|"
    r"convention âm-dương ĐẢO|an sao formula",
    re.I,
)


def test_ca301_tu_vi_ui_and_api_strings_vietnamized() -> None:
    hits = []
    for rel in TARGET_FILES:
        txt = (ROOT / rel).read_text(encoding="utf-8")
        in_py_doc = False
        for lineno, line in enumerate(txt.splitlines(), 1):
            stripped = line.strip()
            if rel.endswith(".vue") and (stripped.startswith("*") or stripped.startswith("<!--")):
                continue
            if rel.endswith(".py"):
                if stripped.startswith("#"):
                    continue
                if '"""' in stripped:
                    if stripped.count('"""') == 1:
                        in_py_doc = not in_py_doc
                    continue
                if in_py_doc:
                    continue
            m = FORBIDDEN_UI_RE.search(line)
            if m:
                hits.append((rel, lineno, m.group(0)))
    assert hits == [], f"Remaining dev/English leaks: {hits}"
