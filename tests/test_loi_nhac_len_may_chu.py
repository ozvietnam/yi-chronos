"""Lời nhắc (persona) mà mã ĐỌC lúc chạy phải có trong gói Docker (ADR-0028).

23/12/2026: `.dockerignore` bỏ mọi tệp .md, nên trên máy chủ ba sage và trợ lý chat chạy với lời nhắc rỗng suốt nhiều tháng. Hàm đọc
lời nhắc trả chuỗi rỗng khi thiếu tệp, nên không ai thấy lỗi.
"""
import re
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


def _mau(dong: str) -> re.Pattern:
    """Đổi một dòng .dockerignore thành biểu thức chính quy (đủ cho các dạng kho này dùng: **, *, thư mục)."""
    dong = dong.strip("/")
    ra = ""
    i = 0
    while i < len(dong):
        if dong.startswith("**/", i):
            ra, i = ra + "(?:.*/)?", i + 3
        elif dong.startswith("**", i):
            ra, i = ra + ".*", i + 2
        elif dong[i] == "*":
            ra, i = ra + "[^/]*", i + 1
        else:
            ra, i = ra + re.escape(dong[i]), i + 1
    return re.compile(rf"^{ra}(?:/.*)?$")


def _bi_bo(tep: str) -> bool:
    """Luật của Docker: dòng khớp SAU CÙNG quyết định."""
    bo = False
    for dong in (GOC / ".dockerignore").read_text(encoding="utf-8").splitlines():
        dong = dong.strip()
        if dong and not dong.startswith("#") and _mau(dong.removeprefix("!")).match(tep):
            bo = not dong.startswith("!")
    return bo


def test_moi_loi_nhac_deu_vao_goi():
    tep = [str(p.relative_to(GOC)) for p in (GOC / "engine").rglob("prompts/*.md")]
    assert len(tep) >= 10
    assert [t for t in tep if _bi_bo(t)] == []


def test_bo_do_dung_luat_docker():
    assert _bi_bo("docs/roadmap.md") and _bi_bo("CLAUDE.md") and _bi_bo("data/yi_wiki/wiki.sqlite3")
    assert not _bi_bo("README.md") and not _bi_bo("data/tu_vi/so_luat_goc.json") and _bi_bo("data/tu_vi/oracle_cards/a.png")


def test_moi_sage_co_loi_nhac_mac_dinh():
    from engine.ai.prompt_store import AGENT_IDS
    for ma in AGENT_IDS:
        assert len((GOC / "engine/ai/prompts" / f"{ma}.md").read_text(encoding="utf-8")) > 300, ma


def test_bang_vao_duoc_may_chu():
    """`data/` trên máy chủ là ổ gắn ngoài, che bản trong ảnh Docker: bảng phải qua .dockerignore và được chép sang embedded_data/."""
    docker = (GOC / "Dockerfile").read_text(encoding="utf-8")
    for tep in ("kinh_dich/loi_kinh.json", "kinh_dich/loi_nay.json", "mai_hoa/cau_sach.json"):
        assert (GOC / "data" / tep).exists() and not _bi_bo(f"data/{tep}")
        thu = tep.split("/")[0]
        assert f"COPY data/{thu}/ ./embedded_data/{thu}/" in docker


def test_goi_du_lieu_sach_co_w01_w04_vao_duoc_may_chu():
    """`corpus_waves.py` đọc gói JSON từ `docs/nghien-cuu/du-lieu-thi-diem/`; thiếu dòng mở trong `.dockerignore` và `COPY` thì lên container rỗng 0 mục."""
    docker = (GOC / "Dockerfile").read_text(encoding="utf-8")
    mau = "docs/nghien-cuu/du-lieu-thi-diem/yi-corpus-w01-lexicon-4-cot.json"
    assert (GOC / mau).exists() and not _bi_bo(mau)
    assert _bi_bo("docs/roadmap.md") and _bi_bo("docs/nghien-cuu/2026-12-28-cam-nang-trien-khai-wiki-12-tang-cho-dev.md")
    assert "COPY docs/nghien-cuu/du-lieu-thi-diem/*.json ./embedded_data/du-lieu-thi-diem/" in docker
