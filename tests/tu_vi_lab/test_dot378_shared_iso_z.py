"""Đợt 378 — Gom một hằng `ISO_Z_RE` + `norm_iso_z()` (`re.ASCII`, `.match()`) dùng chung 4 tệp."""
from __future__ import annotations

import pytest

from api.tu_vi_routes import _validate_iso_datetime
from core import doi_gio
from core.true_solar_time import _norm_iso_z, adjust_datetime
from engine.tu_vi.from_birth import normalize_aware_birth_local


def test_shared_iso_z_re_ascii_and_parity() -> None:
    assert doi_gio.ISO_Z_RE.flags & 256  # re.ASCII
    arabic = "\u0661\u0669\u0667\u0660-\u0660\u0666-\u0661\u0665T\u0660\u0660:\u0663\u0660:\u0660\u0660z"
    assert doi_gio.ISO_Z_RE.match(arabic) is None
    assert doi_gio.norm_iso_z(arabic) == arabic
    assert doi_gio._doc(arabic) is None
    assert _norm_iso_z(arabic) == arabic

    sample = "1990-08-14T03:50:00,123456z"
    expected = "1990-08-14T03:50:00,123456+00:00"
    assert doi_gio.norm_iso_z(sample) == expected
    assert _norm_iso_z(sample) == expected
    assert adjust_datetime(sample, 106.7, std_meridian=0.0) == "1990-08-14T10:53:00+00:00"
    assert normalize_aware_birth_local(sample, "Asia/Ho_Chi_Minh") == "1990-08-14T10:50:00"
    assert _validate_iso_datetime(sample).hour == 3


@pytest.mark.parametrize("bad", ["1990-08-14T03:50:00zz", "1990-08-14T03:50:00 z", "1990-08-14z", "1990-08-14T03:50:00+00:00z"])
def test_shared_norm_iso_z_rejects_malformed(bad: str) -> None:
    assert doi_gio.norm_iso_z(bad) == bad
    assert _norm_iso_z(bad) == bad
    assert doi_gio._doc(bad) is None
