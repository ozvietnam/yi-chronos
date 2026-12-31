# -*- coding: utf-8 -*-
"""API tests cho Đợt 263: DuongTrachRequest.survey_year lấy năm VN động."""
from __future__ import annotations

from datetime import datetime as _RealDatetime
from unittest.mock import patch

from api import phong_thuy_routes


def test_duong_trach_request_survey_year_dynamic_2027() -> None:
    class _FakeDatetime2027(_RealDatetime):
        @classmethod
        def now(cls, tz=None):
            return _RealDatetime(2027, 2, 6, 3, 0, tzinfo=tz)

    with patch.object(phong_thuy_routes, "datetime", _FakeDatetime2027):
        req_default = phong_thuy_routes.DuongTrachRequest(facing_deg=180.0)
        assert req_default.survey_year == 2027

        req_explicit = phong_thuy_routes.DuongTrachRequest(facing_deg=180.0, survey_year=2026)
        assert req_explicit.survey_year == 2026
