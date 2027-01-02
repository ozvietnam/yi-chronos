"""Bộ giải đáp tất định 0-LLM cho 6 Thẻ Tâm Sự Đời Thực (Tầng 5, `decisions/0062`).

Kết hợp thật 5 bộ máy nền đã kiểm định trên `origin/main`:
1. Trạch Nhật: `engine.phong_thuy.trach_nhat.scan_trach_nhat_range`
2. Kỳ Môn: `engine.ky_mon.cast.cast(..., method="chabu")`
3. Mai Hoa: `engine.mai_hoa.cast.cast_mai_hoa_hourly`
4. Lưu Nguyệt (động theo `reference_year`): `engine.bat_tu.cast.cast_bat_tu` + `engine.bat_tu.luu_nien.analyze_luu_nien`
5. Thần Số Học: `engine.than_so.core_numbers` (`life_path`, `_name_number_per_parts`) + `engine.than_so.cycles` (`personal_year`, `personal_month`) — rút thẳng các chỉ số cần dùng, không tính thừa chuỗi transits/deep_reading (Zero-PII)

Cam kết:
- 0 LLM, 0 PII trong đầu ra/log/cache (không trả họ tên, tên không dấu, ngày giờ sinh thô hay năm sinh thô; khóa cache chỉ chứa ngày/khung giờ/tiết khí/múi giờ/năm tham chiếu).
- Không đóng cứng năm hay Can–Chi năm (tính động theo 60 Hoa Giáp và giờ giao tiết Lập Xuân từ `core.tiet_khi`).
- Nguồn sách đọc fail-closed trực tiếp từ `data/restored_books/<book_id>/manifest.json["public_domain"] is True`.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone as dt_timezone
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from core.chronos import gio_lap_la
from core.tiet_khi import LAP_XUAN, nam_lap_xuan, tiet_khi_hien_tai, tiet_khi_trong_nam
from core.true_solar_time import province_mien, resolve_longitude
from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.luu_nien import (
    _compute_luu_nguyet,
    analyze_luu_nien,
    compute_luu_nien_pillar_by_year,
)
from engine.ky_mon.cast import cast as cast_ky_mon
from engine.mai_hoa.cast import cast_mai_hoa_hourly
from engine.phong_thuy.trach_nhat import scan_trach_nhat_range
from engine.than_so.core_numbers import (
    _name_number_per_parts as ts_name_number_per_parts,
)
from engine.than_so.core_numbers import life_path as ts_life_path
from engine.than_so.cycles import personal_month as ts_personal_month
from engine.than_so.cycles import personal_year as ts_personal_year

METHOD_ID = "tam_su_6_the_v1"
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
_GIO_LAP_LA = dt_timezone(timedelta(hours=7))
_TRACH_NHAT_ANCHOR = date(2024, 2, 10)  # Giáp Thìn: stem=0, branch=4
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

_ELEMENT_STYLE: dict[str, tuple[str, ...]] = {
    "mộc": ("vươn mở chậm", "nuôi mầm mới", "gốc xanh bền", "lớn từng nấc"),
    "hỏa": ("lửa ấm đều", "nhiệt vừa phải", "sáng từng chặng", "ấm không vội"),
    "thổ": ("nền chắc tay", "tích việc nhỏ", "gốc vững đều", "bền từng ngày"),
    "kim": ("gọn trọng tâm", "rõ số liệu", "sắc từng bước", "dứt khoát nhẹ"),
    "thủy": ("xoay mềm dẻo", "lắng nghe sâu", "nương dòng êm", "linh hoạt gọn"),
}

# Lăng kính Thập Thần năm (10 khóa thật từ Bát Tự) — mỗi thẻ 3 diễn đạt ngắn tự nhiên.
_TT_CARD_LENS: dict[str, dict[str, tuple[str, ...]]] = {
    "mo_rong_lam_an": {
        "Tỷ Kiên": ("tự chủ thử một mảng nhỏ", "tự tay kiểm gói sản phẩm mới", "độc lập chạy thử lô đầu"),
        "Kiếp Tài": ("chia vai rõ ngay từ đầu", "tránh tranh khách cùng nguồn cũ", "góp sức nhưng rạch ròi quyền lợi"),
        "Thực Thần": ("dịch vụ gọn tự kéo khách quen", "chăm chất lượng để khách tự giới thiệu", "làm kỹ từng đơn tạo uy tín"),
        "Thương Quan": ("ý tưởng lạ nhưng soát kỹ pháp lý", "khác biệt hút mắt kèm hợp đồng chặt", "đổi mới cách bán giữ chuẩn mực"),
        "Chính Tài": ("thu đều giúp bồi mảng cốt lõi", "lấy doanh thu chính nuôi phần mới", "nền tiền ổn thuận nâng cấp dần"),
        "Thiên Tài": ("cơ hội phụ chỉ thử vốn nhẹ", "nhánh ngoài luồng nên test cỡ nhỏ", "kèo phát sinh chừa biên rút gọn"),
        "Chính Quan": ("giữ chữ tín mở cửa khách lớn", "quy trình chuẩn là điểm cộng ký kết", "đúng hẹn minh bạch tạo lòng tin"),
        "Thất Sát": ("đua tốc độ nhưng giữ biên an toàn", "áp lực cao nhớ khóa giới hạn vốn", "thị trường gấp vẫn chốt giá chắc"),
        "Chính Ấn": ("uy tín cũ mở thêm mối hợp tác", "mượn lời giới thiệu nối tệp mới", "nền danh tiếng sẵn dễ bắt tay"),
        "Thiên Ấn": ("ngách chuyên sâu hợp thử quy mô nhỏ", "góc nhìn riêng dễ tách khỏi đám đông", "mở dòng đặc thù ít đụng hàng"),
    },
    "doi_viec": {
        "Tỷ Kiên": ("chọn ghế cho phép tự quyết việc", "ưu tiên vai trò chủ động phần mình", "hợp môi trường ít rườm rà tầng nấc"),
        "Kiếp Tài": ("tìm đội biết phối hợp lành mạnh", "né chỗ cạnh tranh ngầm hao sức", "xem kỹ cách chia công giữa đồng đội"),
        "Thực Thần": ("nghề phát huy tay nghề chuyên sâu", "chọn việc sáng tạo vừa nhịp sống", "vai trò thiên chuyên môn sẽ rất bền"),
        "Thương Quan": ("tìm sếp trân trọng góc phản biện", "hợp nơi khuyến khích cải tiến cách làm", "nói rõ nhu cầu đổi mới khi phỏng vấn"),
        "Chính Tài": ("đặt lương thưởng minh bạch lên đầu", "xét kỹ hợp đồng và chế độ đều", "ưu tiên thu nhập ổn định rõ ràng"),
        "Thiên Tài": ("vai trò gắn dự án hợp nhịp hơn", "công việc linh hoạt mở thêm cơ hội", "ưu tiên vị trí có phần thưởng hiệu quả"),
        "Chính Quan": ("tổ chức bài bản dễ vạch lộ trình", "nơi làm rõ cấp bậc rất đáng xét", "môi trường quy chuẩn giúp đi xa"),
        "Thất Sát": ("thử thách lớn hợp khi sẵn tâm thế", "chọn ghế khó kèm quyền tự xoay", "đo sức chịu tải trước lúc gật đầu"),
        "Chính Ấn": ("ưu tiên người dẫn dắt giàu kinh nghiệm", "cơ hội học nghề quý hơn lương đầu", "chọn bến có văn hóa kèm cặp"),
        "Thiên Ấn": ("việc phân tích sâu rất hợp bạn", "ngách nghiên cứu riêng mở nhiều đất dụng", "vai trò chuyên biệt dễ tỏa sáng"),
    },
    "giu_an_toan_tien": {
        "Tỷ Kiên": ("giữ ranh giới khi được rủ góp vốn", "nói rõ nguyên tắc với bạn bè", "tách bạch chuyện tình cảm và ví"),
        "Kiếp Tài": ("tách hẳn quỹ dự phòng khỏi kèo chung", "không đụng khoản khẩn khi hùn hạp", "khóa tiền dự trữ riêng một tài khoản"),
        "Thực Thần": ("tích đều từ thu nhập tay nghề", "nguồn thu bền tự làm gốc an tâm", "ưu tiên khoản kiếm đều ít rủi ro"),
        "Thương Quan": ("hãm thói chi hứng khi đang mệt", "đợi qua ngày rồi mới bấm mua", "tránh xả căng thẳng bằng giỏ hàng"),
        "Chính Tài": ("ghi thu chi tuần giúp quỹ dày thêm", "bám đều ngân sách đã chia sẵn", "soi dòng ra vào đều mỗi cuối tuần"),
        "Thiên Tài": ("lãi bất ngờ cất ngay một nửa", "tiền thưởng ngoài nên chuyển dự phòng", "giữ chặt phần dư từ nguồn phụ"),
        "Chính Quan": ("chuẩn hóa thuế và hóa đơn tránh rò", "tuân kỷ luật giấy tờ đỡ phạt oan", "lưu đủ chứng từ mọi khoản lớn"),
        "Thất Sát": ("né kèo lãi nhanh thiếu căn cứ", "tránh vay gấp xử lý việc cảm tính", "đặt an toàn gốc lên trước lợi nhuận"),
        "Chính Ấn": ("ưu tiên tích sản dài hạn yên đầu", "chọn kênh chậm bền ngủ ngon giấc", "giữ danh mục gọn nhẹ dễ theo dõi"),
        "Thiên Ấn": ("đọc kỹ chữ nhỏ trong mọi điều khoản", "soi phí ẩn trước khi ký gói mới", "kiểm chéo chi tiết hợp đồng dịch vụ"),
    },
    "go_khuc_mac_tinh_cam": {
        "Tỷ Kiên": ("hạ cái tôi để nghe trọn ý nhau", "nhường một nhịp trước khi đáp lại", "giữ bình tĩnh thay vì tranh phần đúng"),
        "Kiếp Tài": ("bớt đem chuyện nhà so người ngoài", "chăm tổ ấm riêng đỡ chạnh lòng", "tránh kéo ý kiến thứ ba vào giữa"),
        "Thực Thần": ("bữa ăn ấm dễ mở lời hơn chữ", "cùng ngồi ăn tối dịu bầu không khí", "chăm sóc nhỏ làm hai bên gần lại"),
        "Thương Quan": ("mềm giọng lại khi cần góp ý", "chọn từ dịu tránh làm đau lòng nhau", "nói điều mình cảm thay vì trách"),
        "Chính Tài": ("giữ trọn lời hứa nhỏ bồi niềm tin", "chân thành mỗi ngày thắng lời hoa mỹ", "hành động đều đặn gắn kết dài lâu"),
        "Thiên Tài": ("rủ đi dạo đổi gió cho nhẹ lòng", "rời bối cảnh cũ dễ mỉm cười lại", "buổi hẹn ngắn giúp quên chuyện căng"),
        "Chính Quan": ("đúng giờ hẹn thể hiện sự trân trọng", "giữ cam kết nhỏ để đối phương yên", "nói sao làm vậy bớt nghi ngại"),
        "Thất Sát": ("đừng gỡ mâu thuẫn lúc cả hai mệt", "hoãn cuộc tranh luận qua giờ nghỉ", "giảm áp lực trước khi bàn việc khó"),
        "Chính Ấn": ("sự bao dung xoa dịu rất sâu", "một cái ôm nhẹ mở nút khó nói", "giữ ánh nhìn hiền khi nghe tâm sự"),
        "Thiên Ấn": ("cho nhau khoảng lặng rồi mới nói", "đợi tâm dịu hãy chia sẻ lòng mình", "tôn trọng nhịp nghỉ riêng từng người"),
    },
    "huong_di_con_cai": {
        "Tỷ Kiên": ("cho con tự chọn việc nhỏ hằng ngày", "tập con ra quyết định sớm vừa sức", "để con tự tin chịu trách nhiệm"),
        "Kiếp Tài": ("dạy con chia sẻ công bằng với bạn", "rèn thói quen hợp tác nhẹ nhàng", "dẫn con vui chơi hòa nhã nhóm"),
        "Thực Thần": ("nuôi niềm vui đọc và vẽ tự nhiên", "để con thỏa sức sáng tạo lành", "gắn việc học với điều con thích"),
        "Thương Quan": ("khuyến khích con đặt câu hỏi ngược", "tránh ép học thuộc lòng khô cứng", "mở đất cho trí tò mò phát triển"),
        "Chính Tài": ("tập tiết kiệm nhỏ hiểu giá lao động", "cho con giữ sổ chi vặt gọn gàng", "rèn ý thức trân trọng đồ dùng"),
        "Thiên Tài": ("thêm hoạt động ngoại khóa mở góc nhìn", "cho con va chạm thực tế vừa tầm", "khơi hứng từ trải nghiệm bên ngoài"),
        "Chính Quan": ("giữ giờ ngủ học đều đầy thương yêu", "xây lịch sinh hoạt nhẹ mà vững", "nếp nhà rõ ràng giúp con an tâm"),
        "Thất Sát": ("hỏi nỗi lo của con trước điểm số", "giảm áp lực so sánh trong nhà", "ôm con động viên khi bài quá khó"),
        "Chính Ấn": ("ngồi đọc sách yên cùng con mỗi tối", "dựng góc học ấm ít tiếng ồn", "đồng hành lặng lẽ cạnh bàn học"),
        "Thiên Ấn": ("tôn trọng năng khiếu riêng lạ của con", "tránh gò con vào khuôn giống bạn", "lắng nghe cách hiểu khác biệt ở trẻ"),
    },
    "hoi_phuc_nang_luong": {
        "Tỷ Kiên": ("tập nhẹ một mình sáng giữ tâm vững", "dành nửa giờ riêng đi bộ sớm", "tự giữ nhịp vận động đều đặn"),
        "Kiếp Tài": ("bớt cuộc vui ồn đỡ hao pin nhanh", "chọn gặp gỡ ít người thật thân", "giảm lịch xã giao cuối tuần mệt"),
        "Thực Thần": ("ưu tiên bữa ấm kèm trà thảo mộc", "ăn uống thanh đạm nhẹ bụng chiều", "tự nấu món đơn giản nuôi sức"),
        "Thương Quan": ("viết vài dòng nhật ký xả cảm xúc", "bật nhạc êm dìu tâm trạng dịu", "giải tỏa bức bối bằng nghệ thuật nhẹ"),
        "Chính Tài": ("ngủ đủ giờ đúng nếp sinh lợi nhất", "giữ mốc tắt đèn cố định mỗi đêm", "coi giấc sâu như lịch hẹn chính"),
        "Thiên Tài": ("đi ngắn ngoại ô xanh nạp hứng mới", "đổi không gian cuối tuần cho mắt nghỉ", "ra ngoài hít thở khí trời trong"),
        "Chính Quan": ("tắt máy đúng giờ bảo toàn buổi tối", "giữ vạch ngăn giữa việc và nghỉ", "không mang tin công việc lên giường"),
        "Thất Sát": ("giãn cơ vai gáy kèm thở chậm rãi", "đứng dậy vươn người giữa mỗi giờ", "nhả bớt gồng cứng vùng cổ lưng"),
        "Chính Ấn": ("đọc vài trang sách nhẹ trước lúc ngủ", "giữ đầu êm bằng thói quen đọc chậm", "tìm khoảng lặng ấm cuối ngày"),
        "Thiên Ấn": ("ngồi yên mười phút rời mọi màn hình", "nghe lại hơi thở giữa buổi chiều", "cho đầu óc nghỉ trắng ít phút"),
    },
}

# Tách Lưu Nguyệt thành 2 mệnh đề độc lập (đan xen thứ tự tháng thuận/chậm để giảm trùng cụm).
_LN_LEADS: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Nhìn {year} ({cc}): {verdict}.",
        "Đà {cc} năm {year} mang {verdict}.",
        "Kinh doanh {year} gặp {verdict} ({cc}).",
        "Bức tranh {cc} ({year}) là {verdict}.",
        "Chặng {year} có {verdict} — {cc}.",
        "Xét {year} ({cc}), nhịp {verdict}.",
    ),
    "doi_viec": (
        "Mạch nghề {year} ({cc}): {verdict}.",
        "Đường việc {cc} năm {year} ghi {verdict}.",
        "Sự nghiệp {year} gặp {verdict} ({cc}).",
        "Nhịp chuyển {cc} ({year}): {verdict}.",
        "Chuyển dịch {year} mang {verdict} — {cc}.",
        "Chu kỳ {year} ({cc}) báo {verdict}.",
    ),
    "giu_an_toan_tien": (
        "Dòng tiền {year} ({cc}): {verdict}.",
        "Ngân sách {cc} năm {year} gặp {verdict}.",
        "Tài vận {year} là {verdict} ({cc}).",
        "Giữ ví {cc} ({year}) mang {verdict}.",
        "Thu chi {year} nhắc {verdict} — {cc}.",
        "Tài chính {year} ({cc}): {verdict}.",
    ),
    "go_khuc_mac_tinh_cam": (
        "Tình cảm {year} ({cc}): {verdict}.",
        "Chuyện gần {cc} năm {year} gặp {verdict}.",
        "Cảm xúc {year} mang {verdict} ({cc}).",
        "Gắn kết {cc} ({year}) là {verdict}.",
        "Hai phía {year} thấy {verdict} — {cc}.",
        "Tình thân {year} ({cc}) đón {verdict}.",
    ),
    "huong_di_con_cai": (
        "Nếp học {year} ({cc}): {verdict}.",
        "Chuyện con {cc} năm {year} gặp {verdict}.",
        "Gia đạo {year} mang {verdict} ({cc}).",
        "Lớn lên {cc} ({year}) là {verdict}.",
        "Đồng hành {year} nhắc {verdict} — {cc}.",
        "Nhịp trẻ {year} ({cc}) đón {verdict}.",
    ),
    "hoi_phuc_nang_luong": (
        "Sức khỏe {year} ({cc}): {verdict}.",
        "Thể trạng {cc} năm {year} gặp {verdict}.",
        "Sức bền {year} là {verdict} ({cc}).",
        "Năng lượng {cc} ({year}) mang {verdict}.",
        "Hồi sức {year} có {verdict} — {cc}.",
        "Tâm thể {year} ({cc}) nhắc {verdict}.",
    ),
}

_LN_MONTH_CLAUSES: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Bứt lên tháng {fm} ({fcc}, {ftt}); giữ phanh tháng {sm} ({stt}).",
        "Soát chi tháng {sm} ({scc}); mở thử tháng {fm} ({ftk}, {ftt}).",
        "Hẹn khách tháng {fm} ({ftt}); thủ nền tháng {sm} ({stk}, {stt}).",
        "Gom gọn tháng {sm} ({stt}) trước khi tăng mềm tháng {fm} ({fcc}).",
        "Điểm sáng tháng {fm} ({ftk}); lắng quanh tháng {sm} ({scc}, {stt}).",
        "Rà giấy tờ tháng {sm} ({stt}); gói nhỏ tháng {fm} ({fcc}, {ftt}).",
    ),
    "doi_viec": (
        "Gõ cửa tháng {fm} ({fcc}, {ftt}); quan sát tháng {sm} ({stt}).",
        "Chậm rời tháng {sm} ({scc}); ứng tuyển tháng {fm} ({ftk}, {ftt}).",
        "Phỏng vấn tháng {fm} ({ftt}); học thêm tháng {sm} ({stk}, {stt}).",
        "Giữ ghế tháng {sm} ({stt}); mở kênh tháng {fm} ({fcc}, {ftt}).",
        "Đón mời tháng {fm} ({ftk}); xét kỹ tháng {sm} ({scc}, {stt}).",
        "Dưỡng nghề tháng {sm} ({stt}); thăm dò tháng {fm} ({fcc}, {ftt}).",
    ),
    "giu_an_toan_tien": (
        "Tích lũy tháng {fm} ({fcc}, {ftt}); siết chi tháng {sm} ({stt}).",
        "Giảm mua tháng {sm} ({scc}); ổn ví tháng {fm} ({ftk}, {ftt}).",
        "Bồi quỹ tháng {fm} ({ftt}); giữ mặt tháng {sm} ({stk}, {stt}).",
        "Khóa mức tháng {sm} ({stt}); cơ cấu tháng {fm} ({fcc}, {ftt}).",
        "Tăng dư tháng {fm} ({ftk}); phòng chi lạ tháng {sm} ({scc}, {stt}).",
        "Hoãn góp tháng {sm} ({stt}); đóng sổ tháng {fm} ({fcc}, {ftt}).",
    ),
    "go_khuc_mac_tinh_cam": (
        "Cởi mở tháng {fm} ({fcc}, {ftt}); bớt tranh tháng {sm} ({stt}).",
        "Nhường bước tháng {sm} ({scc}); chuyện sâu tháng {fm} ({ftk}, {ftt}).",
        "Ấm áp tháng {fm} ({ftt}); dịu giọng tháng {sm} ({stk}, {stt}).",
        "Giữ riêng tháng {sm} ({stt}); hâm nóng tháng {fm} ({fcc}, {ftt}).",
        "Hòa nhịp tháng {fm} ({ftk}); tránh nhắc cũ tháng {sm} ({scc}, {stt}).",
        "Nghe sâu tháng {sm} ({stt}); tháo nút tháng {fm} ({fcc}, {ftt}).",
    ),
    "huong_di_con_cai": (
        "Đà học tháng {fm} ({fcc}, {ftt}); giảm áp tháng {sm} ({stt}).",
        "Nhẹ lịch tháng {sm} ({scc}); hứng thú tháng {fm} ({ftk}, {ftt}).",
        "Rèn nếp tháng {fm} ({ftt}); lắng nghe tháng {sm} ({stk}, {stt}).",
        "Bớt so tháng {sm} ({stt}); khích lệ tháng {fm} ({fcc}, {ftt}).",
        "Tự giác tháng {fm} ({ftk}); thêm chơi tháng {sm} ({scc}, {stt}).",
        "Vỗ về tháng {sm} ({stt}); môn mới tháng {fm} ({fcc}, {ftt}).",
    ),
    "hoi_phuc_nang_luong": (
        "Sung sức tháng {fm} ({fcc}, {ftt}); ngủ bù tháng {sm} ({stt}).",
        "Giảm ca tháng {sm} ({scc}); hồi nhanh tháng {fm} ({ftk}, {ftt}).",
        "Nếp mới tháng {fm} ({ftt}); nghỉ sâu tháng {sm} ({stk}, {stt}).",
        "Bớt gồng tháng {sm} ({stt}); sinh khí tháng {fm} ({fcc}, {ftt}).",
        "Đổi gió tháng {fm} ({ftk}); cắt tối tháng {sm} ({scc}, {stt}).",
        "Ăn ấm tháng {sm} ({stt}); khỏe đều tháng {fm} ({fcc}, {ftt}).",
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

# Gợi ý Kỳ Môn tách 2 mảnh (5 đầu × 4 đuôi = 20 tổ hợp/thẻ, gọn mã và tránh đụng cả câu 18 chữ).
_KM_PARTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "mo_rong_lam_an": (
        (
            "Quay bàn họp phía {dir}",
            "Trục {dir} đang mở ({tinh})",
            "Gọi đối tác hướng {dir}",
            "Đặt hẹn nhỏ góc {dir}",
            "Xoay ghế trao đổi {dir}",
        ),
        (
            ": {mon_phrase}, lại {than_phrase}.",
            ", mượn nét {mon_phrase} kèm {tinh}.",
            " — đón {than_phrase}, dễ xuôi.",
            " ({mon_phrase}, {than_phrase}) cho gọn.",
        ),
    ),
    "doi_viec": (
        (
            "Hỏi cơ hội phía {dir}",
            "Cà phê nghề góc {dir}",
            "Sắp góc hồ sơ {dir}",
            "Rà tin việc trục {dir}",
            "Liên hệ cố vấn {dir}",
        ),
        (
            ": {mon_phrase}, đi cùng {than_phrase}.",
            ", nhờ {tinh} soi rõ tiêu chí.",
            " — nhịp {than_phrase}, dễ mở lời.",
            " ({mon_phrase}, {tinh}) cho sáng.",
        ),
    ),
    "giu_an_toan_tien": (
        (
            "Cất giấy tiền góc {dir}",
            "Bàn chi tiêu phía {dir}",
            "Soát sao kê hướng {dir}",
            "Khóa bảng quỹ góc {dir}",
            "Lưu hóa đơn ngăn {dir}",
        ),
        (
            ": {mon_phrase}, thêm {than_phrase}.",
            " ({mon_phrase}, {tinh}) giữ lòng vững.",
            " — {than_phrase}, mắt soi tinh.",
            ", mượn nét {tinh} rà kỹ.",
        ),
    ),
    "go_khuc_mac_tinh_cam": (
        (
            "Hẹn quán nhỏ phía {dir}",
            "Dạo bộ tuyến {dir}",
            "Ngồi tâm sự hướng {dir}",
            "Viết lời gửi góc {dir}",
            "Mở lời dịu phía {dir}",
        ),
        (
            ": {mon_phrase}, lại {than_phrase}.",
            ", có {tinh} bớt suy đoán xa.",
            " — không khí {mon_phrase}, dễ gần.",
            " ({than_phrase}, {tinh}) êm ái.",
        ),
    ),
    "huong_di_con_cai": (
        (
            "Kê bàn học nhìn {dir}",
            "Đọc truyện cùng góc {dir}",
            "Dựng kệ sách phía {dir}",
            "Treo lịch học mảng {dir}",
            "Thủ thỉ bên cửa {dir}",
        ),
        (
            ": {mon_phrase}, kèm {than_phrase}.",
            ", ánh {tinh} khơi tò mò.",
            " — {than_phrase}, giữ nếp đều.",
            " ({mon_phrase}, {tinh}) dễ tập trung.",
        ),
    ),
    "hoi_phuc_nang_luong": (
        (
            "Thở chậm sáng phía {dir}",
            "Góc nghỉ chiều hướng {dir}",
            "Chợp mắt trưa góc {dir}",
            "Pha trà ấm cạnh {dir}",
            "Nghe nhạc êm phía {dir}",
        ),
        (
            ": {mon_phrase}, cộng {than_phrase}.",
            ", nét {tinh} dịu căng đầu.",
            " — {than_phrase}, dễ ngủ sâu.",
            " ({mon_phrase}, {tinh}) rất êm.",
        ),
    ),
}

# Chủ đề Năm Cá Nhân tách lead × ý gọn (6 lead × 2 ý = 12 biến thể/thẻ/số, tránh lặp nguyên câu khi trùng py).
_TS_PY_LEAD_FRAMES: tuple[str, ...] = (
    "{y} số {n}: {idea}.",
    "Nhịp {n} của {y} gợi {idea}.",
    "Trong {y}, mã {n} nhắc {idea}.",
    "Vòng {y} (số {n}) hợp {idea}.",
    "Đà số {n} năm {y} chuộng {idea}.",
    "Suốt {y}, số {n} thiên {idea}.",
)

_TS_PY_IDEAS: dict[str, dict[int, tuple[str, str]]] = {
    "mo_rong_lam_an": {
        1: ("gieo đúng một dự án mũi nhọn", "mở thí điểm sản phẩm đầu tay"),
        2: ("bắt tay đối tác tin cậy", "chia sẻ nguồn lực hai bên"),
        3: ("làm mới cách truyền thông bán hàng", "kể câu chuyện sản phẩm sinh động"),
        4: ("khóa quy trình nền móng chắc", "chuẩn hóa vận hành trước khi tăng"),
        5: ("thử nghiệm thị trường mới linh hoạt", "xoay nhanh gói chào khách gọn"),
        6: ("chăm kỹ tệp khách cũ thân quen", "giữ chữ tín nâng mua lặp"),
        7: ("nghiên cứu sâu trước lúc rót vốn", "đo kỹ số liệu rồi mới chi"),
        8: ("tối ưu biên lãi chặng dài", "rà giá vốn tăng hiệu quả đơn"),
        9: ("dọn gọn mảng cũ kém hiệu quả", "khép đầu việc kéo chân lâu ngày"),
    },
    "doi_viec": {
        1: ("bước sang vai trò tự chủ hơn", "chủ động mở hướng nghề mới"),
        2: ("hâm nóng mạng lưới đồng nghiệp cũ", "nhờ mối quen giới thiệu cửa tốt"),
        3: ("chọn việc sáng tạo và trình bày", "phát huy khả năng nói viết"),
        4: ("rèn sâu chuyên môn tại chỗ", "dựng gốc tay nghề thật chắc"),
        5: ("mở cửa chuyển ngách nghề mới", "thử vai trò năng động khác hẳn"),
        6: ("cân bằng công việc và gia đình", "chọn bến đỡ áp lực nhà cửa"),
        7: ("học thêm chứng chỉ chuyên sâu", "nâng trình độ trước khi nhảy"),
        8: ("nhắm bậc quản lý rõ ràng", "đàm phán thu nhập theo năng lực"),
        9: ("khép vai trò cũ đã thấm mệt", "tạm biệt gọn gàng chương cũ"),
    },
    "giu_an_toan_tien": {
        1: ("mở tài khoản tiết kiệm mới", "đặt mục tiêu gom quỹ đầu năm"),
        2: ("minh bạch giấy tờ góp chung", "rõ ràng tỷ lệ khi chia vốn"),
        3: ("giảm khoản mua theo cảm hứng", "chậm tay lại trước sale bất chợt"),
        4: ("gửi tích lũy đều mỗi tháng", "giữ kỷ luật cắt phần dư đầu"),
        5: ("chừa ví phòng việc bất ngờ", "tách đệm tiền mặt dễ rút"),
        6: ("ưu tiên ngân sách chăm nhà cửa", "cất phần dành riêng gia đình"),
        7: ("soi bảng số trước mọi chi lớn", "đọc kỹ điều khoản từng gói"),
        8: ("xếp lại kỳ hạn khoản trả nợ", "tối ưu chi phí vay dài hạn"),
        9: ("thanh lý đồ dư thu tiền mặt", "dọn gọn đăng ký lặp phí thừa"),
    },
    "go_khuc_mac_tinh_cam": {
        1: ("nói thật mong mỏi bằng giọng êm", "mở câu trước thay vì giữ im"),
        2: ("lắng nghe nhường nhau nhịp thở", "đặt mình vào chỗ đối phương"),
        3: ("sưởi ấm lại bằng câu vui nhẹ", "thêm tiếng cười vào bữa ăn"),
        4: ("xây tin cậy từ lời hứa nhỏ", "đều đặn quan tâm chuyện thường"),
        5: ("đổi cảnh hẹn hò cho thoáng", "cùng đi chơi ngắn giải tỏa căng"),
        6: ("dành ân cần cho người thân nhà", "gác bớt việc ngoài buổi tối"),
        7: ("thấu hiểu lặng lẽ đỡ cãi dài", "chờ bình tĩnh hãy nói chuyện sâu"),
        8: ("chia đều giờ làm và giờ thương", "giữ hẹn riêng cuối tuần"),
        9: ("bỏ qua lỗi cũ cho lòng nhẹ", "khép lại hiểu lầm đã qua"),
    },
    "huong_di_con_cai": {
        1: ("để con tự chọn mục tiêu học", "tập trẻ tính tự lập sớm"),
        2: ("làm bạn kiên nhẫn bên con", "nhẹ nhàng nghe chuyện ở lớp"),
        3: ("nuôi khiếu kể chuyện và vẽ", "khơi trí tưởng tượng tự nhiên"),
        4: ("giữ đều giờ ngủ học tối", "dựng nếp sinh hoạt êm ả"),
        5: ("thêm trải nghiệm thực tế ngoài", "cho con khám phá môn mới"),
        6: ("vun bữa cơm nhà rộn cười", "tạo cảm giác an toàn ấm áp"),
        7: ("đón câu hỏi tò mò sâu sắc", "khích lệ con tự tìm đáp án"),
        8: ("tập con giữ tiền tiêu vặt", "dạy sớm giá trị tiết kiệm"),
        9: ("dạy con sẻ chia cảm thông", "rèn lòng tử tế quanh bạn"),
    },
    "hoi_phuc_nang_luong": {
        1: ("dựng nếp vận động buổi sáng", "khởi động nhẹ mỗi đầu ngày"),
        2: ("đặt giấc ngủ sâu lên đầu", "tắt đèn sớm dưỡng tinh thần"),
        3: ("nạp hứng qua vẽ hay đàn hát", "tìm thú vui tay chân thư giãn"),
        4: ("ăn nghỉ đúng giờ bớt khuya", "giữ lịch sinh hoạt thật đều"),
        5: ("trốn phố cuối tuần gần cây", "đổi gió ngoài trời cho nhẹ"),
        6: ("tự nấu bữa ngon chăm thân", "chọn món ấm dễ tiêu buổi tối"),
        7: ("tối yên đọc vài trang sách", "giảm tiếng ồn và ánh sáng gắt"),
        8: ("cân giờ làm tránh quá tải", "chia nhỏ ca nghỉ giữa buổi"),
        9: ("gác bớt việc thừa nhẹ vai", "từ chối gọn những hẹn không gấp"),
    },
}

_NAME_HARMONY_COPY: dict[str, dict[str, tuple[str, ...]]] = {
    "hoa_nhip": {
        "mo_rong_lam_an": (
            "Tên gọi đồng pha gốc, dễ tạo tin.",
            "Âm tên khớp hướng đi, khách nhớ lâu.",
            "Nhịp tên thống nhất, uy tín bật rõ.",
            "Cách gọi liền mạch, đối tác yên tâm.",
        ),
        "doi_viec": (
            "Tên quen hợp đích, dễ ghi điểm.",
            "Âm tên hài hòa, tự tin ứng tuyển.",
            "Xưng hô nhất quán, hồ sơ sáng gọn.",
            "Nhịp tên đồng điệu, dễ kết nối mới.",
        ),
        "giu_an_toan_tien": (
            "Âm tên ổn định, thương lượng điềm đạm.",
            "Nhịp tên cân bằng, bớt chi nóng vội.",
            "Gốc tên đồng pha, giữ đều tích lũy.",
            "Tên gọi vững vàng, dễ bám ngân sách.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Nhịp tên thuận nhau, mở lời tự nhiên.",
            "Âm tên dịu hòa, gỡ nút êm ái.",
            "Tên đồng nhịp, nghe rất chân thành.",
            "Cách gọi ấm áp, giảm hiểu lầm nhỏ.",
        ),
        "huong_di_con_cai": (
            "Tên nhất quán, gương sống thẳng thắn.",
            "Nhịp tên đồng điệu, nhà thêm ấm áp.",
            "Gốc tên hòa hợp, giữ vững lời hứa.",
            "Âm tên dịu êm, gần gũi với trẻ.",
        ),
        "hoi_phuc_nang_luong": (
            "Tên gốc hòa hợp, lòng đỡ giằng co.",
            "Âm tên êm tai, nhẹ giữa ngày bận.",
            "Nhịp tên thuận chiều, ngủ nhanh sâu hơn.",
            "Cách gọi bình ổn, tâm trí thư thái.",
        ),
    },
    "lech_nhip": {
        "mo_rong_lam_an": (
            "Tên phụ gợi góc lạ, tiện chào khách.",
            "Hai nhịp bù nhau, tiếp thị linh hoạt.",
            "Sắc tên phụ tươi, mở thêm tệp mới.",
            "Hai cách gọi tạo điểm nhấn khác biệt.",
        ),
        "doi_viec": (
            "Tên hiện tại tươi, hợp rẽ mảng khác.",
            "Hai âm tên đẩy đà chuyển vai rộng.",
            "Nét tên phụ giúp hồ sơ nổi riêng.",
            "Sắc tên linh hoạt, mở nhiều lựa chọn.",
        ),
        "giu_an_toan_tien": (
            "Hai nhịp khác nhẹ, nhắc giữ kỷ luật.",
            "Độ lệch tên gợi rà kỹ số lớn.",
            "Sắc tên ưa mới, chốt trần chi tuần.",
            "Khác nhịp tên khuyên tách rõ hai ví.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Độ bù trừ giúp hiểu góc người kia.",
            "Hai sắc tên tập bài lắng nghe bền.",
            "Khác nhịp nhắc nói thẳng tránh lệch ý.",
            "Sắc tên đa chiều, dịu khi kiên nhẫn.",
        ),
        "huong_di_con_cai": (
            "Màu tên linh hoạt, đổi cách khen trẻ.",
            "Hai nhịp gợi kèm kỷ luật và chơi.",
            "Sắc bù trừ hợp cá tính đa dạng.",
            "Cách gọi mới mẻ, khơi hứng sáng tạo.",
        ),
        "hoi_phuc_nang_luong": (
            "Hai sắc tên dễ mỏi, chừa giờ tĩnh.",
            "Khác nhịp gây phân tâm, giảm đa nhiệm.",
            "Tên phụ sôi nổi, giữ góc yên sáng.",
            "Cân bằng hai nhịp bằng ngủ trưa ngắn.",
        ),
    },
    "don_ban": {
        "mo_rong_lam_an": (
            "Một tên mộc mạc, giữ chữ tín thẳng.",
            "Không tách tên phụ, bám giá trị lõi.",
            "Nhịp tên thuần, thông điệp bán rõ.",
            "Cách gọi giản dị, dễ gần khách quen.",
        ),
        "doi_viec": (
            "Kể chuyện nghề giản dị, chân thật.",
            "Một tên gốc tạo vẻ vững chãi.",
            "Nhịp tên gọn, nhấn vào thành quả.",
            "Giữ nguyên tên mộc, tạo niềm tin.",
        ),
        "giu_an_toan_tien": (
            "Lớp tên gọn, chi bám thẳng số.",
            "Không pha tên phụ, ngân sách rõ.",
            "Một nhịp thuần chuộng tích lũy sạch.",
            "Giữ giản dị để soát dòng tiền.",
        ),
        "go_khuc_mac_tinh_cam": (
            "Chưa có tên phụ, chân thành đi trước.",
            "Tên gốc đơn sơ, đối thoại thẳng lòng.",
            "Nhịp gọn nhắc nói ít vòng vo.",
            "Giữ mộc mạc cho hai bên yên.",
        ),
        "huong_di_con_cai": (
            "Tên giản dị, quý giờ nghe con kể.",
            "Không tách tên phụ, cứ gần bên con.",
            "Một nhịp thuần nuôi sự ấm áp.",
            "Bình dị mỗi tối là quà lớn nhất.",
        ),
        "hoi_phuc_nang_luong": (
            "Bỏ nhẹ tên gọi, theo dõi giấc ngủ.",
            "Giữ tối giản cho tâm đỡ mang nặng.",
            "Một nhịp gọn, chăm thân từ cơ bản.",
            "Mộc mạc giúp đầu óc dễ thả lỏng.",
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

_COMPAT_PHRASES: dict[str, tuple[str, ...]] = {
    "binh_hoa": (
        "Ngày hòa tuổi, dễ nhẹ đầu.",
        "Khá thuận khí riêng hôm đó.",
        "Không xung tuổi, làm gọn thôi.",
        "Nhịp ngày êm với bản mệnh.",
        "Thuận tay khi hẹn việc chính.",
        "Khí ngày lành, bước vừa tầm.",
    ),
    "luc_xung_chi": (
        "Hơi xung tuổi, chọn việc gọn.",
        "Chệch nhẹ nhịp, chừa biên trống.",
        "Ngược tuổi chút, tránh lịch gấp.",
        "Nên đi chậm khi gặp việc lớn.",
        "Hẹn gọn giờ rồi về nghỉ sớm.",
        "Giữ dự phòng thời gian di chuyển.",
    ),
    "thien_khac_dia_xung": (
        "Hơi gắt tuổi, ưu tiên rà soát.",
        "Khí ngược rõ, lùi chốt sang mai.",
        "Tránh cam kết miệng trong ngày.",
        "Giữ nhịp chậm, soát kỹ giấy.",
        "Lùi việc ký nặng sang hôm sau.",
        "Tạm hoãn tranh luận chuyện nhạy.",
    ),
}

_PM_PLAIN: dict[int, tuple[str, ...]] = {
    1: ("tháng cá nhân 1 mở ý nhỏ", "tháng cá nhân 1 gieo bước đầu", "tháng cá nhân 1 thử nhẹ"),
    2: ("tháng cá nhân 2 chuộng lắng nghe", "tháng cá nhân 2 hợp phối hợp", "tháng cá nhân 2 dịu nhịp"),
    3: ("tháng cá nhân 3 bật giao tiếp", "tháng cá nhân 3 sáng ý mới", "tháng cá nhân 3 dễ chia sẻ"),
    4: ("tháng cá nhân 4 cần nền nếp", "tháng cá nhân 4 giữ kỷ luật", "tháng cá nhân 4 rèn đều"),
    5: ("tháng cá nhân 5 xoay linh hoạt", "tháng cá nhân 5 dễ đổi mới", "tháng cá nhân 5 thoáng hơn"),
    6: ("tháng cá nhân 6 hướng mái ấm", "tháng cá nhân 6 chăm người thân", "tháng cá nhân 6 chuộng ấm"),
    7: ("tháng cá nhân 7 hợp rà sâu", "tháng cá nhân 7 soi kỹ số", "tháng cá nhân 7 cần yên"),
    8: ("tháng cá nhân 8 chốt kết quả", "tháng cá nhân 8 đo hiệu quả", "tháng cá nhân 8 rõ đích"),
    9: ("tháng cá nhân 9 buông việc thừa", "tháng cá nhân 9 dọn cho gọn", "tháng cá nhân 9 khép cũ"),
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


def _resolve_birth_location(
    birth_province: str | None = None,
    birth_longitude: float | None = None,
) -> tuple[str | None, float | None, str | None]:
    """Chuẩn hóa nơi sinh & kinh độ theo fail-closed, khớp `bao_menh_pdf` (không phản chiếu giá trị gốc)."""
    prov_clean: str | None = None
    if birth_province is not None:
        if not isinstance(birth_province, str):
            raise ValueError("Tỉnh/thành sinh chưa hợp lệ.")
        prov_clean = birth_province.strip() or None
        if prov_clean is not None and len(prov_clean) > 80:
            raise ValueError("Tỉnh/thành sinh vượt quá độ dài cho phép.")

    explicit_lon: float | None = None
    if birth_longitude is not None:
        if isinstance(birth_longitude, bool) or not isinstance(birth_longitude, (int, float)):
            raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].")
        num = float(birth_longitude)
        if not math.isfinite(num) or not (-180.0 <= num <= 180.0):
            raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].")
        explicit_lon = num

    resolved_lon = resolve_longitude(birth_longitude=explicit_lon, birth_province=prov_clean)
    resolved_mien = province_mien(prov_clean)
    return prov_clean, resolved_lon, resolved_mien


def _parse_birth_datetime(
    raw: str | None,
    timezone: str = DEFAULT_TIMEZONE,
    birth_mien: str | None = None,
) -> tuple[str | None, date | None]:
    """Chuẩn hóa ngày giờ sinh qua `doi_gio.gio_chuan` (ADR-0040) và giữ nguyên offset `+07:00` để không lùi đúp."""
    if not raw or not str(raw).strip():
        return None, None
    s = str(raw).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            d = date.fromisoformat(s)
            return f"{d.isoformat()}T12:00:00", d
        except ValueError:
            return None, None
    norm = doi_gio.norm_iso_z(s.replace(" ", "T"))
    norm = doi_gio.gio_chuan(norm, timezone, birth_mien)
    try:
        dt = datetime.fromisoformat(norm)
    except ValueError:
        return None, None
    return dt.isoformat(timespec="seconds"), dt.date()


def _normalize_gender(gender: str | None) -> tuple[str, bool]:
    g = unicodedata.normalize("NFC", str(gender or "")).strip().casefold()
    if g in ("nữ", "nu", "f", "female"):
        return "nữ", True
    if g in ("nam", "m", "male"):
        return "nam", True
    return "nam", False


@lru_cache(maxsize=1)
def _load_verified_pd_sources() -> MappingProxyType[str, tuple[MappingProxyType[str, str], ...]]:
    """Đọc fail-closed `manifest.json["public_domain"] is True` cho từng môn (trả bản bất biến)."""
    by_engine: dict[str, list[MappingProxyType[str, str]]] = {}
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
        by_engine.setdefault(engine_key, []).append(
            MappingProxyType({"book_id": book_id, "title_vi": title})
        )
    return MappingProxyType({k: tuple(v) for k, v in by_engine.items()})


def _hour_bucket_bounds(hour_bucket: int) -> tuple[int, int]:
    """Đổi mã canh giờ `0..12` (0=00h, 1..11=2h/canh, 12=23h) thành `(start_h, end_h)`."""
    if hour_bucket == 0:
        return 0, 0
    if hour_bucket == 12:
        return 23, 23
    if 1 <= hour_bucket <= 11:
        start_h = hour_bucket * 2 - 1
        return start_h, start_h + 1
    raise ValueError(f"hour_bucket không hợp lệ: {hour_bucket!r}")


def _pick_rep_time_for_solar_term(
    year: int, month: int, day: int, hour_bucket: int, tiet_khi_so: int, tz: Any
) -> datetime:
    """Chọn phút đại diện đầu/cuối canh giờ có đúng chỉ số tiết khí `tiet_khi_so`."""
    start_h, end_h = _hour_bucket_bounds(hour_bucket)
    start_dt = datetime(year, month, day, start_h, 0, tzinfo=tz)
    if tiet_khi_hien_tai(start_dt)[0] == tiet_khi_so:
        return start_dt
    end_dt = datetime(year, month, day, end_h, 59, tzinfo=tz)
    if tiet_khi_hien_tai(end_dt)[0] == tiet_khi_so:
        return end_dt
    raise ValueError(
        f"Không tìm thấy phút khớp tiết khí {tiet_khi_so} trong khung giờ {hour_bucket}"
    )


@lru_cache(maxsize=128)
def _cached_ky_mon_snapshot(
    year: int, month: int, day: int, hour_bucket: int, tiet_khi_so: int
) -> tuple[MappingProxyType[str, Any], tuple[MappingProxyType[str, str], ...]]:
    """Cache bàn Kỳ Môn `chabu` theo `(ngày, canh giờ 0..12, chỉ số tiết khí 0..23)` — 0 PII, bản bất biến."""
    rep_dt = _pick_rep_time_for_solar_term(
        year, month, day, hour_bucket, tiet_khi_so, _GIO_LAP_LA
    )
    km = cast_ky_mon(
        rep_dt.year, rep_dt.month, rep_dt.day, rep_dt.hour, rep_dt.minute, method="chabu"
    )
    bai_cuc = km.get("bai_cuc") or {}
    mon_by_cung = {c["cung_vn"]: c for c in (km.get("mon") or []) if isinstance(c, dict)}
    tinh_by_cung = {c["cung_vn"]: c for c in (km.get("tinh") or []) if isinstance(c, dict)}
    than_by_cung = {c["cung_vn"]: c for c in (km.get("than") or []) if isinstance(c, dict)}

    cells: list[MappingProxyType[str, str]] = []
    for cung_vn, m in mon_by_cung.items():
        ti = tinh_by_cung.get(cung_vn, {})
        th = than_by_cung.get(cung_vn, {})
        cells.append(
            MappingProxyType(
                {
                    "cung": _strip_cjk(cung_vn),
                    "direction": _strip_cjk(m.get("direction", "")),
                    "mon": _strip_cjk(m.get("mon_vn", "")),
                    "mon_element": _strip_cjk(m.get("ngu_hanh", "")).lower(),
                    "tinh": _strip_cjk(ti.get("tinh_vn", "")),
                    "than": _strip_cjk(th.get("than_vn", "")),
                }
            )
        )
    meta = MappingProxyType(
        {
            "method": "chabu",
            "duong_am": _strip_cjk(bai_cuc.get("duong_am", "")),
            "cuc_so": bai_cuc.get("cuc_so"),
            "nguyen": _strip_cjk(bai_cuc.get("nguyen", "")),
            "tiet_khi_vn": _strip_cjk(km.get("tiet_khi_vn", "")),
        }
    )
    return meta, tuple(cells)


@lru_cache(maxsize=128)
def _cached_trach_nhat_base(
    as_of_date_iso: str, tz_name: str
) -> MappingProxyType[str, Any]:
    """Cache nền lịch Trạch Nhật 7 ngày theo `(ngày hỏi, múi giờ)` — 0 năm sinh, 0 PII, bản bất biến."""
    tn = scan_trach_nhat_range(as_of_date_iso, days=7, timezone=tz_name, birth_year=None)
    items = tn.get("items") or []
    best = max(items, key=lambda x: (int(x.get("summary_score", 0)), -len(x.get("flags_ky") or [])))
    avoid = min(items, key=lambda x: (int(x.get("summary_score", 0)), -len(x.get("flags_ky") or [])))
    best_delta = (date.fromisoformat(best["date"]) - _TRACH_NHAT_ANCHOR).days
    return MappingProxyType(
        {
            "window_days": tn.get("days", 7),
            "best_stem_i": best_delta % 10,
            "best_branch_i": (4 + best_delta) % 12,
            "best_day": MappingProxyType(
                {
                    "date": best["date"],
                    "lunar_label": best["lunar"]["label"],
                    "can_chi_day": _strip_cjk(best["can_chi"]["day"]),
                    "truc": _strip_cjk(best["truc"]["ten"]),
                    "hoang_dao": bool(best["hoang_hac"]["is_hoang_dao"]),
                    "hoang_hac_ten": _strip_cjk(best["hoang_hac"]["ten"]),
                    "tu": _strip_cjk(best["nhi_thap_bat_tu"]["ten_day_du"]),
                    "score": int(best["summary_score"]),
                    "flags_ky_count": len(best.get("flags_ky") or []),
                }
            ),
            "avoid_day": MappingProxyType(
                {
                    "date": avoid["date"],
                    "lunar_label": avoid["lunar"]["label"],
                    "can_chi_day": _strip_cjk(avoid["can_chi"]["day"]),
                    "truc": _strip_cjk(avoid["truc"]["ten"]),
                    "flags_ky_count": len(avoid.get("flags_ky") or []),
                    "score": int(avoid["summary_score"]),
                }
            ),
        }
    )


def _extract_trach_nhat(
    as_of_date_iso: str, birth_year: int | None, tz_name: str
) -> dict[str, Any]:
    base = _cached_trach_nhat_base(as_of_date_iso, tz_name)
    compat_loai = ""
    compat_note: str | None = None
    if birth_year is not None:
        ys_owner = (birth_year - 4) % 10
        yb_owner = (birth_year - 4) % 12
        is_chi_xung = int(base["best_branch_i"]) == (yb_owner + 6) % 12
        is_can_khac = (int(base["best_stem_i"]) - ys_owner) % 10 in (4, 6)
        if is_chi_xung and is_can_khac:
            compat_loai = "thien_khac_dia_xung"
        elif is_chi_xung:
            compat_loai = "luc_xung_chi"
        else:
            compat_loai = "binh_hoa"
        compat_map = {
            "binh_hoa": "Hòa nhịp với tuổi bản mệnh",
            "luc_xung_chi": "Có điểm xung nhẹ với tuổi, nên ưu tiên việc gọn",
            "thien_khac_dia_xung": "Nhịp ngày đối ngược tuổi, nên chọn thêm ngày êm khác nếu việc lớn",
        }
        compat_note = compat_map.get(compat_loai)

    return {
        "window_days": base["window_days"],
        "best_day": {
            **base["best_day"],
            "compat_loai": compat_loai,
            "compat_note": compat_note,
        },
        "avoid_day": dict(base["avoid_day"]),
    }


def _extract_ky_mon(card_id: str, as_of_dt: datetime) -> dict[str, Any]:
    hour_bucket = (as_of_dt.hour + 1) // 2
    tiet_khi_so = tiet_khi_hien_tai(
        datetime(
            as_of_dt.year,
            as_of_dt.month,
            as_of_dt.day,
            as_of_dt.hour,
            as_of_dt.minute,
            tzinfo=_GIO_LAP_LA,
        )
    )[0]
    meta, cells = _cached_ky_mon_snapshot(
        as_of_dt.year, as_of_dt.month, as_of_dt.day, hour_bucket, tiet_khi_so
    )
    prefs = _KM_PREFS[card_id]

    def _score(cell: MappingProxyType[str, str]) -> tuple[int, int, str]:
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


@lru_cache(maxsize=128)
def _cached_mai_hoa_snapshot(
    year: int,
    month: int,
    day: int,
    hour_bucket: int,
    tiet_khi_so: int,
    tz_name: str,
    offset_min: int,
) -> MappingProxyType[str, Any]:
    """Cache quẻ Mai Hoa theo `(ngày giờ lập lá, canh giờ 0..12, tiết khí, múi giờ, offset)` — 0 PII, bản bất biến."""
    rep_tz = dt_timezone(timedelta(minutes=offset_min))
    rep_dt = _pick_rep_time_for_solar_term(year, month, day, hour_bucket, tiet_khi_so, rep_tz)
    mh = cast_mai_hoa_hourly(rep_dt.isoformat(timespec="seconds"), timezone=tz_name)
    td = mh.get("the_dung_relation") or {}
    kv = mh.get("khong_vong") or {}
    return MappingProxyType(
        {
            "chanh": _strip_cjk((mh.get("chanh") or {}).get("name_vi", "")),
            "ho": _strip_cjk((mh.get("ho") or {}).get("name_vi", "")),
            "bien": _strip_cjk((mh.get("bien") or {}).get("name_vi", "")),
            "moving_line": int(mh.get("moving_line") or 1),
            "the_dung_code": str(td.get("code") or "bi_hoa"),
            "hour_in_void": bool(kv.get("hour_in_void")),
        }
    )


def _extract_mai_hoa(as_of_dt: datetime, tz_name: str) -> dict[str, Any]:
    local_dt = gio_lap_la(as_of_dt.isoformat(timespec="seconds"), tz_name)
    tiet_khi_so = tiet_khi_hien_tai(local_dt)[0]
    hour_bucket = (local_dt.hour + 1) // 2
    offset_min = int((local_dt.utcoffset() or timedelta(0)).total_seconds() // 60)
    return dict(
        _cached_mai_hoa_snapshot(
            local_dt.year,
            local_dt.month,
            local_dt.day,
            hour_bucket,
            tiet_khi_so,
            tz_name,
            offset_min,
        )
    )


@lru_cache(maxsize=64)
def _cached_luu_nguyet_generic(ref_year: int) -> MappingProxyType[str, Any]:
    """Cache khung Lưu Nguyệt chung (không ngày sinh) theo `ref_year` — 0 PII, bản bất biến."""
    ref_cc = _year_can_chi(ref_year)
    pillar = compute_luu_nien_pillar_by_year(ref_year)
    months_raw = _compute_luu_nguyet(pillar["stem"], ref_year)
    favorable = months_raw[0] if months_raw else {"month_index": 1, "stem": "", "branch": "", "tiet_khi": ""}
    slow = months_raw[5] if len(months_raw) > 5 else favorable
    return MappingProxyType(
        {
            "personalized": False,
            "reference_year": ref_year,
            "year_can_chi": ref_cc,
            "overall_verdict": "trung",
            "dung_element": "",
            "day_element": "",
            "thap_than_year": "",
            "favorable_months": (
                MappingProxyType(
                    {
                        "month_index": int(favorable["month_index"]),
                        "can_chi": f"{favorable['stem']} {favorable['branch']}".strip(),
                        "tiet_khi": _strip_cjk(favorable.get("tiet_khi", "")),
                    }
                ),
            ),
            "slow_months": (
                MappingProxyType(
                    {
                        "month_index": int(slow["month_index"]),
                        "can_chi": f"{slow['stem']} {slow['branch']}".strip(),
                        "tiet_khi": _strip_cjk(slow.get("tiet_khi", "")),
                    }
                ),
            ),
            "note_vi": "Chưa có ngày giờ sinh nên phần tháng chỉ dựng khung lịch tiết khí chung của năm.",
        }
    )


def _extract_luu_nguyet(
    birth_dt_str: str | None,
    gender_norm: str,
    has_gender: bool,
    ref_year: int,
    tz_name: str,
    *,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
) -> dict[str, Any]:
    ref_cc = _year_can_chi(ref_year)
    if not birth_dt_str:
        gen = _cached_luu_nguyet_generic(ref_year)
        return {
            **gen,
            "favorable_months": [dict(m) for m in gen["favorable_months"]],
            "slow_months": [dict(m) for m in gen["slow_months"]],
        }

    bt = cast_bat_tu(
        birth_datetime_local=birth_dt_str,
        timezone=tz_name,
        gender=gender_norm,
        birth_longitude=birth_longitude,
        birth_mien=birth_mien,
    )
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
        py_val = int(ts_personal_year(birth_date.day, birth_date.month, ref_year)["value"])
        pm_val = int(
            ts_personal_month(birth_date.day, birth_date.month, ref_year, as_of_dt.month)["value"]
        )
        lp_val = int(ts_life_path(birth_date.day, birth_date.month, birth_date.year)["value"])
        expr_val = int(
            ts_name_number_per_parts(
                clean_birth_name, "pythagorean", "all", "Số Sứ Mệnh", "vn"
            )["value"]
        )
        if clean_current_name:
            minor_expr = int(
                ts_name_number_per_parts(
                    clean_current_name, "pythagorean", "all", "Sứ Mệnh phụ", "vn"
                )["value"]
            )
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


_OPENER_PREFIX_BY_EL: dict[str, tuple[str, ...]] = {
    "mộc": (
        "Đang lúc {style} — {lens}.",
        "Hợp lối {style}: {lens}.",
        "Chọn cách {lens} ({style}).",
        "Gợi ý {lens}, đúng nét {style}.",
    ),
    "hỏa": (
        "Vốn {style}; lần này {lens}.",
        "Nét {style} nhắc {lens}.",
        "Cứ {lens} với {style}.",
        "Ưu tiên {lens} ({style}).",
    ),
    "thổ": (
        "Giữ {style}: {lens}.",
        "Thế {style} gợi {lens}.",
        "Đi theo {lens} — {style}.",
        "Hãy {lens} — giữ {style}.",
    ),
    "kim": (
        "Theo lối {style}, hãy {lens}.",
        "Điểm {style} mở hướng {lens}.",
        "Nhờ {lens} giữ nhịp {style}.",
        "Nhịp {style}: {lens}.",
    ),
    "thủy": (
        "Sẵn {style}, nên {lens}.",
        "Mạch {style} khuyên {lens}.",
        "Khéo {lens} nhờ {style}.",
        "Thuận {lens} ({style}).",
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

# Tách câu Mai Hoa thành 2 mảnh độc lập (6 đầu × 6 đuôi × 3 gợi ý, luôn dệt hào động {step}).
_MH_HEAD_BY_CODE: dict[str, tuple[str, ...]] = {
    "bi_hoa": (
        "Đồng pha ({step}):",
        "Mạch {c} thuận {b}, {step}:",
        "Khớp nhịp tại {step}:",
        "{c} nối {b} ở {step} —",
        "Ngang lực {step} ({c}→{b}):",
        "Quẻ {c}–{b} tại {step}:",
    ),
    "dung_sinh_the": (
        "Gió đẩy nhẹ ({step}):",
        "Dòng {c} nâng {b}, {step}:",
        "Trợ lực tại {step}:",
        "{c} sang {b} ở {step} —",
        "Có đà {step} ({c}→{b}):",
        "Thuận chiều {c}–{b}, {step}:",
    ),
    "the_sinh_dung": (
        "Phân bổ lực ({step}):",
        "Đường {c} rót {b}, {step}:",
        "Giữ sức ở {step}:",
        "{c} chuyển {b} tại {step} —",
        "Dàn đều {step} ({c}→{b}):",
        "Tản lực {c}–{b}, {step}:",
    ),
    "the_khac_dung": (
        "Cầm nhịp ({step}):",
        "Từ {c} dẫn {b}, {step}:",
        "Rõ khung ở {step}:",
        "{c} hướng {b} tại {step} —",
        "Chủ động {step} ({c}→{b}):",
        "Nắm trục {c}–{b}, {step}:",
    ),
    "dung_khac_the": (
        "Cản nhẹ ({step}):",
        "Gặp {c} đổi {b}, {step}:",
        "Soát kỹ tại {step}:",
        "{c} chuyển {b} ở {step} —",
        "Ngược gió {step} ({c}→{b}):",
        "Hạ tốc {c}–{b}, {step}:",
    ),
}

_MH_TAIL_FRAMES: tuple[str, ...] = (
    "ưu tiên {short_hint}.",
    "cứ {short_hint} đều tay.",
    "{short_hint} rồi mới tăng.",
    "giữ {short_hint} trước hết.",
    "bắt đầu từ {short_hint}.",
    "chọn {short_hint} cho chắc.",
)

_MH_SHORT_HINTS: dict[str, dict[str, tuple[str, ...]]] = {
    "mo_rong_lam_an": {
        "bi_hoa": ("vai trò rõ", "chia phần gọn", "đồng thuận sớm"),
        "dung_sinh_the": ("kèo vừa tầm", "đơn vừa sức", "bước thử nhẹ"),
        "the_sinh_dung": ("vốn thử nhỏ", "bung từng nấc", "nhịp chi chậm"),
        "the_khac_dung": ("điều khoản rõ", "ghi cam kết", "khung giá nét"),
        "dung_khac_the": ("thử cỡ nhỏ", "kiểm nghiệm dần", "bớt vội tăng"),
    },
    "doi_viec": {
        "bi_hoa": ("cầu nối cũ", "lời chào đẹp", "quan hệ bền"),
        "dung_sinh_the": ("hỏi văn hóa", "xem đội ngũ", "soi môi trường"),
        "the_sinh_dung": ("quỹ đệm sẵn", "dự phòng sống", "biên an toàn"),
        "the_khac_dung": ("đúng tiêu chí", "bám thước đo", "rõ mục tiêu"),
        "dung_khac_the": ("quan sát thêm", "chờ tín hiệu", "đọc kỹ vòng"),
    },
    "giu_an_toan_tien": {
        "bi_hoa": ("tách hai ví", "ngăn thu chi", "bảng riêng biệt"),
        "dung_sinh_the": ("kênh an toàn", "tích lũy bền", "gốc bền vững"),
        "the_sinh_dung": ("ghi từng khoản", "soát chi lẻ", "nhật ký ví"),
        "the_khac_dung": ("trần chi tuần", "hạn mức rõ", "ngưỡng an toàn"),
        "dung_khac_the": ("tiền mặt linh", "đệm thanh khoản", "quỹ xoay sẵn"),
    },
    "go_khuc_mac_tinh_cam": {
        "bi_hoa": ("lời chân thành", "mở câu dịu", "giọng hiền hòa"),
        "dung_sinh_the": ("nghe trọn vẹn", "không ngắt lời", "kiên nhẫn nghe"),
        "the_sinh_dung": ("ranh giới nghỉ", "tự chăm lòng", "dưỡng cảm xúc"),
        "the_khac_dung": ("nói không trách", "nhẹ bỏ lỗi", "lựa lời êm"),
        "dung_khac_the": ("chờ nguội gỡ", "khoảng yên riêng", "chậm đối thoại"),
    },
    "huong_di_con_cai": {
        "bi_hoa": ("gương nhẹ nhàng", "đồng hành tự nhiên", "kề vai bền"),
        "dung_sinh_the": ("sở thích lành", "khích lệ vui", "trò hay bổ"),
        "the_sinh_dung": ("con tự quyết", "trao việc nhỏ", "tự tin chọn"),
        "the_khac_dung": ("giờ học chơi", "lịch cân bằng", "nếp ổn định"),
        "dung_khac_the": ("bớt lịch học", "hỏi con mệt", "nhẹ kỳ vọng"),
    },
    "hoi_phuc_nang_luong": {
        "bi_hoa": ("ăn ấm ngủ", "nhịp đều đặn", "nếp nhẹ nhàng"),
        "dung_sinh_the": ("thở chỗ thoáng", "nắng dịu sáng", "gió mát nhẹ"),
        "the_sinh_dung": ("tắt máy sớm", "bớt việc phụ", "dọn giờ tối"),
        "the_khac_dung": ("bỏ hẹn gấp", "gọn lịch tối", "cắt phần thừa"),
        "dung_khac_the": ("giãn vai giờ", "thở chậm rãi", "nhả căng lưng"),
    },
}

_VOID_HEADS: tuple[str, ...] = (
    "Giờ hỏi hơi lửng,",
    "Còn biến nhỏ ẩn,",
    "Tín hiệu chưa kín,",
    "Nhịp giờ hơi trôi,",
    "Đầu mối còn mờ,",
    "Chưa nên vội chốt,",
)
_VOID_TAILS: tuple[str, ...] = (
    "soát lại gốc trước.",
    "xác minh thêm nguồn.",
    "đừng tin lời miệng.",
    "kiểm chéo một lượt.",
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
    verdict_key = ln.get("overall_verdict", "trung")
    compat_loai = str(tn["best_day"].get("compat_loai") or "")
    harmony_key = ts.get("name_harmony", "don_ban")
    tt_name = ln.get("thap_than_year") or ""
    sig = (
        el_idx, dung_idx, py_idx, pm_idx, lp_val, fav_m, slow_m,
        tt_name, verdict_key, harmony_key, compat_loai,
        fav.get("can_chi", ""), slow.get("can_chi", ""),
    )

    el_style_opts = _ELEMENT_STYLE[el_key]
    style_text = el_style_opts[_pick_idx(card_id, "style", len(el_style_opts), sig)]
    if ln["personalized"] and tt_name in _TT_CARD_LENS[card_id]:
        lens_opts = _TT_CARD_LENS[card_id][tt_name]
        lens_text = lens_opts[_pick_idx(card_id, "lens", len(lens_opts), sig)]
        op_opts = _OPENER_PREFIX_BY_EL[el_key]
        base_opener = op_opts[_pick_idx(card_id, "opener", len(op_opts), sig)].format(
            style=style_text, lens=lens_text
        )
        bridge_opts = _DUNG_BRIDGE_BY_EL[card_id][dung_key]
        opener = f"{base_opener} {bridge_opts[_pick_idx(card_id, 'bridge', len(bridge_opts), sig)]}"
    else:
        opener = f"Khi chưa có ngày giờ sinh, cứ {style_text} và nghe lại nhịp thật."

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
    if compat_loai in _COMPAT_PHRASES:
        c_opts = _COMPAT_PHRASES[compat_loai]
        tn_line = f"{tn_line} {c_opts[_pick_idx(card_id, 'tn_compat', len(c_opts), sig)]}"

    km_opens, km_closes = _KM_PARTS[card_id]
    km_open = km_opens[_pick_idx(card_id, "km_open", len(km_opens), sig)]
    km_close = km_closes[_pick_idx(card_id, "km_close", len(km_closes), sig)]
    km_line = f"{km_open}{km_close}".format(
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
        v_head = _VOID_HEADS[_pick_idx(card_id, "void_h", len(_VOID_HEADS), sig)]
        v_tail = _VOID_TAILS[_pick_idx(card_id, "void_t", len(_VOID_TAILS), sig)]
        mh_line = f"{mh_line} {v_head} {v_tail}"

    if py_idx >= 1:
        lead_tpl = _TS_PY_LEAD_FRAMES[_pick_idx(card_id, "ts_lead", len(_TS_PY_LEAD_FRAMES), sig)]
        idea_opts = _TS_PY_IDEAS[card_id][py_idx]
        idea_txt = idea_opts[_pick_idx(card_id, "ts_idea", len(idea_opts), sig)]
        ts_line = lead_tpl.format(y=ref_year, n=py_idx, idea=idea_txt)
        extras: list[str] = []
        if pm_idx in _PM_PLAIN:
            pm_opts = _PM_PLAIN[pm_idx]
            extras.append(pm_opts[_pick_idx(card_id, "ts_pm", len(pm_opts), sig)])
        if lp_val in _LP_PLAIN:
            extras.append(f"cộng {_LP_PLAIN[lp_val]}")
        if extras:
            ext_join = ", ".join(extras)
            ext_tpls = (f" ({ext_join}).", f" — {ext_join}.", f"; {ext_join}.")
            ts_line = f"{ts_line[:-1]}{ext_tpls[_pick_idx(card_id, 'ts_ext', len(ext_tpls), sig)]}"
    else:
        ts_line = f"Lịch dương {ref_year} sẽ nối nhịp số rõ hơn ngay khi thêm ngày tháng sinh."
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
    birth_province: str | None = None,
    birth_longitude: float | None = None,
) -> dict[str, Any]:
    """Giải đáp tất định 0-LLM cho một trong 6 Thẻ Tâm Sự Đời Thực.

    Tuyệt đối Zero-PII: không trả họ tên gốc, tên không dấu, ngày giờ sinh thô hay năm sinh thô.
    """
    t0 = time.perf_counter()
    cid = str(card_id or "").strip()
    if cid not in _CARD_MAP:
        valid = ", ".join(_CARD_MAP.keys())
        raise ValueError(f"card_id không hợp lệ: {cid!r}. Chỉ chấp nhận: {valid}")

    _, resolved_lon, birth_mien = _resolve_birth_location(
        birth_province=birth_province,
        birth_longitude=birth_longitude,
    )

    raw_tz = str(timezone or DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    tz_name = doi_gio.mui_hien_tai(raw_tz)
    as_of_dt = _parse_as_of(as_of_iso, tz_name)
    ref_year = int(reference_year) if reference_year is not None else as_of_dt.year
    ref_cc = _year_can_chi(ref_year)
    lap_xuan_dt = _lap_xuan_local(ref_year, tz_name)

    birth_dt_str, birth_date = _parse_birth_datetime(
        birth_datetime_local, raw_tz, birth_mien=birth_mien
    )
    # Trạch Nhật so tuổi theo trụ năm tiết khí Lập Xuân (khớp Bát Tự, tránh lệch năm dương lịch đầu năm).
    birth_year = (
        nam_lap_xuan(gio_lap_la(birth_dt_str, tz_name))
        if birth_dt_str is not None
        else None
    )
    gender_norm, has_gender = _normalize_gender(gender)

    tn = _extract_trach_nhat(as_of_dt.date().isoformat(), birth_year, tz_name)
    km = _extract_ky_mon(cid, as_of_dt)
    mh = _extract_mai_hoa(as_of_dt, tz_name)
    ln = _extract_luu_nguyet(
        birth_dt_str,
        gender_norm,
        has_gender,
        ref_year,
        tz_name,
        birth_longitude=resolved_lon,
        birth_mien=birth_mien,
    )
    ts = _extract_than_so(birth_date, full_birth_name, current_name, ref_year, as_of_dt, lap_xuan_dt)

    tom_tat_10s, hanh_dong_tuan_nay = _compose_narrative(cid, ref_year, ref_cc, tn, km, mh, ln, ts)

    pd_sources_by_engine = _load_verified_pd_sources()
    sources: list[dict[str, str]] = []
    for key in ("trach_nhat", "ky_mon", "mai_hoa", "bat_tu", "than_so"):
        sources.extend(dict(item) for item in pd_sources_by_engine.get(key, ()))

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
