// Tiện ích xuất tệp lịch .ics (RFC 5545) và sao chép tóm tắt không PII cho Lịch ngày hoàng đạo / hắc đạo.
// Thuần trình duyệt (0 gọi máy chủ, 0 lưu/xuất ngày sinh hay định danh cá nhân), giờ Việt Nam UTC+07:00 chuẩn.
// Giữ đúng nguyên tắc ADR-0037 (bổ sung 20): không chấm điểm, không xếp hạng ngày.

import { foldIcsLine, escapeIcsText, formatUtcStamp } from "./tetIcsExport.js";

const VN_OFFSET_MS = 7 * 60 * 60 * 1000;

const CHI_SLUGS = {
  "Tý": "ty",
  "Sửu": "suu",
  "Dần": "dan",
  "Mão": "mao",
  "Thìn": "thin",
  "Tỵ": "ty2",
  "Ngọ": "ngo",
  "Mùi": "mui",
  "Thân": "than",
  "Dậu": "dau",
  "Tuất": "tuat",
  "Hợi": "hoi",
};

function pad2(n) {
  return String(n).padStart(2, "0");
}

function parseIsoDate(isoDate) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(isoDate || "").trim());
  if (!m) throw new Error(`Ngày không hợp lệ: ${isoDate}`);
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  const check = new Date(Date.UTC(y, mo - 1, d));
  if (check.getUTCFullYear() !== y || check.getUTCMonth() !== mo - 1 || check.getUTCDate() !== d) {
    throw new Error(`Ngày không hợp lệ: ${isoDate}`);
  }
  return { y, mo, d, compact: `${m[1]}${m[2]}${m[3]}` };
}

function vnLocalToUtc(isoDate, hour, minute = 0, dayOffset = 0) {
  const { y, mo, d } = parseIsoDate(isoDate);
  return new Date(Date.UTC(y, mo - 1, d + dayOffset, hour, minute, 0) - VN_OFFSET_MS);
}

/**
 * Đọc khung giờ kiểu "23–1 giờ", "15–17 giờ", hoặc "23:00–01:00".
 * Trả null nếu không đúng định dạng hoặc vượt biên 0..23 / 0..59.
 */
export function parseAuspiciousHourRange(raw) {
  const s = String(raw || "").trim();
  const mClock = /^(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})$/.exec(s);
  if (mClock) {
    const sh = Number(mClock[1]);
    const sm = Number(mClock[2]);
    const eh = Number(mClock[3]);
    const em = Number(mClock[4]);
    if (sh > 23 || eh > 23 || sm > 59 || em > 59) return null;
    return { sh, sm, eh, em };
  }
  const mHour = /^(\d{1,2})\s*[–-]\s*(\d{1,2})\s*(?:giờ|h)?$/i.exec(s);
  if (mHour) {
    const sh = Number(mHour[1]);
    const eh = Number(mHour[2]);
    if (sh > 23 || eh > 23) return null;
    return { sh, sm: 0, eh, em: 0 };
  }
  return null;
}

function formatLunarShort(amLich) {
  if (!amLich || !amLich.ngay || !amLich.thang) return "";
  return `${amLich.ngay}/${amLich.thang}${amLich.nhuan ? " nhuận" : ""}`;
}

function chiSlug(chi) {
  return CHI_SLUGS[chi] || String(chi || "gio").toLowerCase().replace(/[^a-z0-9]/g, "") || "gio";
}

function formatDayNextCompact(isoDate) {
  const { y, mo, d } = parseIsoDate(isoDate);
  const next = new Date(Date.UTC(y, mo - 1, d + 1));
  return `${next.getUTCFullYear()}${pad2(next.getUTCMonth() + 1)}${pad2(next.getUTCDate())}`;
}

function safeStampDate(nowDate) {
  return nowDate instanceof Date && !Number.isNaN(nowDate.getTime()) ? nowDate : new Date();
}

export const TET_2027_MILESTONE =
  "Mốc thiên văn Đinh Mùi 2027: Lập Xuân 04/02/2027 08:45:59 · 29 Chạp là 05/02/2027 (không có đêm 30) · Mùng 1 Tết 06/02/2027.";

function tet2027MilestoneNote(isoDate) {
  return String(isoDate || "").trim().startsWith("2027-02-") ? TET_2027_MILESTONE : "";
}

function buildDayNotice(day, tuoi) {
  if (!day?.ky_tuoi) return "";
  if (tuoi?.can && tuoi?.chi) {
    return `Lưu ý: bảng «những ngày kỵ cho các tuổi» (tr. 22–23) ghi ngày ${day.can} ${day.chi} kỵ tuổi ${tuoi.can} ${tuoi.chi}.`;
  }
  return `Lưu ý: bảng «những ngày kỵ cho các tuổi» (tr. 22–23) ghi ngày ${day.can || ""} ${day.chi || ""} kỵ tuổi đang xem.`.replace(/\s+/g, " ");
}

