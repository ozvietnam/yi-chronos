# -*- coding: utf-8 -*-
"""Wave 55: Kiểm thử hồi quy lọc giới tính điều văn Thiết Bản (#10445 và họ 夫命/妻命)."""
from __future__ import annotations

import pytest

from engine.thiet_ban.van_nien import loc_va_chuyen_khung_dieu_van


@pytest.mark.parametrize(
    ("vi", "zh"),
    [
        (
            "Đoạt được mũ áo, nhờ chồng mà vinh hiển; chí khí kiên định như băng sương, dạy con thành người hiền đức.",
            "荣膺冠帔从夫贵志切冰霜教子贤",
        ),
        ("Hôn nhân đã định sẵn.", "夫命己丑生姻缘注定"),
        ("Người phối ngẫu vào học.", "夫当入泮"),
        ("Trong phòng thêu có người đẹp, ngọc trắng không tì vết.", "绣房金屋一婵娟白璧无瑕赛月圆"),
        ("Từ chồng mà quý hiển.", "從夫貴"),
        ("Đến kỳ nhập học.", "夫當入泮"),
        ("Dạy con thành hiền.", "教子賢"),
        ("Trong phòng khuê.", "繡房"),
        ("Chồng vinh con thịnh.", "夫荣子旺常增辉"),
        ("Chồng vinh con hiển.", "夫榮子秀"),
        ("Chưa kịp cưới gả.", "未嫁夫先死命带刑伤"),
        # Dịch máy thực tế dịch nhầm 夫/丈夫/良人 thành "người đàn ông"/"người nam"/"nam nhân" & lỗi OCR 夫当人泮
        ("người đàn ông vào Bạn", "夫当入泮"),
        ("người đàn ông vào Bạn", "夫当人泮"),
        ("Sinh mệnh người nam Mậu Dần, số mệnh đã định tiền duyên phận.", "夫命戊寅生数定前缘"),
        ("mệnh nữ cầm trị có khí phách của nam nhân", "女命操持有丈夫之度"),
        ("Mệnh số sát tinh nặng, cần phải hình phạt; bảy người đàn ông.", "命中杀重当刑七夫"),
        ("Người nam nhân có hình tướng chủ hôn cho mình lấy chồng thuộc tuổi Kỷ Mão.", "良人有刑主嫁己己卯之夫"),
        ("Người nam lành có hình phạt thì tái giá vào năm Kỷ Sửu.", "良人有刑再嫁己丑"),
    ],
)
def test_female_only_clauses_blocked_for_male_kept_for_female(vi: str, zh: str) -> None:
    out_m, blocked_m = loc_va_chuyen_khung_dieu_van(vi, gender="nam", zh=zh)
    assert blocked_m is True
    assert out_m is None

    out_f, blocked_f = loc_va_chuyen_khung_dieu_van(vi, gender="nữ", zh=zh)
    assert blocked_f is False
    assert out_f is not None


@pytest.mark.parametrize(
    "vi",
    [
        "Nhờ chồng mà hưng thịnh.",
        "Theo chồng lập nghiệp nơi xa.",
        "Mệnh chồng hợp đường văn chương.",
        "Tuổi chồng sinh năm Sửu.",
        "Vượng phu ích tử, việc gì cũng hưng thịnh.",
        "Hưởng lộc chồng trọn đời.",
        "Dạy con hiền đức thành tài.",
        "Trong phòng khuê yên ấm.",
        "Ba lần gả chồng.",
    ],
)
def test_female_only_vi_markers_blocked_for_male_kept_for_female(vi: str) -> None:
    out_m, blocked_m = loc_va_chuyen_khung_dieu_van(vi, gender="nam")
    assert blocked_m is True
    assert out_m is None

    out_f, blocked_f = loc_va_chuyen_khung_dieu_van(vi, gender="nữ")
    assert blocked_f is False
    assert out_f == vi


@pytest.mark.parametrize(
    ("vi", "zh"),
    [
        ("Duyên phận đã được an bài.", "妻命甲子生姻缘注定"),
        ("Năm Thủy lấy bạn đời mới hợp.", "水年娶妻木年纳宠方合"),
        ("Mệnh vợ thuộc mạng Hỏa.", ""),
        ("Đến năm sáu mươi tuổi vợ mất, nước mắt tuôn rơi.", "耳顺之年妻死泪涟涟"),
        ("Nên lấy vợ muộn thì hòa hợp.", ""),
        # Hồi quy P1 #1 (#7115): 克妻 + bản dịch nhắc "đường vợ chồng" vẫn phải lọc cho nữ
        ("Kim niên khắc vợ, đường vợ chồng cần thận trọng.", "金年克妻水年再娶命属木方合纳音"),
        # Hồi quy P1 #2 (#12667): 偏房/娶得 bị dịch nhầm thành "phòng khuê" vẫn phải nhận là nam mệnh
        ("phòng khuê tuy nhiều nhưng không kết tử, lấy được mệnh Mã hứa sinh con trai.", "偏房虽多不结子娶得马命许生儿"),
    ],
)
def test_male_only_clauses_blocked_for_female_kept_for_male(vi: str, zh: str) -> None:
    out_f, blocked_f = loc_va_chuyen_khung_dieu_van(vi, gender="nữ", zh=zh)
    assert blocked_f is True
    assert out_f is None

    out_m, blocked_m = loc_va_chuyen_khung_dieu_van(vi, gender="nam", zh=zh)
    assert blocked_m is False
    assert out_m is not None


@pytest.mark.parametrize(
    ("vi", "zh"),
    [
        ("Vợ chồng hòa thuận, cùng nhau giữ gìn gia đạo.", "夫妻和睦"),
        ("Phu thê giai lão do tiền định.", "夫妻偕老数由前定"),
        ("Vợ chồng đồng tuổi cùng đi đến già.", "夫妻同庚得齐眉"),
        ("Tuổi già gia đạo có lúc trầm lắng.", "老年夫妇不免凄凉之悲"),
        ("Vợ chồng đều thuận.", "夫婦皆宜"),
        ("Vợ chồng hòa thuận.", ""),
        ("Cả nam và nữ đều hợp đường học hành.", "男女皆宜"),
        # Hồi quy P2 #1 (#5991): 贤内助 là lời khen vợ hiền, không độc quyền nữ mệnh
        ("Thục hiền nội trợ được an khang, y lộc vô lo, phúc thọ trường", "淑贤内助得安康衣禄无忧福寿长"),
        # Hồi quy #7332: 不为天下奇男子定作人间女丈夫 không bị chặn nhầm cho nữ
        ("Không phải là người nam kỳ lạ của thiên hạ, mà là người nữ anh hùng giữa nhân gian.", "不为天下奇男子定作人间女丈夫"),
        # Hồi quy 偏房 xuất thân/làm thiếp không bị gán nhầm nam mệnh
        ("Sao phu tuy vượng, thân sinh ra lại u tối làm phòng phụ.", "夫星虽旺身生来暗晦作偏房"),
        ("mệnh này xuất phát từ phòng bên, hợp với số kỳ này.", "此命出于偏房合此刻数"),
    ],
)
def test_both_gender_clauses_never_filtered(vi: str, zh: str) -> None:
    for g in ("nam", "nữ"):
        out, blocked = loc_va_chuyen_khung_dieu_van(vi, gender=g, zh=zh)
        assert blocked is False
        assert out == vi
