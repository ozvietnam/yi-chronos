// Tiện ích xuất tệp lịch .ics (RFC 5545) cho ngày Xuất Hành / Khai Trương Tết Đinh Mùi 2027.
// Thuần trình duyệt (0 gọi máy chủ, 0 lưu dữ liệu cá nhân), quy đổi giờ Việt Nam UTC+07:00 chuẩn.

const VN_OFFSET_MS = 7 * 60 * 60 * 1000;
const UTF8_ENCODER = new TextEncoder();

export function foldIcsLine(line, maxOctets = 75) {
  const s = String(line ?? "");
  if (!s) return [""];
  const out = [];
  let current = "";
  let currentBytes = 0;
  for (const ch of s) {
    const chBytes = UTF8_ENCODER.encode(ch).length;
    if (current.length > 0 && currentBytes + chBytes > maxOctets) {
      out.push(current);
      current = ` ${ch}`;
      currentBytes = 1 + chBytes;
    } else {
      current += ch;
      currentBytes += chBytes;
    }
  }
  out.push(current);
  return out;
}

export function escapeIcsText(value) {
  return String(value ?? "")
    .replace(/\\/g, "\\\\")
    .replace(/\r\n|\r|\n/g, "\\n")
    // eslint-disable-next-line no-control-regex -- RFC 5545 §3.3.11 cấm ký tự điều khiển trong TEXT
    .replace(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g, "")
    .replace(/;/g, "\\;")
    .replace(/,/g, "\\,");
}

function pad2(n) {
  return String(n).padStart(2, "0");
}

export function formatUtcStamp(dateObj) {
  return (
    `${dateObj.getUTCFullYear()}${pad2(dateObj.getUTCMonth() + 1)}${pad2(dateObj.getUTCDate())}` +
    `T${pad2(dateObj.getUTCHours())}${pad2(dateObj.getUTCMinutes())}${pad2(dateObj.getUTCSeconds())}Z`
  );
}

function vnLocalToUtc(isoDate, hour, minute = 0) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(isoDate || "").trim());
  if (!m) throw new Error(`Ngày không hợp lệ: ${isoDate}`);
  const y = Number(m[1]);
  const mo = Number(m[2]) - 1;
  const d = Number(m[3]);
  return new Date(Date.UTC(y, mo, d, hour, minute, 0) - VN_OFFSET_MS);
}

function parseHourRange(timeRange) {
  const m = /^(\d{2}):(\d{2})\s*[–-]\s*(\d{2}):(\d{2})$/.exec(String(timeRange || "").trim());
  if (!m) return null;
  const sh = Number(m[1]);
  const sm = Number(m[2]);
  const eh = Number(m[3]);
  const em = Number(m[4]);
  if (sh > 23 || eh > 23 || sm > 59 || em > 59) return null;
  return { sh, sm, eh, em };
}

