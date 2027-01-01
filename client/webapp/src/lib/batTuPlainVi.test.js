import { describe, expect, it } from "vitest";
import MAU from "../components/__fixtures__/batTuMau.json";
import {
  CACH_CUC_DUAL_METAPHOR_VI,
  DAY_MASTER_METAPHOR_VI,
  DUNG_THAN_PLAIN_LABELS,
  THAP_THAN_PLAIN_VI,
  buildPlainBatTuSummary,
  cachCucDualMetaphor,
  computeFiveAxisPlainSpectrum,
  plainBalanceLine,
  plainThapThan,
  plainThapThanHint,
} from "./batTuPlainVi.js";

describe("batTuPlainVi (ADR-0052 Tầng 1 đời thường)", () => {
  it("bao phủ đủ 10 thiên can và 10 thập thần cùng các biến thể chính tả", () => {
    const stems = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
    for (const s of stems) {
      expect(DAY_MASTER_METAPHOR_VI[s], s).toBeTruthy();
      expect(DAY_MASTER_METAPHOR_VI[s].length, s).toBeGreaterThan(15);
    }
    const tts = [
      "Tỷ Kiên", "Tỉ Kiên", "Kiếp Tài", "Thực Thần", "Thương Quan",
      "Chính Tài", "Thiên Tài", "Chính Quan", "Thất Sát", "Thiên Quan",
      "Chính Ấn", "Thiên Ấn", "Kiêu Thần", "Bản thân", "Nhật Chủ",
    ];
    for (const t of tts) {
      expect(THAP_THAN_PLAIN_VI[t], t).toBeTruthy();
      expect(plainThapThan(t)).not.toBe(t);
      expect(plainThapThanHint(t).length).toBeGreaterThan(10);
    }
  });

  it("tính phổ 5 trục từ fixture thật có tổng đúng 100% và không chứa mã máy", () => {
    const spectrum = computeFiveAxisPlainSpectrum(MAU.bat_tu_state);
    expect(spectrum).toHaveLength(5);
    expect(spectrum.reduce((sum, x) => sum + x.percent, 0)).toBe(100);
    for (const item of spectrum) {
      expect(item.percent).toBeGreaterThanOrEqual(0);
      expect(item.label).not.toMatch(/[a-z0-9]+_[a-z0-9]+/);
    }
  });

  it("fallback sang counts ngũ hành khi thiếu do_theo_nhom và chặn NaN/Infinity/số âm", () => {
    const fallback = computeFiveAxisPlainSpectrum({
      tu_tru: { day_master: { element: "mộc" } },
      ngu_hanh: { counts: { mộc: 2, hỏa: 1, thổ: 3, kim: 0, thủy: 1 } },
    });
    expect(fallback).toHaveLength(5);
    expect(fallback.reduce((sum, x) => sum + x.percent, 0)).toBe(100);

    const broken = computeFiveAxisPlainSpectrum({
      tu_tru: { day_master: { element: "hỏa" } },
      ngu_hanh: {
        day_master_assessment: {
          do_theo_nhom: { ti_kiep: Number.NaN, an: Infinity, thuc_thuong: -5, tai: "bad", quan_sat: 0 },
        },
      },
    });
    expect(broken).toEqual([]);
  });

  it("buildPlainBatTuSummary đặt nhãn đời thường trước, không đoán vận và không lộ tên sách hiện đại", () => {
    const s = buildPlainBatTuSummary(MAU.bat_tu_state);
    expect(s).not.toBeNull();
    expect(s.headline).toContain("Kỷ");
    expect(s.metaphor).toBe(DAY_MASTER_METAPHOR_VI["Kỷ"]);
    expect(s.spectrum.reduce((sum, x) => sum + x.percent, 0)).toBe(100);
    expect(s.elementSummary.map((e) => e.title)).toEqual([
      DUNG_THAN_PLAIN_LABELS.dung.title,
      DUNG_THAN_PLAIN_LABELS.hy.title,
      DUNG_THAN_PLAIN_LABELS.ky.title,
    ]);
    expect(s.classicalGlossary.length).toBeGreaterThan(0);

    const joined = JSON.stringify(s);
    expect(joined).not.toMatch(/Thiệu Vĩ Hoa|Xuân Cang|Nguyễn Văn Mậu|Dự đoán theo Tứ trụ/i);
    expect(joined).not.toMatch(/giàu sang|nghèo khổ|đại phú|yểu mệnh|phát tài/i);
  });

  it("plainBalanceLine mô tả trung tính cho vùng giữa, vượng, nhược, kẹp biên [0,100] và bỏ qua NaN", () => {
    expect(plainBalanceLine({ khoang_giua: true, ty_le_phe_minh: 50.3 })).toContain("khoảng 50%");
    expect(plainBalanceLine({ strength_tag: "strong", ty_le_phe_minh: 62.0 })).toContain("khoảng 62%");
    expect(plainBalanceLine({ strength_tag: "weak", ty_le_phe_minh: 28.5 })).toContain("khoảng 29%");
    expect(plainBalanceLine({ strength_tag: "weak", ty_le_phe_minh: -5 })).toContain("khoảng 0%");
    expect(plainBalanceLine({ strength_tag: "strong", ty_le_phe_minh: 105 })).toContain("khoảng 100%");
    expect(plainBalanceLine({ ty_le_phe_minh: Number.NaN })).toBe("");
  });

  it("CACH_CUC_DUAL_METAPHOR_VI và cachCucDualMetaphor bao phủ đủ 10 cách phổ thông + biến thể, sạch ẩn dụ phong kiến", () => {
    const backendLabels = [
      "Chính Quan cách (正官格)",
      "Thất Sát cách (七殺格)",
      "Chính Tài cách (正財格)",
      "Thiên Tài cách (偏財格)",
      "Thực Thần cách (食神格)",
      "Thương Quan cách (傷官格)",
      "Chính Ấn cách (正印格)",
      "Thiên Ấn cách (偏印格)",
      "Kiến Lộc cách (建祿格)",
      "Kình Dương cách (羊刃格)",
      "Nguyệt Nhẫn cách",
      "Dương Nhẫn cách",
    ];
    for (const label of backendLabels) {
      const m = cachCucDualMetaphor(label);
      expect(m, label).not.toBeNull();
      expect(m.plainTitle.length, label).toBeGreaterThan(8);
      expect(m.nature.length, label).toBeGreaterThan(10);
      expect(m.modern.length, label).toBeGreaterThan(10);
      expect(m.cue.length, label).toBeGreaterThan(10);
    }

    const joined = JSON.stringify(CACH_CUC_DUAL_METAPHOR_VI);
    expect(joined).not.toMatch(/quan lại|vua chúa|phong kiến|thái giám|quân thần|nô tì|hầu tước|công khanh/i);
    expect(joined).not.toMatch(/giàu sang|nghèo khổ|đại phú|đại quý|yểu mệnh|phát tài|mệnh tốt|mệnh xấu/i);
    expect(joined).not.toMatch(/Thiệu Vĩ Hoa|Xuân Cang|Dự đoán theo Tứ trụ/i);

    expect(cachCucDualMetaphor(MAU.bat_tu_state.cach_cuc.cach_name)?.key).toBe("Thất Sát");
    expect(cachCucDualMetaphor("Kình Dương cách (羊刃格)")?.key).toBe("Kình Dương");
    expect(cachCucDualMetaphor("")).toBeNull();
    expect(cachCucDualMetaphor(null)).toBeNull();
    expect(cachCucDualMetaphor("Cách chưa biết")).toBeNull();
  });
});
