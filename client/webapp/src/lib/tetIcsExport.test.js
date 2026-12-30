import { describe, expect, it } from "vitest";
import { buildTetDayIcs, escapeIcsText, formatUtcStamp } from "./tetIcsExport.js";

describe("tetIcsExport (RFC 5545)", () => {
  it("thoát ký tự đặc biệt theo chuẩn RFC 5545", () => {
    expect(escapeIcsText("a, b; c\\d\ne")).toBe("a\\, b\\; c\\\\d\\ne");
    expect(escapeIcsText("Xuat hanh\rFAKE:PROP\u0000\u0007\u001B\u007F")).toBe("Xuat hanh\\nFAKE:PROP");
  });

  it("chặn tiêm CR/control char trong VEVENT, bỏ khung giờ ngoài biên và kiểm ngày hợp lệ", () => {
    const ics = buildTetDayIcs(
      {
        date: "2027-02-06",
        purpose_label_vi: "Xuất hành\rFAKE:YES\u0000",
        label_vi: "",
        auspicious_hours: [
          { branch: "Tý", time_range: "99:99–01:00", than: "Tư Mệnh" },
          { branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" },
        ],
      },
      new Date("invalid"),
    );
    expect(ics).not.toContain("\rFAKE:");
    expect(ics).not.toMatch(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/); // eslint-disable-line no-control-regex
    expect(ics).not.toContain("Đánh giá: ");
    expect(ics).not.toContain("DTSTAMP:NaN");
    expect((ics.match(/BEGIN:VEVENT\r\n/g) || []).length).toBe(1);
    expect(() => buildTetDayIcs({ date: "bad-date" })).toThrow();
  });

  it("đổi giờ Việt Nam UTC+07:00 sang UTC và xử lý Giờ Tý qua nửa đêm", () => {
    const ics = buildTetDayIcs(
      {
        date: "2027-02-06",
        lunar: { label: "01/01" },
        can_chi: { day: "Mậu Thân" },
        purpose_label_vi: "Xuất hành đầu xuân",
        label_vi: "Rất tốt",
        directions: {
          hy_than: "Đông Nam",
          tai_than: "Bắc",
          hac_than: { in_heaven: false, direction_vi: "Đông Bắc", gua_vi: "Cấn" },
        },
        auspicious_hours: [
          { branch: "Tý", time_range: "23:00–00:59", than: "Tư Mệnh" },
          { branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" },
        ],
      },
      new Date("2026-12-31T00:00:00Z"),
    );

    expect(ics.includes("\r\n")).toBe(true);
    expect(ics).toContain("BEGIN:VCALENDAR");
    expect(ics).toContain("END:VCALENDAR\r\n");
    // 23:00 +07 -> 16:00Z cùng ngày; 00:59 (+1p) +07 -> 18:00Z cùng ngày UTC
    expect(ics).toContain("DTSTART:20270206T160000Z");
    expect(ics).toContain("DTEND:20270206T180000Z");
    // 07:00 +07 -> 00:00Z; 08:59 (+1p) +07 -> 02:00Z
    expect(ics).toContain("DTSTART:20270206T000000Z");
    expect(ics).toContain("DTEND:20270206T020000Z");
    expect(ics).toContain("32/120");
    expect(ics).toContain("28/120");
    expect(formatUtcStamp(new Date("2026-12-31T05:06:07Z"))).toBe("20261231T050607Z");
  });

  it("rơi về sự kiện cả ngày khi không có khung giờ Hoàng Đạo", () => {
    const ics = buildTetDayIcs({
      date: "2027-02-07",
      purpose_label_vi: "Khai trương",
      label_vi: "Bình hòa",
      directions: { hy_than: "Đông Bắc", tai_than: "Nam" },
      auspicious_hours: [],
    });
    expect(ics).toContain("DTSTART;VALUE=DATE:20270207");
    expect(ics).toContain("DTEND;VALUE=DATE:20270208");
  });
});
