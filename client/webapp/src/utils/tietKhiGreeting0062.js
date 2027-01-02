/**
 * tietKhiGreeting0062.js — Thiệp Hỏi Thăm 24 Tiết Khí 0-LLM (decisions/0062).
 * Ghép tất định từ: 24 Tiết khí (dot7_24_tiet_khi_khi_sac.json) × Ngũ hành khuyết × Vị thế nghề
 * × Bình pin Thần khí Tầng 8 (0 ảnh gửi máy chủ). Phản hồi < 1ms, 0 gọi LLM, 0 lưu ảnh.
 */

export const TIET_KHI_24 = Object.freeze([
  { index: 1, term_vi: "Lập Xuân", season: "Xuân", dominant_element: "Mộc", solar_longitude_deg: 315, habit: "Ngủ sớm hơn mùa đông, vươn vai mở ngực buổi sáng đón khí mới." },
  { index: 2, term_vi: "Vũ Thủy", season: "Xuân", dominant_element: "Mộc", solar_longitude_deg: 330, habit: "Giữ ấm bụng và chân khi thời tiết nồm ẩm, hạn chế thức khuya." },
  { index: 3, term_vi: "Kinh Trập", season: "Xuân", dominant_element: "Mộc", solar_longitude_deg: 345, habit: "Tăng vận động nhẹ ngoài trời sáng sớm để giảm uể oải giao mùa." },
  { index: 4, term_vi: "Xuân Phân", season: "Xuân", dominant_element: "Mộc", solar_longitude_deg: 0, habit: "Giữ nhịp ngủ–thức đều hai buổi sáng tối, ăn uống thanh đạm." },
  { index: 5, term_vi: "Thanh Minh", season: "Xuân", dominant_element: "Mộc", solar_longitude_deg: 15, habit: "Thư giãn mắt và vai gáy, ưu tiên dạo bộ và thở chậm." },
  { index: 6, term_vi: "Cốc Vũ", season: "Xuân (Tứ quý)", dominant_element: "Thổ", solar_longitude_deg: 30, habit: "Giữ khô ráo nơi ở, ăn chín uống ấm hỗ trợ tiêu hóa cuối xuân." },
  { index: 7, term_vi: "Lập Hạ", season: "Hạ", dominant_element: "Hỏa", solar_longitude_deg: 45, habit: "Chợp mắt trưa ngắn 15–20 phút để giữ ánh mắt tỉnh táo." },
  { index: 8, term_vi: "Tiểu Mãn", season: "Hạ", dominant_element: "Hỏa", solar_longitude_deg: 60, habit: "Bổ sung nước đều trong ngày, tránh để mặt mất nước do nắng gắt." },
  { index: 9, term_vi: "Mang Chủng", season: "Hạ", dominant_element: "Hỏa", solar_longitude_deg: 75, habit: "Giảm đồ cay nóng buổi tối, giữ nhịp nói điềm tĩnh khi oi bức." },
  { index: 10, term_vi: "Hạ Chí", season: "Hạ", dominant_element: "Hỏa", solar_longitude_deg: 90, habit: "Nghỉ mát giờ trưa cao điểm, ưu tiên giấc ngủ sâu trước nửa đêm." },
  { index: 11, term_vi: "Tiểu Thử", season: "Hạ", dominant_element: "Hỏa", solar_longitude_deg: 105, habit: "Tránh ngồi điều hòa lạnh thẳng vào mặt/cổ gây căng cơ." },
  { index: 12, term_vi: "Đại Thử", season: "Hạ (Tứ quý)", dominant_element: "Thổ", solar_longitude_deg: 120, habit: "Ăn nhẹ buổi tối, bù điện giải tự nhiên và giữ nhịp thở êm." },
  { index: 13, term_vi: "Lập Thu", season: "Thu", dominant_element: "Kim", solar_longitude_deg: 135, habit: "Tập thở sâu bằng bụng để làm dịu cảm giác khô hanh đầu thu." },
  { index: 14, term_vi: "Xử Thử", season: "Thu", dominant_element: "Kim", solar_longitude_deg: 150, habit: "Tăng dần giấc ngủ đêm thêm 20–30 phút khi ngày ngắn lại." },
  { index: 15, term_vi: "Bạch Lộ", season: "Thu", dominant_element: "Kim", solar_longitude_deg: 165, habit: "Giữ ấm vùng cổ và mũi sáng sớm, uống nước ấm." },
  { index: 16, term_vi: "Thu Phân", season: "Thu", dominant_element: "Kim", solar_longitude_deg: 180, habit: "Rà soát thói quen sinh hoạt, giảm tiếp xúc màn hình khuya." },
  { index: 17, term_vi: "Hàn Lộ", season: "Thu", dominant_element: "Kim", solar_longitude_deg: 195, habit: "Dưỡng ẩm tự nhiên, giữ tinh thần lắng lại thay vì vội vàng." },
  { index: 18, term_vi: "Sương Giáng", season: "Thu (Tứ quý)", dominant_element: "Thổ", solar_longitude_deg: 210, habit: "Giữ ấm lưng và bàn chân khi đêm xuống lạnh." },
  { index: 19, term_vi: "Lập Đông", season: "Đông", dominant_element: "Thủy", solar_longitude_deg: 225, habit: "Ngủ sớm dậy muộn hơn một chút theo ánh sáng mặt trời mùa đông." },
  { index: 20, term_vi: "Tiểu Tuyết", season: "Đông", dominant_element: "Thủy", solar_longitude_deg: 240, habit: "Tắm nắng nhẹ buổi sáng giúp duy trì sắc diện tươi tỉnh." },
  { index: 21, term_vi: "Đại Tuyết", season: "Đông", dominant_element: "Thủy", solar_longitude_deg: 255, habit: "Tránh làm việc quá sức buổi tối, ưu tiên giữ ấm và hồi phục." },
  { index: 22, term_vi: "Đông Chí", season: "Đông", dominant_element: "Thủy", solar_longitude_deg: 270, habit: "Lắng tâm tĩnh tại, đặt nền nếp nghỉ ngơi vững cho chu kỳ mới." },
  { index: 23, term_vi: "Tiểu Hàn", season: "Đông", dominant_element: "Thủy", solar_longitude_deg: 285, habit: "Duy trì ăn ấm, vận động nhẹ tại chỗ giúp lưu thông khí huyết." },
  { index: 24, term_vi: "Đại Hàn", season: "Đông (Tứ quý)", dominant_element: "Thổ", solar_longitude_deg: 300, habit: "Dọn gọn nhịp sống cuối năm, tích lũy giấc ngủ đón Tết tươi sáng." },
]);

