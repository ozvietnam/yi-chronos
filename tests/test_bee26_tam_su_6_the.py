"""Kiểm thử Bee 26 (`decisions/0062`) — 6 Thẻ Tâm Sự Đời Thực (Tầng 5, 0-LLM, Zero-PII)."""
from __future__ import annotations

import json
import re
import statistics
import time
from pathlib import Path

import pytest

from core import doi_gio
from engine.cross_paradigm.tam_su_6_the import (
    _cached_ky_mon_snapshot,
    _load_verified_pd_sources,
    list_tam_su_cards,
    resolve_tam_su_card,
)

EXPECTED_CARD_IDS = [
    "mo_rong_lam_an",
    "doi_viec",
    "giu_an_toan_tien",
    "go_khuc_mac_tinh_cam",
    "huong_di_con_cai",
    "hoi_phuc_nang_luong",
]

DIVERSE_PROFILES = [
    {"birth_datetime_local": "1988-03-12T06:15:00", "gender": "nam", "full_birth_name": "Trần Văn Khoa", "current_name": "Khoa Trần"},
    {"birth_datetime_local": "1992-07-24T14:30:00", "gender": "nữ", "full_birth_name": "Nguyễn Thị Lan Anh", "current_name": "Lan Anh"},
    {"birth_datetime_local": "1985-11-03T21:45:00", "gender": "nữ", "full_birth_name": "Lê Minh Châu", "current_name": "Lê Minh Châu"},
    {"birth_datetime_local": "1996-01-19T09:10:00", "gender": "nam", "full_birth_name": "Phạm Đức Huy", "current_name": None},
    {"birth_datetime_local": "1979-08-30T16:20:00", "gender": "nam", "full_birth_name": None, "current_name": None},
    {"birth_datetime_local": "2000-05-05T03:50:00", "gender": "nữ", "full_birth_name": "Hoàng Gia Hân", "current_name": "Gia Hân"},
    {"birth_datetime_local": "1990-12-28T11:05:00", "gender": "nữ", "full_birth_name": "Võ Thảo Vy", "current_name": "Vy"},
    {"birth_datetime_local": "1983-09-14T18:40:00", "gender": "nam", "full_birth_name": "Đặng Quốc Bảo", "current_name": "Bảo Đặng"},
]

DIVERSE_PROFILES_SET2 = [
    {"birth_datetime_local": "1984-02-15T07:30:00", "gender": "nam", "full_birth_name": "Bùi Minh Tuấn", "current_name": "Tuấn Bùi"},
    {"birth_datetime_local": "2000-01-25T19:45:00", "gender": "nữ", "full_birth_name": "Đỗ Hải Yến", "current_name": "Hải Yến"},
    {"birth_datetime_local": "1977-06-08T10:20:00", "gender": "nữ", "full_birth_name": "Phan Thu Trang", "current_name": "Thu Trang"},
    {"birth_datetime_local": "1994-10-02T22:15:00", "gender": "nam", "full_birth_name": "Vũ Hoàng Nam", "current_name": "Hoàng Nam"},
    {"birth_datetime_local": "1989-04-21T05:00:00", "gender": "nữ", "full_birth_name": "Trịnh Ngọc Mai", "current_name": None},
    {"birth_datetime_local": "1998-09-09T13:10:00", "gender": "nam", "full_birth_name": "Lý Quang Vinh", "current_name": "Vinh"},
    {"birth_datetime_local": "1981-12-17T15:50:00", "gender": "nữ", "full_birth_name": None, "current_name": None},
    {"birth_datetime_local": "1993-02-28T08:40:00", "gender": "nam", "full_birth_name": "Ngô Thanh Tùng", "current_name": "Ngô Thanh Tùng"},
]

