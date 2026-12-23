# ADR-0031: Trang đầu cho người mới, và đếm khách đi tới bước nào

- Ngày: 2026-12-23
- Trạng thái: CEO duyệt ("Duyệt kết hoạch em đề xuất. Triển khai luôn, tự hành , không hỏi.")

## Bối cảnh
Đo ngày 23/12: 21 tài khoản, 90 ngày qua chỉ 2 tài khoản đăng nhập. Đóng vai người mới đi trên trang thật thì gặp:

- Trang mở ra là bảng vũ trụ nhiều số, không thấy chỗ nhập ngày sinh.
- Khách bấm phần lớn mục đều nhận chữ báo lỗi thô (`HTTP 401`, `Not authenticated`).
- Trên điện thoại, khung nhập hồ sơ tràn ngang, thanh mục không bám đầu trang.
- "Báo cáo 30 trang" miễn phí có ba trên mười mục luôn rỗng, lại in cả mã JSON và một câu không có nguồn ghi tên Thiệu Khang Tiết.
- Không có số nào cho biết khách dừng ở đâu.

## Quyết định
1. **Trang đầu là ô nhập ngày sinh.** Khách xem được lá số và đọc từng cung mà chưa cần tài khoản. Mục cần tài khoản thì hiện lời mời
   kèm lối quay lại, không hiện lỗi.
2. **Đếm chín bước bằng một bảng nhỏ của mình** (`engine/buoc_di.py`, `POST /api/buoc`), chủ trang xem ở Admin, mục "Khách dừng ở đâu".
   Mỗi lần ghé tính một lần cho mỗi bước. Giữ 180 ngày.
3. **Không ghi** ngày sinh, tên, tài khoản, địa chỉ mạng, tên trình duyệt. Mã phiên do trình duyệt tự đặt, mất khi đóng thẻ.
4. **Báo cáo Bát Tự dựng lại** trên hai phép tính chính (`cast_bat_tu`, `cast_ha_lac`). Bỏ mọi câu không có nguồn. Lỗi thì báo lỗi, không nuốt.
5. **Đại vận Hà Lạc khởi từ hào nguyên đường**, theo hai sách ở bảng dưới. Trước đó máy khởi từ hào 1.

## Các cách đếm đã xem
| Cách | Vì sao không chọn |
|---|---|
| Umami | cần thêm kho Postgres hoặc MySQL và một container Node |
| Plausible bản tự chạy | cần Postgres và ClickHouse, nặng hơn cả trang này |
| GoatCounter | một tệp chạy, dùng SQLite, gọn; nhưng thêm một dịch vụ và một tên miền con để trông |
| **Bảng của mình** (chọn) | chừng trăm dòng, đếm đúng chín bước cần hỏi, dữ liệu ở lại máy chủ của mình |

Khi lượng khách vượt vài nghìn lượt một ngày thì xem lại GoatCounter.

## Luật đại vận Hà Lạc
| Sách | Trang tệp | Lời |
|---|---|---|
| Xuân Cang, «Bát Tự Hà Lạc và Quỹ Đạo Đời Người» | 39 | "Hào Nguyên Đường Tiên Thiên là đại vận đầu tiên của Tiền vận và của cả cuộc đời" |
| Hoàng Tuấn, «Kinh Dịch và Hệ Nhị Phân» | 531, 583–584 | nêu cùng luật, có ví dụ trọn mười hai chặng (test chép lại nguyên ví dụ ấy) |

Mã cũ ghi nguồn Học Năng (1974) nhưng thư viện chưa có cuốn ấy để đối chiếu. Thử 400 ngày sinh: 310 lá có nguyên đường không ở hào 1, tức
tuổi của các chặng từng hiện sai. Sai ở màn Bát Tự và ở bảng "chặng đang đi" đưa cho sage Hà Lạc.

## Hệ quả
- Bảng đếm chỉ nói khách dừng ở đâu, không nói vì sao. Ô góp ý dưới lá số để hỏi phần "vì sao".
- Một người ghé hai lần là hai lượt. Đổi lại, trang không nhận diện ai.
- Nợ: mục riêng cho nữ mệnh (`engine/bat_tu/nu_menh.py`) chưa bao giờ chạy trong bài Bát Tự vì mã so chữ `nu` còn hồ sơ ghi `nữ`. Chưa bật:
  lời hiện tại nói thẳng "khó có con", "dâm tà", phải soát lại theo sách trước.
