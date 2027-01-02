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

_ELEMENT_STYLE: dict[str, str] = {
    "mộc": "vững tay gieo từng mầm mới",
    "hỏa": "giữ ngọn lửa ấm mà không vội",
    "thổ": "đắp nền chắc qua việc nhỏ đều",
    "kim": "cắt gọt gọn gàng đúng trọng tâm",
    "thủy": "xoay chuyển êm như dòng nước mát",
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

# Các khung mở đầu câu Bát Tự (theo mùa/quý của tháng thuận: 0=xuân, 1=hạ, 2=thu, 3=đông).
_LN_FRAMES: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Nhìn cả {year} ({cc}), {verdict}; dễ bứt lên ở tháng {fm} ({fcc}, {ftk}) còn tháng {sm} ({scc}) hợp thủ nền.",
        "Trải dài {year} ({cc}) thì {verdict}; canh bước mở tại tháng {fm} ({fcc}), chậm lại quanh tiết {stk} tháng {sm}.",
        "Xuyên suốt {year} ({cc}): {verdict}. Điểm tựa đẹp rơi tháng {fm} ({ftk}), lúc cần giữ phanh là tháng {sm} ({scc}).",
        "Đặt lịch {year} ({cc}) thấy {verdict}; tháng {fm} ({fcc}) mở đà khá thoáng, riêng tháng {sm} ({stk}) ưu tiên kiểm rủi ro.",
    ),
    "doi_viec": (
        "Mạch {year} ({cc}) cho thấy {verdict}; thuận gõ cửa mới tháng {fm} ({fcc}), tạm quan sát quanh tháng {sm} ({scc}).",
        "Suốt {year} ({cc}): {verdict}. Đẹp nhất là ứng tuyển tháng {fm} ({ftk}), cân nhắc chậm vào tháng {sm} ({stk}).",
        "Bản đồ {year} ({cc}) ghi {verdict}; dễ gặp chỗ hợp ở tháng {fm} ({fcc}), tránh quyết vội tại tháng {sm} ({scc}).",
        "Cả hành trình {year} ({cc}), {verdict}; giữ sức chuẩn bị tới tháng {fm} ({ftk}) rồi lắng lại ở tháng {sm}.",
    ),
    "giu_an_toan_tien": (
        "Dòng tiền {year} ({cc}): {verdict}. Thuận gom tích lũy tháng {fm} ({fcc}), siết chi chặt tay lúc tháng {sm} ({scc}).",
        "Chiếu trọn {year} ({cc}), {verdict}; tháng {fm} ({ftk}) dễ ổn ví nhất, còn tháng {sm} ({stk}) chớ vung quá đà.",
        "Cả năm {year} ({cc}) có {verdict}; bồi quỹ đều từ tháng {fm} ({fcc}), thủ chắc dòng mặt qua tháng {sm} ({scc}).",
        "Xét tài vận {year} ({cc}) thì {verdict}; tháng {fm} ({fcc}) hợp cơ cấu, tháng {sm} ({stk}) ưu tiên đứng yên giữ gốc.",
    ),
    "go_khuc_mac_tinh_cam": (
        "Chuyện gần gũi {year} ({cc}): {verdict}. Dễ cởi mở tháng {fm} ({fcc}), bớt tranh lý ở tháng {sm} ({scc}).",
        "Nhịp cảm xúc {year} ({cc}), {verdict}; hẹn chuyện trò sâu tháng {fm} ({ftk}), nhường một bước tháng {sm} ({stk}).",
        "Qua {year} ({cc}) thấy {verdict}; khoảng ấm nhất rơi tháng {fm} ({fcc}), dễ hiểu lầm nhẹ quanh tháng {sm} ({scc}).",
        "Soi tình cảm {year} ({cc}) thì {verdict}; nên hâm nóng tháng {fm} ({ftk}), dành không gian riêng tháng {sm}.",
    ),
    "huong_di_con_cai": (
        "Đường đồng hành {year} ({cc}): {verdict}. Con hợp đà học tháng {fm} ({fcc}), giảm áp lực quanh tháng {sm} ({scc}).",
        "Trọn {year} ({cc}) ghi {verdict}; gợi mở hứng thú mạnh tháng {fm} ({ftk}), giữ lịch nhẹ tại tháng {sm} ({stk}).",
        "Chăm nhịp con {year} ({cc}), {verdict}; thuận rèn kỹ năng mới tháng {fm} ({fcc}), lắng nghe thêm vào tháng {sm} ({scc}).",
        "Nhìn gia đạo {year} ({cc}) thì {verdict}; khích lệ rõ nét tháng {fm} ({ftk}), bớt kỳ vọng cứng tháng {sm}.",
    ),
    "hoi_phuc_nang_luong": (
        "Nhịp sức khỏe {year} ({cc}): {verdict}. Dễ sung sức tháng {fm} ({fcc}), chủ động ngủ bù lúc tháng {sm} ({scc}).",
        "Cả chu kỳ {year} ({cc}), {verdict}; hồi phục nhanh nhất tháng {fm} ({ftk}), giảm tăng ca ở tháng {sm} ({stk}).",
        "Thể trạng {year} ({cc}) có {verdict}; thuận tập nếp mới tháng {fm} ({fcc}), ưu tiên nghỉ sâu quanh tháng {sm} ({scc}).",
        "Đo sức bền {year} ({cc}) thấy {verdict}; nạp sinh khí đẹp tháng {fm} ({ftk}), đừng gồng thêm ở tháng {sm}.",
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

# Gợi ý Kỳ Môn theo từng hành bản mệnh (5 khung cấu trúc riêng biệt) + thẻ.
_KM_EL_FRAMES: dict[str, tuple[str, ...]] = {
    "mo_rong_lam_an": (
        "Quay bàn làm việc hoặc điểm gặp về phía {dir}: {mon_phrase}, lại {than_phrase} nên trao đổi dễ xuôi.",
        "Tận dụng trục {dir} — nơi hội {mon_phrase} cùng thế {than_phrase} — để phác thảo ý tưởng chào hàng.",
        "Đặt cuộc gọi khách hàng hướng {dir}, mượn nét {mon_phrase} và {than_phrase} tạo cảm giác tin cậy.",
        "Soi rõ số liệu trước khi bàn ở phương {dir}, chỗ có {mon_phrase} kề {than_phrase} rất gọn gàng.",
        "Mở luồng kết nối qua cung {dir} ({mon_phrase}, {than_phrase}), giữ nhịp đối thoại nhẹ mà sâu.",
    ),
    "doi_viec": (
        "Tìm hiểu cơ hội nghề nghiệp nghiêng về góc {dir}: {mon_phrase} đi đôi {than_phrase}.",
        "Ưu tiên buổi cà phê hỏi thăm đồng nghiệp ở phía {dir}, vừa {mon_phrase} vừa {than_phrase}.",
        "Sắp xếp góc viết hồ sơ hướng {dir} — có khí {mon_phrase}, thêm điểm {than_phrase}.",
        "Rà lọc tin tuyển dụng từ trục {dir} nơi hội tụ {mon_phrase} và nét {than_phrase}.",
        "Để tâm lắng nghe gợi ý từ vùng {dir} ({mon_phrase}, {than_phrase}) cho hướng đi kế tiếp.",
    ),
    "giu_an_toan_tien": (
        "Cất gọn giấy tờ tài chính về góc {dir}: mang sắc {mon_phrase} lẫn {than_phrase}.",
        "Bàn bạc chuyện chi tiêu gia đình xoay sang phía {dir} cho êm ({mon_phrase}, {than_phrase}).",
        "Kê ngăn hồ sơ sổ sách phía {dir}, mượn sự {mon_phrase} kèm {than_phrase} giữ lòng vững.",
        "Dành mười phút kiểm sao kê quay mặt hướng {dir} ({mon_phrase} nối liền {than_phrase}).",
        "Giữ quyết định rót vốn kín kẽ theo vùng {dir}: thế {mon_phrase} đi cùng {than_phrase}.",
    ),
    "go_khuc_mac_tinh_cam": (
        "Chọn quán nhỏ ấm phía {dir} để ngồi lại: chỗ đó {mon_phrase} lại {than_phrase}.",
        "Rủ nhau dạo bộ nhẹ qua tuyến {dir}, nhờ nhịp {mon_phrase} và {than_phrase} mà dễ mở lòng.",
        "Sắp buổi tối nói chuyện riêng quay hướng {dir}: không khí {mon_phrase}, điểm tựa {than_phrase}.",
        "Viết ra điều muốn gửi gắm tại góc {dir} ({mon_phrase}, {than_phrase}) cho giọng thật dịu.",
        "Lắng nghe trọn vẹn hai phía ở phương {dir}, để {mon_phrase} cùng {than_phrase} làm mềm câu chuyện.",
    ),
    "huong_di_con_cai": (
        "Thử kê bàn tự học của con nhìn phía {dir}: vừa {mon_phrase} lại {than_phrase}.",
        "Rủ con đọc truyện khám phá ở góc nhà hướng {dir} ({mon_phrase} đi kèm {than_phrase}).",
        "Khích lệ con đặt câu hỏi sáng hơn quanh trục {dir}: chỗ có {mon_phrase} lẫn {than_phrase}.",
        "Giữ khung học tối ngăn nắp theo phía {dir} — {mon_phrase}, thêm sắc {than_phrase}.",
        "Đồng hành thủ thỉ cùng con hướng {dir} ({mon_phrase}, {than_phrase}) để con dễ chia sẻ.",
    ),
    "hoi_phuc_nang_luong": (
        "Trải thảm thở chậm tại mảng sáng phía {dir}: nhịp {mon_phrase} cộng {than_phrase}.",
        "Góc nghỉ buổi chiều nên xoay về {dir} để đón khí {mon_phrase} và nét {than_phrase}.",
        "Chợp mắt trưa ngắn yên tĩnh hướng {dir}, nhờ {mon_phrase} kề {than_phrase} mà dịu đầu.",
        "Dọn thoáng kệ sách sát phía {dir} ({mon_phrase}, {than_phrase}) cho mắt được thư giãn.",
        "Pha ly trà ấm ngồi cạnh cửa phía {dir}: {mon_phrase}, lại {than_phrase} rất êm ái.",
    ),
}

# Câu Mai Hoa riêng theo (card_id, the_dung_code) — đa dạng cấu trúc câu kết theo hành bản mệnh.
_MH_CARD_MAP: dict[str, dict[str, str]] = {
    "mo_rong_lam_an": {
        "bi_hoa": "Khách hàng và nội lực cùng tần số, chia vai minh bạch là chạy bền.",
        "dung_sinh_the": "Thị trường đang mở tay nâng đỡ, cứ đón cơ hội vừa sức.",
        "the_sinh_dung": "Cần bỏ công trước khi thu, chia nhỏ vốn theo từng nấc đo.",
        "the_khac_dung": "Bạn nắm nhịp điều phối chính, chốt điều khoản gọn để đỡ phát sinh.",
        "dung_khac_the": "Bên ngoài nhiều ràng buộc, thử nghiệm cỡ nhỏ trước rồi tăng dần.",
    },
    "doi_viec": {
        "bi_hoa": "Năng lực khớp sát môi trường mới, chuyển êm nếu giữ cầu nối tử tế.",
        "dung_sinh_the": "Nơi đến đang cần đúng thế mạnh của bạn, cứ hỏi kỹ văn hóa.",
        "the_sinh_dung": "Đổi chỗ dễ hao sức làm quen lại, chuẩn bị trước đệm sinh hoạt.",
        "the_khac_dung": "Chọn sẵn tiêu chí riêng rồi hãy lọc, chớ nghe lời hứa chung.",
        "dung_khac_the": "Nhịp tuyển còn dao động, quan sát thêm vòng nữa trước khi rời ghế.",
    },
    "giu_an_toan_tien": {
        "bi_hoa": "Thu chi dễ cân đối khi tách hẳn ví ngày và ngăn dự phòng.",
        "dung_sinh_the": "Nguồn lực chung khá trợ lực, ưu tiên kênh chắc hơn mạo hiểm.",
        "the_sinh_dung": "Tiền dễ chảy vì việc giúp người, ghi chép ngay từng khoản nhỏ.",
        "the_khac_dung": "Kỷ luật ví nằm trong tay bạn, chốt trần tuần là nhẹ đầu.",
        "dung_khac_the": "Thị trường còn rung nhẹ, giữ tiền mặt linh hoạt và đọc kỹ phụ lục.",
    },
    "go_khuc_mac_tinh_cam": {
        "bi_hoa": "Hai bên đều muốn bình yên, một câu mở lời thật lòng sẽ dịu.",
        "dung_sinh_the": "Đối phương đang lắng nghe thiện chí, hẹn buổi nói chuyện không ngắt lời.",
        "the_sinh_dung": "Bạn cho đi hơi nhiều, hãy nhắc khéo về khoảng nghỉ của mình.",
        "the_khac_dung": "Tháo nút cần kiên nhẫn đặt lịch trao đổi thẳng mà không trách.",
        "dung_khac_the": "Áp lực ngoài đời còn đè nặng, cho nhau vài hôm yên rồi gỡ.",
    },
    "huong_di_con_cai": {
        "bi_hoa": "Nếp nhà hài hòa, con học nhanh khi người lớn làm gương nhẹ.",
        "dung_sinh_the": "Thầy cô và bạn bè đang hỗ trợ tốt, cứ nuôi sở thích lành.",
        "the_sinh_dung": "Đừng lo hộ hết mọi khâu, chừa khoảng cho con tự quyết việc nhỏ.",
        "the_khac_dung": "Rõ ràng khung học và khung chơi giúp cả nhà bớt căng tối.",
        "dung_khac_the": "Lịch học bên ngoài hơi dày, hỏi con mệt đâu trước khi thêm lớp.",
    },
    "hoi_phuc_nang_luong": {
        "bi_hoa": "Thân tâm đang đồng nhịp, ăn ấm và ngủ sớm là đủ khỏe.",
        "dung_sinh_the": "Khung cảnh thuận cho nghỉ dưỡng, tranh thủ hít thở nơi thoáng gió.",
        "the_sinh_dung": "Dễ vắt sức lo chuyện người khác, tối nay tắt chuông sớm hơn nhé.",
        "the_khac_dung": "Tự cầm lại lịch nghỉ, bỏ một hẹn chưa gấp để chiều thong thả.",
        "dung_khac_the": "Việc đang dồn nhanh, nhớ giãn vai gáy sau mỗi giờ ngồi máy.",
    },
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

_NAME_HARMONY_COPY: dict[str, dict[str, str]] = {
    "hoa_nhip": {
        "mo_rong_lam_an": "Cách gọi hiện tại đồng pha nền tảng, tạo ấn tượng nhất quán.",
        "doi_viec": "Tên quen dùng hợp nhịp đích đến, dễ gây thiện cảm phỏng vấn.",
        "giu_an_toan_tien": "Âm điệu tên ổn định hỗ trợ thái độ điềm đạm thương lượng.",
        "go_khuc_mac_tinh_cam": "Nhịp tên thuận nhau giúp câu mở đầu tự nhiên tin cậy.",
        "huong_di_con_cai": "Sự nhất quán trong tên gợi gương sống thẳng thắn cho con.",
        "hoi_phuc_nang_luong": "Tên và gốc hòa hợp, nội tâm đỡ giằng co mệt mỏi.",
    },
    "lech_nhip": {
        "mo_rong_lam_an": "Tên thường gọi bổ trợ góc lạ, tiện xoay cách tiếp cận khách.",
        "doi_viec": "Sắc thái tên hiện tại tươi mới, hợp thử sang mảng khác.",
        "giu_an_toan_tien": "Hai nhịp tên khác nhẹ, càng nhắc giữ nguyên tắc ví rõ.",
        "go_khuc_mac_tinh_cam": "Độ bù trừ giữa hai tên giúp dễ hiểu góc nhìn đối phương.",
        "huong_di_con_cai": "Màu sắc tên linh hoạt nhắc thay đổi cách khen mỗi lúc.",
        "hoi_phuc_nang_luong": "Ôm hai sắc thái tên dễ hao tâm, nhớ dành giờ nghỉ tĩnh.",
    },
    "don_ban": {
        "mo_rong_lam_an": "Giữ nguyên tên gốc mộc mạc, phát huy chữ tín trực tiếp.",
        "doi_viec": "Không tách tên phụ, kể câu chuyện nghề giản dị chân thật.",
        "giu_an_toan_tien": "Lớp tên để gọn gàng, mọi khoản chi bám thẳng số liệu thật.",
        "go_khuc_mac_tinh_cam": "Chưa có tên phụ đối chiếu, sự mộc mạc chân thành thắng tất.",
        "huong_di_con_cai": "Nhịp tên giản dị, quý nhất vẫn là thời gian nghe con kể.",
        "hoi_phuc_nang_luong": "Bỏ nhẹ chuyện tên gọi, dõi theo hơi thở và giấc ngủ thật.",
    },
}

_VERDICT_PLAIN: dict[str, dict[str, str]] = {
    "thuận": {
        "mo_rong_lam_an": "đường gió nâng đỡ rõ nét",
        "doi_viec": "khí vận thuận để đón thử thách mới",
        "giu_an_toan_tien": "nguồn lực sáng sủa để tích lũy thêm",
        "go_khuc_mac_tinh_cam": "khí hòa hợp dễ kết nối lại",
        "huong_di_con_cai": "dòng năng lượng ấm thuận nâng bước con",
        "hoi_phuc_nang_luong": "thể lực dễ hồi nhanh khi nghỉ đúng nhịp",
    },
    "hỗn tạp": {
        "mo_rong_lam_an": "thuận khó đan xen, hợp bung có kiểm soát",
        "doi_viec": "vừa có cửa mở vừa đòi hỏi chọn lọc kỹ",
        "giu_an_toan_tien": "cơ hội kèm biến số, nên chia tầng giữ vốn",
        "go_khuc_mac_tinh_cam": "lúc gần lúc xa, cần chậm rãi thấu cảm",
        "huong_di_con_cai": "con dễ dao động thích chán, cần kiên nhẫn",
        "hoi_phuc_nang_luong": "sức khỏe theo giấc ngủ, tránh thức muộn",
    },
    "thử thách": {
        "mo_rong_lam_an": "áp lực tăng nhẹ, hợp rà nền trước khi lớn",
        "doi_viec": "bên ngoài có ma sát, chuẩn bị kỹ đường lui",
        "giu_an_toan_tien": "dễ phát sinh khoản lạ, ưu tiên giữ chặt",
        "go_khuc_mac_tinh_cam": "nhạy cảm tăng cao, giữ giọng chậm tránh hiểu sai",
        "huong_di_con_cai": "giảm kỳ vọng cứng để con bớt căng",
        "hoi_phuc_nang_luong": "dễ hao sức ngầm, chèn giờ nghỉ ngắn giữa ngày",
    },
    "trung": {
        "mo_rong_lam_an": "nhịp nền ổn định để chủ động định hướng",
        "doi_viec": "khí trung hòa, tự do cân nhắc hai phía",
        "giu_an_toan_tien": "dòng tiền bình ổn, giữ tiết kiệm đều",
        "go_khuc_mac_tinh_cam": "tâm thế cân bằng, dễ đối thoại xây dựng",
        "huong_di_con_cai": "nhịp nhà yên ả, hợp uốn nếp tự giác",
        "hoi_phuc_nang_luong": "trạng thái cân bằng, vận động nhẹ mỗi chiều",
    },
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


_OPENER_PREFIX_BY_EL: dict[str, str] = {
    "mộc": "Đang lúc {style} — {lens}.",
    "hỏa": "Vốn tính {style}; lần này {lens}.",
    "thổ": "Giữ thói quen {style}: {lens}.",
    "kim": "Đi theo lối {style}, vì thế {lens}.",
    "thủy": "Tự nhiên hợp kiểu {style}, nên {lens}.",
}

_DUNG_BRIDGE_BY_EL: dict[str, dict[str, tuple[str, str]]] = {
    "mo_rong_lam_an": {
        "mộc": ("Bồi thêm sáng tạo mới từ mảng nhỏ trước.", "Nuôi dần nhánh sản phẩm mới theo phản hồi thật."),
        "hỏa": ("Tạo sức lan tỏa qua vài khách tiên phong.", "Châm ngòi bằng một đợt giới thiệu nhỏ ấm áp."),
        "thổ": ("Củng cố hậu cần chắc chắn trước khi nhận đơn lớn.", "Ghim nền vận hành gọn rồi mới tăng lượng khách."),
        "kim": ("Chuẩn hóa bảng giá và biên lãi thật sắc nét.", "Rà kỹ chi phí gốc để mỗi đơn đều có lời rõ."),
        "thủy": ("Đẩy nhanh thử nghiệm xoay vòng theo phản hồi khách.", "Mở luồng trao đổi hai chiều rồi tinh chỉnh dần."),
    },
    "doi_viec": {
        "mộc": ("Ưu tiên đất phát triển dài hơi hơn chức danh.", "Chọn vai trò cho mình không gian học thêm nghề mới."),
        "hỏa": ("Chọn môi trường khơi lại cảm hứng thuyết trình.", "Tìm đội ngũ trân trọng năng lượng sáng tạo tươi."),
        "thổ": ("Chấm điểm kỹ độ bền tài chính của công ty.", "Ưu tiên bến đỗ giữ được nhịp làm ổn định."),
        "kim": ("Cân đo rõ KPI và quyền hạn ngay vòng đầu.", "Chốt minh bạch kỳ vọng công việc trước khi nhận."),
        "thủy": ("Mở rộng kết nối đa ngành giúp dễ xoay hướng.", "Giữ đầu óc linh hoạt đón cơ hội ngoài khung cũ."),
    },
    "giu_an_toan_tien": {
        "mộc": ("Trích nhỏ đều đặn nuôi quỹ dài hạn xanh bền.", "Bắt đầu khoản tiết kiệm định kỳ từ số tiền vừa tay."),
        "hỏa": ("Giữ cái đầu nguội trước lời mời gọi sôi động.", "Nghỉ một đêm suy nghĩ lại trước mọi món chi lớn."),
        "thổ": ("Ghim chắc khoản dự phòng tối thiểu sáu tháng.", "Đặt quỹ an toàn ở nơi khó rút vội mỗi ngày."),
        "kim": ("Rà lại toàn bộ phí ngầm để khóa lỗ hổng.", "Cắt ngay các gói đăng ký ít dùng bị trừ âm thầm."),
        "thủy": ("Để sẵn tiền mặt linh hoạt ứng biến việc gấp.", "Phân lớp tiền theo hạn dùng ngắn trung dài rõ ràng."),
    },
    "go_khuc_mac_tinh_cam": {
        "mộc": ("Mở lời nhẹ như hạt mầm mới không nhắc lỗi cũ.", "Hỏi thăm điều người kia mong từ hôm nay trở đi."),
        "hỏa": ("Chờ cơn nóng dịu xuống rồi hãy bàn chuyện khó.", "Hạ giọng nói chậm lại sẽ bớt rất nhiều hiểu nhầm."),
        "thổ": ("Kiên nhẫn giữ nhịp đều cho người kia thấy yên.", "Hiện diện trọn vẹn trong bữa tối thay vì lướt máy."),
        "kim": ("Nói gọn mong muốn chính, bớt vòng vo trách móc.", "Đặt ranh giới rõ bằng thái độ tôn trọng hai phía."),
        "thủy": ("Nhún xuống một nhịp lắng nghe sâu cảm xúc thật.", "Để đối phương trút hết nỗi lòng rồi hãy phản hồi."),
    },
    "huong_di_con_cai": {
        "mộc": ("Cho con tự gieo mục tiêu nhỏ mình thích.", "Tán thưởng ý tưởng mới giúp con mạnh dạn thử sức."),
        "hỏa": ("Thắp lại hứng khởi bằng lời khen thật lòng.", "Ghi nhận nỗ lực từng ngày hơn là so sánh điểm số."),
        "thổ": ("Giữ bữa cơm và giờ ngủ ổn định làm điểm tựa.", "Tạo nếp tối ấm áp để con học nhẹ nhàng không sợ."),
        "kim": ("Vẽ rõ thời gian biểu học chơi thật cân bằng.", "Thỏa thuận luật chơi công bằng để con tự giác giữ."),
        "thủy": ("Thủ thỉ hỏi han để con tự nhiên bộc lộ.", "Ngồi cạnh con mỗi chiều nghe chuyện trường lớp vui buồn."),
    },
    "hoi_phuc_nang_luong": {
        "mộc": ("Vươn vai dưới nắng sớm kéo lại sinh khí.", "Dạo quanh tán cây xanh mười lăm phút mỗi sáng."),
        "hỏa": ("Hạ ánh đèn xanh buổi tối giúp dịu tâm trí.", "Thay điện thoại bằng nhạc nhẹ trước giờ lên giường."),
        "thổ": ("Nạp bữa cơm ấm đều giờ dưỡng lại tạng gốc.", "Ưu tiên món chín nóng giản dị cho bụng thật êm."),
        "kim": ("Dọn bớt đồ thừa giải phóng không gian thở.", "Gọn lại góc bàn ngủ giúp đầu óc đỡ rối bời."),
        "thủy": ("Uống đủ nước ấm và chợp mắt trưa ngắn.", "Ngâm chân nước ấm tối muộn thả lỏng đôi vai."),
    },
}

# Biến thể câu Mai Hoa theo (the_dung_code) x 3 góc nhìn đời thường.
_MH_ALT_FRAMES: dict[str, tuple[str, ...]] = {
    "bi_hoa": (
        "{core} Tựa mạch {c} đi thẳng sang {b}.",
        "Đồng pha nên dễ êm: {c} chuyển {b}, {short_hint}.",
        "Nhịp ngoài khớp trong — {short_hint} ({c} → {b}).",
    ),
    "dung_sinh_the": (
        "{core} Dòng {c} nâng sang {b}.",
        "Có gió đẩy nhẹ: {c} hóa {b}, {short_hint}.",
        "Hoàn cảnh thuận chiều — {short_hint} ({c} → {b}).",
    ),
    "the_sinh_dung": (
        "{core} Đường {c} rót sang {b}.",
        "Hơi hao sức trước: {c} đổi {b}, {short_hint}.",
        "Đừng vắt kiệt mình — {short_hint} ({c} → {b}).",
    ),
    "the_khac_dung": (
        "{core} Mạch {c} dẫn qua {b}.",
        "Cầm nhịp chủ động: {c} nối {b}, {short_hint}.",
        "Giữ khung rõ ràng — {short_hint} ({c} → {b}).",
    ),
    "dung_khac_the": (
        "{core} Chặng {c} chuyển {b}.",
        "Lực cản nhẹ ngoài: {c} sang {b}, {short_hint}.",
        "Chậm bước kiểm chứng — {short_hint} ({c} → {b}).",
    ),
}

_MH_SHORT_HINTS: dict[str, dict[str, str]] = {
    "mo_rong_lam_an": {
        "bi_hoa": "giữ vai trò rõ",
        "dung_sinh_the": "nhận cơ hội vừa tầm",
        "the_sinh_dung": "chia nhỏ vốn thử",
        "the_khac_dung": "chốt điều khoản gọn",
        "dung_khac_the": "test cỡ nhỏ trước",
    },
    "doi_viec": {
        "bi_hoa": "giữ cầu nối cũ",
        "dung_sinh_the": "hỏi kỹ văn hóa",
        "the_sinh_dung": "chuẩn bị quỹ đệm",
        "the_khac_dung": "lọc đúng tiêu chí",
        "dung_khac_the": "quan sát thêm vòng",
    },
    "giu_an_toan_tien": {
        "bi_hoa": "tách rõ hai ví",
        "dung_sinh_the": "chọn kênh chắc chắn",
        "the_sinh_dung": "ghi chép từng khoản",
        "the_khac_dung": "khóa trần chi tuần",
        "dung_khac_the": "giữ tiền mặt linh hoạt",
    },
    "go_khuc_mac_tinh_cam": {
        "bi_hoa": "mở lời chân thành",
        "dung_sinh_the": "nghe trọn không ngắt",
        "the_sinh_dung": "giữ ranh giới nghỉ",
        "the_khac_dung": "trò chuyện không trách",
        "dung_khac_the": "chờ nguội rồi gỡ",
    },
    "huong_di_con_cai": {
        "bi_hoa": "làm gương nhẹ nhàng",
        "dung_sinh_the": "nuôi sở thích lành",
        "the_sinh_dung": "để con tự quyết",
        "the_khac_dung": "rõ giờ học chơi",
        "dung_khac_the": "giảm bớt lịch học",
    },
    "hoi_phuc_nang_luong": {
        "bi_hoa": "ăn ấm ngủ sớm",
        "dung_sinh_the": "hít thở chỗ thoáng",
        "the_sinh_dung": "tắt máy sớm tối",
        "the_khac_dung": "bỏ hẹn chưa gấp",
        "dung_khac_the": "giãn vai mỗi giờ",
    },
}

_VOID_NOTES: tuple[str, ...] = (
    "Riêng giờ hỏi hơi lửng, check lại thông tin gốc trước khi chốt.",
    "Còn biến số nhỏ ẩn sau, đừng vội tin lời cam kết miệng.",
    "Nên xác minh thêm một đầu mối khác rồi hãy quyết.",
)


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

    tt_name = ln.get("thap_than_year") or ""
    if ln["personalized"] and tt_name in _TT_CARD_LENS[card_id]:
        base_opener = _OPENER_PREFIX_BY_EL[el_key].format(
            style=_ELEMENT_STYLE[el_key], lens=_TT_CARD_LENS[card_id][tt_name]
        )
        bridge_pair = _DUNG_BRIDGE_BY_EL[card_id][dung_key]
        opener = f"{base_opener} {bridge_pair[(el_idx + py_idx) % 2]}"
    else:
        opener = f"Khi chưa có ngày giờ sinh, cứ {_ELEMENT_STYLE[el_key]} và nghe lại nhịp thật."

    verdict_key = ln.get("overall_verdict", "trung")
    verdict_text = _VERDICT_PLAIN[verdict_key][card_id]

    fav = ln["favorable_months"][0]
    slow = ln["slow_months"][0]
    if ln["personalized"]:
        ln_frame_idx = (int(fav["month_index"]) + el_idx + py_idx + lp_val) % len(_LN_FRAMES[card_id])
        ln_line = _LN_FRAMES[card_id][ln_frame_idx].format(
            year=ref_year,
            cc=ref_cc,
            verdict=verdict_text,
            fm=fav["month_index"],
            fcc=fav["can_chi"],
            ftk=fav.get("tiet_khi") or "giao mùa",
            sm=slow["month_index"],
            scc=slow["can_chi"],
            stk=slow.get("tiet_khi") or "giữa năm",
        )
    else:
        ln_line = (
            f"Khung năm {ref_year} ({ref_cc}) gợi mở tinh thần {_ELEMENT_VN.get(dung_el or 'thổ', 'bình ổn')}; "
            f"bổ sung ngày giờ sinh để soi tháng thuận riêng."
        )

    best_d = tn["best_day"]
    avoid_d = tn["avoid_day"]
    tn_frame_idx = (py_idx + lp_val + el_idx) % len(_TN_PY_FRAMES)
    tn_verb = _TN_CARD_VERB[card_id][(py_idx + el_idx + lp_val) % len(_TN_CARD_VERB[card_id])]
    tn_line = _TN_PY_FRAMES[tn_frame_idx].format(
        best_d=_short_dm(best_d["date"]),
        best_cc=best_d["can_chi_day"],
        best_truc=best_d["truc"],
        verb=tn_verb,
        avoid_d=_short_dm(avoid_d["date"]),
        avoid_truc=avoid_d["truc"],
    )

    km_frame_idx = (el_idx + pm_idx + lp_val) % len(_KM_EL_FRAMES[card_id])
    km_line = _KM_EL_FRAMES[card_id][km_frame_idx].format(
        dir=km["best_direction"],
        mon_phrase=km["mon_friendly"],
        than_phrase=km["than_friendly"],
    )

    mh_code = mh["the_dung_code"]
    mh_frames = _MH_ALT_FRAMES.get(mh_code, _MH_ALT_FRAMES["bi_hoa"])
    mh_frame = mh_frames[(el_idx + py_idx + lp_val) % len(mh_frames)]
    mh_line = mh_frame.format(
        core=_MH_CARD_MAP[card_id][mh_code],
        c=mh["chanh"],
        b=mh["bien"],
        short_hint=_MH_SHORT_HINTS[card_id][mh_code],
    )
    if mh["hour_in_void"]:
        mh_line = f"{mh_line} {_VOID_NOTES[(el_idx + lp_val) % len(_VOID_NOTES)]}"

    if py_idx >= 1:
        ts_line = _TS_PY_THEME[card_id][py_idx].format(y=ref_year)
    else:
        ts_line = f"Lịch dương {ref_year} sẽ nối nhịp số rõ hơn ngay khi thêm ngày tháng sinh."
    harmony_line = _NAME_HARMONY_COPY[ts.get("name_harmony", "don_ban")][card_id]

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
