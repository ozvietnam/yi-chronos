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
    _cached_luu_nguyet_generic,
    _cached_mai_hoa_snapshot,
    _cached_trach_nhat_base,
    _extract_than_so,
    _extract_trach_nhat,
    _lap_xuan_local,
    _load_verified_pd_sources,
    list_tam_su_cards,
    resolve_tam_su_card,
)
from engine.ky_mon.cast import cast as cast_ky_mon
from engine.mai_hoa.cast import cast_mai_hoa_hourly
from engine.phong_thuy.trach_nhat import scan_trach_nhat_range
from engine.than_so.cast import cast_than_so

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


def test_non_pii_bucket_caches_unique_users_and_mutation_safety() -> None:
    _cached_ky_mon_snapshot.cache_clear()
    _cached_trach_nhat_base.cache_clear()
    _cached_mai_hoa_snapshot.cache_clear()
    _cached_luu_nguyet_generic.cache_clear()
    _load_verified_pd_sources.cache_clear()

    unique_users = [
        {
            "birth_datetime_local": f"{1970 + i:04d}-{(i % 12) + 1:02d}-{(i % 27) + 1:02d}T{(i * 3) % 24:02d}:{(i * 7) % 60:02d}:00",
            "gender": "nam" if i % 2 == 0 else "nữ",
            "full_birth_name": f"Nguyễn Văn Thử {i}",
            "current_name": f"Thử {i}",
        }
        for i in range(20)
    ]

    # Làm nóng năm sinh trước để đo ổn định chi phí cache theo khung giờ hỏi.
    for u in unique_users:
        resolve_tam_su_card(
            "mo_rong_lam_an",
            as_of_iso="2027-02-10T09:00:00",
            reference_year=2027,
            **u,
        )

    _cached_ky_mon_snapshot.cache_clear()
    _cached_trach_nhat_base.cache_clear()
    _cached_mai_hoa_snapshot.cache_clear()

    samples: list[float] = []
    for i, u in enumerate(unique_users):
        minute = (i * 5) % 60
        hour = 9 if i < 10 else 10  # cùng canh Tỵ (09:00–10:59)
        t0 = time.perf_counter()
        resolve_tam_su_card(
            EXPECTED_CARD_IDS[i % 6],
            as_of_iso=f"2027-02-10T{hour:02d}:{minute:02d}:00",
            reference_year=2027,
            **u,
        )
        samples.append((time.perf_counter() - t0) * 1000.0)

    samples.sort()
    p50 = statistics.median(samples)
    p95 = samples[int(0.95 * (len(samples) - 1))]
    assert p50 < 20.0, f"unique_user_same_day p50={p50:.2f}ms >= 20ms"
    assert p95 < 20.0, f"unique_user_same_day p95={p95:.2f}ms >= 20ms"

    # Mọi cache chỉ giữ 1 mục chung cho cùng ngày + cùng canh Tỵ dù 20 người dùng khác nhau.
    assert _cached_ky_mon_snapshot.cache_info().currsize == 1
    assert _cached_trach_nhat_base.cache_info().currsize == 1
    assert _cached_mai_hoa_snapshot.cache_info().currsize == 1
    assert _cached_ky_mon_snapshot.cache_info().maxsize == 128
    assert _cached_trach_nhat_base.cache_info().maxsize == 128
    assert _cached_mai_hoa_snapshot.cache_info().maxsize == 128
    assert _cached_luu_nguyet_generic.cache_info().maxsize == 64
    assert _load_verified_pd_sources.cache_info().maxsize == 1

    # Chống caller sửa chéo cache + bảo đảm đối tượng nội bộ bất biến (MappingProxyType).
    clean_first = resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:15:00",
        reference_year=2027,
    )
    clean_first.pop("elapsed_ms", None)
    mutated = resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:15:00",
        reference_year=2027,
    )
    mutated["signals"]["trach_nhat"]["best_day"]["truc"] = "CORRUPTED"
    mutated["signals"]["ky_mon"]["best_direction"] = "CORRUPTED"
    mutated["signals"]["mai_hoa"]["chanh"] = "CORRUPTED"
    mutated["signals"]["luu_nguyet"]["favorable_months"][0]["can_chi"] = "CORRUPTED"
    mutated["sources"][0]["book_id"] = "CORRUPTED"
    clean_after = resolve_tam_su_card(
        "mo_rong_lam_an",
        as_of_iso="2027-02-10T09:15:00",
        reference_year=2027,
    )
    clean_after.pop("elapsed_ms", None)
    assert clean_after == clean_first
    assert _cached_luu_nguyet_generic.cache_info().currsize == 1
    assert _cached_luu_nguyet_generic.cache_info().hits >= 2

    with pytest.raises(TypeError):
        _cached_trach_nhat_base("2027-02-10", "Asia/Ho_Chi_Minh")["window_days"] = 99  # type: ignore[index]
    with pytest.raises(TypeError):
        _cached_ky_mon_snapshot(2027, 2, 10, 5, 3)[0]["method"] = "bad"  # type: ignore[index]
    with pytest.raises(TypeError):
        _cached_mai_hoa_snapshot(2027, 2, 10, 5, 3, "Asia/Ho_Chi_Minh", 420)["chanh"] = "bad"  # type: ignore[index]
    with pytest.raises(TypeError):
        _cached_luu_nguyet_generic(2027)["reference_year"] = 1999  # type: ignore[index]
    with pytest.raises(TypeError):
        _load_verified_pd_sources()["ky_mon"] = ()  # type: ignore[index]


