"""ADR-0032: cổng Tử Vi nào cũng phải có người gọi, hoặc ghi rõ vì sao giữ. Ngày 23/12/2026 bỏ 26 cổng không màn hình nào gọi."""
from __future__ import annotations

import re
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
# Cổng không màn hình nào của trang gọi mà vẫn giữ, kèm lý do. App chat gọi nhóm /api/sync/*, nên nhóm ấy không xét ở đây.
GIU: dict[str, str] = {
    "/api/tu-vi/holistic-verify": "Đợt 343 nối giao diện kiểm chứng toàn cục chống Đoạn kiến ngay sau khi API gộp.",
}


def _goi_o_giao_dien() -> str:
    return "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in (GOC / "client/webapp/src").rglob("*")
                     if f.suffix in (".vue", ".js") and ".test." not in f.name)


def test_cong_tu_vi_nao_cung_co_nguoi_goi():
    chu = _goi_o_giao_dien()
    chu += "\n" + chu.replace("${URL}", "/api/tu-vi/phe-menh-sau")          # composables/useBaiDocSau.js ghép địa chỉ
    cong = {m[1] for l in (GOC / "tests/api_route_inventory.txt").read_text(encoding="utf-8").splitlines()
            if (m := re.match(r"[A-Z]+ (/api/(?:tu-vi|yi-wiki/glossary)/\S+)$", l))}
    assert len(cong) > 20
    thua = {c for c in cong if not re.search(r"[^\s'\"`]*".join(re.escape(x) for x in re.split(r"\{[^}]+\}", c)) + r"(?![\w-]|/[a-z])", chu)}
    assert thua == set(GIU), f"không ai gọi: {sorted(thua - set(GIU))}; ghi giữ mà nay có người gọi hoặc đã bỏ: {sorted(set(GIU) - thua)}"
