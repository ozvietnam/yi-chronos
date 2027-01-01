# -*- coding: utf-8 -*-
"""Kiểm thử lõi 4 kênh Viện Nhân Tướng Thực Chứng (`engine/nhan_tuong/*`)."""
from __future__ import annotations

import io
import math

import numpy as np
import pytest
from PIL import Image

from engine.nhan_tuong import (
    DemeanorInput,
    FaceInput,
    FingerprintInput,
    NhanTuongRequest,
    PalmInput,
    PrivacyValidationError,
    T0ProfileRef,
    phan_tich_nhan_tuong,
)
from engine.nhan_tuong.fingerprint_channel import classify_fingerprint_image_ram
from engine.nhan_tuong.privacy import MAX_IMAGE_BYTES, ephemeral_image_buffer, zeroize_buffer


def _encode_png(arr: np.ndarray) -> bytes:
    img = Image.fromarray(arr.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _synthetic_face_png(*, bright: int = 165, border_bright: int = 165) -> bytes:
    arr = np.full((240, 200, 3), border_bright, dtype=np.uint8)
    # Tông da trung tính ấm ở vùng giữa
    arr[25:215, 35:165] = [bright, int(bright * 0.82), int(bright * 0.72)]
    # Mày / mắt / miệng đối xứng nhẹ
    arr[75:82, 55:88] = [55, 45, 40]
    arr[75:82, 112:145] = [55, 45, 40]
    arr[96:104, 62:82] = [30, 30, 30]
    arr[96:104, 118:138] = [30, 30, 30]
    arr[165:173, 78:122] = [145, 85, 78]
    return _encode_png(arr)


def _synthetic_palm_png() -> bytes:
    arr = np.full((240, 200, 3), [212, 178, 152], dtype=np.uint8)
    # Vẽ 3 đường nếp tối (Tâm / Trí / Sinh đạo)
    for x in range(45, 155):
        y_heart = int(95 - 0.12 * (x - 45))
        y_head = int(125 + 0.10 * (x - 45))
        arr[y_heart - 2 : y_heart + 2, x] = [110, 82, 66]
        arr[y_head - 2 : y_head + 2, x] = [105, 78, 62]
    for t in range(90):
        y = 110 + t
        x = int(52 + 30 * math.sin(t / 58.0))
        arr[y, x - 2 : x + 2] = [108, 80, 64]
    return _encode_png(arr)


def _synthetic_fingerprint_png(kind: str) -> bytes:
    size = 220
    yy, xx = np.mgrid[0:size, 0:size]
    cy, cx = size / 2.0, size / 2.0
    if kind == "whorl":
        r = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        wave = np.sin(r * 0.65)
    elif kind == "arch":
        bend = 22.0 * np.exp(-((xx - cx) ** 2) / (2.0 * 48.0**2))
        wave = np.sin((yy + bend) * 0.60)
    elif kind == "loop":
        # Đường parabol chữ U hướng xuống (1 core + 1 delta xấp xỉ)
        dist = np.abs(xx - cx) + 0.6 * np.maximum(0.0, cy - yy)
        r = np.sqrt((xx - cx) ** 2 + (yy - (cy + 18)) ** 2)
        blend = np.where(yy <= cy + 18, r, dist)
        wave = np.sin(blend * 0.62)
    else:  # flat / noisy
        rng = np.random.default_rng(7)
        arr = rng.integers(120, 128, size=(size, size, 3), dtype=np.uint8)
        return _encode_png(arr)
    gray = np.clip(128 + 100 * wave, 0, 255).astype(np.uint8)
    arr = np.stack([gray, gray, gray], axis=-1)
    return _encode_png(arr)


def test_zeroize_va_ephemeral_buffer_xoa_sach_du_co_loi():
    buf = bytearray(b"secret-image-bytes")
    assert zeroize_buffer(buf) == 18
    assert all(b == 0 for b in buf)

    raw = _synthetic_face_png()
    with ephemeral_image_buffer(raw) as (img, rc):
        assert img.size[0] >= 32
        assert rc["mime_detected"] == "image/png"
        assert rc["storage_persisted"] is False
        assert rc["biometric_vector_persisted"] is False
    assert rc["bytes_zeroized"] is True

    # Ngoại lệ bên trong vẫn phải hủy byte
    captured = {}
    with pytest.raises(RuntimeError, match="boom"):
        with ephemeral_image_buffer(raw) as (_img, rc2):
            captured["rc"] = rc2
            raise RuntimeError("boom")
    assert captured["rc"]["bytes_zeroized"] is True


@pytest.mark.parametrize(
    "bad_bytes",
    [b"", b"not-an-image-at-all", b"\x89PNG\r\n\x1a\nbroken", b"x" * (MAX_IMAGE_BYTES + 1)],
    ids=["empty", "garbage", "broken_png", "oversized_5mb"],
)
def test_privacy_tu_choi_tep_hong_hoac_qua_lon(bad_bytes):
    with pytest.raises(PrivacyValidationError):
        with ephemeral_image_buffer(bad_bytes):
            pass


def test_privacy_chan_bom_giai_nen_truoc_khi_goi_load(monkeypatch):
    # PNG 4500x4500 (20.25 MP > 16 MP trần an toàn, nén rất nhỏ)
    bomb_img = Image.new("RGB", (4500, 4500), (128, 128, 128))
    buf = io.BytesIO()
    bomb_img.save(buf, format="PNG")
    bomb_bytes = buf.getvalue()
    bomb_img.close()
    assert len(bomb_bytes) < 500_000

    load_called = False
    orig_load = Image.Image.load

    def _spy_load(self):
        nonlocal load_called
        load_called = True
        return orig_load(self)

    monkeypatch.setattr(Image.Image, "load", _spy_load)
    with pytest.raises(PrivacyValidationError, match="16 MP|vượt ngưỡng"):
        with ephemeral_image_buffer(bomb_bytes):
            pass
    assert load_called is False, "Không được gọi load() trước khi kiểm w * h!"


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"face": {"landmarks": [[0.1, 0.2]] * 5}},
        {"face": {"image_base64": "abc"}},
        {"face": {"note": "data:image/png;base64,iVBORw0KGgo="}},
        {"face": {"pts": [1] * 45}},
    ],
    ids=["landmarks_key", "image_base64_key", "data_uri", "large_coord_array"],
)
def test_privacy_chan_vector_sinh_trac_va_base64_trong_json(bad_payload):
    from engine.nhan_tuong.privacy import audit_ephemeral_biometric_payload

    with pytest.raises(PrivacyValidationError):
        audit_ephemeral_biometric_payload(bad_payload)


