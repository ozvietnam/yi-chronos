/**
 * Cặp Hình Tượng Kép cho 5 hành Đông Y / Ngũ Hành (`decisions/0052` + `decisions/0054`).
 *
 * Thuần tất định, 0-LLM, không ngôn từ y học khẳng định hay đoán bệnh.
 * Hỗ trợ chuẩn hóa NFC và cả hai cách đặt dấu (`Thủy`/`Thuỷ`, `Hỏa`/`Hoả`).
 */
export const NGU_HANH_HINH_TUONG = Object.freeze({
  Kim: Object.freeze({
    ten: "Kim",
    tang: "Phổi, hô hấp, da và đường biên cơ thể",
    thien_nhien: "Không khí mùa thu se lạnh giúp làn thở gọn và rõ.",
    doi_song_2027: "Lịch nghỉ ngắt quãng giữa các khung họp giúp đầu óc khỏi bí khí.",
    cam_lai: "Ưu tiên phòng thoáng, hít sâu chậm và giảm việc ồn dồn cuối ngày.",
  }),
  Mộc: Object.freeze({
    ten: "Mộc",
    tang: "Gan, mật, mắt và hệ gân cơ",
    thien_nhien: "Cành cây đầu xuân vươn đều khi có nắng nhẹ và gió vừa.",
    doi_song_2027: "Nhịp làm việc theo khung 90 phút rồi đứng dậy giãn vai giữ mắt khỏi mỏi.",
    cam_lai: "Cho bản thân khoảng xả nhịp khi căng thẳng, tránh dồn bực vào buổi tối.",
  }),
  Thủy: Object.freeze({
    ten: "Thủy",
    tang: "Thận, bàng quang và nền sức bền dài hạn",
    thien_nhien: "Mạch nước ngầm mát ổn định giữ độ ẩm cho cả vùng rễ sâu.",
    doi_song_2027: "Pin dự phòng của cơ thể hồi lại nhanh nhất qua giấc ngủ đủ trước nửa đêm.",
    cam_lai: "Giữ ấm chân lưng, uống nước đều và đừng vay sức liên tiếp nhiều ngày.",
  }),
  Hỏa: Object.freeze({
    ten: "Hỏa",
    tang: "Tim, tuần hoàn và nhịp hưng phấn tinh thần",
    thien_nhien: "Ngọn lửa bếp ấm vừa đủ sưởi phòng mà không làm khô không khí.",
    doi_song_2027: "Bảng thông báo tắt bớt sau giờ làm giúp nhịp tim và giấc ngủ hạ êm.",
    cam_lai: "Giữ nhiệt huyết theo nhịp đều thay vì bùng gắt rồi tụt sức đột ngột.",
  }),
  Thổ: Object.freeze({
    ten: "Thổ",
    tang: "Tỳ, vị và khả năng hấp thu, giữ nền ổn định",
    thien_nhien: "Thửa đất tơi ẩm giữ hạt đứng vững qua nắng gió đổi mùa.",
    doi_song_2027: "Bữa ăn đúng giờ không kẹp màn hình giúp bụng êm và đầu tỉnh suốt buổi chiều.",
    cam_lai: "Giữ lịch ăn ngủ đều tay thay vì bỏ bữa lúc bận rồi ăn bù muộn.",
  }),
});

const TONE_MAP = Object.freeze({
  kim: "Kim",
  mộc: "Mộc",
  thủy: "Thủy",
  thuỷ: "Thủy",
  thuy: "Thủy",
  hỏa: "Hỏa",
  hoả: "Hỏa",
  hoa: "Hỏa",
  thổ: "Thổ",
  tho: "Thổ",
  moc: "Mộc",
});

export function layHinhTuongHanh(token) {
  if (typeof token !== "string") return null;
  const raw = token.normalize("NFC").trim().toLowerCase();
  if (!raw) return null;
  const canonical = Object.hasOwn(TONE_MAP, raw) ? TONE_MAP[raw] : null;
  return canonical ? NGU_HANH_HINH_TUONG[canonical] : null;
}
