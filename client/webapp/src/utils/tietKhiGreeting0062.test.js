import { describe, expect, it } from "vitest";
import {
  CAREER_ROLES,
  ELEMENTS,
  GREETING_0062_SOURCES,
  TIET_KHI_24,
  buildTietKhiGreetingCard,
  resolveTermFromDate,
} from "./tietKhiGreeting0062.js";

describe("tietKhiGreeting0062 (decisions/0062 — 0 LLM)", () => {
  it("đủ 24/24 tiết khí chuẩn với kinh độ mặt trời duy nhất và 0 từ cấm", () => {
    expect(TIET_KHI_24).toHaveLength(24);
    expect(new Set(TIET_KHI_24.map((t) => t.solar_longitude_deg)).size).toBe(24);
    expect(ELEMENTS).toHaveLength(5);
    expect(CAREER_ROLES).toHaveLength(6);
    for (const s of GREETING_0062_SOURCES) {
      expect(s.url).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
    }
  });

  it("chọn đúng tiết khí theo ngày và ghép tất định Tiết khí × Ngũ hành khuyết × Nghề × Tầng 8", () => {
    expect(resolveTermFromDate(new Date("2027-01-02T10:00:00+07:00")).term_vi).toBe("Đông Chí");
    expect(resolveTermFromDate(new Date("2027-02-06T10:00:00+07:00")).term_vi).toBe("Lập Xuân");

    const card = buildTietKhiGreetingCard({
      termVi: "Lập Xuân",
      missingElement: "Thổ",
      careerRole: "chu_dn",
      batteryStatus: "hao_pin_lech_nhip",
      batteryPct: 32,
      mirrorPresent: true,
    });
    expect(card.greeting_vi).toContain("Lập Xuân");
    expect(card.element_note_vi).toContain("lấn phần Thổ");
    expect(card.career_care_vi).toContain("giấc ngủ đêm qua");
    expect(card.tone).toBe("vermilion");
    expect(card.battery_badge_vi).toContain("32%");
    expect(card.battery_badge_vi).toContain("Tự Soi tại máy");
    expect(card.battery_advice_vi).toContain("3–7 ngày");
  });

  it("tự quay về Đông Chí khi ngày lỗi và không ném ngoại lệ với đầu vào lạ", () => {
    const card = buildTietKhiGreetingCard({
      date: "not-a-date",
      termVi: "không-tồn-tại",
      missingElement: "Uranium",
      careerRole: "unknown",
      batteryStatus: "nap_day",
      batteryPct: 140,
    });
    expect(card.term.term_vi).toBe("Đông Chí");
    expect(card.tone).toBe("jade");
    expect(card.battery_badge_vi).toContain("100%");
    expect(card.greeting_vi).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-/);
  });
});