def test_face_selfie_distortion_va_backlight_warning():
    req = NhanTuongRequest(
        face=FaceInput(
            mode="client_geometry",
            camera_distance_cm=30,
            thuong_dinh_ratio=0.33,
            trung_dinh_ratio=0.34,
            ha_dinh_ratio=0.33,
            facs_aus=["AU4", "AU12", "INVALID_AU"],
        )
    )
    rep = phan_tich_nhan_tuong(req, face_image_bytes=_synthetic_face_png(bright=90, border_bright=220))
    face = rep.channels["face"]
    assert face["selfie_distortion_warning"]["detected"] is True
    assert face["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"] == 30.0
    assert "KHÔNG dùng tỷ lệ Tam Đình" in face["tam_dinh"]["balance_note_vi"] or "Tạm không diễn giải" in face["tam_dinh"]["balance_note_vi"]
    assert face["anh_sang_kem"] is True  # ngược sáng (border 220 vs roi 90)
    assert len(face["facs_observation"]["action_units"]) == 2
    assert rep.zero_storage_receipt.bytes_zeroized is True
    assert rep.zero_storage_receipt.storage_persisted is False

    # Không nhập tay tỷ lệ Tam Đình nhưng chụp selfie 30 cm vẫn phải khóa proxy
    rep_proxy = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(camera_distance_cm=30)),
        face_image_bytes=_synthetic_face_png(),
    )
    assert rep_proxy.channels["face"]["tam_dinh"]["source"] == "image_ram_proxy_blocked_selfie"


