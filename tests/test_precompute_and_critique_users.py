# -*- coding: utf-8 -*-
"""Kiểm thử Hội Đồng Phản Biện 4 Lớp & quy trình chạy trước lá số đa user (Zero-PII)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from engine.cross_paradigm.phan_bien_ket_qua_user import (
    anonymize_for_layer4,
    phan_bien_4_lop,
)
from scripts.precompute_and_critique_registered_users import (
    PUB_TYPE,
    read_owner_publication,
    run_pipeline,
    sanitize_person_key,
)


def _seed_fake_db(db_path: Path) -> None:
    con = sqlite3.connect(str(db_path))
    con.executescript(
        """
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            is_suspended INTEGER DEFAULT 0,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE user_persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            person_key TEXT NOT NULL,
            name TEXT NOT NULL,
            relationship TEXT,
            gender TEXT,
            birth_datetime_local TEXT,
            timezone TEXT DEFAULT 'Asia/Ho_Chi_Minh',
            birth_place TEXT,
            created_at INTEGER NOT NULL,
            UNIQUE(user_id, person_key)
        );
        CREATE TABLE user_castings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            method TEXT NOT NULL,
            subject_person_key TEXT,
            question TEXT,
            input_json TEXT,
            result_json TEXT NOT NULL,
            verdict TEXT,
            tags TEXT,
            note TEXT,
            algo_version TEXT,
            created_at INTEGER NOT NULL
        );
        CREATE TABLE user_publications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            person_key TEXT NOT NULL,
            pub_type TEXT NOT NULL,
            title TEXT NOT NULL,
            file_dir TEXT NOT NULL,
            formats TEXT NOT NULL DEFAULT '{}',
            total_chars INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0,
            provider TEXT,
            model TEXT,
            version TEXT,
            generated_at INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            notes TEXT,
            UNIQUE(user_id, person_key, pub_type)
        );
        """
    )
    con.executemany(
        "INSERT INTO users (user_id, email, display_name, password_hash, password_salt, is_suspended, created_at) VALUES (?,?,?,?,?,?,?)",
        [
            (1, "user1@example.test", "Người Mẫu Một", "h1", "s1", 0, 1700000000),
            (2, "user2@example.test", "Người Mẫu Hai", "h2", "s2", 0, 1700000000),
            (3, "suspended@example.test", "Tài Khoản Tạm Khóa", "h3", "s3", 1, 1700000000),
        ],
    )
    con.executemany(
        "INSERT INTO user_persons (user_id, person_key, name, relationship, gender, birth_datetime_local, timezone, birth_place, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
        [
            (1, "self", "Mẫu A", "self", "nam", "1988-06-05T23:30:00", "Asia/Ho_Chi_Minh", "Hà Nội", 1700000000),
            (1, "relative_tet", "Mẫu B", "parent", "nữ", "1990-01-20T10:00:00", "Asia/Ho_Chi_Minh", "Hà Nội", 1700000000),
            (2, "self", "Mẫu C", "self", "nam", "1970-06-15T07:30:00", "Etc/GMT-8", "Sài Gòn", 1700000000),
            (2, "partner", "Mẫu D", "spouse", "nữ", "1992-08-15T14:00:00", "Asia/Ho_Chi_Minh", "Đà Nẵng", 1700000000),
            (2, "missing_dob", "Mẫu Rỗng", "friend", "nam", "", "Asia/Ho_Chi_Minh", "", 1700000000),
            (3, "self", "Mẫu Khóa", "self", "nam", "1984-05-10T08:00:00", "Asia/Ho_Chi_Minh", "Huế", 1700000000),
        ],
    )
    con.commit()
    con.close()


def test_pipeline_backup_required_and_zero_pii_full_run(tmp_path: Path):
    db = tmp_path / "users.sqlite3"
    pub = tmp_path / "pubs"
    bak = tmp_path / "backups"
    rep = tmp_path / "report.json"
    _seed_fake_db(db)

    # Cấm ghi nếu không bật --backup-first
    with pytest.raises(RuntimeError, match="backup-first"):
        run_pipeline(db_path=db, pub_root=pub, backup_dir=bak, save_publications=True, backup_first=False)

    # Chạy trọn vẹn với --backup-first --save-publications --strict-gate
    summary = run_pipeline(
        db_path=db,
        pub_root=pub,
        backup_dir=bak,
        report_path=rep,
        backup_first=True,
        save_publications=True,
        strict_gate=True,
        as_of="2026-12-30T10:00:00",
    )
    assert summary["backup_created"] is True
    assert list(bak.glob("*.sqlite3"))
    assert summary["active_profiles_scanned"] == 4
    assert summary["suspended_persons_skipped"] == 1
    assert summary["saved_count"] == 4
    assert summary["critique"]["all_passed"] is True, json.dumps(summary["critique"], ensure_ascii=False)
    assert summary["isolation_check"]["passed"] is True
    assert summary["isolation_check"]["cross_user_denied"] == 4  # u1 <-> u2 trên 4 hồ sơ

    # Xác nhận bảng gốc users & user_persons còn nguyên vẹn 100%
    con = sqlite3.connect(str(db))
    assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 3
    assert con.execute("SELECT COUNT(*) FROM user_persons").fetchone()[0] == 6
    assert con.execute("SELECT COUNT(*) FROM user_publications WHERE pub_type=?", (PUB_TYPE,)).fetchone()[0] == 4
    assert con.execute("SELECT COUNT(*) FROM user_publications WHERE user_id=3").fetchone()[0] == 0
    assert con.execute("SELECT COUNT(*) FROM user_castings WHERE verdict='4L_PASS'").fetchone()[0] == 4
    con.close()

    # Owner-Only isolation: u1 đọc được của u1, u2 bị chặn đọc của u1
    own = read_owner_publication(db, pub, requester_user_id=1, target_user_id=1, person_key="self")
    assert own["zero_pii"] is True
    meta = json.loads((pub / "u1" / "self" / PUB_TYPE / "meta.json").read_text(encoding="utf-8"))
    assert len(meta["input_digest"]) == 16 and meta["zi_convention"] == "auto"
    assert meta["resolved_zi"] in ("early", "late") and meta["as_of_date"] == "2026-12-30"
    assert len(meta["birth_place_hash"]) == 12
    con_m = sqlite3.connect(str(db))
    cast_in = json.loads(con_m.execute("SELECT input_json FROM user_castings WHERE user_id=1 AND subject_person_key='self'").fetchone()[0])
    con_m.close()
    assert cast_in["input_digest"] == meta["input_digest"] and cast_in["resolved_zi"] == meta["resolved_zi"]
    with pytest.raises(PermissionError):
        read_owner_publication(db, pub, requester_user_id=2, target_user_id=1, person_key="self")

    # Báo cáo ẩn danh Zero-PII sạch mọi email/tên/ngày sinh
    raw_report = rep.read_text(encoding="utf-8")
    for leak in ("user1@example.test", "user2@example.test", "Người Mẫu Một", "Mẫu A", "1988-06-05", "1970-06-15"):
        assert leak not in raw_report

    # Chặn path traversal trên person_key
    with pytest.raises(ValueError):
        sanitize_person_key("../evil")


def test_4_layer_critique_blocks_injected_faults(tmp_path: Path):
    db = tmp_path / "users.sqlite3"
    pub = tmp_path / "pubs"
    bak = tmp_path / "backups"
    _seed_fake_db(db)

    def inject_faults(recs: list[dict]) -> list[dict]:
        # case_001: gài lỗi Lớp 1 (sai cung Tử Vi + sai tuổi mụ)
        p0 = json.loads(json.dumps(recs[0]["payload"]))
        p0["tuoi_mu"] = 99
        acts_key_0 = "actions" if "actions" in p0 else "hanh_dong_thuc_te"
        p0[acts_key_0][0]["viec_nen_lam"] = "Tử Vi nằm ở cung Mệnh sẽ giúp bạn làm chủ."
        recs[0]["payload"] = p0

        # case_002: gài lỗi Lớp 2 (dọa bệnh + rò None + snake_case + CJK thô + mâu thuẫn)
        p1 = json.loads(json.dumps(recs[1]["payload"]))
        if "diem_dong_thuan" in p1:
            p1["diem_dong_thuan"].append({"chu_de": "Nhịp", "noi_dung": "Cả hai môn đều cần bồi dưỡng giữ sức."})
        else:
            p1.setdefault("overview", {})["dominant_tempo_vi"] = "Cả hai môn đều cần bồi dưỡng giữ sức."
        acts_key_1 = "actions" if "actions" in p1 else "hanh_dong_thuc_te"
        p1[acts_key_1][0]["viec_nen_lam"] = "Dồn toàn lực tối đa, chắc chắn ung thư và rò raw_snake_key None 命宫吉星."
        recs[1]["payload"] = p1

        # case_003 & case_004: gài lỗi Lớp 3 (copy nguyên văn Barnum giữa 2 ngày sinh khác nhau)
        clone = json.loads(json.dumps(recs[2]["payload"]))
        barnum_actions = [
            {"so": 1, "can_cu_phai": "Chung", "viec_nen_lam": "Lắng nghe bản thân nhiều hơn mỗi ngày.", "viec_nen_tranh": "Tránh nóng vội quá mức."},
            {"so": 2, "can_cu_phai": "Chung", "viec_nen_lam": "Cân bằng công việc và gia đình ổn định.", "viec_nen_tranh": "Tránh quá tải lịch trình."},
            {"so": 3, "can_cu_phai": "Chung", "viec_nen_lam": "Giữ tinh thần lạc quan dài hạn.", "viec_nen_tranh": "Tránh lo nghĩ lan man."},
        ]
        if "actions" in clone:
            clone["overview"]["dominant_tempo_vi"] = "Bạn vừa hướng ngoại vừa hướng nội, có tiềm năng lớn nhưng cần kiên nhẫn phát triển từng bước."
            clone["divergences"] = []
            clone["domains"] = {}
            clone["school_details"] = {}
            clone["auspicious_windows"] = []
            clone["actions"] = barnum_actions
        else:
            clone["diem_dong_thuan"] = [
                {"chu_de": "Tổng quan chung chung", "noi_dung": "Bạn vừa hướng ngoại vừa hướng nội, có tiềm năng lớn nhưng cần kiên nhẫn phát triển từng bước."}
            ]
            clone["khac_biet_va_ly_do"] = []
            clone["hanh_dong_thuc_te"] = barnum_actions
        recs[2]["payload"] = json.loads(json.dumps(clone))
        recs[3]["payload"] = json.loads(json.dumps(clone))
        return recs

    summary = run_pipeline(
        db_path=db,
        pub_root=pub,
        backup_dir=bak,
        backup_first=True,
        save_publications=True,
        strict_gate=True,
        as_of="2026-12-30T10:00:00",
        record_transform=inject_faults,
    )
    crit = summary["critique"]
    assert crit["all_passed"] is False
    assert crit["failed_count"] == 4
    assert summary["saved_count"] == 0  # --strict-gate chặn lưu toàn bộ bản hỏng
    r_map = {r["case_id"]: r for r in crit["records"]}
    assert not r_map["case_001"]["layer_1"]["passed"]
    assert not r_map["case_002"]["layer_2"]["passed"]
    codes_2 = {e["code"] for e in r_map["case_002"]["layer_2"]["errors"]}
    assert {"L2_CONTRADICTION", "L2_SCARE_FATE", "L2_BROKEN_TOKEN", "L2_SNAKE_CASE", "L2_RAW_CJK"}.issubset(codes_2)
    assert crit["layer_summary"]["layer_3_barnum"]["passed"] is False
    assert crit["layer_summary"]["layer_3_barnum"]["max_jaccard"] == 1.0


def test_layer_4_cross_model_bridge_is_zero_pii():
    seen_bundles: list[dict] = []

    def fake_judge(bundle: dict) -> dict:
        seen_bundles.append(bundle)
        return {"verdict": "PASS", "score": 96, "model_family": "mock-cross-family-0d", "notes": []}

    sample = [{
        "case_id": "case_001",
        "email": "secret@example.test",
        "name": "Nguyen Van Test",
        "birth_datetime_local": "1988-06-05T23:30:00",
        "gender": "nam",
        "payload": {
            "schema_version": "2.0.0",
            "overview": {"schools_included": ["Bát Tự", "Tử Vi"], "dominant_tempo_vi": "Liên hệ user secret@example.test ngày 1988-06-05."},
            "actions": [
                {"so": 1, "can_cu_phai": "Bát Tự", "viec_nen_lam": "Giữ nhịp ổn định.", "viec_nen_tranh": "Tránh vội vàng."},
                {"so": 2, "can_cu_phai": "Tử Vi", "viec_nen_lam": "Chia nhỏ mục tiêu.", "viec_nen_tranh": "Tránh ôm đồm."},
                {"so": 3, "can_cu_phai": "Hiện trường", "viec_nen_lam": "Gọi 0912345678 khi cần hỗ trợ.", "viec_nen_tranh": "Tránh lo quá mức."},
            ],
        },
    }]
    anon = anonymize_for_layer4(sample[0])
    assert anon["zero_pii_verified"] is True
    raw_anon = json.dumps(anon["bundle"], ensure_ascii=False)
    for forbidden in ("secret@example.test", "Nguyen Van Test", "1988-06-05", "0912345678"):
        assert forbidden not in raw_anon

    rep = phan_bien_4_lop(sample, layer4_judge_fn=fake_judge)
    assert rep["layer_summary"]["layer_4_cross_model"]["status"] == "evaluated"
    assert rep["layer_summary"]["layer_4_cross_model"]["passed"] is True
    assert len(seen_bundles) == 1


def test_layer_1_adr0040_detects_ambiguous_1970_clock_without_region():
    from engine.cross_paradigm.phan_bien_ket_qua_user import critique_layer_1_math

    amb = critique_layer_1_math({
        "birth_datetime_local": "1970-06-15T07:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "payload": {},
    })
    assert "L1_ADR0040_AMBIGUOUS" in {w["code"] for w in amb["warnings"]}

    resolved = critique_layer_1_math({
        "birth_datetime_local": "1970-06-15T07:30:00",
        "timezone": "Etc/GMT-8",
        "gender": "nam",
        "payload": {},
    })
    assert "L1_ADR0040_AMBIGUOUS" not in {w["code"] for w in resolved["warnings"]}

    saigon = critique_layer_1_math({
        "birth_datetime_local": "1970-06-15T07:30:00",
        "timezone": "Asia/Saigon",
        "gender": "nam",
        "payload": {},
    })
    assert "L1_ADR0040_AMBIGUOUS" in {w["code"] for w in saigon["warnings"]}


def test_audit_p1_p2_regressions(tmp_path: Path):
    from engine.cross_paradigm.phan_bien_ket_qua_user import critique_layer_1_math, critique_layer_2_internal
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    # 1. Fail-closed khi rỗng
    assert phan_bien_4_lop([])["all_passed"] is False

    # 2. Bát Tự giả mạo trong khung Dạ Tý 23:30 PHẢI bị chặn (không được bỏ soát!)
    bad_bt = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T23:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "bat_tu_state": {
            "tu_tru": {"day_master": {"stem": "Bính"}},
            "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": 1.0}},
        },
        "payload": {},
    })
    assert bad_bt["passed"] is False
    assert "L1_BATTU_MISMATCH" in {e["code"] for e in bad_bt["errors"]}

    # 3. Hà Lạc dùng đúng khóa thật từ cast_ha_lac
    hl_ok = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T10:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "ha_lac_state": {"tien_thien_quai": {"que": "Thuần Càn"}},
        "payload": {},
    })
    assert "L1_HALAC_EMPTY" not in {e["code"] for e in hl_ok["errors"]}

    # 4. Cụm từ hợp lệ "kho hiện hành" trong trang_hoi_tu.py không bị chặn nhầm
    la = cast_la_so_from_birth(birth_datetime_local="1988-06-05T10:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    l1_kho = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T10:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "tu_vi_state": la,
        "payload": {"domains": {"tinh_cam_gia_dao": {"summary_vi": "Mục này chưa có bản dịch trong kho hiện hành."}}},
    })
    assert l1_kho["passed"] is True, l1_kho["errors"]

    # 5. anonymize_for_layer4 khử sạch tên tường minh, SĐT có dấu cách và ngày dd/mm/yyyy
    anon = anonymize_for_layer4({
        "case_id": "case_x",
        "name": "Trần Thị Lan",
        "birth_datetime_local": "1970-06-15T23:30:00",
        "timezone": "Etc/GMT-8",
        "gender": "nữ",
        "payload": {
            "overview": {"dominant_tempo_vi": "Khách Trần Thị Lan sinh 12/05/1990, gọi 0912 345 678."},
        },
    })
    assert anon["zero_pii_verified"] is True
    assert anon["bundle"]["is_early_zi"] is False  # 23:30 Etc/GMT-8 => 22:30 giờ mặt trời thật!
    raw_anon = json.dumps(anon["bundle"], ensure_ascii=False)
    for leak in ("Trần Thị Lan", "12/05/1990", "0912 345 678"):
        assert leak not in raw_anon

    # 6. snake_case bên trong ngoặc tròn vẫn bị Lớp 2 bắt
    l2_paren = critique_layer_2_internal({
        "payload": {
            "actions": [
                {"so": 1, "can_cu_phai": "Chung", "viec_nen_lam": "Ổn định (internal_flag_name).", "viec_nen_tranh": "Tránh vội."},
                {"so": 2, "can_cu_phai": "Chung", "viec_nen_lam": "Rà soát kỹ.", "viec_nen_tranh": "Tránh bỏ sót."},
                {"so": 3, "can_cu_phai": "Chung", "viec_nen_lam": "Giữ giấc ngủ.", "viec_nen_tranh": "Tránh quá tải."},
            ]
        }
    })
    assert "L2_SNAKE_CASE" in {e["code"] for e in l2_paren["errors"]}

    # 7. read_owner_publication chặn file_dir giả mạo hậu tố (_other)
    db = tmp_path / "users.sqlite3"
    pub = tmp_path / "pubs"
    _seed_fake_db(db)
    con = sqlite3.connect(str(db))
    con.execute(
        "INSERT INTO user_publications (user_id, person_key, pub_type, title, file_dir, formats, generated_at, status) "
        "VALUES (1, 'self', ?, 'Fake', 'data/user_publications/u1/self/trang_hoi_tu_v2_other', '{}', 1700000000, 'active')",
        (PUB_TYPE,),
    )
    con.commit()
    con.close()
    with pytest.raises(PermissionError):
        read_owner_publication(db, pub, requester_user_id=1, target_user_id=1, person_key="self")


def test_audit_round2_adr0042_school_details_birth_place_and_pii_boundaries():
    from engine.bat_tu import cast_bat_tu
    from engine.cross_paradigm.phan_bien_ket_qua_user import critique_layer_1_math, critique_layer_2_internal
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    from scripts.precompute_and_critique_registered_users import _compute_profile_bundle

    # P1.1: ADR-0042 thiếu adr0042_note ở payload v2 (>= 80% hoặc < 40%) bị chặn
    bt_ext = cast_bat_tu(birth_datetime_local="1988-06-05T10:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    fake_ext_bt = json.loads(json.dumps(bt_ext))
    fake_ext_bt.setdefault("ngu_hanh", {}).setdefault("day_master_assessment", {})["ty_le_phe_minh"] = 85.0
    # Thử một lá thực sự >= 80% hoặc < 40%: kiểm school_details drift + adr0042_note
    l1_sd_bad = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T10:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "as_of": "2026-12-30T10:00:00",
        "tu_vi_state": cast_la_so_from_birth(birth_datetime_local="1988-06-05T10:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam"),
        "bat_tu_state": bt_ext,
        "payload": {
            "schema_version": "2.0.0",
            "school_details": {
                "bat_tu": {"day_pillar": "Giáp Tý"},
                "tu_vi": {"cuc_name": "SAI CỤC"},
                "thiet_ban": {"tuoi_mu": 999},
            },
        },
    })
    err_codes = {e["code"] for e in l1_sd_bad["errors"]}
    assert {"L1_SCHOOL_DETAILS_BATTU", "L1_SCHOOL_DETAILS_TUVI", "L1_SCHOOL_DETAILS_THIET_BAN"}.issubset(err_codes)

    # P1.2: zi_convention tường minh 'late' không chấp nhận bat_tu_state/tu_vi_state kiểu 'early'
    tv_early = cast_la_so_from_birth(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam", early_zi=True)
    bt_early = cast_bat_tu(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="early_zi")
    l1_zi_mismatch = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T23:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "zi_convention": "late",
        "tu_vi_state": tv_early,
        "bat_tu_state": bt_early,
        "payload": {},
    })
    z_codes = {e["code"] for e in l1_zi_mismatch["errors"]}
    assert {"L1_TUVI_CHART_MISMATCH", "L1_BATTU_MISMATCH"}.issubset(z_codes)

    # P1.1: Kiểm thật lá có ngưỡng ADR-0042 (< 40% hoặc >= 80%) thiếu adr0042_note bị chặn
    real_42 = cast_bat_tu(birth_datetime_local="1988-06-05T10:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    pct_real = ((real_42.get("ngu_hanh") or {}).get("day_master_assessment") or {}).get("ty_le_phe_minh")
    if isinstance(pct_real, (int, float)) and (pct_real >= 80.0 or pct_real < 40.0):
        l1_42 = critique_layer_1_math({
            "birth_datetime_local": "1988-06-05T10:00:00",
            "timezone": "Asia/Ho_Chi_Minh",
            "gender": "nam",
            "bat_tu_state": real_42,
            "payload": {"schema_version": "2.0.0"},
        })
        assert "L1_ADR0042_NOTE_MISSING" in {e["code"] for e in l1_42["errors"]}

    # P1.3: birth_place phân biệt miền Bắc (Hà Nội -> Nhâm Thìn) vs miền Nam (Hồ Chí Minh -> Tân Mão)
    b_hn = _compute_profile_bundle(
        {"user_id": 1, "person_key": "hn", "gender": "nam", "birth_datetime_local": "1970-06-15T07:30:00", "timezone": "Asia/Ho_Chi_Minh", "birth_place": "Hà Nội"},
        case_id="hn", as_of="2026-12-30T10:00:00", zi_convention="auto",
    )
    b_hcm = _compute_profile_bundle(
        {"user_id": 1, "person_key": "hcm", "gender": "nam", "birth_datetime_local": "1970-06-15T07:30:00", "timezone": "Asia/Ho_Chi_Minh", "birth_place": "Hồ Chí Minh"},
        case_id="hcm", as_of="2026-12-30T10:00:00", zi_convention="auto",
    )
    hp_hn = b_hn["bat_tu_state"]["tu_tru"]["pillars"]["hour"]
    hp_hcm = b_hcm["bat_tu_state"]["tu_tru"]["pillars"]["hour"]
    assert (hp_hn["stem"], hp_hn["branch"]) != (hp_hcm["stem"], hp_hcm["branch"])

    # P2.4: che cụm "kho hiện hành" không cho né "kho hiện tại"; L2 bắt "so de" / "số xổ"
    l1_evasion = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T10:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "tu_vi_state": cast_la_so_from_birth(birth_datetime_local="1988-06-05T10:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam"),
        "payload": {"domains": {"a": {"summary_vi": "Trong kho hiện hành và lộ kho hiện tại."}}},
    })
    assert "L1_SOAT_BAI" in {e["code"] for e in l1_evasion["errors"]}

    l2_lot = critique_layer_2_internal({
        "payload": {
            "actions": [
                {"so": 1, "can_cu_phai": "A", "viec_nen_lam": "Theo số đếm vẫn tránh so de nhé.", "viec_nen_tranh": "Tránh."},
                {"so": 2, "can_cu_phai": "B", "viec_nen_lam": "Giữ nhịp.", "viec_nen_tranh": "Tránh."},
                {"so": 3, "can_cu_phai": "C", "viec_nen_lam": "Ngủ đủ.", "viec_nen_tranh": "Tránh."},
            ]
        }
    })
    assert "L2_PARADIGM" in {e["code"] for e in l2_lot["errors"]}

    # P2.5: name="Text" không đụng key 'text'; word boundary không cắt "Chính" khi secret="Chi"; bắt ngày "05.06.1988"
    anon = anonymize_for_layer4({
        "case_id": "c_edge",
        "name": "Text",
        "person_key": "Chi",
        "birth_datetime_local": "1988-06-05T10:00:00",
        "gender": "nam",
        "payload": {"overview": {"dominant_tempo_vi": "Chính sách ngày 05.06.1988."}},
    })
    assert anon["zero_pii_verified"] is True
    out_txt = anon["bundle"]["readable_segments"][0]["text"]
    assert "Chính sách" in out_txt and "05.06.1988" not in out_txt

    # P3.9: L1_TUOI_MU không rò tuổi thật vào detail
    l1_age = critique_layer_1_math({
        "birth_datetime_local": "1988-06-05T10:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
        "as_of": "2026-12-30T10:00:00",
        "payload": {"tuoi_mu": 99},
    })
    age_err = [e["detail"] for e in l1_age["errors"] if e["code"] == "L1_TUOI_MU"][0]
    assert "99" not in age_err and "39" not in age_err


def test_vong4_plain_tiers_attached_rendered_and_audited():
    from scripts.precompute_and_critique_registered_users import (
        ALGO_VERSION,
        _audit_plain_tier_records,
        _compute_profile_bundle,
        _render_markdown,
    )

    assert "0052_0054" in ALGO_VERSION
    bundle = _compute_profile_bundle(
        {
            "user_id": 1,
            "person_key": "v4_demo",
            "gender": "nam",
            "birth_datetime_local": "1990-05-15T10:30:00",
            "timezone": "Asia/Ho_Chi_Minh",
        },
        case_id="case_v4",
        as_of="2027-01-01T09:00:00",
        zi_convention="auto",
    )
    payload = bundle["payload"]
    assert payload.get("plain_overview", {}).get("headline_vi")
    assert payload.get("plain_overview", {}).get("imagery_vi")
    assert payload.get("plain_depth", {}).get("inner_mirror_vi")
    assert payload.get("plain_depth", {}).get("action_window_vi")

    clean_audit = _audit_plain_tier_records([bundle])
    assert clean_audit["all_plain_clean"] is True
    assert clean_audit["plain_ready_count"] == 1
    assert clean_audit["imagery_ready_count"] == 1
    assert clean_audit["depth_ready_count"] == 1
    assert clean_audit["leak_count"] == 0

    md = _render_markdown(payload, {"critique_verdict": "4L_PASS"})
    assert "## Tầng 1 · Đọc nhanh đời thường" in md
    assert "Hình ảnh dễ liên tưởng:" in md
    assert "## Chiều sâu bổ trợ" in md

    bad_audit = _audit_plain_tier_records([{
        "case_id": "case_bad",
        "payload": {
            "plain_overview": {
                "headline_vi": "Lỗi ma\u0301y chu\u0309 nội bộ ADR-0042",
                "tension_vi": "Chiếm 50,3% độ lệch",
                "action_now_vi": "Giữ nhịp.",
            },
            "plain_depth": {},
            "domains": {
                "su_nghiep": {"plain_summary_vi": "Bị lộ máy chủ ở 12,5%"},
            },
        },
    }])
    assert bad_audit["all_plain_clean"] is False
    assert bad_audit["bad_case_ids"] == ["case_bad"]
    reasons = {i["reason"] for i in bad_audit["issues"]}
    fields = {i["field"] for i in bad_audit["issues"]}
    assert {"server_term", "adr_ref", "decimal_percent", "missing_required_fields"}.issubset(reasons)
    assert "plain_overview.imagery_vi" in fields
    assert "plain_depth" in fields
    assert "domains.su_nghiep.plain_summary_vi" in fields
    assert "50,3%" not in json.dumps(bad_audit, ensure_ascii=False)
    assert "12,5%" not in json.dumps(bad_audit, ensure_ascii=False)
