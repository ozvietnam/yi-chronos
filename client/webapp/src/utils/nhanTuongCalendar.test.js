import { describe, expect, it } from "vitest";
import { buildSevenDayPlanIcs } from "./nhanTuongCalendar.js";

const SAMPLE_PLAN = [
  { slot: "Sáng", action_vi: "Ngồi thẳng lưng, thở sâu 3 phút; mở vai." },
  { slot: "Trong ngày", action_vi: "Nói chậm, rõ chữ\r\nHạ vai khi căng.\rThở đều." },
  { slot: "Tối", action_vi: "Ngủ đủ 7–8 giờ, rời màn hình sớm." },
];

describe("buildSevenDayPlanIcs — tạo lịch nhắc 7 ngày RFC 5545 thuần trình duyệt", () => {
  it("sinh đúng 21 sự kiện (7 ngày × 3 khung giờ), chuẩn CRLF và thoát ký tự đặc biệt", () => {
    const ics = buildSevenDayPlanIcs(SAMPLE_PLAN, new Date("2026-12-30T10:00:00Z"));
    expect(ics.startsWith("BEGIN:VCALENDAR\r\n")).toBe(true);
    expect(ics.endsWith("END:VCALENDAR\r\n")).toBe(true);
    expect(ics).toContain("VERSION:2.0\r\n");
    expect((ics.match(/BEGIN:VEVENT\r\n/g) || []).length).toBe(21);
    expect((ics.match(/END:VEVENT\r\n/g) || []).length).toBe(21);
    // Bắt đầu từ ngày kế tiếp (31/12/2026), thoát dấu phẩy, chấm phẩy và xuống dòng
    expect(ics).toContain("DTSTART:20261231T073000\r\n");
    expect(ics).toContain("thở sâu 3 phút\\; mở vai.");
    expect(ics).toContain("Nói chậm\\, rõ chữ\\nHạ vai khi căng.\\nThở đều.");
    expect(ics).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-/);
  });

  it("trả chuỗi rỗng khi đầu vào rỗng hoặc ngày không hợp lệ", () => {
    expect(buildSevenDayPlanIcs([])).toBe("");
    expect(buildSevenDayPlanIcs(null)).toBe("");
    expect(buildSevenDayPlanIcs([{ slot: "Sáng", action_vi: "   " }])).toBe("");
    expect(buildSevenDayPlanIcs(SAMPLE_PLAN, new Date("invalid"))).toBe("");
    expect(buildSevenDayPlanIcs(SAMPLE_PLAN, "2026-12-30")).toBe("");
    expect(buildSevenDayPlanIcs(SAMPLE_PLAN, null)).toBe("");
  });
});
