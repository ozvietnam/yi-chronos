import { describe, expect, it } from "vitest";
import { formatShareableReading } from "./nhanTuongShare.js";

const BASE_REPORT = {
  portrait_synthesis: {
    headline_vi: "Nội lực vững vàng: giữ nhịp nghỉ đều.",
    four_layers: [
      { layer: "Tâm & Hành", subtitle_vi: "Đòn bẩy cao nhất", summary_vi: "Giữ lời hứa mỗi ngày." },
    ],
    active_tiet_khi_khi_sac: { summary_vi: "Tiết Đông Chí: nghỉ sâu, dưỡng tĩnh." },
    seven_day_plan: [{ slot: "Ngày 1–2", action_vi: "Ngủ trước 23h." }],
  },
};

describe("formatShareableReading", () => {
  it("không chèn dòng đo giọng trống khi chưa đo và kèm liên kết đọc thử sạch", () => {
    const out = formatShareableReading(BASE_REPORT);
    expect(out).toContain("Bản đọc Nhân Tướng 4 tầng");
    expect(out).toContain("Tâm & Hành (Đòn bẩy cao nhất): Giữ lời hứa mỗi ngày.");
    expect(out).toContain("Tiết Đông Chí");
    expect(out).toContain("https://kinhdich.online");
    expect(out).not.toContain("Đo nhịp giọng tức thời");
    expect(out).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-/);
  });

  it("chèn đúng điểm Thanh (lực phát) & Âm (độ lắng) khi có kết quả đo giọng RAM", () => {
    const out = formatShareableReading(BASE_REPORT, { thanhScore: 82, amScore: 74 });
    expect(out).toContain("Đo nhịp giọng tức thời (không lưu âm): Thanh (lực phát) 82/100 · Âm (độ lắng) 74/100.");
    expect(out).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-/);
  });

  it("bỏ qua khi điểm Thanh và Âm đều bằng 0 (bộ đệm im lặng)", () => {
    const out = formatShareableReading(BASE_REPORT, { thanhScore: 0, amScore: 0 });
    expect(out).not.toContain("Đo nhịp giọng tức thời");
  });
});
