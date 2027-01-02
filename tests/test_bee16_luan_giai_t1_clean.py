# -*- coding: utf-8 -*-
"""Hồi quy Bee 16 (Ca 394): rà sạch lời đọc Tầng 1 đời thường & ranh giới công khai
của `compose_luan_giai` / `POST /api/bat-tu/luan-giai`.

Khóa trên 10 hồ sơ giả lập (đủ 10 can ngày, 4 mùa, 5 nam / 5 nữ) + mốc ADR-0040
`1970-06-15T07:15 Etc/GMT-8` (KHÔNG dùng ngày sinh người thật):
  - 0 chữ Hán (CJK) trong cả đầu ra gốc lẫn đầu ra công khai (và quét rộng 150 lá).
  - 0 tên tác giả hiện đại / nguồn non-PD / số trang / khóa `trang*` sau `sanitize_bat_tu_public`
    và trên route `POST /api/bat-tu/luan-giai`, bảo đảm lũy đẳng.
  - 0 chuỗi nội bộ (`Sổ mới chép`, `máy xét`, `máy chọn`, `phép chấm điểm`, `17 trên 40`, ...).
  - 0 từ hù dọa / phán định tuyệt đối ở các mục đọc Tầng 1 & ghi chú biên tập.
  - Có giải thích đời thường Tầng 1 lần đầu (`bản mệnh (can ngày)`, `chặng 10 năm`,
    `hành nên bổ trợ` / `hành hỗ trợ` / `hành nên tiết chế`).
"""
from __future__ import annotations

import random
import re
from typing import Any

from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu import cast_bat_tu, compose_luan_giai
from engine.bat_tu.public_sanitize import clean_bat_tu_public_text, sanitize_bat_tu_public

_PROFILES_10: tuple[tuple[str, str, str, int], ...] = (
    ("1984-02-10T07:15", "Asia/Ho_Chi_Minh", "nam", 42),  # Giáp, Xuân
    ("1985-05-11T10:15", "Asia/Ho_Chi_Minh", "nữ", 41),   # Canh, Hạ
    ("1986-08-12T13:15", "Asia/Ho_Chi_Minh", "nam", 40),  # Mậu, Thu
    ("1987-11-13T16:15", "Asia/Ho_Chi_Minh", "nữ", 39),   # Bính, Đông
    ("1988-02-14T19:15", "Asia/Ho_Chi_Minh", "nam", 38),  # Kỷ, Xuân
    ("1989-05-15T22:15", "Asia/Ho_Chi_Minh", "nữ", 37),   # Ất, Hạ
    ("1990-08-16T01:15", "Asia/Ho_Chi_Minh", "nam", 36),  # Quý, Thu
    ("1991-11-17T04:15", "Asia/Ho_Chi_Minh", "nữ", 35),   # Tân, Đông
    ("1988-02-12T19:15", "Asia/Ho_Chi_Minh", "nam", 38),  # Đinh, Xuân
    ("1992-02-16T07:15", "Asia/Ho_Chi_Minh", "nữ", 34),   # Nhâm, Xuân
)
_ADR40_PROFILE: tuple[str, str, str, int] = ("1970-06-15T07:15", "Etc/GMT-8", "nam", 56)
_ALL_PROFILES = (*_PROFILES_10, _ADR40_PROFILE)