def test_bucket_cache_respects_solar_term_and_midnight_boundaries() -> None:
    # Lập Xuân 2027 giao lúc ~08:46+07:00 (cùng canh Thìn 07:00–08:59 -> phải tách 2 mục cache).
    _cached_ky_mon_snapshot.cache_clear()
    _cached_mai_hoa_snapshot.cache_clear()

    cases = [
        (2027, 2, 4, 8, 45),
        (2027, 2, 4, 8, 46),
        (2027, 2, 10, 22, 59),
        (2027, 2, 10, 23, 0),
        (2027, 2, 11, 0, 1),
    ]
    for y, mo, d, h, mi in cases:
        as_of = f"{y:04d}-{mo:02d}-{d:02d}T{h:02d}:{mi:02d}:00"
        out = resolve_tam_su_card(
            "mo_rong_lam_an",
            as_of_iso=as_of,
            reference_year=y,
            timezone="Asia/Ho_Chi_Minh",
        )
        km_direct = cast_ky_mon(y, mo, d, h, mi, method="chabu")
        mh_direct = cast_mai_hoa_hourly(as_of, timezone="Asia/Ho_Chi_Minh")
        assert out["signals"]["ky_mon"]["cuc_so"] == km_direct["bai_cuc"]["cuc_so"]
        assert out["signals"]["ky_mon"]["tiet_khi_vn"] == km_direct["tiet_khi_vn"]
        assert out["signals"]["mai_hoa"]["chanh"] == mh_direct["chanh"]["name_vi"]
        assert out["signals"]["mai_hoa"]["bien"] == mh_direct["bien"]["name_vi"]
        assert out["signals"]["mai_hoa"]["moving_line"] == int(mh_direct["moving_line"])

    # Đúng 5 mục: 08:45 và 08:46 khác tiết khí nên KHÔNG được gộp chung.
    assert _cached_ky_mon_snapshot.cache_info().currsize == 5
    assert _cached_mai_hoa_snapshot.cache_info().currsize == 5