UNSEEN_SET_B = [
    {"birth_datetime_local": "1975-04-12T08:15:00", "gender": "nam", "full_birth_name": "Lê Quốc Cường", "current_name": "Quốc Cường"},
    {"birth_datetime_local": "1991-11-28T23:10:00", "gender": "nữ", "full_birth_name": "Nguyễn Khánh Linh", "current_name": "Linh"},
    {"birth_datetime_local": "1986-07-07T12:00:00", "gender": "nữ", "full_birth_name": "Trần Mỹ Duyên", "current_name": "Trần Mỹ Duyên"},
    {"birth_datetime_local": "2002-02-03T06:45:00", "gender": "nam", "full_birth_name": "Phạm Anh Tuấn", "current_name": None},
    {"birth_datetime_local": "1968-09-19T17:30:00", "gender": "nam", "full_birth_name": None, "current_name": None},
    {"birth_datetime_local": "1995-03-22T02:20:00", "gender": "nữ", "full_birth_name": "Đặng Thảo Nguyên", "current_name": "Thảo Nguyên"},
    {"birth_datetime_local": "1982-12-05T14:55:00", "gender": "nam", "full_birth_name": "Vũ Đức Thịnh", "current_name": "Thịnh Vũ"},
    {"birth_datetime_local": "1999-06-30T20:05:00", "gender": "nữ", "full_birth_name": "Hoàng Bích Ngọc", "current_name": "Bích Ngọc"},
]

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_FEAR_WORDS = (
    "đại hung",
    "chết chóc",
    "tai họa",
    "phá sản",
    "ly hôn",
    "họa lớn",
    "sát phạt",
    "tai ương",
    "tử vong",
    "xui xẻo",
    "đổ vỡ",
    "khốn cùng",
    "chắc chắn mất",
    "tai nạn",
)
_GENDER_STEREOTYPES = (
    "đàn ông phải",
    "phụ nữ nên",
    "vợ đảm",
    "chồng trụ cột",
    "phái yếu",
    "nam giới thường",
    "nữ giới thường",
)
_ROOT = Path(__file__).resolve().parents[1]


