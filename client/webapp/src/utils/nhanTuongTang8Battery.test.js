import { describe, expect, it } from "vitest";
import {
  ENERGY_LEVELS,
  SLEEP_BANDS,
  TANG8_SOURCES,
  evaluateTang8BatteryMismatch,
  toLayer8Payload,
} from "./nhanTuongTang8Battery.js";

describe("nhanTuongTang8Battery (decisions/0061 — Tầng 8)", () => {
  it("trả trạng thái chua_ghi khi chưa có nhịp ngủ, năng lượng hay Tự Soi", () => {
    const res = evaluateTang8BatteryMismatch({});
    expect(res.hasInput).toBe(false);
    expect(res.status).toBe("chua_ghi");
    expect(res.batteryPct).toBeNull();
    expect(res.tier3_sources).toHaveLength(3);
  });

  it("cảnh báo sớm hao_pin_lech_nhip khi vận năm mở nhưng bình pin thần khí hao", () => {
    const res = evaluateTang8BatteryMismatch({
      sleepBand: "lt6",
      energyLevel: "low",
      yearlyOpen: true,
    });
    expect(res.status).toBe("hao_pin_lech_nhip");
    expect(res.tone).toBe("vermilion");
    expect(res.batteryPct).toBeLessThan(50);
    expect(res.headline_vi).toContain("Vận năm đang mở");
    expect(res.headline_vi).toContain("đang hao");
  });

  it("cộng/trừ an toàn từ tín hiệu Phòng Tự Soi phi định danh và chặn chuỗi ảnh base64", () => {
    const fatigue = evaluateTang8BatteryMismatch({
      sleepBand: "h6_7",
      energyLevel: "mid",
      mirrorSummary: { tier1_headline_vi: "Dấu hiệu mệt và thiếu ngủ nhẹ." },
      yearlyOpen: true,
    });
    expect(fatigue.mirror_connected).toBe(true);
    expect(fatigue.batteryPct).toBe(47);
    expect(fatigue.status).toBe("hao_pin_lech_nhip");

    const blocked = evaluateTang8BatteryMismatch({
      mirrorSummary: { tier1_headline_vi: "data:image/png;base64,AAAA" },
    });
    expect(blocked.mirror_connected).toBe(false);
    expect(blocked.hasInput).toBe(false);

    const blockedPast220 = evaluateTang8BatteryMismatch({
      mirrorSummary: { tier1_headline_vi: `${"a".repeat(230)} data:image/jpeg;base64,XYZ` },
    });
    expect(blockedPast220.mirror_connected).toBe(false);
    expect(blockedPast220.hasInput).toBe(false);

    const steady = evaluateTang8BatteryMismatch({
      sleepBand: "gte7",
      energyLevel: "high",
      mirrorSummary: { tier1_headline_vi: "Thần khí ổn định và tươi tỉnh." },
      yearlyOpen: true,
    });
    expect(steady.status).toBe("nap_day");
    expect(steady.tone).toBe("jade");
    expect(steady.batteryPct).toBe(95);
  });

  it("xuất payload Tầng 8 tối giản không chứa ảnh/tọa độ/ngày sinh", () => {
    const payload = toLayer8Payload({
      sleepBand: "lt6",
      energyLevel: "invalid_val",
      mirrorSummary: { tier1_headline_vi: "Hôm nay ổn định." },
      yearlyOpen: true,
    });
    expect(payload.schema).toBe("nt-layer8-v1");
    expect(payload.sleep_band).toBe("lt6");
    expect(payload.energy_level).toBe("");
    expect(payload.mirror_present).toBe(true);
    expect(Object.keys(payload)).not.toContain("image");
    expect(Object.keys(payload)).not.toContain("birthDate");
    expect(SLEEP_BANDS).toHaveLength(3);
    expect(ENERGY_LEVELS).toHaveLength(3);
    for (const s of TANG8_SOURCES) {
      expect(s.url).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
    }
  });
});