def test_than_so_and_trach_nhat_fast_paths_match_engines_directly() -> None:
    from datetime import date, datetime
    from zoneinfo import ZoneInfo

    tz = ZoneInfo("Asia/Ho_Chi_Minh")
    as_of_dt = datetime(2027, 2, 10, 9, 30, 0, tzinfo=tz)
    lx_dt = _lap_xuan_local(2027, "Asia/Ho_Chi_Minh")

    for profile in (*DIVERSE_PROFILES, *DIVERSE_PROFILES_SET2):
        name = profile["full_birth_name"]
        if not name:
            continue
        bdate = date.fromisoformat(profile["birth_datetime_local"][:10])
        cur = profile["current_name"]
        fast = _extract_than_so(bdate, name, cur, 2027, as_of_dt, lx_dt)
        ref = cast_than_so(
            name,
            bdate.isoformat(),
            target_year=2027,
            target_month=as_of_dt.month,
            target_day=as_of_dt.day,
            current_name=cur or None,
            as_of=as_of_dt.date().isoformat(),
            include_chaldean=False,
        )
        assert fast["personal_year"] == int(ref["cycles"]["personal_year"]["value"])
        assert fast["personal_month"] == int(ref["cycles"]["personal_month"]["value"])
        assert fast["life_path"] == int(ref["core"]["life_path"]["value"])
        expr_val = int(ref["core"]["expression"]["value"])
        minor = (ref.get("extended") or {}).get("minor")
        if minor and isinstance(minor, dict) and minor.get("expression"):
            exp_harmony = "hoa_nhip" if int(minor["expression"]["value"]) == expr_val else "lech_nhip"
            exp_has_cur = True
        else:
            exp_harmony = "hoa_nhip" if fast["life_path"] == expr_val else "lech_nhip"
            exp_has_cur = False
        assert fast["name_harmony"] == exp_harmony
        assert fast["has_current_name"] is exp_has_cur

    # Đối chiếu trực tiếp compat_loai của Trạch Nhật qua cả 3 nhánh (bình hòa, lục xung, thiên khắc địa xung).
    seen_loai: set[str] = set()
    for by in range(1955, 2015):
        fast_tn = _extract_trach_nhat("2027-02-10", by, "Asia/Ho_Chi_Minh")
        direct = scan_trach_nhat_range("2027-02-10", days=7, timezone="Asia/Ho_Chi_Minh", birth_year=by)
        best_direct = max(
            direct["items"],
            key=lambda x: (int(x.get("summary_score", 0)), -len(x.get("flags_ky") or [])),
        )
        exp_loai = str((best_direct.get("owner_compatibility") or {}).get("loai") or "")
        assert fast_tn["best_day"]["compat_loai"] == exp_loai
        assert fast_tn["best_day"]["date"] == best_direct["date"]
        seen_loai.add(exp_loai)
    assert seen_loai == {"binh_hoa", "luc_xung_chi", "thien_khac_dia_xung"}


