"""Lập `data/tu_vi/thu_vien.json`: mỗi bộ sách Tử Vi một dòng, bản chép gom vào bản chính (ADR-0029).

Tên và tác giả lấy từ trang đầu của chính cuốn sách (đọc ngày 2026-12-23), không lấy tên tệp. Số trang, độ đúng khi máy đọc lấy
từ sổ `data/yi_publishing/doc_gg/muc_luc.json` (chỉ có ở máy đã đọc sách). Số ý trong kho KHÔNG ghi ở đây: `engine/tu_vi/danh_muc.py`
đếm lại mỗi lần hỏi.

Chạy: .venv/bin/python3 scripts/lap_danh_muc_tu_vi.py [thư mục doc_gg]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
RA = GOC / "data" / "tu_vi" / "thu_vien.json"

# thư mục chính | tên | tác giả hay người dịch | bản chép (cách nhau dấu phẩy) | bộ ý trong kho | ghi chú
BANG = """
tuvidauso-zh|Tử Vi Đẩu Số Toàn Thư, bản chữ Hán (紫微斗数全书)|Trần Đoàn, La Hồng Tiên biên soạn||tu-vi-toan-thu-han,tu-vi-dau-so-toan-thu-zh,tuvidauso-zh-q1q3q4,tuvi-toan-thu-lht-zh|Quyển 1 và 2 đã dịch lại từ chữ Hán. Hai bộ q1q3q4 và zh lấy từ bản phiên âm, nay chỉ dùng để đối chứng.
tam-hop-phai-quyen-2|Trung Châu Tử Vi Đẩu Số, Tam Hợp Phái, quyển 2|Nguyễn Anh Vũ, theo Vương Đình Chi||trung-chau-tu-vi-dau-so-2|Tệp gốc đặt tên là "Tam Hợp Phái quyển 2".
tam-hop-phai-quyen-1|Trung Châu Tử Vi Đẩu Số, Tam Hợp Phái, quyển 1|Nguyễn Anh Vũ, theo Vương Đình Chi||tam-hop-phai-quyen-1|Tệp gốc đặt tên là "Tam Hợp Phái quyển 1". Bản quét xấu. Phụ lục bốn mươi Hóa diệu (trang tệp 730–852) đã chép tay thành bảng; hai mục máy đọc hỏng để trống.
trung-chau-phai-tu-vi-dau-so-tham-tao-giang-nghia|Trung Châu phái: Thâm tạo giảng nghĩa (中州派紫微斗数深造讲义), chữ Hán|Vương Đình Chi|tep-5fb9d86f||
trung-chau-phai-tu-vi-dau-so-dao-tao-sau-giao-trinh-ha-convert|Trung Châu phái: Giáo trình đào tạo sâu, thiên hạ|Vương Đình Chi|||Bản máy dịch, lời gượng.
tu-vi-dau-so-toan-thu|Tử Vi Đẩu Số Toàn Thư, dịch và bình chú|Vũ Tài Lục|tu-vi-dau-so-toan-thu-112,tu-vi-dau-so-toan-thu-56|tu-vi-dau-so-toan-thu-vu-tai-luc|
tuvidausotoanthu-ban-full-dich|Tử Vi Đẩu Số Toàn Thư, trọn bộ 4 quyển|La Hồng Tiên, Quách Ngọc Bội lược dịch|||Một bản dịch Toàn Thư khác, dùng đối chiếu được.
tu-vi-dau-so-toan-thu-1-1|Tử Vi Đẩu Số Toàn Thư, chữ Hán kèm phiên âm (6 tệp rời)|La Hồng Tiên|tu-vi-dau-so-toan-thu-1-2,tu-vi-dau-so-toan-thu-2-1,tu-vi-dau-so-toan-thu-2-2,tu-vi-dau-so-toan-thu-2-3,tu-vi-dau-so-toan-thu-3||Sáu tệp là sáu phần của một bản, không phải sáu bản chép.
dao-tang-tu-vi-dau-so-1|Đạo Tạng Tử Vi Đẩu Số, chữ Hán kèm phiên âm (3 quyển)||dao-tang-tu-vi-dau-so-2,dao-tang-tu-vi-dau-so-3||Ba tệp là ba quyển của một bộ.
tu-vi-ham-so|Tử Vi Hàm Số|Nguyễn Phát Lộc||tu-vi-ham-so|Các mục "Ở hạn" đã chép tay thành bảng cho phần vận hạn.
tu-vi-tong-hop|Tử Vi Tổng Hợp|Nguyễn Phát Lộc|||
luan-giai-cac-chinh-tinh|Luận giải các chính tinh||||Hơn nửa số chữ trùng với Tử Vi Hàm Số.
tu-vi-nghiem-ly-toan-thu-thien-luong|Tử Vi Nghiệm Lý Toàn Thư|Thiên Lương|tu-vi-nghiem-ly-toan-thu-thien-luong-114,tu-vi-nghiem-ly-tinh-dien|tu-vi-nghiem-ly-toan-thu-thien-luong|
tu-vi-nghiem-li-toan-thu|Tử Vi Nghiệm Lý Toàn Thư, bản Đại Nam|Thiên Lương|||Hơn nửa số chữ trùng với bản trên.
tu-vi-nghiem-ly-cuthienluong|Tử Vi Nghiệm Lý|Thiên Lương|||Trùng một nửa với bản quét «Tử vi nghiệm lí».
tu-vi-nghiem-li|Tử Vi Nghiệm Lý, bản quét|Thiên Lương|||Bản quét xấu.
tu-vi-dau-so-tan-bien-phan-1|Tử Vi Đẩu Số Tân Biên, phần 1|Vân Đằng Thái Thứ Lang||| Bảng độ sáng của sao đang dùng lấy từ bộ này.
tu-vi-dau-so-tan-bienphan2|Tử Vi Đẩu Số Tân Biên, phần 2|Vân Đằng Thái Thứ Lang|tu-vi-dau-so-tan-bienphan2-gg|tu-vi-dau-so-tan-bien|Luận đoán 12 cung.
tu-vi-tinh-dien-vu-tai-luc|Tử Vi Tinh Điển|Vũ Tài Lục|||
tu-vi-dau-so-tuong-te|Tử Vi Đẩu Số Tường Tế|||tuvifull-tu-vi-dau-so-tuong-te|Bản máy dịch, lời gượng.
dau-so-tinh-thanh-phan-1-tap-1|Tử Vi Đẩu Số Tinh Thành, tập 1 (song ngữ)|Chiến Nguyễn và nhóm dịch|||
tvdstt2|Tử Vi Đẩu Số Tinh Thành, tập 2 (song ngữ)|Chiến Nguyễn và nhóm dịch|||
10-v-f8688333|Tử Vi Đẩu Số Tinh Thành, bản chữ Hán (紫微斗数精成)|Đại Đức Sơn Nhân|||
tu-vi-dau-so-tinh-hoa-tap-thanh|Tử Vi Đẩu Số Tinh Hoa Tập Thành||||Một bản máy dịch khác của bộ Tinh Thành.
tu-vi-dai-toan|Tử Vi Đại Toàn, luận 12 cung (trích, song ngữ)|Kiba|||
tu-vi-dau-so-bo-menh-thu|Tử Vi Đẩu Số Bổ Mệnh Thư|Phan Tử Ngư|||
tu-vi-dau-so-menh-van-phan-tich-tu-tang-sinh-4-2-2019-30-tet-ky-hoi-thien-hoa-dong-nhan-done|Tử Vi Đẩu Số Mệnh Vận Phân Tích|Từ Tằng Sinh|||
tu-van-tien-sinh-luan-tinh-tinh-dieu-1|Tử Vân tiên sinh luận tinh diệu, phần 1|Tử Vân|||
kham-thien-tu-hoa-so-cap-chien-nguyen|Khâm Thiên Tứ Hóa, sơ cấp|Chiến Nguyễn|||Để tra: sách dạy lối cung này hóa sang cung kia (phi hóa) của phái Khâm Thiên, máy chưa tính phép ấy nên chưa đưa vào bài.
tu-hoa-thuc-chien-so-cap-chien-nguyen|Tứ Hóa thực chiến, sơ cấp|Chiến Nguyễn|tu-hoa-thuc-chien-so-cap-chien-nguyen-gg||Để tra: sách dạy lối cung này hóa sang cung kia (phi hóa) của phái Khâm Thiên, máy chưa tính phép ấy nên chưa đưa vào bài.
tu-vi-dau-so-quyen-thuong-menh-ly|Tử Vi Đẩu Số, quyển thượng: Mệnh lý||||
tu-vi-hoan-toan-khoa-hoc-tap-1|Tử Vi hoàn toàn khoa học, tập 1|Đằng Sơn|||
tu-vi-hoan-toan-khoa-hoc-tap-2|Tử Vi hoàn toàn khoa học, tập 2|Đằng Sơn|||
tu-vi-ao-bi|Tử Vi Áo Bí Biện Chứng Học|Hà Lạc Dã Phu Việt Viêm Tử|||
tu-vi-chan-thuyen|Tử Vi Chân Thuyên|Kiều Nguyên Tòng|||
tu-vi-giang-minh|Tử Vi Giảng Minh|Thiên Phúc Vũ Tiến Phúc|||
tu-vi-thuc-hanh|Tử Vi Thực Hành|Dịch Lý Huyền Cơ|||
tu-vi-dau-so-phu-giai|Tử Vi Đẩu Số Phú Giải|Thái Vân Thình|||
tu-vi-dau-so-va-than-so-hoc|Tự điển Tử Vi Đẩu Số và Thần Số Học|Lê Quang Tiềm|||
tu-vi-tru-me-tin|Sách Tử Vi|Trừ Mê Tín (bút danh)|||
tu-vi-tuong-phap|Tử Vi Tướng Pháp trọn đời|Bửu Sơn|||
tu-vi-lap-thanh-phu-doan|Tử Vi Lập Thành và Phú Đoán|Nguyễn Phúc Ấm|||
tu-vi-kim-chi-nan-phan-i|Tử Vi Chỉ Nam, phần 1|Song An Đỗ Văn Lưu|||
tu-vi-kim-chi-nan-phan-ii|Tử Vi Chỉ Nam, phần 2|Song An Đỗ Văn Lưu|||
tu-vi-kim-chi-nam-phan-iii|Tử Vi Chỉ Nam, phần 3|Song An Đỗ Văn Lưu|||
tu-vi-kim-chi-nan-phan-iv|Tử Vi Chỉ Nam, phần 4|Song An Đỗ Văn Lưu|||
chia-khoa-tu-vi|Chìa Khóa Tử Vi|Quản Xuân Thịnh|||
so-tu-vi-kinh-nghiem-thuong|Sổ Tử Vi Kinh Nghiệm, quyển thượng|Quản Xuân Thịnh, Trịnh Quang Đạt|so-tu-vi-nghiem-quyen-thuong||
so-tu-vi-kinh-nghiem-quyen-ha|Sổ Tử Vi Kinh Nghiệm, quyển hạ|Quản Xuân Thịnh, Trịnh Quang Đạt|so-tu-vi-nghiem-quyen-ha||
tu-vi-bo-tuc|Tử Vi Bổ Túc|Nguyễn Mạnh Bảo|tu-vi-bo-tuc-gg||
muon-luan-doan-dung-la-so-tu-vi|Muốn luận đoán đúng số Tử Vi|Huyền Vi|||
sach-tu-vi-vo-long|Sách Tử Vi vỡ lòng||||
lap-va-giai-tu-vi|Lập và giải Tử Vi||||
cach-xem-van-han-hang-nam-tu-vi-ly-so|Cách xem vận hạn hằng năm|Tử Vi Lý Số Việt Nam|cach-xem-han-hang-nam||Bản chép là một phần của cuốn này. Chương "khi vào các hạn" chép lại «Tử Vi Hàm Số» nên không tính là nguồn riêng.
tap-chi-khhb-truoc-1975|Tạp chí Khoa Học Huyền Bí trước 1975 (có phần Tử Vi)||||
|Kênh video Tử Vi Bôn Ba|Tử Vi Bôn Ba||tuvi-bon-ba-tiktok|98 bản chép lời video.
|Kênh video Huy Tuấn Tử Vi|Huy Tuấn||tu-vi-huy-tuan-tiktok|72 bản chép lời video.
|Kênh video Nguyệt Đồ Số Mệnh|Nguyệt Đồ||nguyet-do-so-menh-tiktok|Vào bài bằng bảng điều kiện đọc tay.
|Thiên Kỷ, phần Tử Vi (nguyên văn chữ Hán trên mạng)|Nghê Hải Hạ||tu_vi_tianji|
"""


def lap(thu_muc: Path) -> dict:
    so = {b["thu_muc"]: b for b in json.loads((thu_muc / "muc_luc.json").read_text(encoding="utf-8"))}
    ra, thieu = [], []
    for dong in BANG.strip().splitlines():
        chinh, ten, tac_gia, chep, bo, ghi = (x.strip() for x in dong.split("|"))
        # tên thư mục trong bảng có thể dài hơn mức cắt của sổ: chỉ nhận khi trùng hẳn
        thieu += [x for x in [chinh, *filter(None, chep.split(","))] if x and x not in so]
        b = so.get(chinh) or {}
        rieng = "không phải" in ghi or "của một bộ" in ghi      # nhiều tệp là nhiều PHẦN: cộng số trang
        cac = [chinh, *filter(None, chep.split(","))] if chinh else []
        ra.append({"ma": chinh or bo, "ten": ten, "tac_gia": tac_gia, "trang": sum((so.get(x) or {}).get("trang") or 0 for x in (cac if rieng else cac[:1])) or None,
                   "cach_doc": {"lop_chu": "chữ có sẵn trong tệp"}.get(b.get("nguon"), "máy đọc ảnh quét") if b else None,
                   "uoc_tu_dung": b.get("uoc_tu_dung"), "trang_hong": b.get("trang_hong"), "phan_cua_bo": cac[1:] if rieng else [],
                   "ban_chep": [] if rieng else cac[1:], "bo_y": [x for x in bo.split(",") if x], "ghi_chu": ghi})
    if thieu:
        raise SystemExit(f"không có trong sổ đọc sách: {thieu}")
    return {"_ghi_chu": "Lập bằng scripts/lap_danh_muc_tu_vi.py ngày 2026-12-23. Tên và tác giả theo trang đầu của cuốn; số ý đếm sống ở engine/tu_vi/danh_muc.py.", "sach": ra}


if __name__ == "__main__":
    d = lap(Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / "data" / "yi_publishing" / "doc_gg")
    RA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(d['sach'])} bộ, {sum(len(s['ban_chep']) for s in d['sach'])} bản chép")
