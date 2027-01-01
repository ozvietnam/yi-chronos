/**
 * Cặp Hình Tượng Kép cho Bát Môn Kỳ Môn Độn Giáp (`decisions/0052` + `decisions/0054`).
 *
 * Thuần tất định, 0-LLM, không dùng ẩn dụ phong kiến hay ngôn từ đoán vận/dọa nạt:
 * mỗi cửa chỉ mô tả một nhịp hành động quen thuộc qua hai lăng kính Thiên nhiên + Đời sống 2027,
 * kèm một gợi ý cầm lái cụ thể để người đọc hiểu ngay trong 5 giây.
 */
export const BAT_MON_HINH_TUONG = Object.freeze({
  Khai: Object.freeze({
    ten: "Khai",
    nhan: "Cửa Mở — sẵn sàng bắt đầu",
    thien_nhien: "Khe núi mở ra đồng bằng đón gió thuận.",
    doi_song_2027: "Làn xanh tự động mở cho dự án đã kiểm xong điều kiện.",
    cam_lai: "Chốt rõ tiêu chuẩn và đầu mối phụ trách trước khi mở rộng.",
  }),
  Hưu: Object.freeze({
    ten: "Hưu",
    nhan: "Cửa Nghỉ — hồi sức và gắn kết",
    thien_nhien: "Bến nước phẳng sau khúc sông chảy xiết.",
    doi_song_2027: "Phòng sạc tĩnh giữa hai chặng việc dồn dập.",
    cam_lai: "Nghỉ thật, lắng nghe người đồng hành trước khi chốt bước mới.",
  }),
  Sinh: Object.freeze({
    ten: "Sinh",
    nhan: "Cửa Sinh — nuôi nền tăng trưởng",
    thien_nhien: "Mầm non xuyên qua lớp đất ẩm đầu mùa.",
    doi_song_2027: "Bản thử nghiệm nhỏ bắt đầu đón người dùng thật đầu tiên.",
    cam_lai: "Giữ nhịp phản hồi ngắn và bảo vệ nền nguồn lực dài hạn.",
  }),
  Thương: Object.freeze({
    ten: "Thương",
    nhan: "Cửa Va Chạm — thẳng thắn rà lại",
    thien_nhien: "Đá cuội lăn cọ vào nhau giữa ghềnh nước.",
    doi_song_2027: "Buổi phản biện thẳng giữa hai phương án chưa khớp số liệu.",
    cam_lai: "Giảm tốc một nhịp, đặt dữ kiện lên bàn thay vì đẩy cảm xúc.",
  }),
  Đỗ: Object.freeze({
    ten: "Đỗ",
    nhan: "Cửa Khép — giữ kín và củng cố",
    thien_nhien: "Hang đá kín gió giữ hơi ấm qua đêm sương.",
    doi_song_2027: "Chế độ bảo trì nội bộ, tạm dừng thêm tính năng để gia cố gốc.",
    cam_lai: "Khóa chặt thông tin nhạy cảm và vá điểm yếu trước khi mở cửa lại.",
  }),
  Cảnh: Object.freeze({
    ten: "Cảnh",
    nhan: "Cửa Sáng — soi rõ và trình bày",
    thien_nhien: "Ánh bình minh rọi rõ từng nếp mây trên đồi.",
    doi_song_2027: "Bảng thuyết trình rõ đèn, phô bày cả điểm mạnh lẫn chỗ còn hở.",
    cam_lai: "Kiểm chéo số liệu thật trước khi gửi ra công chúng.",
  }),
  Tử: Object.freeze({
    ten: "Tử",
    nhan: "Cửa Dừng — khép gọn việc cũ",
    thien_nhien: "Bãi bồi khô cuối mùa nước cạn, chờ kỳ triều mới.",
    doi_song_2027: "Hồ sơ dự án đến hạn đóng lại, ngưng rót thêm nguồn lực.",
    cam_lai: "Dừng gọn phần đã hết vòng đời để dành chỗ cho hướng mới.",
  }),
  Kinh: Object.freeze({
    ten: "Kinh",
    nhan: "Cửa Cảnh Báo — kiểm tra tín hiệu sớm",
    thien_nhien: "Tiếng sấm xa báo trời sắp đổi gió.",
    doi_song_2027: "Chuông cảnh báo sớm trên bảng theo dõi nhắc soát lại giả định.",
    cam_lai: "Rà ngay mắt xích yếu nhất và trao đổi thẳng thay vì hoảng vội.",
  }),
});

const MON_ZH_TO_VI = Object.freeze({
  開: "Khai",
  休: "Hưu",
  生: "Sinh",
  傷: "Thương",
  杜: "Đỗ",
  景: "Cảnh",
  死: "Tử",
  驚: "Kinh",
});

export function layHinhTuongMon(token) {
  const raw = String(token ?? "").normalize("NFC").trim();
  if (!raw) return null;
  const key = Object.hasOwn(BAT_MON_HINH_TUONG, raw)
    ? raw
    : (Object.hasOwn(MON_ZH_TO_VI, raw) ? MON_ZH_TO_VI[raw] : null);
  return key ? BAT_MON_HINH_TUONG[key] : null;
}
