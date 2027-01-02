# -*- coding: utf-8 -*-
"""Hồi quy [392-JACCARD035-01]: hạ Jaccard 4-gram < 0.35 trên Thần Số & Liên Hoa.

Chỉ cá nhân hóa bằng dữ liệu thật của chính lá số / cặp số (số Đường đời,
Sứ mệnh, Ngày sinh, Năm cá nhân 2027; tên quẻ chính/biến, thượng/hạ quái,
hào động, quan hệ ngũ hành thực tế). Không xoay từ đồng nghĩa, không câu đệm.
"""
from __future__ import annotations

import json
import re
import unicodedata
from itertools import combinations

from fastapi.testclient import TestClient

from api.main import app

_client = TestClient(app)

_FORBIDDEN_TIER1 = re.compile(
    r"campbell|decoz|ngô tất tố|adr-|dụng thần|kỵ thần|hỉ thần|%",
    re.IGNORECASE,
)
_FORBIDDEN_LH_NO_PCT = re.compile(
    r"campbell|decoz|ngô tất tố|adr-|dụng thần|kỵ thần|hỉ thần",
    re.IGNORECASE,
)
_FORBIDDEN_LH_CODES = re.compile(r"\b(?:TA NAM|TA NỮ|TA|KTS)\b")

_TS_PROFILES_ASCII = {
    "P1": {"name": "Nguyen Van An", "birth_date": "1984-11-15", "target_year": 2027},
    "P2": {"name": "Tran Minh Binh", "birth_date": "1990-07-08", "target_year": 2027},
    "P3": {"name": "Le Thu Cuc", "birth_date": "1979-07-12", "target_year": 2027},
    "P4": {"name": "Pham Quoc Dung", "birth_date": "1968-03-21", "target_year": 2027},
}

_TS_PROFILES_VI = {
    "P1": {"name": "Nguyễn Văn An", "birth_date": "1984-11-15", "target_year": 2027},
    "P2": {"name": "Trần Minh Bình", "birth_date": "1990-07-08", "target_year": 2027},
    "P3": {"name": "Lê Thị Cúc", "birth_date": "1979-07-12", "target_year": 2027},
    "P4": {"name": "Phạm Quốc Dũng", "birth_date": "1968-03-21", "target_year": 2027},
}

_LH_PAIRS = ((1, 8), (2, 5), (3, 7), (4, 6))


def _word_4grams(text: str) -> set[tuple[str, ...]]:
    norm = unicodedata.normalize("NFC", text.lower())
    norm = re.sub(r"[^\w\s]", " ", norm, flags=re.UNICODE)
    words = [w for w in norm.split() if w]
    return {tuple(words[i : i + 4]) for i in range(max(0, len(words) - 3))}


def _jaccard4(a: str, b: str) -> float:
    sa, sb = _word_4grams(a), _word_4grams(b)
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _flatten_strings(obj: object, *, skip_keys: tuple[str, ...] = ()) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, list):
        out: list[str] = []
        for item in obj:
            out.extend(_flatten_strings(item, skip_keys=skip_keys))
        return out
    if isinstance(obj, dict):
        out = []
        for k, val in obj.items():
            if k in skip_keys:
                continue
            out.extend(_flatten_strings(val, skip_keys=skip_keys))
        return out
    return []


def _max_pair(texts: dict[str, str]) -> tuple[float, str, str]:
    return max(
        (_jaccard4(texts[a], texts[b]), a, b)
        for a, b in combinations(texts, 2)
    )


