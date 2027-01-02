/**
 * nhanTuongTang8Battery.js — Bộ đánh giá Tầng 8 (decisions/0061):
 * Ghép 1 chạm nhịp ngủ / năng lượng hôm nay + tóm tắt Phòng Tự Soi (0 ảnh gửi máy chủ)
 * để cảnh báo sớm khi vận năm đang mở nhưng bình pin thần khí hiện tại đang hao.
 */

export const SLEEP_BANDS = Object.freeze([
  { id: "lt6", label: "Dưới 6 giờ", score: 20 },
  { id: "h6_7", label: "6–7 giờ", score: 56 },
  { id: "gte7", label: "Từ 7 giờ+", score: 88 },
]);

export const ENERGY_LEVELS = Object.freeze([
  { id: "low", label: "Đang mệt", score: 22 },
  { id: "mid", label: "Vừa sức", score: 58 },
  { id: "high", label: "Tỉnh táo", score: 90 },
]);

export const TANG8_SOURCES = Object.freeze([
  {
    id: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
    title: "Băng Giám (Thần Cốt & Khí Sắc)",
    url: "/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf",
  },
  {
    id: "nhan-tuong-linh-khu-ngu-sac-pd",
    title: "Hoàng Đế Nội Kinh · Linh Khu (Ngũ Sắc)",
    url: "/api/library/restored-books/nhan-tuong-linh-khu-ngu-sac-pd/export-pdf",
  },
  {
    id: "nhan-tuong-tuan-tu-tu-than-pd",
    title: "Tuân Tử · Tu Thân",
    url: "/api/library/restored-books/nhan-tuong-tuan-tu-tu-than-pd/export-pdf",
  },
]);

const SLEEP_MAP = new Map(SLEEP_BANDS.map((s) => [s.id, s]));
const ENERGY_MAP = new Map(ENERGY_LEVELS.map((e) => [e.id, e]));
const FORBIDDEN_RE = /data:image\/|data:audio\/|base64|embedding|landmark|faceprint|voiceprint|minutiae/i;
const FATIGUE_RE = /mệt|thiếu ngủ|thức khuya|hụt hơi|căng thẳng|uể oải|chậm nhịp|quá tải/i;
const STEADY_RE = /ổn định|tươi tỉnh|vững vàng|rõ chữ|điềm tĩnh|sáng rõ|cân bằng tốt/i;

function safeText(raw) {
  if (typeof raw !== "string") return "";
  if (FORBIDDEN_RE.test(raw)) return "";
  return raw.replace(/\s+/g, " ").trim().slice(0, 220);
}

function mirrorDeltaFromSummary(summary) {
  if (!summary || typeof summary !== "object" || Array.isArray(summary)) {
    return { present: false, delta: 0 };
  }
  const combined = `${safeText(summary.tier1_headline_vi)} ${safeText(summary.tier2_summary_vi)}`.trim();
  if (!combined) return { present: false, delta: 0 };
  if (FATIGUE_RE.test(combined)) return { present: true, delta: -10 };
  if (STEADY_RE.test(combined)) return { present: true, delta: 6 };
  return { present: true, delta: 0 };
}

function clampPct(n) {
  return Math.max(0, Math.min(100, Math.round(n)));
}