_EXPECTED_KEYS = frozenset({
    "method_id",
    "source_ref",
    "paradigm_guard",
    "overview",
    "cuong_do_nhat_chu",
    "ngu_hanh_balance",
    "cach_cuc_luan",
    "extreme_pattern_luan",
    "dung_than_luan",
    "thap_than_pattern",
    "favorable_combinations",
    "warnings",
    "truong_sinh_luan",
    "than_sat_highlights",
    "dai_van_current",
    "bo_huong",
    "tinh_cach",
    "muoi_than_tru",
    "luan_sau_0069",
    "closing",
})

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_NON_PD_RE = re.compile(
    r"Thiệu\s+Vĩ\s+Hoa|Trần\s+Viên|Vũ\s+Tài\s+Lục|Xuân\s+Cang|Nguyễn\s+Hiến\s+Lê|"
    r"Ngô\s+Tất\s+Tố|Nguyễn\s+Văn\s+Mậu|NXB\s+Văn|Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ|"
    r"Dự\s+báo\s+theo\s+Tử\s+Bình|tái\s+bản\s+lần|"
    r"\btr\.?[ \t]*\d{1,4}(?:[ \t]*[-–][ \t]*\d{1,4})?|\btrang[ \t]+\d+",
    re.IGNORECASE,
)
_INTERNAL_RE = re.compile(
    r"tầng\s*[123]|ADR-\d+|PR\s*#\d+|Ca\s*\d+|gate\.sh|luan_giai\.py|luan_theo_sach|"
    r"so_doi_song|di_biet_sach|máy\s+xét|máy\s+chọn|Sổ\s+mới\s+chép|máy\s+tính|"
    r"phép\s+chấm\s+điểm|17\s+trên\s+40",
    re.IGNORECASE,
)
_SCARE_RE = re.compile(
    r"đại\s+hung|phá\s+sản|chết\s+chóc|sẽ\s+gặp\s+họa|sẽ\s+gặp\s+hoạ|chắc\s+chắn|"
    r"cô\s+độc|tuyệt\s+tự|đứt\s+gân|họa\s+bất\s+ngờ|hoạ\s+bất\s+ngờ|tai\s+họa|tai\s+hoạ|"
    r"tàn\s+tật|chết\b|yểu\b|tuyệt\s+mệnh|đoản\s+mệnh|khắc\s+vợ|khắc\s+chồng|sát\s+thê|"
    r"nghèo\s+đói|vợ\s+lẽ|con\s+nuôi|gặp\s+hại|cha\s+mất|lưu\s+vong|phá\s+gia|bại\s+gia",
    re.IGNORECASE,
)


