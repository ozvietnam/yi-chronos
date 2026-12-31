"""Hồi quy YICHRONOS-321 P2: làm sạch 8 nhóm rò rỉ nội bộ/Markdown thô trong yi-wiki concepts."""
from __future__ import annotations

import re
import time
from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

import api.main as main_mod
from engine.yi_wiki.store import (
    clean_public_concept_note,
    clean_public_passage_text,
    filter_public_concepts,
)

client = TestClient(main_mod.app)

_LEAK_RE = re.compile(
    r"(?:\b[a-z_][a-z0-9_]*\.py\b|`|(?<!\w)\*\*|\bengine\b|\bday\s+master\b|\bDM\b|"
    r"\bpolarity\b|\bsystem\s+design\b|\btrade-?off\b|\bconflict\s+of\s+interest\b|"
    r"\bdataset\b|\bvn-specific\b|\b(?:xuan_phan|ha_chi|thu_phan|dong_chi)\b|"
    r"\bhoang_cuc\b|wiki_connect_v1|🎓|^[ \t]*#{1,6}[ \t]+)",
    re.IGNORECASE | re.MULTILINE,
)


def _sample_rows() -> list[dict]:
    return [
        {
            "concept_id": 3802,
            "canonical_vi": "Thiên Ất Quý Nhân",
            "aliases": "[]",
            "category": "than_sat",
            "short_note": "Sao quý nhân hộ mệnh. Polarity: cực tốt.",
        },
        {
            "concept_id": 4051,
            "canonical_vi": "Thần Sát",
            "aliases": "[]",
            "category": "than_sat",
            "short_note": "Sao phụ trong lá số. Mỗi sao có polarity (tốt/xấu/trung tính). Engine `than_sat.py` sàng 15 sao cốt lõi.",
        },
        {
            "concept_id": 8385,
            "canonical_vi": "Thái quá",
            "aliases": '["quá độ"]',
            "category": "ngu_hanh",
            "short_note": "Sinh quá nhiều = phản tác dụng. Engine `dung_than.py` đã model qua Điều Hậu.",
        },
        {
            "concept_id": 8386,
            "canonical_vi": "Bất cập",
            "aliases": '["nhược"]',
            "category": "ngu_hanh",
            "short_note": "Khi DM (Day Master) bất cập → cần Ấn + Tỷ/Kiếp BỔ.",
        },
        {
            "concept_id": 8390,
            "canonical_vi": "Thập Thần",
            "aliases": '["10 thần"]',
            "category": "thap_than",
            "short_note": "10 mối quan hệ giữa Day Master (Nhật chủ) và mỗi Thiên Can khác.",
        },
        {
            "concept_id": 8414,
            "canonical_vi": "Vòng Trường Sinh",
            "aliases": '["12 vòng"]',
            "category": "truong_sinh",
            "short_note": "12 giai đoạn vòng đời của Day Master. Engine `truong_sinh.py` đã implement.",
        },
        {
            "concept_id": 8426,
            "canonical_vi": "Đại Vận",
            "aliases": '["10-year cycle"]',
            "category": "dai_van",
            "short_note": "Chu kỳ 10 năm. Engine `dai_van.py` đã implement.",
        },
        {
            "concept_id": 8437,
            "canonical_vi": "Nhật Chủ",
            "aliases": '["Day Master", "Nhật Can", "Bản Thân"]',
            "category": "concept",
            "short_note": "Thiên Can của Trụ Ngày. Trong engine: `day_master.stem` + `day_master.element`.",
        },
        {
            "concept_id": 8438,
            "canonical_vi": "Cường độ Nhật Chủ",
            "aliases": '["vượng nhược"]',
            "category": "concept",
            "short_note": "Mức độ mạnh yếu của Day Master. Engine: `day_master_assessment.strength_tag`.",
        },
        {
            "concept_id": 8444,
            "canonical_vi": "Bát Tự Hà Lạc",
            "aliases": '["Hà Lạc Lý Số"]',
            "category": "nguyên lý",
            "short_note": "Phái VN-specific kết hợp **Hà Đồ + Lạc Thư + Tứ Trụ + Kinh Dịch**.",
        },
        {
            "concept_id": 8452,
            "canonical_vi": "Thiên Số",
            "aliases": '["Pool of Heaven"]',
            "category": "ha_lac_core",
            "short_note": "Tổng số dương từ Tứ Trụ. Engine `number_pools.py`.",
        },
        {
            "concept_id": 8458,
            "canonical_vi": "Trung Cung Năm",
            "aliases": '["5 centre palace"]',
            "category": "ha_lac_core",
            "short_note": "Số 5 trong Lạc Thư — TRUNG CUNG. Engine flag low-confidence khi gặp số 5.",
            "thuan_viet_giai": "Phái VN phổ thông (Học Năng): mặc định Ly (dương)/Đoài (âm). Engine đánh dấu độ tin thấp khi gặp số 5.",
        },
        {
            "concept_id": 8459,
            "canonical_vi": "Học Năng",
            "aliases": '["Hoc Nang"]',
            "category": "author",
            "short_note": "Tác giả VN của cuốn _Bát Tự Hà Lạc Lược Khảo_, Saigon 1974.",
            "thuan_viet_giai": "Tác giả Việt Nam của cuốn 'Bát Tự Hà Lạc Lược Khảo' (Saigon 1974) — nguồn chính cho engine Hà Lạc trong YI. Truyền thừa phái Hà Lạc VN, nối từ Trần Đoàn (Hi Di tiên sinh).",
        },
        {
            "concept_id": 9148,
            "canonical_vi": "Khổng Minh 7 cách phối hợp đánh giá người — Hoàng Tuấn trích",
            "aliases": '["Khổng Minh"]',
            "category": "nguyên lý",
            "short_note": (
                "## 🎓 KHỔNG MINH 7 cách phối hợp đánh giá người\n\n"
                "**1. Lấy mưu trí** → (system design, debug edge case)\n"
                "**2. Khó khăn** → Stress test phỏng vấn, trade-off, scenario khó\n"
                "**3. Lợi lộc** → offer hấp dẫn nhưng có conflict of interest, deadline, Casual hangout"
            ),
        },
        {
            "concept_id": 9149,
            "canonical_vi": "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn dataset",
            "aliases": '["cụm từ biểu tượng"]',
            "category": "dataset-bieu-tuong",
            "tags_json": '["ha-lac", "hoang-tuan", "dataset", "bieu-tuong", "ngon-ngu-doan"]',
            "short_note": "### Cụm từ Hán-Việt\n- **Bàn thuyên tại liễu**: Con én sầu đậu trên cành liễu",
        },
        {
            "concept_id": 9150,
            "canonical_vi": "Số Mùa cụ thể — Hoàng Tuấn (Xuân Phân/Hạ Chí/Thu Phân/Đông Chí)",
            "aliases": '["số mùa"]',
            "category": "so-mua-tiet-khi",
            "short_note": "**xuan_phan**: 21/3\n**ha_chi**: 21/6\n**thu_phan**: 23/9\n**dong_chi**: 22/12",
        },
        {
            "concept_id": 9188,
            "canonical_vi": "Tam Biến (bách niên tam thế)",
            "aliases": '["thắng tàn khử sát"]',
            "category": "nguyên lý",
            "short_note": "Đây là chỗ THẾ 30 năm gắn nhịp BIẾN của lịch sử — nối engine hoang_cuc.",
            "thuan_viet_giai": "Đây là chỗ nhịp THẾ 30 năm khớp với nhịp biến của lịch sử — nối thẳng engine hoang_cuc.",
        },
        {
            "concept_id": 9227,
            "canonical_vi": "Miếu Vượng Hãm",
            "aliases": None,
            "category": "spine_root",
            "short_note": "★ Nút gốc spine (auto-tạo bởi wiki_connect_v1)",
        },
    ]