function wrapCalendar(lines, calName) {
  const full = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//YI-Chronos//Lich Ngay Hoang Dao//VI",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    `X-WR-CALNAME:${escapeIcsText(calName)}`,
    ...lines,
    "END:VCALENDAR",
  ];
  return `${full.flatMap((line) => foldIcsLine(line, 75)).join("\r\n")}\r\n`;
}

/**
 * Tạo nội dung .ics chứa các khung giờ hoàng đạo trong 1 ngày (giờ VN UTC+07:00).
 * Xử lý đúng giờ Tý (23–1 giờ) vượt qua nửa đêm (+1 ngày). Không chứa ngày sinh hay tên thật.
 */
export function buildAuspiciousDayIcs(day, tuoi = null, nowDate = new Date()) {
  if (!day?.date) throw new Error("Thiếu ngày để xuất lịch .ics");
  const isoDate = String(day.date).trim();
  const { compact } = parseIsoDate(isoDate);
  const hours = Array.isArray(day.gio_hoang_dao) ? day.gio_hoang_dao : [];
  if (!hours.length) throw new Error("Ngày này chưa có danh sách giờ hoàng đạo để xuất .ics");

  const stamp = formatUtcStamp(safeStampDate(nowDate));
  const lunar = formatLunarShort(day.am_lich);
  const dayCc = `${day.can || ""} ${day.chi || ""}`.trim();
  const thanText = day.than?.ten
    ? `${day.than.ten}${day.than.loai ? ` (${day.than.loai})` : ""}`
    : "";
  const kyNotice = buildDayNotice(day, tuoi);
  const quote = day.than?.cau ? `Lời sách về ${day.than.ten}: «${day.than.cau}» (tr. ${day.than.trang || "?"})` : "";

  const events = [];
  for (const g of hours) {
    const parsed = parseAuspiciousHourRange(g?.gio);
    if (!parsed) continue;
    const wrapsMidnight = parsed.eh < parsed.sh || (parsed.eh === parsed.sh && parsed.em <= parsed.sm);
    const dtStart = vnLocalToUtc(isoDate, parsed.sh, parsed.sm, 0);
    const dtEnd = vnLocalToUtc(isoDate, parsed.eh, parsed.em, wrapsMidnight ? 1 : 0);

    const descLines = [
      `Ngày ${isoDate}${lunar ? ` (Âm ${lunar})` : ""}${dayCc ? ` · ${dayCc}` : ""}`,
      thanText ? `Thần của ngày: ${thanText}` : "",
      `Giờ hoàng đạo: ${g.chi} (${g.gio}, ${g.than || "hoàng đạo"})`,
      wrapsMidnight ? "Ghi chú giờ: khung giờ đi qua nửa đêm sang sáng ngày hôm sau (giờ VN UTC+07:00)." : "",
      quote,
      kyNotice,
      tet2027MilestoneNote(isoDate),
      "Nguồn: «Chọn việc theo lịch âm» (hiệu đính Nguyễn Văn Chính). Chỉ tham khảo truyền thống, không xếp hạng.",
    ].filter(Boolean);

    const summary = `[Hoàng đạo] Ngày ${dayCc} · Giờ ${g.chi} (${g.gio})`;
    events.push(
      "BEGIN:VEVENT",
      `UID:yi-chronos-hd-${compact}-${chiSlug(g.chi)}@kinhdich.online`,
      `DTSTAMP:${stamp}`,
      `DTSTART:${formatUtcStamp(dtStart)}`,
      `DTEND:${formatUtcStamp(dtEnd)}`,
      `SUMMARY:${escapeIcsText(summary)}`,
      `DESCRIPTION:${escapeIcsText(descLines.join("\n"))}`,
      "TRANSP:TRANSPARENT",
      "END:VEVENT",
    );
  }
  if (!events.length) throw new Error("Không đọc được khung giờ hoàng đạo hợp lệ.");
  return wrapCalendar(events, `Giờ hoàng đạo ${isoDate} (${dayCc})`);
}

/**
 * Tạo nội dung .ics gồm các sự kiện cả ngày cho danh sách ngày đang lọc (khử trùng và sắp tăng theo ngày).
 * Không chứa ngày sinh hay tên thật.
 */
