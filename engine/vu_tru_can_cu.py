"""Căn cứ sách của trang "Vũ trụ hiện tại".

Mọi câu nói về NGHĨA trên trang ấy phải chỉ ra được một dòng ở đây: câu sách chép nguyên
và số trang của tệp trong thư viện. Không có dòng thì trang để trống, không tự viết thay.

Số trang là trang của TỆP (trang_pdf) trong `data/yi_publishing/doc_gg/<sách>/trang.jsonl`,
đã mở từng trang đối chiếu ngày 2026-12-23. Chữ in sai do máy đọc ("Dươmg") được sửa lại
đúng chính tả, không sửa ý.

Bảng nằm trong mã (không nằm ở `data/`) để đi cùng gói đưa lên máy chủ, khỏi phải chép tay.
Mười hai quẻ ở đây gắn với THÁNG ÂM LỊCH; bảng `HOI_QUE` của `engine/hoang_cuc` cũng là
mười hai quẻ ấy nhưng gắn với tầng hội của Hoàng Cực, dẫn sách khác.
"""

from __future__ import annotations

SACH_KINH_DICH = "Chu Dịch (bản cổ văn đối chiếu)"
SACH_TU_TRU = "Tứ Trụ cổ pháp (quy ước Lập xuân & Tiết lệnh)"
SACH_MAI_HOA = "Mai Hoa Dịch Số (Thiệu Khang Tiết — cổ tịch)"

# Mười hai quẻ ứng mười hai tháng âm lịch. `hao` đọc từ dưới lên, 1 là hào dương.
# Từ tháng Mười một (tháng có ngày Đông chí) mỗi tháng thêm một hào dương ở dưới;
# từ tháng Năm (tháng có ngày Hạ chí) mỗi tháng thêm một hào âm ở dưới.
MUOI_HAI_QUE_THANG: tuple[dict, ...] = (
    {
        "thang_am": 11,
        "ten": "Phục",
        "hao": (1, 0, 0, 0, 0, 0),
        "cau": "Trong một năm, Âm thịnh đã cực, ngày Đông chí thì một khí Dương lại sinh ra ở trong đất, cho nên là quẻ Phục.",
        "loi_cua": "Truyện của Trình Di",
        "trang": 419,
    },
    {
        "thang_am": 12,
        "ten": "Lâm",
        "hao": (1, 1, 0, 0, 0, 0),
        "cau": "Hai khí Dương đương lớn, dần dần lấn bức khí Âm, cho nên là Lâm, tức là quẻ về tháng chạp.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 360,
    },
    {
        "thang_am": 1,
        "ten": "Thái",
        "hao": (1, 1, 1, 0, 0, 0),
        "cau": "Thái là hanh thông, nó là quẻ trời đất giao nhau mà hai khí thông nhau, cho nên là thái, quẻ tháng giêng đó.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 260,
    },
    {
        "thang_am": 2,
        "ten": "Đại Tráng",
        "hao": (1, 1, 1, 1, 0, 0),
        "cau": "Lớn chỉ về Dương, bốn hào Dương thịnh lớn, cho nên là lớn mạnh, tức là quẻ về tháng hai.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 546,
    },
    {
        "thang_am": 3,
        "ten": "Quải",
        "hao": (1, 1, 1, 1, 1, 0),
        "cau": "Quải nghĩa là quyết, tức là khí Dương khơi tháo khí Âm, nó là quẻ về tháng ba.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 669,
    },
    {
        "thang_am": 4,
        "ten": "Kiền",
        "hao": (1, 1, 1, 1, 1, 1),
        "cau": "Quyết hết thì là quẻ thuần Kiền, tức là quẻ về tháng Tư.",
        "loi_cua": "Bản nghĩa của Chu Hy, ở quẻ Cấu",
        "trang": 685,
    },
    {
        "thang_am": 5,
        "ten": "Cấu",
        "hao": (0, 1, 1, 1, 1, 1),
        "cau": "Đến quẻ Cấu, rồi một khí Âm có thể hiện được, mới quẻ tháng Năm.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 685,
    },
    {
        "thang_am": 6,
        "ten": "Độn",
        "hao": (0, 0, 1, 1, 1, 1),
        "cau": "Độn là lui tránh, nó là quẻ hai khí Âm lớn dần, khí Dương nên lui tránh, cho nên là trốn, tức là quẻ thuộc về tháng sáu.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 535,
    },
    {
        "thang_am": 7,
        "ten": "Bĩ",
        "hao": (0, 0, 0, 1, 1, 1),
        "cau": "Bĩ là bế tắc, tức là quẻ tháng bảy.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 274,
    },
    {
        "thang_am": 8,
        "ten": "Quán",
        "hao": (0, 0, 0, 0, 1, 1),
        "cau": "Hai hào Dương phải tiêu, chính là quẻ tháng tám.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 371,
    },
    {
        "thang_am": 9,
        "ten": "Bác",
        "hao": (0, 0, 0, 0, 0, 1),
        "cau": "Năm hào Âm ở dưới mà đương sinh, một hào Dương ở trên mà sắp hết, Âm thịnh lớn mà Dương tiêu rụng, đó là quẻ về tháng chín.",
        "loi_cua": "Bản nghĩa của Chu Hy",
        "trang": 408,
    },
    {
        "thang_am": 10,
        "ten": "Khôn",
        "hao": (0, 0, 0, 0, 0, 0),
        "cau": "Đẽo hết thì là quẻ thuần Khôn, tức quẻ thuộc về tháng mười.",
        "loi_cua": "Bản nghĩa của Chu Hy, ở quẻ Phục",
        "trang": 420,
    },
)

