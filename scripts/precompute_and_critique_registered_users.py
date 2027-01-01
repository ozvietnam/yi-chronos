#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chạy trước 100% lá số user đã đăng ký, phản biện 4 lớp và lưu sẵn vào ngăn riêng từng user.

Đặc điểm an toàn bắt buộc:
- Không bao giờ sửa/xóa bảng gốc `users` hoặc `user_persons`.
- Khi bật `--save-publications`, bắt buộc bật kèm `--backup-first` để sao lưu nguyên tử
  `users.sqlite3` bằng `sqlite3.Connection.backup()` và kiểm `PRAGMA integrity_check`.
- Lưu tách biệt vào `{pub_root}/u{user_id}/{safe_pk}/trang_hoi_tu_v2/` + ghi `user_publications`
  và `user_castings` gắn `algo_version` + `verdict` (`4L_PASS` / `4L_FAIL`).
- Kiểm khóa cô lập Owner-Only (User A tuyệt đối không đọc được ngăn của User B).
- Báo cáo phản biện tổng hợp đầu ra hoàn toàn ẩn danh (**Zero-PII**).
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import re
import sqlite3
import sys
import tempfile
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from engine.cross_paradigm.ban_hoi_tu_1_trang import build_ban_hoi_tu_1_trang
from engine.cross_paradigm.phan_bien_ket_qua_user import (
    _resolve_place_geo,
    _resolve_use_early_zi,
    _short_hash,
    _tuoi_mu_with_zi,
    phan_bien_4_lop,
)
from engine.tu_vi.from_birth import _bay_gio_vn, cast_la_so_from_birth

PUB_TYPE = "trang_hoi_tu_v2"
ALGO_VERSION = "trang_hoi_tu_v2_4layer_0052_0054_2.0"
_SAFE_PK_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_BIRTH_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?$")
_PLAIN_LEAK_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("server_term", re.compile(r"máy chủ", re.I)),
    ("adr_ref", re.compile(r"\bADR-\d{4}\b", re.I)),
    ("internal_note_dung_than", re.compile(r"KHÔNG tự ý đổi dụng thần", re.I)),
    ("internal_note_bat_buoc", re.compile(r"bắt buộc gắn rõ", re.I)),
    ("decimal_percent", re.compile(r"(?<!\d)\d+[.,]\d+[ \t]*%")),
)


def _audit_plain_tier_records(records: list[Mapping[str, Any]]) -> dict[str, Any]:
    """Kiểm ẩn danh (Zero-PII) chuẩn 3 Tầng Đời Thường (0052–0054) cho toàn bộ lô cache."""
    plain_ready = 0
    imagery_ready = 0
    depth_ready = 0
    issues: list[dict[str, str]] = []
    bad_case_ids: set[str] = set()
    for rec in records:
        cid = str(rec.get("case_id") or "unknown")
        payload = rec.get("payload") if isinstance(rec.get("payload"), Mapping) else {}
        po = payload.get("plain_overview") if isinstance(payload.get("plain_overview"), Mapping) else {}
        pd = payload.get("plain_depth") if isinstance(payload.get("plain_depth"), Mapping) else {}
        has_plain = all(isinstance(po.get(k), str) and po.get(k).strip() for k in ("headline_vi", "tension_vi", "action_now_vi"))
        has_imagery = isinstance(po.get("imagery_vi"), str) and bool(po.get("imagery_vi").strip())
        has_depth = all(isinstance(pd.get(k), str) and pd.get(k).strip() for k in ("inner_mirror_vi", "action_window_vi"))
        if has_plain:
            plain_ready += 1
        else:
            bad_case_ids.add(cid)
            issues.append({"case_id": cid, "field": "plain_overview", "reason": "missing_required_fields"})
        if has_imagery:
            imagery_ready += 1
        else:
            bad_case_ids.add(cid)
            issues.append({"case_id": cid, "field": "plain_overview.imagery_vi", "reason": "missing_required_fields"})
        if has_depth:
            depth_ready += 1
        else:
            bad_case_ids.add(cid)
            issues.append({"case_id": cid, "field": "plain_depth", "reason": "missing_required_fields"})
        fields_to_scan: list[tuple[str, Any]] = [
            (f"plain_overview.{k}", v) for k, v in po.items()
        ] + [
            (f"plain_depth.{k}", v) for k, v in pd.items()
        ]
        domains = payload.get("domains") if isinstance(payload.get("domains"), Mapping) else {}
        for dom_key, dom_val in domains.items():
            if isinstance(dom_val, Mapping) and isinstance(dom_val.get("plain_summary_vi"), str):
                fields_to_scan.append((f"domains.{dom_key}.plain_summary_vi", dom_val["plain_summary_vi"]))
        for field_path, val in fields_to_scan:
            if not isinstance(val, str):
                continue
            norm_val = unicodedata.normalize("NFC", val)
            for rule_code, rx in _PLAIN_LEAK_RULES:
                if rx.search(norm_val):
                    bad_case_ids.add(cid)
                    issues.append({"case_id": cid, "field": field_path, "reason": rule_code})
    return {
        "total_records": len(records),
        "plain_ready_count": plain_ready,
        "imagery_ready_count": imagery_ready,
        "depth_ready_count": depth_ready,
        "leak_count": sum(1 for i in issues if i["reason"] != "missing_required_fields"),
        "all_plain_clean": len(bad_case_ids) == 0,
        "bad_case_ids": sorted(bad_case_ids),
        "issues": issues,
    }


