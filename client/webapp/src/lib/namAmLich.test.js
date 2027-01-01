import { describe, expect, it } from "vitest";
import { TET_VN_DATES, namAmLichHienTai, ngayVnIso, tuoiMuHienTai } from "./namAmLich.js";

describe("namAmLich (Tết VN UTC+7)", () => {
  it("đúng ranh giới Tết 2025, 2026 và Đinh Mùi 2027 (không lệch 1 ngày như UTC+8)", () => {
    expect(TET_VN_DATES[2027]).toBe("2027-02-06");
    expect(ngayVnIso(new Date("2027-01-01T18:00:00Z"))).toBe("2027-01-02");
    expect(namAmLichHienTai(new Date("2025-01-28T16:59:00Z"))).toBe(2024);
    expect(namAmLichHienTai(new Date("2025-01-28T17:01:00Z"))).toBe(2025);
    expect(namAmLichHienTai(new Date("2026-02-16T16:59:00Z"))).toBe(2025);
    expect(namAmLichHienTai(new Date("2026-02-16T17:01:00Z"))).toBe(2026);
    expect(namAmLichHienTai(new Date("2027-01-01T18:00:00Z"))).toBe(2026);
    expect(namAmLichHienTai(new Date("2027-02-05T16:59:00Z"))).toBe(2026);
    // Đúng 00:00 ngày 2027-02-06 giờ VN (= 2027-02-05T17:00:00Z) đã sang Đinh Mùi 2027
    expect(namAmLichHienTai(new Date("2027-02-05T17:00:00Z"))).toBe(2027);
  });

  it("tính đúng tuổi mụ trước và sau Tết Đinh Mùi 2027", () => {
    expect(tuoiMuHienTai("1990-05-15T10:00", new Date("2027-01-01T12:00:00Z"))).toBe(37);
    expect(tuoiMuHienTai("1990-05-15T10:00", new Date("2027-02-06T00:00:00+07:00"))).toBe(38);
    expect(tuoiMuHienTai("", new Date("2027-01-01T12:00:00Z"))).toBeNull();
    expect(tuoiMuHienTai("bad-date", new Date("2027-01-01T12:00:00Z"))).toBeNull();
  });
});