export const ELEMENTS = Object.freeze(["Mộc", "Hỏa", "Thổ", "Kim", "Thủy"]);

export const CAREER_ROLES = Object.freeze([
  { id: "chu_dn", label: "Chủ DN / Tự KD", care: "Trước khi ký hay mở rộng, giữ 1 khoảng nghỉ 10 phút và kiểm lại giấc ngủ đêm qua." },
  { id: "quan_ly", label: "Quản lý", care: "Giảm tốc độ nói 1 nhịp trong buổi họp dài để giữ thần thái vững cho cả đội." },
  { id: "chuyen_gia", label: "Chuyên gia / Kỹ thuật", care: "Đứng dậy thả lỏng vai gáy và nhìn xa 20 giây sau mỗi phiên tập trung sâu." },
  { id: "nhan_vien", label: "Nhân viên VP", care: "Ưu tiên xử lý 1 việc quan trọng nhất buổi sáng khi mắt còn sáng và hơi thở đều." },
  { id: "sinh_vien", label: "Sinh viên / Chuyển nghề", care: "Học theo chặng 45 phút và ngủ đúng giờ thay vì thức khuya nhồi thêm." },
  { id: "tu_do", label: "Tự do / Nội trợ", care: "Giữ cố định giờ dậy và bữa sáng ấm để không bị trượt nhịp giữa ngày." },
]);

export const GREETING_0062_SOURCES = Object.freeze([
  {
    id: "nhan-tuong-ma-y-toan-bien-thai-thanh",
    title: "Ma Y Thần Tướng & Toàn Biên (24 Tiết khí)",
    url: "/api/library/restored-books/nhan-tuong-ma-y-toan-bien-thai-thanh/export-pdf",
  },
  {
    id: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
    title: "Băng Giám (ch.7 Khí Sắc)",
    url: "/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf",
  },
  {
    id: "nhan-tuong-linh-khu-ngu-sac-pd",
    title: "Linh Khu (Ngũ Sắc)",
    url: "/api/library/restored-books/nhan-tuong-linh-khu-ngu-sac-pd/export-pdf",
  },
]);

const GENERATES = Object.freeze({ Mộc: "Hỏa", Hỏa: "Thổ", Thổ: "Kim", Kim: "Thủy", Thủy: "Mộc" });
const CONTROLS = Object.freeze({ Mộc: "Thổ", Thổ: "Thủy", Thủy: "Hỏa", Hỏa: "Kim", Kim: "Mộc" });
const ROLE_MAP = new Map(CAREER_ROLES.map((r) => [r.id, r]));
const TERM_BY_NAME = new Map(TIET_KHI_24.map((t) => [t.term_vi.toLowerCase(), t]));

// Ước lượng gần đúng chỉ số tiết khí từ ngày dương lịch khi chưa có phản hồi giờ giao tiết chính xác từ máy chủ.
export function resolveTermFromDate(dateInput = new Date()) {
  const dt = dateInput instanceof Date ? dateInput : new Date(dateInput);
  if (Number.isNaN(dt.getTime())) return TIET_KHI_24[21]; // Đông Chí fallback
  const m = dt.getMonth() + 1;
  const d = dt.getDate();
  const md = m * 100 + d;
  const starts = [
    [105, 23], [120, 24], [204, 1], [219, 2], [305, 3], [320, 4],
    [405, 5], [420, 6], [505, 7], [521, 8], [605, 9], [621, 10],
    [707, 11], [722, 12], [807, 13], [823, 14], [907, 15], [923, 16],
    [1008, 17], [1023, 18], [1107, 19], [1122, 20], [1207, 21], [1221, 22],
  ];
  let idx = 22;
  for (const [cut, termIdx] of starts) {
    if (md >= cut) idx = termIdx;
  }
  return TIET_KHI_24.find((t) => t.index === idx) || TIET_KHI_24[21];
}