def sanitize_person_key(person_key: str) -> str:
    """Chặn path traversal và ký tự nguy hiểm trong `person_key`."""
    pk = str(person_key or "").strip()
    if not _SAFE_PK_RE.fullmatch(pk) or ".." in pk:
        raise ValueError(f"person_key không hợp lệ / không an toàn: {person_key!r}")
    return pk


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def atomic_sqlite_backup(db_path: Path, backup_dir: Path) -> Path:
    """Sao lưu nguyên tử SQLite và kiểm toàn vẹn trước khi ghi."""
    if not db_path.exists():
        raise FileNotFoundError(f"Không tìm thấy DB: {db_path}")
    backup_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    dst = backup_dir / f"{db_path.stem}.backup_{ts}_{os.getpid()}.sqlite3"
    src_uri = f"{db_path.resolve().as_uri()}?mode=ro"
    src_con = sqlite3.connect(src_uri, uri=True)
    dst_con = sqlite3.connect(str(dst))
    ok = False
    try:
        src_con.backup(dst_con)
        check = dst_con.execute("PRAGMA integrity_check").fetchone()
        if not check or check[0] != "ok":
            raise RuntimeError(f"Bản sao lưu hỏng integrity_check: {check}")
        ok = True
    finally:
        dst_con.close()
        src_con.close()
        if not ok and dst.exists():
            dst.unlink(missing_ok=True)
    return dst