def test_392_than_so_cast_jaccard4_and_real_data_grounding() -> None:
    for mode, profiles in (("ascii", _TS_PROFILES_ASCII), ("vi", _TS_PROFILES_VI)):
        resps: dict[str, dict] = {}
        for key, payload in profiles.items():
            r = _client.post("/api/than-so/cast", json=payload)
            assert r.status_code == 200, (mode, key, r.text)
            resps[key] = r.json()

            reading = resps[key]["reading"]
            ps = reading["plain_summary"]
            core = resps[key]["core"]
            py = resps[key]["cycles"]["personal_year"]

            # Bám dữ liệu thật của chính lá số
            joined_ps = " ".join(_flatten_strings(ps))
            assert f"Đường Đời {core['life_path']['value']}" in joined_ps
            assert f"Sứ Mệnh {core['expression']['value']}" in joined_ps
            assert f"Năm {py['target_year']}: {py['value']}" in joined_ps

            # Sạch nguồn non-PD và ký tự cấm ở Tầng 1
            joined_reading = " ".join(_flatten_strings(reading))
            m = _FORBIDDEN_TIER1.search(joined_reading)
            assert not m, f"{mode}/{key} rò token cấm {m.group(0)!r}"

        ps_text = {k: " ".join(_flatten_strings(v["reading"]["plain_summary"])) for k, v in resps.items()}
        ps_json = {k: json.dumps(v["reading"]["plain_summary"], ensure_ascii=False) for k, v in resps.items()}
        rd_text = {k: " ".join(_flatten_strings(v["reading"])) for k, v in resps.items()}

        mx_ps, a, b = _max_pair(ps_text)
        assert mx_ps < 0.30, f"{mode} plain_summary.text {a}-{b}: {mx_ps:.4f} >= 0.30"
        mx_pj, a, b = _max_pair(ps_json)
        assert mx_pj < 0.35, f"{mode} plain_summary.json {a}-{b}: {mx_pj:.4f} >= 0.35"
        mx_rd, a, b = _max_pair(rd_text)
        assert mx_rd < 0.35, f"{mode} reading.text {a}-{b}: {mx_rd:.4f} >= 0.35"


def test_392_lien_hoa_cast_jaccard4_and_real_hexagram_grounding() -> None:
    for gender in ("nam", "nữ"):
        states: dict[str, dict] = {}
        for p, t in _LH_PAIRS:
            key = f"({p},{t})"
            r = _client.post(
                "/api/lien-hoa/cast",
                json={
                    "number_right_hand": p,
                    "number_left_hand": t,
                    "question_text": "công việc năm nay",
                    "gender": gender,
                },
            )
            assert r.status_code == 200, (gender, key, r.text)
            st = r.json()["lien_hoa_state"]
            states[key] = st

            kt0 = st["khong_thoi"][0]
            chanh = kt0["chanh"]
            bien = kt0["bien"]
            ls = st["luan_su"]
            deeper = st["luan_su_deeper"]

            # Gắn dữ kiện quẻ thật: quẻ chính/biến, thượng/hạ quái, hào động
            for txt in (ls["composed_summary"], deeper["composed_synthesis_full"]):
                assert chanh["name_vi"] in txt
                assert bien["name_vi"] in txt
                assert f"{chanh['upper_trigram']}/{chanh['lower_trigram']}" in txt
                assert f"hào {kt0['hao']}" in txt
                assert "%" not in txt
                assert not _FORBIDDEN_LH_NO_PCT.search(txt), txt
                assert not _FORBIDDEN_LH_CODES.search(txt), txt

            # Kiểm chuỗi hiển thị người dùng (bỏ qua mã máy nội bộ như chanh_dang_tien_de, chu_su, menh_cung_lt)
            all_ls_txt = " ".join(
                _flatten_strings(ls, skip_keys=("chanh_dang_tien_de", "menh_cung_lt"))
                + _flatten_strings(deeper, skip_keys=("chu_su",))
            )
            assert not _FORBIDDEN_LH_NO_PCT.search(all_ls_txt), f"{gender}/{key}: rò token cấm"
            assert not _FORBIDDEN_LH_CODES.search(all_ls_txt), f"{gender}/{key}: rò mã TA/KTS"

        checks = {
            "luan_su.composed_summary": {k: v["luan_su"]["composed_summary"] for k, v in states.items()},
            "luan_su.domain_readings": {k: " ".join(_flatten_strings(v["luan_su"]["domain_readings"])) for k, v in states.items()},
            "luan_su.full_text": {k: " ".join(_flatten_strings(v["luan_su"])) for k, v in states.items()},
            "luan_su_deeper.synthesis": {k: v["luan_su_deeper"]["composed_synthesis_full"] for k, v in states.items()},
            "luan_su_deeper.full_text": {k: " ".join(_flatten_strings(v["luan_su_deeper"])) for k, v in states.items()},
            "combined_all_text": {
                k: " ".join(_flatten_strings(v["luan_su"]) + _flatten_strings(v["luan_su_deeper"]))
                for k, v in states.items()
            },
        }
        for label, mapping in checks.items():
            mx, a, b = _max_pair(mapping)
            assert mx < 0.30, f"{gender} {label} {a}-{b}: {mx:.4f} >= 0.30"