def test_palm_2d4d_va_anh_nep_gap():
    req = NhanTuongRequest(
        palm=PalmInput(
            mode="image_ram",
            hand_side="left",
            hand_type="philosophic",
            digit_2d_length=70.0,
            digit_4d_length=72.0,
            self_measured_2d4d=True,
            tam_dao="dai_ro",
            sinh_dao="ngan",
            lo_au_chi_tay=True,
        )
    )
    rep = phan_tich_nhan_tuong(req, palm_image_bytes=_synthetic_palm_png())
    palm = rep.channels["palm"]
    assert palm["ratio_2d4d"]["available"] is True
    assert abs(palm["ratio_2d4d"]["ratio"] - 0.972) < 0.01
    assert any("46%" in w for w in palm["ratio_2d4d"]["warnings"])
    assert any("tay phải" in w for w in palm["ratio_2d4d"]["warnings"])
    assert palm["image_metrics"]["quality"] == "dat_tham_chieu_thap"
    assert any(c["card_id"] == "card-nt-cheiro-chi-tay-01" and c["is_reversed"] for c in rep.strata12_cards_matched)


def test_fingerprint_poincare_va_bang_chon_galton():
    whorl_img = Image.open(io.BytesIO(_synthetic_fingerprint_png("whorl"))).convert("RGB")
    loop_img = Image.open(io.BytesIO(_synthetic_fingerprint_png("loop"))).convert("RGB")
    arch_img = Image.open(io.BytesIO(_synthetic_fingerprint_png("arch"))).convert("RGB")
    flat_img = Image.open(io.BytesIO(_synthetic_fingerprint_png("flat"))).convert("RGB")

    r_whorl = classify_fingerprint_image_ram(whorl_img)
    r_loop = classify_fingerprint_image_ram(loop_img)
    r_arch = classify_fingerprint_image_ram(arch_img)
    r_flat = classify_fingerprint_image_ram(flat_img)

    assert r_whorl["pattern"] == "whorl", r_whorl
    assert r_whorl["whorl_cores"] <= 2, r_whorl
    assert r_loop["pattern"] in ("loop", "whorl"), r_loop  # synthetic U-turn has >=1 singularity
    assert r_arch["pattern"] == "arch", r_arch
    assert r_flat["pattern"] == "chua_du_chat_luong", r_flat

    # Kiểm bảng chọn 10 ngón SVG + đòi suy diễn vận mệnh
    req = NhanTuongRequest(
        fingerprint=FingerprintInput(
            mode="svg",
            fingers={"R1": "whorl", "R2": "whorl", "L1": "loop", "L2": "loop", "L3": "arch"},
            doi_suy_dien_van_menh=True,
        )
    )
    rep = phan_tich_nhan_tuong(req)
    fp = rep.channels["fingerprint"]
    assert fp["total_classified"] == 5
    assert fp["distribution_pct"] == {"arch": 20.0, "loop": 40.0, "whorl": 40.0}
    assert any(c["card_id"] == "card-nt-galton-alw-01" and c["is_reversed"] for c in rep.strata12_cards_matched)


