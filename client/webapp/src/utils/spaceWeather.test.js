/**
 * Tests for kpMetric — ô Kp không được hiện số dự phòng hay số cũ như thể là số đo hiện tại.
 */

import { describe, expect, it } from "vitest";

import { kpMetric } from "./spaceWeather.js";

describe("kpMetric", () => {
  it("số đo mới của NOAA: hiện nguyên con số", () => {
    expect(kpMetric({ kp_index: 3.33, source: "NOAA_SWPC", stale: false })).toEqual({
      label: "Kp",
      value: 3.33,
      note: "địa từ",
    });
  });

  it("Kp = 0 là số đo hợp lệ, không phải 'chưa có số'", () => {
    expect(kpMetric({ kp_index: 0, source: "NOAA_SWPC", stale: false }).value).toBe(0);
  });

  it("số thật nhưng cũ: vẫn hiện, kèm nhãn 'số cũ'", () => {
    expect(kpMetric({ kp_index: 4.67, source: "NOAA_SWPC", stale: true })).toEqual({
      label: "Kp",
      value: 4.67,
      note: "địa từ · số cũ",
    });
  });

  it("nguồn dự phòng: không hiện con số điền chỗ 2.0", () => {
    const tile = kpMetric({ kp_index: 2.0, source: "NOAA_SWPC_FALLBACK", stale: true });
    expect(tile.value).toBe("--");
    expect(tile.note).toBe("địa từ · chưa có số");
  });

  it.each([
    ["chưa tải xong", undefined],
    ["máy chủ không gửi phần thời tiết không gian", null],
    ["thiếu kp_index", { source: "NOAA_SWPC", stale: false }],
    ["kp_index không phải số", { kp_index: "3.33", source: "NOAA_SWPC" }],
    ["kp_index là NaN", { kp_index: Number.NaN, source: "NOAA_SWPC" }],
  ])("%s: hiện '--'", (_name, spaceWeather) => {
    expect(kpMetric(spaceWeather)).toEqual({ label: "Kp", value: "--", note: "địa từ" });
  });

  it("máy chủ bản cũ không gửi `source`/`stale`: vẫn hiện số như trước", () => {
    expect(kpMetric({ kp_index: 2.67 })).toEqual({ label: "Kp", value: 2.67, note: "địa từ" });
  });
});
