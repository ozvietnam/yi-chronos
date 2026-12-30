/**
 * nhanTuongCalendar.js — Tạo tệp lịch nhắc nhở 7 ngày (.ics theo chuẩn RFC 5545)
 * hoàn toàn trên bộ nhớ trình duyệt để người đọc tự nhập vào lịch điện thoại.
 * Không gọi máy chủ, không lưu trữ và không chứa dữ liệu định danh cá nhân.
 */

const SLOT_SCHEDULE = {
  Sáng: { hour: 7, minute: 30, durationMin: 10 },
  "Trong ngày": { hour: 13, minute: 30, durationMin: 10 },
  Tối: { hour: 21, minute: 30, durationMin: 10 },
};

function pad2(n) {
  return String(n).padStart(2, "0");
}

function formatFloatingLocal(date) {
  return (
    `${date.getFullYear()}${pad2(date.getMonth() + 1)}${pad2(date.getDate())}` +
    `T${pad2(date.getHours())}${pad2(date.getMinutes())}00`
  );
}

function escapeIcsText(raw) {
  return String(raw || "")
    .replace(/\\/g, "\\\\")
    .replace(/\r\n|\r|\n/g, "\\n")
    // eslint-disable-next-line no-control-regex -- RFC 5545 §3.3.11 cấm ký tự điều khiển trong TEXT
    .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, "")
    .replace(/;/g, "\\;")
    .replace(/,/g, "\\,");
}

/**
 * Sinh nội dung .ics gồm tối đa 7 ngày × 3 khung giờ (bắt đầu từ ngày kế tiếp).
 * @param {Array<{slot?: string, action_vi?: string}>} sevenDayPlan
 * @param {Date} [baseDate]
 * @returns {string}
 */
export function buildSevenDayPlanIcs(sevenDayPlan, baseDate = new Date()) {
  if (!Array.isArray(sevenDayPlan) || sevenDayPlan.length === 0) return "";
  const validSteps = sevenDayPlan
    .filter((s) => s && typeof s.action_vi === "string" && s.action_vi.trim())
    .slice(0, 3);
  if (validSteps.length === 0) return "";

  if (!(baseDate instanceof Date) || Number.isNaN(baseDate.getTime())) return "";
  const base = new Date(baseDate.getTime());

  const stamp =
    `${base.getUTCFullYear()}${pad2(base.getUTCMonth() + 1)}${pad2(base.getUTCDate())}` +
    `T${pad2(base.getUTCHours())}${pad2(base.getUTCMinutes())}${pad2(base.getUTCSeconds())}Z`;

  const lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//YI-Chronos//Nhan Tuong 7 Ngay//VI",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
  ];

  for (let day = 1; day <= 7; day += 1) {
    validSteps.forEach((step, idx) => {
      const slot = String(step.slot || "Trong ngày");
      const cfg = SLOT_SCHEDULE[slot] || SLOT_SCHEDULE["Trong ngày"];
      const start = new Date(base.getFullYear(), base.getMonth(), base.getDate() + day, cfg.hour, cfg.minute, 0);
      const end = new Date(start.getTime() + cfg.durationMin * 60 * 1000);
      const uid = `yi-nt-d${day}-s${idx}-${formatFloatingLocal(start)}@kinhdich.online`;
      const summary = `Tự rèn Nhân Tướng (Ngày ${day}/7 · ${slot})`;
      const description =
        `${step.action_vi.trim()}\n\n` +
        "Nhắc nhẹ từ YI-Chronos (https://kinhdich.online). Chỉ dùng để tự dưỡng thói quen.";

      lines.push(
        "BEGIN:VEVENT",
        `UID:${uid}`,
        `DTSTAMP:${stamp}`,
        `DTSTART:${formatFloatingLocal(start)}`,
        `DTEND:${formatFloatingLocal(end)}`,
        `SUMMARY:${escapeIcsText(summary)}`,
        `DESCRIPTION:${escapeIcsText(description)}`,
        "END:VEVENT",
      );
    });
  }

  lines.push("END:VCALENDAR");
  return `${lines.join("\r\n")}\r\n`;
}
