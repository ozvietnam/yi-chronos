"""Động cơ tất định 0-LLM tổng hợp Bù khuyết Ngũ hành & Thần Số Người Thương / Cộng Sự (Tầng 7, `decisions/0063`).

Tái sử dụng trực tiếp các bộ máy thật trên `origin/main`:
1. Bát Tự: `engine.bat_tu.cast.cast_bat_tu` (chuẩn hóa `doi_gio.norm_iso_z` + `doi_gio.gio_chuan` giữ offset `+07:00`, idempotent theo ADR-0040)
2. Tương hợp Bát Tự: `engine.bat_tu.compatibility.analyze_compatibility`
3. Lưu Niên & Lưu Nguyệt: `engine.bat_tu.luu_nien.analyze_luu_nien` (động theo 60 Hoa Giáp & Lập Xuân `core.tiet_khi`)
4. Thần Số Học: `engine.than_so.cast.cast_than_so(..., include_chaldean=True)` & `engine.than_so.compatibility.lookup_pair`

Cam kết:
- 0 LLM, 0 ngẫu nhiên, `< 20ms` ở đường ấm (cache có giới hạn khóa băm một chiều, 0 PII trong khóa hay giá trị cache).
- Tuyệt đối Zero-PII trong kết quả và log: không trả họ tên gốc, tên không dấu, nhãn gốc, ngày giờ sinh thô, năm sinh thô hay tuổi suy ra năm sinh.
- Không đóng cứng năm hay Can–Chi năm; mọi mốc năm và Lập Xuân tính động.
- Danh mục `sources` đọc fail-closed từ `data/restored_books/<book_id>/manifest.json["public_domain"] is True`.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import unicodedata
from collections import Counter, OrderedDict
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from core.tiet_khi import LAP_XUAN, nam_lap_xuan, tiet_khi_trong_nam
from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.compatibility import analyze_compatibility as bt_analyze_compatibility
from engine.bat_tu.constants import (
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    FIVE_ELEMENTS,
    STEM_ELEMENT,
)
from engine.bat_tu.luu_nien import analyze_luu_nien, compute_luu_nien_pillar_by_year
from engine.than_so.cast import cast_than_so
from engine.than_so.compatibility import lookup_pair as ts_lookup_pair
from engine.than_so.cycles import personal_month as ts_personal_month
from engine.than_so.cycles import personal_year as ts_personal_year

METHOD_ID = "bu_khuyet_tang_7_v1"
DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
SUPPORTED_RELATIONS: tuple[str, ...] = ("spouse", "child", "partner")

_REPO_ROOT = Path(__file__).resolve().parents[2]
_RESTORED_BOOKS_DIR = _REPO_ROOT / "data" / "restored_books"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_DATE_ONLY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SUMMARY_CACHE_MAX = 256
_CACHE_LOCK = threading.Lock()
_PERSON_SUMMARY_CACHE: OrderedDict[str, dict[str, Any]] = OrderedDict()

_STEMS: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES: tuple[str, ...] = (
    "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
)

_RELATION_ALIASES: dict[str, str] = {
    "spouse": "spouse",
    "vo_chong": "spouse",
    "nguoi_thuong": "spouse",
    "ban_doi": "spouse",
    "child": "child",
    "parent_child": "child",
    "con": "child",
    "con_cai": "child",
    "partner": "partner",
    "cong_su": "partner",
    "doi_tac": "partner",
    "colleague": "partner",
}

_RELATION_LABELS: dict[str, str] = {
    "spouse": "Bạn đời / Người thương",
    "child": "Con cái",
    "partner": "Cộng sự",
}

_RELATION_SLOT_SHORT: dict[str, str] = {
    "spouse": "Người thương",
    "child": "Con",
    "partner": "Cộng sự",
}

# Ánh xạ Năm Cá Nhân (1..9) → Ngũ hành theo Lạc Thư Cửu Cung (1 Thủy, 2 Thổ, 3-4 Mộc, 5 Thổ, 6-7 Kim, 8 Thổ, 9 Hỏa).
_PY_ELEMENT: dict[int, str] = {
    1: "thủy",
    2: "thổ",
    3: "mộc",
    4: "mộc",
    5: "thổ",
    6: "kim",
    7: "kim",
    8: "thổ",
    9: "hỏa",
}

_PY_THEME: dict[int, str] = {
    1: "khởi mở hướng mới",
    2: "lắng nghe phối hợp",
    3: "diễn đạt sáng tạo",
    4: "xây nếp bền vững",
    5: "xoay chuyển linh hoạt",
    6: "chăm lo gắn bó",
    7: "đào sâu chiêm nghiệm",
    8: "chốt quả rõ ràng",
    9: "khép vòng sẻ chia",
}

_EL_TITLE: dict[str, str] = {
    "kim": "Kim",
    "mộc": "Mộc",
    "thủy": "Thủy",
    "hỏa": "Hỏa",
    "thổ": "Thổ",
}

_EL_TRAIT: dict[str, tuple[str, str, str]] = {
    "kim": ("mạch lạc", "dứt khoát", "ngăn nắp"),
    "mộc": ("cởi mở", "nảy ý mới", "vươn dài"),
    "thủy": ("uyển chuyển", "thấu cảm", "lắng sâu"),
    "hỏa": ("ấm áp", "nhiệt thành", "lan sáng"),
    "thổ": ("điềm tĩnh", "vững chãi", "kiên nhẫn"),
}

_EL_ACTION_BY_ROLE: dict[str, dict[str, tuple[str, str, str]]] = {
    "spouse": {
        "kim": (
            "cùng thống nhất lịch hẹn rõ ràng",
            "tách bạch tiền chung tiền riêng nhẹ nhàng",
            "nói gọn điều mong mỏi thay vì úp mở",
        ),
        "mộc": (
            "thử một thói quen dạo mát cuối tuần",
            "lên kế hoạch học hỏi chung nhỏ gọn",
            "mở lời khen nỗ lực mỗi tối",
        ),
        "thủy": (
            "lắng nghe trọn câu trước khi đáp",
            "dành hai mươi phút trà ấm không điện thoại",
            "hỏi cảm giác thật khi đối phương mệt",
        ),
        "hỏa": (
            "giữ bữa tối ấm cúng ít nhất ba buổi",
            "tạo bất ngờ nhỏ gợi niềm vui giản dị",
            "hạ tông giọng mỗi khi căng thẳng",
        ),
        "thổ": (
            "giữ đều nhịp cơm nhà cuối tuần",
            "xây quỹ dự phòng chung thật an tâm",
            "nhận phần việc vặt san sẻ nhẹ tay",
        ),
    },
    "child": {
        "kim": (
            "vẽ bảng giờ học chơi thật thoáng",
            "rèn góc bàn gọn để con tự lập",
            "giữ quy ước màn hình công bằng êm ái",
        ),
        "mộc": (
            "khích lệ câu hỏi lạ con hay đặt",
            "gieo góc đọc sách hoặc vẽ tự do",
            "để con chọn môn ngoại khóa yêu thích",
        ),
        "thủy": (
            "thủ thỉ chuyện lớp vào buổi chiều muộn",
            "lắng nghe nỗi ngại trước khi góp ý",
            "ôm động viên sau mỗi bài kiểm khó",
        ),
        "hỏa": (
            "khen cụ thể bước tiến con vừa đạt",
            "tổ chức hoạt động vận động ngoài trời",
            "giữ bầu không khí vui khi ôn bài",
        ),
        "thổ": (
            "giữ giờ ngủ đều suốt tuần học",
            "tập thói quen tiết kiệm tiêu vặt nhỏ",
            "làm điểm tựa bình tĩnh khi con rối",
        ),
    },
    "partner": {
        "kim": (
            "chốt rõ quyền quyết ngay đầu dự án",
            "đối chiếu số liệu chung theo nhịp tuần",
            "ghi biên bản gọn sau mỗi buổi bàn",
        ),
        "mộc": (
            "thử nghiệm ý tưởng mới ở lô nhỏ",
            "chia sẻ kênh học hỏi mở thêm góc nhìn",
            "để mỗi bên dẫn một mũi sáng kiến",
        ),
        "thủy": (
            "họp nhanh mười phút rà vướng mắc ngầm",
            "giữ đường lui linh hoạt trước biến động",
            "trao đổi thẳng nhưng giữ giọng tôn trọng",
        ),
        "hỏa": (
            "truyền động lực khi tiến độ kéo dài",
            "cùng xuất hiện trước nhóm khách tiên phong",
            "ghi nhận công sức ngay lúc vừa xong",
        ),
        "thổ": (
            "khóa lịch giao hàng thực tế dễ giữ",
            "dựng quy trình hậu cần chắc tay trước",
            "phân rạch kho quỹ dự phòng vận hành",
        ),
    },
}

_CANDIDATE_SOURCE_BOOKS: tuple[tuple[str, str], ...] = (
    ("bat_tu", "bat-tu-trich-thien-tuy-nguyen-ban-pd"),
    ("bat_tu", "bat-tu-tam-menh-thong-hoi-quyen-7-9-pd"),
    ("bat_tu", "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd"),
    ("ngu_hanh", "kinh-dich-tieu-cat-ngu-hanh-dai-nghia-pd"),
    ("than_so", "balliett-philosophy-of-numbers"),
    ("than_so", "cheiro-book-of-numbers"),
)

# Khung câu 3 dòng theo từng vai trò — tách hẳn kho từ vựng để `spouse`/`child`/`partner` và 6 cặp đạt Jaccard4 thấp.
_NH_OPENERS: dict[str, tuple[str, ...]] = {
    "spouse": (
        "Mạch khí lứa đôi:",
        "Góc soi ngũ hành nhà:",
        "Cặp nhịp gắn bó này:",
        "Đặt hai bản mệnh cạnh nhau:",
        "Soi dòng khí kề vai:",
        "Chiều nâng đỡ song hành:",
        "Khoảng bù trong mái ấm:",
        "Nét giao thoa hai phía:",
    ),
    "child": (
        "Dòng khí cha mẹ – con:",
        "Đọc nhịp đồng hành trẻ:",
        "Chiều nâng đỡ khôn lớn:",
        "Bản sắc giao hòa gia đình:",
        "Khoảng bù lúc kèm cặp:",
        "Tương tác hai thế hệ:",
        "Ánh soi nếp nuôi dưỡng:",
        "Sợi nối ấm trong nhà:",
    ),
    "partner": (
        "Cấu trúc phối hợp việc:",
        "Soi trục khí đồng đội:",
        "Thế bổ trợ đường dài:",
        "Khớp lực hai bên làm:",
        "Chiều nâng đỡ bàn việc:",
        "Độ bù ngũ hành nhóm:",
        "Mạch năng lượng cộng tác:",
        "Bức tranh chia vai chung:",
    ),
}

_NH_HELPS_BOTH: dict[str, tuple[str, ...]] = {
    "spouse": (
        "bạn nhận khí {b2a} từ nửa kia, trao lại hơi ấm {a2b}",
        "phía kia tiếp sức {b2a} còn bạn bồi đắp {a2b}",
        "hai bên đan xen {b2a} sang bạn và {a2b} ngược lại",
        "người thương chở {b2a} đến, bạn giữ phần {a2b} cho họ",
    ),
    "child": (
        "con gợi mở nét {b2a} quanh bạn, bạn che chở mạch {a2b}",
        "bé tiếp thêm chất {b2a}, bạn làm bến neo {a2b}",
        "gia đình đón {b2a} từ trẻ và trao lại {a2b} bền",
        "nhà mình bù qua {b2a} lẫn nuôi dưỡng {a2b}",
    ),
    "partner": (
        "cộng sự vá phần {b2a}, bạn bổ sung đúng mảng {a2b}",
        "bên kia nắm mạnh {b2a}, bạn gánh trọn khâu {a2b}",
        "đội đôi cân {b2a} về bạn và trả {a2b} sang bạn làm",
        "một bên tiếp {b2a}, một bên khóa gọn {a2b}",
    ),
}

_NH_HELPS_SELF: dict[str, tuple[str, ...]] = {
    "spouse": (
        "bạn được người thương tiếp thêm hành {b2a}",
        "sự hiện diện của họ rót thêm sắc {b2a} đang mỏng",
        "mái nhà dễ chịu nhờ bạn nhận khí {b2a} quý",
        "chỗ khuyết {b2a} bên bạn tìm thấy nguồn bồi êm",
    ),
    "child": (
        "bé mang nét {b2a} làm dịu khoảng thiếu của bạn",
        "thế giới trẻ thơ nạp thêm khí {b2a} cho cha mẹ",
        "bạn học cách mềm qua hành {b2a} nơi con",
        "hơi thở con trẻ chạm đúng mạch {b2a} bạn cần",
    ),
    "partner": (
        "cộng sự trực tiếp lấp mảng {b2a} bạn còn mỏng",
        "họ mang thế mạnh {b2a} đỡ đúng khâu bạn ngán",
        "nguồn lực {b2a} từ phía kia giảm tải đáng kể",
        "khâu {b2a} sáng hơn nhờ có bạn làm bên cạnh",
    ),
}

_NH_HELPS_PARTNER: dict[str, tuple[str, ...]] = {
    "spouse": (
        "bạn trở thành chỗ tựa {a2b} đúng lúc họ cần",
        "nét {a2b} nơi bạn nuôi dưỡng phần thiếu của đối phương",
        "nửa kia thấy an tâm nhờ khí {a2b} bạn giữ",
        "bạn san sẻ mạch {a2b} làm nhịp nhà cân hơn",
    ),
    "child": (
        "bạn gieo nền {a2b} giúp bé tự tin vững bước",
        "nét {a2b} nơi cha mẹ nâng đỡ chỗ trẻ đang rèn",
        "con lớn lên tròn đầy nhờ khí {a2b} bạn trao",
        "bạn bù nhẹ {a2b} cho nếp học chơi của bé",
    ),
    "partner": (
        "bạn cung cấp phần {a2b} giúp đối tác bớt gồng",
        "thế mạnh {a2b} nơi bạn gánh đúng chỗ bạn làm thiếu",
        "nhóm trơn tru vì bạn giữ chặt đầu {a2b}",
        "khâu {a2b} của bạn nâng hiệu suất phía kia",
    ),
}

_NH_INDEP: dict[str, tuple[str, ...]] = {
    "spouse": (
        "hai kho khí đứng độc lập nên dễ tôn trọng vùng riêng",
        "mỗi bên giữ đủ hành cốt lõi, ít kéo lệch nhau",
        "nền khí riêng biệt mở lối tự chủ tình cảm bền",
        "không ai gánh bù quá nặng, gặp nhau bằng sự nhẹ lòng",
    ),
    "child": (
        "hai thế hệ sở hữu nhịp khí riêng, dễ dạy con tự lập",
        "con không bị hòa tan, cha mẹ giữ khoảng thở lành",
        "mỗi bản mệnh có gam riêng, càng vui khi quan sát kỹ",
        "hai mạch độc lập giúp cả nhà tập tôn trọng khác biệt",
    ),
    "partner": (
        "hai hồ sơ độc lập, chia mảng tách nhánh rất gọn",
        "ít chồng lấn năng lượng nên dễ tách bạch KPI riêng",
        "năng lực hai phía ngang bằng, khỏi lệ thuộc một đầu",
        "cấu trúc riêng rẽ hợp kiểu hợp tác theo từng gói việc",
    ),
}

_NH_BRANCH_TAG: dict[str, dict[str, str]] = {
    "spouse": {
        "lục hợp": "trụ ngày lục hợp tạo duyên gần gũi",
        "bán hợp cục": "trụ ngày bán hợp nối chung chí hướng",
        "đồng chi": "cùng chi ngày nên bắt sóng thói quen nhanh",
        "lục xung": "chi ngày xung nhau nhắc nhường lúc nóng",
        "lục hại": "chi ngày có điểm lệch nhỏ cần nói thẳng",
        "tương hình": "chi ngày dễ cọ xát cách sắp việc nhà",
        "bình hòa": "chi ngày bình hòa giữ không khí êm",
    },
    "child": {
        "lục hợp": "chi ngày lục hợp giúp con dễ tâm sự",
        "bán hợp cục": "chi ngày bán hợp thuận rèn nếp chung",
        "đồng chi": "cùng chi ngày khiến trẻ hay soi gương cha mẹ",
        "lục xung": "chi ngày đối chiều nhắc kiên nhẫn trước tuổi lớn",
        "lục hại": "chi ngày lệch nhẹ cần hỏi cảm xúc kỹ hơn",
        "tương hình": "chi ngày nhắc bớt ép khuôn học hành cứng",
        "bình hòa": "chi ngày hòa nhã tạo nếp gia đình ổn",
    },
    "partner": {
        "lục hợp": "chi ngày lục hợp đẩy tiến độ chốt việc mượt",
        "bán hợp cục": "chi ngày bán hợp gom chung tầm nhìn dài",
        "đồng chi": "cùng chi ngày dễ đồng điệu tác phong làm",
        "lục xung": "chi ngày xung nhẹ hợp vai phản biện chéo",
        "lục hại": "chi ngày lệch ngầm nhắc chốt rõ văn bản",
        "tương hình": "chi ngày dễ tranh quy trình, nên phân vùng",
        "bình hòa": "chi ngày êm giúp giữ nhịp họp ngắn gọn",
    },
}

_TS_OPENERS: dict[str, tuple[str, ...]] = {
    "spouse": (
        "Góc Thần Số tình cảm:",
        "Trục số ghép đôi:",
        "Nhìn bảng số nhà chung:",
        "Đọc con số tương giao:",
        "Dấu ấn số hai người:",
        "Cặp nhịp Pythagoras đôi:",
        "Khung số kề cạnh nhau:",
        "Bản đồ số giữa đôi ta:",
    ),
    "child": (
        "Góc Thần Số cha mẹ – con:",
        "Soi số đường lớn của trẻ:",
        "Nhìn cặp số hai thế hệ:",
        "Dấu ấn số nhà mình:",
        "Đọc nhịp số kèm con:",
        "Khung số hướng dẫn trẻ:",
        "Cặp đường đời trong nhà:",
        "Gương số soi nếp bé:",
    ),
    "partner": (
        "Góc Thần Số cộng sự:",
        "Soi trục số bàn việc:",
        "Nhìn bộ số phối hợp:",
        "Dấu ấn số đồng hành:",
        "Cặp đường đời công việc:",
        "Khung số chia vai:",
        "Đọc nhịp số hai đầu:",
        "Tương tác số dự án:",
    ),
}

_TS_SCORE_PHRASES: dict[str, dict[str, tuple[str, ...]]] = {
    "spouse": {
        "high": (
            "Đường Đời {a}–{b} bắt sóng tự nhiên",
            "nhịp {a} gặp {b} dễ thấu nhau không gồng",
            "trục {a} với {b} tạo độ tin cậy cao",
            "số {a} cùng {b} hòa tiếng cười thường ngày",
        ),
        "medium": (
            "Đường Đời {a}–{b} bù trừ nếu chịu hỏi nhau",
            "nhịp {a} cạnh {b} giữ thế cân nhắc dịu",
            "trục {a} lẫn {b} cần hẹn giờ lắng nghe",
            "số {a} ghép {b} vừa gần vừa giữ khoảng thở",
        ),
        "low": (
            "Đường Đời {a}–{b} khác tốc độ nhưng mở rộng tầm nhìn",
            "nhịp {a} đối {b} dễ va ý nếu vội chốt",
            "trục {a} khác {b} rèn bài học kiên nhẫn sâu",
            "số {a} và {b} mời hai bên nói rõ ranh giới",
        ),
    },
    "child": {
        "high": (
            "Đường Đời {a}–{b} dễ hiểu mong muốn của con",
            "nhịp {a} cùng {b} nuôi không khí học vui",
            "trục {a} nối {b} cho cảm giác an toàn lớn",
            "số {a} gặp {b} giúp trẻ mở lòng nhanh",
        ),
        "medium": (
            "Đường Đời {a}–{b} mời cha mẹ chỉnh tốc độ kèm",
            "nhịp {a} bên {b} cân bằng kỷ luật lẫn tự do",
            "trục {a} với {b} cần hỏi thay vì đoán ý bé",
            "số {a} ghép {b} hợp khích lệ từng bước nhỏ",
        ),
        "low": (
            "Đường Đời {a}–{b} khác nếp suy nghĩ nên đừng ép",
            "nhịp {a} lệch {b} giúp cha mẹ học lắng nghe mới",
            "trục {a} khác {b} tạo cơ hội rèn độc lập sớm",
            "số {a} đối {b} cần kiên trì giải thích nguyên nhân",
        ),
    },
    "partner": {
        "high": (
            "Đường Đời {a}–{b} bắt nhịp triển khai rất nhanh",
            "nhịp {a} gặp {b} ăn ý ngay khâu bàn chiến lược",
            "trục {a} nối {b} giảm tối đa thời gian chờ",
            "số {a} cùng {b} cộng lực tốt cho mục tiêu chung",
        ),
        "medium": (
            "Đường Đời {a}–{b} phối mượt khi rõ đầu mối",
            "nhịp {a} cạnh {b} hợp chia chặng kiểm thử gọn",
            "trục {a} với {b} nên chốt kỳ vọng bằng chữ",
            "số {a} ghép {b} bổ góc nhìn nếu ít tranh quyền",
        ),
        "low": (
            "Đường Đời {a}–{b} khác gu làm nên tách vai rõ",
            "nhịp {a} đối {b} phát huy nhờ phản biện sòng phẳng",
            "trục {a} khác {b} tránh gộp chung một đầu việc",
            "số {a} và {b} cần rào phạm vi trước khi khởi động",
        ),
    },
}

_YEAR_OPENERS: dict[str, tuple[str, ...]] = {
    "spouse": (
        "Vào {y} ({cc}):",
        "Đặt lịch {y} ({cc}):",
        "Lướt năm {y} ({cc}):",
        "Soi chung {y} ({cc}):",
        "Chặng {y} ({cc}) mở ra:",
        "Bức tranh đôi {y} ({cc}):",
    ),
    "child": (
        "Mùa học {y} ({cc}):",
        "Chặng lớn {y} ({cc}):",
        "Nhịp nhà {y} ({cc}):",
        "Dòng năm {y} ({cc}):",
        "Cùng con qua {y} ({cc}):",
        "Lộ trình trẻ {y} ({cc}):",
    ),
    "partner": (
        "Chu kỳ việc {y} ({cc}):",
        "Bàn tiến độ {y} ({cc}):",
        "Khung năm {y} ({cc}):",
        "Quý dự án {y} ({cc}):",
        "Phối hợp {y} ({cc}):",
        "Kế hoạch chung {y} ({cc}):",
    ),
}

_SELF_SUM_LEADS: tuple[str, ...] = (
    "Năm {y} ({cc}):",
    "Nhịp {y} ({cc}):",
    "Bức tranh {y} ({cc}):",
    "Mùa vận {y} ({cc}):",
    "Đi qua {y} ({cc}):",
    "Khung trời {y} ({cc}):",
)

_SELF_BODY_FRAMES: tuple[str, ...] = (
    "lưu niên {verdict}, cộng hưởng năm cá nhân {py} ({theme}); nghiêng về nét {trait} hành {el}{fav}.",
    "khí tiết {verdict} giao số {py} thiên {theme}; dưỡng chất {trait} thuộc {el}{fav}.",
    "dòng {cc_short} ở thế {verdict} gặp chu kỳ {py} ({theme}); chọn lối {trait} của {el}{fav}.",
    "vận niên báo {verdict} còn số riêng {py} mời {theme}; lấy điểm tựa {el} ({trait}){fav}.",
    "bề mặt năm {verdict}, chiều sâu cá nhân {py} hướng {theme}; vận hành {el} thật {trait}{fav}.",
    "tiết trời {verdict} đi kèm nhịp {py} ({theme}); bồi thêm sắc {el} vốn {trait}{fav}.",
)

_SELF_PRIO_LEADS: tuple[str, ...] = (
    "Việc nên làm trước năm {y}:",
    "Bước trọng tâm của {y}:",
    "Điểm tựa hành động {y}:",
    "Mục tiêu nhỏ cho {y}:",
    "Nên ưu tiên trong {y}:",
    "Lối mở gọn mùa {y}:",
)

_VERDICT_PLAIN: dict[str, tuple[str, str, str]] = {
    "thuận": ("đà mở thoáng", "thuận tay bước", "nhiều trợ lực"),
    "trung": ("nhịp đều tay", "ổn định nền", "cân sức tốt"),
    "hỗn tạp": ("vừa sáng vừa lắng", "đan xen thử thách", "nên linh hoạt nhịp"),
    "thử thách": ("nhắc đi chắc bước", "giữ biên an toàn", "bồi nền trước"),
}

_DUNG_VS_PY_NOTE: dict[str, str] = {
    "dong_hanh": "cùng hành nên nhân đôi sự mạch lạc",
    "py_sinh_dung": "năm cá nhân trực tiếp bồi thêm năng lượng cho Dụng Thần",
    "dung_sinh_py": "Dụng Thần dẫn lực thuận cho chủ đề năm cá nhân",
    "py_khac_dung": "cần giữ chậm một nhịp để hai hướng khỏi kéo ngược",
    "dung_khac_py": "nên gọt gọn đầu việc theo mục tiêu cốt lõi nhất",
    "chua_du": "bổ sung ngày giờ sinh để khớp đủ hai thước đo",
}

_DUNG_VS_LN_NOTE: dict[str, str] = {
    "thuan": "khí tiết năm nâng đỡ tốt",
    "khac": "khí tiết năm đòi hỏi giữ phanh kỹ",
    "hoa": "khí tiết năm ở thế trung tính dễ xoay",
    "chua_du": "đang giữ khung lịch tiết khí chung",
}

_PY_VS_LN_NOTE: dict[str, str] = {
    "dong_hanh": "cùng tần số hành",
    "py_sinh_ln": "nhịp cá nhân tiếp lửa cho năm",
    "ln_sinh_py": "khí năm nuôi dưỡng nhịp cá nhân",
    "py_khac_ln": "chủ đề cá nhân dễ ngược gió lịch chung",
    "ln_khac_py": "môi trường năm nhắc điều chỉnh kỳ vọng",
    "chua_du": "chờ đủ ngày sinh dương lịch",
}

_PRIORITY_BY_VERDICT_EL: dict[str, dict[str, tuple[str, ...]]] = {
    "thuận": {
        "kim": (
            "chốt sớm mục tiêu quý đầu và giữ sổ rõ",
            "tận dụng đà thuận gom gọn dự án chủ lực",
            "chuẩn hóa quy trình thanh toán để nhẹ đầu",
            "chấm dứt việc phụ kém hiệu quả từ đầu năm",
        ),
        "mộc": (
            "triển khai nhánh thử nghiệm nhỏ ngay đầu xuân",
            "gieo thói quen học nghề mỗi sáng nửa tiếng",
            "mở thêm tệp khách ngách qua giới thiệu quen",
            "vẽ kế hoạch bồi dưỡng kỹ năng dài hạn",
        ),
        "thủy": (
            "mở rộng kết nối cũ và đón đề xuất hợp tác",
            "giữ lịch linh hoạt bắt kịp cơ hội mới",
            "lắng nghe thị trường thật trước khi tăng tốc",
            "điều phối nguồn lực mượt theo từng quý",
        ),
        "hỏa": (
            "truyền tải rõ sản phẩm tới khách quen trước",
            "đặt lịch nghỉ ngắn xen kẽ để giữ bền",
            "chia sẻ câu chuyện làm nghề thật chân thành",
            "khởi động chiến dịch gọn vào tháng tiết ấm",
        ),
        "thổ": (
            "dựng quy trình bàn giao gọn và bồi quỹ dự phòng",
            "đóng chắc từng cột mốc thay vì mở rộng ồ ạt",
            "củng cố quan hệ khách hàng cốt lõi quanh năm",
            "tích lũy đều mỗi tháng vào khoản an toàn",
        ),
    },
    "trung": {
        "kim": (
            "rà chi phí định kỳ và tối giản đầu việc phụ",
            "ưu tiên chất lượng hơn số lượng cuộc hẹn",
            "tách rõ giờ xử lý số liệu khỏi giờ nghỉ",
            "giữ cam kết nhỏ thật chuẩn thay vì hứa xa",
        ),
        "mộc": (
            "giữ đều nhịp sáng tạo theo khung giờ cố định",
            "tập trung bồi sâu một kỹ năng đang mạnh",
            "đi bộ ngoài trời buổi sáng để thông đầu óc",
            "thử sáng kiến vừa tầm mỗi quý một lần",
        ),
        "thủy": (
            "dành khoảng lắng cuối tuần kiểm lại hướng đi",
            "nói rõ giới hạn lịch làm tránh ôm đồm",
            "cân bằng giao lưu xã hội với lúc ở một mình",
            "giữ dòng tiền xoay vòng đủ dùng sáu tháng",
        ),
        "hỏa": (
            "hâm nóng mối quan hệ thân quen bằng việc nhỏ",
            "giữ tinh thần đều thay vì dồn hết một lượt",
            "giảm bớt tranh cãi vụn ở cuối ngày làm",
            "ghi nhận ba điều làm tốt mỗi tối cuối tuần",
        ),
        "thổ": (
            "củng cố giấc ngủ và nếp sinh hoạt gia đình",
            "chia nhỏ mục tiêu dài thành bước theo tháng",
            "dọn gọn góc làm việc giúp tập trung sâu",
            "kiểm tra sức khỏe định kỳ đúng hẹn năm",
        ),
    },
    "hỗn tạp": {
        "kim": (
            "soát kỹ điều khoản hợp đồng trước mỗi chữ ký",
            "giữ tách bạch tài chính cá nhân và công việc",
            "lập danh sách tiêu chí rõ khi cân nhắc đề nghị",
            "kiểm chéo hóa đơn lẫn công nợ theo tuần",
        ),
        "mộc": (
            "chọn một hướng chính rồi tạm gác ý tưởng phụ",
            "lắng nghe phản hồi khách sớm để chỉnh kịp",
            "nhận góp ý bằng tinh thần mở thay vì tự vệ",
            "học thêm khóa ngắn bù đúng chỗ đang vướng",
        ),
        "thủy": (
            "dự trù phương án đệm cho kế hoạch trọng điểm",
            "tránh quyết lớn khi tâm trạng còn mỏi",
            "giữ kênh trao đổi mềm với cộng sự chính",
            "chậm lại kiểm nguồn tin trước lúc chuyển hướng",
        ),
        "hỏa": (
            "nghỉ một đêm trước mỗi chi tiêu hoặc cam kết",
            "hạ nhịp tranh luận bằng câu hỏi mở",
            "tắt thông báo muộn để giữ đầu óc tỉnh táo",
            "chia nhỏ việc khó tránh bốc đồng cuối quý",
        ),
        "thổ": (
            "bám chắc dòng tiền ổn định đang có sẵn",
            "đóng gọn việc tồn cũ trước khi mở mặt trận mới",
            "giữ lịch ăn ngủ đúng giờ qua tháng giao mùa",
            "đầu tư vào nền tảng nội bộ trước lúc quảng bá",
        ),
    },
    "thử thách": {
        "kim": (
            "tạm giữ nguyên cấu trúc chính và lọc rủi ro",
            "nâng tỷ trọng quỹ an toàn lên mức yên tâm",
            "cắt khoản chi tự động không còn dùng tới",
            "xác nhận mọi thỏa thuận lớn bằng giấy tờ rõ",
        ),
        "mộc": (
            "bồi thêm kiến thức nền thay vì mở vội quy mô",
            "tìm người cố vấn tin cậy để soi chéo",
            "nuôi lại sự hứng khởi bằng dự án thử nhỏ",
            "giữ kiên nhẫn qua chặng chưa ra kết quả ngay",
        ),
        "thủy": (
            "lắng sâu đọc kỹ tín hiệu thật của thị trường",
            "đặt ngủ đủ giờ lên trên danh sách công việc",
            "chừa khoảng trống lịch tuần cho việc phát sinh",
            "nói nhẹ hơn khi bất đồng để khỏi mất sức",
        ),
        "hỏa": (
            "giảm bớt áp lực thành tích để giữ bền sức",
            "giải tỏa căng thẳng qua vận động nhẹ đều",
            "chọn một niềm vui giản dị chăm tâm mỗi ngày",
            "tránh vay mượn vội vì cảm hứng nhất thời",
        ),
        "thổ": (
            "đắp chắc phần gốc tài chính và sức khỏe trước",
            "chậm lại nửa nhịp ở những tháng đổi mùa",
            "giữ nhịp cơm nhà ấm giúp thân tâm ổn định",
            "rà lại nguồn lực thật trước khi nhận việc mới",
        ),
    },
}


# ─── Helpers (Zero-PII, dynamic calendar, fail-closed PD) ───────────────────


def _strip_cjk(text: str) -> str:
    cleaned = _CJK_RE.sub("", unicodedata.normalize("NFC", str(text or "")))
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _clean_text(text: str) -> str:
    cleaned = _strip_cjk(text)
    cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
    cleaned = re.sub(r"\.\.+", ".", cleaned)
    return cleaned.strip()


def _year_can_chi(year: int) -> str:
    """Tính Can–Chi năm theo 60 Hoa Giáp (0 bom đồng hồ)."""
    return f"{_STEMS[(year - 4) % 10]} {_BRANCHES[(year - 4) % 12]}"


@lru_cache(maxsize=64)
def _cached_year_pillar(year: int) -> dict[str, Any]:
    return compute_luu_nien_pillar_by_year(year)


@lru_cache(maxsize=64)
def _lap_xuan_local(year: int, tz_now: str) -> datetime:
    tz = ZoneInfo(doi_gio.mui_hien_tai(tz_now))
    for so_tiet, dt in tiet_khi_trong_nam(year):
        if so_tiet == LAP_XUAN:
            return dt.astimezone(tz)
    return datetime(year, 2, 4, 0, 0, tzinfo=tz)


@lru_cache(maxsize=1)
def _load_verified_pd_sources() -> tuple[dict[str, str], ...]:
    """Đọc fail-closed trực tiếp `manifest.json["public_domain"] is True`."""
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for _engine_key, book_id in _CANDIDATE_SOURCE_BOOKS:
        if book_id in seen:
            continue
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
        out.append({"book_id": book_id, "title_vi": title})
        seen.add(book_id)
    return tuple(out)


@lru_cache(maxsize=128)
def _cached_ts_pair(a: int, b: int) -> dict[str, Any]:
    """Cache kết quả ma trận Thần Số theo cặp số thuần túy (0 PII)."""
    raw = ts_lookup_pair(int(a), int(b))
    return {
        "pair": str(raw.get("pair") or ""),
        "score": str(raw.get("score") or "medium"),
        "points": int(raw.get("points") or 2),
        "label_vi": _strip_cjk(str(raw.get("label_vi") or "Cần quan sát")),
        "a": int(a),
        "b": int(b),
    }


def _sha_pick(seed_key: str, salt: str, size: int) -> int:
    if size <= 1:
        return 0
    digest = hashlib.sha256(f"{seed_key}|{salt}".encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") % size


def _hash_cache_key(parts: tuple[Any, ...]) -> str:
    payload = json.dumps(parts, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _clear_caches() -> None:
    """Xóa cache nội bộ phục vụ kiểm thử đo cold/warm."""
    with _CACHE_LOCK:
        _PERSON_SUMMARY_CACHE.clear()
    _cached_ts_pair.cache_clear()
    _cached_year_pillar.cache_clear()
    _lap_xuan_local.cache_clear()


def _cache_size() -> int:
    with _CACHE_LOCK:
        return len(_PERSON_SUMMARY_CACHE)


def _normalize_relation(relation: str | None) -> str:
    raw = unicodedata.normalize("NFC", str(relation or "spouse")).strip().casefold()
    if raw in _RELATION_ALIASES:
        return _RELATION_ALIASES[raw]
    valid = ", ".join(SUPPORTED_RELATIONS)
    raise ValueError(f"relation không hợp lệ: {relation!r}. Chỉ chấp nhận: {valid}")


def _normalize_gender(gender: str | None) -> tuple[str, bool]:
    g = unicodedata.normalize("NFC", str(gender or "")).strip().casefold()
    if g in ("nữ", "nu", "f", "female"):
        return "nữ", True
    if g in ("nam", "m", "male"):
        return "nam", True
    return "nam", False


def _parse_as_of(as_of_iso: str | None, tz_now: str) -> datetime:
    tz = ZoneInfo(doi_gio.mui_hien_tai(tz_now))
    if not as_of_iso or not str(as_of_iso).strip():
        return datetime.now(tz)
    raw = doi_gio.norm_iso_z(str(as_of_iso).strip())
    if _DATE_ONLY_RE.match(raw):
        d = date.fromisoformat(raw)
        return datetime(d.year, d.month, d.day, 9, 0, 0, tzinfo=tz)
    dt = datetime.fromisoformat(raw)
    return dt.replace(tzinfo=tz) if dt.tzinfo is None else dt.astimezone(tz)


def _normalize_birth_input(
    profile: dict[str, Any] | None,
    raw_tz: str,
) -> tuple[str | None, date | None, bool, str | None]:
    """Chuẩn hóa đầu vào ngày giờ sinh qua `doi_gio.norm_iso_z` + `doi_gio.gio_chuan`.

    Giữ nguyên offset `+07:00` để đạt ADR-0040 idempotent (không lùi đúp giai đoạn 1943–1975).
    """
    p = profile if isinstance(profile, dict) else {}
    raw_birth = p.get("birth_datetime_local")
    if not raw_birth or not str(raw_birth).strip():
        raw_birth = p.get("birth_date")
    if not raw_birth or not str(raw_birth).strip():
        return None, None, False, None

    s = str(raw_birth).strip()
    birth_mien = p.get("birth_mien")
    if birth_mien not in (None, "bac", "nam"):
        birth_mien = None

    if _DATE_ONLY_RE.match(s):
        try:
            d = date.fromisoformat(s)
        except ValueError:
            return None, None, False, "Định dạng ngày sinh chưa hợp lệ nên tạm dùng khung lịch chung."
        return f"{d.isoformat()}T12:00:00", d, False, None

    norm = doi_gio.norm_iso_z(s)
    try:
        chuan = doi_gio.gio_chuan(norm, raw_tz, birth_mien)
        dt = datetime.fromisoformat(chuan)
    except ValueError:
        return None, None, False, "Định dạng ngày giờ sinh chưa hợp lệ nên tạm dùng khung lịch chung."

    tz_local = ZoneInfo(doi_gio.mui_hien_tai(raw_tz))
    local_date = dt.astimezone(tz_local).date() if dt.tzinfo is not None else dt.date()
    return chuan, local_date, True, None


def _element_pair_relation(a: str, b: str, *, a_tag: str, b_tag: str) -> str:
    if not a or not b:
        return "chua_du"
    if a == b:
        return "dong_hanh"
    if ELEMENT_GENERATES.get(a) == b:
        return f"{a_tag}_sinh_{b_tag}"
    if ELEMENT_GENERATES.get(b) == a:
        return f"{b_tag}_sinh_{a_tag}"
    if ELEMENT_CONTROLS.get(a) == b:
        return f"{a_tag}_khac_{b_tag}"
    if ELEMENT_CONTROLS.get(b) == a:
        return f"{b_tag}_khac_{a_tag}"
    return "hoa"


def _dung_vs_ln_code(dung_el: str, stem_el: str, branch_el: str) -> str:
    if not dung_el or (not stem_el and not branch_el):
        return "chua_du"
    hits_good = 0
    hits_ctrl = 0
    for el in (stem_el, branch_el):
        if not el:
            continue
        if el == dung_el or ELEMENT_GENERATES.get(el) == dung_el:
            hits_good += 1
        elif ELEMENT_CONTROLS.get(el) == dung_el:
            hits_ctrl += 1
    if hits_good > hits_ctrl:
        return "thuan"
    if hits_ctrl > hits_good:
        return "khac"
    return "hoa"


def _solar_term_boundary_note(ref_year: int, ref_cc: str, as_of_dt: datetime, lap_xuan_dt: datetime) -> tuple[str, bool]:
    lx_label = lap_xuan_dt.strftime("%d/%m/%Y")
    before_lx = as_of_dt.year == ref_year and as_of_dt < lap_xuan_dt
    note = (
        f"Năm Cá Nhân dương lịch đổi từ 01/01/{ref_year}, còn Lưu Niên tiết khí chỉ chuyển trọn sang {ref_cc} "
        f"từ Lập Xuân {lx_label}."
    )
    if before_lx:
        prev_year = nam_lap_xuan(as_of_dt)
        note += f" Thời điểm hiện tại vẫn trước Lập Xuân nên nhịp tiết khí còn mang dư âm {_year_can_chi(prev_year)}."
    return note, before_lx


def _counts_without_hour(pillars: dict[str, Any]) -> dict[str, float]:
    """Đếm Ngũ hành trên 3 trụ năm–tháng–ngày khi người dùng chưa cung cấp giờ sinh."""
    counts: dict[str, float] = {el: 0.0 for el in FIVE_ELEMENTS}
    for pos in ("year", "month", "day"):
        p = pillars[pos]
        counts[p["stem_element"]] += 1.0
        counts[p["branch_element"]] += 1.0
        for hs in p["hidden_stems"]:
            counts[STEM_ELEMENT[hs]] += 0.3
    return {k: round(v, 2) for k, v in counts.items()}


def _build_minimal_bt_chart(summary: dict[str, Any]) -> dict[str, Any]:
    """Dựng cấu trúc Tứ Trụ tối thiểu KHÔNG chứa PII để gọi `engine.bat_tu.compatibility.analyze_compatibility`."""
    bt = summary["bt"]
    return {
        "gender": bt["gender_norm"],
        "tu_tru": {
            "pillars": {
                "year": {"stem": bt["year_stem"], "branch": bt["year_branch"]},
                "day": {"stem": bt["day_stem"], "branch": bt["day_branch"]},
            },
            "day_master": {"stem": bt["day_stem"], "element": bt["day_element"]},
        },
        "ngu_hanh": {"counts": dict(bt["counts"])},
        "dung_than": {"dung_than_element": bt["dung_element"]},
    }


def _extract_person_summary(
    profile: dict[str, Any] | None,
    *,
    ref_year: int,
    as_of_dt: datetime,
    raw_tz: str,
) -> dict[str, Any]:
    """Trích đặc trưng Bát Tự, Lưu Niên và Thần Số Học của 1 người (0 PII trong cache & output)."""
    p = profile if isinstance(profile, dict) else {}
    effective_raw_tz = str(p.get("timezone") or raw_tz or DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    tz_now = doi_gio.mui_hien_tai(effective_raw_tz)
    gender_norm, has_gender = _normalize_gender(p.get("gender"))
    birth_dt_chuan, birth_date, has_birth_time, birth_note = _normalize_birth_input(p, effective_raw_tz)

    raw_name = p.get("full_birth_name")
    if raw_name is None:
        raw_name = p.get("name")
    clean_name = unicodedata.normalize("NFC", str(raw_name or "")).strip()
    clean_cur_name = unicodedata.normalize("NFC", str(p.get("current_name") or "")).strip() or None
    name_order = str(p.get("name_order") or "vn").strip().lower()
    if name_order not in ("vn", "western"):
        name_order = "vn"

    birth_mien = p.get("birth_mien")
    if birth_mien not in (None, "bac", "nam"):
        birth_mien = None
    raw_lon = p.get("birth_longitude")
    birth_lon = float(raw_lon) if isinstance(raw_lon, (int, float)) and not isinstance(raw_lon, bool) else None

    cache_key = _hash_cache_key(
        (
            METHOD_ID,
            ref_year,
            as_of_dt.date().isoformat(),
            effective_raw_tz,
            gender_norm,
            birth_dt_chuan or "",
            birth_date.isoformat() if birth_date else "",
            has_birth_time,
            birth_mien or "",
            birth_lon,
            clean_name,
            clean_cur_name or "",
            name_order,
        )
    )
    with _CACHE_LOCK:
        cached = _PERSON_SUMMARY_CACHE.get(cache_key)
        if cached is not None:
            _PERSON_SUMMARY_CACHE.move_to_end(cache_key)
            return cached

    notes: list[str] = []
    if birth_note:
        notes.append(birth_note)
    if birth_date is not None and not has_birth_time:
        notes.append("Chưa có giờ sinh nên phần Ngũ hành tạm đọc theo năm–tháng–ngày (khuyết trụ giờ).")

    bt_info: dict[str, Any] = {
        "available": False,
        "gender_norm": gender_norm,
        "has_gender": has_gender,
        "year_stem": "",
        "year_branch": "",
        "day_stem": "",
        "day_branch": "",
        "day_element": "",
        "dung_element": "",
        "hy_element": "",
        "ky_element": "",
        "counts": {el: 0.0 for el in FIVE_ELEMENTS},
    }
    ln_pillar = _cached_year_pillar(ref_year)
    ln_info: dict[str, Any] = {
        "year_can_chi": _year_can_chi(ref_year),
        "stem_element": str(ln_pillar.get("stem_element") or "").lower(),
        "branch_element": str(ln_pillar.get("branch_element") or "").lower(),
        "verdict": "trung",
        "thap_than": "",
        "favorable_months": [],
        "slow_months": [],
    }

    if birth_dt_chuan is not None and birth_date is not None:
        bt = cast_bat_tu(
            birth_datetime_local=birth_dt_chuan,
            timezone=effective_raw_tz,
            gender=gender_norm,
            birth_longitude=birth_lon,
            birth_mien=birth_mien,
        )
        pillars = bt["tu_tru"]["pillars"]
        dt_meta = bt.get("dung_than") or {}
        counts = bt["ngu_hanh"]["counts"] if has_birth_time else _counts_without_hour(pillars)
        bt_info = {
            "available": True,
            "gender_norm": gender_norm,
            "has_gender": has_gender,
            "year_stem": str(pillars["year"]["stem"]),
            "year_branch": str(pillars["year"]["branch"]),
            "day_stem": str(pillars["day"]["stem"]),
            "day_branch": str(pillars["day"]["branch"]),
            "day_element": str(bt["tu_tru"]["day_master"]["element"]).lower(),
            "dung_element": str(dt_meta.get("dung_than_element") or "").lower(),
            "hy_element": str(dt_meta.get("hy_than_element") or "").lower(),
            "ky_element": str(dt_meta.get("ky_than_element") or "").lower(),
            "counts": {k: float(v) for k, v in counts.items()},
        }

        ln = analyze_luu_nien(bt, target_year=ref_year, timezone=tz_now, include_luu_nguyet=True)
        ln_raw = ln.get("luu_nien") or {}
        verdict_raw = str((ln.get("overall_verdict") or {}).get("verdict") or "trung").strip().lower()
        if verdict_raw not in _VERDICT_PLAIN:
            verdict_raw = "trung"
        months = ln.get("luu_nguyet") or []
        thuan = [m for m in months if m.get("verdict") == "thuận"] or [m for m in months if m.get("verdict") == "trung"][:2] or months[:1]
        slow = [m for m in months if m.get("verdict") == "thử thách"] or [m for m in months if m.get("verdict") == "hỗn tạp"][:1] or months[-1:]

        def _pack_month(m: dict[str, Any]) -> dict[str, Any]:
            return {
                "month_index": int(m["month_index"]),
                "month_solar": int(m["month_solar"]),
                "can_chi": _strip_cjk(f"{m['stem']} {m['branch']}"),
                "tiet_khi": _strip_cjk(str(m.get("tiet_khi") or "")),
                "thap_than": _strip_cjk(str(m.get("thap_than") or "")),
            }

        ln_info = {
            "year_can_chi": _year_can_chi(ref_year),
            "stem_element": str(ln_raw.get("stem_element") or ln_info["stem_element"]).lower(),
            "branch_element": str(ln_raw.get("branch_element") or ln_info["branch_element"]).lower(),
            "verdict": verdict_raw,
            "thap_than": _strip_cjk(str(ln_raw.get("thap_than_vs_dm") or "")),
            "favorable_months": [_pack_month(m) for m in thuan[:2]],
            "slow_months": [_pack_month(m) for m in slow[:2]],
        }

    ts_info: dict[str, Any] = {
        "available": False,
        "has_full_name": False,
        "life_path": None,
        "expression": None,
        "soul_urge": None,
        "personality": None,
        "personal_year": None,
        "personal_month": None,
        "chaldean_available": False,
        "chaldean_expression": None,
        "chaldean_soul_urge": None,
        "chaldean_personality": None,
    }
    if birth_date is not None:
        if clean_name:
            ts = cast_than_so(
                clean_name,
                birth_date.isoformat(),
                include_chaldean=True,
                include_dong_phuong=False,
                target_year=ref_year,
                target_month=as_of_dt.month,
                target_day=as_of_dt.day,
                current_name=clean_cur_name,
                name_order=name_order,
                as_of=as_of_dt.date().isoformat(),
            )
            core = ts["core"]
            cycles = ts.get("cycles") or {}
            xref = ts.get("cross_reference") or {}
            ts_info = {
                "available": True,
                "has_full_name": True,
                "life_path": int(core["life_path"]["value"]),
                "expression": int(core["expression"]["value"]),
                "soul_urge": int(core["soul_urge"]["value"]),
                "personality": int(core["personality"]["value"]),
                "personal_year": int((cycles.get("personal_year") or {}).get("value")),
                "personal_month": int((cycles.get("personal_month") or {}).get("value")),
                "chaldean_available": bool(xref.get("expression")),
                "chaldean_expression": int(xref["expression"]) if xref.get("expression") is not None else None,
                "chaldean_soul_urge": int(xref["soul_urge"]) if xref.get("soul_urge") is not None else None,
                "chaldean_personality": int(xref["personality"]) if xref.get("personality") is not None else None,
            }
        else:
            py_only = ts_personal_year(birth_date.day, birth_date.month, ref_year)
            pm_only = ts_personal_month(birth_date.day, birth_date.month, ref_year, as_of_dt.month)
            ts_info = {
                "available": True,
                "has_full_name": False,
                "life_path": None,
                "expression": None,
                "soul_urge": None,
                "personality": None,
                "personal_year": int(py_only["value"]),
                "personal_month": int(pm_only["value"]),
                "chaldean_available": False,
                "chaldean_expression": None,
                "chaldean_soul_urge": None,
                "chaldean_personality": None,
            }
            notes.append("Chưa có họ tên nên phần Thần Số chỉ đọc chu kỳ Năm/Tháng Cá Nhân.")
    else:
        notes.append("Chưa có ngày sinh nên tạm dựng khung giao thoa theo lịch tiết khí năm.")

    summary: dict[str, Any] = {
        "has_birth_date": birth_date is not None,
        "has_birth_time": has_birth_time,
        "has_full_name": bool(clean_name and birth_date is not None),
        "bt": bt_info,
        "ln": ln_info,
        "ts": ts_info,
        "notes": tuple(notes),
    }
    with _CACHE_LOCK:
        _PERSON_SUMMARY_CACHE[cache_key] = summary
        while len(_PERSON_SUMMARY_CACHE) > _SUMMARY_CACHE_MAX:
            _PERSON_SUMMARY_CACHE.popitem(last=False)
    return summary


# ─── Narrative & cross synthesis helpers ────────────────────────────────────


def _compose_self_year_cross_prose(
    *,
    ref_year: int,
    ref_cc: str,
    summary: dict[str, Any],
    dung_vs_py: str,
    dung_vs_ln: str,
    py_vs_ln: str,
    seed_key: str,
) -> tuple[str, str, str]:
    bt = summary["bt"]
    ln = summary["ln"]
    ts = summary["ts"]
    dung_el = bt["dung_element"] or ln["stem_element"] or "thổ"
    py_val = ts["personal_year"]
    verdict = ln["verdict"]

    bridge_parts: list[str] = []
    if py_val is not None:
        py_el = _PY_ELEMENT[py_val]
        bridge_parts.append(
            f"Năm Cá Nhân {py_val} mang khí {_EL_TITLE[py_el]} ({_PY_THEME[py_val]})"
        )
        if bt["available"]:
            bridge_parts.append(
                f"gặp Dụng Thần {_EL_TITLE[dung_el]}: {_DUNG_VS_PY_NOTE.get(dung_vs_py, '')}"
            )
    else:
        bridge_parts.append(f"Lịch năm {ref_year} ({ref_cc}) giữ nền {_EL_TITLE[ln['stem_element'] or 'thổ']}")
    bridge_parts.append(f"so với Lưu Niên {ref_cc}: {_DUNG_VS_LN_NOTE.get(dung_vs_ln, '')}")
    if py_val is not None:
        bridge_parts.append(f"({_PY_VS_LN_NOTE.get(py_vs_ln, '')})")
    bridge_note = _clean_text("; ".join(bridge_parts) + ".")

    lead = _SELF_SUM_LEADS[_sha_pick(seed_key, "s_lead", len(_SELF_SUM_LEADS))].format(y=ref_year, cc=ref_cc)
    verdict_txt = _VERDICT_PLAIN[verdict][_sha_pick(seed_key, "s_verd", 3)]
    trait_txt = _EL_TRAIT[dung_el][_sha_pick(seed_key, "s_trait", 3)]
    if bt["available"] and py_val is not None:
        fav = ln["favorable_months"][0]["month_solar"] if ln["favorable_months"] else None
        fav_seg = f", sáng quanh tháng {fav}" if fav else ""
        body_tpl = _SELF_BODY_FRAMES[_sha_pick(seed_key, "s_body", len(_SELF_BODY_FRAMES))]
        body = body_tpl.format(
            verdict=verdict_txt,
            py=py_val,
            theme=_PY_THEME[py_val],
            trait=trait_txt,
            el=_EL_TITLE[dung_el],
            cc_short=ref_cc,
            fav=fav_seg,
        )
        summary_10s = _clean_text(f"{lead} {body}")
    elif py_val is not None:
        summary_10s = _clean_text(
            f"{lead} Năm Cá Nhân {py_val} gợi nhịp {_PY_THEME[py_val]}; thêm giờ sinh để ghép sát Dụng Thần."
        )
    else:
        summary_10s = _clean_text(
            f"{lead} khung tiết khí mang sắc {_EL_TITLE[ln['stem_element'] or 'thổ']} — "
            f"thêm ngày sinh để soi giao thoa Năm Cá Nhân riêng."
        )

    prio_lead = _SELF_PRIO_LEADS[_sha_pick(seed_key, "s_plead", len(_SELF_PRIO_LEADS))].format(y=ref_year)
    prio_opts = _PRIORITY_BY_VERDICT_EL.get(verdict, _PRIORITY_BY_VERDICT_EL["trung"])[dung_el]
    priority_action = _clean_text(
        f"{prio_lead} {prio_opts[_sha_pick(seed_key, 's_prio', len(prio_opts))]}."
    )
    return bridge_note, summary_10s, priority_action


def _build_self_year_cross_dict(
    summary: dict[str, Any],
    *,
    ref_year: int,
    as_of_dt: datetime,
    tz_now: str,
) -> dict[str, Any]:
    ref_cc = _year_can_chi(ref_year)
    lap_xuan_dt = _lap_xuan_local(ref_year, tz_now)
    boundary_note, before_lx = _solar_term_boundary_note(ref_year, ref_cc, as_of_dt, lap_xuan_dt)

    bt = summary["bt"]
    ln = summary["ln"]
    ts = summary["ts"]
    dung_el = bt["dung_element"]
    py_val = ts["personal_year"]
    py_el = _PY_ELEMENT.get(py_val, "") if py_val is not None else ""
    ln_stem_el = ln["stem_element"]
    ln_branch_el = ln["branch_element"]

    dung_vs_py = _element_pair_relation(dung_el, py_el, a_tag="dung", b_tag="py")
    dung_vs_ln = _dung_vs_ln_code(dung_el, ln_stem_el, ln_branch_el)
    py_vs_ln = _element_pair_relation(py_el, ln_stem_el, a_tag="py", b_tag="ln")

    seed_key = f"{ref_year}|{bt['day_stem']}|{bt['day_branch']}|{dung_el}|{py_val}|{ln['verdict']}|{ts['life_path']}"
    bridge_note, summary_10s, priority_action = _compose_self_year_cross_prose(
        ref_year=ref_year,
        ref_cc=ref_cc,
        summary=summary,
        dung_vs_py=dung_vs_py,
        dung_vs_ln=dung_vs_ln,
        py_vs_ln=py_vs_ln,
        seed_key=seed_key,
    )

    return {
        "reference_year": ref_year,
        "reference_year_can_chi": ref_cc,
        "reference_year_stem_element": ln_stem_el,
        "reference_year_branch_element": ln_branch_el,
        "lap_xuan_local_date": lap_xuan_dt.strftime("%d/%m/%Y"),
        "before_lap_xuan": before_lx,
        "solar_term_boundary_note": boundary_note,
        "has_birth_date": summary["has_birth_date"],
        "has_birth_time": summary["has_birth_time"],
        "has_full_name": summary["has_full_name"],
        "dung_than_element": dung_el,
        "hy_than_element": bt["hy_element"],
        "ky_than_element": bt["ky_element"],
        "day_master_element": bt["day_element"],
        "personal_year": py_val,
        "personal_year_element": py_el,
        "personal_year_element_basis": "lac_thu_cuu_cung" if py_el else "",
        "personal_year_root_theme": _PY_THEME.get(py_val, "") if py_val is not None else "",
        "luu_nien_verdict": ln["verdict"],
        "luu_nien_thap_than": ln["thap_than"],
        "favorable_months": ln["favorable_months"],
        "slow_months": ln["slow_months"],
        "element_bridge": {
            "dung_than_element": dung_el,
            "personal_year_element": py_el,
            "luu_nien_stem_element": ln_stem_el,
            "luu_nien_branch_element": ln_branch_el,
            "dung_vs_py": dung_vs_py,
            "dung_vs_ln": dung_vs_ln,
            "py_vs_ln": py_vs_ln,
            "bridge_note": bridge_note,
        },
        "than_so_summary": {
            "available": ts["available"],
            "life_path": ts["life_path"],
            "expression": ts["expression"],
            "soul_urge": ts["soul_urge"],
            "personality": ts["personality"],
            "personal_year": ts["personal_year"],
            "personal_month": ts["personal_month"],
            "chaldean_available": ts["chaldean_available"],
            "chaldean_expression": ts["chaldean_expression"],
            "chaldean_soul_urge": ts["chaldean_soul_urge"],
            "chaldean_personality": ts["chaldean_personality"],
        },
        "summary_10s": summary_10s,
        "priority_action": priority_action,
    }


def _fmt_elements(els: list[str]) -> str:
    return ", ".join(_EL_TITLE.get(e, e.title()) for e in els if e)


def _compose_partner_prose(
    *,
    rel: str,
    ref_year: int,
    ref_cc: str,
    self_sum: dict[str, Any],
    partner_sum: dict[str, Any],
    nh_comp: dict[str, Any],
    ts_comp: dict[str, Any],
    self_cross: dict[str, Any],
    partner_cross: dict[str, Any],
    seed_key: str,
) -> tuple[list[str], str, str]:
    # Dòng 1: Ngũ hành bù khuyết & Dụng Thần (+ chi ngày)
    opener_1 = _NH_OPENERS[rel][_sha_pick(seed_key, "nh_op", len(_NH_OPENERS[rel]))]
    if nh_comp["available"]:
        b2a = nh_comp["partner_helps_self"]
        a2b = nh_comp["self_helps_partner"]
        if b2a and a2b:
            tpl = _NH_HELPS_BOTH[rel][_sha_pick(seed_key, "nh_body", len(_NH_HELPS_BOTH[rel]))]
            nh_body = tpl.format(b2a=_fmt_elements(b2a), a2b=_fmt_elements(a2b))
        elif b2a:
            tpl = _NH_HELPS_SELF[rel][_sha_pick(seed_key, "nh_body", len(_NH_HELPS_SELF[rel]))]
            nh_body = tpl.format(b2a=_fmt_elements(b2a))
        elif a2b:
            tpl = _NH_HELPS_PARTNER[rel][_sha_pick(seed_key, "nh_body", len(_NH_HELPS_PARTNER[rel]))]
            nh_body = tpl.format(a2b=_fmt_elements(a2b))
        else:
            nh_body = _NH_INDEP[rel][_sha_pick(seed_key, "nh_body", len(_NH_INDEP[rel]))]

        branch_types = nh_comp["cung_phoi_types"]
        b_key = branch_types[0] if branch_types else "bình hòa"
        b_tag = _NH_BRANCH_TAG[rel].get(b_key, _NH_BRANCH_TAG[rel]["bình hòa"])
        dung_tag = (
            f"chung Dụng Thần {_EL_TITLE.get(nh_comp['self_dung_than'], '')}"
            if nh_comp["common_dung_than"] and nh_comp["self_dung_than"]
            else f"Dụng Thần {_EL_TITLE.get(nh_comp['self_dung_than'], 'riêng')} × {_EL_TITLE.get(nh_comp['partner_dung_than'], 'riêng')}"
        )
        line_1 = _clean_text(f"{opener_1} {nh_body}; {b_tag} ({dung_tag}).")
    else:
        line_1 = _clean_text(f"{opener_1} thêm đủ ngày sinh hai phía để đối chiếu rõ chiều bù Ngũ hành và Dụng Thần.")

    # Dòng 2: Thần Số Học bù trừ (Pythagoras + đối chiếu Chaldean khi đủ tên)
    opener_2 = _TS_OPENERS[rel][_sha_pick(seed_key, "ts_op", len(_TS_OPENERS[rel]))]
    lp_pair = ts_comp["life_path_pair"]
    expr_pair = ts_comp["expression_pair"]
    ch_pair = ts_comp["chaldean_expression_pair"]
    py_pair = ts_comp["personal_year_pair"]

    if lp_pair is not None:
        sc = lp_pair["score"]
        tpl = _TS_SCORE_PHRASES[rel][sc][_sha_pick(seed_key, "ts_lp", len(_TS_SCORE_PHRASES[rel][sc]))]
        seg_lp = tpl.format(a=lp_pair["a"], b=lp_pair["b"])
        extras: list[str] = []
        if expr_pair is not None:
            extras.append(f"Sứ Mệnh {expr_pair['a']}×{expr_pair['b']} ({expr_pair['label_vi'].lower()})")
        if ch_pair is not None:
            extras.append(f"đối chiếu Chaldean {ch_pair['a']}×{ch_pair['b']}")
        elif ts_comp["soul_urge_pair"] is not None:
            su = ts_comp["soul_urge_pair"]
            extras.append(f"Khát Tâm {su['a']}×{su['b']}")
        extra_str = f" — {', '.join(extras)}" if extras else ""
        line_2 = _clean_text(f"{opener_2} {seg_lp}{extra_str}.")
    elif py_pair is not None:
        line_2 = _clean_text(
            f"{opener_2} tạm đọc Năm Cá Nhân {py_pair['a']}×{py_pair['b']} ({py_pair['label_vi'].lower()}); "
            f"bổ sung họ tên đầy đủ để mở thêm Đường Đời và Chaldean."
        )
    else:
        line_2 = _clean_text(f"{opener_2} thêm ngày sinh và họ tên để bật đối chiếu Đường Đời cùng Chaldean.")

    # Dòng 3: Giao thoa năm + việc đời thường theo đúng vai trò
    y_open = _YEAR_OPENERS[rel][_sha_pick(seed_key, "yr_op", len(_YEAR_OPENERS[rel]))].format(y=ref_year, cc=ref_cc)
    target_el = (
        (nh_comp["partner_helps_self"][0] if nh_comp["partner_helps_self"] else "")
        or nh_comp["self_dung_than"]
        or self_sum["ln"]["stem_element"]
        or "thổ"
    )
    act_opts = _EL_ACTION_BY_ROLE[rel][target_el]
    chosen_act = act_opts[_sha_pick(seed_key, "act", len(act_opts))]

    s_py = self_cross["personal_year"]
    p_py = partner_cross["personal_year"]
    if s_py is not None and p_py is not None:
        s_theme = _PY_THEME[s_py]
        p_theme = _PY_THEME[p_py]
        s_verd = _VERDICT_PLAIN[self_sum["ln"]["verdict"]][_sha_pick(seed_key, "s_v2", 3)]
        p_verd = _VERDICT_PLAIN[partner_sum["ln"]["verdict"]][_sha_pick(seed_key, "p_v2", 3)]
        line_3 = _clean_text(
            f"{y_open} bạn ở Năm Cá Nhân {s_py} ({s_theme}, {s_verd}) gặp nhịp {p_py} ({p_theme}, {p_verd}) — "
            f"gợi ý nhỏ: {chosen_act}."
        )
        pair_year_note = _clean_text(
            f"Năm {ref_year} ({ref_cc}): bạn đang {s_theme} còn phía kia {p_theme}; "
            f"đồng điệu hơn khi {chosen_act}."
        )
    else:
        line_3 = _clean_text(f"{y_open} khung tiết khí chung nhắc ưu tiên {chosen_act}.")
        pair_year_note = _clean_text(f"Năm {ref_year} ({ref_cc}): bổ sung ngày sinh hai phía để soi giao thoa Năm Cá Nhân.")

    priority_action = _clean_text(f"{chosen_act[0].upper()}{chosen_act[1:]}.")
    return [line_1, line_2, line_3], pair_year_note, priority_action


def _compute_harmony_metrics(
    bt_out: dict[str, Any] | None,
    ts_aspects: dict[str, dict[str, Any] | None],
) -> dict[str, Any]:
    bt_score: int | None = None
    bt_label = "chưa đủ"
    bt_pct: float | None = None
    listen_points = 0

    if bt_out is not None:
        bt_score = int(bt_out["overall"]["score"])
        bt_label = str(bt_out["overall"]["label"])
        # Thang đo thật của engine.bat_tu.compatibility: ~[-6..+11] -> chuẩn hóa tuyến tính 0..100
        bt_pct = max(0.0, min(100.0, ((bt_score + 6.0) / 17.0) * 100.0))
        if bt_score < 0:
            listen_points += 1
        for inter in (bt_out.get("cung_phoi") or {}).get("interactions") or []:
            if "căng" in str(inter.get("polarity", "")):
                listen_points += 1
        if str((bt_out.get("day_master_compat") or {}).get("polarity", "")).startswith("căng"):
            listen_points += 1

    weights = {"life_path": 0.40, "expression": 0.25, "soul_urge": 0.20, "personality": 0.15}
    w_sum = 0.0
    w_pts = 0.0
    for key, weight in weights.items():
        row = ts_aspects.get(key)
        if row is not None:
            w_sum += weight
            w_pts += row["points"] * weight
            if row["score"] == "low":
                listen_points += 1

    ts_pct: int | None = None
    ts_label = "chưa đủ"
    if w_sum > 0:
        ts_pct = round((w_pts / w_sum / 3.0) * 100)
        ts_label = "Thuận khí" if ts_pct >= 75 else ("Cần quan sát" if ts_pct >= 55 else "Ma sát hữu ích")

    if bt_pct is not None and ts_pct is not None:
        harmony_pct = round(0.55 * bt_pct + 0.45 * ts_pct)
        basis = "55% Bát Tự (Nạp Âm, Can ngày, Chi ngày, Ngũ hành bù) + 45% Thần Số Học (ma trận Pythagoras)"
    elif bt_pct is not None:
        harmony_pct = round(bt_pct)
        basis = "100% Bát Tự (thiếu họ tên nên chưa cộng ma trận tên Pythagoras)"
    elif ts_pct is not None:
        harmony_pct = int(ts_pct)
        basis = "100% Thần Số Học (ma trận Pythagoras)"
    else:
        harmony_pct = 0
        basis = "Chưa đủ ngày sinh hai phía để chấm nhịp tương tác"

    if bt_pct is None and ts_pct is None:
        harmony_label = "Chưa đủ dữ liệu"
    elif harmony_pct >= 70:
        harmony_label = "Thuận nhịp"
    elif harmony_pct >= 50:
        harmony_label = "Bổ trợ cân bằng"
    else:
        harmony_label = "Cần lắng nghe thêm"

    return {
        "harmony_pct": harmony_pct,
        "harmony_label": harmony_label,
        "listen_points_count": listen_points,
        "bat_tu_score": bt_score,
        "bat_tu_label": bt_label,
        "than_so_pct": ts_pct,
        "than_so_label": ts_label,
        "score_basis": basis,
    }


# ─── Public API ─────────────────────────────────────────────────────────────


def compute_personal_year_luu_nien_cross(
    self_profile: dict[str, Any] | None,
    *,
    reference_year: int | None = None,
    timezone: str = DEFAULT_TIMEZONE,
    as_of_iso: str | None = None,
) -> dict[str, Any]:
    """Giao thoa tất định Năm Cá Nhân dương lịch (`01/01`) × Lưu Niên Can–Chi tiết khí (Lập Xuân).

    Tuyệt đối Zero-PII và 0-LLM.
    """
    t0 = time.perf_counter()
    raw_tz = str(timezone or DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    tz_now = doi_gio.mui_hien_tai(raw_tz)
    as_of_dt = _parse_as_of(as_of_iso, tz_now)
    ref_year = int(reference_year) if reference_year is not None else as_of_dt.year

    summary = _extract_person_summary(self_profile, ref_year=ref_year, as_of_dt=as_of_dt, raw_tz=raw_tz)
    cross = _build_self_year_cross_dict(summary, ref_year=ref_year, as_of_dt=as_of_dt, tz_now=tz_now)

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return {
        "method_id": METHOD_ID,
        **cross,
        "notes": list(summary["notes"]),
        "framing_note": (
            "Đây là góc nhìn tự soi nhịp thời gian giữa lịch dương và lịch tiết khí; "
            "không phải lời phán cố định và không thay thế quyết định tài chính, pháp lý hay y tế."
        ),
        "sources": [dict(s) for s in _load_verified_pd_sources()],
        "elapsed_ms": elapsed_ms,
        "zero_llm": True,
    }


def analyze_partner_complement(
    self_profile: dict[str, Any] | None,
    partner_profile: dict[str, Any] | None,
    *,
    relation: str = "spouse",
    reference_year: int | None = None,
    timezone: str = DEFAULT_TIMEZONE,
    as_of_iso: str | None = None,
) -> dict[str, Any]:
    """Tổng hợp tất định Bù khuyết Ngũ hành & Thần Số cho 3 vai trò `spouse` / `child` / `partner`.

    Trả đúng 3 dòng `ba_dong_bu_tru`, điểm nhịp hòa hợp/cần lắng nghe và giao thoa Năm Cá Nhân × Lưu Niên.
    """
    t0 = time.perf_counter()
    rel = _normalize_relation(relation)
    raw_tz = str(timezone or DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    tz_now = doi_gio.mui_hien_tai(raw_tz)
    as_of_dt = _parse_as_of(as_of_iso, tz_now)
    ref_year = int(reference_year) if reference_year is not None else as_of_dt.year
    ref_cc = _year_can_chi(ref_year)

    self_sum = _extract_person_summary(self_profile, ref_year=ref_year, as_of_dt=as_of_dt, raw_tz=raw_tz)
    partner_sum = _extract_person_summary(partner_profile, ref_year=ref_year, as_of_dt=as_of_dt, raw_tz=raw_tz)

    self_cross = _build_self_year_cross_dict(self_sum, ref_year=ref_year, as_of_dt=as_of_dt, tz_now=tz_now)
    partner_cross = _build_self_year_cross_dict(partner_sum, ref_year=ref_year, as_of_dt=as_of_dt, tz_now=tz_now)

    bt_out: dict[str, Any] | None = None
    nh_comp: dict[str, Any] = {
        "available": False,
        "self_dung_than": self_sum["bt"]["dung_element"],
        "partner_dung_than": partner_sum["bt"]["dung_element"],
        "common_dung_than": False,
        "partner_helps_self": [],
        "self_helps_partner": [],
        "day_master_relation": "chua_du",
        "cung_phoi_types": [],
        "nap_am_relation": "chua_du",
    }
    if self_sum["bt"]["available"] and partner_sum["bt"]["available"]:
        bt_rel_type = "parent_child" if rel == "child" else rel
        bt_out = bt_analyze_compatibility(
            _build_minimal_bt_chart(self_sum),
            _build_minimal_bt_chart(partner_sum),
            relationship_type=bt_rel_type,
        )
        dyn = bt_out["ngu_hanh_dynamics"]
        nh_comp = {
            "available": True,
            "self_dung_than": str(dyn.get("dung_a") or ""),
            "partner_dung_than": str(dyn.get("dung_b") or ""),
            "common_dung_than": bool(dyn.get("common_dung_than")),
            "partner_helps_self": list(dyn.get("b_helps_a") or []),
            "self_helps_partner": list(dyn.get("a_helps_b") or []),
            "day_master_relation": str((bt_out.get("day_master_compat") or {}).get("type") or "ngũ hành"),
            "cung_phoi_types": [
                str(i.get("type") or "")
                for i in ((bt_out.get("cung_phoi") or {}).get("interactions") or [])
                if i.get("type")
            ],
            "nap_am_relation": str(((bt_out.get("nap_am") or {}).get("relation") or {}).get("type") or "bình hòa"),
        }

    s_ts = self_sum["ts"]
    p_ts = partner_sum["ts"]

    def _pair_if_both(key: str) -> dict[str, Any] | None:
        va = s_ts.get(key)
        vb = p_ts.get(key)
        if va is None or vb is None:
            return None
        return _cached_ts_pair(int(va), int(vb))

    lp_pair = _pair_if_both("life_path")
    expr_pair = _pair_if_both("expression")
    su_pair = _pair_if_both("soul_urge")
    pers_pair = _pair_if_both("personality")
    ch_expr_pair = _pair_if_both("chaldean_expression")
    py_pair = _pair_if_both("personal_year")

    ts_aspects = {
        "life_path": lp_pair,
        "expression": expr_pair,
        "soul_urge": su_pair,
        "personality": pers_pair,
    }
    ts_comp = {
        "available": any(v is not None for v in (lp_pair, expr_pair, su_pair, pers_pair, py_pair)),
        "has_both_names": bool(s_ts["has_full_name"] and p_ts["has_full_name"]),
        "life_path_pair": lp_pair,
        "expression_pair": expr_pair,
        "soul_urge_pair": su_pair,
        "personality_pair": pers_pair,
        "chaldean_available": ch_expr_pair is not None,
        "chaldean_expression_pair": ch_expr_pair,
        "personal_year_pair": py_pair,
    }

    harmony = _compute_harmony_metrics(bt_out, ts_aspects)

    seed_key = "|".join(
        str(x)
        for x in (
            rel,
            ref_year,
            self_sum["bt"]["day_stem"],
            self_sum["bt"]["day_branch"],
            nh_comp["self_dung_than"],
            partner_sum["bt"]["day_stem"],
            partner_sum["bt"]["day_branch"],
            nh_comp["partner_dung_than"],
            nh_comp["partner_helps_self"],
            nh_comp["self_helps_partner"],
            nh_comp["cung_phoi_types"],
            s_ts["life_path"],
            p_ts["life_path"],
            s_ts["expression"],
            p_ts["expression"],
            s_ts["personal_year"],
            p_ts["personal_year"],
            self_sum["ln"]["verdict"],
            partner_sum["ln"]["verdict"],
        )
    )
    ba_dong, pair_year_note, priority_action = _compose_partner_prose(
        rel=rel,
        ref_year=ref_year,
        ref_cc=ref_cc,
        self_sum=self_sum,
        partner_sum=partner_sum,
        nh_comp=nh_comp,
        ts_comp=ts_comp,
        self_cross=self_cross,
        partner_cross=partner_cross,
        seed_key=seed_key,
    )

    notes = list(dict.fromkeys([*self_sum["notes"], *partner_sum["notes"]]))
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)

    return {
        "method_id": METHOD_ID,
        "relation": rel,
        "relation_label_vi": _RELATION_LABELS[rel],
        "reference_year": ref_year,
        "reference_year_can_chi": ref_cc,
        "solar_term_boundary_note": self_cross["solar_term_boundary_note"],
        "ba_dong_bu_tru": ba_dong,
        "harmony_score": harmony,
        "ngu_hanh_complement": nh_comp,
        "than_so_complement": ts_comp,
        "year_cross": {
            "reference_year": ref_year,
            "reference_year_can_chi": ref_cc,
            "solar_term_boundary_note": self_cross["solar_term_boundary_note"],
            "self_personal_year": self_cross["personal_year"],
            "partner_personal_year": partner_cross["personal_year"],
            "self_luu_nien_verdict": self_cross["luu_nien_verdict"],
            "partner_luu_nien_verdict": partner_cross["luu_nien_verdict"],
            "self_dung_than": self_cross["dung_than_element"],
            "partner_dung_than": partner_cross["dung_than_element"],
            "self_summary_10s": self_cross["summary_10s"],
            "partner_summary_10s": partner_cross["summary_10s"],
            "pair_year_note": pair_year_note,
            "priority_action": priority_action,
        },
        "data_completeness": {
            "self_has_birth_date": self_sum["has_birth_date"],
            "self_has_birth_time": self_sum["has_birth_time"],
            "self_has_full_name": self_sum["has_full_name"],
            "partner_has_birth_date": partner_sum["has_birth_date"],
            "partner_has_birth_time": partner_sum["has_birth_time"],
            "partner_has_full_name": partner_sum["has_full_name"],
            "notes": notes,
        },
        "framing_note": (
            "Nội dung soi chiều bù trừ và thói quen phối hợp giữa hai cá nhân; "
            "không phán hợp khắc định mệnh và không thay thế tư vấn tâm lý, pháp lý hay tài chính."
        ),
        "sources": [dict(s) for s in _load_verified_pd_sources()],
        "elapsed_ms": elapsed_ms,
        "zero_llm": True,
    }


def build_tang_7_companions_summary(
    self_profile: dict[str, Any] | None,
    companions: list[dict[str, Any]] | None,
    *,
    reference_year: int | None = None,
    timezone: str = DEFAULT_TIMEZONE,
    as_of_iso: str | None = None,
) -> dict[str, Any]:
    """Tổng hợp Tầng 7 cho `0..N` người thương / con cái / cộng sự an toàn (Zero-PII, 0-LLM)."""
    t0 = time.perf_counter()
    raw_tz = str(timezone or DEFAULT_TIMEZONE).strip() or DEFAULT_TIMEZONE
    tz_now = doi_gio.mui_hien_tai(raw_tz)
    as_of_dt = _parse_as_of(as_of_iso, tz_now)
    ref_year = int(reference_year) if reference_year is not None else as_of_dt.year
    ref_cc = _year_can_chi(ref_year)

    self_cross = compute_personal_year_luu_nien_cross(
        self_profile,
        reference_year=ref_year,
        timezone=raw_tz,
        as_of_iso=as_of_iso,
    )

    items: list[dict[str, Any]] = []
    by_relation: dict[str, int] = {r: 0 for r in SUPPORTED_RELATIONS}
    el_counter: Counter[str] = Counter()
    skipped_count = 0

    for comp in (companions or []):
        if not isinstance(comp, dict):
            skipped_count += 1
            continue
        rel_raw = comp.get("relation") if comp.get("relation") is not None else comp.get("role")
        rel = _normalize_relation(rel_raw) if rel_raw else "spouse"
        by_relation[rel] += 1
        slot_index = len(items) + 1
        slot_label = f"{_RELATION_SLOT_SHORT[rel]} #{by_relation[rel]}"

        entry = analyze_partner_complement(
            self_profile,
            comp,
            relation=rel,
            reference_year=ref_year,
            timezone=raw_tz,
            as_of_iso=as_of_iso,
        )
        for el in entry["ngu_hanh_complement"]["partner_helps_self"]:
            el_counter[el] += 1

        entry["slot_index"] = slot_index
        entry["slot_label"] = slot_label
        items.append(entry)

    top_elements = [el for el, _cnt in el_counter.most_common()]
    if not items:
        overall_note = _clean_text(
            f"Chưa có hồ sơ người đồng hành nào cho năm {ref_year} ({ref_cc}); "
            f"bạn vẫn xem trước giao thoa Năm Cá Nhân × Lưu Niên riêng ở trên."
        )
    elif top_elements:
        overall_note = _clean_text(
            f"Đã tổng hợp {len(items)} hồ sơ Tầng 7 cho năm {ref_year} ({ref_cc}); "
            f"các hành được tiếp sức nhiều nhất gồm {_fmt_elements(top_elements)}."
        )
    else:
        overall_note = _clean_text(
            f"Đã tổng hợp {len(items)} hồ sơ Tầng 7 cho năm {ref_year} ({ref_cc}); "
            f"mỗi người giữ nhịp khí riêng dễ tôn trọng vùng tự chủ."
        )

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    return {
        "method_id": METHOD_ID,
        "reference_year": ref_year,
        "reference_year_can_chi": ref_cc,
        "solar_term_boundary_note": self_cross["solar_term_boundary_note"],
        "self_year_cross": self_cross,
        "companion_count": len(items),
        "skipped_count": skipped_count,
        "by_relation": by_relation,
        "top_complement_elements": top_elements,
        "overall_note": overall_note,
        "items": items,
        "sources": [dict(s) for s in _load_verified_pd_sources()],
        "elapsed_ms": elapsed_ms,
        "zero_llm": True,
    }