def test_filter_public_concepts_cleans_all_ca321_p2_patterns() -> None:
    out = filter_public_concepts(_sample_rows())
    by_id = {c["concept_id"]: c for c in out}
    assert 9227 not in by_id
    assert len(out) == 17

    for c in out:
        for field in ("canonical_vi", "aliases", "short_note", "thuan_viet_giai", "han_viet_giai", "tags_json", "category"):
            val = str(c.get(field) or "")
            assert not _LEAK_RE.search(val), f"Rò tại {c['concept_id']}.{field}: {val!r}"

    assert by_id[3802]["short_note"] == "Sao quý nhân hộ mệnh. Tính chất: cực tốt."
    assert by_id[4051]["short_note"] == "Sao phụ trong lá số. Mỗi sao có tính chất (tốt/xấu/trung tính)."
    assert by_id[8386]["short_note"] == "Khi Nhật Chủ bất cập → cần Ấn + Tỷ/Kiếp BỔ."
    assert by_id[8390]["short_note"] == "10 mối quan hệ giữa Nhật Chủ và mỗi Thiên Can khác."
    assert by_id[8437]["aliases"] == '["Nhật Can", "Bản Thân"]'
    assert by_id[8444]["short_note"] == "Phái đặc thù Việt Nam kết hợp Hà Đồ + Lạc Thư + Tứ Trụ + Kinh Dịch."
    assert by_id[9148]["short_note"].startswith("KHỔNG MINH 7 cách phối hợp đánh giá người\n")
    assert "thiết kế hệ thống, xử lý tình huống biên" in by_id[9148]["short_note"]
    assert "đánh đổi" in by_id[9148]["short_note"]
    assert "xung đột lợi ích" in by_id[9148]["short_note"]
    assert by_id[9149]["canonical_vi"] == "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn"
    assert by_id[9149]["category"] == "bieu-tuong"
    assert by_id[9149]["tags_json"] == '["ha-lac", "hoang-tuan", "bieu-tuong", "ngon-ngu-doan"]'
    assert by_id[9149]["short_note"] == "Cụm từ Hán-Việt\n- Bàn thuyên tại liễu: Con én sầu đậu trên cành liễu"
    assert by_id[9150]["short_note"] == "Xuân Phân: 21/3\nHạ Chí: 21/6\nThu Phân: 23/9\nĐông Chí: 22/12"
    assert by_id[8458]["thuan_viet_giai"] == "Phái VN phổ thông (Học Năng): mặc định Ly (dương)/Đoài (âm)."
    assert by_id[8459]["thuan_viet_giai"] == (
        "Tác giả Việt Nam của cuốn 'Bát Tự Hà Lạc Lược Khảo' (Saigon 1974). "
        "Truyền thừa phái Hà Lạc VN, nối từ Trần Đoàn (Hi Di tiên sinh)."
    )
    assert by_id[9188]["short_note"] == "Đây là chỗ THẾ 30 năm gắn nhịp BIẾN của lịch sử."
    assert by_id[9188]["thuan_viet_giai"] == "Đây là chỗ nhịp THẾ 30 năm khớp với nhịp biến của lịch sử."


