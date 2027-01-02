"""Hồi quy [381-YW-DATA-01]: khử trùng case-studies, làm sạch authors, sửa tác giả work_id 13."""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as main_mod
from engine.yi_wiki.store import (
    WikiStore,
    clean_public_author_bio,
    clean_public_author_era,
    clean_public_author_hermeneutic,
    dedupe_case_studies,
    filter_public_concepts,
)

client = TestClient(main_mod.app)


def _seed_test_db(db_path: Path) -> WikiStore:
    store = WikiStore(db_path)
    now = int(time.time())
    with store._conn() as conn:
        authors = [
            (10, "Thiệu Vĩ Hoa", "邵伟华", 5, "hiện-đại", "tu_binh_ba_tu",
             "Sinh 1936, mất 2020. Đại sư Trung Quốc đương đại về Chu Dịch + Tử Bình.", None, now),
            (106, "Thang Hành Dịch", "汤行易", 5, "hiện-đại", "đồ-giải-mai-hoa",
             "Biên soạn 图解梅花易数 — 500 tranh + 100k chữ giải dễ hiểu cho 'Zero Kinh Dịch, Zero Cổ Văn'.",
             "", now),
            (139, "Xuân Cang", "春耕", 2, "viet-nam-hien-dai", "ha-lac-viet-nam",
             "Nhà Hà Lạc Lý Số Việt Nam, kế thừa Học Năng.", None, now),
            (140, "Hoàng Tuấn", None, 3, "viet-nam-hien-dai", "tuong-so-khoa-hoc",
             'Đại tá, GS, Giám đốc BV 19-8 Bộ Công an. Tác giả "Lý Thuyết Tượng Số + Phép Tính Số Hà Lạc" (375p). '
             "Paradigm KHOA HỌC + Y HỌC hiện đại nhìn về Dịch học. Cross-link engine YI-Chronos: Khổng Minh 7 cách.",
             None, now),
            (141, "Tử Vi Bôn Ba", None, 5, "hiện đại (2026)", "tu_vi_bon_ba",
             "Trường phái Tử Vi hiện đại VN: lá số là bản đồ sống theo thời gian thực.",
             "Tái định nghĩa khái niệm + quán chiếu Ngũ Uẩn vào sao và cung; chống gieo sợ hãi", now),
            (142, "Lê Văn Sửu", None, 3, "hiện đại VN", None, None, None, now),
            (143, "Huy Tuấn Tử Vi", None, 5, "hiện đại (2026)", "tu_vi_huy_tuan",
             "Trường phái Tử Vi hiện đại VN. Mạnh về cách cục cổ điển + đính chính an sao + lý ngũ hành địa chi. "
             "Đưa vào hệ CHỌN LỌC 4 lớp, tách school riêng, attribution rõ.",
             "Tử Vi Trung Châu phái hiện đại VN: nặng kỹ thuật cách cục/Tứ Hóa/miếu-hãm, chống mê tín. "
             "CẢNH BÁO: paradigm gốc nghiêng predict/định mệnh — hệ chỉ dùng lớp kỹ thuật + tinh thần aligned.",
             now),
            (144, "Nguyệt Đồ Số Mệnh", None, 5, "hiện đại (2024-2026)", "nguyet_do_so_menh",
             "Trường phái Tử Vi thực hành hiện đại VN. Giàu cách cục cung Phu Thê + Tử Tức (hôn nhân, con cái, duyên xa). "
             "Đưa vào hệ CHỌN LỌC, tách school riêng, nhiều cách cục MỚI ứng viên engine.",
             "Tử Vi cách cục THỰC HÀNH (đậm cung Phu Thê/Tử Tức/Tài) + nạp âm dân gian. "
             "CẢNH BÁO: nhiều đoạn predict cứng.",
             now),
        ]
        conn.executemany(
            """INSERT INTO authors
               (author_id, name_vi, name_zh, tier_in_lineage, era, worldview_school,
                bio_summary, hermeneutic_style, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            authors,
        )
        conn.executemany(
            """INSERT INTO works
               (work_id, author_id, title_vi, title_zh, role, corpus_id, is_canonical, notes, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            [
                (12, 10, "Dự Đoán Theo Tứ Trụ", "四柱預測學", "translation",
                 "du-doan-tu-tru-thieu-vy-hoa", 1, "Bát Tự — Thiệu Vĩ Hoa (school tu_binh_ba_tu)", now),
                (13, 10, "Bát Tự Hà Lạc Và Quỹ Đạo Đời Người", "八字河洛與人生軌道", "translation",
                 "bat-tu-ha-lac-va-quy-dao-doi-nguoi", 1, "Bát Tự — Thiệu Vĩ Hoa (school tu_binh_ba_tu)", now),
            ],
        )
        first_4 = [
            (88, "Quan Mai Hoa — 2 chim sẻ tranh cành ngã (p.64-66)", '{"year": "Thìn (5)"}',
             "Cách", "Đúng", 1.0, "Mai Hoa Dịch Số (VN) trang 64-66"),
            (88, "Mẫu Đơn — hoa nở rực, dự đoán bị huỷ (p.66-68)", '{"year": "Tị (6)"}',
             "Cấu", "Đúng", 1.0, "Mai Hoa Dịch Số (VN) trang 66-68"),
            (0, "Hàng xóm gõ cửa đêm đông — mượn búa (p.69-71)", '{"season": "đầu đông"}',
             "Búa", "Đúng", 1.0, "Mai Hoa Dịch Số (VN) trang 69-71"),
            (0, "Kim Nhật Động Tĩnh Như Hà — đoán tiệc tối (p.71-73)", '{"trigger": "6 chữ"}',
             "Thăng", "Đúng", 1.0, "Mai Hoa Dịch Số (VN) trang 71-73"),
        ]
        cid = 1
        for rep in range(12):
            for mid, ev, inp, pred, act, acc, src in first_4:
                conn.execute(
                    """INSERT INTO case_studies
                       (case_id, method_id, historical_event, inputs_recorded,
                        output_predicted, output_actual, accuracy_score, source_book, created_at)
                       VALUES (?,?,?,?,?,?,?,?,?)""",
                    (cid, mid, ev, inp, pred, act, acc, src, now + rep),
                )
                cid += 1
        # Hai ca cùng tiêu đề nhưng khác trang nguồn phải được giữ nguyên
        conn.execute(
            """INSERT INTO case_studies
               (case_id, method_id, historical_event, inputs_recorded,
                output_predicted, output_actual, accuracy_score, source_book, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (cid, 5, "Chim khách kêu báo tin vui", "Chim khách kêu", "Tin vui", "", 0.0,
             "thieu-khang-tiet-tq:p138", now),
        )
        conn.execute(
            """INSERT INTO case_studies
               (case_id, method_id, historical_event, inputs_recorded,
                output_predicted, output_actual, accuracy_score, source_book, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (cid + 1, 5, "Chim khách kêu báo tin vui", "Chim khách kêu", "Tin vui", "", 0.0,
             "thieu-khang-tiet-tq:p139", now),
        )
        conn.commit()
    return store


def test_case_studies_endpoint_and_store_dedupe_4x12(tmp_path: Path) -> None:
    store = _seed_test_db(tmp_path / "wiki.sqlite3")
    assert len(store.list_case_studies()) == 6

    with patch("engine.yi_wiki.get_store", return_value=store):
        with patch("api.auth.get_current_user", return_value=None):
            r_guest = client.get("/api/yi-wiki/case-studies")
        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            r_owner = client.get("/api/yi-wiki/case-studies")
    assert r_guest.status_code == 200 and r_owner.status_code == 200
    guest_cases = r_guest.json()["case_studies"]
    owner_cases = r_owner.json()["case_studies"]
    # Chủ trang giữ cả p138 & p139 (khác source_book); khách ẩn source_book nên khử trùng cả bản hiển thị trùng hệt
    assert len(owner_cases) == 6
    assert [c["case_id"] for c in owner_cases[:4]] == [1, 2, 3, 4]
    assert len(guest_cases) == 5
    assert [c["case_id"] for c in guest_cases[:4]] == [1, 2, 3, 4]
    assert guest_cases[4]["source_book"] == ""
    assert "thieu-khang-tiet-tq" not in r_guest.text
    assert len(dedupe_case_studies(owner_cases)) == len(owner_cases)
    assert len(dedupe_case_studies(guest_cases)) == len(guest_cases)


def test_extract_case_studies_insert_is_idempotent(tmp_path: Path) -> None:
    src = Path(__file__).resolve().parents[1] / "engine/yi_wiki/extract.py"
    code = src.read_text(encoding="utf-8")
    assert "SELECT 1 FROM case_studies" in code
    assert "Zero Kinh Dịch" not in code
    assert "Zero Cổ Văn" not in code

    db_path = tmp_path / "wiki.sqlite3"
    WikiStore(db_path)
    sample = (88, "Quan Mai Hoa", '{"a": 1}', "Cách", "Đúng", 1.0, "Mai Hoa Dịch Số (VN) trang 64-66")
    with sqlite3.connect(db_path) as conn:
        for _ in range(3):
            exists = conn.execute(
                "SELECT 1 FROM case_studies WHERE method_id=? AND historical_event=? AND source_book=? LIMIT 1",
                (sample[0], sample[1], sample[6]),
            ).fetchone()
            if exists is None:
                conn.execute(
                    """INSERT INTO case_studies
                       (method_id, historical_event, inputs_recorded, output_predicted,
                        output_actual, accuracy_score, source_book, created_at)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    (*sample, int(time.time())),
                )
        conn.commit()
        assert conn.execute("SELECT COUNT(*) FROM case_studies").fetchone()[0] == 1


def test_authors_endpoint_cleans_internal_notes_years_jargon_and_empty_bio(tmp_path: Path) -> None:
    store = _seed_test_db(tmp_path / "wiki.sqlite3")
    with (
        patch("engine.yi_wiki.get_store", return_value=store),
        patch("api.auth.get_current_user", return_value=None),
    ):
        r_list = client.get("/api/yi-wiki/authors")
        r_143 = client.get("/api/yi-wiki/authors/143")
        r_144 = client.get("/api/yi-wiki/authors/144")

    assert r_list.status_code == 200
    by_id = {a["author_id"]: a for a in r_list.json()["authors"]}
    for aid in (141, 143, 144):
        assert by_id[aid]["era"] == "hiện đại"
        assert "2026" not in by_id[aid]["era"]

    for bad in ("CHỌN LỌC", "tách school", "ứng viên engine", "attribution rõ", "Zero Kinh Dịch", "Zero Cổ Văn"):
        assert bad not in r_list.text, bad

    assert "người mới chưa biết Kinh Dịch hay cổ văn" in by_id[106]["bio_summary"]
    assert by_id[142]["bio_summary"].strip() != ""
    for bad_lvs in ("Học Thuyết Âm Dương Ngũ Hành", "ÂDNH", "Quảng Tây"):
        assert bad_lvs not in by_id[142]["bio_summary"]
    assert "Paradigm" not in by_id[140]["bio_summary"]
    assert "YI-Chronos" not in by_id[140]["bio_summary"]

    assert r_143.status_code == 200 and r_144.status_code == 200
    for resp in (r_143, r_144):
        herm = resp.json()["author"]["hermeneutic_style"]
        assert "CẢNH BÁO" not in herm and "predict" not in herm.lower()
        assert "CHỌN LỌC" not in resp.json()["author"]["bio_summary"]

    assert clean_public_author_era("hiện đại (2024-2026)") == "hiện đại"
    assert clean_public_author_era("hiện đại (2026)") == "hiện đại"
    assert clean_public_author_era("Tống (北宋)") == "Tống (北宋)"
    assert clean_public_author_bio("", name_vi="Vô Danh", era="cổ đại") == "Tác giả, học giả (cổ đại)."
    assert clean_public_author_hermeneutic("Phương pháp cổ điển. CẢNH BÁO: ghi chú nội bộ.") == "Phương pháp cổ điển."


def test_author_sanitizers_linear_time_on_40k_spaces() -> None:
    ws = " " * 40_000
    t0 = time.perf_counter()
    assert clean_public_author_era(f"a{ws}(2026)!") == f"a{ws}(2026)!"
    assert clean_public_author_era(f"hiện đại{ws}(2024-2026)") == "hiện đại"
    assert clean_public_author_era(f"a{ws}({ws}2026{ws})") == "a"
    assert clean_public_author_hermeneutic(f"x{ws}CẢNH") == "x CẢNH"
    assert clean_public_author_hermeneutic(f"Phương pháp{ws}CẢNH BÁO: nội bộ") == "Phương pháp"
    assert clean_public_author_hermeneutic(f"Phương pháp{ws}") == "Phương pháp"
    elapsed = time.perf_counter() - t0
    assert elapsed < 0.05, f"Quá chậm: {elapsed:.4f}s"


def test_works_reassigns_work_13_to_xuan_cang_and_keeps_copyright_lock(tmp_path: Path) -> None:
    store = _seed_test_db(tmp_path / "wiki.sqlite3")
    with (
        patch("engine.yi_wiki.get_store", return_value=store),
        patch("api.auth.get_current_user", return_value=None),
    ):
        r_all = client.get("/api/yi-wiki/works")
        r_a10 = client.get("/api/yi-wiki/works", params={"author_id": 10})
        r_a139 = client.get("/api/yi-wiki/works", params={"author_id": 139})
        r_detail_10 = client.get("/api/yi-wiki/authors/10")
        r_detail_139 = client.get("/api/yi-wiki/authors/139")

    assert r_all.status_code == 200
    by_wid = {w["work_id"]: w for w in r_all.json()["works"]}
    assert by_wid[12]["author_id"] == 10
    assert by_wid[13]["author_id"] == 139
    assert by_wid[13]["corpus_id"] is None
    assert "Thiệu Vĩ Hoa" not in by_wid[13]["notes"]
    assert "tu_binh_ba_tu" not in by_wid[13]["notes"]
    assert by_wid[13]["notes"] == "Hà Lạc — Xuân Cang"

    assert [w["work_id"] for w in r_a10.json()["works"]] == [12]
    assert [w["work_id"] for w in r_a139.json()["works"]] == [13]
    assert [w["work_id"] for w in r_detail_10.json()["works"]] == [12]
    assert [w["work_id"] for w in r_detail_139.json()["works"]] == [13]

    # Khóa bản quyền ha-lac-xuan-cang trong filter_public_concepts phải giữ nguyên tuyệt đối
    blocked = filter_public_concepts([
        {"concept_id": 1, "school": "ha-lac-xuan-cang", "canonical_vi": "Quẻ Hà Lạc", "short_note": "Nội dung."},
        {"concept_id": 2, "school": "ha_lac", "canonical_vi": "Mục sạch", "short_note": "Nguồn: Xuân Cang."},
        {"concept_id": 3, "school": "ha_lac", "canonical_vi": "Mục sạch PBC", "short_note": "Bình tổng quan PBC."},
        {"concept_id": 4, "school": "tu_vi", "canonical_vi": "Tử Vi", "short_note": "Sao đế tinh."},
    ])
    assert [c["concept_id"] for c in blocked] == [4]

    # Đảm bảo JSON công khai của endpoint test không chứa khóa bí mật hay dữ liệu cá nhân giả
    assert "bat-tu-ha-lac-va-quy-dao-doi-nguoi" not in json.dumps(r_all.json(), ensure_ascii=False)

    # Kiểm tra script ingest gốc không còn gán nhầm bat-tu-ha-lac-va-quy-dao-doi-nguoi cho author_id=10
    import importlib.util

    script_path = Path(__file__).resolve().parents[1] / "scripts/ingest_bat_tu_thieu_vi_hoa.py"
    spec = importlib.util.spec_from_file_location("ingest_bat_tu_thieu_vi_hoa", script_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    assert mod.resolve_book_author(store, "bat-tu-ha-lac-va-quy-dao-doi-nguoi") == (139, "Hà Lạc — Xuân Cang")
    assert mod.resolve_book_author(store, "du-doan-tu-tru-thieu-vy-hoa")[0] == 10


def test_dedupe_case_studies_near_duplicates_8_pairs_and_guards() -> None:
    def _row(
        cid: int,
        event: str,
        pred: str,
        act: str = "",
        *,
        method_id: int = 5,
        inputs: object = None,
        acc: float = 0.0,
        src: str = "",
    ) -> dict:
        return {
            "case_id": cid,
            "method_id": method_id,
            "historical_event": event,
            "inputs_recorded": {} if inputs is None else inputs,
            "output_predicted": pred,
            "output_actual": act,
            "accuracy_score": acc,
            "source_book": src,
        }

    pairs = [
        _row(
            53,
            "Ví dụ bói chữ 'đối' (對)",
            "Thượng quẻ Ly, hạ quẻ Ly, quẻ gốc Ly, động hào 2, quẻ biến Hỏa Thiên Đại Hữu.",
            "Không ghi",
        ),
        _row(
            113,
            "Ví dụ bói chữ 'đối' (對)",
            "Thượng quẻ Ly (3), hạ quẻ Ly (3), quẻ gốc Ly; động hào 2, quẻ biến Hỏa Thiên Đại Hữu.",
            "",
        ),
        _row(
            80,
            "Tạ Thạch xem chữ '春' cho Tống Cao Tông",
            "Chữ '春' trên là đầu chữ 'Tần', dưới là 'Nhật', đầu Tần quá nặng đè mất ánh sáng, ám chỉ Tần Cối chuyên quyền.",
            "Tần Cối căm ghét, đày Tạ Thạch ra biên viễn.",
        ),
        _row(
            434,
            "Tạ Thạch xem chữ '春' cho Tống Cao Tông",
            "Đầu chữ '秦' quá nặng, đè cho mặt trời mất ánh sáng (ám chỉ Tần Cối chuyên quyền)",
            "Tạ Thạch bị Tần Cối đày ra biên viễn",
        ),
        _row(
            85,
            "Ba nhà họ Điền, Vương, Hàn cùng làm nhà vào giờ Ngọ ngày mùng 1 tháng Chạp năm Dần",
            "Nhà họ Điền: quẻ Thủy Phong Tỉnh biến Địa Phong Thăng, phát đạt sau 29 năm rồi bị phá. "
            "Nhà họ Vương: quẻ Lôi Hỏa Phong biến Chấn, sau 22 năm bị lửa thiêu. "
            "Nhà họ Hàn: quẻ Ích biến Trung Phu, sau 31 năm gặp năm Thân Dậu bị phá hủy.",
            "Không ghi rõ kết quả thực tế.",
        ),
        _row(
            468,
            "Ba nhà họ Điền, Vương, Hàn cùng làm nhà vào giờ Ngọ ngày mùng 1 tháng Chạp năm Dần",
            "Nhà họ Điền: quẻ Thủy Phong Tỉnh biến Địa Phong Thăng, thể Tốn Mộc dụng Khảm Thủy sinh, "
            "tốt nhưng có Đoài Kim khắc, lo tổn thất năm Dậu, tiến ích năm Hợi Tý, phát đạt, sau 29 năm bị phá hủy. "
            "Nhà họ Vương: quẻ Lôi Hỏa Phong biến Chấn, thể Chấn Mộc dụng Ly Hỏa tiết khí, hao tài, thị phi đàn bà, sau 22 năm bị lửa thiêu. "
            "Nhà họ Hàn: quẻ Ích biến Trung Phu, thể Tốn, biến Đoài khắc, kiện tụng năm Dậu, bệnh tật năm Thân Dậu, sau 31 năm bị phá hủy.",
            "Không ghi kết quả thực tế.",
        ),
        _row(86, "Hán Cao Tổ bị vây ở Huỳnh Dương", "Cuối cùng không thể dập tắt", "Không rõ"),
        _row(496, "Hán Cao Tổ bị vây ở Huỳnh Dương", "Cuối cùng không thể dập tắt.", "Không rõ kết quả cụ thể."),
        _row(174, "Cú mèo kêu điềm chẳng lành", "Điềm chẳng lành", ""),
        _row(178, "Cú mèo kêu điềm chẳng lành", "Chẳng lành", ""),
        _row(212, "Gà mái gáy sớm tối", "Âm khí quá thịnh, gia đạo suy thoái", ""),
        _row(217, "Gà mái gáy sớm tối", "Nhà đó âm khí quá thịnh, gia đạo sẽ dần suy bại", ""),
        _row(273, "Người đứng bên cạnh cây", "Chữ 'nghỉ' (休), việc không thành công", ""),
        _row(278, "Người đứng bên cạnh cây", "Chữ '休' (nghỉ), biểu thị việc không thành công.", ""),
        _row(347, "Chu Tước gặp Thủy", "Nên phòng ngừa tai họa quấn thân.", ""),
        _row(353, "Chu Tước gặp Thủy", "Kỵ, tai họa đeo bám", ""),
    ]

    deduped = dedupe_case_studies(pairs)
    assert [r["case_id"] for r in deduped] == [113, 80, 468, 496, 174, 217, 278, 347]
    # Lũy đẳng khi gọi lại lần 2
    assert dedupe_case_studies(deduped) == deduped

    # Ưu tiên bản có output_actual mang nghĩa thực tế dù output_predicted ngắn hơn
    act_pref = dedupe_case_studies([
        _row(
            601,
            "Sự kiện mẫu ưu tiên thực tế",
            "Dự đoán việc cầu tài có kết quả tốt nhưng phải chờ thêm nhiều ngày",
            "Không ghi rõ kết quả thực tế.",
        ),
        _row(602, "sự kiện mẫu ưu tiên thực tế ", "Việc cầu tài tốt", "Đúng thực tế."),
    ])
    assert [r["case_id"] for r in act_pref] == [602]

    # Không gộp 2 bản cùng sự kiện khi khác nghĩa (vd chung < 2 từ hoặc đối lập)
    diff_meaning = dedupe_case_studies([
        _row(621, "Bói cùng sự kiện", "Đoán: tốt"),
        _row(622, "Bói cùng sự kiện", "Đoán: xấu"),
        _row(623, "Bói cùng sự kiện", "Đoán: tốt, thuận lợi và có quý nhân"),
    ])
    assert [r["case_id"] for r in diff_meaning] == [623, 622]

    # Câu actual bắt đầu bằng "Không rõ" nhưng có kết quả thật vẫn được tính là meaningful
    partial_unknown = dedupe_case_studies([
        _row(611, "Sự kiện kết quả một phần", "Dự đoán ngang nhau", ""),
        _row(612, "Sự kiện kết quả một phần", "Dự đoán ngang nhau", "Không rõ ngày giờ nhưng thực tế thành công"),
    ])
    assert [r["case_id"] for r in partial_unknown] == [612]

    # Chuỗi không mang nghĩa thực tế mới bổ sung không thắng bản có actual thật
    placeholder_variants = dedupe_case_studies([
        _row(631, "Sự kiện thử placeholder", "Việc cầu tài tốt", "Không ghi kết quả cụ thể."),
        _row(632, "Sự kiện thử placeholder", "Việc cầu tài tốt", "Không ghi rõ kết quả cụ thể."),
        _row(633, "Sự kiện thử placeholder", "Việc cầu tài tốt", "Không rõ kết quả thực tế."),
        _row(634, "Sự kiện thử placeholder", "Việc cầu tài tốt", "Thành công."),
    ])
    assert [r["case_id"] for r in placeholder_variants] == [634]

    # Không gộp 2 bản khác source_book hoặc cùng source_book nhưng không rỗng
    same_or_diff_book = dedupe_case_studies([
        _row(701, "Chim khách kêu báo tin vui", "Tin vui A", "", src="thieu-khang-tiet-tq:p138"),
        _row(702, "Chim khách kêu báo tin vui", "Tin vui B dài hơn", "", src="thieu-khang-tiet-tq:p139"),
        _row(703, "Ca trong cùng sách", "Giải thích 1", "", src="sach-co:p10"),
        _row(704, "Ca trong cùng sách", "Giải thích 2 dài hơn", "", src="sach-co:p10"),
    ])
    assert [r["case_id"] for r in same_or_diff_book] == [701, 702, 703, 704]

    # Không gộp 2 bản historical_event rỗng
    empty_events = dedupe_case_studies([
        _row(801, "", "Dự đoán A"),
        _row(802, "   ", "Dự đoán B"),
    ])
    assert [r["case_id"] for r in empty_events] == [801, 802]

    # Không gộp 2 bản khác accuracy_score hoặc khác inputs_recorded (kể cả 0/False/None)
    diff_score_or_inputs = dedupe_case_studies([
        _row(901, "Sự kiện giống nhau", "Dự đoán A", acc=0.0),
        _row(902, "Sự kiện giống nhau", "Dự đoán B", acc=1.0),
        _row(903, "Sự kiện khác đầu vào", "Dự đoán A", inputs={"a": 1}),
        _row(904, "Sự kiện khác đầu vào", "Dự đoán B", inputs={"a": 2}),
        _row(905, "Sự kiện khác đầu vào falsy", "Dự đoán A", inputs=0),
        _row(906, "Sự kiện khác đầu vào falsy", "Dự đoán B", inputs=""),
        _row(907, "Sự kiện khác đầu vào falsy", "Dự đoán C", inputs=False),
    ])
    assert [r["case_id"] for r in diff_score_or_inputs] == [901, 902, 903, 904, 905, 906, 907]


def test_case_studies_guest_preserves_distinct_raw_inputs_after_source_mask(tmp_path: Path) -> None:
    store = WikiStore(tmp_path / "wiki_raw_inputs.sqlite3")
    now = int(time.time())
    with store._conn() as conn:
        conn.executemany(
            """INSERT INTO case_studies
               (case_id, method_id, historical_event, inputs_recorded,
                output_predicted, output_actual, accuracy_score, source_book, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            [
                (1, 5, "Nghe tiếng chim kêu", "Chim khách kêu hướng Đông", "Tin vui, đỗ đạt", "", 0.0,
                 "thieu-khang-tiet-tq:p138", now),
                (2, 5, "Nghe tiếng chim kêu", "Quạ kêu hướng Tây", "Hung, mất của", "", 0.0,
                 "thieu-khang-tiet-tq:p139", now),
            ],
        )
        conn.commit()
    with (
        patch("engine.yi_wiki.get_store", return_value=store),
        patch("api.auth.get_current_user", return_value=None),
    ):
        resp = client.get("/api/yi-wiki/case-studies")
    assert resp.status_code == 200
    assert "thieu-khang-tiet-tq" not in resp.text
    cases = resp.json()["case_studies"]
    assert [c["case_id"] for c in cases] == [1, 2]
    assert [c["source_book"] for c in cases] == ["", ""]
    assert dedupe_case_studies(cases) == cases
