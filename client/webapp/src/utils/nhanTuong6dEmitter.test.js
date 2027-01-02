import { describe, expect, it } from "vitest";
import { buildNhanTuong6dFromStudio } from "./nhanTuong6dEmitter.js";
import { buildNhanTuong6dPayload, clearLocalMirrorSummary, loadLocalMirrorSummary, saveLocalMirrorSummary } from "./localMirrorBridge.js";

const FORBIDDEN_RE =
  /data:[a-z0-9.+-]+\/|;base64,|base64|embedding|landmark|faceprint|voiceprint|minutiae|blob:/i;

describe("nhanTuong6dEmitter (phi định danh 0-LLM từ Phòng Tự Soi)", () => {
  it("trả về null khi không có dữ kiện 3D/mắt/khí/tay/giọng thật", () => {
    expect(buildNhanTuong6dFromStudio()).toBeNull();
    expect(
      buildNhanTuong6dFromStudio({
        report: { tier1: { headline_vi: "Nhịp hiện tại khá ổn định." } },
        eyeShenAnalysis: {
          mode: "single_image_static",
          pillars: [
            { key: "dinh_quang", measured: false, score: null },
            { key: "tang_than", measured: false, score: null },
            { key: "thanh_minh", measured: false, score: null },
            { key: "hoa_khi", measured: false, score: null },
          ],
        },
        metrics18: null,
        manualPalmShape: "chua_ro",
        voiceTone: "chua_ro",
        ratio2d4d: "",
        solarTerm: "",
      }),
    ).toBeNull();
  });

  it("khóa trần 65% ở single_image_static, tắt rppg_calm_pct ngay cả khi có posRppg, bỏ an_duong_bright_pct khi available=false", () => {
    const out = buildNhanTuong6dFromStudio({
      report: {
        tier1: { headline_vi: "Nền năng lượng đang sáng rõ và cân bằng — rất hợp giữ nhịp đều." },
      },
      metrics18: {
        tam_dinh_3d: { thuong: 0.34, trung: 0.34, ha: 0.32, spread: 0.02 },
        can_xung_3d: { score: 87.4 },
        khi_sac_dong: { available: false, brightness: 210 },
      },
      eyeShenAnalysis: {
        mode: "multi_frame_dynamic", // thiếu input_mode xác nhận -> vẫn khóa single_image_static!
        pillars: [
          { key: "dinh_quang", measured: false, score: 92 },
          { key: "tang_than", measured: true, score: 82 },
          { key: "thanh_minh", measured: true, score: 54.34 },
          { key: "hoa_khi", measured: true, score: Number.NaN },
        ],
      },
      posRppg: { ok: true, bpmEstimate: 72, calmPct: 78 },
      manualPalmShape: "square",
      ratio2d4d: 0.96,
      voiceTone: "am_vung",
      solarTerm: "Tiểu Hàn",
    });

    expect(out).toEqual({
      cot_cach_3d: "Tam Đình 3D cân đối 34–34–32% · cân xứng 87/100",
      nhan_than_4d: {
        input_mode: "single_image_static",
        tang_than_pct: 65,
        thanh_minh_pct: 54.3,
      },
      khi_sac_tiet_khi: {
        solar_term: "Tiểu Hàn",
      },
      tay_am_3d: {
        hand_mode: "vuông vức",
        finger_ratio_band: "cân bằng",
        voice_tone_band: "ấm vững",
      },
      menh_tuong_anchor: "Nền năng lượng đang sáng rõ và cân bằng — rất hợp giữ nhịp đều.",
      duong_than_focus: "Bồi trụ Thanh Minh qua ánh sáng dịu buổi sáng",
    });
    expect(out.khi_sac_tiet_khi.an_duong_bright_pct).toBeUndefined();
    expect(out.khi_sac_tiet_khi.rppg_calm_pct).toBeUndefined();
    expect(FORBIDDEN_RE.test(JSON.stringify(out))).toBe(false);
  });

  it("chỉ điền an_duong_bright_pct (khóa <=65% ở ảnh tĩnh) khi khi_sac_dong.available === true", () => {
    const out = buildNhanTuong6dFromStudio({
      metrics18: {
        khi_sac_dong: { available: true, brightness: 204 }, // 204/255 ≈ 80% -> trần 65%
      },
      eyeShenAnalysis: {
        pillars: [{ key: "tang_than", measured: true, score: 60 }],
      },
    });
    expect(out.khi_sac_tiet_khi).toEqual({ an_duong_bright_pct: 65 });
    expect(out.nhan_than_4d).toEqual({
      input_mode: "single_image_static",
      tang_than_pct: 60,
    });
  });

  it("cấm NaN/Infinity/bool/PII/ảnh/base64 và vẫn khóa trần 65% khi chỉ có khi_sac_dong mà không có eyeShen", () => {
    const out = buildNhanTuong6dFromStudio({
      metrics18: {
        tam_dinh_3d: { thuong: Number.NaN, trung: 0.5, ha: 0.5 },
        can_xung_3d: { score: Number.POSITIVE_INFINITY },
        khi_sac_dong: { available: true, brightness: 220 },
      },
      eyeShenAnalysis: {
        pillars: [
          { key: "tang_than", measured: true, score: true },
          { key: "hoa_khi", measured: true, score: 150 },
        ],
      },
      posRppg: { ok: true, bpmEstimate: 70, calmPct: 80 },
      solarTerm: "data:image/png;base64,AAAA",
      report: { tier1: { headline_vi: "landmark embedding secret" } },
    });
    expect(out).toEqual({
      khi_sac_tiet_khi: { an_duong_bright_pct: 65 },
    });
    expect(FORBIDDEN_RE.test(JSON.stringify(out))).toBe(false);
  });

  it("chỉ mở multi_frame_dynamic & rppg_calm_pct khi có input_mode xác nhận VÀ posRppg hợp lệ, nối sạch qua localMirrorBridge", () => {
    clearLocalMirrorSummary();
    const missingRppg = buildNhanTuong6dFromStudio({
      input_mode: "multi_frame_dynamic",
      posRppg: { ok: false, bpmEstimate: null },
      eyeShenAnalysis: {
        pillars: [{ key: "dinh_quang", measured: true, score: 88 }],
      },
    });
    expect(missingRppg.nhan_than_4d).toEqual({
      input_mode: "single_image_static",
      dinh_quang_pct: 65,
    });

    const dynamic6d = buildNhanTuong6dFromStudio({
      input_mode: "multi_frame_dynamic",
      posRppg: { ok: true, bpmEstimate: 71, calmPct: 76.4 },
      metrics18: {
        tam_dinh_3d: { thuong: 0.33, trung: 0.34, ha: 0.33, spread: 0.01 },
        can_xung_3d: { score: 91 },
        khi_sac_dong: { available: true, brightness: 204 },
      },
      eyeShenAnalysis: {
        pillars: [
          { key: "dinh_quang", measured: true, score: 88 },
          { key: "tang_than", measured: true, score: 79 },
        ],
      },
      solarTerm: "Lập Xuân",
    });
    expect(dynamic6d.nhan_than_4d).toEqual({
      input_mode: "multi_frame_dynamic",
      dinh_quang_pct: 88,
      tang_than_pct: 79,
    });
    expect(dynamic6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 80,
      solar_term: "Lập Xuân",
      rppg_calm_pct: 76.4,
    });

    const saved = saveLocalMirrorSummary({
      generatedAt: "2027-01-02T00:00:00.000Z",
      tier1: { headline_vi: "Nhịp ổn định." },
      nhan_tuong_6d: dynamic6d,
    });
    expect(saved.schema).toBe("nt-local-mirror-v1");
    expect(buildNhanTuong6dPayload(loadLocalMirrorSummary())).toEqual(dynamic6d);
    clearLocalMirrorSummary();
  });

  it("không bịa rppg_calm_pct khi posRppg động không có trường calmPct, và bỏ ratio2d4d ngoài biên", () => {
    const out = buildNhanTuong6dFromStudio({
      input_mode: "multi_frame_dynamic",
      posRppg: { ok: true, bpmEstimate: 72 },
      ratio2d4d: 1.5,
      manualPalmShape: "philosophic",
      voiceTone: "nhanh_cang",
    });
    expect(out).toEqual({
      tay_am_3d: {
        hand_mode: "ngón rõ khớp",
        voice_tone_band: "nhanh căng",
      },
    });
    expect(out.khi_sac_tiet_khi).toBeUndefined();
  });
});
