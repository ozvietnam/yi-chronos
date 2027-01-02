"""Bộ giải đáp tất định 0-LLM cho 6 Thẻ Tâm Sự Đời Thực (Tầng 5, `decisions/0062`).

Kết hợp thật 5 bộ máy nền đã kiểm định trên `origin/main`:
1. Trạch Nhật: `engine.phong_thuy.trach_nhat.scan_trach_nhat_range`
2. Kỳ Môn: `engine.ky_mon.cast.cast(..., method="chabu")`
3. Mai Hoa: `engine.mai_hoa.cast.cast_mai_hoa_hourly`
4. Lưu Nguyệt (động theo `reference_year`): `engine.bat_tu.cast.cast_bat_tu` + `engine.bat_tu.luu_nien.analyze_luu_nien`
5. Thần Số Học: `engine.than_so.cast.cast_than_so` (chỉ rút đoạn nối tất định, Zero-PII)

Cam kết:
- 0 LLM, 0 PII trong đầu ra/log/cache (không trả họ tên, tên không dấu, ngày giờ sinh thô hay năm sinh thô).
- Không đóng cứng năm hay Can–Chi năm (tính động theo 60 Hoa Giáp và giờ giao tiết Lập Xuân từ `core.tiet_khi`).
- Nguồn sách đọc fail-closed trực tiếp từ `data/restored_books/<book_id>/manifest.json["public_domain"] is True`.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import unicodedata
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from core.tiet_khi import LAP_XUAN, nam_lap_xuan, tiet_khi_trong_nam
from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.luu_nien import (
    _compute_luu_nguyet,
    analyze_luu_nien,
    compute_luu_nien_pillar_by_year,
)
from engine.ky_mon.cast import cast as cast_ky_mon
from engine.mai_hoa.cast import cast_mai_hoa_hourly
from engine.phong_thuy.trach_nhat import scan_trach_nhat_range
from engine.than_so.cast import cast_than_so
from engine.than_so.cycles import personal_month as ts_personal_month
from engine.than_so.cycles import personal_year as ts_personal_year

METHOD_ID = "tam_su_6_the_v1"
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
_REPO_ROOT = Path(__file__).resolve().parents[2]
_RESTORED_BOOKS_DIR = _REPO_ROOT / "data" / "restored_books"

_STEMS: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES: tuple[str, ...] = (
    "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"
)
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")

# 6 Thẻ Tâm Sự Đời Thực — ID cố định.
_CARD_SPECS: tuple[dict[str, str], ...] = (
    {
        "id": "mo_rong_lam_an",
        "title": "Mở rộng làm ăn",
        "subtitle": "Cân nhắc tung sản phẩm, ký kết hay tăng quy mô",
        "short_prompt": "Khi nào nên bước rộng, bước chậm?",
        "icon": "compass",
    },
    {
        "id": "doi_viec",
        "title": "Đổi việc",
        "subtitle": "Soi nhịp chuyển chỗ làm, đổi vai trò hoặc học nghề mới",
        "short_prompt": "Nên đi ngay hay bồi đắp thêm?",
        "icon": "route",
    },
    {
        "id": "giu_an_toan_tien",
        "title": "Giữ an toàn tiền",
        "subtitle": "Bảo vệ dòng tiền, dự phòng và tránh quyết định vội",
        "short_prompt": "Giữ chặt chỗ nào, mở nhẹ chỗ nào?",
        "icon": "shield",
    },
    {
        "id": "go_khuc_mac_tinh_cam",
        "title": "Gỡ khúc mắc tình cảm",
        "subtitle": "Lắng nghe, mở lời và giữ hòa khí trong quan hệ gần",
        "short_prompt": "Nói sao để cả hai nhẹ lòng?",
        "icon": "heart",
    },
    {
        "id": "huong_di_con_cai",
        "title": "Hướng đi con cái",
        "subtitle": "Đồng hành chuyện học hành, nếp sống và khích lệ con",
        "short_prompt": "Nâng đỡ con theo nhịp nào?",
        "icon": "sprout",
    },
    {
        "id": "hoi_phuc_nang_luong",
        "title": "Hồi phục năng lượng",
        "subtitle": "Sắp lại giấc ngủ, nhịp nghỉ và khoảng thở cho bản thân",
        "short_prompt": "Tuần này nạp lại sức ở đâu?",
        "icon": "leaf",
    },
)
_CARD_MAP: dict[str, dict[str, str]] = {c["id"]: c for c in _CARD_SPECS}

# Mã sách kiểm tra fail-closed trực tiếp từ manifest.json["public_domain"] is True.
_CANDIDATE_SOURCE_BOOKS: tuple[tuple[str, str], ...] = (
    ("trach_nhat", "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd"),
    ("trach_nhat", "lich-hua-chan-quan-ngoc-hap-ky-pd"),
    ("ky_mon", "ky-mon-don-giap-dien-nghia-pd"),
    ("mai_hoa", "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd"),
    ("bat_tu", "bat-tu-trich-thien-tuy-nguyen-ban-pd"),
    ("than_so", "balliett-philosophy-of-numbers"),
)

# Ưu tiên cửa/thần/sao của Kỳ Môn theo từng thẻ.
_KM_PREFS: dict[str, dict[str, Any]] = {
    "mo_rong_lam_an": {
        "mon": {"Khai": 5, "Sinh": 5, "Cảnh": 3, "Hưu": 2, "Đỗ": 1},
        "than": {"Trị Phù": 3, "Cửu Thiên": 3, "Lục Hợp": 2, "Thái Âm": 1},
        "tinh": {"Thiên Phụ": 2, "Thiên Tâm": 2, "Thiên Nhậm": 2, "Thiên Xung": 1},
    },
    "doi_viec": {
        "mon": {"Khai": 5, "Cảnh": 4, "Hưu": 3, "Sinh": 3, "Đỗ": 1},
        "than": {"Cửu Thiên": 3, "Trị Phù": 3, "Thái Âm": 2, "Lục Hợp": 2},
        "tinh": {"Thiên Tâm": 3, "Thiên Phụ": 2, "Thiên Xung": 2, "Thiên Nhậm": 1},
    },
    "giu_an_toan_tien": {
        "mon": {"Hưu": 4, "Đỗ": 5, "Sinh": 4, "Khai": 2, "Cảnh": 1},
        "than": {"Cửu Địa": 4, "Thái Âm": 3, "Trị Phù": 2, "Lục Hợp": 1},
        "tinh": {"Thiên Nhậm": 3, "Thiên Cầm": 3, "Thiên Tâm": 2, "Thiên Phụ": 1},
    },
    "go_khuc_mac_tinh_cam": {
        "mon": {"Hưu": 5, "Cảnh": 3, "Sinh": 4, "Khai": 2, "Đỗ": 1},
        "than": {"Lục Hợp": 5, "Thái Âm": 3, "Trị Phù": 2, "Cửu Địa": 1},
        "tinh": {"Thiên Phụ": 3, "Thiên Nhậm": 2, "Thiên Tâm": 2, "Thiên Cầm": 2},
    },
    "huong_di_con_cai": {
        "mon": {"Sinh": 5, "Khai": 4, "Cảnh": 3, "Hưu": 3, "Đỗ": 1},
        "than": {"Trị Phù": 3, "Lục Hợp": 3, "Thái Âm": 2, "Cửu Thiên": 2},
        "tinh": {"Thiên Phụ": 4, "Thiên Tâm": 3, "Thiên Nhậm": 2, "Thiên Cầm": 1},
    },
    "hoi_phuc_nang_luong": {
        "mon": {"Hưu": 6, "Đỗ": 4, "Sinh": 3, "Khai": 1, "Cảnh": 1},
        "than": {"Cửu Địa": 4, "Thái Âm": 4, "Trị Phù": 2, "Lục Hợp": 2},
        "tinh": {"Thiên Tâm": 4, "Thiên Cầm": 3, "Thiên Phụ": 2, "Thiên Nhậm": 1},
    },
}

_MON_FRIENDLY: dict[str, str] = {
    "Khai": "mở lối rõ ràng",
    "Sinh": "gieo mầm nuôi dưỡng",
    "Hưu": "tạm lắng dưỡng sức",
    "Cảnh": "soi sáng thông tin",
    "Đỗ": "kín kẽ giữ nhịp",
    "Thương": "tiết chế va chạm",
    "Tử": "gác lại việc cũ",
    "Kinh": "giữ bình tĩnh trước tin mới",
}

_THAN_FRIENDLY: dict[str, str] = {
    "Trị Phù": "có điểm tựa chính",
    "Cửu Thiên": "mở tầm nhìn xa",
    "Cửu Địa": "bám gốc vững vàng",
    "Lục Hợp": "dễ đồng điệu kết nối",
    "Thái Âm": "lặng lẽ quan sát sâu",
    "Đằng Xà": "cẩn trọng thông tin nhiễu",
    "Câu Trần": "tháo nút từng bước chậm",
    "Bạch Hổ": "giảm căng thẳng gồng gánh",
    "Chu Tước": "chọn lời mềm tránh vội",
    "Huyền Vũ": "kiểm chứng rõ chi tiết",
}

_TRUC_ACTION: dict[str, str] = {
    "Kiến": "đặt viên gạch đầu gọn nhẹ",
    "Trừ": "dọn bớt đầu việc tồn đọng",
    "Mãn": "bổ sung nguồn lực còn thiếu",
    "Bình": "giữ nhịp đều đặn thường ngày",
    "Định": "chốt lịch trình và cam kết rõ",
    "Chấp": "rà soát lại nguyên tắc hiện có",
    "Phá": "tạm khép thói quen cũ vướng víu",
    "Nguy": "kiểm lại biên an toàn trước khi bước",
    "Thành": "hoàn tất việc đã chín muồi",
    "Thu": "nghiệm thu và gói ghém kết quả",
    "Khai": "mở cuộc trò chuyện hoặc bước thử nhỏ",
    "Bế": "giữ năng lượng và nghỉ sâu hơn",
}

# Ánh xạ Hành sang tính chất đời thường.
_ELEMENT_VN: dict[str, str] = {
    "mộc": "vươn mở",
    "hỏa": "lan tỏa nhiệt huyết",
    "thổ": "bền bỉ tích lũy",
    "kim": "sắc nét rành mạch",
    "thủy": "linh hoạt sâu lắng",
}

_ELEMENT_STYLE: dict[str, tuple[str, str, str]] = {
    "mộc": ("vươn mở từng mầm mới", "nuôi dần đà tăng trưởng", "mở lối từ gốc xanh"),
    "hỏa": ("giữ lửa ấm chậm rãi", "truyền nhiệt mà không vội", "thắp sáng đều từng chặng"),
    "thổ": ("đắp nền chắc tay", "bền bỉ qua việc nhỏ", "giữ gốc vững mỗi ngày"),
    "kim": ("gọt gọn đúng trọng tâm", "tách bạch rõ số liệu", "sắc nét trong từng bước"),
    "thủy": ("xoay chuyển mềm dẻo", "lắng sâu nghe dòng đời", "uyển chuyển theo tình thế"),
}

# Lăng kính Thập Thần năm (10 khóa thật từ Bát Tự) — mỗi thẻ có cách nhìn riêng biệt.
_TT_CARD_LENS: dict[str, dict[str, str]] = {
    "mo_rong_lam_an": {
        "Tỷ Kiên": "lợi thế tự chủ giúp bạn trực tiếp thử sản phẩm mới",
        "Kiếp Tài": "dễ nảy ý tưởng cạnh tranh, cần chia vai rõ ràng ngay đầu",
        "Thực Thần": "dịch vụ chỉn chu tự kéo thêm khách quen bền vững",
        "Thương Quan": "cách làm mới lạ gây chú ý nhưng đừng bỏ qua pháp lý",
        "Chính Tài": "dòng thu ổn định thuận bồi đắp mảng cốt lõi hiện tại",
        "Thiên Tài": "cơ hội ngoài luồng xuất hiện, chỉ nên thử bằng phần vốn nhẹ",
        "Chính Quan": "chữ tín và quy chuẩn rõ là chìa khóa chốt khách lớn",
        "Thất Sát": "thị trường đòi hỏi nhanh nhạy, bám chắc biên an toàn vốn",
        "Chính Ấn": "uy tín tích lũy và lời giới thiệu giúp mở cửa hợp tác",
        "Thiên Ấn": "góc nhìn khác biệt rất hợp tung ngách chuyên sâu nhỏ gọn",
    },
    "doi_viec": {
        "Tỷ Kiên": "ưu tiên vị trí cho phép tự quyết phần việc của mình",
        "Kiếp Tài": "tránh cạnh tranh vội, chọn đội ngũ biết phối hợp lành mạnh",
        "Thực Thần": "nghề phát huy chuyên môn sâu và sáng tạo nhẹ sẽ rất hợp",
        "Thương Quan": "bạn khao khát đổi mới, hãy tìm sếp trân trọng ý kiến phản biện",
        "Chính Tài": "chế độ lương thưởng minh bạch nên đặt làm thước đo đầu tiên",
        "Thiên Tài": "vai trò gắn dự án hoặc kinh doanh linh hoạt dễ hợp nhịp hơn",
        "Chính Quan": "tổ chức bài bản, lộ trình thăng tiến rõ ràng là lựa chọn sáng",
        "Thất Sát": "thử thách cao mở cơ hội bứt phá nếu bạn đã sẵn tâm thế",
        "Chính Ấn": "học hỏi từ người dẫn dắt giàu kinh nghiệm quan trọng hơn lương đầu",
        "Thiên Ấn": "công việc nghiên cứu, phân tích hay chuyên biệt hóa rất đáng thử",
    },
    "giu_an_toan_tien": {
        "Tỷ Kiên": "giữ ranh giới rõ khi bạn bè hay người thân rủ chung vốn",
        "Kiếp Tài": "tuyệt đối tách quỹ khẩn cấp khỏi mọi khoản đầu tư chung",
        "Thực Thần": "tích góp đều từ nguồn thu tay nghề vẫn an tâm nhất",
        "Thương Quan": "kiềm lại thói quen chi theo cảm hứng mỗi khi mệt mỏi",
        "Chính Tài": "lập bảng thu chi hàng tuần giúp dòng tiền càng thêm dày",
        "Thiên Tài": "lợi nhuận bất ngờ nên cất ngay một nửa vào ngăn dự phòng",
        "Chính Quan": "tuân thủ kỷ luật thuế, hợp đồng và hóa đơn để tránh rò rỉ",
        "Thất Sát": "tránh vay mượn gấp hoặc chạy theo kèo lãi nhanh thiếu cơ sở",
        "Chính Ấn": "ưu tiên tích sản an toàn dài hạn giúp đầu óc thật nhẹ",
        "Thiên Ấn": "đọc kỹ điều khoản nhỏ vì chi tiết ẩn hay gây tốn kém",
    },
    "go_khuc_mac_tinh_cam": {
        "Tỷ Kiên": "học cách hạ cái tôi xuống một nhịp để nghe trọn ý đối phương",
        "Kiếp Tài": "tránh đem chuyện riêng so sánh với người ngoài kẻo thêm chạnh lòng",
        "Thực Thần": "bữa ăn ấm tự tay chuẩn bị dễ mở lời hơn trăm tin nhắn",
        "Thương Quan": "chọn từ ngữ mềm lại khi góp ý để người nghe không tổn thương",
        "Chính Tài": "sự chân thành trong hành động nhỏ hằng ngày xây lại niềm tin",
        "Thiên Tài": "đổi bầu không khí bằng buổi dạo ngắn giúp hai bên cười lại",
        "Chính Quan": "giữ đúng lời hẹn nhỏ sẽ làm đối phương thấy được trân trọng",
        "Thất Sát": "đừng dồn ép giải quyết lúc cả hai đang căng thẳng công việc",
        "Chính Ấn": "sự bao dung và cái ôm nhẹ có sức tháo gỡ rất sâu",
        "Thiên Ấn": "cho nhau khoảng tĩnh lặng vừa đủ rồi hãy chia sẻ lòng mình",
    },
    "huong_di_con_cai": {
        "Tỷ Kiên": "tập cho con tự quyết việc nhỏ trong nhà để tăng tự tin",
        "Kiếp Tài": "dạy con chơi hòa nhã và chia sẻ công bằng cùng bạn bè",
        "Thực Thần": "nuôi dưỡng niềm vui nấu ăn, vẽ vời hay đọc sách tự nhiên",
        "Thương Quan": "khuyến khích con đặt câu hỏi ngược thay vì chỉ học thuộc lòng",
        "Chính Tài": "rèn thói quen tiết kiệm tiêu vặt giúp con hiểu giá trị lao động",
        "Thiên Tài": "cho con trải nghiệm hoạt động ngoại khóa rộng mở góc nhìn",
        "Chính Quan": "xây nhịp giờ ngủ và giờ học đều đặn đầy yêu thương",
        "Thất Sát": "lắng nghe nỗi sợ của con trước điểm số để con bớt áp lực",
        "Chính Ấn": "tạo góc đọc sách yên tĩnh bên cha mẹ mỗi buổi tối",
        "Thiên Ấn": "tôn trọng năng khiếu lạ của con thay vì ép theo khuôn mẫu chung",
    },
    "hoi_phuc_nang_luong": {
        "Tỷ Kiên": "tập thể dục nhẹ một mình mỗi sáng giúp tâm trí thật vững",
        "Kiếp Tài": "cắt bớt cuộc vui ồn ào không cần thiết để đỡ kiệt sức",
        "Thực Thần": "ưu tiên bữa ăn thanh ấm và nhâm nhi trà thảo mộc chiều",
        "Thương Quan": "giải tỏa cảm xúc bằng viết nhật ký hoặc nghe nhạc êm",
        "Chính Tài": "ngủ đủ tám tiếng đúng giờ là khoản đầu tư sinh lời nhất",
        "Thiên Tài": "chuyến đi ngắn ra vùng ngoại ô xanh mát sạc lại hứng khởi",
        "Chính Quan": "tắt máy đúng giờ tan làm để giữ ranh giới nghỉ ngơi",
        "Thất Sát": "giãn cơ cổ vai và thở chậm mỗi khi vai thấy căng cứng",
        "Chính Ấn": "đọc vài trang sách nhẹ trước lúc ngủ giúp giấc thật sâu",
        "Thiên Ấn": "ngồi yên mười phút không màn hình để nghe lại hơi thở mình",
    },
}

# Tách Lưu Nguyệt thành 2 mệnh đề độc lập (6 lead × 6 tháng × 3 verdict = 108 tổ hợp/thẻ, gọn mã và chống va chạm 4-gram).
_LN_LEADS: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Nhìn {year} ({cc}): {verdict}.",
        "Suốt {year} ({cc}) nổi {verdict}.",
        "Kinh doanh {year} ({cc}) gặp {verdict}.",
        "Đặt lịch {year} ({cc}): {verdict}.",
        "Chặng {year} ({cc}) thiên {verdict}.",
        "Tổng thể {year} ({cc}) là {verdict}.",
    ),
    "doi_viec": (
        "Mạch nghề {year} ({cc}): {verdict}.",
        "Đường việc {year} ({cc}) ghi {verdict}.",
        "Sự nghiệp {year} ({cc}) gặp {verdict}.",
        "Hành trình {year} ({cc}): {verdict}.",
        "Chuyển dịch {year} ({cc}) mang {verdict}.",
        "Chu kỳ {year} ({cc}) báo {verdict}.",
    ),
    "giu_an_toan_tien": (
        "Dòng tiền {year} ({cc}): {verdict}.",
        "Ngân sách {year} ({cc}) gặp {verdict}.",
        "Tài vận {year} ({cc}) là {verdict}.",
        "Giữ ví {year} ({cc}) mang {verdict}.",
        "Thu chi {year} ({cc}) nhắc {verdict}.",
        "Tài chính {year} ({cc}): {verdict}.",
    ),
    "go_khuc_mac_tinh_cam": (
        "Tình cảm {year} ({cc}): {verdict}.",
        "Chuyện gần {year} ({cc}) gặp {verdict}.",
        "Cảm xúc {year} ({cc}) mang {verdict}.",
        "Gắn kết {year} ({cc}) là {verdict}.",
        "Hai phía {year} ({cc}) thấy {verdict}.",
        "Tình thân {year} ({cc}) thiên {verdict}.",
    ),
    "huong_di_con_cai": (
        "Nếp học {year} ({cc}): {verdict}.",
        "Chuyện con {year} ({cc}) gặp {verdict}.",
        "Gia đạo {year} ({cc}) mang {verdict}.",
        "Lớn lên {year} ({cc}) là {verdict}.",
        "Đồng hành {year} ({cc}) nhắc {verdict}.",
        "Nhịp trẻ {year} ({cc}) thiên {verdict}.",
    ),
    "hoi_phuc_nang_luong": (
        "Sức khỏe {year} ({cc}): {verdict}.",
        "Thể trạng {year} ({cc}) gặp {verdict}.",
        "Sức bền {year} ({cc}) là {verdict}.",
        "Năng lượng {year} ({cc}) mang {verdict}.",
        "Hồi sức {year} ({cc}) thiên {verdict}.",
        "Tâm thể {year} ({cc}) nhắc {verdict}.",
    ),
}

_LN_MONTH_CLAUSES: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Bứt lên tháng {fm} ({fcc}, {ftt}); giữ phanh tháng {sm} ({stt}).",
        "Mở thử tháng {fm} ({ftk}, {ftt}); soát chi tháng {sm} ({scc}).",
        "Hẹn khách tháng {fm} ({ftt}); thủ nền tháng {sm} ({stk}, {stt}).",
        "Tăng mềm tháng {fm} ({fcc}, {ftt}); gom gọn tháng {sm} ({stt}).",
        "Điểm sáng tháng {fm} ({ftk}); lắng quanh tháng {sm} ({scc}, {stt}).",
        "Gói nhỏ tháng {fm} ({fcc}); rà hợp đồng tháng {sm} ({stt}).",
    ),
    "doi_viec": (
        "Gõ cửa tháng {fm} ({fcc}, {ftt}); quan sát tháng {sm} ({stt}).",
        "Ứng tuyển tháng {fm} ({ftk}, {ftt}); chậm rời tháng {sm} ({scc}).",
        "Phỏng vấn tháng {fm} ({ftt}); học thêm tháng {sm} ({stk}, {stt}).",
        "Mở kênh tháng {fm} ({fcc}, {ftt}); giữ ghế tháng {sm} ({stt}).",
        "Đón mời tháng {fm} ({ftk}); xét kỹ tháng {sm} ({scc}, {stt}).",
        "Thăm dò tháng {fm} ({fcc}); dưỡng nghề tháng {sm} ({stt}).",
    ),
    "giu_an_toan_tien": (
        "Tích lũy tháng {fm} ({fcc}, {ftt}); siết chi tháng {sm} ({stt}).",
        "Ổn ví tháng {fm} ({ftk}, {ftt}); giảm mua tháng {sm} ({scc}).",
        "Bồi quỹ tháng {fm} ({ftt}); giữ mặt tháng {sm} ({stk}, {stt}).",
        "Cơ cấu tháng {fm} ({fcc}, {ftt}); khóa mức tháng {sm} ({stt}).",
        "Tăng dư tháng {fm} ({ftk}); phòng chi lạ tháng {sm} ({scc}, {stt}).",
        "Đóng sổ tháng {fm} ({fcc}); hoãn góp tháng {sm} ({stt}).",
    ),
    "go_khuc_mac_tinh_cam": (
        "Cởi mở tháng {fm} ({fcc}, {ftt}); bớt tranh tháng {sm} ({stt}).",
        "Chuyện sâu tháng {fm} ({ftk}, {ftt}); nhường bước tháng {sm} ({scc}).",
        "Ấm áp tháng {fm} ({ftt}); dịu giọng tháng {sm} ({stk}, {stt}).",
        "Hâm nóng tháng {fm} ({fcc}, {ftt}); giữ riêng tháng {sm} ({stt}).",
        "Hòa nhịp tháng {fm} ({ftk}); tránh nhắc cũ tháng {sm} ({scc}, {stt}).",
        "Tháo nút tháng {fm} ({fcc}); nghe sâu tháng {sm} ({stt}).",
    ),
    "huong_di_con_cai": (
        "Đà học tháng {fm} ({fcc}, {ftt}); giảm áp tháng {sm} ({stt}).",
        "Hứng thú tháng {fm} ({ftk}, {ftt}); nhẹ lịch tháng {sm} ({scc}).",
        "Rèn nếp tháng {fm} ({ftt}); lắng nghe tháng {sm} ({stk}, {stt}).",
        "Khích lệ tháng {fm} ({fcc}, {ftt}); bớt so sánh tháng {sm} ({stt}).",
        "Tự giác tháng {fm} ({ftk}); thêm chơi tháng {sm} ({scc}, {stt}).",
        "Môn mới tháng {fm} ({fcc}); vỗ về tháng {sm} ({stt}).",
    ),
    "hoi_phuc_nang_luong": (
        "Sung sức tháng {fm} ({fcc}, {ftt}); ngủ bù tháng {sm} ({stt}).",
        "Hồi nhanh tháng {fm} ({ftk}, {ftt}); giảm ca tháng {sm} ({scc}).",
        "Nếp mới tháng {fm} ({ftt}); nghỉ sâu tháng {sm} ({stk}, {stt}).",
        "Sinh khí tháng {fm} ({fcc}, {ftt}); bớt gồng tháng {sm} ({stt}).",
        "Đổi gió tháng {fm} ({ftk}); cắt tối tháng {sm} ({scc}, {stt}).",
        "Khỏe đều tháng {fm} ({fcc}); ăn ấm tháng {sm} ({stt}).",
    ),
}

# Lời dẫn Trạch Nhật đa dạng theo Năm Cá Nhân (1..9, mặc định 0) để không lặp khung khi cùng ngày hỏi.
_TN_PY_FRAMES: tuple[str, ...] = (
    "Chọn {best_d} ({best_cc}, trực {best_truc}) {verb}; né {avoid_d} ({avoid_truc}) để giữ sức.",
    "Lịch tuần chấm {best_d} — {best_cc}, trực {best_truc} — để {verb}; sang {avoid_d} (trực {avoid_truc}) nên giãn nhịp.",
    "Khởi đầu êm nhất vào {best_d} ({best_cc}, trực {best_truc}) mà {verb}; {avoid_d} ({avoid_truc}) tạm gác việc lớn.",
    "Ưu tiên cặp tay đôi {best_d} ({best_cc}, trực {best_truc}) khi {verb}; hôm {avoid_d} ({avoid_truc}) giữ kín lịch.",
    "Gọn gàng đặt hẹn ở {best_d} ({best_cc}, trực {best_truc}) để {verb}; lùi lại vào {avoid_d} (trực {avoid_truc}).",
    "Linh hoạt xoay chuyển ngay {best_d} ({best_cc}, trực {best_truc}) cho việc {verb}; hạn chế chốt vào {avoid_d} ({avoid_truc}).",
    "Ấm áp xử lý chuyện chính vào {best_d} ({best_cc}, trực {best_truc}) để {verb}; tối {avoid_d} ({avoid_truc}) nghỉ ngơi sớm.",
    "Kiểm chứng từng bước ngày {best_d} ({best_cc}, trực {best_truc}) rồi {verb}; qua {avoid_d} ({avoid_truc}) chớ ký gấp.",
    "Dứt khoát gom gọn mục tiêu hôm {best_d} ({best_cc}, trực {best_truc}) nhằm {verb}; {avoid_d} ({avoid_truc}) để lắng lại.",
    "Khép nhẹ việc tồn vào {best_d} ({best_cc}, trực {best_truc}) để {verb}; {avoid_d} ({avoid_truc}) không mở mặt trận mới.",
)

_TN_CARD_VERB: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "chào khách thử nghiệm", "gửi đề xuất hợp tác", "kiểm phản hồi sản phẩm",
        "mở buổi khảo sát", "bắt tay thử lô nhỏ",
    ),
    "doi_viec": (
        "trò chuyện người cố vấn", "gửi bản hồ sơ mới", "phỏng vấn vòng thăm dò",
        "hỏi kỹ văn hóa đội ngũ", "rà lại kỹ năng cốt lõi",
    ),
    "giu_an_toan_tien": (
        "chốt lại trần ngân sách", "đối chiếu bảng sao kê", "tách riêng ví dự phòng",
        "cơ cấu khoản chi định kỳ", "soát kỹ điều khoản thanh toán",
    ),
    "go_khuc_mac_tinh_cam": (
        "hẹn trà lắng nghe nhau", "nhắn câu hỏi thăm nhẹ", "cùng đi ăn bữa tối ấm",
        "thẳng thắn nói điều mong mỏi", "dành trọn buổi nghe không cắt lời",
    ),
    "huong_di_con_cai": (
        "ngồi cùng con lập lịch học", "khen đúng cố gắng của con", "chọn sách hay cùng đọc",
        "hỏi cảm nhận con về môn học", "xây góc tự học thật gọn",
    ),
    "hoi_phuc_nang_luong": (
        "ngủ sớm thêm nửa tiếng", "đi bộ thả lỏng ngoài trời", "nấu bữa ăn ấm nhẹ bụng",
        "dọn gọn bàn làm việc", "tắt thông báo từ chín giờ tối",
    ),
}

# Gợi ý Kỳ Môn đa dạng (8 khung/thẻ, có dệt sao {tinh}).
_KM_EL_FRAMES: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Quay bàn gặp khách về phía {dir}: {mon_phrase}, lại {than_phrase} nên trao đổi dễ xuôi.",
        "Tận dụng trục {dir} — nơi hội {mon_phrase} cùng thế {than_phrase} — phác thảo ý tưởng chào hàng.",
        "Đặt cuộc gọi đối tác hướng {dir}, mượn nét {mon_phrase} và sao {tinh} tạo sự tin cậy.",
        "Soi rõ số liệu trước khi bàn ở phương {dir}, chỗ {mon_phrase} kề {than_phrase} rất gọn.",
        "Mở luồng kết nối cung {dir} ({mon_phrase}, {tinh}), giữ đối thoại nhẹ mà sâu.",
        "Ghế trao đổi chính kê nghiêng {dir}: vừa đón {than_phrase}, vừa giữ nét {mon_phrase}.",
        "Thử gửi bản đề xuất đầu ngày theo trục {dir} để cộng hưởng {tinh} và {mon_phrase}.",
        "Hẹn buổi khảo sát nhỏ quanh góc {dir} — {than_phrase} nâng đỡ, {mon_phrase} thuận bước.",
    ),
    "doi_viec": (
        "Tìm hiểu cơ hội nghề nghiêng về góc {dir}: {mon_phrase} đi đôi {than_phrase}.",
        "Ưu tiên cà phê hỏi thăm đồng nghiệp phía {dir}, vừa {mon_phrase} vừa {tinh}.",
        "Sắp góc viết hồ sơ hướng {dir} — khí {mon_phrase}, thêm điểm {than_phrase}.",
        "Rà tin tuyển dụng trục {dir} nơi hội {mon_phrase} và sao {tinh}.",
        "Để tâm gợi ý từ vùng {dir} ({mon_phrase}, {than_phrase}) cho chặng kế tiếp.",
        "Thử liên hệ người cố vấn phía {dir}, nhịp {than_phrase} giúp câu chuyện thẳng thắn.",
        "Bàn phỏng vấn trực tuyến quay về {dir} đón ánh {tinh} và nét {mon_phrase}.",
        "Khảo sát môi trường làm việc theo tuyến {dir}: {than_phrase} rõ, {mon_phrase} êm.",
    ),
    "giu_an_toan_tien": (
        "Cất gọn giấy tờ tài chính về góc {dir}: mang sắc {mon_phrase} lẫn {than_phrase}.",
        "Bàn chuyện chi tiêu gia đình xoay phía {dir} cho êm ({mon_phrase}, {tinh}).",
        "Kê ngăn hồ sơ sổ sách phía {dir}, mượn sự {mon_phrase} kèm {than_phrase} giữ lòng vững.",
        "Mười phút kiểm sao kê quay mặt hướng {dir} ({mon_phrase} nối {tinh}).",
        "Giữ quyết định rót vốn kín kẽ vùng {dir}: thế {mon_phrase} đi cùng {than_phrase}.",
        "Khóa lại bảng dự phòng tại bàn góc {dir} nhờ {than_phrase} kết hợp {tinh}.",
        "Lưu trữ hóa đơn quan trọng ở ngăn {dir}, để {mon_phrase} bảo toàn nhịp đều.",
        "Soát phụ lục hợp đồng xoay nhẹ sang {dir}: có {tinh} giúp mắt tinh tường.",
    ),
    "go_khuc_mac_tinh_cam": (
        "Chọn quán nhỏ ấm phía {dir} ngồi lại: chỗ đó {mon_phrase} lại {than_phrase}.",
        "Rủ nhau dạo bộ tuyến {dir}, nhờ nhịp {mon_phrase} và {tinh} dễ mở lòng.",
        "Sắp tối nói chuyện riêng hướng {dir}: không khí {mon_phrase}, điểm tựa {than_phrase}.",
        "Viết điều muốn gửi gắm tại góc {dir} ({mon_phrase}, {tinh}) cho giọng dịu.",
        "Lắng nghe trọn hai phía phương {dir}, để {mon_phrase} cùng {than_phrase} làm mềm lời.",
        "Đặt bó hoa nhỏ hay đèn ấm ở phía {dir}: {than_phrase} giúp không gian thân gần.",
        "Ngồi cạnh nhau nhìn về {dir} — có {tinh} soi rõ, bớt suy đoán xa.",
        "Mở tin nhắn hòa giải lúc quay hướng {dir}, giữ nét {mon_phrase} hiền hòa.",
    ),
    "huong_di_con_cai": (
        "Thử kê bàn tự học của con nhìn phía {dir}: vừa {mon_phrase} lại {than_phrase}.",
        "Rủ con đọc truyện khám phá góc {dir} ({mon_phrase} đi kèm {tinh}).",
        "Khích lệ con đặt câu hỏi sáng quanh trục {dir}: chỗ {mon_phrase} lẫn {than_phrase}.",
        "Giữ khung học tối ngăn nắp phía {dir} — {mon_phrase}, thêm ánh {tinh}.",
        "Đồng hành thủ thỉ cùng con hướng {dir} ({mon_phrase}, {than_phrase}) dễ sẻ chia.",
        "Treo thời gian biểu nhẹ nhàng ở mảng tường {dir} để {than_phrase} giữ nếp.",
        "Dựng kệ sách nhỏ phía {dir}: {tinh} khơi tò mò, {mon_phrase} giúp tập trung.",
        "Cùng con vẽ ước mơ bên cửa {dir}, nhịp {than_phrase} lẫn {mon_phrase} rất ấm.",
    ),
    "hoi_phuc_nang_luong": (
        "Trải thảm thở chậm mảng sáng phía {dir}: nhịp {mon_phrase} cộng {than_phrase}.",
        "Góc nghỉ buổi chiều xoay về {dir} đón khí {mon_phrase} và nét {tinh}.",
        "Chợp mắt trưa yên tĩnh hướng {dir}, nhờ {mon_phrase} kề {than_phrase} dịu đầu.",
        "Dọn thoáng kệ sách phía {dir} ({mon_phrase}, {tinh}) cho mắt thư giãn.",
        "Pha ly trà ấm cạnh cửa {dir}: {mon_phrase}, lại {than_phrase} rất êm ái.",
        "Đặt chậu cây xanh gần góc {dir} — {than_phrase} dịu tâm, {tinh} sáng lòng.",
        "Thả lỏng vai gáy quay về phía {dir}: {tinh} hỗ trợ giấc sâu hơn.",
        "Nghe bản nhạc không lời ngồi sát mảng {dir} ({mon_phrase} nuôi sinh khí).",
    ),
}

# Chủ đề Năm Cá Nhân 1..9 riêng biệt hoàn toàn theo từng thẻ (không còn tiền tố lặp).
_TS_PY_THEME: dict[str, dict[int, str]] = {
    "mo_rong_lam_an": {
        1: "Khởi động {y} bằng mã số 1: gieo thử đúng một dự án mũi nhọn.",
        2: "Năm {y} gọi số 2: kết nối đối tác tin cậy chia sẻ nguồn lực.",
        3: "Trong {y}, sóng số 3 bật ý tưởng truyền thông bán hàng sinh động.",
        4: "Chu kỳ {y} số 4 tập trung khóa quy trình nền móng chắc bền.",
        5: "Đà {y} mang số 5 mở rộng thử nghiệm thị trường mới linh hoạt.",
        6: "Giai đoạn {y} số 6 chăm sóc kỹ khách cũ dựng uy tín bền.",
        7: "Suốt {y}, nhịp số 7 khuyên nghiên cứu sâu trước khi rót vốn.",
        8: "Tiến trình {y} số 8 thuận tối ưu biên lợi nhuận đường dài.",
        9: "Chặng {y} số 9 nên dọn gọn mảng cũ không còn hiệu quả.",
    },
    "doi_viec": {
        1: "Sức bật số 1 năm {y} ủng hộ bước sang vai trò tự chủ.",
        2: "Nhờ số 2 trong {y}, hãy hâm nóng mạng lưới đồng nghiệp cũ.",
        3: "Sắc màu số 3 năm {y} hợp việc sáng tạo và thuyết trình.",
        4: "Nền số 4 suốt {y} thiên về rèn sâu nghề tại chỗ vững.",
        5: "Làn gió số 5 năm {y} dễ mở cánh cửa chuyển ngành mới.",
        6: "Với số 6 năm {y}, cân nhắc nơi làm cân bằng mái ấm.",
        7: "Nhịp số 7 của {y} quá đẹp để học thêm chứng chỉ mới.",
        8: "Hướng số 8 trong {y} nhắm bậc quản lý và thu nhập rõ.",
        9: "Cửa số 9 năm {y} khép lại vai trò cũ đã thấm mệt.",
    },
    "giu_an_toan_tien": {
        1: "Mốc {y} số 1 gợi lập tài khoản tiết kiệm mục tiêu mới.",
        2: "Ở {y}, bài học số 2 nhắc minh bạch giấy tờ góp chung.",
        3: "Qua {y} số 3, tiết chế nhẹ khoản mua sắm theo cảm hứng.",
        4: "Vững như số 4 năm {y}: đều đặn gửi tích lũy hàng tháng.",
        5: "Lưu ý số 5 năm {y}: chừa ví dự phòng cho việc bất ngờ.",
        6: "Tới {y} số 6, dồn ưu tiên ngân sách chăm lo nhà cửa.",
        7: "Cùng số 7 trong {y}, soi kỹ bảng số trước mọi quyết chi.",
        8: "Cơ hội số 8 năm {y} hợp sắp xếp lại kỳ hạn trả nợ.",
        9: "Cuối vòng số 9 năm {y}, thanh lý đồ dư thu hồi tiền mặt.",
    },
    "go_khuc_mac_tinh_cam": {
        1: "Bài học {y} số 1: bày tỏ mong muốn thật bằng giọng êm.",
        2: "Số 2 năm {y} mở nghệ thuật lắng nghe nhường nhau nhịp thở.",
        3: "Nét vui số 3 trong {y} dễ sưởi ấm lại cuộc trò chuyện.",
        4: "Lòng tin {y} số 4 xây từ những cam kết nhỏ giữ lời.",
        5: "Hơi thở số 5 năm {y} hợp đổi cảnh hẹn hò thoáng nhẹ.",
        6: "Ưu tiên số 6 của {y} dành trọn sự ân cần cho gia đình.",
        7: "Tĩnh tại số 7 năm {y}: thấu hiểu lặng lẽ thay vì cãi dài.",
        8: "Cân đối số 8 trong {y}: chia đều giờ làm và giờ thương.",
        9: "Nhẹ lòng số 9 năm {y}: bỏ qua lỗi cũ cho hai bên thanh thản.",
    },
    "huong_di_con_cai": {
        1: "Tinh thần {y} số 1 để con tập tự chọn mục tiêu học.",
        2: "Dịu dàng số 2 năm {y} làm bạn đồng hành kiên nhẫn bên con.",
        3: "Năng lượng {y} số 3 nuôi dưỡng khiếu kể chuyện và mỹ thuật.",
        4: "Khuôn nếp số 4 suốt {y} giữ đều giờ ngủ học mỗi tối.",
        5: "Bước chân {y} số 5 hợp cho con trải nghiệm thực tế ngoài lớp.",
        6: "Hơi ấm số 6 năm {y} vun bữa cơm nhà rộn tiếng cười.",
        7: "Chiều sâu {y} số 7 khuyến khích những câu hỏi khám phá hay.",
        8: "Thực tế số 8 trong {y}: tập con quản lý tiền tiêu vặt.",
        9: "Nhân ái số 9 năm {y} dạy con san sẻ và biết cảm thông.",
    },
    "hoi_phuc_nang_luong": {
        1: "Sáng tạo số 1 năm {y}: dựng thói quen vận động buổi sớm.",
        2: "Nhu cầu số 2 của {y}: đặt giấc ngủ sâu lên hàng đầu.",
        3: "Màu sắc số 3 trong {y}: nạp hứng qua vẽ hay đàn hát.",
        4: "Đều đặn số 4 năm {y}: ăn nghỉ đúng giờ bớt thức khuya.",
        5: "Khoảng mở số 5 suốt {y}: trốn phố cuối tuần gần cỏ cây.",
        6: "Ấm áp số 6 năm {y}: tự tay nấu bữa ngon chăm thân.",
        7: "Tĩnh lặng số 7 của {y}: dành tối yên đọc vài trang sách.",
        8: "Điều tiết số 8 năm {y}: cân bằng giờ làm tránh quá sức.",
        9: "Buông nhẹ số 9 trong {y}: gác bớt việc thừa cho vai nhẹ.",
    },
}

_NAME_HARMONY_COPY: dict[str, dict[str, tuple[str, str, str]]] = {
    "hoa_nhip": {
        "mo_rong_lam_an": (
            "Cách gọi hiện tại đồng pha nền gốc, tạo uy tín liền mạch.",
            "Tên quen dùng khớp hẳn hướng đi, khách nghe thấy rất tin.",
            "Nhịp tên thống nhất giúp thương hiệu cá nhân bật rõ hơn.",
        ),
        "doi_viec": (
            "Tên quen dùng hợp đích đến, dễ ghi điểm vòng phỏng vấn.",
            "Âm tên hài hòa năng lực, tự tin bước vào đội ngũ mới.",
            "Cách xưng hô nhất quán làm hồ sơ nghề nghiệp sáng gọn.",
        ),
        "giu_an_toan_tien": (
            "Âm tên ổn định nâng thái độ điềm đạm khi thương lượng.",
            "Nhịp tên cân bằng giúp kiềm tốt quyết định chi nóng vội.",
            "Gốc tên đồng pha nhắc bạn giữ kế hoạch tích lũy dài.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Nhịp tên thuận nhau giúp câu mở đầu tự nhiên tin cậy.",
            "Âm điệu tên dịu hòa hỗ trợ gỡ nút thật êm ái.",
            "Tên đồng nhịp tạo cảm giác chân thành ngay khi cất lời.",
        ),
        "huong_di_con_cai": (
            "Sự nhất quán nơi tên gợi gương sống thẳng thắn cho con.",
            "Nhịp tên đồng điệu nuôi bầu không khí ấm áp quanh nhà.",
            "Nền tên hòa hợp giúp cha mẹ giữ lời hứa rất vững.",
        ),
        "hoi_phuc_nang_luong": (
            "Tên và gốc hòa hợp, nội tâm đỡ giằng co mệt mỏi.",
            "Âm tên êm tai giữ tâm thế nhẹ ngay giữa ngày bận.",
            "Nhịp tên thuận chiều giúp buông lo nhanh trước giấc ngủ.",
        ),
    },
    "lech_nhip": {
        "mo_rong_lam_an": (
            "Tên thường gọi bổ trợ góc lạ, tiện xoay cách chào khách.",
            "Hai nhịp tên bù nhau, cứ thử thông điệp tiếp thị linh hoạt.",
            "Sắc thái tên phụ mang nét tươi, dễ mở thêm tệp mới.",
        ),
        "doi_viec": (
            "Sắc thái tên hiện tại tươi mới, hợp thử sang mảng khác.",
            "Hai âm tên tạo lực bật chuyển mình sang vai trò rộng.",
            "Nét tên phụ giúp CV nổi bật góc nhìn khác biệt.",
        ),
        "giu_an_toan_tien": (
            "Hai nhịp tên khác nhẹ, càng nhắc giữ nguyên tắc ví rõ.",
            "Độ lệch tên gợi rà kỹ số liệu trước khi chi khoản lớn.",
            "Sắc tên đôi khi kéo hứng mua, chốt trần tuần sẽ yên.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Độ bù trừ giữa hai tên giúp dễ hiểu góc nhìn đối phương.",
            "Hai sắc tên đối thoại nhau như bài tập lắng nghe kiên nhẫn.",
            "Khác nhịp tên nhắc nói thật rõ ý tránh hiểu lệch nhẹ.",
        ),
        "huong_di_con_cai": (
            "Màu tên linh hoạt nhắc thay đổi cách khen mỗi giai đoạn.",
            "Hai nhịp tên gợi mở cả kỷ luật lẫn khoảng chơi sáng tạo.",
            "Sắc thái bù trừ hỗ trợ đồng hành đa dạng cùng cá tính con.",
        ),
        "hoi_phuc_nang_luong": (
            "Ôm hai sắc thái tên dễ hao tâm, nhớ chừa giờ nghỉ tĩnh.",
            "Khác nhịp tên đôi lúc gây phân tâm, giảm đa nhiệm buổi tối.",
            "Tên phụ năng động nhắc giữ lại góc yên tĩnh mỗi sáng.",
        ),
    },
    "don_ban": {
        "mo_rong_lam_an": (
            "Giữ nguyên tên gốc mộc mạc, phát huy chữ tín trực tiếp.",
            "Không tách tên phụ, bám sát giá trị cốt lõi sẵn có.",
            "Một nhịp tên thuần giúp thông điệp bán hàng giản dị rõ.",
        ),
        "doi_viec": (
            "Không tách tên phụ, kể câu chuyện nghề giản dị chân thật.",
            "Một tên gốc duy nhất tạo cảm giác vững chãi đáng tin.",
            "Nhịp tên gọn gàng hợp phỏng vấn nhấn vào thành quả thật.",
        ),
        "giu_an_toan_tien": (
            "Lớp tên để gọn gàng, mọi khoản chi bám thẳng số liệu.",
            "Không pha tên phụ, giữ kỷ luật ngân sách cực kỳ sáng rõ.",
            "Một nhịp tên thuần nhắc ưu tiên kênh tích lũy minh bạch.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Chưa có tên phụ đối chiếu, sự mộc mạc chân thành thắng tất.",
            "Giữ tên gốc đơn sơ, đối thoại thẳng lòng sẽ dễ êm.",
            "Nhịp tên gọn nhắc nói bằng giọng giản dị ít vòng vo.",
        ),
        "huong_di_con_cai": (
            "Nhịp tên giản dị, quý nhất vẫn là thời gian nghe con kể.",
            "Không thêm lớp tên phụ, cứ làm điểm tựa bình dị bên con.",
            "Một nhịp tên thuần nuôi sự gần gũi ấm áp mỗi tối.",
        ),
        "hoi_phuc_nang_luong": (
            "Bỏ nhẹ chuyện tên gọi, dõi theo hơi thở và giấc ngủ thật.",
            "Giữ mộc mạc tối giản giúp tinh thần đỡ mang vác thừa.",
            "Một nhịp tên gọn nhắc chăm sóc cơ thể từ điều cơ bản.",
        ),
    },
}

_VERDICT_PLAIN: dict[str, dict[str, tuple[str, str, str]]] = {
    "thuận": {
        "mo_rong_lam_an": ("đường gió nâng đỡ", "thuận mở nhánh nhỏ", "lực đẩy khá sáng"),
        "doi_viec": ("khí vận thuận mở", "dễ gặp cửa hợp", "đón thử thách êm"),
        "giu_an_toan_tien": ("nguồn lực sáng sủa", "thuận gom quỹ dày", "dòng thu dễ ổn"),
        "go_khuc_mac_tinh_cam": ("khí hòa hợp ấm", "cảm xúc êm thuận", "dễ mở lời nối"),
        "huong_di_con_cai": ("năng lượng ấm nâng", "thuận khơi niềm vui", "đà học khá thoáng"),
        "hoi_phuc_nang_luong": ("thể lực hồi nhanh", "dễ nạp sức bền", "nhịp thân tươi nhẹ"),
    },
    "hỗn tạp": {
        "mo_rong_lam_an": ("thuận khó đan xen", "bung vừa tầm sức", "lẫn điểm cần gọt"),
        "doi_viec": ("cửa mở kèm lọc", "nửa thuận nửa thách", "xét kỹ từng bên"),
        "giu_an_toan_tien": ("cơ hội kèm biến", "chia tầng giữ vốn", "dễ kiếm dễ hao"),
        "go_khuc_mac_tinh_cam": ("gần xa đan xen", "chậm rãi thấu cảm", "đừng vội phán xét"),
        "huong_di_con_cai": ("dễ thích rồi chán", "kiên nhẫn dắt nhịp", "hứng thú lên xuống"),
        "hoi_phuc_nang_luong": ("theo sát giấc ngủ", "lên xuống theo nghỉ", "tránh thức quá khuya"),
    },
    "thử thách": {
        "mo_rong_lam_an": ("áp lực tăng nhẹ", "bước chậm giữ nền", "cạnh tranh rõ hơn"),
        "doi_viec": ("ngoài có ma sát", "chuẩn bị đường lui", "giữ đệm an toàn"),
        "giu_an_toan_tien": ("dễ phát sinh lạ", "phòng thủ trước hết", "giữ chặt biên chi"),
        "go_khuc_mac_tinh_cam": ("nhạy cảm cao hơn", "chọn lời mềm mại", "giữ giọng thật chậm"),
        "huong_di_con_cai": ("giảm kỳ vọng cứng", "san sẻ áp bài", "bớt thúc ép điểm"),
        "hoi_phuc_nang_luong": ("hao sức âm ỉ", "chèn giờ nghỉ ngắn", "ưu tiên ngủ bù"),
    },
    "trung": {
        "mo_rong_lam_an": ("nền phẳng ổn định", "tự chủ chọn nhịp", "không vội mà chắc"),
        "doi_viec": ("khí trung hòa êm", "thong thả cân nhắc", "tự do so sánh"),
        "giu_an_toan_tien": ("dòng tiền đi ngang", "hợp rèn tiết kiệm", "bình ổn đều đặn"),
        "go_khuc_mac_tinh_cam": ("tâm thế cân bằng", "dễ đối thoại hiền", "lòng dịu ổn định"),
        "huong_di_con_cai": ("nếp nhà yên ả", "dễ uốn tự giác", "nền sinh hoạt êm"),
        "hoi_phuc_nang_luong": ("thể trạng cân bằng", "vận động nhẹ chiều", "duy trì lịch đều"),
    },
}

_TT_SHORT_PLAIN: dict[str, str] = {
    "Tỷ Kiên": "tự chủ",
    "Kiếp Tài": "chia sẻ lực",
    "Thực Thần": "bền sáng tạo",
    "Thương Quan": "bứt phá mới",
    "Chính Tài": "gom thu đều",
    "Thiên Tài": "cơ hội linh hoạt",
    "Chính Quan": "nền kỷ luật",
    "Thất Sát": "thử sức cao",
    "Chính Ấn": "chỗ dựa học hỏi",
    "Thiên Ấn": "chiều sâu riêng",
}

_MOVING_STEP_PLAIN: dict[int, str] = {
    1: "nấc khởi đầu",
    2: "nấc nền trong",
    3: "nấc giao thời",
    4: "nấc mở ngoài",
    5: "nấc cầm trịch",
    6: "nấc khép vòng",
}

_COMPAT_PHRASES: dict[str, tuple[str, str, str]] = {
    "binh_hoa": (
        "Nhịp ngày hòa tuổi nên đầu óc nhẹ.",
        "Hôm đó khá thuận khí riêng, dễ gặp chuyện êm.",
        "Không vướng xung tuổi, cứ làm gọn gàng.",
    ),
    "luc_xung_chi": (
        "Có chút xung nhẹ tuổi, chọn việc gọn nhẹ thôi.",
        "Khí ngày hơi chệch tuổi, nhớ chừa biên an toàn.",
        "Hơi ngược nhịp tuổi, lùi hẹn quá gấp nếu cần.",
    ),
    "thien_khac_dia_xung": (
        "Ngày khá gắt với tuổi, ưu tiên khâu kiểm tra.",
        "Lực ngày ngược tuổi rõ, giữ quyết định sang hôm kế.",
        "Hơi khắc nhịp riêng, tránh cam kết miệng vội.",
    ),
}

_PM_PLAIN: dict[int, str] = {
    1: "tháng cá nhân 1 hợp gieo ý nhỏ",
    2: "tháng cá nhân 2 chuộng lắng nghe",
    3: "tháng cá nhân 3 bật sáng giao tiếp",
    4: "tháng cá nhân 4 cần nền nếp rõ",
    5: "tháng cá nhân 5 mở cửa linh hoạt",
    6: "tháng cá nhân 6 nghiêng về gia đình",
    7: "tháng cá nhân 7 hợp rà soát sâu",
    8: "tháng cá nhân 8 nhắm kết quả gọn",
    9: "tháng cá nhân 9 nên buông việc thừa",
}

_LP_PLAIN: dict[int, str] = {
    1: "gốc tiên phong",
    2: "gốc hòa giải",
    3: "gốc biểu đạt",
    4: "gốc vững chắc",
    5: "gốc trải nghiệm",
    6: "gốc chăm sóc",
    7: "gốc chiêm nghiệm",
    8: "gốc điều phối",
    9: "gốc sẻ chia",
    11: "gốc trực giác sáng",
    22: "gốc kiến tạo lớn",
    33: "gốc nâng đỡ rộng",
}


def _strip_cjk(text: str) -> str:
    cleaned = _CJK_RE.sub("", unicodedata.normalize("NFC", str(text or "")))
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _year_can_chi(year: int) -> str:
    """Tính Can–Chi năm theo 60 Hoa Giáp (0 bom đồng hồ, chạy đúng mọi năm)."""
    return f"{_STEMS[(year - 4) % 10]} {_BRANCHES[(year - 4) % 12]}"


def _lap_xuan_local(year: int, tz_name: str) -> datetime:
    tz = ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    for so_tiet, dt in tiet_khi_trong_nam(year):
        if so_tiet == LAP_XUAN:
            return dt.astimezone(tz)
    return datetime(year, 2, 4, 0, 0, tzinfo=tz)


def _parse_as_of(as_of_iso: str | None, tz_name: str) -> datetime:
    tz = ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    if not as_of_iso or not str(as_of_iso).strip():
        return datetime.now(tz)
    raw = str(as_of_iso).strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        d = date.fromisoformat(raw)
        return datetime(d.year, d.month, d.day, 9, 0, 0, tzinfo=tz)
    dt = datetime.fromisoformat(raw)
    return dt.replace(tzinfo=tz) if dt.tzinfo is None else dt.astimezone(tz)


def _parse_birth_datetime(raw: str | None) -> tuple[str | None, date | None]:
    if not raw or not str(raw).strip():
        return None, None
    s = str(raw).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            d = date.fromisoformat(s)
            return f"{d.isoformat()}T12:00:00", d
        except ValueError:
            return None, None
    norm = s.replace(" ", "T")
    if norm.endswith("Z"):
        norm = norm[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(norm)
    except ValueError:
        return None, None
    naive = dt.replace(tzinfo=None)
    return naive.isoformat(timespec="seconds"), naive.date()


def _normalize_gender(gender: str | None) -> tuple[str, bool]:
    g = unicodedata.normalize("NFC", str(gender or "")).strip().casefold()
    if g in ("nữ", "nu", "f", "female"):
        return "nữ", True
    if g in ("nam", "m", "male"):
        return "nam", True
    return "nam", False


@lru_cache(maxsize=1)
def _load_verified_pd_sources() -> dict[str, list[dict[str, str]]]:
    """Đọc fail-closed `manifest.json["public_domain"] is True` cho từng môn."""
    by_engine: dict[str, list[dict[str, str]]] = {}
    for engine_key, book_id in _CANDIDATE_SOURCE_BOOKS:
        manifest_path = _RESTORED_BOOKS_DIR / book_id / "manifest.json"
        try:
            if not manifest_path.is_file():
                continue
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if data.get("public_domain") is not True:
            continue
        title = _strip_cjk(data.get("title_vi") or data.get("title") or book_id)
        by_engine.setdefault(engine_key, []).append({"book_id": book_id, "title_vi": title})
    return by_engine


@lru_cache(maxsize=64)
def _cached_ky_mon_snapshot(
    year: int, month: int, day: int, hour: int, minute: int
) -> tuple[dict[str, Any], tuple[dict[str, str], ...]]:
    """Cache bàn Kỳ Môn theo mốc thời gian hỏi (KHÔNG chứa bất kỳ PII nào)."""
    km = cast_ky_mon(year, month, day, hour, minute, method="chabu")
    bai_cuc = km.get("bai_cuc") or {}
    mon_by_cung = {c["cung_vn"]: c for c in (km.get("mon") or []) if isinstance(c, dict)}
    tinh_by_cung = {c["cung_vn"]: c for c in (km.get("tinh") or []) if isinstance(c, dict)}
    than_by_cung = {c["cung_vn"]: c for c in (km.get("than") or []) if isinstance(c, dict)}

    cells: list[dict[str, str]] = []
    for cung_vn, m in mon_by_cung.items():
        ti = tinh_by_cung.get(cung_vn, {})
        th = than_by_cung.get(cung_vn, {})
        cells.append(
            {
                "cung": _strip_cjk(cung_vn),
                "direction": _strip_cjk(m.get("direction", "")),
                "mon": _strip_cjk(m.get("mon_vn", "")),
                "mon_element": _strip_cjk(m.get("ngu_hanh", "")).lower(),
                "tinh": _strip_cjk(ti.get("tinh_vn", "")),
                "than": _strip_cjk(th.get("than_vn", "")),
            }
        )
    meta = {
        "method": "chabu",
        "duong_am": _strip_cjk(bai_cuc.get("duong_am", "")),
        "cuc_so": bai_cuc.get("cuc_so"),
        "nguyen": _strip_cjk(bai_cuc.get("nguyen", "")),
        "tiet_khi_vn": _strip_cjk(km.get("tiet_khi_vn", "")),
    }
    return meta, tuple(cells)


def _extract_trach_nhat(
    as_of_date_iso: str, birth_year: int | None, tz_name: str
) -> dict[str, Any]:
    tn = scan_trach_nhat_range(as_of_date_iso, days=7, timezone=tz_name, birth_year=birth_year)
    items = tn.get("items") or []
    best = max(items, key=lambda x: (int(x.get("summary_score", 0)), -len(x.get("flags_ky") or [])))
    avoid = min(items, key=lambda x: (int(x.get("summary_score", 0)), -len(x.get("flags_ky") or [])))

    # Sanitise owner_compatibility để Zero-PII (loại bỏ hoàn toàn năm sinh thô).
    owner_raw = best.get("owner_compatibility") or {}
    compat_loai = str(owner_raw.get("loai") or "")
    compat_map = {
        "binh_hoa": "Hòa nhịp với tuổi bản mệnh",
        "luc_xung_chi": "Có điểm xung nhẹ với tuổi, nên ưu tiên việc gọn",
        "thien_khac_dia_xung": "Nhịp ngày đối ngược tuổi, nên chọn thêm ngày êm khác nếu việc lớn",
    }
    compat_note = compat_map.get(compat_loai) if birth_year is not None else None

    return {
        "window_days": tn.get("days", 7),
        "best_day": {
            "date": best["date"],
            "lunar_label": best["lunar"]["label"],
            "can_chi_day": _strip_cjk(best["can_chi"]["day"]),
            "truc": _strip_cjk(best["truc"]["ten"]),
            "hoang_dao": bool(best["hoang_hac"]["is_hoang_dao"]),
            "hoang_hac_ten": _strip_cjk(best["hoang_hac"]["ten"]),
            "tu": _strip_cjk(best["nhi_thap_bat_tu"]["ten_day_du"]),
            "score": int(best["summary_score"]),
            "flags_ky_count": len(best.get("flags_ky") or []),
            "compat_loai": compat_loai if birth_year is not None else "",
            "compat_note": compat_note,
        },
        "avoid_day": {
            "date": avoid["date"],
            "lunar_label": avoid["lunar"]["label"],
            "can_chi_day": _strip_cjk(avoid["can_chi"]["day"]),
            "truc": _strip_cjk(avoid["truc"]["ten"]),
            "flags_ky_count": len(avoid.get("flags_ky") or []),
            "score": int(avoid["summary_score"]),
        },
    }


def _extract_ky_mon(card_id: str, as_of_dt: datetime) -> dict[str, Any]:
    meta, cells = _cached_ky_mon_snapshot(
        as_of_dt.year, as_of_dt.month, as_of_dt.day, as_of_dt.hour, as_of_dt.minute
    )
    prefs = _KM_PREFS[card_id]

    def _score(cell: dict[str, str]) -> tuple[int, int, str]:
        s = (
            prefs["mon"].get(cell["mon"], 0)
            + prefs["than"].get(cell["than"], 0)
            + prefs["tinh"].get(cell["tinh"], 0)
        )
        return (s, 1 if cell["mon"] in ("Khai", "Sinh", "Hưu") else 0, cell["direction"])

    chosen = max(cells, key=_score)
    mon_name = chosen["mon"]
    than_name = chosen["than"]
    return {
        **meta,
        "best_cung": chosen["cung"],
        "best_direction": chosen["direction"],
        "mon": mon_name,
        "mon_friendly": _MON_FRIENDLY.get(mon_name, "giữ nhịp đều"),
        "tinh": chosen["tinh"],
        "than": than_name,
        "than_friendly": _THAN_FRIENDLY.get(than_name, "quan sát tỉnh táo"),
    }


def _extract_mai_hoa(as_of_dt: datetime, tz_name: str) -> dict[str, Any]:
    mh = cast_mai_hoa_hourly(as_of_dt.isoformat(timespec="seconds"), timezone=tz_name)
    td = mh.get("the_dung_relation") or {}
    kv = mh.get("khong_vong") or {}
    return {
        "chanh": _strip_cjk((mh.get("chanh") or {}).get("name_vi", "")),
        "ho": _strip_cjk((mh.get("ho") or {}).get("name_vi", "")),
        "bien": _strip_cjk((mh.get("bien") or {}).get("name_vi", "")),
        "moving_line": int(mh.get("moving_line") or 1),
        "the_dung_code": str(td.get("code") or "bi_hoa"),
        "hour_in_void": bool(kv.get("hour_in_void")),
    }


def _extract_luu_nguyet(
    birth_dt_str: str | None,
    gender_norm: str,
    has_gender: bool,
    ref_year: int,
    tz_name: str,
) -> dict[str, Any]:
    ref_cc = _year_can_chi(ref_year)
    if not birth_dt_str:
        pillar = compute_luu_nien_pillar_by_year(ref_year)
        months_raw = _compute_luu_nguyet(pillar["stem"], ref_year)
        favorable = months_raw[0] if months_raw else {"month_index": 1, "stem": "", "branch": "", "tiet_khi": ""}
        slow = months_raw[5] if len(months_raw) > 5 else favorable
        return {
            "personalized": False,
            "reference_year": ref_year,
            "year_can_chi": ref_cc,
            "overall_verdict": "trung",
            "dung_element": "",
            "day_element": "",
            "thap_than_year": "",
            "favorable_months": [
                {
                    "month_index": int(favorable["month_index"]),
                    "can_chi": f"{favorable['stem']} {favorable['branch']}".strip(),
                    "tiet_khi": _strip_cjk(favorable.get("tiet_khi", "")),
                }
            ],
            "slow_months": [
                {
                    "month_index": int(slow["month_index"]),
                    "can_chi": f"{slow['stem']} {slow['branch']}".strip(),
                    "tiet_khi": _strip_cjk(slow.get("tiet_khi", "")),
                }
            ],
            "note_vi": "Chưa có ngày giờ sinh nên phần tháng chỉ dựng khung lịch tiết khí chung của năm.",
        }

    bt = cast_bat_tu(birth_datetime_local=birth_dt_str, timezone=tz_name, gender=gender_norm)
    ln = analyze_luu_nien(bt, target_year=ref_year, timezone=tz_name, include_luu_nguyet=True)
    luu_nien = ln.get("luu_nien") or {}
    dung_el = str((bt.get("dung_than") or {}).get("dung_than_element") or "").lower()
    dm_el = str(((bt.get("tu_tru") or {}).get("day_master") or {}).get("element") or "").lower()
    raw_verdict = str((ln.get("overall_verdict") or {}).get("verdict") or "trung").strip().lower()
    if raw_verdict not in _VERDICT_PLAIN:
        raw_verdict = "trung"

    months = ln.get("luu_nguyet") or []
    thuan = [m for m in months if m.get("verdict") == "thuận"]
    thu_thach = [m for m in months if m.get("verdict") == "thử thách"]
    if not thuan and months:
        thuan = [m for m in months if m.get("verdict") == "trung"][:2] or months[:1]
    if not thu_thach and months:
        thu_thach = [m for m in months if m.get("verdict") == "hỗn tạp"][:1] or months[-1:]

    def _pack_m(m: dict[str, Any]) -> dict[str, Any]:
        return {
            "month_index": int(m["month_index"]),
            "month_solar": int(m["month_solar"]),
            "can_chi": f"{m['stem']} {m['branch']}".strip(),
            "tiet_khi": _strip_cjk(m.get("tiet_khi", "")),
            "thap_than": _strip_cjk(m.get("thap_than", "")),
        }

    return {
        "personalized": True,
        "has_gender_input": has_gender,
        "reference_year": ref_year,
        "year_can_chi": ref_cc,
        "stem_element": str(luu_nien.get("stem_element") or "").lower(),
        "branch_element": str(luu_nien.get("branch_element") or "").lower(),
        "overall_verdict": raw_verdict,
        "dung_element": dung_el,
        "day_element": dm_el,
        "thap_than_year": _strip_cjk(luu_nien.get("thap_than_vs_dm", "")),
        "favorable_months": [_pack_m(m) for m in thuan[:2]],
        "slow_months": [_pack_m(m) for m in thu_thach[:2]],
        "note_vi": f"Đã đối chiếu 12 tháng tiết khí năm {ref_year} ({ref_cc}) với nhịp năng lượng riêng.",
    }


def _extract_than_so(
    birth_date: date | None,
    full_birth_name: str | None,
    current_name: str | None,
    ref_year: int,
    as_of_dt: datetime,
    lap_xuan_dt: datetime,
) -> dict[str, Any]:
    lap_xuan_label = lap_xuan_dt.strftime("%d/%m/%Y")
    before_lx = as_of_dt < lap_xuan_dt
    boundary_phrase = (
        f"Năm Cá Nhân dương lịch đổi từ 01/01/{ref_year}, còn lịch tiết khí phải qua Lập Xuân {lap_xuan_label} mới chuyển trọn sang {_year_can_chi(ref_year)}."
    )
    if before_lx and as_of_dt.year == ref_year:
        as_of_solar_year = nam_lap_xuan(as_of_dt)
        boundary_phrase += (
            f" Hôm nay vẫn ở trước Lập Xuân nên nhịp tiết khí hiện tại còn vương {_year_can_chi(as_of_solar_year)}."
        )

    if birth_date is None:
        return {
            "available": False,
            "personal_year": None,
            "personal_month": None,
            "life_path": None,
            "name_harmony": "don_ban",
            "has_current_name": False,
            "boundary_bridge_note": boundary_phrase,
        }

    clean_birth_name = unicodedata.normalize("NFC", str(full_birth_name or "")).strip()
    clean_current_name = unicodedata.normalize("NFC", str(current_name or "")).strip()

    if clean_birth_name:
        ts = cast_than_so(
            clean_birth_name,
            birth_date.isoformat(),
            target_year=ref_year,
            target_month=as_of_dt.month,
            target_day=as_of_dt.day,
            current_name=clean_current_name or None,
            as_of=as_of_dt.date().isoformat(),
            include_chaldean=False,
        )
        py_val = int(ts["cycles"]["personal_year"]["value"])
        pm_val = int(ts["cycles"]["personal_month"]["value"])
        lp_val = int(ts["core"]["life_path"]["value"])
        expr_val = int(ts["core"]["expression"]["value"])
        minor = (ts.get("extended") or {}).get("minor")
        if minor and isinstance(minor, dict) and minor.get("expression"):
            minor_expr = int(minor["expression"]["value"])
            harmony = "hoa_nhip" if minor_expr == expr_val else "lech_nhip"
            has_cur = True
        else:
            harmony = "hoa_nhip" if lp_val == expr_val else "lech_nhip"
            has_cur = False
        return {
            "available": True,
            "personal_year": py_val,
            "personal_month": pm_val,
            "life_path": lp_val,
            "name_harmony": harmony,
            "has_current_name": has_cur,
            "boundary_bridge_note": boundary_phrase,
        }

    # Không có họ tên → chỉ tính Năm/Tháng Cá Nhân từ ngày & tháng sinh (không bịa tên giả!).
    py_only = ts_personal_year(birth_date.day, birth_date.month, ref_year)
    pm_only = ts_personal_month(birth_date.day, birth_date.month, ref_year, as_of_dt.month)
    return {
        "available": True,
        "personal_year": int(py_only["value"]),
        "personal_month": int(pm_only["value"]),
        "life_path": None,
        "name_harmony": "don_ban",
        "has_current_name": False,
        "boundary_bridge_note": boundary_phrase,
    }


_OPENER_PREFIX_BY_EL: dict[str, tuple[str, str, str]] = {
    "mộc": (
        "Đang lúc {style} — {lens}.",
        "Hợp lối {style}: {lens}.",
        "Bản chất {style} gợi ý {lens}.",
    ),
    "hỏa": (
        "Vốn tính {style}; lần này {lens}.",
        "Sắc thái {style} nhắc {lens}.",
        "Nhờ nét {style}, {lens}.",
    ),
    "thổ": (
        "Giữ thói quen {style}: {lens}.",
        "Nền tính {style} cho thấy {lens}.",
        "Đi bền bằng {style} — {lens}.",
    ),
    "kim": (
        "Đi theo lối {style}, vì thế {lens}.",
        "Ưu thế {style} mở hướng {lens}.",
        "Góc nhìn {style}: {lens}.",
    ),
    "thủy": (
        "Tự nhiên {style}, nên {lens}.",
        "Mạch tính {style} khuyên {lens}.",
        "Lợi thế {style} là {lens}.",
    ),
}

_DUNG_BRIDGE_BY_EL: dict[str, dict[str, tuple[str, str, str, str]]] = {
    "mo_rong_lam_an": {
        "mộc": ("Bồi sáng tạo mảng nhỏ.", "Nuôi nhánh mới theo khách.", "Gieo thử ý tưởng gọn.", "Mở thêm ngách xanh bền."),
        "hỏa": ("Lan tỏa qua khách quen.", "Giới thiệu nhỏ ấm áp.", "Chạm đúng nhóm tiên phong.", "Tạo đà truyền miệng nhẹ."),
        "thổ": ("Chắc hậu cần rồi tăng.", "Ghim gọn vận hành trước.", "Xây kho quy trình sạch.", "Giữ tiến độ thật đều."),
        "kim": ("Chuẩn hóa giá và lãi.", "Rà kỹ chi phí gốc.", "Khóa biên lợi nhuận rõ.", "Tối ưu từng đơn lẻ."),
        "thủy": ("Thử xoay vòng nhanh nhẹ.", "Lắng nghe rồi chỉnh dần.", "Mở kênh trao đổi gọn.", "Bắt nhịp thị trường mềm."),
    },
    "doi_viec": {
        "mộc": ("Ưu tiên đất học dài.", "Chọn nơi mở kỹ năng.", "Tránh vội vì chức danh.", "Tìm mảng còn dư địa."),
        "hỏa": ("Khơi lại hứng trình bày.", "Tìm đội ngũ giàu lửa.", "Hợp môi trường năng động.", "Thể hiện rõ nhiệt tâm."),
        "thổ": ("Chấm độ bền công ty.", "Chọn bến đỗ vững chắc.", "Soi kỹ nền tài chính.", "Ưu tiên nhịp ổn định."),
        "kim": ("Đo rõ KPI đầu.", "Chốt minh bạch quyền hạn.", "So sánh phúc lợi gọn.", "Đặt tiêu chí thật nét."),
        "thủy": ("Mở kết nối đa ngành.", "Linh hoạt đón lối khác.", "Hỏi thăm mạng lưới cũ.", "Giữ tư thế cởi mở."),
    },
    "giu_an_toan_tien": {
        "mộc": ("Trích nhỏ nuôi quỹ dài.", "Góp đều từng tháng nhẹ.", "Bồi dần tài sản bền.", "Chăm quỹ như chăm cây."),
        "hỏa": ("Giữ đầu nguội khi chi.", "Nghỉ đêm trước khoản lớn.", "Bớt quẹt theo hứng vui.", "Lùi nhịp khi quá nóng."),
        "thổ": ("Ghim dự phòng sáu tháng.", "Khóa ví khó rút vội.", "Cất chắc phần gốc trước.", "Ưu tiên kênh an toàn."),
        "kim": ("Cắt phí ngầm dư thừa.", "Rà gói trừ tự động.", "Soát hóa đơn định kỳ.", "Bịt lỗ rò lắt nhắt."),
        "thủy": ("Giữ mặt linh hoạt đủ.", "Chia tiền theo kỳ hạn.", "Chừa đệm việc bất ngờ.", "Xoay vòng vốn an toàn."),
    },
    "go_khuc_mac_tinh_cam": {
        "mộc": ("Mở lời không nhắc cũ.", "Hỏi mong muốn sắp tới.", "Bắt đầu câu nhẹ nhàng.", "Cho nhau cơ hội mới."),
        "hỏa": ("Đợi nguội hãy bàn khó.", "Hạ giọng nói chậm rãi.", "Tránh cãi lúc đang mệt.", "Giữ độ ấm khi góp."),
        "thổ": ("Giữ nhịp hẹn đều đặn.", "Cất máy lúc ăn tối.", "Tạo cảm giác bình yên.", "Kiên nhẫn ở cạnh nhau."),
        "kim": ("Nói thẳng mong muốn chính.", "Đặt ranh giới tôn trọng.", "Giảm vòng vo trách cứ.", "Trao đổi gọn rõ ý."),
        "thủy": ("Nhún nhịp nghe sâu hơn.", "Để họ trút hết lòng.", "Thấu cảm trước giải thích.", "Mềm giọng xoa dịu căng."),
    },
    "huong_di_con_cai": {
        "mộc": ("Để con tự đặt đích.", "Khen ý tưởng con thử.", "Nuôi thói quen tò mò.", "Mở góc sáng tạo riêng."),
        "hỏa": ("Khen ngợi thật đúng lúc.", "Thắp vui khi con nỗ.", "Bớt chê điểm số thấp.", "Khơi tự tin bằng cười."),
        "thổ": ("Giữ cơm ngủ đúng giờ.", "Dựng nếp tối ấm áp.", "Làm điểm tựa vững chãi.", "Duy trì lịch sinh hoạt."),
        "kim": ("Vẽ rõ giờ học chơi.", "Thỏa thuận luật công bằng.", "Sắp góc bàn ngăn nắp.", "Rèn tự giác nhẹ nhàng."),
        "thủy": ("Thủ thỉ chiều cùng con.", "Nghe chuyện lớp vui buồn.", "Hỏi han thay vì ép.", "Tạo sự gần gũi mềm."),
    },
    "hoi_phuc_nang_luong": {
        "mộc": ("Vươn vai nắng sớm nhé.", "Đi bộ dưới tán cây.", "Đón gió thoáng mỗi sáng.", "Giãn gân cốt nhẹ nhàng."),
        "hỏa": ("Hạ đèn xanh tối muộn.", "Nghe nhạc dịu trước ngủ.", "Rời màn hình sớm hơn.", "Thả lỏng mắt buổi tối."),
        "thổ": ("Ăn cơm ấm đúng giờ.", "Chọn món chín nhẹ bụng.", "Tránh bỏ bữa sáng bận.", "Nuôi lại gốc tiêu hóa."),
        "kim": ("Dọn bớt đồ thừa bàn.", "Giữ phòng ngủ gọn thoáng.", "Tối giản danh sách việc.", "Cắt gọn đầu việc phụ."),
        "thủy": ("Uống ấm chợp mắt trưa.", "Ngâm chân nước ấm tối.", "Thở sâu mười nhịp chậm.", "Giữ đủ nước cả ngày."),
    },
}

# Tách câu Mai Hoa thành 2 mảnh độc lập (4 đầu × 4 đuôi × 2 gợi ý = 32 tổ hợp/mã, luôn dệt hào động {step}).
_MH_HEAD_BY_CODE: dict[str, tuple[str, str, str, str]] = {
    "bi_hoa": ("Đồng pha ở {step}:", "Mạch {c} thuận {b} ({step}):", "Khớp nhịp tại {step}:", "Từ {c} nối {b} ({step}):"),
    "dung_sinh_the": ("Gió đẩy nhẹ ({step}):", "Dòng {c} nâng {b} ({step}):", "Trợ lực qua {step}:", "Mở {c} sang {b} ({step}):"),
    "the_sinh_dung": ("Phân bổ lực ({step}):", "Đường {c} rót {b} ({step}):", "Giữ sức tại {step}:", "Chuyển {c} sang {b} ({step}):"),
    "the_khac_dung": ("Cầm nhịp ở {step}:", "Từ {c} dẫn {b} ({step}):", "Rõ khung tại {step}:", "Điều phối {c} về {b} ({step}):"),
    "dung_khac_the": ("Cản nhẹ tại {step}:", "Gặp {c} đổi {b} ({step}):", "Soát kỹ ở {step}:", "Ngược gió {c} → {b} ({step}):"),
}

_MH_TAIL_FRAMES: tuple[str, str, str, str] = (
    "ưu tiên {short_hint}.",
    "cứ {short_hint} đều tay.",
    "{short_hint} rồi mới tăng.",
    "nhớ {short_hint} trước hết.",
)

_MH_SHORT_HINTS: dict[str, dict[str, tuple[str, str]]] = {
    "mo_rong_lam_an": {
        "bi_hoa": ("giữ vai trò rõ", "chia phần việc gọn"),
        "dung_sinh_the": ("đón kèo vừa tầm", "nhận đơn vừa sức"),
        "the_sinh_dung": ("chia nhỏ vốn thử", "bung từng nấc nhỏ"),
        "the_khac_dung": ("chốt điều khoản rõ", "ghi rõ cam kết"),
        "dung_khac_the": ("thử cỡ nhỏ trước", "kiểm nghiệm chậm rãi"),
    },
    "doi_viec": {
        "bi_hoa": ("giữ cầu nối cũ", "tạm biệt lịch sự chỗ cũ"),
        "dung_sinh_the": ("hỏi kỹ văn hóa", "xem rõ môi trường"),
        "the_sinh_dung": ("giữ sẵn quỹ đệm", "dự phòng sinh hoạt"),
        "the_khac_dung": ("lọc đúng tiêu chí", "bám sát thước đo"),
        "dung_khac_the": ("quan sát thêm vòng", "chờ thêm tín hiệu"),
    },
    "giu_an_toan_tien": {
        "bi_hoa": ("tách rõ hai ví", "phân ngăn thu chi"),
        "dung_sinh_the": ("chọn kênh an toàn", "ưu tiên tích lũy"),
        "the_sinh_dung": ("ghi chép từng khoản", "theo dõi chi lẻ"),
        "the_khac_dung": ("khóa trần chi tuần", "đặt hạn mức rõ"),
        "dung_khac_the": ("giữ tiền mặt linh", "để đệm thanh khoản"),
    },
    "go_khuc_mac_tinh_cam": {
        "bi_hoa": ("mở lời chân thành", "bắt đầu thật dịu"),
        "dung_sinh_the": ("nghe trọn không ngắt", "để họ nói hết"),
        "the_sinh_dung": ("giữ ranh giới nghỉ", "tự chăm cảm xúc"),
        "the_khac_dung": ("trò chuyện không trách", "nói nhẹ bỏ lỗi"),
        "dung_khac_the": ("chờ nguội rồi gỡ", "cho nhau khoảng yên"),
    },
    "huong_di_con_cai": {
        "bi_hoa": ("làm gương nhẹ nhàng", "đồng hành tự nhiên"),
        "dung_sinh_the": ("nuôi sở thích lành", "khích lệ đam mê"),
        "the_sinh_dung": ("để con tự quyết", "trao quyền việc nhỏ"),
        "the_khac_dung": ("rõ giờ học chơi", "giữ lịch cân bằng"),
        "dung_khac_the": ("giảm bớt lịch học", "hỏi xem con mệt"),
    },
    "hoi_phuc_nang_luong": {
        "bi_hoa": ("ăn ấm ngủ sớm", "giữ nhịp sinh hoạt"),
        "dung_sinh_the": ("hít thở chỗ thoáng", "tắm nắng dịu sáng"),
        "the_sinh_dung": ("tắt máy sớm tối", "bớt ôm việc phụ"),
        "the_khac_dung": ("bỏ hẹn chưa gấp", "lược gọn lịch tối"),
        "dung_khac_the": ("giãn vai mỗi giờ", "thở chậm giữa ca"),
    },
}

_VOID_NOTES: tuple[str, ...] = (
    "Riêng giờ hỏi hơi lửng, check lại thông tin gốc trước khi chốt.",
    "Còn biến số nhỏ ẩn sau, đừng vội tin lời cam kết miệng.",
    "Nên xác minh thêm một đầu mối khác rồi hãy quyết.",
)


def _pick_idx(card_id: str, module_tag: str, n: int, sig: tuple[object, ...]) -> int:
    """Trộn khóa độc lập tất định theo từng mệnh đề (blake2b, 0 nhiễu giả, 0 PII)."""
    if n <= 1:
        return 0
    payload = "|".join([card_id, module_tag, *(str(x) for x in sig)]).encode("utf-8")
    digest = hashlib.blake2b(payload, digest_size=8).digest()
    return int.from_bytes(digest, "big") % n


def _short_dm(iso_date: str) -> str:
    try:
        d = date.fromisoformat(str(iso_date)[:10])
        return f"{d.day:02d}/{d.month:02d}"
    except ValueError:
        return str(iso_date)


def _compose_narrative(
    card_id: str,
    ref_year: int,
    ref_cc: str,
    tn: dict[str, Any],
    km: dict[str, Any],
    mh: dict[str, Any],
    ln: dict[str, Any],
    ts: dict[str, Any],
) -> tuple[str, list[str]]:
    el_list = ("mộc", "hỏa", "thổ", "kim", "thủy")
    day_el = ln.get("day_element") or ""
    dung_el = ln.get("dung_element") or ""
    el_key = day_el if day_el in _ELEMENT_STYLE else (dung_el if dung_el in _ELEMENT_STYLE else "thổ")
    dung_key = dung_el if dung_el in _ELEMENT_STYLE else el_key
    el_idx = el_list.index(el_key)
    dung_idx = el_list.index(dung_key)

    py_raw = ts.get("personal_year")
    py_idx = int(py_raw) if isinstance(py_raw, int) and 1 <= py_raw <= 9 else 0
    pm_raw = ts.get("personal_month")
    pm_idx = int(pm_raw) if isinstance(pm_raw, int) and 1 <= pm_raw <= 9 else 0
    lp_raw = ts.get("life_path")
    lp_val = int(lp_raw) if isinstance(lp_raw, int) else 0

    fav = ln["favorable_months"][0]
    slow = ln["slow_months"][0]
    fav_m = int(fav["month_index"])
    slow_m = int(slow["month_index"])
    sig = (el_idx, dung_idx, py_idx, pm_idx, lp_val, fav_m, slow_m)

    tt_name = ln.get("thap_than_year") or ""
    el_style_opts = _ELEMENT_STYLE[el_key]
    style_text = el_style_opts[_pick_idx(card_id, "style", len(el_style_opts), sig)]
    if ln["personalized"] and tt_name in _TT_CARD_LENS[card_id]:
        op_opts = _OPENER_PREFIX_BY_EL[el_key]
        base_opener = op_opts[_pick_idx(card_id, "opener", len(op_opts), sig)].format(
            style=style_text, lens=_TT_CARD_LENS[card_id][tt_name]
        )
        bridge_opts = _DUNG_BRIDGE_BY_EL[card_id][dung_key]
        opener = f"{base_opener} {bridge_opts[_pick_idx(card_id, 'bridge', len(bridge_opts), sig)]}"
    else:
        opener = f"Khi chưa có ngày giờ sinh, cứ {style_text} và nghe lại nhịp thật."

    verdict_key = ln.get("overall_verdict", "trung")
    verdict_choices = _VERDICT_PLAIN[verdict_key][card_id]
    verdict_text = verdict_choices[_pick_idx(card_id, "verdict", len(verdict_choices), sig)]

    if ln["personalized"]:
        lead_opts = _LN_LEADS[card_id]
        month_opts = _LN_MONTH_CLAUSES[card_id]
        fav_tt = _TT_SHORT_PLAIN.get(str(fav.get("thap_than") or ""), "nhịp thuận")
        slow_tt = _TT_SHORT_PLAIN.get(str(slow.get("thap_than") or ""), "nhịp lắng")
        ln_lead = lead_opts[_pick_idx(card_id, "ln_lead", len(lead_opts), sig)].format(
            year=ref_year, cc=ref_cc, verdict=verdict_text
        )
        ln_months = month_opts[_pick_idx(card_id, "ln_months", len(month_opts), sig)].format(
            fm=fav_m,
            fcc=fav["can_chi"],
            ftk=fav.get("tiet_khi") or "giao mùa",
            ftt=fav_tt,
            sm=slow_m,
            scc=slow["can_chi"],
            stk=slow.get("tiet_khi") or "giữa năm",
            stt=slow_tt,
        )
        ln_line = f"{ln_lead} {ln_months}"
    else:
        ln_line = (
            f"Khung năm {ref_year} ({ref_cc}) gợi mở tinh thần {_ELEMENT_VN.get(dung_el or 'thổ', 'bình ổn')}; "
            f"bổ sung ngày giờ sinh để soi tháng thuận riêng."
        )

    best_d = tn["best_day"]
    avoid_d = tn["avoid_day"]
    tn_frame_idx = _pick_idx(card_id, "tn", len(_TN_PY_FRAMES), sig)
    tn_verb_idx = _pick_idx(card_id, "tn_verb", len(_TN_CARD_VERB[card_id]), sig)
    tn_line = _TN_PY_FRAMES[tn_frame_idx].format(
        best_d=_short_dm(best_d["date"]),
        best_cc=best_d["can_chi_day"],
        best_truc=best_d["truc"],
        verb=_TN_CARD_VERB[card_id][tn_verb_idx],
        avoid_d=_short_dm(avoid_d["date"]),
        avoid_truc=avoid_d["truc"],
    )
    compat_loai = str(best_d.get("compat_loai") or "")
    if compat_loai in _COMPAT_PHRASES:
        c_opts = _COMPAT_PHRASES[compat_loai]
        tn_line = f"{tn_line} {c_opts[_pick_idx(card_id, 'tn_compat', len(c_opts), sig)]}"

    km_frame_idx = _pick_idx(card_id, "km", len(_KM_EL_FRAMES[card_id]), sig)
    km_line = _KM_EL_FRAMES[card_id][km_frame_idx].format(
        dir=km["best_direction"],
        mon_phrase=km["mon_friendly"],
        than_phrase=km["than_friendly"],
        tinh=km["tinh"],
    )

    mh_code = mh["the_dung_code"]
    mh_heads = _MH_HEAD_BY_CODE.get(mh_code, _MH_HEAD_BY_CODE["bi_hoa"])
    mh_step = _MOVING_STEP_PLAIN.get(int(mh.get("moving_line") or 1), "nấc chuyển")
    hint_opts = _MH_SHORT_HINTS[card_id][mh_code]
    short_hint = hint_opts[_pick_idx(card_id, "mh_hint", len(hint_opts), sig)]
    mh_head = mh_heads[_pick_idx(card_id, "mh_head", len(mh_heads), sig)].format(
        c=mh["chanh"], b=mh["bien"], step=mh_step
    )
    mh_tail = _MH_TAIL_FRAMES[_pick_idx(card_id, "mh_tail", len(_MH_TAIL_FRAMES), sig)].format(
        short_hint=short_hint
    )
    mh_line = f"{mh_head} {mh_tail}"
    if mh["hour_in_void"]:
        mh_line = f"{mh_line} {_VOID_NOTES[_pick_idx(card_id, 'void', len(_VOID_NOTES), sig)]}"

    if py_idx >= 1:
        ts_line = _TS_PY_THEME[card_id][py_idx].format(y=ref_year)
        extras: list[str] = []
        if pm_idx in _PM_PLAIN:
            extras.append(_PM_PLAIN[pm_idx])
        if lp_val in _LP_PLAIN:
            extras.append(f"cộng {_LP_PLAIN[lp_val]}")
        if extras:
            ts_line = f"{ts_line[:-1]} ({', '.join(extras)})."
    else:
        ts_line = f"Lịch dương {ref_year} sẽ nối nhịp số rõ hơn ngay khi thêm ngày tháng sinh."
    harmony_key = ts.get("name_harmony", "don_ban")
    harmony_opts = _NAME_HARMONY_COPY[harmony_key]
    h_tuple = harmony_opts[card_id]
    harmony_line = h_tuple[_pick_idx(card_id, "harmony", len(h_tuple), sig)]

    tom_tat = _strip_cjk(f"{opener} {ln_line} {mh_line}")
    actions = [
        _strip_cjk(tn_line),
        _strip_cjk(km_line),
        _strip_cjk(f"{ts_line} {harmony_line}"),
    ]
    return tom_tat, actions


def list_tam_su_cards() -> list[dict[str, str]]:
    """Trả danh sách đúng 6 Thẻ Tâm Sự Đời Thực gọn nhẹ để dựng nút chạm 1 ngón tay."""
    return [dict(card) for card in _CARD_SPECS]


def resolve_tam_su_card(
    card_id: str,
    *,
    birth_datetime_local: str | None = None,
    gender: str | None = None,
    full_birth_name: str | None = None,
    current_name: str | None = None,
    as_of_iso: str | None = None,
    reference_year: int | None = None,
    timezone: str = DEFAULT_TIMEZONE,
) -> dict[str, Any]:
    """Giải đáp tất định 0-LLM cho một trong 6 Thẻ Tâm Sự Đời Thực.

    Tuyệt đối Zero-PII: không trả họ tên gốc, tên không dấu, ngày giờ sinh thô hay năm sinh thô.
    """
    t0 = time.perf_counter()
    cid = str(card_id or "").strip()
    if cid not in _CARD_MAP:
        valid = ", ".join(_CARD_MAP.keys())
        raise ValueError(f"card_id không hợp lệ: {cid!r}. Chỉ chấp nhận: {valid}")

    tz_name = doi_gio.mui_hien_tai(timezone or DEFAULT_TIMEZONE)
    as_of_dt = _parse_as_of(as_of_iso, tz_name)
    ref_year = int(reference_year) if reference_year is not None else as_of_dt.year
    ref_cc = _year_can_chi(ref_year)
    lap_xuan_dt = _lap_xuan_local(ref_year, tz_name)

    birth_dt_str, birth_date = _parse_birth_datetime(birth_datetime_local)
    birth_year = birth_date.year if birth_date is not None else None
    gender_norm, has_gender = _normalize_gender(gender)

    tn = _extract_trach_nhat(as_of_dt.date().isoformat(), birth_year, tz_name)
    km = _extract_ky_mon(cid, as_of_dt)
    mh = _extract_mai_hoa(as_of_dt, tz_name)
    ln = _extract_luu_nguyet(birth_dt_str, gender_norm, has_gender, ref_year, tz_name)
    ts = _extract_than_so(birth_date, full_birth_name, current_name, ref_year, as_of_dt, lap_xuan_dt)

    tom_tat_10s, hanh_dong_tuan_nay = _compose_narrative(cid, ref_year, ref_cc, tn, km, mh, ln, ts)

    pd_sources_by_engine = _load_verified_pd_sources()
    sources: list[dict[str, str]] = []
    for key in ("trach_nhat", "ky_mon", "mai_hoa", "bat_tu", "than_so"):
        sources.extend(pd_sources_by_engine.get(key, []))

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    return {
        "method_id": METHOD_ID,
        "card": dict(_CARD_MAP[cid]),
        "reference_year": ref_year,
        "reference_year_can_chi": ref_cc,
        "as_of_date": as_of_dt.date().isoformat(),
        "tom_tat_10s": tom_tat_10s,
        "hanh_dong_tuan_nay": hanh_dong_tuan_nay,
        "signals": {
            "trach_nhat": tn,
            "ky_mon": km,
            "mai_hoa": mh,
            "luu_nguyet": ln,
            "than_so": ts,
        },
        "boundary_note": ts["boundary_bridge_note"],
        "framing_note": (
            "Nội dung giúp bạn tự soi nhịp sống tuần này dựa trên 5 phép tính cổ học và chu kỳ số; "
            "không phải tiên đoán cố định và không thay thế quyết định tài chính, pháp lý hay y tế."
        ),
        "sources": sources,
        "elapsed_ms": elapsed_ms,
        "zero_llm": True,
    }
