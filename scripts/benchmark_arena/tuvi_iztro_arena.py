#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đấu trường đối sánh tự động Tử Vi `yi-chronos` ↔ `iztro@2.7.1` & quy ước Nam/Bắc phái VN.

- Chạy hoàn toàn ngoại tuyến (deterministic) trên ảnh chụp đo thật từ `iztro@2.7.1`
  ngày `2026-12-29` (`IZTRO_SNAPSHOT`, 0 bịa số). Có thể truyền `--live-iztro-dir`
  khi cần tái kiểm trực tiếp qua Node.js.
- Bảo mật Zero-PII: chỉ dùng nhãn kiểm thử ẩn danh (`case_early_zi_mang_chung_1988`, ...).
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.hoa_linh_phai import cac_loi
from engine.tu_vi.mieu_vuong_ham import (
    _CHI_MA,
    _TRUNG_CHAU_CANDIDATES,
    _bang_tan_bien,
    _bang_theo_hinh,
    _doc_bang_theo_sao,
)
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa

IZTRO_VERSION = "2.7.1"
BRIGHT_SET = {"miếu", "vượng", "đắc", "lợi"}
DARK_SET = {"hãm", "bất", "bất đắc", "lạc", "nhàn"}
LEVEL_ALIASES = {"bất đắc": "bất"}

IZTRO_CALENDAR_SPLITS = {
    "pre_tet_lap_xuan_1988": {
        "date": "1988-02-08",
        "hour": 8,
        "minute": 0,
        "gender": "nam",
        "iztro_normal": {"cuc": "Thổ Ngũ Cục", "menh": "Dậu", "than": "Tỵ", "year_stem": "Đinh", "year_branch": "Mão"},
        "iztro_exact": {"cuc": "Mộc Tam Cục", "menh": "Dậu", "than": "Tỵ", "year_stem": "Mậu", "year_branch": "Thìn"},
    },
    "leap_second_half_2023": {
        "date": "2023-04-10",
        "hour": 6,
        "minute": 0,
        "gender": "nữ",
        "iztro_fix_leap_true": {"cuc": "Kim Tứ Cục", "menh": "Sửu"},
        "iztro_fix_leap_false": {"cuc": "Kim Tứ Cục", "menh": "Tý"},
    },
}

