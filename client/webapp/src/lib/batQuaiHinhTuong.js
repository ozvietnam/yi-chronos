/**
 * Cặp Hình Tượng Kép cho 8 quẻ đơn Tiên Thiên Bát Quái (`decisions/0052` + `decisions/0054`).
 *
 * Thuần tất định, 0-LLM, không dùng ẩn dụ phong kiến hay ngôn từ đoán vận/dọa nạt.
 * Hỗ trợ tra cứu theo tên Việt (`Càn`..`Khôn`, chuẩn hóa NFC) hoặc số Tiên Thiên (`1..8`).
 */
export const BAT_QUAI_HINH_TUONG = Object.freeze({
  Càn: Object.freeze({
    so: 1,
    ten: "Càn",
    nhan: "Trời — chủ động và định khung",
    thien_nhien: "Bầu trời quang rộng không vướng mây mù.",
    doi_song_2027: "Khung nguyên tắc gốc vận hành nhất quán cho toàn bộ hệ thống.",
    cam_lai: "Dẫn dắt bằng tiêu chuẩn rõ ràng thay vì gồng kiểm soát từng chi tiết.",
  }),
  Đoài: Object.freeze({
    so: 2,
    ten: "Đoài",
    nhan: "Đầm — trao đổi và tháo gỡ mềm",
    thien_nhien: "Mặt đầm phẳng phản chiếu rõ trời mây và làm dịu bờ đất khô.",
    doi_song_2027: "Phòng họp mở nơi hai bên nói thẳng điều cần và tìm điểm gặp chung.",
    cam_lai: "Giữ giọng nhẹ nhưng nói rõ ranh giới để khỏi hiểu lầm ngầm.",
  }),
  Ly: Object.freeze({
    so: 3,
    ten: "Ly",
    nhan: "Lửa — soi sáng và làm rõ",
    thien_nhien: "Ánh sáng trưa làm rõ từng đường nét trên mặt đất.",
    doi_song_2027: "Bảng dữ liệu hiển thị trực quan giúp thấy ngay điểm sáng và điểm nghẽn.",
    cam_lai: "Gắn nhiệt huyết vào một vật bám cụ thể kẻo bốc nhanh rồi mỏi sớm.",
  }),
  Chấn: Object.freeze({
    so: 4,
    ten: "Chấn",
    nhan: "Sấm — khởi động và bứt nhịp",
    thien_nhien: "Tiếng sấm đầu mùa đánh thức mặt đất sau kỳ ngủ đông.",
    doi_song_2027: "Nút phát hành đầu tiên kéo cả nhóm chuyển từ bàn giấy sang chạy thật.",
    cam_lai: "Bứt tốc đúng nhịp đầu rồi kiểm lại nền an toàn ngay sau bước mở màn.",
  }),
  Tốn: Object.freeze({
    so: 5,
    ten: "Tốn",
    nhan: "Gió — thấm đều và linh hoạt",
    thien_nhien: "Làn gió nhẹ luồn qua từng kẽ lá mà không làm gãy cành.",
    doi_song_2027: "Bản cập nhật nhỏ đi đều từng tuần để thói quen mới ngấm tự nhiên.",
    cam_lai: "Chọn rõ một hướng gió chính thay vì xoay theo mọi ý kiến thoáng qua.",
  }),
  Khảm: Object.freeze({
    so: 6,
    ten: "Khảm",
    nhan: "Nước — đi sâu qua khe hẹp",
    thien_nhien: "Dòng nước chảy xuyên hẻm đá, gặp chỗ trũng thì dừng đầy rồi đi tiếp.",
    doi_song_2027: "Quy trình xử lý sự cố giữ bình tĩnh, lần từng nút thắt tới gốc lỗi.",
    cam_lai: "Giữ nhịp thở đều và chia bài toán sâu thành từng khúc nhỏ an toàn.",
  }),
  Cấn: Object.freeze({
    so: 7,
    ten: "Cấn",
    nhan: "Núi — dừng đúng lúc và giữ trụ",
    thien_nhien: "Sườn núi đứng yên làm nơi chắn gió cho cả thung lũng.",
    doi_song_2027: "Nút tạm dừng có chủ đích để rà lại hồ sơ trước khi sang chặng mới.",
    cam_lai: "Dừng để nhìn rõ hơn, tránh biến sự thận trọng thành trì hoãn kéo dài.",
  }),
  Khôn: Object.freeze({
    so: 8,
    ten: "Khôn",
    nhan: "Đất — đón nhận và nuôi bền",
    thien_nhien: "Mảnh đất màu mở rộng đón hạt giống và giữ ẩm qua mùa nắng.",
    doi_song_2027: "Hạ tầng nền vững chắc nâng đỡ nhiều nhóm cùng chạy mà không xô lệch.",
    cam_lai: "Đỡ đúng phần cần thiết và giữ ranh giới để không tự làm cạn sức mình.",
  }),
});

const SO_TO_TEN = Object.freeze({
  1: "Càn",
  2: "Đoài",
  3: "Ly",
  4: "Chấn",
  5: "Tốn",
  6: "Khảm",
  7: "Cấn",
  8: "Khôn",
});

export function layHinhTuongQuai(token) {
  if (typeof token === "number" && Number.isInteger(token)) {
    const ten = Object.hasOwn(SO_TO_TEN, token) ? SO_TO_TEN[token] : null;
    return ten ? BAT_QUAI_HINH_TUONG[ten] : null;
  }
  const raw = String(token ?? "").normalize("NFC").trim();
  if (!raw) return null;
  if (Object.hasOwn(BAT_QUAI_HINH_TUONG, raw)) return BAT_QUAI_HINH_TUONG[raw];
  const n = Number(raw);
  if (Number.isInteger(n) && Object.hasOwn(SO_TO_TEN, n)) {
    return BAT_QUAI_HINH_TUONG[SO_TO_TEN[n]];
  }
  return null;
}
