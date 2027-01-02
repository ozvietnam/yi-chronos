import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import {
  EYE_SHEN_MODES,
  EYE_SHEN_PILLAR_KEYS,
  MULTI_FRAME_CONFIDENCE_CAP,
  SINGLE_IMAGE_CONFIDENCE_CAP,
  analyzeEyeShen,
  extractEyeMetricsFromBlendshapes,
  zeroizeEyeShenInput,
} from "./nhanTuongEyeShenAnalyzer.js";

const __dirname = dirname(fileURLToPath(import.meta.url));
const SOURCE_PATH = join(__dirname, "nhanTuongEyeShenAnalyzer.js");

const FULL_CLEAR_STATIC_INPUT = {
  leftEyeOpenness: 0.78,
  rightEyeOpenness: 0.77,
  lidTension: 0.08,
  scleraContrast: 0.85,
  eyeHighlightClarity: 0.88,
  leftEyeBrightness: 0.65,
  rightEyeBrightness: 0.64,
  mouthSmileLeft: 0.68,
  mouthSmileRight: 0.66,
  cheekSquintLeft: 0.56,
  cheekSquintRight: 0.54,
  browFurrow: 0.04,
};

const BANNED_JUDGMENT_WORDS = [
  "tiểu" + " nhân",
  "gian" + " tà",
  "đoản" + " mệnh",
  "hung" + " tướng",
  "mệnh" + " xấu",
  "bất" + " lương",
];

