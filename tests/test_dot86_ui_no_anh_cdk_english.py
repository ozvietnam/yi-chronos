"""Hồi quy QA Đợt 86: chuẩn hóa xưng hô 'bạn', bỏ viết tắt 'CDK' và từ tiếng Anh thô trong 3 màn Tử Vi."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CDK_PATH = ROOT / "client/webapp/src/components/ChieuDomKinhPanel.vue"
DS_PATH = ROOT / "client/webapp/src/components/DangSonPanel.vue"
DSP_PATH = ROOT / "client/webapp/src/components/laso/DocSauMuoiPhan.vue"


def _visible_lines(path: Path) -> list[tuple[int, str]]:
    out: list[tuple[int, str]] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if "<style" in raw:
            break
        stripped = raw.strip()
        if stripped.startswith(("//", "/*", "<!--")):
            continue
        cleaned = re.sub(r'@click(?:\.[a-z]+)*(?:="[^"]*")?', "", raw)
        cleaned = re.sub(r':?class="[^"]*"', "", cleaned)
        cleaned = re.sub(r"/api/[a-z0-9/_-]+", "", cleaned)
        cleaned = re.sub(r"/\*.*?\*/", "", cleaned)
        out.append((lineno, cleaned))
    return out


def test_no_anh_pronoun_in_three_tu_vi_components() -> None:
    hits: list[str] = []
    pat = re.compile(r"(?<![A-Za-z0-9_-])(anh|Anh)(?![A-Za-z0-9_-])")
    for path in (CDK_PATH, DS_PATH, DSP_PATH):
        for lineno, line in _visible_lines(path):
            if pat.search(line):
                hits.append(f"{path.name}:L{lineno}: {line.strip()}")
    assert not hits, "Còn sót xưng hô 'anh/Anh':\n" + "\n".join(hits)


def test_no_cdk_acronym_or_raw_english_in_chieu_dom_kinh() -> None:
    hits: list[str] = []
    pat = re.compile(r"(?<![A-Za-z0-9_-])(CDK|click|networking)(?![A-Za-z0-9_-])")
    for lineno, line in _visible_lines(CDK_PATH):
        if pat.search(line):
            hits.append(f"L{lineno}: {line.strip()}")
    assert not hits, "Còn sót 'CDK' / 'click' / 'networking':\n" + "\n".join(hits)


def test_expected_vietnamese_copy_present() -> None:
    cdk = CDK_PATH.read_text(encoding="utf-8")
    ds = DS_PATH.read_text(encoding="utf-8")
    dsp = DSP_PATH.read_text(encoding="utf-8")

    for snippet in (
        "Lá số Chiếu Đởm Kinh của bạn",
        "Mệnh Chiếu Đởm Kinh:",
        "Quan hệ với Mệnh Chiếu Đởm Kinh",
        "Nghĩa cung {{ selectedBranchInfo.branch }} cho bạn",
        "Bạn cần <b>đăng nhập</b> để luận",
        "bạn nên <b>luận TOÀN BỘ 12 cung trong 1 lần</b>",
        "bấm chọn chi nào cũng có sẵn luôn",
        "Luận TOÀN BỘ 12 cung Chiếu Đởm Kinh",
        "kết nối, giao thương, kinh doanh",
    ):
        assert snippet in cdk, f"Thiếu chuỗi chuẩn trong ChieuDomKinhPanel.vue: {snippet}"

    assert "việc bạn vận hành" in ds
    assert "Bạn cần <b>đăng nhập</b> để dùng luận giải sâu" in dsp