def test_hop_nhat_4_kenh_va_doi_chieu_t0_adr0042():
    req = NhanTuongRequest(
        face=FaceInput(camera_distance_cm=150, thuong_dinh_ratio=0.33, trung_dinh_ratio=0.34, ha_dinh_ratio=0.33),
        palm=PalmInput(hand_type="square", tam_dao="dai_ro"),
        fingerprint=FingerprintInput(fingers={"R1": "loop", "L1": "whorl"}),
        demeanor=DemeanorInput(
            thanh_am="trong_vang",
            tinh_thai="chu_toan_vung",
            than_mat="dinh_tinh_sang",
            tu_the="ngay_ngan_tu_nhien",
            gio_ngu_dem_qua=7.5,
            co_ky_luat_chu_mat=True,
            hanh_vi_nhat_quan=True,
        ),
        t0_profile=T0ProfileRef(
            source_school="both",
            nhat_chu_hanh="mộc",
            vuong_nhuoc="vượng",
            menh_chinh_tinh=["Thiên Cơ", "Thái Âm"],
            self_party_pct=84.5,
        ),
    )
    rep = phan_tich_nhan_tuong(
        req,
        face_image_bytes=_synthetic_face_png(),
        palm_image_bytes=_synthetic_palm_png(),
        fingerprint_image_bytes=_synthetic_fingerprint_png("whorl"),
    )
    assert rep.hierarchy_order == "Hình < Khí < Thần < Tâm"
    assert rep.channels["demeanor"]["derived_flags"]["than_khi_on_dinh"] is True
    assert rep.cross_ref_t0_tnow["provided"] is True
    assert "phe mình 84.5%" in rep.cross_ref_t0_tnow["adr0042_guard"]
    assert "không tự ý đổi dụng thần" in rep.cross_ref_t0_tnow["adr0042_guard"]
    assert "ADR-0042" not in rep.cross_ref_t0_tnow["adr0042_guard"]
    assert "t_now" not in rep.cross_ref_t0_tnow["adr0042_guard"]
    assert "t_0" not in rep.cross_ref_t0_tnow["principle_vi"]
    assert "Iron Rule" not in rep.cross_ref_t0_tnow["principle_vi"]
    for el in rep.ethics_and_limits:
        for bad in ("Iron Rule", "Zero-Storage", "t_now", "PII", "RAM"):
            assert bad not in el, f"Rò từ kỹ thuật '{bad}' trong ethics: {el}"
    for card in rep.strata12_cards_matched:
        assert card.get("title_vi") and not card["title_vi"].startswith("card-")
        assert "t_now" not in str(card.get("active_statement_vi") or "")
        assert "Iron Rule" not in str(card.get("active_statement_vi") or "")
        assert "PII" not in str(card.get("active_statement_vi") or "")
    assert rep.zero_storage_receipt.bytes_received > 0
    assert rep.zero_storage_receipt.bytes_zeroized is True
    assert rep.zero_storage_receipt.storage_persisted is False
    assert set(rep.zero_storage_receipt.channels_processed_in_ram) == {"face", "palm", "fingerprint"}
    # Kiểm chứng tầng tổng hợp chân dung 4 tầng thương mại
    synth = rep.portrait_synthesis
    assert synth["headline_vi"]
    assert [l["layer"] for l in synth["four_layers"]] == ["Tâm", "Thần", "Khí", "Hình"]
    assert 1 <= len(synth["featured_classics"]) <= 4
    for fc in synth["featured_classics"]:
        assert not fc["title_vi"].startswith("card-")
        assert "Iron Rule" not in fc["insight_vi"]
    assert len(synth["seven_day_plan"]) == 3


def test_adapters_thuc_thi_dung_hop_dong_va_khong_de_rong():
    from engine.nhan_tuong.adapters import get_default_adapters

    adapters = get_default_adapters()
    assert set(adapters.keys()) == {"face", "palm", "fingerprint"}
    face_img = Image.open(io.BytesIO(_synthetic_face_png())).convert("RGB")
    palm_img = Image.open(io.BytesIO(_synthetic_palm_png())).convert("RGB")
    fp_img = Image.open(io.BytesIO(_synthetic_fingerprint_png("whorl"))).convert("RGB")
    f_out = adapters["face"].extract(face_img)
    p_out = adapters["palm"].extract(palm_img)
    fp_out = adapters["fingerprint"].extract(fp_img)
    assert f_out["skin_roi_box"] is not None
    assert p_out["crease_summary_vi"]
    assert fp_out["pattern"] == "whorl"