export function buildTetDayIcs(tetResult, nowDate = new Date("2026-12-31T00:00:00Z")) {
  if (!tetResult?.date) throw new Error("Thiếu ngày để xuất lịch .ics");
  const isoDate = String(tetResult.date).trim();
  // Kiểm tra tính hợp lệ của ngày trước khi tạo sự kiện
  vnLocalToUtc(isoDate, 0, 0);
  const stampDate = nowDate instanceof Date && !Number.isNaN(nowDate.getTime()) ? nowDate : new Date();
  const purpose = tetResult.purpose_label_vi || "Xuất hành đầu xuân";
  const lunar = tetResult.lunar?.label || "";
  const dayCc = tetResult.can_chi?.day || "";
  const hy = tetResult.directions?.hy_than || "";
  const tai = tetResult.directions?.tai_than || "";
  const hacObj = tetResult.directions?.hac_than;
  const hac = hacObj
    ? (hacObj.in_heaven ? "Trên trời (bình hòa)" : `${hacObj.direction_vi} (${hacObj.gua_vi})`)
    : "";

  const baseDescLines = [
    `${purpose} — Ngày ${isoDate}${lunar ? ` (Âm ${lunar})` : ""}${dayCc ? ` · ${dayCc}` : ""}`,
    tetResult.label_vi ? `Đánh giá: ${tetResult.label_vi}` : "",
    hy ? `Hỷ Thần: ${hy}` : "",
    tai ? `Tài Thần: ${tai}` : "",
    hac ? `Hạc Thần: ${hac}` : "",
    "Đối chiếu Kỳ Môn (Sách Bổ vs Đặt Nhuận): Mùng 1–7 đồng thuận 100%; tính chung 10 ngày đầu Tết phân kỳ cục 26,67% (32/120) / hướng 23,33% (28/120).",
    "Gợi ý tham khảo theo lịch truyền thống, không phải lời khẳng định tương lai.",
  ].filter(Boolean);
  const desc = escapeIcsText(baseDescLines.join("\n"));
  const stamp = formatUtcStamp(stampDate);
  const hours = Array.isArray(tetResult.auspicious_hours) ? tetResult.auspicious_hours : [];

  const lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//YI-Chronos//Tet Dinh Mui 2027//VI",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    `X-WR-CALNAME:${escapeIcsText(`Xuất hành Tết ${isoDate}`)}`,
  ];

  if (hours.length === 0) {
    const dayCompact = isoDate.replace(/-/g, "");
    const nextDay = new Date(vnLocalToUtc(isoDate, 12, 0).getTime() + 24 * 60 * 60 * 1000);
    const nextCompact = `${nextDay.getUTCFullYear()}${pad2(nextDay.getUTCMonth() + 1)}${pad2(nextDay.getUTCDate())}`;
    lines.push(
      "BEGIN:VEVENT",
      `UID:tet-${dayCompact}-allday@kinhdich.online`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${dayCompact}`,
      `DTEND;VALUE=DATE:${nextCompact}`,
      `SUMMARY:${escapeIcsText(`${purpose} (${dayCc || isoDate})`)}`,
      `DESCRIPTION:${desc}`,
      "END:VEVENT",
    );
  } else {
    hours.forEach((hr, idx) => {
      const parsed = parseHourRange(hr.time_range);
      if (!parsed) return;
      const startUtc = vnLocalToUtc(isoDate, parsed.sh, parsed.sm);
      // Nếu khung kết thúc <= khung bắt đầu (vd. Giờ Tý 23:00–00:59) → cộng 1 ngày cho thời điểm kết thúc
      let endUtc = vnLocalToUtc(isoDate, parsed.eh, parsed.em);
      if (parsed.em === 59) endUtc = new Date(endUtc.getTime() + 60 * 1000);
      if (endUtc <= startUtc) endUtc = new Date(endUtc.getTime() + 24 * 60 * 60 * 1000);
      lines.push(
        "BEGIN:VEVENT",
        `UID:tet-${isoDate.replace(/-/g, "")}-${idx}@kinhdich.online`,
        `DTSTAMP:${stamp}`,
        `DTSTART:${formatUtcStamp(startUtc)}`,
        `DTEND:${formatUtcStamp(endUtc)}`,
        `SUMMARY:${escapeIcsText(`${purpose} — Giờ ${hr.branch} (${hr.than || "Hoàng Đạo"})`)}`,
        `DESCRIPTION:${desc}`,
        "END:VEVENT",
      );
    });
  }

  lines.push("END:VCALENDAR");
  const folded = lines.flatMap((line) => foldIcsLine(line, 75));
  return `${folded.join("\r\n")}\r\n`;
}

export function downloadTetDayIcs(tetResult) {
  const ics = buildTetDayIcs(tetResult, new Date());
  const safeDate = String(tetResult.date || "").replace(/[^0-9-]/g, "");
  const filename = `xuat-hanh-tet-${safeDate || "2027"}.ics`;
  const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  return { filename, bytes: blob.size };
}