def test_trach_nhat_compat_uses_lap_xuan_birth_year_ca403() -> None:
    # Ca 403: trước Lập Xuân 1940 (05/02/1940 06:07+07) phải là Kỷ Mão (1939), không phải Canh Thìn (1940).
    # Ngày đẹp nhất quanh 2027-01-02 là 2027-01-07 (Bính Tuất): khắc xung Canh Thìn, bình hòa Kỷ Mão.
    pre_lx_1940 = resolve_tam_su_card(
        "mo_rong_lam_an",
        birth_datetime_local="1940-02-01T08:30:00",
        as_of_iso="2027-01-02T09:00:00",
        reference_year=2027,
    )
    post_lx_1940 = resolve_tam_su_card(
        "mo_rong_lam_an",
        birth_datetime_local="1940-02-06T08:30:00",
        as_of_iso="2027-01-02T09:00:00",
        reference_year=2027,
    )
    ky_mao_1939 = resolve_tam_su_card(
        "mo_rong_lam_an",
        birth_datetime_local="1939-06-15T08:30:00",
        as_of_iso="2027-01-02T09:00:00",
        reference_year=2027,
    )
    assert pre_lx_1940["signals"]["trach_nhat"]["best_day"]["date"] == "2027-01-07"
    assert pre_lx_1940["signals"]["trach_nhat"]["best_day"]["can_chi_day"] == "Bính Tuất"
    assert pre_lx_1940["signals"]["trach_nhat"]["best_day"]["compat_loai"] == "binh_hoa"
    assert (
        pre_lx_1940["signals"]["trach_nhat"]["best_day"]["compat_loai"]
        == ky_mao_1939["signals"]["trach_nhat"]["best_day"]["compat_loai"]
    )
    assert post_lx_1940["signals"]["trach_nhat"]["best_day"]["compat_loai"] == "thien_khac_dia_xung"

    # Đối chiếu các mốc sát Lập Xuân khác (đúng giây giao tiết 1940, 1988-02-01 Đinh Mão, 2027-01-02 Bính Ngọ).
    boundary_cases = [
        ("1940-02-05T06:07:31", 1939),
        ("1940-02-05T06:07:32", 1940),
        ("1988-02-01", 1987),
        ("2027-01-02", 2026),
    ]
    # Kiểm chứng trên cửa sổ 2027-01-02 (Bính Tuất) và 2027-02-10 (Giáp Tý) để bao phủ khác biệt 1939/1940, 1987/1988, 2026/2027.
    for bdt, expected_solar_year in boundary_cases:
        for as_of in ("2027-01-02T09:00:00", "2027-02-10T09:30:00", "2027-03-01T09:00:00"):
            got = resolve_tam_su_card(
                "mo_rong_lam_an",
                birth_datetime_local=bdt,
                as_of_iso=as_of,
                reference_year=2027,
            )
            exp = _extract_trach_nhat(as_of[:10], expected_solar_year, "Asia/Ho_Chi_Minh")
            assert got["signals"]["trach_nhat"]["best_day"]["compat_loai"] == exp["best_day"]["compat_loai"], (
                f"Lệch compat_loai cho {bdt} @ {as_of} (kỳ vọng năm Lập Xuân {expected_solar_year})"
            )

    # Đối chiếu trực tiếp 1988-02-01 (Đinh Mão = 1987) != Mậu Thìn (1988) trên ngày 2027-01-07 (Bính Tuất: xung Thìn, không xung Mão).
    pre_lx_1988 = resolve_tam_su_card(
        "mo_rong_lam_an",
        birth_datetime_local="1988-02-01",
        as_of_iso="2027-01-02T09:00:00",
        reference_year=2027,
    )
    assert pre_lx_1988["signals"]["trach_nhat"]["best_day"]["compat_loai"] == "binh_hoa"
    assert _extract_trach_nhat("2027-01-02", 1988, "Asia/Ho_Chi_Minh")["best_day"]["compat_loai"] == "luc_xung_chi"

    # Đối chiếu trực tiếp 2027-01-02 (Bính Ngọ = 2026) != Đinh Mùi (2027) trên ngày 2027-02-14 (Giáp Tý: xung Ngọ, không xung Mùi).
    pre_lx_2027 = resolve_tam_su_card(
        "mo_rong_lam_an",
        birth_datetime_local="2027-01-02",
        as_of_iso="2027-02-10T09:30:00",
        reference_year=2027,
    )
    assert pre_lx_2027["signals"]["trach_nhat"]["best_day"]["can_chi_day"] == "Giáp Tý"
    assert pre_lx_2027["signals"]["trach_nhat"]["best_day"]["compat_loai"] == "luc_xung_chi"
    assert _extract_trach_nhat("2027-02-10", 2027, "Asia/Ho_Chi_Minh")["best_day"]["compat_loai"] == "binh_hoa"


