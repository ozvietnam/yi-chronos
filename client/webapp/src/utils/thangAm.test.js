import { describe, expect, it } from "vitest";
import { thangAmHienThi } from "./thangAm.js";

describe("thangAmHienThi", () => {
  it("tháng thường: ghi đúng số tháng", () => {
    expect(thangAmHienThi({ lunar_month: 4 })).toBe(4);
  });
  it("tháng nhuận: ghi tháng sinh thật và tháng an sao", () => {
    expect(thangAmHienThi({ lunar_month: 9, thang_nhuan: { thang: 8, an_theo: 9 } })).toBe(
      "8 nhuận (an sao theo tháng 9)",
    );
  });
  it("chưa có lá số: để trống", () => {
    expect(thangAmHienThi(null)).toBe("");
  });
});