export function evaluateTang8BatteryMismatch({
  sleepBand = "",
  energyLevel = "",
  mirrorSummary = null,
  yearlyOpen = false,
  seasonLabel = "",
} = {}) {
  const sleep = SLEEP_MAP.get(sleepBand) || null;
  const energy = ENERGY_MAP.get(energyLevel) || null;
  const mirror = mirrorDeltaFromSummary(mirrorSummary);
  const seasonClean = safeText(seasonLabel);

  if (!sleep && !energy && !mirror.present) {
    return {
      hasInput: false,
      batteryPct: null,
      status: "chua_ghi",
      tone: "neutral",
      mirror_connected: false,
      headline_vi: "Chạm nhanh nhịp ngủ và năng lượng hôm nay",
      alert_vi: "Chỉ 2 chạm để ghép bình pin thần khí hiện tại với lá số gốc — giúp bạn biết nên bứt phá hay hồi sức trước khi quyết định lớn.",
      micro_habit_vi: "Tối nay ưu tiên rời màn hình sáng trước giờ ngủ 30 phút.",
      season_note_vi: seasonClean ? `Tham chiếu mùa ${seasonClean}: giữ nếp sinh hoạt thuận giờ.` : "",
      tier3_sources: TANG8_SOURCES,
    };
  }

  let base = 56;
  if (sleep && energy) {
    base = sleep.score * 0.5 + energy.score * 0.5;
  } else if (sleep) {
    base = sleep.score;
  } else if (energy) {
    base = energy.score;
  } else if (mirror.delta < 0) {
    base = 44;
  } else if (mirror.delta > 0) {
    base = 70;
  }

  const batteryPct = clampPct(base + (sleep || energy ? mirror.delta : 0));

  let status = "can_nhac";
  let tone = "gold";
  let headline_vi = "Bình pin thần khí ở mức vừa — đi nhịp chắc";
  let alert_vi = "Bạn vẫn làm tốt các việc chính, nhưng tránh ôm thêm việc phụ cùng lúc để giữ sự sáng suốt khi xử lý việc quan trọng.";
  let micro_habit_vi = "Nghỉ ngắn 5 phút giữa buổi, thả lỏng hai vai và uống một ly nước ấm.";

  if (batteryPct < 50 && yearlyOpen) {
    status = "hao_pin_lech_nhip";
    tone = "vermilion";
    headline_vi = "Vận năm đang mở nhưng bình pin thần khí đang hao";
    alert_vi = "Cơ hội bên ngoài đang tới nhưng sức bền và sự tỉnh táo hôm nay chưa đầy. Hãy hồi sức trước 3–7 ngày rồi mới chốt quyết định tiền bạc hay cam kết lớn.";
    micro_habit_vi = "Ngủ đủ ít nhất 7 giờ trong 3 đêm liên tiếp và dời bớt 1 đầu việc chưa gấp sang tuần sau.";
  } else if (batteryPct < 50) {
    status = "can_hoi_suc";
    tone = "vermilion";
    headline_vi = "Bình pin thần khí đang thấp — ưu tiên hồi sức";
    alert_vi = "Trạng thái mệt ngắn hạn dễ làm lệch cảm nhận. Chưa nên vội tự kết luận về bản thân hay đánh giá người khác lúc này.";
    micro_habit_vi = "Đi ngủ sớm hơn 45 phút tối nay và giữ nhịp thở chậm trước khi trao đổi việc khó.";
  } else if (batteryPct >= 72) {
    status = "nap_day";
    tone = "jade";
    headline_vi = yearlyOpen
      ? "Vận năm đang mở & thần khí đang sáng — hợp nhịp hành động"
      : "Bình pin thần khí đang đầy — giữ đều nếp sống";
    alert_vi = yearlyOpen
      ? "Nền năng lượng và nhịp ngủ đang thuận. Đây là lúc tốt để tập trung hoàn tất 1 mục tiêu quan trọng nhất của tháng."
      : "Sức bền và tinh thần hiện tại khá ổn định. Duy trì đúng giờ ngủ và lời nói rõ ràng sẽ giữ khí chất lâu bền.";
    micro_habit_vi = "Dành 60 phút tập trung sâu buổi sáng cho đúng 1 việc mang lại giá trị lớn nhất.";
  }

  return {
    hasInput: true,
    batteryPct,
    status,
    tone,
    mirror_connected: mirror.present,
    headline_vi,
    alert_vi,
    micro_habit_vi,
    season_note_vi: seasonClean ? `Theo nhịp mùa ${seasonClean}: bồi ngủ nghỉ trước, thúc việc lớn sau.` : "",
    tier3_sources: TANG8_SOURCES,
  };
}

export function toLayer8Payload({
  sleepBand = "",
  energyLevel = "",
  mirrorSummary = null,
  yearlyOpen = false,
} = {}) {
  const safeSleep = SLEEP_MAP.has(sleepBand) ? sleepBand : "";
  const safeEnergy = ENERGY_MAP.has(energyLevel) ? energyLevel : "";
  const evalResult = evaluateTang8BatteryMismatch({
    sleepBand: safeSleep,
    energyLevel: safeEnergy,
    mirrorSummary,
    yearlyOpen,
  });
  return {
    schema: "nt-layer8-v1",
    sleep_band: safeSleep,
    energy_level: safeEnergy,
    mirror_present: evalResult.mirror_connected,
    battery_status: evalResult.status,
    battery_pct: evalResult.batteryPct,
    updated_at: new Date().toISOString(),
  };
}