def _jaccard4(a: str, b: str) -> float:
    ta = re.findall(r"\w+", a.lower())
    tb = re.findall(r"\w+", b.lower())
    sa = {" ".join(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    sb = {" ".join(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def test_list_tam_su_cards_returns_exact_6_ids() -> None:
    cards = list_tam_su_cards()
    assert len(cards) == 6
    assert [c["id"] for c in cards] == EXPECTED_CARD_IDS
    for c in cards:
        for key in ("id", "title", "subtitle", "short_prompt", "icon"):
            assert c.get(key)


def test_unknown_card_id_raises() -> None:
    with pytest.raises(ValueError, match="card_id"):
        resolve_tam_su_card("khong_ton_tai")


def test_all_5_engines_wired_and_zero_llm() -> None:
    res = resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:30:00",
        reference_year=2027,
        **DIVERSE_PROFILES[1],
    )
    assert res["zero_llm"] is True
    assert res["reference_year"] == 2027
    assert res["reference_year_can_chi"] == "Đinh Mùi"
    assert isinstance(res["elapsed_ms"], float)
    assert len(res["hanh_dong_tuan_nay"]) == 3

    sig = res["signals"]
    assert set(sig.keys()) == {"trach_nhat", "ky_mon", "mai_hoa", "luu_nguyet", "than_so"}
    assert sig["trach_nhat"]["window_days"] == 7
    assert sig["trach_nhat"]["best_day"]["truc"]
    assert sig["ky_mon"]["method"] == "chabu"
    assert sig["ky_mon"]["best_direction"]
    assert sig["ky_mon"]["mon"]
    assert sig["mai_hoa"]["chanh"]
    assert sig["mai_hoa"]["bien"]
    assert sig["luu_nguyet"]["personalized"] is True
    assert sig["luu_nguyet"]["year_can_chi"] == "Đinh Mùi"
    assert sig["luu_nguyet"]["favorable_months"]
    assert sig["luu_nguyet"]["slow_months"]
    assert sig["than_so"]["available"] is True
    assert 1 <= sig["than_so"]["personal_year"] <= 9


def test_sources_are_fail_closed_verified_public_domain() -> None:
    res = resolve_tam_su_card("doi_viec", as_of_iso="2027-02-10T09:30:00", reference_year=2027)
    sources = res["sources"]
    assert len(sources) >= 5
    for src in sources:
        bid = src["book_id"]
        manifest = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        assert manifest.is_file(), f"Missing manifest for {bid}"
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        assert meta.get("public_domain") is True, f"{bid} is not public_domain=True"
    assert _load_verified_pd_sources()


def test_dynamic_years_and_lap_xuan_boundary_no_time_bomb() -> None:
    cases = [
        (2026, "Bính Ngọ", "2026-06-15T10:00:00"),
        (2027, "Đinh Mùi", "2027-02-01T10:00:00"),  # trước Lập Xuân 04/02/2027
        (2027, "Đinh Mùi", "2027-02-10T10:00:00"),  # sau Lập Xuân 04/02/2027
        (2028, "Mậu Thân", "2028-06-15T10:00:00"),
        (2030, "Canh Tuất", "2030-06-15T10:00:00"),
    ]
    for year, expected_cc, as_of in cases:
        res = resolve_tam_su_card(
            "giu_an_toan_tien",
            as_of_iso=as_of,
            reference_year=year,
            **DIVERSE_PROFILES[0],
        )
        assert res["reference_year"] == year
        assert res["reference_year_can_chi"] == expected_cc
        assert res["signals"]["luu_nguyet"]["year_can_chi"] == expected_cc
        assert str(year) in res["boundary_note"]
        if year != 2027:
            assert "Đinh Mùi" not in json.dumps(res, ensure_ascii=False)
            assert "2027" not in res["tom_tat_10s"]
            assert "2027" not in res["boundary_note"]
        if as_of.startswith("2027-02-01"):
            assert "Bính Ngọ" in res["boundary_note"]
            assert "04/02/2027" in res["boundary_note"]


def test_zero_pii_zero_cjk_zero_raw_tokens_and_warm_tone() -> None:
    forbidden_pii = [
        "Nguyễn Thị Lan Anh",
        "nguyen thi lan anh",
        "Lan Anh",
        "lan anh",
        "1992-07-24",
        "24/07/1992",
        "1992",
        "14:30",
    ]
    for cid in EXPECTED_CARD_IDS:
        res = resolve_tam_su_card(
            cid,
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            **DIVERSE_PROFILES[1],
        )
        blob = json.dumps(res, ensure_ascii=False)
        blob_low = blob.lower()
        for tok in forbidden_pii:
            assert tok.lower() not in blob_low, f"PII leak {tok!r} in card {cid}"
        assert not _CJK_RE.search(blob), f"CJK leak in card {cid}"
        assert "PUBLIC_DOMAIN" not in blob
        assert "urn:yi:" not in blob
        assert "SP_" not in blob
        for bad in _FEAR_WORDS:
            assert bad not in blob_low, f"Fear word {bad!r} in card {cid}"
        for st in _GENDER_STEREOTYPES:
            assert st not in blob_low, f"Gender stereotype {st!r} in card {cid}"


def test_graceful_degradation_without_birth_or_name() -> None:
    # Thiếu hoàn toàn ngày sinh + tên + giới tính
    res = resolve_tam_su_card("hoi_phuc_nang_luong", as_of_iso="2027-03-01T08:00:00", reference_year=2027)
    assert res["zero_llm"] is True
    assert res["signals"]["luu_nguyet"]["personalized"] is False
    assert res["signals"]["than_so"]["available"] is False
    assert res["signals"]["ky_mon"]["best_direction"]
    assert res["signals"]["trach_nhat"]["best_day"]["date"]
    assert res["tom_tat_10s"]
    assert len(res["hanh_dong_tuan_nay"]) == 3

    # Có ngày sinh nhưng không có tên
    res_no_name = resolve_tam_su_card(
        "huong_di_con_cai",
        birth_datetime_local="1979-08-30T16:20:00",
        as_of_iso="2027-03-01T08:00:00",
        reference_year=2027,
    )
    assert res_no_name["signals"]["luu_nguyet"]["personalized"] is True
    assert res_no_name["signals"]["than_so"]["available"] is True
    assert 1 <= res_no_name["signals"]["than_so"]["personal_year"] <= 9
    assert "1979" not in json.dumps(res_no_name, ensure_ascii=False)


def _assert_set_jaccard4(
    label: str,
    profiles: list[dict],
    as_of_iso: str = "2027-02-10T09:30:00",
    reference_year: int = 2027,
) -> None:
    dup_re = re.compile(r"\b([a-zà-ỹ]{2,})\s+\1\b", re.IGNORECASE)
    for cid in EXPECTED_CARD_IDS:
        outs_8 = [
            resolve_tam_su_card(
                cid,
                as_of_iso=as_of_iso,
                reference_year=reference_year,
                **profile,
            )
            for profile in profiles
        ]
        for out in outs_8:
            full_text = out["tom_tat_10s"] + " " + " ".join(out["hanh_dong_tuan_nay"])
            assert not dup_re.search(full_text), f"Doubled word in {label} {cid} @ {as_of_iso}: {full_text}"
        max_8_sum = max(_jaccard4(outs_8[i]["tom_tat_10s"], outs_8[j]["tom_tat_10s"]) for i in range(8) for j in range(i + 1, 8))
        max_8_full = max(
            _jaccard4(
                outs_8[i]["tom_tat_10s"] + " " + " ".join(outs_8[i]["hanh_dong_tuan_nay"]),
                outs_8[j]["tom_tat_10s"] + " " + " ".join(outs_8[j]["hanh_dong_tuan_nay"]),
            )
            for i in range(8)
            for j in range(i + 1, 8)
        )
        assert max_8_sum < 0.30, f"{label} {cid} @ {as_of_iso} 8-profile summary Jaccard4={max_8_sum:.4f}"
        assert max_8_full < 0.30, f"{label} {cid} @ {as_of_iso} 8-profile full Jaccard4={max_8_full:.4f}"


def test_jaccard4_diversity_across_6_cards_and_two_8_profile_sets() -> None:
    # 1) 6 thẻ trên cùng 1 hồ sơ
    outs_6 = [
        resolve_tam_su_card(
            cid,
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            **DIVERSE_PROFILES[1],
        )
        for cid in EXPECTED_CARD_IDS
    ]
    max_6_sum = max(_jaccard4(outs_6[i]["tom_tat_10s"], outs_6[j]["tom_tat_10s"]) for i in range(6) for j in range(i + 1, 6))
    max_6_full = max(
        _jaccard4(
            outs_6[i]["tom_tat_10s"] + " " + " ".join(outs_6[i]["hanh_dong_tuan_nay"]),
            outs_6[j]["tom_tat_10s"] + " " + " ".join(outs_6[j]["hanh_dong_tuan_nay"]),
        )
        for i in range(6)
        for j in range(i + 1, 6)
    )
    assert max_6_sum < 0.30, f"6-card summary Jaccard4={max_6_sum:.4f}"
    assert max_6_full < 0.30, f"6-card full Jaccard4={max_6_full:.4f}"

    # 2) Hai bộ 8 hồ sơ gốc + bộ mù UNSEEN_SET_B trên nhiều mốc thời điểm (gồm cả giờ không vong).
    _assert_set_jaccard4("set1", DIVERSE_PROFILES, "2027-02-10T09:30:00", 2027)
    _assert_set_jaccard4("set2", DIVERSE_PROFILES_SET2, "2027-02-10T09:30:00", 2027)
    _assert_set_jaccard4("unseen_b", UNSEEN_SET_B, "2027-08-18T15:00:00", 2027)
    _assert_set_jaccard4("unseen_b", UNSEEN_SET_B, "2028-05-11T10:15:00", 2028)
    _assert_set_jaccard4("set2", DIVERSE_PROFILES_SET2, "2027-08-18T15:00:00", 2027)


def test_engine_direct_adr0040_rollback_and_idempotent() -> None:
    def _call(bdt: str, tz: str) -> dict:
        out = resolve_tam_su_card(
            "mo_rong_lam_an",
            birth_datetime_local=bdt,
            gender="nam",
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            timezone=tz,
        )
        out.pop("elapsed_ms", None)
        return out

    # 1) Các mốc nhạy cảm 1970 (đổi giờ, vượt 23h, vượt 0h): Etc/GMT-8 == Asia/Bangkok (-1h), != Etc/GMT-7.
    for gmt8_ts, bkk_ts in (
        ("1970-06-15T07:30:00", "1970-06-15T06:30:00"),
        ("1970-06-15T23:30:00", "1970-06-15T22:30:00"),
        ("1970-02-05T23:30:00", "1970-02-05T22:30:00"),
        ("1970-06-15T00:30:00", "1970-06-14T23:30:00"),
    ):
        saigon = _call(gmt8_ts, "Etc/GMT-8")
        bangkok = _call(bkk_ts, "Asia/Bangkok")
        hanoi = _call(gmt8_ts, "Etc/GMT-7")
        assert saigon == bangkok, f"Lệch lùi giờ cho {gmt8_ts}"
        assert saigon != hanoi, f"Không phân biệt được Etc/GMT-8 và Etc/GMT-7 cho {gmt8_ts}"
        once = doi_gio.gio_chuan(gmt8_ts, "Etc/GMT-8")
        assert doi_gio.gio_chuan(once, "Etc/GMT-8") == once
        assert _call(once, "Etc/GMT-8") == saigon

    # 2) Tháng 6/1945 (lùi 2 giờ cả nước): gọi đúp không được lùi thành 4 giờ.
    once_1945 = doi_gio.gio_chuan("1945-06-15T07:30:00", "Asia/Ho_Chi_Minh")
    assert once_1945 == "1945-06-15T05:30:00+07:00"
    assert doi_gio.gio_chuan(once_1945, "Asia/Ho_Chi_Minh") == once_1945
    assert _call("1945-06-15T07:30:00", "Asia/Ho_Chi_Minh") == _call("1945-06-15T05:30:00", "Asia/Bangkok")
    assert _call(once_1945, "Asia/Ho_Chi_Minh") == _call("1945-06-15T07:30:00", "Asia/Ho_Chi_Minh")

    # 3) Timestamp đã có offset sẵn / Z / z và dạng ngày YYYY-MM-DD.
    assert _call("1970-06-15T07:30:00+08:00", "Etc/GMT-8") == _call("1970-06-15T06:30:00", "Asia/Bangkok")
    assert _call("1970-06-15T00:30:00Z", "Asia/Ho_Chi_Minh") == _call("1970-06-15T07:30:00", "Asia/Bangkok")
    assert _call("1970-06-15T00:30:00z", "Asia/Ho_Chi_Minh") == _call("1970-06-15T07:30:00", "Asia/Bangkok")
    date_only = _call("1970-06-15", "Etc/GMT-8")
    assert date_only["signals"]["luu_nguyet"]["personalized"] is True
    assert date_only["signals"]["than_so"]["available"] is True


def test_r2_real_signals_woven_into_output() -> None:
    res = resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:30:00",
        reference_year=2027,
        **DIVERSE_PROFILES_SET2[0],
    )
    assert res["signals"]["trach_nhat"]["best_day"]["compat_note"]
    assert res["signals"]["trach_nhat"]["best_day"]["compat_loai"]
    action_text = " ".join(res["hanh_dong_tuan_nay"])
    assert "tháng cá nhân" in action_text
    assert "gốc " in action_text
    assert any(k in res["tom_tat_10s"] for k in ("nấc khởi đầu", "nấc nền trong", "nấc giao thời", "nấc mở ngoài", "nấc cầm trịch", "nấc khép vòng"))
    assert "1984" not in json.dumps(res, ensure_ascii=False)
    assert "Bùi Minh Tuấn" not in json.dumps(res, ensure_ascii=False)


def test_warm_latency_under_20ms_and_non_pii_cache() -> None:
    # Kiểm tra cache Kỳ Môn không lưu PII (chỉ khóa thời gian hỏi).
    _cached_ky_mon_snapshot.cache_clear()
    t0 = time.perf_counter()
    resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:30:00",
        reference_year=2027,
        **DIVERSE_PROFILES[0],
    )
    cold_ms = (time.perf_counter() - t0) * 1000.0
    assert cold_ms < 2000.0

    samples: list[float] = []
    for i in range(30):
        ts = time.perf_counter()
        resolve_tam_su_card(
            EXPECTED_CARD_IDS[i % 6],
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            **DIVERSE_PROFILES[i % 8],
        )
        samples.append((time.perf_counter() - ts) * 1000.0)
    samples.sort()
    p50 = statistics.median(samples)
    p95 = samples[int(0.95 * (len(samples) - 1))]
    assert p50 < 20.0, f"warm p50={p50:.2f}ms >= 20ms"
    assert p95 < 20.0, f"warm p95={p95:.2f}ms >= 20ms"
    assert _cached_ky_mon_snapshot.cache_info().currsize == 1