def _is_valid_birth(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not _BIRTH_ISO_RE.match(s):
        return False
    try:
        datetime.fromisoformat(s.replace(" ", "T"))
        return True
    except ValueError:
        return False


def _load_active_profiles(db_path: Path) -> tuple[list[dict[str, Any]], int]:
    """Đọc chỉ-đọc toàn bộ `users.is_suspended=0` × `user_persons` có giờ sinh hợp lệ."""
    con = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        suspended_skipped = con.execute(
            "SELECT COUNT(*) FROM user_persons p JOIN users u ON u.user_id = p.user_id "
            "WHERE COALESCE(u.is_suspended, 0) != 0"
        ).fetchone()[0]
        rows = con.execute(
            """
            SELECT u.user_id, p.person_key, p.gender, p.birth_datetime_local,
                   p.timezone, p.birth_place
            FROM user_persons p
            JOIN users u ON u.user_id = p.user_id
            WHERE COALESCE(u.is_suspended, 0) = 0
            ORDER BY u.user_id ASC, p.id ASC
            """
        ).fetchall()
    finally:
        con.close()

    valid: list[dict[str, Any]] = []
    for r in rows:
        b = (r["birth_datetime_local"] or "").strip()
        if not _is_valid_birth(b):
            continue
        valid.append({
            "user_id": int(r["user_id"]),
            "person_key": str(r["person_key"]),
            "gender": "nữ" if str(r["gender"] or "").strip().lower() in ("nữ", "nu", "female", "f") else "nam",
            "birth_datetime_local": b.replace(" ", "T"),
            "timezone": str(r["timezone"] or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh",
            "birth_place": r["birth_place"],
        })
    return valid, int(suspended_skipped)


def _compute_profile_bundle(
    profile: Mapping[str, Any],
    *,
    case_id: str,
    as_of: Optional[str],
    zi_convention: str,
) -> dict[str, Any]:
    """Tính kết quả đa phái (tự dùng `trang_hoi_tu.py` nếu có trên nhánh, ngược lại dùng `ban_hoi_tu_1_trang.py`)."""
    bdt = profile["birth_datetime_local"]
    tz = profile["timezone"]
    gender = profile["gender"]
    birth_place = str(profile.get("birth_place") or "").strip() or None
    birth_mien, birth_lon = _resolve_place_geo(birth_place)
    use_early_zi = _resolve_use_early_zi(zi_convention)
    resolved_zi = "early" if use_early_zi else "late"
    as_of_date = (as_of or _bay_gio_vn().isoformat(timespec="minutes"))[:10]

    from core.true_solar_time import gio_mat_troi
    from engine.bat_tu import cast_bat_tu

    is_early_zi = datetime.fromisoformat(
        gio_mat_troi(
            bdt, tz,
            birth_longitude=birth_lon,
            birth_province=birth_place if (birth_mien or birth_lon is not None) else None,
        )
    ).hour == 23
    bat_tu_state = cast_bat_tu(
        birth_datetime_local=bdt,
        timezone=tz,
        gender=gender,
        birth_mien=birth_mien,
        birth_longitude=birth_lon,
        day_pillar_convention=("early_zi" if use_early_zi else "late_zi"),
    )
    la_so = cast_la_so_from_birth(
        birth_datetime_local=bdt,
        timezone=tz,
        gender=gender,
        birth_longitude=birth_lon,
        birth_province=birth_place if (birth_mien or birth_lon is not None) else None,
        early_zi=use_early_zi,
    )

    payload: dict[str, Any]
    engine_used = "ban_hoi_tu_1_trang"
    try:
        from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu  # type: ignore

        kwargs: dict[str, Any] = {
            "case_label": case_id,
            "birth_datetime_local": bdt,
            "gender": gender,
            "timezone": tz,
            "zi_convention": zi_convention,
        }
        sig = inspect.signature(build_trang_hoi_tu)
        if as_of and "as_of_datetime_local" in sig.parameters:
            kwargs["as_of_datetime_local"] = as_of
        if birth_mien and "birth_mien" in sig.parameters:
            kwargs["birth_mien"] = birth_mien
        if birth_lon is not None and "birth_longitude" in sig.parameters:
            kwargs["birth_longitude"] = birth_lon
        if birth_place and "birth_province" in sig.parameters and (birth_mien or birth_lon is not None):
            kwargs["birth_province"] = birth_place
        payload = build_trang_hoi_tu(**kwargs)
        engine_used = "trang_hoi_tu_v2"
    except ImportError:
        payload = build_ban_hoi_tu_1_trang(
            case_label=case_id,
            bat_tu_state=bat_tu_state,
            la_so=la_so,
        )
        if is_early_zi:
            from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty

            sl = dung_song_la_da_ty(
                birth_datetime_local=bdt,
                gender=gender,
                timezone=tz,
                birth_longitude=birth_lon,
                birth_province=birth_place if (birth_mien or birth_lon is not None) else None,
            )
            payload["active_convention"] = {
                "is_early_zi_window": True,
                "requested": zi_convention,
                "selected": resolved_zi,
                "la_a_summary": {
                    "lunar": sl["la_a"]["ngay_am"],
                    "cuc": sl["la_a"]["cuc_name"],
                    "menh": sl["la_a"]["menh_branch"],
                    "tu_vi": sl["la_a"]["tu_vi_branch"],
                },
                "la_b_summary": {
                    "lunar": sl["la_b"]["ngay_am"],
                    "cuc": sl["la_b"]["cuc_name"],
                    "menh": sl["la_b"]["menh_branch"],
                    "tu_vi": sl["la_b"]["tu_vi_branch"],
                },
                "note_vi": "Khung 23:00–23:59 có 2 quy ước ngày âm hợp lệ; đã dựng đối chiếu Song Lá.",
            }

    payload.setdefault(
        "tuoi_mu",
        _tuoi_mu_with_zi(bdt, as_of=as_of, timezone=tz, zi_convention=zi_convention, birth_place=birth_place),
    )
    from engine.cross_paradigm.plain_tiers import attach_plain_tiers

    payload = attach_plain_tiers(payload)
    return {
        "case_id": case_id,
        "user_id": profile["user_id"],
        "person_key": profile["person_key"],
        "birth_datetime_local": bdt,
        "birth_place": birth_place,
        "gender": gender,
        "timezone": tz,
        "zi_convention": zi_convention,
        "resolved_zi": resolved_zi,
        "as_of": as_of,
        "as_of_date": as_of_date,
        "engine_used": engine_used,
        "tu_vi_state": la_so,
        "bat_tu_state": bat_tu_state,
        "payload": payload,
    }


def _render_markdown(payload: Mapping[str, Any], critique: Mapping[str, Any]) -> str:
    lines = [
        f"# Trang Hội Tụ ({payload.get('case_label', 'ho_so')})",
        "",
        f"- **Phiên bản thuật toán:** `{ALGO_VERSION}`",
        f"- **Kết luận Phản biện 4 lớp:** `{critique['critique_verdict']}`",
        f"- **Nguyên tắc:** {payload.get('paradigm_guard', '')}",
        "",
    ]
    po = payload.get("plain_overview") if isinstance(payload.get("plain_overview"), Mapping) else {}
    pd = payload.get("plain_depth") if isinstance(payload.get("plain_depth"), Mapping) else {}
    if po:
        lines.extend([
            "## Tầng 1 · Đọc nhanh đời thường",
            f"- **Tâm điểm:** {po.get('headline_vi', '')}",
        ])
        if po.get("tempo_vi"):
            lines.append(f"- **Nhịp chính:** {po['tempo_vi']}")
        if po.get("imagery_vi"):
            lines.append(f"- **Hình ảnh dễ liên tưởng:** {po['imagery_vi']}")
        if po.get("tension_vi"):
            lines.append(f"- **Điểm cần giữ nhịp:** {po['tension_vi']}")
        if po.get("action_now_vi"):
            lines.append(f"- **Việc nhỏ nên làm ngay:** {po['action_now_vi']}")
        lines.append("")
    if pd and (pd.get("inner_mirror_vi") or pd.get("action_window_vi")):
        lines.append("## Chiều sâu bổ trợ")
        if pd.get("inner_mirror_vi"):
            lines.append(f"- **Nội tâm sâu:** {pd['inner_mirror_vi']}")
        if pd.get("action_window_vi"):
            lines.append(f"- **Cửa sáng hành động:** {pd['action_window_vi']}")
        lines.append("")
    lines.append("## 3 Hành động thực tế")
    acts = payload.get("hanh_dong_thuc_te") or payload.get("actions") or []
    for a in acts:
        lines.append(f"- **{a.get('so', '?')}. {a.get('can_cu_phai', '')}:** Nên: {a.get('viec_nen_lam', '')} | Tránh: {a.get('viec_nen_tranh', '')}")
    return "\n".join(lines) + "\n"


def _save_user_publication_and_casting(
    con: sqlite3.Connection,
    *,
    pub_root: Path,
    base_dir_rel_root: Path,
    record: Mapping[str, Any],
    critique: Mapping[str, Any],
) -> dict[str, Any]:
    uid = int(record["user_id"])
    safe_pk = sanitize_person_key(record["person_key"])
    pub_root_resolved = pub_root.resolve()
    target_dir = (pub_root_resolved / f"u{uid}" / safe_pk / PUB_TYPE).resolve()
    if not target_dir.is_relative_to(pub_root_resolved):
        raise PermissionError("Từ chối ghi ngoài thư mục user_publications.")

    zi_conv = str(record.get("zi_convention") or "auto")
    resolved_zi = str(record.get("resolved_zi") or ("early" if _resolve_use_early_zi(zi_conv) else "late"))
    as_of_date = str(record.get("as_of_date") or "")
    birth_place_raw = str(record.get("birth_place") or "").strip() or None
    birth_place_hash = _short_hash(birth_place_raw) if birth_place_raw else ""
    try:
        from engine.cross_paradigm.trang_hoi_tu import compute_cache_input_digest

        input_digest = compute_cache_input_digest(
            user_id=uid,
            person_key=safe_pk,
            birth_datetime_local=str(record["birth_datetime_local"]),
            timezone=str(record["timezone"]),
            birth_province=birth_place_raw,
            gender=str(record["gender"]),
            zi_convention=zi_conv,
            resolved_zi=resolved_zi,
            as_of_date=as_of_date,
        )
    except ImportError:
        input_digest = hashlib.sha256(
            f"{uid}|{safe_pk}|{str(record['birth_datetime_local'])[:16]}|{record['timezone']}|{birth_place_hash}|{record['gender']}|{zi_conv}|{resolved_zi}|{as_of_date[:7]}".encode("utf-8")
        ).hexdigest()[:16]
    data_text = json.dumps(record["payload"], ensure_ascii=False, indent=2)
    critique_text = json.dumps(critique, ensure_ascii=False, indent=2)
    md_text = _render_markdown(record["payload"], critique)
    meta = {
        "user_id": uid,
        "person_key": safe_pk,
        "pub_type": PUB_TYPE,
        "algo_version": ALGO_VERSION,
        "engine_used": record["engine_used"],
        "critique_verdict": critique["critique_verdict"],
        "input_digest": input_digest,
        "zi_convention": zi_conv,
        "resolved_zi": resolved_zi,
        "as_of_date": as_of_date,
        "birth_place_hash": birth_place_hash,
        "generated_at": int(time.time()),
    }
    _atomic_write_text(target_dir / "data.json", data_text)
    _atomic_write_text(target_dir / "critique.json", critique_text)
    _atomic_write_text(target_dir / "output.md", md_text)
    _atomic_write_text(target_dir / "meta.json", json.dumps(meta, ensure_ascii=False, indent=2))

    try:
        file_dir_rel = str(target_dir.relative_to(base_dir_rel_root.resolve()))
    except ValueError:
        file_dir_rel = f"data/user_publications/u{uid}/{safe_pk}/{PUB_TYPE}"

    now = int(time.time())
    formats = json.dumps({"json": "data.json", "md": "output.md", "critique": "critique.json", "meta": "meta.json"})
    existing = con.execute(
        "SELECT id FROM user_publications WHERE user_id=? AND person_key=? AND pub_type=?",
        (uid, safe_pk, PUB_TYPE),
    ).fetchone()
    if existing:
        con.execute(
            """UPDATE user_publications SET
               title=?, file_dir=?, formats=?, total_chars=?, cost_usd=0,
               provider='local_engine', model='0_llm', version=?, generated_at=?, status='active', notes=?
               WHERE id=?""",
            ("Trang Hội Tụ đa phái (đã phản biện 4 lớp)", file_dir_rel, formats, len(data_text),
             ALGO_VERSION, now, critique["critique_verdict"], existing[0]),
        )
    else:
        con.execute(
            """INSERT INTO user_publications
               (user_id, person_key, pub_type, title, file_dir, formats,
                total_chars, cost_usd, provider, model, version, generated_at, status, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, 0, 'local_engine', '0_llm', ?, ?, 'active', ?)""",
            (uid, safe_pk, PUB_TYPE, "Trang Hội Tụ đa phái (đã phản biện 4 lớp)", file_dir_rel,
             formats, len(data_text), ALGO_VERSION, now, critique["critique_verdict"]),
        )

    con.execute(
        """INSERT INTO user_castings
           (user_id, method, subject_person_key, question, input_json, result_json,
            verdict, tags, note, algo_version, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            uid,
            PUB_TYPE,
            safe_pk,
            "Trang Hội Tụ tổng hợp đa phái",
            json.dumps({
                "input_digest": input_digest,
                "timezone": record["timezone"],
                "zi_convention": zi_conv,
                "resolved_zi": resolved_zi,
                "as_of_date": as_of_date,
                "birth_place_hash": birth_place_hash,
            }, ensure_ascii=False),
            data_text,
            critique["critique_verdict"],
            "precomputed,trang_hoi_tu,4layer_critique",
            f"critique_verdict={critique['critique_verdict']}",
            ALGO_VERSION,
            now,
        ),
    )
    return {"user_id": uid, "person_key": safe_pk, "file_dir": file_dir_rel, "verdict": critique["critique_verdict"]}


def read_owner_publication(
    db_path: Path,
    pub_root: Path,
    *,
    requester_user_id: int,
    target_user_id: int,
    person_key: str,
    pub_type: str = PUB_TYPE,
) -> dict[str, Any]:
    """Đọc ấn phẩm với khóa cô lập Owner-Only nghiêm ngặt."""
    if int(requester_user_id) != int(target_user_id):
        raise PermissionError("Owner-Only: user không được phép đọc ngăn dữ liệu của user khác.")
    safe_pk = sanitize_person_key(person_key)
    safe_pt = sanitize_person_key(pub_type)
    con = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        row = con.execute(
            "SELECT user_id, file_dir, notes FROM user_publications "
            "WHERE user_id=? AND person_key=? AND pub_type=? AND status='active'",
            (int(target_user_id), safe_pk, safe_pt),
        ).fetchone()
    finally:
        con.close()
    if not row or int(row[0]) != int(requester_user_id):
        raise PermissionError("Owner-Only: không tìm thấy ấn phẩm thuộc sở hữu tài khoản này.")
    expected_rel = f"u{int(requester_user_id)}/{safe_pk}/{safe_pt}"
    norm_dir = str(row[1]).replace("\\", "/").rstrip("/")
    if not (norm_dir == expected_rel or norm_dir.endswith(f"/{expected_rel}")):
        raise PermissionError("Owner-Only: đường dẫn ấn phẩm không khớp namespace sở hữu.")
    data_path = (pub_root.resolve() / f"u{int(requester_user_id)}" / safe_pk / safe_pt / "data.json").resolve()
    if not data_path.is_relative_to(pub_root.resolve()) or not data_path.exists():
        raise FileNotFoundError("Không tìm thấy tệp data.json của ấn phẩm.")
    return json.loads(data_path.read_text(encoding="utf-8"))


def verify_owner_isolation(
    db_path: Path,
    pub_root: Path,
    saved: list[dict[str, Any]],
) -> dict[str, Any]:
    """Kiểm chéo mọi cặp (user_a, user_b): đọc đúng chủ thì đạt, đọc chéo phải ném `PermissionError`."""
    all_uids = sorted({int(x["user_id"]) for x in saved})
    owner_ok = 0
    cross_blocked = 0
    for item in saved:
        uid = int(item["user_id"])
        pk = item["person_key"]
        read_owner_publication(db_path, pub_root, requester_user_id=uid, target_user_id=uid, person_key=pk)
        owner_ok += 1
        for other_uid in all_uids:
            if other_uid == uid:
                continue
            try:
                read_owner_publication(db_path, pub_root, requester_user_id=other_uid, target_user_id=uid, person_key=pk)
                raise AssertionError(f"RÒ RỈ CÔ LẬP: u{other_uid} đọc được của u{uid}/{pk}!")
            except PermissionError:
                cross_blocked += 1
    return {"passed": True, "owner_reads_ok": owner_ok, "cross_user_denied": cross_blocked}


def run_pipeline(
    *,
    db_path: Path,
    pub_root: Path,
    backup_dir: Path,
    report_path: Optional[Path] = None,
    backup_first: bool = False,
    save_publications: bool = False,
    strict_gate: bool = False,
    as_of: Optional[str] = None,
    zi_convention: str = "auto",
    record_transform: Optional[Callable[[list[dict[str, Any]]], list[dict[str, Any]]]] = None,
    layer4_judge_fn: Optional[Callable[[dict[str, Any]], Mapping[str, Any]]] = None,
) -> dict[str, Any]:
    if save_publications and not backup_first:
        raise RuntimeError("CẤM ghi DB khi chưa bật `--backup-first` (yêu cầu sao lưu nguyên tử trước khi ghi).")

    backup_path: Optional[Path] = None
    if backup_first:
        backup_path = atomic_sqlite_backup(db_path, backup_dir)

    profiles, suspended_skipped = _load_active_profiles(db_path)
    records = [
        _compute_profile_bundle(p, case_id=f"case_{i + 1:03d}", as_of=as_of, zi_convention=zi_convention)
        for i, p in enumerate(profiles)
    ]
    if record_transform is not None:
        records = record_transform(records)

    critique_report = phan_bien_4_lop(records, layer4_judge_fn=layer4_judge_fn)
    crit_by_id = {c["case_id"]: c for c in critique_report["records"]}
    plain_check = _audit_plain_tier_records(records)
    plain_bad_ids = set(plain_check["bad_case_ids"])

    saved: list[dict[str, Any]] = []
    skipped_failed: list[str] = []
    if save_publications:
        con = sqlite3.connect(str(db_path))
        try:
            for rec in records:
                crit = crit_by_id[rec["case_id"]]
                if strict_gate and (crit["verdict"] != "PASS" or rec["case_id"] in plain_bad_ids):
                    skipped_failed.append(rec["case_id"])
                    continue
                saved.append(
                    _save_user_publication_and_casting(
                        con,
                        pub_root=pub_root,
                        base_dir_rel_root=REPO_ROOT,
                        record=rec,
                        critique=crit,
                    )
                )
            con.commit()
        finally:
            con.close()

    isolation = verify_owner_isolation(db_path, pub_root, saved) if saved else {"passed": True, "owner_reads_ok": 0, "cross_user_denied": 0}

    summary = {
        "schema_version": "precompute_critique_report_v1",
        "zero_pii": True,
        "algo_version": ALGO_VERSION,
        "backup_created": bool(backup_path),
        "active_profiles_scanned": len(records),
        "suspended_persons_skipped": suspended_skipped,
        "saved_count": len(saved),
        "skipped_failed_case_ids": skipped_failed,
        "isolation_check": isolation,
        "plain_tier_check": plain_check,
        "critique": critique_report,
    }
    if report_path is not None:
        _atomic_write_text(report_path, json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Chạy trước 100% lá số user đăng ký + phản biện 4 lớp (Zero-PII)")
    parser.add_argument("--db-path", type=Path, default=REPO_ROOT / "data/yi_users/users.sqlite3")
    parser.add_argument("--pub-root", type=Path, default=REPO_ROOT / "data/user_publications")
    parser.add_argument("--backup-dir", type=Path, default=REPO_ROOT / "data/yi_users/backups")
    parser.add_argument("--report-path", type=Path, default=REPO_ROOT / "data/yi_users/critique_report_anon.json")
    parser.add_argument("--backup-first", action="store_true")
    parser.add_argument("--save-publications", action="store_true")
    parser.add_argument("--strict-gate", action="store_true")
    parser.add_argument("--as-of", type=str, default=None)
    parser.add_argument("--zi-convention", type=str, default="auto", choices=("auto", "early", "late"))
    args = parser.parse_args()

    summary = run_pipeline(
        db_path=args.db_path,
        pub_root=args.pub_root,
        backup_dir=args.backup_dir,
        report_path=args.report_path,
        backup_first=args.backup_first,
        save_publications=args.save_publications,
        strict_gate=args.strict_gate,
        as_of=args.as_of,
        zi_convention=args.zi_convention,
    )
    print(json.dumps({
        "zero_pii": summary["zero_pii"],
        "algo_version": summary["algo_version"],
        "backup_created": summary["backup_created"],
        "active_profiles_scanned": summary["active_profiles_scanned"],
        "suspended_persons_skipped": summary["suspended_persons_skipped"],
        "saved_count": summary["saved_count"],
        "passed_count": summary["critique"]["passed_count"],
        "failed_count": summary["critique"]["failed_count"],
        "all_passed": summary["critique"]["all_passed"],
        "isolation_passed": summary["isolation_check"]["passed"],
        "all_plain_clean": summary["plain_tier_check"]["all_plain_clean"],
        "plain_ready_count": summary["plain_tier_check"]["plain_ready_count"],
        "imagery_ready_count": summary["plain_tier_check"]["imagery_ready_count"],
        "depth_ready_count": summary["plain_tier_check"]["depth_ready_count"],
        "plain_leak_count": summary["plain_tier_check"]["leak_count"],
        "max_jaccard": summary["critique"]["layer_summary"]["layer_3_barnum"]["max_jaccard"],
    }, ensure_ascii=False, indent=2))
    if args.strict_gate and (
        not summary["critique"]["all_passed"]
        or not summary["isolation_check"]["passed"]
        or not summary["plain_tier_check"]["all_plain_clean"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