# Bốn trụ lấy từ đâu ra. `vong` trỏ vào một trong ba vòng quay của trang:
# "mat_troi" (Trái đất quanh Mặt trời), "trai_dat" (Trái đất tự quay), "dem" (chỉ là đếm).
BON_TRU: tuple[dict, ...] = (
    {
        "tru": "nam",
        "ten": "Năm",
        "vong": "mat_troi",
        "cach": "Đổi ở tiết Lập xuân, lúc Mặt trời tới 315°.",
        "cau": "Ranh giới để phân chia giữa năm trước và năm sau là thời điểm lập xuân.",
        "sach": SACH_TU_TRU,
        "trang": 37,
        "ghi_chu": "Bát Tự đổi năm ở Lập xuân. Tử Vi thì đổi năm ở mồng Một Tết.",
    },
    {
        "tru": "thang",
        "ten": "Tháng",
        "vong": "mat_troi",
        "cach": "Đổi mỗi khi Mặt trời đi thêm 30°, đúng mười hai tiết đầu tháng.",
        "cau": "Ranh giới giữa các tháng căn cứ vào tiết lệnh để xác định.",
        "sach": SACH_TU_TRU,
        "trang": 41,
        "ghi_chu": "Đây là tháng theo tiết, khác tháng âm lịch đi theo tuần trăng.",
    },
    {
        "tru": "ngay",
        "ten": "Ngày",
        "vong": "dem",
        "cach": "Đếm nối nhau sáu mươi ngày một vòng, không dừng, không theo thiên thể nào.",
        "cau": None,
        "sach": None,
        "trang": None,
        "ghi_chu": "Ngày mới bắt đầu từ giờ Tý, tức 23 giờ đêm.",
    },
    {
        "tru": "gio",
        "ten": "Giờ",
        "vong": "trai_dat",
        "cach": "Trái đất quay một vòng chia làm mười hai giờ, mỗi giờ dài hai tiếng đồng hồ.",
        "cau": "Việc tính giờ của mỗi ngày là lấy giờ tí tức 23 giờ làm ranh giới. Mỗi giờ trong âm lịch gồm hai tiếng đồng hồ, nên một ngày chỉ có 12 giờ.",
        "sach": SACH_TU_TRU,
        "trang": 46,
        "ghi_chu": None,
    },
)

# Phép lập quẻ theo năm, tháng, ngày, giờ của Mai Hoa.
MAI_HOA_PHEP = {
    "cau": "Căn cứ vào số của năm, số của tháng, số của ngày, mà xác định quẻ trên (thượng quái); căn cứ vào số của năm, số của tháng, số của ngày và số của giờ, để xác định quẻ dưới (hạ quái). Lại dùng tổng hoà của số năm, tháng, ngày, giờ để xác định hào.",
    "sach": SACH_MAI_HOA,
    "trang": 641,
}

# Lời dặn của Thiệu Khang Tiết: không có việc thì không xem. Vì vậy quẻ của "phút này"
# trên trang chỉ là ví dụ về phép tính, không phải lời nói với người đang xem.
MAI_HOA_LOI_DAN = {
    "cau_han_viet": "Bất động bất chiêm, bất nhân sự bất chiêm.",
    "nghia": "Không có gì động thì không xem, không có việc thì không xem.",
    "sach": SACH_MAI_HOA,
    "trang": 64,
}

SACH_TU_VI = "Tử Vi Đẩu Số (cổ pháp xác định ô bản thân)"
SACH_HA_LAC = "Hà Lạc Lý Số (quy ước bốn quẻ Hoá Công)"
SACH_KY_MON = "Kỳ Môn Độn Giáp (quy ước Dương/Âm độn)"
SACH_HOANG_CUC = "Hoàng Cực Kinh Thế (Thiệu Khang Tiết — cổ tịch)"

