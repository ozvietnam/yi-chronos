import { describe, expect, it } from "vitest";
import { TET_VN_DATES, namAmLichHienTai, namSinhAmLich, ngayVnIso, tuoiMuHienTai } from "./namAmLich.js";

describe("namAmLich (Tết VN UTC+7, 1900..2045 + 早子時 23:00)", () => {
  it("đúng ranh giới Tết 2025, 2026 và Đinh Mùi 2027 (gồm mốc 23:00 đêm Giao thừa)", () => {
    expect(Object.keys(TET_VN_DATES)).toHaveLength(146);
    expect(TET_VN_DATES[1900]).toBe("1900-01-31");
    expect(TET_VN_DATES[2027]).toBe("2027-02-06");
    expect(ngayVnIso(new Date("2027-01-01T18:00:00Z"))).toBe("2027-01-02");
    // 22:59 VN đêm 29 Tết vẫn là năm cũ; 23:00 VN (早子時 = 16:00Z) đã sang năm mới khớp backend
    expect(namAmLichHienTai(new Date("2027-02-05T15:59:00Z"))).toBe(2026);
    expect(namAmLichHienTai(new Date("2027-02-05T16:00:00Z"))).toBe(2027);
    expect(namAmLichHienTai(new Date("2025-01-28T15:59:00Z"))).toBe(2024);
    expect(namAmLichHienTai(new Date("2025-01-28T16:00:00Z"))).toBe(2025);
    expect(namAmLichHienTai(new Date("2026-02-16T15:59:00Z"))).toBe(2025);
    expect(namAmLichHienTai(new Date("2026-02-16T16:00:00Z"))).toBe(2026);
    expect(namAmLichHienTai(new Date("2027-01-01T18:00:00Z"))).toBe(2026);
    // Fallback ngoài dải bảng 1900..2045
    expect(namAmLichHienTai(new Date("2046-01-10T12:00:00Z"))).toBe(2046);
  });

  it("tính đúng năm sinh âm và tuổi mụ cho cả người sinh 01-01..trước Tết lẫn có offset Z", () => {
    // 1990-01-10 trước Tết Canh Ngọ (1990-01-27) -> âm 1989 Kỷ Tỵ
    expect(namSinhAmLich("1990-01-10T10:00")).toBe(1989);
    expect(tuoiMuHienTai("1990-01-10T10:00", new Date("2027-01-01T12:00:00Z"))).toBe(38);
    expect(tuoiMuHienTai("1990-01-10T10:00", new Date("2027-02-06T00:00:00+07:00"))).toBe(39);
    // 1987-01-10 (âm 1986) trong năm âm 2026 -> 41 (không phải 40!)
    expect(tuoiMuHienTai("1987-01-10T08:00", new Date("2027-01-01T12:00:00Z"))).toBe(41);
    // Sinh 23:00 đêm 1990-01-26 (早子時) -> đã sang năm âm 1990
    expect(namSinhAmLich("1990-01-26T23:00")).toBe(1990);
    // Sinh có offset Z: 2027-02-05T16:00:00Z = 2027-02-05T23:00+07:00 -> âm 2027
    expect(namSinhAmLich("2027-02-05T16:00:00Z")).toBe(2027);
    // Ưu tiên birthLunarYear khi backend truyền sẵn
    expect(tuoiMuHienTai("1990-01-10T10:00", new Date("2027-01-01T12:00:00Z"), 1989)).toBe(38);
    // Sau Tết sinh: 1990-05-15 -> âm 1990
    expect(tuoiMuHienTai("1990-05-15T10:00", new Date("2027-01-01T12:00:00Z"))).toBe(37);
    expect(tuoiMuHienTai("1990-05-15T10:00", new Date("2027-02-06T00:00:00+07:00"))).toBe(38);
    expect(tuoiMuHienTai("", new Date("2027-01-01T12:00:00Z"))).toBeNull();
    expect(tuoiMuHienTai("bad-date", new Date("2027-01-01T12:00:00Z"))).toBeNull();
  });
});
