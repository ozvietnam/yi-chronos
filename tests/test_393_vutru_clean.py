# -*- coding: utf-8 -*-
"""Hồi quy [393-VU-TRU-01]: sạch Hán giản thể, diễn giải Tầng 1 ở Vũ Trụ & giữ tên sao kỹ thuật.

Kiểm trực tiếp trên `GET /api/universe-now`, `POST /api/vu-tru/luc` và `GET /api/natal-universe`:
1. `$.luc.phai[7].cau` dùng 100% Hán phồn thể chuẩn cổ tịch (không còn `为`, `临`, `无`, `讼`, `遁`, `师`, `谦`, `复`).
2. `0` chữ Hán giản thể xuất hiện trên toàn bộ payload của `/api/universe-now` & `/api/vu-tru/luc`.
3. `$.luc.phai[2]` (`cach`, `sach`, `o[].loi`) thuần Việt đời thường — sạch `'Cung Mệnh'`, `'cung Mệnh'`, `'Thất Sát'`;
   trường cấu trúc kỹ thuật `o[].sao` vẫn giữ nguyên đủ 14 chính tinh kèm `plain_label`.
4. Nguồn dẫn trên `/api/universe-now` và `/api/vu-tru/luc` không rò tên sách hiện đại/non-PD hay `.pdf`.
5. `GET /api/natal-universe` vẫn giữ tên sao gốc kỹ thuật `'Thất Sát'` trong `dia_ban.cung[].chinh_tinh[].name`
   và bổ sung `plain_label` đời thường (không phá schema tra cứu sao theo tên).
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

EXPECTED_HOANG_CUC_CAU = (
    "乾為夏至,泰、履為立夏,臨、同人為春分,明夷、無妄為立春 … "
    "姤亦為夏至,訟、升為立秋,遯、師為秋分,謙、否為立冬,坤、復為冬至。"
)

# Tập chữ Hán giản thể (và dị thể `遁` thay cho quẻ `遯`) — không chứa chữ đồng hình phồn/giản.
SIMPLIFIED_CJK_CHARS = set(
    "为临无讼遁师谦复"
    "剥随蛊观噬贲颐过恒尽丰涣节离壮晋损归济"
    "发门风马龙龟齐齿长东车书见贝言议论说语读谁请让计认记订证识试诗详诉译"
    "数术时经传图阴阳气运岁历节宫"
    "杀财伤禄权"
)

NON_PD_SOURCES = (
    "Ngô Tất Tố",
    "Thiệu Vĩ Hoa",
    "Thái Thứ Lang",
    "Vân Đằng",
    "Xuân Cang",
    "Đàm Liên",
    "Kim Thuyết",
    "Tân Biên",
    ".pdf",
    "khoahoctamlinh",
)


def _iter_strings(obj: object, path: str = "$"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _iter_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _iter_strings(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


@pytest.fixture(scope="module")
def client() -> TestClient:
    from api.main import app

    return TestClient(app)


@pytest.mark.parametrize(
    "method,url,json_body",
    [
        ("GET", "/api/universe-now", None),
        ("POST", "/api/vu-tru/luc", {"at": "1990-05-17T08:30", "timezone": "Asia/Ho_Chi_Minh"}),
    ],
)
def test_vutru_no_simplified_cjk_and_no_non_pd(
    client: TestClient, method: str, url: str, json_body: dict | None
) -> None:
    resp = client.get(url) if method == "GET" else client.post(url, json=json_body)
    assert resp.status_code == 200, resp.text
    body = resp.json()

    phai = body["luc"]["phai"]
    assert phai[7]["id"] == "hoang_cuc"
    assert phai[7]["cau"] == EXPECTED_HOANG_CUC_CAU

    simplified_hits = []
    non_pd_hits = []
    for path, val in _iter_strings(body):
        bad_chars = sorted(set(val) & SIMPLIFIED_CJK_CHARS)
        if bad_chars:
            simplified_hits.append((path, "".join(bad_chars), val))
        for bad_src in NON_PD_SOURCES:
            if bad_src.casefold() in val.casefold():
                non_pd_hits.append((path, bad_src, val))

    assert not simplified_hits, f"Còn chữ Hán giản thể: {simplified_hits}"
    assert not non_pd_hits, f"Rò nguồn sách ngoài PD / tệp nội bộ: {non_pd_hits}"


@pytest.mark.parametrize(
    "method,url,json_body",
    [
        ("GET", "/api/universe-now", None),
        ("POST", "/api/vu-tru/luc", {"at": "1990-05-17T08:30", "timezone": "Asia/Ho_Chi_Minh"}),
    ],
)
def test_vutru_phai_tu_vi_plain_layer1_and_preserves_technical_stars(
    client: TestClient, method: str, url: str, json_body: dict | None
) -> None:
    resp = client.get(url) if method == "GET" else client.post(url, json=json_body)
    assert resp.status_code == 200, resp.text
    tu_vi = resp.json()["luc"]["phai"][2]
    assert tu_vi["id"] == "tu_vi"

    for field in ("cach", "sach"):
        for raw_term in ("Cung Mệnh", "cung Mệnh", "Thất Sát"):
            assert raw_term not in tu_vi[field], (field, raw_term, tu_vi[field])

    total_stars = 0
    saw_that_sat = False
    for cell in tu_vi["o"]:
        assert "Nô Bộc" not in cell["nhan"]
        for raw_term in ("Cung Mệnh", "cung Mệnh", "Thất Sát"):
            assert raw_term not in cell["loi"], (cell["nhan"], raw_term, cell["loi"])
        assert cell["plain_label"] and isinstance(cell["plain_label"], str)
        total_stars += len(cell["sao"])
        if "Thất Sát" in cell["sao"]:
            saw_that_sat = True
            assert "quyết đoán" in cell["plain_label"]
            assert "quyết đoán" in cell["loi"]

    assert total_stars == 14
    assert saw_that_sat is True
    assert tu_vi["o"][tu_vi["dang"]]["nhan"].endswith(" · Mệnh")


def test_natal_universe_keeps_canonical_star_name_and_adds_plain_label(client: TestClient) -> None:
    resp = client.get("/api/natal-universe", params={"at": "1990-05-17T08:30:00"})
    assert resp.status_code == 200, resp.text
    cung = resp.json()["dia_ban"]["cung"]
    assert len(cung) == 12

    stars = [s for c in cung for s in c["chinh_tinh"]]
    assert len(stars) == 14
    that_sat = [s for s in stars if s["name"] == "Thất Sát"]
    assert len(that_sat) == 1
    assert "quyết đoán" in that_sat[0]["plain_label"]
    assert all(s.get("plain_label") for s in stars)