# Mỗi môn chia vòng trời ra sao (các vành bật tắt trên cảnh 3D). Môn nào chưa có trang sách nói cách chia
# thì chưa có vành: sáu khí của Đông y đang thiếu, ngày 2026-12-24 dò cả thư viện chưa thấy trang nào.
# `loai`: "do" là chia đều theo chỗ Mặt trời đứng thật, "ky_hieu" là gán ký hiệu lên vòng ấy.
PHAI_TREN_TROI: tuple[dict, ...] = (
    {
        "id": "tay",
        "ten": "Chiêm tinh Tây",
        "loai": "do",
        "cach": "Mười hai cung đều nhau, mỗi cung 30°, bắt đầu từ chỗ Mặt trời đứng ngày Xuân phân.",
        "cau": None,
        "sach": None,
        "trang": None,
    },
    {
        "id": "bat_tu",
        "ten": "Bát Tự",
        "loai": "do",
        "cach": "Mười hai tháng tiết. Mặt trời sang ô mới là đổi trụ tháng, bắt đầu từ Lập xuân là tháng Dần.",
        "cau": "Ranh giới giữa các tháng căn cứ vào tiết lệnh để xác định.",
        "sach": SACH_TU_TRU,
        "trang": 41,
    },
    {
        "id": "tu_vi",
        "ten": "Tử Vi",
        "loai": "ky_hieu",
        "cach": "Mười hai ô của lá số nếu có người sinh đúng lúc này. Ô bản thân tính từ tháng âm lịch và giờ, nên cứ hai tiếng lại sang ô khác. Đây là ký hiệu của lá số, không phải sao trên trời.",
        "cau": "Bắt đầu từ cung Dần là tháng Giêng, đếm theo chiều thuận đến tháng sinh, rồi từ cung ấy, gọi là giờ Tý, đếm theo chiều nghịch đến giờ sinh, ngừng lại ở cung nào, an Mệnh ở cung đó.",
        "sach": SACH_TU_VI,
        "trang": 7,
    },
    {
        "id": "kinh_dich",
        "ten": "Kinh Dịch",
        "loai": "ky_hieu",
        "cach": "Mười hai quẻ của mười hai tháng âm lịch. Từ Đông chí mỗi tháng thêm một vạch liền ở dưới, từ Hạ chí mỗi tháng thêm một vạch đứt.",
        "cau": "Trong một năm, Âm thịnh đã cực, ngày Đông chí thì một khí Dương lại sinh ra ở trong đất, cho nên là quẻ Phục.",
        "sach": SACH_KINH_DICH,
        "trang": 419,
    },
    {
        "id": "mai_hoa",
        "ten": "Mai Hoa",
        "loai": "ky_hieu",
        "cach": "Tám quẻ mạnh lên theo mùa: Chấn, Tốn mùa xuân; Ly mùa hạ; Càn, Đoài mùa thu; Khảm mùa đông; Khôn, Cấn ở tháng cuối mỗi mùa.",
        "cau": "“Chấn” “Tốn” Mộc: vượng ư xuân. “Ly” Hoả: vượng ư hạ. “Càn” “Đoài” Kim: vượng ư thu. “Khảm” Thuỷ: vượng ư đông. “Khôn” “Cấn” Thổ: vượng ư Thìn, Tuất, Sửu, Mùi.",
        "sach": SACH_MAI_HOA,
        "trang": 24,
    },
    {
        "id": "ha_lac",
        "ten": "Hà Lạc",
        "loai": "ky_hieu",
        "cach": "Bốn quẻ Hoá Công, đổi ở hai ngày chí và hai ngày phân.",
        "cau": "Sinh sau Đông Chí, trước Xuân Phân: Khảm. Sinh sau Xuân Phân, trước Hạ Chí: Chấn. Sinh sau Hạ Chí, trước Thu Phân: Li. Sinh sau Thu Phân, trước Đông Chí: Đoài.",
        "sach": SACH_HA_LAC,
        "trang": 37,
    },
    {
        "id": "ky_mon",
        "ten": "Kỳ Môn",
        "loai": "ky_hieu",
        "cach": "Chia năm làm hai nửa: nửa ngày dài dần và nửa ngày ngắn dần.",
        "cau": "Từ Đông chí đến Mang Chủng là Dương độn; Từ Hạ chí đến Đại tuyết là Âm độn.",
        "sach": SACH_KY_MON,
        "trang": 54,
    },
    {
        "id": "hoang_cuc",
        "ten": "Hoàng Cực",
        "loai": "ky_hieu",
        "cach": "Vòng 64 quẻ Tiên Thiên của Thiệu Khang Tiết. Quẻ Phục mở đầu ở Đông chí, quẻ Cấu ở Hạ chí; vạch trong cùng là hào dưới cùng.",
        "cau": "乾為夏至,泰、履為立夏,臨、同人為春分,明夷、無妄為立春 … 姤亦為夏至,訟、升為立秋,遯、師為秋分,謙、否為立冬,坤、復為冬至。",
        "nghia": "Càn là Hạ chí; Thái, Lý là Lập hạ; Lâm, Đồng Nhân là Xuân phân; Minh Di, Vô Vọng là Lập xuân. Cấu cũng là Hạ chí; Tụng, Thăng là Lập thu; Độn, Sư là Thu phân; Khiêm, Bĩ là Lập đông; Khôn, Phục là Đông chí.",
        "sach": SACH_HOANG_CUC,
        "trang": 394,
    },
)