def test_true_solar_time_dien_bien_tphcm_parity_and_shift() -> None:
    from engine.bat_tu.cast import cast_bat_tu
    from engine.bat_tu.luu_nien import analyze_luu_nien

    def _call(bdt: str, **kw: object) -> dict:
        out = resolve_tam_su_card(
            "mo_rong_lam_an",
            birth_datetime_local=bdt,
            gender="nam",
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            **kw,
        )
        out.pop("elapsed_ms", None)
        return out

    # 1) Điện Biên (103.02°Đ) lúc 23:10 ngày 15/02/1990 -> solar 22:48, đổi trụ ngày/giờ, Dụng thần, Nhật chủ, verdict.
    db_prov = _call("1990-02-15T23:10:00", birth_province="Điện Biên")
    db_lon = _call("1990-02-15T23:10:00", birth_longitude=103.02)
    db_none = _call("1990-02-15T23:10:00")
    db_explicit_none = _call("1990-02-15T23:10:00", birth_province=None, birth_longitude=None)

    assert db_none == db_explicit_none
    assert db_prov == db_lon
    assert db_prov["signals"]["luu_nguyet"]["dung_element"] == "kim"
    assert db_prov["signals"]["luu_nguyet"]["day_element"] == "kim"
    assert db_prov["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert db_none["signals"]["luu_nguyet"]["dung_element"] == "thổ"
    assert db_none["signals"]["luu_nguyet"]["day_element"] == "thủy"
    assert db_none["signals"]["luu_nguyet"]["overall_verdict"] == "thuận"
    assert db_prov["signals"]["luu_nguyet"] != db_none["signals"]["luu_nguyet"]

    # Đối chiếu khớp 100% trực tiếp với cast_bat_tu + analyze_luu_nien
    bt_db = cast_bat_tu(
        birth_datetime_local="1990-02-15T23:10:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_longitude=103.02,
        birth_mien="bac",
    )
    ln_db = analyze_luu_nien(bt_db, target_year=2027, timezone="Asia/Ho_Chi_Minh", include_luu_nguyet=True)
    assert db_prov["signals"]["luu_nguyet"]["dung_element"] == bt_db["dung_than"]["dung_than_element"]
    assert db_prov["signals"]["luu_nguyet"]["day_element"] == bt_db["tu_tru"]["day_master"]["element"]
    assert db_prov["signals"]["luu_nguyet"]["thap_than_year"] == ln_db["luu_nien"]["thap_than_vs_dm"]
    assert db_prov["signals"]["luu_nguyet"]["overall_verdict"] == ln_db["overall_verdict"]["verdict"]
    # Zero-PII: không lộ tên tỉnh hay kinh độ gốc trong payload trả về
    db_blob = json.dumps(db_prov, ensure_ascii=False).lower()
    assert "điện biên" not in db_blob
    assert "103.02" not in db_blob

    # 2) TP.HCM (106.70°Đ) lúc 06:55 ngày 17/05/1990 -> solar 07:06, đổi trụ giờ Quý Mão → Giáp Thìn.
    hcm_prov = _call("1990-05-17T06:55:00", birth_province="TP.HCM")
    hcm_lon = _call("1990-05-17T06:55:00", birth_longitude=106.70)
    hcm_none = _call("1990-05-17T06:55:00")
    assert hcm_prov == hcm_lon
    assert hcm_prov["signals"]["luu_nguyet"]["dung_element"] == "thủy"
    assert hcm_prov["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert hcm_none["signals"]["luu_nguyet"]["dung_element"] == "thổ"
    assert hcm_none["signals"]["luu_nguyet"]["overall_verdict"] == "thuận"

    # Tỉnh không nhận diện được -> fallback về giờ dân dụng (khớp bao_menh_pdf / tong_van_2027)
    assert _call("1990-05-17T06:55:00", birth_province="Vùng Đất Không Tồn Tại") == hcm_none


def test_true_solar_time_adr0040_no_double_rollback_and_greenwich_zero() -> None:
    def _call(bdt: str, tz: str = "Asia/Ho_Chi_Minh", **kw: object) -> dict:
        out = resolve_tam_su_card(
            "mo_rong_lam_an",
            birth_datetime_local=bdt,
            gender="nam",
            as_of_iso="2027-02-10T09:30:00",
            reference_year=2027,
            timezone=tz,
            **kw,
        )
        out.pop("elapsed_ms", None)
        return out

    # Bẫy ADR-0040: TP.HCM 1970-06-15T07:30 (Asia/Ho_Chi_Minh) chỉ lùi 1h đúng 1 lần -> 06:30+07 -> solar 06:37.
    hcm_1970 = _call("1970-06-15T07:30:00", "Asia/Ho_Chi_Minh", birth_province="TP.HCM")
    hcm_1970_gmt8 = _call("1970-06-15T07:30:00", "Etc/GMT-8", birth_province="TP.HCM")
    bkk_1970 = _call("1970-06-15T06:30:00", "Asia/Bangkok", birth_longitude=106.70)
    hn_1970 = _call("1970-06-15T07:30:00", "Asia/Ho_Chi_Minh", birth_province="Hà Nội")
    none_1970 = _call("1970-06-15T07:30:00", "Asia/Ho_Chi_Minh")
    assert hcm_1970 == hcm_1970_gmt8 == bkk_1970
    assert hcm_1970["signals"]["luu_nguyet"]["dung_element"] == "hỏa"
    assert hcm_1970["signals"]["luu_nguyet"]["overall_verdict"] == "thuận"
    assert hn_1970["signals"]["luu_nguyet"]["dung_element"] == "thủy"
    assert hn_1970["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert hcm_1970 != hn_1970
    assert hcm_1970 != none_1970

    # Greenwich 0.0° hợp lệ, KHÔNG bị coi là falsy/None và thắng birth_province.
    gw_utc_zero = _call("1990-11-03T12:45:00", "UTC", birth_longitude=0.0)
    gw_utc_none = _call("1990-11-03T12:45:00", "UTC")
    assert gw_utc_zero["signals"]["luu_nguyet"]["overall_verdict"] == "thử thách"
    assert gw_utc_none["signals"]["luu_nguyet"]["overall_verdict"] == "trung"
    assert gw_utc_zero != gw_utc_none

    gw_vn_zero = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", birth_longitude=0.0)
    gw_vn_override = _call(
        "1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", birth_province="TP.HCM", birth_longitude=0.0
    )
    gw_vn_hcm = _call("1990-05-17T08:30:00", "Asia/Ho_Chi_Minh", birth_province="TP.HCM")
    assert gw_vn_zero == gw_vn_override
    assert gw_vn_zero["signals"]["luu_nguyet"]["dung_element"] == "hỏa"
    assert gw_vn_hcm["signals"]["luu_nguyet"]["dung_element"] != "hỏa"


def test_true_solar_time_fail_closed_validation_zero_pii() -> None:
    secret_prov = "Tỉnh-Bí-Mật-" + ("X" * 80)
    bad_kwargs: list[dict[str, object]] = [
        {"birth_longitude": True},
        {"birth_longitude": False},
        {"birth_longitude": "103.02-bi-mat"},
        {"birth_longitude": float("nan")},
        {"birth_longitude": float("inf")},
        {"birth_longitude": float("-inf")},
        {"birth_longitude": 180.1},
        {"birth_longitude": -180.1},
        {"birth_province": secret_prov},
        {"birth_province": 12345},
    ]
    for kw in bad_kwargs:
        with pytest.raises(ValueError) as exc_info:
            resolve_tam_su_card(
                "mo_rong_lam_an",
                birth_datetime_local="1990-05-17T08:30:00",
                **kw,
            )
        msg = str(exc_info.value)
        assert "103.02-bi-mat" not in msg
        assert "Tỉnh-Bí-Mật" not in msg
        assert "1990-05-17" not in msg