def _walk_strings(obj: Any, path: str = ""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")


def _walk_keys(obj: Any):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from _walk_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_keys(v)


def _strip_guillemets(text: str) -> str:
    return re.sub(r"«[^«»]*»", " ", text)


def test_ten_profiles_cover_all_stems_and_four_seasons() -> None:
    stems = set()
    seasons = set()
    genders = set()
    for dt, tz, g, _age in _PROFILES_10:
        st = cast_bat_tu(birth_datetime_local=dt, timezone=tz, gender=g)
        stems.add(st["tu_tru"]["day_master"]["stem"])
        seasons.add(int(dt[5:7]))
        genders.add(g)
    assert len(stems) == 10, stems
    assert seasons == {2, 5, 8, 11}, seasons
    assert genders == {"nam", "nữ"}


def test_zero_cjk_in_compose_and_public_output_including_150_random() -> None:
    for dt, tz, g, age in _ALL_PROFILES:
        st = cast_bat_tu(birth_datetime_local=dt, timezone=tz, gender=g)
        raw = compose_luan_giai(st, current_age=age)
        pub = sanitize_bat_tu_public(raw)
        assert set(raw) == _EXPECTED_KEYS
        assert set(pub) == _EXPECTED_KEYS
        for label, payload in (("raw", raw), ("public", pub)):
            for path, s in _walk_strings(payload):
                assert not _CJK_RE.search(s), f"{dt} {label} {path}: {s!r}"
        assert raw["cach_cuc_luan"]["name"].endswith("cách")
        assert "(" not in raw["cach_cuc_luan"]["name"]

    rd = random.Random(2027)
    for _ in range(150):
        dt = (
            f"{rd.randint(1950, 2010):04d}-{rd.randint(1, 12):02d}-{rd.randint(1, 28):02d}"
            f"T{rd.randint(0, 23):02d}:{rd.randint(0, 59):02d}"
        )
        g = rd.choice(("nam", "nữ"))
        st = cast_bat_tu(birth_datetime_local=dt, timezone="Asia/Ho_Chi_Minh", gender=g)
        pub = sanitize_bat_tu_public(compose_luan_giai(st, current_age=rd.randint(18, 70)))
        for path, s in _walk_strings(pub):
            assert not _CJK_RE.search(s), f"{dt} {path}: {s!r}"


def test_zero_non_pd_internal_and_scare_on_profiles_and_route() -> None:
    t1_fields = (
        ("overview",),
        ("paradigm_guard",),
        ("closing",),
        ("cuong_do_nhat_chu", "narrative"),
        ("ngu_hanh_balance", "narrative"),
        ("cach_cuc_luan", "name"),
        ("cach_cuc_luan", "narrative"),
        ("dung_than_luan", "narrative"),
        ("dai_van_current", "narrative"),
        ("bo_huong", "narrative"),
        ("tinh_cach", "chua_chep"),
        ("muoi_than_tru", "cach_xet"),
        ("muoi_than_tru", "chua_chep"),
    )

    for dt, tz, g, age in _ALL_PROFILES:
        st = cast_bat_tu(birth_datetime_local=dt, timezone=tz, gender=g)
        raw = compose_luan_giai(st, current_age=age)
        pub = sanitize_bat_tu_public(raw)

        # RAW: giữ source_ref đối chiếu nội bộ nhưng sạch hoàn toàn chuỗi nội bộ.
        assert "Thiệu Vĩ Hoa" in raw["source_ref"] and "tr." in raw["source_ref"]
        for path, s in _walk_strings(raw):
            m = _INTERNAL_RE.search(s)
            assert not m, f"RAW internal {dt} {path} [{m.group(0)}]: {s!r}"

        # PUBLIC: 0 non-PD, 0 khóa trang*, 0 nội bộ, lũy đẳng.
        for k in _walk_keys(pub):
            if isinstance(k, str):
                assert k != "trang" and not k.startswith("trang_") and k not in {"van_trang", "page", "pages"}, k
        for path, s in _walk_strings(pub):
            m_pd = _NON_PD_RE.search(s)
            assert not m_pd, f"PUB non-PD {dt} {path} [{m_pd.group(0)}]: {s!r}"
            m_int = _INTERNAL_RE.search(s)
            assert not m_int, f"PUB internal {dt} {path} [{m_int.group(0)}]: {s!r}"
            assert clean_bat_tu_public_text(s) == s, f"non-idempotent {dt} {path}: {s!r}"

        # Các đoạn Tầng 1 & ghi chú biên tập (ngoài trích nguyên văn «...»): 0 từ hù dọa / phán định tuyệt đối.
        for keys in t1_fields:
            cur: Any = pub
            for k in keys:
                cur = cur[k]
            assert isinstance(cur, str) and cur.strip()
            outside = _strip_guillemets(cur)
            m_sc = _SCARE_RE.search(outside)
            assert not m_sc, f"T1 scare {dt} {'.'.join(keys)} [{m_sc.group(0)}]: {cur!r}"

        assert "(: «" not in pub["muoi_than_tru"]["cach_xet"]
        assert ". hệ quy chiếu" not in pub["tinh_cach"]["chua_chep"]

    client = TestClient(app)
    for dt, tz, g, age in (_PROFILES_10[0], _PROFILES_10[5], _ADR40_PROFILE):
        r = client.post(
            "/api/bat-tu/luan-giai",
            json={"birth_datetime_local": dt, "timezone": tz, "gender": g, "current_age": age},
        )
        assert r.status_code == 200, (dt, tz, r.status_code, r.text)
        lg = r.json()["luan_giai"]
        assert set(lg) == _EXPECTED_KEYS
        for path, s in _walk_strings(lg):
            assert not _CJK_RE.search(s), (dt, path, s)
            assert not _NON_PD_RE.search(s), (dt, path, s)
            assert not _INTERNAL_RE.search(s), (dt, path, s)
            assert clean_bat_tu_public_text(s) == s, (dt, path, s)


def test_t1_plain_vietnamese_glosses_and_null_age() -> None:
    st = cast_bat_tu(birth_datetime_local=_ADR40_PROFILE[0], timezone=_ADR40_PROFILE[1], gender=_ADR40_PROFILE[2])
    lg = compose_luan_giai(st, current_age=_ADR40_PROFILE[3])
    assert "bản mệnh (can ngày" in lg["overview"]
    assert "hành nào nên bổ trợ (dụng thần)" in lg["overview"]
    assert "chặng 10 năm nào (đại vận)" in lg["overview"]
    assert lg["cuong_do_nhat_chu"]["narrative"].startswith("Bản mệnh (can ngày / nhật chủ) **")
    assert "**Dụng thần (hành nên bổ trợ):" in lg["dung_than_luan"]["narrative"]
    assert "**Hỉ thần (hành hỗ trợ):" in lg["dung_than_luan"]["narrative"]
    assert "**Kỵ thần (hành nên tiết chế):" in lg["dung_than_luan"]["narrative"]
    assert "đang ở chặng 10 năm (đại vận) **" in lg["dai_van_current"]["narrative"]
    assert "Hành nên bổ trợ (dụng thần) của lá là **" in lg["bo_huong"]["narrative"]
    assert "hành hỗ trợ (hỉ thần) là **" in lg["bo_huong"]["narrative"]
    assert "Hành nên tiết chế (kỵ thần) là **" in lg["bo_huong"]["narrative"]
    assert "khí chính (bản khí)" in lg["muoi_than_tru"]["cach_xet"]
    assert "yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị)" in lg["muoi_than_tru"]["cach_xet"]

    lg_no_age = compose_luan_giai(st, current_age=None)
    assert lg_no_age["dai_van_current"]["current_cycle"] is None
    assert "chặng 10 năm (đại vận) nào" in lg_no_age["dai_van_current"]["narrative"]