def test_face_skin_roi_tu_dinh_vi_va_viet_hoa_facs():
    rep = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=150)),
        face_image_bytes=_synthetic_face_png(),
    )
    face = rep.channels["face"]
    assert face["tam_dinh"]["source"] == "image_ram_skin_roi"
    assert face["tam_dinh"]["balance_note_vi"]
    assert face["image_metrics"]["skin_roi_box"]["height_ratio"] > 0.5
    # Không để chữ Hán không dịch trong ghi chú FACS người dùng
    assert "喜怒不形于色" not in face["facs_observation"]["note_vi"]
    assert "Vui giận không lộ ra sắc mặt" in face["facs_observation"]["note_vi"]
    # Lòng bàn tay khi gửi ảnh phải có tóm tắt tiếng Việt dễ hiểu
    rep_palm = phan_tich_nhan_tuong(
        NhanTuongRequest(palm=PalmInput(mode="image_ram")),
        palm_image_bytes=_synthetic_palm_png(),
    )
    assert rep_palm.channels["palm"]["image_metrics"]["crease_summary_vi"]


def test_ma_tran_anh_sang_va_xoa_sach_ram_cho_nhan_tuong():
    # 1. Ảnh quá tối
    rep_dark = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=150)),
        face_image_bytes=_synthetic_face_png(bright=32, border_bright=32),
    )
    assert rep_dark.channels["face"]["image_metrics"]["lighting_quality_ok"] is False
    assert any("quá tối" in msg for msg in rep_dark.channels["face"]["image_metrics"]["lighting_issues"])
    assert rep_dark.zero_storage_receipt.bytes_zeroized is True

    # 2. Ảnh cháy sáng (luminance Y > 225)
    arr_over = np.full((240, 200, 3), [250, 246, 240], dtype=np.uint8)
    arr_over[75:82, 55:88] = [180, 175, 170]
    arr_over[75:82, 112:145] = [180, 175, 170]
    rep_over = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=150)),
        face_image_bytes=_encode_png(arr_over),
    )
    assert rep_over.channels["face"]["image_metrics"]["lighting_quality_ok"] is False
    assert any("cháy sáng" in msg for msg in rep_over.channels["face"]["image_metrics"]["lighting_issues"])
    assert rep_over.zero_storage_receipt.bytes_zeroized is True

    # 3. Ảnh ngược sáng mạnh (nền sáng hơn mặt đáng kể)
    rep_back = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=150)),
        face_image_bytes=_synthetic_face_png(bright=110, border_bright=245),
    )
    assert any("Ngược sáng" in msg for msg in rep_back.channels["face"]["image_metrics"]["lighting_issues"])
    assert rep_back.zero_storage_receipt.bytes_zeroized is True

    # 4. Ảnh chiếu đèn lệch trái–phải
    arr_asym = np.full((240, 200, 3), 150, dtype=np.uint8)
    arr_asym[25:215, 35:100] = [225, 190, 165]
    arr_asym[25:215, 100:165] = [125, 100, 88]
    rep_asym = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=150)),
        face_image_bytes=_encode_png(arr_asym),
    )
    assert any("chênh lệch mạnh" in msg for msg in rep_asym.channels["face"]["image_metrics"]["lighting_issues"])
    assert rep_asym.zero_storage_receipt.bytes_zeroized is True

    # 5. Ảnh selfie 30 cm bị khóa tỷ lệ tĩnh (Ward et al. 2018) nhưng vẫn xóa sạch RAM
    rep_selfie = phan_tich_nhan_tuong(
        NhanTuongRequest(face=FaceInput(mode="image_ram", camera_distance_cm=30)),
        face_image_bytes=_synthetic_face_png(),
    )
    assert rep_selfie.channels["face"]["selfie_distortion_warning"]["detected"] is True
    assert rep_selfie.channels["face"]["tam_dinh"]["source"] == "image_ram_proxy_blocked_selfie"
    assert rep_selfie.zero_storage_receipt.bytes_zeroized is True
    assert rep_selfie.zero_storage_receipt.storage_persisted is False