export function buildAuspiciousMonthIcs(days, tuoi = null, label = "Lịch ngày theo sách", nowDate = new Date()) {
  if (!Array.isArray(days) || !days.length) {
    throw new Error("Chưa có ngày nào để xuất lịch .ics");
  }
  const seen = new Set();
  const sorted = days
    .filter((d) => d && d.date)
    .map((d) => ({ ...d, date: String(d.date).trim() }))
    .sort((a, b) => a.date.localeCompare(b.date))
    .filter((d) => {
      if (seen.has(d.date)) return false;
      parseIsoDate(d.date);
      seen.add(d.date);
      return true;
    });
  if (!sorted.length) throw new Error("Không có ngày hợp lệ để xuất lịch .ics");

  const stamp = formatUtcStamp(safeStampDate(nowDate));
  const events = [];
  for (const d of sorted) {
    const { compact } = parseIsoDate(d.date);
    const nextCompact = formatDayNextCompact(d.date);
    const lunar = formatLunarShort(d.am_lich);
    const dayCc = `${d.can || ""} ${d.chi || ""}`.trim();
    const thanName = d.than?.ten || "";
    const thanType = d.than?.loai || "";
    const gioList = Array.isArray(d.gio_hoang_dao)
      ? d.gio_hoang_dao.map((g) => `${g.chi} (${g.gio})`).join(", ")
      : "";
    const kyTag = d.ky_tuoi
      ? (tuoi?.can && tuoi?.chi ? ` [kỵ ${tuoi.can} ${tuoi.chi}]` : " [kỵ tuổi]")
      : "";
    const thanLabel = thanName
      ? `${thanName}${thanType ? ` (${thanType})` : ""}`
      : "";
    const summary = `${thanLabel || "Lịch ngày"} · ${dayCc}${lunar ? ` · ÂL ${lunar}` : ""}${kyTag}`;
    const descLines = [
      `Dương lịch ${d.date}${d.thu ? ` (${d.thu})` : ""}${lunar ? ` · Âm lịch ${lunar}` : ""}`,
      dayCc ? `Can chi ngày: ${dayCc}` : "",
      thanLabel ? `Thần của ngày: ${thanLabel}` : "",
      d.than?.cau ? `Lời sách: «${d.than.cau}» (tr. ${d.than.trang || "?"})` : "",
      gioList ? `Giờ hoàng đạo: ${gioList}` : "",
      buildDayNotice(d, tuoi),
      tet2027MilestoneNote(d.date),
      "Nguồn: «Chọn việc theo lịch âm» (hiệu đính Nguyễn Văn Chính). Chỉ chép lại lời sách, không chấm điểm hay xếp hạng.",
    ].filter(Boolean);

    events.push(
      "BEGIN:VEVENT",
      `UID:yi-chronos-lich-${compact}@kinhdich.online`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${compact}`,
      `DTEND;VALUE=DATE:${nextCompact}`,
      `SUMMARY:${escapeIcsText(summary)}`,
      `DESCRIPTION:${escapeIcsText(descLines.join("\n"))}`,
      "TRANSP:TRANSPARENT",
      "END:VEVENT",
    );
  }
  return wrapCalendar(events, label);
}

/**
 * Chuỗi tóm tắt văn bản thuần để người dùng sao chép gửi gia đình / ghi chú.
 * Không chứa ngày sinh đầy đủ, tên thật, giới tính hay mã hồ sơ.
 */
export function buildAuspiciousDaySummary(day, tuoi = null) {
  if (!day?.date) return "";
  const [y, m, d] = String(day.date).split("-");
  const dateVn = y && m && d ? `${d}/${m}/${y}` : String(day.date);
  const lunar = formatLunarShort(day.am_lich);
  const dayCc = `${day.can || ""} ${day.chi || ""}`.trim();
  const gioText = Array.isArray(day.gio_hoang_dao)
    ? day.gio_hoang_dao.map((g) => `${g.chi} (${g.gio})`).join(", ")
    : "";
  const thanLabel = day.than?.ten
    ? `${day.than.ten}${day.than.loai ? ` (${day.than.loai})` : ""}`
    : "";
  const lines = [
    `Lịch ngày ${dateVn}${day.thu ? ` (${day.thu})` : ""}${lunar ? ` — Âm lịch ${lunar}` : ""}`,
    [dayCc ? `Can chi: ${dayCc}` : "", thanLabel ? `Thần: ${thanLabel}` : ""].filter(Boolean).join(" · "),
    gioText ? `Giờ hoàng đạo: ${gioText}` : "",
    day.than?.cau ? `Lời sách (tr. ${day.than.trang || "?"}): «${day.than.cau}»` : "",
    buildDayNotice(day, tuoi),
    tet2027MilestoneNote(day.date),
    "Nguồn: «Chọn việc theo lịch âm» (hiệu đính Nguyễn Văn Chính) tại kinhdich.online — chỉ tham khảo truyền thống, không xếp hạng.",
  ].filter(Boolean);
  return lines.join("\n");
}

function triggerIcsDownload(ics, filename) {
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

export function downloadAuspiciousDayIcs(day, tuoi = null) {
  const ics = buildAuspiciousDayIcs(day, tuoi, new Date());
  const safeDate = String(day?.date || "").replace(/[^0-9-]/g, "");
  return triggerIcsDownload(ics, `gio-hoang-dao-${safeDate || "ngay"}.ics`);
}

export function downloadAuspiciousMonthIcs(days, tuoi = null, label = "Lịch ngày theo sách", filename = "lich-ngay-hoang-dao.ics") {
  const ics = buildAuspiciousMonthIcs(days, tuoi, label, new Date());
  const safeName = String(filename || "lich-ngay-hoang-dao.ics").replace(/[^a-zA-Z0-9._-]/g, "-");
  return triggerIcsDownload(ics, safeName.endsWith(".ics") ? safeName : `${safeName}.ics`);
}