describe("nhanTuongEyeShenAnalyzer — tách cứng ảnh tĩnh và đa khung động", () => {
  it("khóa cứng trần 65% cho single_image_static ngay cả khi truyền kèm dữ liệu động", () => {
    const res = analyzeEyeShen({
      mode: EYE_SHEN_MODES.SINGLE_IMAGE,
      ...FULL_CLEAR_STATIC_INPUT,
      gazeOffsets: new Float32Array(20).fill(0.02),
      blinkTimestampsMs: [1000, 4500, 8200, 12000],
      durationMs: 15000,
      frameCount: 24,
    });

    expect(res.mode).toBe("single_image_static");
    expect(res.modeLabelVi).toBe("Ảnh tĩnh · trần 65%");
    expect(res.confidenceCapPct).toBe(SINGLE_IMAGE_CONFIDENCE_CAP);
    expect(res.confidencePct).toBeLessThanOrEqual(65);
    expect(res.confidencePct).toBe(65);
    expect(res.pillars.map((p) => p.key)).toEqual(EYE_SHEN_PILLAR_KEYS);

    const dinhQuang = res.pillars[0];
    expect(dinhQuang.measured).toBe(false);
    expect(dinhQuang.score).toBeNull();
    expect(dinhQuang.statusLabelVi).toBe("Cần đa khung");
    expect(res.limitationNoteVi).toContain("65%");
    expect(res.limitationNoteVi).toContain("nhịp chớp");
  });

  it("mở khóa trần 100% cho multi_frame_dynamic khi đủ dữ kiện động", () => {
    const res = analyzeEyeShen({
      mode: EYE_SHEN_MODES.MULTI_FRAME,
      ...FULL_CLEAR_STATIC_INPUT,
      gazeOffsets: new Float32Array(18).fill(0.03),
      blinkTimestampsMs: [1500, 5000, 8800, 12500],
      durationMs: 15000,
      frameCount: 18,
    });

    expect(res.mode).toBe("multi_frame_dynamic");
    expect(res.modeLabelVi).toBe("Đa khung động");
    expect(res.confidenceCapPct).toBe(MULTI_FRAME_CONFIDENCE_CAP);
    expect(res.confidencePct).toBe(100);
    expect(res.measuredCount).toBe(4);
    expect(res.pillars[0].measured).toBe(true);
    expect(res.pillars[0].score).toBeGreaterThanOrEqual(85);
    expect(res.contrastPairs).toHaveLength(4);
    for (const p of res.pillars) {
      expect(p.causalDetailVi.length).toBeGreaterThanOrEqual(180);
      expect(p.breathTip60sVi.length).toBeGreaterThan(20);
      expect(p.sourceBookVi.length).toBeGreaterThan(0);
      expect(p.sourceQuoteZh.length).toBeGreaterThan(0);
    }
    expect(JSON.stringify(res)).not.toMatch(/card-nt-|https?:\/\//i);
  });

  it("mặc định an toàn về single_image_static nếu thiếu mode hoặc truyền mode lạ", () => {
    const res = analyzeEyeShen({ mode: "unknown_mode", ...FULL_CLEAR_STATIC_INPUT });
    expect(res.mode).toBe("single_image_static");
    expect(res.confidenceCapPct).toBe(65);
    expect(res.confidencePct).toBeLessThanOrEqual(65);
  });

  it("phân biệt rõ nụ cười hòa khí Duchenne và cười hơi gượng tạm thời", () => {
    const genuine = analyzeEyeShen({
      mode: EYE_SHEN_MODES.SINGLE_IMAGE,
      ...FULL_CLEAR_STATIC_INPUT,
    });
    const forced = analyzeEyeShen({
      mode: EYE_SHEN_MODES.SINGLE_IMAGE,
      ...FULL_CLEAR_STATIC_INPUT,
      mouthSmileLeft: 0.72,
      mouthSmileRight: 0.7,
      cheekSquintLeft: 0.08,
      cheekSquintRight: 0.06,
    });

    const genuineHoaKhi = genuine.pillars.find((p) => p.key === "hoa_khi");
    const forcedHoaKhi = forced.pillars.find((p) => p.key === "hoa_khi");
    expect(genuineHoaKhi.score).toBeGreaterThan(forcedHoaKhi.score);
    expect(genuineHoaKhi.statusLabelVi).toBe("Hòa khí đồng bộ");
    expect(forcedHoaKhi.statusLabelVi).toBe("Cười hơi gượng tạm");
    expect(forcedHoaKhi.observationVi).toContain("mỏi");
  });

  it("chọn đúng thẻ thận trọng khi status === 'rest' trên cả 4 trụ & để rỗng statementDetailVi khi thiếu dữ kiện", () => {
    const emptyStatic = analyzeEyeShen({ mode: EYE_SHEN_MODES.SINGLE_IMAGE });
    expect(emptyStatic.pillars[0].statementDetailVi.length).toBeGreaterThan(50);
    for (const key of ["tang_than", "thanh_minh", "hoa_khi"]) {
      const p = emptyStatic.pillars.find((x) => x.key === key);
      expect(p.status).toBe("needs_data");
      expect(p.statementDetailVi).toBe("");
    }

    const tiredDynamic = analyzeEyeShen({
      mode: EYE_SHEN_MODES.MULTI_FRAME,
      leftEyeOpenness: 0.25,
      rightEyeOpenness: 0.62,
      lidTension: 0.85,
      scleraContrast: 0.2,
      eyeHighlightClarity: 0.22,
      leftEyeBrightness: 0.2,
      rightEyeBrightness: 0.82,
      mouthSmileLeft: 0.72,
      mouthSmileRight: 0.7,
      cheekSquintLeft: 0.08,
      cheekSquintRight: 0.06,
      gazeOffsets: new Float32Array(12).fill(0.32),
      blinkTimestampsMs: [500, 1200, 1900, 2600, 3300, 4000, 4700, 5400],
      durationMs: 10000,
      frameCount: 12,
    });
    const byKey = Object.fromEntries(tiredDynamic.pillars.map((p) => [p.key, p]));
    expect(byKey.dinh_quang.status).toBe("rest");
    expect(byKey.dinh_quang.sourceBookVi).toBe("Tâm Tướng Thiên");
    expect(byKey.tang_than.status).toBe("rest");
    expect(byKey.tang_than.sourceBookVi).toMatch(/Ngũ Pháp Quan Mục|Luận Thần Lộ/);
    expect(byKey.thanh_minh.status).toBe("rest");
    expect(byKey.thanh_minh.sourceBookVi).toMatch(/Thần Tướng Toàn Biên|Luận Khí Sắc/);
    expect(byKey.hoa_khi.status).toBe("rest");
    expect(byKey.hoa_khi.sourceBookVi).toBe("Băng Giám · Tình Thái");
  });

  it("chuyển đổi được mảng 52 điểm cơ mặt và xóa sạch bộ đệm qua zeroizeEyeShenInput", () => {
    const names = [
      "eyeBlinkLeft",
      "eyeBlinkRight",
      "mouthSmileLeft",
      "mouthSmileRight",
      "cheekSquintLeft",
      "cheekSquintRight",
      "eyeSquintLeft",
      "eyeSquintRight",
      "browDownLeft",
      "browDownRight",
    ];
    const scores = new Float32Array([0.18, 0.2, 0.65, 0.64, 0.5, 0.48, 0.3, 0.28, 0.05, 0.04]);
    const metrics = extractEyeMetricsFromBlendshapes(scores, names);
    expect(metrics.leftEyeOpenness).toBeCloseTo(0.82, 2);
    expect(metrics.mouthSmileLeft).toBeCloseTo(0.65, 2);
    expect(metrics.cheekSquintRight).toBeCloseTo(0.48, 2);

    const mutableInput = {
      mode: EYE_SHEN_MODES.MULTI_FRAME,
      ...metrics,
      gazeOffsets: new Float32Array([0.1, 0.2, 0.15]),
      blinkTimestampsMs: [1200, 4000],
      blendshapeScores: scores,
      frameCount: 12,
    };
    const out = zeroizeEyeShenInput(mutableInput);
    expect(out).toEqual({ zeroized: true });
    expect(mutableInput.gazeOffsets.every((v) => v === 0)).toBe(true);
    expect(mutableInput.blinkTimestampsMs.length).toBe(0);
    expect(mutableInput.blendshapeScores.every((v) => v === 0)).toBe(true);
    expect(mutableInput.leftEyeOpenness).toBe(0);
    expect(mutableInput.frameCount).toBe(0);
  });

  it("sạch hoàn toàn nhãn miệt thị, phán xét đạo đức, mạng ngoài và từ nội bộ cấm", () => {
    const samples = [
      analyzeEyeShen({ mode: EYE_SHEN_MODES.SINGLE_IMAGE }),
      analyzeEyeShen({
        mode: EYE_SHEN_MODES.SINGLE_IMAGE,
        leftEyeOpenness: 0.2,
        rightEyeOpenness: 0.55,
        lidTension: 0.9,
        scleraContrast: 0.15,
        eyeHighlightClarity: 0.2,
        leftEyeBrightness: 0.2,
        rightEyeBrightness: 0.85,
        mouthSmileLeft: 0.8,
        mouthSmileRight: 0.5,
        cheekSquintLeft: 0.02,
        cheekSquintRight: 0.02,
        browFurrow: 0.9,
      }),
      analyzeEyeShen({
        mode: EYE_SHEN_MODES.MULTI_FRAME,
        ...FULL_CLEAR_STATIC_INPUT,
        gazeOffsets: new Float32Array(12).fill(0.32),
        blinkTimestampsMs: [500, 1200, 1900, 2600, 3300, 4000, 4700, 5400],
        durationMs: 10000,
        frameCount: 12,
      }),
    ];

    for (const sample of samples) {
      const serialized = JSON.stringify(sample).toLowerCase();
      for (const banned of BANNED_JUDGMENT_WORDS) {
        expect(serialized).not.toContain(banned);
      }
    }

    const src = readFileSync(SOURCE_PATH, "utf-8");
    const lowerSrc = src.toLowerCase();
    for (const banned of BANNED_JUDGMENT_WORDS) {
      expect(lowerSrc).not.toContain(banned);
    }
    for (const forbidden of [
      "ht" + "tp://",
      "ht" + "tps://",
      "fe" + "tch(",
      "local" + "Storage",
      "session" + "Storage",
      "t" + "_now",
      "t" + "_0",
      "Iron" + " Rule",
      "Zero" + "-Storage",
      "P" + "II",
      "FA" + "CS",
      "Cheiro" + "gnomy",
      "AD" + "R-",
      "card-" + "nt-",
    ]) {
      expect(src).not.toContain(forbidden);
    }
  });
});