IZTRO_SNAPSHOT: dict[str, Any] = {'version': '2.7.1', 'brightness': {'Tử Vi': {'Dần': 'vượng', 'Mão': 'vượng', 'Thìn': 'đắc', 'Tỵ': 'vượng', 'Ngọ': 'miếu', 'Mùi': 'miếu', 'Thân': 'vượng', 'Dậu': 'vượng', 'Tuất': 'đắc', 'Hợi': 'vượng', 'Tý': 'bình', 'Sửu': 'miếu'}, 'Thiên Cơ': {'Dần': 'đắc', 'Mão': 'vượng', 'Thìn': 'lợi', 'Tỵ': 'bình', 'Ngọ': 'miếu', 'Mùi': 'hãm', 'Thân': 'đắc', 'Dậu': 'vượng', 'Tuất': 'lợi', 'Hợi': 'bình', 'Tý': 'miếu', 'Sửu': 'hãm'}, 'Thái Dương': {'Dần': 'vượng', 'Mão': 'miếu', 'Thìn': 'vượng', 'Tỵ': 'vượng', 'Ngọ': 'vượng', 'Mùi': 'đắc', 'Thân': 'đắc', 'Dậu': 'bình', 'Tuất': 'bất', 'Hợi': 'hãm', 'Tý': 'hãm', 'Sửu': 'bất'}, 'Vũ Khúc': {'Dần': 'đắc', 'Mão': 'lợi', 'Thìn': 'miếu', 'Tỵ': 'bình', 'Ngọ': 'vượng', 'Mùi': 'miếu', 'Thân': 'đắc', 'Dậu': 'lợi', 'Tuất': 'miếu', 'Hợi': 'bình', 'Tý': 'vượng', 'Sửu': 'miếu'}, 'Thiên Đồng': {'Dần': 'lợi', 'Mão': 'bình', 'Thìn': 'bình', 'Tỵ': 'miếu', 'Ngọ': 'hãm', 'Mùi': 'bất', 'Thân': 'vượng', 'Dậu': 'bình', 'Tuất': 'bình', 'Hợi': 'miếu', 'Tý': 'vượng', 'Sửu': 'bất'}, 'Liêm Trinh': {'Dần': 'miếu', 'Mão': 'bình', 'Thìn': 'lợi', 'Tỵ': 'hãm', 'Ngọ': 'bình', 'Mùi': 'lợi', 'Thân': 'miếu', 'Dậu': 'bình', 'Tuất': 'lợi', 'Hợi': 'hãm', 'Tý': 'bình', 'Sửu': 'lợi'}, 'Thiên Phủ': {'Dần': 'miếu', 'Mão': 'đắc', 'Thìn': 'miếu', 'Tỵ': 'đắc', 'Ngọ': 'vượng', 'Mùi': 'miếu', 'Thân': 'đắc', 'Dậu': 'vượng', 'Tuất': 'miếu', 'Hợi': 'đắc', 'Tý': 'miếu', 'Sửu': 'miếu'}, 'Thái Âm': {'Dần': 'vượng', 'Mão': 'hãm', 'Thìn': 'hãm', 'Tỵ': 'hãm', 'Ngọ': 'bất', 'Mùi': 'bất', 'Thân': 'lợi', 'Dậu': 'vượng', 'Tuất': 'vượng', 'Hợi': 'miếu', 'Tý': 'miếu', 'Sửu': 'miếu'}, 'Tham Lang': {'Dần': 'bình', 'Mão': 'lợi', 'Thìn': 'miếu', 'Tỵ': 'hãm', 'Ngọ': 'vượng', 'Mùi': 'miếu', 'Thân': 'bình', 'Dậu': 'lợi', 'Tuất': 'miếu', 'Hợi': 'hãm', 'Tý': 'vượng', 'Sửu': 'miếu'}, 'Cự Môn': {'Dần': 'miếu', 'Mão': 'miếu', 'Thìn': 'hãm', 'Tỵ': 'vượng', 'Ngọ': 'vượng', 'Mùi': 'bất', 'Thân': 'miếu', 'Dậu': 'miếu', 'Tuất': 'hãm', 'Hợi': 'vượng', 'Tý': 'vượng', 'Sửu': 'bất'}, 'Thiên Tướng': {'Dần': 'miếu', 'Mão': 'hãm', 'Thìn': 'đắc', 'Tỵ': 'đắc', 'Ngọ': 'miếu', 'Mùi': 'đắc', 'Thân': 'miếu', 'Dậu': 'hãm', 'Tuất': 'đắc', 'Hợi': 'đắc', 'Tý': 'miếu', 'Sửu': 'miếu'}, 'Thiên Lương': {'Dần': 'miếu', 'Mão': 'miếu', 'Thìn': 'miếu', 'Tỵ': 'hãm', 'Ngọ': 'miếu', 'Mùi': 'vượng', 'Thân': 'hãm', 'Dậu': 'đắc', 'Tuất': 'miếu', 'Hợi': 'hãm', 'Tý': 'miếu', 'Sửu': 'vượng'}, 'Thất Sát': {'Dần': 'miếu', 'Mão': 'vượng', 'Thìn': 'miếu', 'Tỵ': 'bình', 'Ngọ': 'vượng', 'Mùi': 'miếu', 'Thân': 'miếu', 'Dậu': 'vượng', 'Tuất': 'miếu', 'Hợi': 'bình', 'Tý': 'vượng', 'Sửu': 'miếu'}, 'Phá Quân': {'Dần': 'đắc', 'Mão': 'hãm', 'Thìn': 'vượng', 'Tỵ': 'bình', 'Ngọ': 'miếu', 'Mùi': 'vượng', 'Thân': 'đắc', 'Dậu': 'hãm', 'Tuất': 'vượng', 'Hợi': 'bình', 'Tý': 'miếu', 'Sửu': 'vượng'}}, 'mutagens': {'Giáp': {'Lộc': 'Liêm Trinh', 'Quyền': 'Phá Quân', 'Khoa': 'Vũ Khúc', 'Kỵ': 'Thái Dương'}, 'Ất': {'Lộc': 'Thiên Cơ', 'Quyền': 'Thiên Lương', 'Khoa': 'Tử Vi', 'Kỵ': 'Thái Âm'}, 'Bính': {'Lộc': 'Thiên Đồng', 'Quyền': 'Thiên Cơ', 'Khoa': 'Văn Xương', 'Kỵ': 'Liêm Trinh'}, 'Đinh': {'Lộc': 'Thái Âm', 'Quyền': 'Thiên Đồng', 'Khoa': 'Thiên Cơ', 'Kỵ': 'Cự Môn'}, 'Mậu': {'Lộc': 'Tham Lang', 'Quyền': 'Thái Âm', 'Khoa': 'Hữu Bật', 'Kỵ': 'Thiên Cơ'}, 'Kỷ': {'Lộc': 'Vũ Khúc', 'Quyền': 'Tham Lang', 'Khoa': 'Thiên Lương', 'Kỵ': 'Văn Khúc'}, 'Canh': {'Lộc': 'Thái Dương', 'Quyền': 'Vũ Khúc', 'Khoa': 'Thái Âm', 'Kỵ': 'Thiên Đồng'}, 'Tân': {'Lộc': 'Cự Môn', 'Quyền': 'Thái Dương', 'Khoa': 'Văn Khúc', 'Kỵ': 'Văn Xương'}, 'Nhâm': {'Lộc': 'Thiên Lương', 'Quyền': 'Tử Vi', 'Khoa': 'Tả Phù', 'Kỵ': 'Vũ Khúc'}, 'Quý': {'Lộc': 'Phá Quân', 'Quyền': 'Cự Môn', 'Khoa': 'Thái Âm', 'Kỵ': 'Tham Lang'}}, 'charts': {'case_early_zi_mang_chung_1988': {'input': {'date': '1988-06-05', 'hour': 23, 'minute': 30, 'timeIdx': 12, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 22 tháng 4 năm 1988', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Tỵ', 'than': 'Tỵ', 'chinh_tinh': {'Thiên Cơ': 'Dần', 'Thái Âm': 'Dần', 'Tử Vi': 'Mão', 'Tham Lang': 'Mão', 'Cự Môn': 'Thìn', 'Thiên Tướng': 'Tỵ', 'Thiên Lương': 'Ngọ', 'Liêm Trinh': 'Mùi', 'Thất Sát': 'Mùi', 'Thiên Đồng': 'Tuất', 'Vũ Khúc': 'Hợi', 'Phá Quân': 'Hợi', 'Thái Dương': 'Tý', 'Thiên Phủ': 'Sửu'}, 'tu_hoa': {'Kỵ': 'Thiên Cơ', 'Quyền': 'Thái Âm', 'Lộc': 'Tham Lang', 'Khoa': 'Hữu Bật'}, 'hoa_tinh': 'Dần', 'linh_tinh': 'Tuất'}, 'case_early_zi_mang_chung_1988_current': {'input': {'date': '1988-06-05', 'hour': 23, 'minute': 30, 'timeIdx': 12, 'gender': 'nam', 'dayDivide': 'current'}, 'lunar': 'Âm lịch ngày 21 tháng 4 năm 1988', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Tỵ', 'than': 'Tỵ', 'chinh_tinh': {'Liêm Trinh': 'Dần', 'Phá Quân': 'Thìn', 'Thiên Đồng': 'Tỵ', 'Vũ Khúc': 'Ngọ', 'Thiên Phủ': 'Ngọ', 'Thái Dương': 'Mùi', 'Thái Âm': 'Mùi', 'Tham Lang': 'Thân', 'Thiên Cơ': 'Dậu', 'Cự Môn': 'Dậu', 'Tử Vi': 'Tuất', 'Thiên Tướng': 'Tuất', 'Thiên Lương': 'Hợi', 'Thất Sát': 'Tý'}, 'tu_hoa': {'Quyền': 'Thái Âm', 'Khoa': 'Hữu Bật', 'Lộc': 'Tham Lang', 'Kỵ': 'Thiên Cơ'}, 'hoa_tinh': 'Dần', 'linh_tinh': 'Tuất'}, 'case_late_zi_1988': {'input': {'date': '1988-06-06', 'hour': 0, 'minute': 30, 'timeIdx': 0, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 22 tháng 4 năm 1988', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Tỵ', 'than': 'Tỵ', 'chinh_tinh': {'Thiên Cơ': 'Dần', 'Thái Âm': 'Dần', 'Tử Vi': 'Mão', 'Tham Lang': 'Mão', 'Cự Môn': 'Thìn', 'Thiên Tướng': 'Tỵ', 'Thiên Lương': 'Ngọ', 'Liêm Trinh': 'Mùi', 'Thất Sát': 'Mùi', 'Thiên Đồng': 'Tuất', 'Vũ Khúc': 'Hợi', 'Phá Quân': 'Hợi', 'Thái Dương': 'Tý', 'Thiên Phủ': 'Sửu'}, 'tu_hoa': {'Kỵ': 'Thiên Cơ', 'Quyền': 'Thái Âm', 'Lộc': 'Tham Lang', 'Khoa': 'Hữu Bật'}, 'hoa_tinh': 'Dần', 'linh_tinh': 'Tuất'}, 'case_giap_1984': {'input': {'date': '1984-05-10', 'hour': 8, 'minute': 0, 'timeIdx': 4, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 10 tháng 4 năm 1984', 'cuc': 'Thủy Nhị Cục', 'menh': 'Sửu', 'than': 'Dậu', 'chinh_tinh': {'Vũ Khúc': 'Dần', 'Thiên Tướng': 'Dần', 'Thái Dương': 'Mão', 'Thiên Lương': 'Mão', 'Thất Sát': 'Thìn', 'Thiên Cơ': 'Tỵ', 'Tử Vi': 'Ngọ', 'Phá Quân': 'Thân', 'Liêm Trinh': 'Tuất', 'Thiên Phủ': 'Tuất', 'Thái Âm': 'Hợi', 'Tham Lang': 'Tý', 'Thiên Đồng': 'Sửu', 'Cự Môn': 'Sửu'}, 'tu_hoa': {'Khoa': 'Vũ Khúc', 'Kỵ': 'Thái Dương', 'Quyền': 'Phá Quân', 'Lộc': 'Liêm Trinh'}, 'hoa_tinh': 'Ngọ', 'linh_tinh': 'Dần'}, 'case_at_1985': {'input': {'date': '1985-06-15', 'hour': 10, 'minute': 0, 'timeIdx': 5, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 27 tháng 4 năm 1985', 'cuc': 'Hỏa Lục Cục', 'menh': 'Tý', 'than': 'Tuất', 'chinh_tinh': {'Thiên Cơ': 'Dần', 'Thái Âm': 'Dần', 'Tử Vi': 'Mão', 'Tham Lang': 'Mão', 'Cự Môn': 'Thìn', 'Thiên Tướng': 'Tỵ', 'Thiên Lương': 'Ngọ', 'Liêm Trinh': 'Mùi', 'Thất Sát': 'Mùi', 'Thiên Đồng': 'Tuất', 'Vũ Khúc': 'Hợi', 'Phá Quân': 'Hợi', 'Thái Dương': 'Tý', 'Thiên Phủ': 'Sửu'}, 'tu_hoa': {'Lộc': 'Thiên Cơ', 'Kỵ': 'Thái Âm', 'Khoa': 'Tử Vi', 'Quyền': 'Thiên Lương'}, 'hoa_tinh': 'Thân', 'linh_tinh': 'Mão'}, 'case_binh_1986': {'input': {'date': '1986-07-20', 'hour': 14, 'minute': 0, 'timeIdx': 7, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 14 tháng 6 năm 1986', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Tý', 'than': 'Dần', 'chinh_tinh': {'Thiên Cơ': 'Dần', 'Thái Âm': 'Dần', 'Tử Vi': 'Mão', 'Tham Lang': 'Mão', 'Cự Môn': 'Thìn', 'Thiên Tướng': 'Tỵ', 'Thiên Lương': 'Ngọ', 'Liêm Trinh': 'Mùi', 'Thất Sát': 'Mùi', 'Thiên Đồng': 'Tuất', 'Vũ Khúc': 'Hợi', 'Phá Quân': 'Hợi', 'Thái Dương': 'Tý', 'Thiên Phủ': 'Sửu'}, 'tu_hoa': {'Quyền': 'Thiên Cơ', 'Khoa': 'Văn Xương', 'Kỵ': 'Liêm Trinh', 'Lộc': 'Thiên Đồng'}, 'hoa_tinh': 'Thân', 'linh_tinh': 'Tuất'}, 'case_dinh_1987': {'input': {'date': '1987-08-25', 'hour': 16, 'minute': 0, 'timeIdx': 8, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 2 tháng 7 năm 1987', 'cuc': 'Mộc Tam Cục', 'menh': 'Tý', 'than': 'Thìn', 'chinh_tinh': {'Thiên Phủ': 'Mão', 'Thái Âm': 'Thìn', 'Liêm Trinh': 'Tỵ', 'Tham Lang': 'Tỵ', 'Cự Môn': 'Ngọ', 'Thiên Tướng': 'Mùi', 'Thiên Đồng': 'Thân', 'Thiên Lương': 'Thân', 'Vũ Khúc': 'Dậu', 'Thất Sát': 'Dậu', 'Thái Dương': 'Tuất', 'Thiên Cơ': 'Tý', 'Tử Vi': 'Sửu', 'Phá Quân': 'Sửu'}, 'tu_hoa': {'Lộc': 'Thái Âm', 'Kỵ': 'Cự Môn', 'Quyền': 'Thiên Đồng', 'Khoa': 'Thiên Cơ'}, 'hoa_tinh': 'Tỵ', 'linh_tinh': 'Ngọ'}, 'case_mau_1988': {'input': {'date': '1988-06-05', 'hour': 10, 'minute': 0, 'timeIdx': 5, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 21 tháng 4 năm 1988', 'cuc': 'Kim Tứ Cục', 'menh': 'Tý', 'than': 'Tuất', 'chinh_tinh': {'Tham Lang': 'Dần', 'Thiên Cơ': 'Mão', 'Cự Môn': 'Mão', 'Tử Vi': 'Thìn', 'Thiên Tướng': 'Thìn', 'Thiên Lương': 'Tỵ', 'Thất Sát': 'Ngọ', 'Liêm Trinh': 'Thân', 'Phá Quân': 'Tuất', 'Thiên Đồng': 'Hợi', 'Vũ Khúc': 'Tý', 'Thiên Phủ': 'Tý', 'Thái Dương': 'Sửu', 'Thái Âm': 'Sửu'}, 'tu_hoa': {'Lộc': 'Tham Lang', 'Kỵ': 'Thiên Cơ', 'Khoa': 'Hữu Bật', 'Quyền': 'Thái Âm'}, 'hoa_tinh': 'Mùi', 'linh_tinh': 'Mão'}, 'case_ky_1989': {'input': {'date': '1989-09-10', 'hour': 6, 'minute': 0, 'timeIdx': 3, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 11 tháng 8 năm 1989', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Ngọ', 'than': 'Tý', 'chinh_tinh': {'Thất Sát': 'Dần', 'Thiên Đồng': 'Mão', 'Vũ Khúc': 'Thìn', 'Thái Dương': 'Tỵ', 'Phá Quân': 'Ngọ', 'Thiên Cơ': 'Mùi', 'Tử Vi': 'Thân', 'Thiên Phủ': 'Thân', 'Thái Âm': 'Dậu', 'Tham Lang': 'Tuất', 'Cự Môn': 'Hợi', 'Liêm Trinh': 'Tý', 'Thiên Tướng': 'Tý', 'Thiên Lương': 'Sửu'}, 'tu_hoa': {'Lộc': 'Vũ Khúc', 'Kỵ': 'Văn Khúc', 'Quyền': 'Tham Lang', 'Khoa': 'Thiên Lương'}, 'hoa_tinh': 'Ngọ', 'linh_tinh': 'Sửu'}, 'case_canh_1990': {'input': {'date': '1990-05-15', 'hour': 10, 'minute': 0, 'timeIdx': 5, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 21 tháng 4 năm 1990', 'cuc': 'Hỏa Lục Cục', 'menh': 'Tý', 'than': 'Tuất', 'chinh_tinh': {'Tử Vi': 'Dần', 'Thiên Phủ': 'Dần', 'Thái Âm': 'Mão', 'Tham Lang': 'Thìn', 'Cự Môn': 'Tỵ', 'Liêm Trinh': 'Ngọ', 'Thiên Tướng': 'Ngọ', 'Thiên Lương': 'Mùi', 'Thất Sát': 'Thân', 'Thiên Đồng': 'Dậu', 'Vũ Khúc': 'Tuất', 'Thái Dương': 'Hợi', 'Phá Quân': 'Tý', 'Thiên Cơ': 'Sửu'}, 'tu_hoa': {'Khoa': 'Thái Âm', 'Kỵ': 'Thiên Đồng', 'Quyền': 'Vũ Khúc', 'Lộc': 'Thái Dương'}, 'hoa_tinh': 'Ngọ', 'linh_tinh': 'Thân'}, 'case_tan_1991': {'input': {'date': '1991-10-12', 'hour': 20, 'minute': 0, 'timeIdx': 10, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 5 tháng 9 năm 1991', 'cuc': 'Thổ Ngũ Cục', 'menh': 'Tý', 'than': 'Thân', 'chinh_tinh': {'Tử Vi': 'Dần', 'Thiên Phủ': 'Dần', 'Thái Âm': 'Mão', 'Tham Lang': 'Thìn', 'Cự Môn': 'Tỵ', 'Liêm Trinh': 'Ngọ', 'Thiên Tướng': 'Ngọ', 'Thiên Lương': 'Mùi', 'Thất Sát': 'Thân', 'Thiên Đồng': 'Dậu', 'Vũ Khúc': 'Tuất', 'Thái Dương': 'Hợi', 'Phá Quân': 'Tý', 'Thiên Cơ': 'Sửu'}, 'tu_hoa': {'Khoa': 'Văn Khúc', 'Lộc': 'Cự Môn', 'Quyền': 'Thái Dương', 'Kỵ': 'Văn Xương'}, 'hoa_tinh': 'Mùi', 'linh_tinh': 'Thân'}, 'case_nham_1992': {'input': {'date': '1992-08-15', 'hour': 14, 'minute': 0, 'timeIdx': 7, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 17 tháng 7 năm 1992', 'cuc': 'Mộc Tam Cục', 'menh': 'Sửu', 'than': 'Mão', 'chinh_tinh': {'Vũ Khúc': 'Dần', 'Thiên Tướng': 'Dần', 'Thái Dương': 'Mão', 'Thiên Lương': 'Mão', 'Thất Sát': 'Thìn', 'Thiên Cơ': 'Tỵ', 'Tử Vi': 'Ngọ', 'Phá Quân': 'Thân', 'Liêm Trinh': 'Tuất', 'Thiên Phủ': 'Tuất', 'Thái Âm': 'Hợi', 'Tham Lang': 'Tý', 'Thiên Đồng': 'Sửu', 'Cự Môn': 'Sửu'}, 'tu_hoa': {'Kỵ': 'Vũ Khúc', 'Lộc': 'Thiên Lương', 'Quyền': 'Tử Vi', 'Khoa': 'Tả Phù'}, 'hoa_tinh': 'Dậu', 'linh_tinh': 'Tỵ'}, 'case_quy_1993': {'input': {'date': '1993-11-08', 'hour': 4, 'minute': 0, 'timeIdx': 2, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 25 tháng 9 năm 1993', 'cuc': 'Mộc Tam Cục', 'menh': 'Thân', 'than': 'Tý', 'chinh_tinh': {'Phá Quân': 'Dần', 'Liêm Trinh': 'Thìn', 'Thiên Phủ': 'Thìn', 'Thái Âm': 'Tỵ', 'Tham Lang': 'Ngọ', 'Thiên Đồng': 'Mùi', 'Cự Môn': 'Mùi', 'Vũ Khúc': 'Thân', 'Thiên Tướng': 'Thân', 'Thái Dương': 'Dậu', 'Thiên Lương': 'Dậu', 'Thất Sát': 'Tuất', 'Thiên Cơ': 'Hợi', 'Tử Vi': 'Tý'}, 'tu_hoa': {'Lộc': 'Phá Quân', 'Khoa': 'Thái Âm', 'Kỵ': 'Tham Lang', 'Quyền': 'Cự Môn'}, 'hoa_tinh': 'Tỵ', 'linh_tinh': 'Tý'}, 'case_pre_tet_lap_xuan_1990': {'input': {'date': '1990-02-06', 'hour': 9, 'minute': 0, 'timeIdx': 5, 'gender': 'nam', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 11 tháng 1 năm 1990', 'cuc': 'Thủy Nhị Cục', 'menh': 'Dậu', 'than': 'Mùi', 'chinh_tinh': {'Vũ Khúc': 'Dần', 'Thiên Tướng': 'Dần', 'Thái Dương': 'Mão', 'Thiên Lương': 'Mão', 'Thất Sát': 'Thìn', 'Thiên Cơ': 'Tỵ', 'Tử Vi': 'Ngọ', 'Phá Quân': 'Thân', 'Liêm Trinh': 'Tuất', 'Thiên Phủ': 'Tuất', 'Thái Âm': 'Hợi', 'Tham Lang': 'Tý', 'Thiên Đồng': 'Sửu', 'Cự Môn': 'Sửu'}, 'tu_hoa': {'Quyền': 'Vũ Khúc', 'Lộc': 'Thái Dương', 'Khoa': 'Thái Âm', 'Kỵ': 'Thiên Đồng'}, 'hoa_tinh': 'Ngọ', 'linh_tinh': 'Thân'}, 'case_leap_first_half_2023': {'input': {'date': '2023-03-26', 'hour': 6, 'minute': 0, 'timeIdx': 3, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 5 tháng nhuận 2 năm 2023', 'cuc': 'Kim Tứ Cục', 'menh': 'Tý', 'than': 'Ngọ', 'chinh_tinh': {'Phá Quân': 'Dần', 'Liêm Trinh': 'Thìn', 'Thiên Phủ': 'Thìn', 'Thái Âm': 'Tỵ', 'Tham Lang': 'Ngọ', 'Thiên Đồng': 'Mùi', 'Cự Môn': 'Mùi', 'Vũ Khúc': 'Thân', 'Thiên Tướng': 'Thân', 'Thái Dương': 'Dậu', 'Thiên Lương': 'Dậu', 'Thất Sát': 'Tuất', 'Thiên Cơ': 'Hợi', 'Tử Vi': 'Tý'}, 'tu_hoa': {'Lộc': 'Phá Quân', 'Khoa': 'Thái Âm', 'Kỵ': 'Tham Lang', 'Quyền': 'Cự Môn'}, 'hoa_tinh': 'Tý', 'linh_tinh': 'Sửu'}, 'case_leap_second_half_2023': {'input': {'date': '2023-04-10', 'hour': 6, 'minute': 0, 'timeIdx': 3, 'gender': 'nữ', 'dayDivide': 'forward'}, 'lunar': 'Âm lịch ngày 20 tháng nhuận 2 năm 2023', 'cuc': 'Kim Tứ Cục', 'menh': 'Sửu', 'than': 'Mùi', 'chinh_tinh': {'Vũ Khúc': 'Dần', 'Thiên Tướng': 'Dần', 'Thái Dương': 'Mão', 'Thiên Lương': 'Mão', 'Thất Sát': 'Thìn', 'Thiên Cơ': 'Tỵ', 'Tử Vi': 'Ngọ', 'Phá Quân': 'Thân', 'Liêm Trinh': 'Tuất', 'Thiên Phủ': 'Tuất', 'Thái Âm': 'Hợi', 'Tham Lang': 'Tý', 'Thiên Đồng': 'Sửu', 'Cự Môn': 'Sửu'}, 'tu_hoa': {'Lộc': 'Phá Quân', 'Khoa': 'Thái Âm', 'Kỵ': 'Tham Lang', 'Quyền': 'Cự Môn'}, 'hoa_tinh': 'Tý', 'linh_tinh': 'Sửu'}}}


def _norm_level(level: str) -> str:
    lv = (level or "").strip().lower()
    return LEVEL_ALIASES.get(lv, lv)


def _polarity(level: str) -> str:
    lv = _norm_level(level)
    if lv in BRIGHT_SET:
        return "bright"
    if lv in DARK_SET:
        return "dark"
    if lv == "bình":
        return "neutral"
    return "other"


def _compare_brightness(iz_bright: dict[str, dict[str, str]], other_tbl: dict[str, dict[str, str]]) -> dict[str, Any]:
    exact = 0
    polarity = 0
    total = 0
    diffs: list[dict[str, str]] = []
    for star, bmap in iz_bright.items():
        o = other_tbl.get(star, {})
        for br, iz_val in bmap.items():
            ov = o.get(_CHI_MA[br])
            if not ov:
                continue
            total += 1
            if _norm_level(ov) == _norm_level(iz_val):
                exact += 1
            else:
                diffs.append({"star": star, "branch": br, "iztro": iz_val, "yi_book": ov})
            if _polarity(ov) == _polarity(iz_val):
                polarity += 1
    return {
        "exact": exact,
        "total": total,
        "exact_pct": round(100.0 * exact / max(total, 1), 1),
        "polarity": polarity,
        "polarity_pct": round(100.0 * polarity / max(total, 1), 1),
        "diff_count": len(diffs),
        "sample_diffs": diffs[:8],
    }


def _live_fetch_iztro(live_dir: Path) -> dict[str, Any]:
    """Tùy chọn tái kiểm sống toàn bộ 16 lá, bảng độ sáng, Tứ Hóa và biên lịch qua Node.js `iztro`."""
    payload = json.dumps(IZTRO_SNAPSHOT, ensure_ascii=False)
    script = (
        'const fs = require("fs");'
        'const { astro } = require("iztro");'
        'const { STARS_INFO } = require("iztro/lib/data/stars");'
        'const { heavenlyStems } = require("iztro/lib/data/heavenlyStems");'
        'const snap = JSON.parse(fs.readFileSync(0, "utf8"));'
        'const BRANCH_FROM_DAN=["Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi","Tý","Sửu"];'
        'const STAR_MAP={ziweiMaj:"Tử Vi",tianjiMaj:"Thiên Cơ",taiyangMaj:"Thái Dương",wuquMaj:"Vũ Khúc",'
        'tiantongMaj:"Thiên Đồng",lianzhenMaj:"Liêm Trinh",tianfuMaj:"Thiên Phủ",taiyinMaj:"Thái Âm",'
        'tanlangMaj:"Tham Lang",jumenMaj:"Cự Môn",tianxiangMaj:"Thiên Tướng",tianliangMaj:"Thiên Lương",'
        'qishaMaj:"Thất Sát",pojunMaj:"Phá Quân",wenchangMin:"Văn Xương",wenquMin:"Văn Khúc",'
        'zuofuMin:"Tả Phù",youbiMin:"Hữu Bật"};'
        'const BRIGHT_MAP={miao:"miếu",wang:"vượng",de:"đắc",li:"lợi",ping:"bình",bu:"bất",xian:"hãm"};'
        'const STEM_MAP={jiaHeavenly:"Giáp",yiHeavenly:"Ất",bingHeavenly:"Bính",dingHeavenly:"Đinh",'
        'wuHeavenly:"Mậu",jiHeavenly:"Kỷ",gengHeavenly:"Canh",xinHeavenly:"Tân",renHeavenly:"Nhâm",guiHeavenly:"Quý"};'
        'let chartMismatches = [];'
        'for (const [cid, exp] of Object.entries(snap.charts)) {'
        '  const inp = exp.input;'
        '  astro.resetConfig(); astro.config({dayDivide: inp.dayDivide, yearDivide: "normal", algorithm: "default"});'
        '  const ch = astro.bySolar(inp.date, inp.timeIdx, inp.gender === "nam" ? "male" : "female", true, "vi-VN");'
        '  const maj = {}; for (const p of ch.palaces) for (const s of p.majorStars) maj[s.name] = p.earthlyBranch;'
        '  const hoa = ch.palaces.find(p => p.minorStars.some(s => s.name === "Hỏa Tinh"))?.earthlyBranch;'
        '  const linh = ch.palaces.find(p => p.minorStars.some(s => s.name === "Linh Tinh"))?.earthlyBranch;'
        '  if (ch.fiveElementsClass !== exp.cuc || ch.earthlyBranchOfSoulPalace !== exp.menh ||'
        '      ch.earthlyBranchOfBodyPalace !== exp.than || hoa !== exp.hoa_tinh || linh !== exp.linh_tinh ||'
        '      JSON.stringify(Object.entries(maj).sort()) !== JSON.stringify(Object.entries(exp.chinh_tinh).sort())) chartMismatches.push(cid);'
        '}'
        'let brMismatches = 0;'
        'for (const [k, vi] of Object.entries(STAR_MAP)) {'
        '  if (!k.endsWith("Maj")) continue;'
        '  BRANCH_FROM_DAN.forEach((b, i) => { if (BRIGHT_MAP[STARS_INFO[k].brightness[i]] !== snap.brightness[vi][b]) brMismatches++; });'
        '}'
        'let mutMismatches = 0;'
        'for (const [k, vi] of Object.entries(STEM_MAP)) {'
        '  const m = heavenlyStems[k].mutagen.map(s => STAR_MAP[s]);'
        '  ["Lộc","Quyền","Khoa","Kỵ"].forEach((h, i) => { if (m[i] !== snap.mutagens[vi][h]) mutMismatches++; });'
        '}'
        'console.log(JSON.stringify({charts_checked: Object.keys(snap.charts).length, chart_mismatches: chartMismatches, brightness_mismatches: brMismatches, mutagen_mismatches: mutMismatches}));'
    )
    res = subprocess.run(
        ["node", "-e", script],
        cwd=str(live_dir),
        input=payload,
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(res.stdout)


def run_arena(live_iztro_dir: Path | None = None) -> dict[str, Any]:
    charts = IZTRO_SNAPSHOT["charts"]
    placement_cases: list[dict[str, Any]] = []
    matched = 0
    hl_matched = 0

    for cid, snap in charts.items():
        if cid.endswith("_current"):
            continue
        inp = snap["input"]
        bdt = f"{inp['date']}T{inp['hour']:02d}:{inp['minute']:02d}:00"
        yi = cast_la_so_from_birth(birth_datetime_local=bdt, timezone="Asia/Ho_Chi_Minh", gender=inp["gender"])
        yi_maj = {s: BRANCHES_TVI[idx] for s, idx in yi["chinh_tinh"].items()}
        maj_eq = sum(1 for s in yi_maj if yi_maj[s] == snap["chinh_tinh"][s])
        ok = (
            yi["cuc_name"] == snap["cuc"]
            and yi["menh_branch"] == snap["menh"]
            and yi["than_branch"] == snap["than"]
            and maj_eq == 14
        )
        if ok:
            matched += 1
        hl_variants = cac_loi(yi["year_stem"], yi["year_branch"], yi["hour_branch"], inp["gender"])
        hl_match_names = [x["ten"] for x in hl_variants if x["hoa"] == snap["hoa_tinh"] and x["linh"] == snap["linh_tinh"]]
        if "Trung Châu" in hl_match_names:
            hl_matched += 1
        placement_cases.append({
            "case_id": cid,
            "cuc_ok": yi["cuc_name"] == snap["cuc"],
            "menh_ok": yi["menh_branch"] == snap["menh"],
            "than_ok": yi["than_branch"] == snap["than"],
            "chinh_tinh_matched": maj_eq,
            "hoa_linh_iztro": [snap["hoa_tinh"], snap["linh_tinh"]],
            "hoa_linh_matching_schools": hl_match_names,
            "all_ok": ok,
        })

    # Ca biên Dạ Tý 23:30 (Zero-PII): Phe A (22/4 Tý) vs Phe B (21/4 Tý) vs Phe C (21/4 Hợi)
    iz_fwd = charts["case_early_zi_mang_chung_1988"]
    iz_cur = charts["case_early_zi_mang_chung_1988_current"]
    yi_a = cast_la_so_from_birth(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    yi_b = cast_la_so(lunar_month=4, lunar_day=21, hour_branch="Tý", year_stem="Mậu", year_branch="Thìn", gender="nam")
    yi_c = cast_la_so(lunar_month=4, lunar_day=21, hour_branch="Hợi", year_stem="Mậu", year_branch="Thìn", gender="nam")
    maj_a = {s: BRANCHES_TVI[i] for s, i in yi_a["chinh_tinh"].items()}
    maj_b = {s: BRANCHES_TVI[i] for s, i in yi_b["chinh_tinh"].items()}
    maj_c = {s: BRANCHES_TVI[i] for s, i in yi_c["chinh_tinh"].items()}

    early_zi_arena = {
        "case_id": "case_early_zi_mang_chung_1988",
        "phe_a_forward": {
            "lunar": "22/4 Mậu Thìn (Tý)",
            "cuc": yi_a["cuc_name"],
            "menh": yi_a["menh_branch"],
            "than": yi_a["than_branch"],
            "tu_vi": maj_a["Tử Vi"],
            "matches_iztro_forward_14_of_14": maj_a == iz_fwd["chinh_tinh"],
        },
        "phe_b_current": {
            "lunar": "21/4 Mậu Thìn (Tý)",
            "cuc": yi_b["cuc_name"],
            "menh": yi_b["menh_branch"],
            "than": yi_b["than_branch"],
            "tu_vi": maj_b["Tử Vi"],
            "matches_iztro_current_14_of_14": maj_b == iz_cur["chinh_tinh"],
        },
        "phe_c_gio_hoi": {
            "lunar": "21/4 Mậu Thìn (Hợi)",
            "cuc": yi_c["cuc_name"],
            "menh": yi_c["menh_branch"],
            "than": yi_c["than_branch"],
            "tu_vi": maj_c["Tử Vi"],
            "thien_phu": maj_c["Thiên Phủ"],
        },
        "overlap_a_vs_b_chinh_tinh": sum(1 for s in maj_a if maj_a[s] == maj_b[s]),
    }

    # Ma trận Tứ Hóa 5 phái vs iztro@2.7.1
    tu_hoa_matrix: dict[str, Any] = {}
    iz_mut = IZTRO_SNAPSHOT["mutagens"]
    for ma in PHAI:
        tbl = bang_tu_hoa(ma)
        diffs = []
        eq = 0
        for st, hmap in tbl.items():
            for h in ("Lộc", "Quyền", "Khoa", "Kỵ"):
                if hmap[h] == iz_mut[st][h]:
                    eq += 1
                else:
                    diffs.append({"stem": st, "hoa": h, "iztro": iz_mut[st][h], "yi_school": hmap[h]})
        tu_hoa_matrix[ma] = {"matched": eq, "total": 40, "diffs": diffs}

    # Ma trận độ sáng 3 sách cổ vs iztro@2.7.1
    iz_br = IZTRO_SNAPSHOT["brightness"]
    brightness_matrix = {
        "tan_bien": _compare_brightness(iz_br, _bang_tan_bien()),
        "toan_thu_zh": _compare_brightness(iz_br, _bang_theo_hinh()),
        "trung_chau": _compare_brightness(iz_br, _doc_bang_theo_sao(_TRUNG_CHAU_CANDIDATES)),
    }

    # Biên lịch Lập Xuân↔Tết & Nửa sau tháng nhuận
    sp_tet = IZTRO_CALENDAR_SPLITS["pre_tet_lap_xuan_1988"]
    yi_tet = cast_la_so_from_birth(birth_datetime_local="1988-02-08T08:00:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sp_leap = IZTRO_CALENDAR_SPLITS["leap_second_half_2023"]
    yi_leap = cast_la_so_from_birth(birth_datetime_local="2023-04-10T06:00:00", timezone="Asia/Ho_Chi_Minh", gender="nữ")

    report: dict[str, Any] = {
        "iztro_version": IZTRO_VERSION,
        "placement_summary": {
            "total_cases": len(placement_cases),
            "matched_cases": matched,
            "hoa_linh_trung_chau_matched": hl_matched,
        },
        "placement_cases": placement_cases,
        "early_zi_arena": early_zi_arena,
        "tu_hoa_matrix": tu_hoa_matrix,
        "brightness_matrix": brightness_matrix,
        "calendar_splits": {
            "pre_tet_lap_xuan_1988": {
                "yi_cuc": yi_tet["cuc_name"],
                "yi_year": f"{yi_tet['year_stem']} {yi_tet['year_branch']}",
                "yi_matches_iztro_normal": (
                    yi_tet["cuc_name"] == sp_tet["iztro_normal"]["cuc"]
                    and yi_tet["year_stem"] == sp_tet["iztro_normal"]["year_stem"]
                ),
                "iztro_exact_differs_cuc": sp_tet["iztro_exact"]["cuc"] != sp_tet["iztro_normal"]["cuc"],
            },
            "leap_second_half_2023": {
                "yi_menh": yi_leap["menh_branch"],
                "yi_cuc": yi_leap["cuc_name"],
                "yi_matches_iztro_fix_leap_true": yi_leap["menh_branch"] == sp_leap["iztro_fix_leap_true"]["menh"],
                "iztro_fix_leap_false_differs_menh": sp_leap["iztro_fix_leap_false"]["menh"] != sp_leap["iztro_fix_leap_true"]["menh"],
            },
        },
        "notes_intentional_diffs": [
            "Độ sáng mặc định yi-chronos theo Tân Biên (Vân Đằng Thái Thứ Lang, 168 ô): khớp iztro@2.7.1 là 55/168 (32,7%), trong khi iztro khớp Toàn Thư ZH tới 146/161 (90,7%) sau khi chuẩn hóa nhãn viết tắt 'bất đắc' = 'bất'.",
            "Tứ Hóa mặc định (Lục Bân Triệu / số đông sách) khớp iztro@2.7.1 40/40; các phái Toàn Thư / Trung Châu / Thiên Lương lệch có chủ đích ở Mậu, Canh, Nhâm.",
            "Dạ Tý 23:00–23:59 có 2 phe hợp lệ (dayDivide='forward' mặc định vs 'current'); giải quyết minh bạch bằng Song Lá Giờ Dạ Tý (song_la_gio_ty.py).",
        ],
    }
    if live_iztro_dir is not None:
        report["live_check"] = _live_fetch_iztro(live_iztro_dir)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Đấu trường Tử Vi yi-chronos ↔ iztro@2.7.1")
    parser.add_argument("--live-iztro-dir", type=Path, default=None, help="Thư mục có node_modules/iztro để tái kiểm sống")
    args = parser.parse_args()
    print(json.dumps(run_arena(args.live_iztro_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