def test_convergence_summary_distinguishes_profiles_below_barnum_threshold():
    import itertools
    import re
    from engine.nhan_tuong.cross_ref import evaluate_strata12_cards, summarize_profile_for_convergence
    from typing import get_type_hints

    assert "profile" in get_type_hints(summarize_profile_for_convergence)

    profiles = [
        {"self_reported_state": "on_dinh", "gaze_steadiness": "vung", "posture": "ngay_ngan", "voice_rhythm": "deu_am"},
        {"self_reported_state": "thieu_ngu", "capture_distance_cm": 30, "lighting_quality": "nguoc_sang", "gaze_steadiness": "phan_tan"},
        {"hand_type": "philosophic", "palm_concern": "chi_tay_ngan", "self_reported_state": "cang_thang", "lighting_quality": "thieu_sang"},
    ]
    summaries = [summarize_profile_for_convergence(p, evaluate_strata12_cards(p)) for p in profiles]
    assert len(set(summaries)) == 3
    for s in summaries:
        assert "t_now" not in s and "ADR-" not in s and "card-nt-" not in s
    for a, b in itertools.combinations(summaries, 2):
        ta = set(re.findall(r"\w+", a.lower()))
        tb = set(re.findall(r"\w+", b.lower()))
        jaccard = len(ta & tb) / len(ta | tb)
        assert jaccard < 0.45, f"Jaccard={jaccard:.3f} quá cao: {a!r} vs {b!r}"


def test_portrait_synthesis_includes_active_tiet_khi_khi_sac():
    rep = phan_tich_nhan_tuong(NhanTuongRequest())
    tk = rep.portrait_synthesis.get("active_tiet_khi_khi_sac")
    assert isinstance(tk, dict)
    assert tk.get("term_vi") and tk.get("season") and tk.get("dominant_element")
    summary = str(tk.get("summary_vi") or "")
    assert tk["term_vi"] in summary
    for bad in ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "card-nt-"):
        assert bad not in summary


def test_phan_tich_nhan_tuong_no_raw_jargon_in_customer_text():
    rep = phan_tich_nhan_tuong(NhanTuongRequest())
    for card in rep.strata12_cards_matched:
        stmt = str(card.get("active_statement_vi") or "")
        assert "(FACS trung tính)" not in stmt
        for bad in (
            "t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "card-nt-",
            "*", "Wikimedia", "N=5.000", "bất túc dụng bổ", "vận hạn",
            "FACS", "Cheirognomy", "Cheiromancy", "Arch ", "Loop ", "Whorl ",
            "vector", "Đông Y vận khí", "Băng Giám ch.",
        ):
            assert bad not in stmt, f"Lọt {bad!r} trong thẻ {card.get('card_id')}: {stmt}"
    face_note = rep.channels["face"]["facs_observation"]["note_vi"]
    assert "hệ thống mã hóa biểu cảm cơ mặt" in face_note
    fp_note = rep.channels["fingerprint"]["empirical_disclaimer_vi"]
    assert "A/L/W" not in fp_note
    assert "Núi / Móc / Xoáy" in fp_note
    assert "Không tìm thấy dấu hiệu tính khí" in fp_note

    import json
    from pathlib import Path
    pack = json.loads((Path(__file__).resolve().parents[1] / "engine/yi_wiki/packs/pack_nhan_tuong_hoc.json").read_text(encoding="utf-8"))
    for card in pack.get("rule_cards", []):
        for sc in card.get("demo_scenarios", []):
            assert "A/L/W" not in str(sc.get("label_vi") or "")


def test_summarize_profile_for_convergence_handles_all_signals():
    from engine.nhan_tuong.cross_ref import summarize_profile_for_convergence

    out = summarize_profile_for_convergence(
        {
            "capture_distance_cm": 25,
            "voice_rhythm": "hut_hoi",
            "hand_type": "square",
            "doi_suy_dien_van_menh": True,
        },
        [{"card_id": "c1"}],
    )
    assert "~25 cm" in out
    assert "4–4–6" in out
    assert "vuông vức" in out
    assert "Núi / Móc / Xoáy" in out
    for bad in ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "A/L/W"):
        assert bad not in out

    for invalid_dist in (0, -5, float("nan"), float("inf")):
        safe = summarize_profile_for_convergence({"capture_distance_cm": invalid_dist}, [])
        assert "khoảng cách chụp gần" not in safe