def test_concepts_and_by_name_http_endpoints_clean_and_roundtrip() -> None:
    rows = _sample_rows() + [
        {
            "concept_id": 9991,
            "canonical_vi": "Khái niệm nội bộ dataset",
            "aliases": "[]",
            "school": "ha-lac-xuan-cang",
            "category": "ha_lac",
            "short_note": "Tài liệu không thuộc phạm vi công khai.",
        }
    ]
    by_name = {r["canonical_vi"]: r for r in rows}
    seen_params: list[tuple] = []

    fake_conn = MagicMock()

    def _exec(sql: str, params: tuple = ()):
        seen_params.append(params)
        cur = MagicMock()
        row = by_name.get(params[0]) if params else None
        cur.fetchone.return_value = row
        return cur

    fake_conn.execute.side_effect = _exec

    @contextmanager
    def _fake_cm():
        yield fake_conn

    fake_store = MagicMock()
    fake_store._conn = _fake_cm
    fake_store.list_concepts.return_value = filter_public_concepts(rows)

    with patch("engine.yi_wiki.get_store", return_value=fake_store):
        r_list = client.get("/api/yi-wiki/concepts")
        r_raw = client.get(
            "/api/yi-wiki/concepts/by-name",
            params={"name": "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn dataset"},
        )
        r_clean = client.get(
            "/api/yi-wiki/concepts/by-name",
            params={"name": "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn"},
        )
        r_stub = client.get("/api/yi-wiki/concepts/by-name", params={"name": "Miếu Vượng Hãm"})
        r_nonpd = client.get("/api/yi-wiki/concepts/by-name", params={"name": "Khái niệm nội bộ"})
        seen_params.clear()
        r_blank = client.get("/api/yi-wiki/concepts/by-name", params={"name": "   "})
        r_double = client.get("/api/yi-wiki/concepts/by-name", params={"name": "Khái niệm không có dataset"})

    assert r_list.status_code == 200
    assert r_raw.status_code == 200 and r_raw.json()["status"] == "ok"
    assert r_clean.status_code == 200 and r_clean.json()["status"] == "ok"
    assert r_raw.json()["concept"] == r_clean.json()["concept"]
    assert r_clean.json()["concept"]["canonical_vi"] == "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn"
    assert r_clean.json()["concept"]["category"] == "bieu-tuong"
    assert r_stub.status_code == 200 and r_stub.json() == {"status": "not_found"}
    assert r_nonpd.status_code == 200 and r_nonpd.json() == {"status": "not_found"}
    assert r_blank.status_code == 200 and r_blank.json() == {"status": "not_found"}
    assert r_double.status_code == 200 and r_double.json() == {"status": "not_found"}
    assert all(not (p and str(p[0]).endswith(" dataset dataset")) for p in seen_params)
    assert all(not (p and str(p[0]).strip() == "dataset") for p in seen_params)


def test_preserves_passage_headings_and_linear_time() -> None:
    assert clean_public_passage_text("## Cross-ref Tiên Nho") == "## Tham chiếu Tiên Nho"
    for payload in (
        "a" * 40000,
        "**a**" * 8000,
        "## " * 10000,
        "— nối engine " + "a" * 40000,
        "— nối engine " + " " * 40000 + "!",
        " " * 40000 + "X",
        " " * 40000 + "—",
    ):
        t0 = time.perf_counter()
        clean_public_concept_note(payload)
        assert time.perf_counter() - t0 < 0.05

    t1 = time.perf_counter()
    filter_public_concepts([{"concept_id": 1, "canonical_vi": " " * 40000 + "x", "short_note": "ok"}])
    assert time.perf_counter() - t1 < 0.05