function buildElementNote(termEl, missingEl) {
  if (!ELEMENTS.includes(missingEl)) {
    return `Tiết này vượng hành ${termEl}: giữ nhịp sinh hoạt thuận mùa để sắc mặt và tinh thần dễ cân bằng.`;
  }
  if (missingEl === termEl) {
    return `Khí mùa đang vượng đúng hành ${missingEl} bạn cần bồi: tranh thủ ra sáng nhẹ buổi sớm và giữ đều giấc ngủ.`;
  }
  if (GENERATES[termEl] === missingEl) {
    return `Mùa ${termEl} đang nuôi dưỡng hành ${missingEl} còn khuyết: thêm 1 thói quen nhỏ đúng giờ sẽ thấy sức bền hồi nhanh.`;
  }
  if (CONTROLS[termEl] === missingEl) {
    return `Mùa ${termEl} dễ lấn phần ${missingEl} còn mỏng: ưu tiên ăn ấm, ngủ đủ và bớt ép tiến độ những ngày giao tiết.`;
  }
  return `Mùa hành ${termEl} đi cùng phần ${missingEl} còn khuyết: giữ hơi thở chậm, ăn uống điều độ để chuyển nhịp êm ái.`;
}

function buildBatteryBlock(batteryStatus, batteryPct, mirrorPresent) {
  const pct = typeof batteryPct === "number" && Number.isFinite(batteryPct) ? Math.max(0, Math.min(100, Math.round(batteryPct))) : null;
  const suffix = mirrorPresent ? " (đã ghép Tự Soi tại máy)" : "";
  if (batteryStatus === "hao_pin_lech_nhip") {
    return {
      tone: "vermilion",
      badge: pct !== null ? `Pin thần khí ${pct}% · Đang hao${suffix}` : `Pin thần khí đang hao${suffix}`,
      advice: "Nhịp giao tiết gặp lúc sức bền đang mỏng: tạm hoãn quyết định lớn 3–7 ngày để hồi ngủ trước.",
    };
  }
  if (batteryStatus === "can_hoi_suc") {
    return {
      tone: "vermilion",
      badge: pct !== null ? `Pin thần khí ${pct}% · Cần nghỉ${suffix}` : `Cần hồi sức${suffix}`,
      advice: "Tối nay đi ngủ sớm hơn 45 phút và giảm bớt 1 đầu việc phụ để lấy lại độ sáng cho ánh mắt.",
    };
  }
  if (batteryStatus === "nap_day") {
    return {
      tone: "jade",
      badge: pct !== null ? `Pin thần khí ${pct}% · Đang đầy${suffix}` : `Thần khí ổn định${suffix}`,
      advice: "Sức bền hôm nay đang thuận — hợp dồn lực cho đúng 1 việc cốt lõi trong buổi sáng.",
    };
  }
  if (batteryStatus === "can_nhac") {
    return {
      tone: "gold",
      badge: pct !== null ? `Pin thần khí ${pct}% · Mức vừa${suffix}` : `Nhịp vừa sức${suffix}`,
      advice: "Đi nhịp chắc, nghỉ ngắn giữa buổi và tránh thức khuya sau giao tiết.",
    };
  }
  return {
    tone: "neutral",
    badge: mirrorPresent ? "Đã có Tự Soi tại máy" : "Chưa đo pin thần khí hôm nay",
    advice: "Chạm nhanh 30 giây soi nhịp ngủ & sắc diện tại máy để thiệp hỏi thăm sát với hôm nay hơn.",
  };
}

export function buildTietKhiGreetingCard({
  date = new Date(),
  termVi = "",
  missingElement = "",
  careerRole = "",
  batteryStatus = "chua_ghi",
  batteryPct = null,
  mirrorPresent = false,
} = {}) {
  const cleanTerm = typeof termVi === "string" ? termVi.trim().toLowerCase() : "";
  const term = TERM_BY_NAME.get(cleanTerm) || resolveTermFromDate(date);
  const role = ROLE_MAP.get(careerRole) || null;
  const battery = buildBatteryBlock(batteryStatus, batteryPct, Boolean(mirrorPresent));

  return {
    term,
    greeting_vi: `Chào tiết ${term.term_vi} · ${term.season} (hành ${term.dominant_element})`,
    element_note_vi: buildElementNote(term.dominant_element, missingElement),
    career_care_vi: role ? role.care : "Giữ nhịp làm việc vừa sức và kết thúc câu nói chậm, rõ chữ.",
    habit_vi: term.habit,
    battery_badge_vi: battery.badge,
    battery_advice_vi: battery.advice,
    tone: battery.tone,
    tier3_sources: GREETING_0062_SOURCES,
  };
}
