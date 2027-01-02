import { describe, expect, it, vi } from "vitest";
import { createFaceMesh3dAdapter, isLocalAssetPath } from "./faceMesh3dAdapter.js";
import { computeTamTai3Phalanges } from "./hand3dAdapter.js";
import { analyzeEyeShen, zeroizeEyeShenInput } from "./nhanTuongEyeShenAnalyzer.js";
import { createPosRppgCollector } from "./nhanTuongPosRppg.js";
import { createNguHanhPhysicalMaterial, isAllowedBrandHex } from "./nguHanhPbrMaterials.js";
import { NGU_HANH_MATERIALS, buildAvatarGiftSpec } from "./nhanTuongAvatar3dGift.js";

describe("Tích hợp đầu–cuối decisions/0065 → 0068 SOTA 2027", () => {
  it("faceMesh3dAdapter ưu tiên GPU, tự lùi CPU khi GPU lỗi và khóa chặt %/?/# trong đường dẫn", async () => {
    expect(isLocalAssetPath("/models/mediapipe/face_landmarker.task?foo=1")).toBe(false);
    expect(isLocalAssetPath("/models/mediapipe/face_landmarker.task#x")).toBe(false);
    expect(isLocalAssetPath("/models/mediapipe/%2e%2e/secret.mjs")).toBe(false);

    const tried = [];
    const res = await createFaceMesh3dAdapter({
      detectWebGL: () => true,
      visionLoader: async () => ({
        FilesetResolver: { forVisionTasks: async () => ({}) },
        FaceLandmarker: {
          createFromOptions: async (_r, opts) => {
            tried.push(opts.baseOptions.delegate);
            if (opts.baseOptions.delegate === "GPU") throw new Error("gpu_unavailable");
            return { detectForVideo: () => null, close: vi.fn() };
          },
        },
      }),
    });
    expect(res.ok).toBe(true);
    expect(tried).toEqual(["GPU", "CPU"]);
    res.adapter.close();
  });

  it("hand3dAdapter tính tỷ lệ Tam tài 3 đốt ngón 3D bất biến dưới phép xoay/co giãn", () => {
    const mk = (scale = 1) => {
      const pts = Array.from({ length: 21 }, () => ({ x: 0, y: 0, z: 0 }));
      for (const base of [5, 9, 13, 17]) {
        pts[base] = { x: base * 0.01 * scale, y: 0, z: 0 };
        pts[base + 1] = { x: base * 0.01 * scale, y: 0.4 * scale, z: 0 };
        pts[base + 2] = { x: base * 0.01 * scale, y: 0.7 * scale, z: 0 };
        pts[base + 3] = { x: base * 0.01 * scale, y: 0.9 * scale, z: 0 };
      }
      return pts;
    };
    const r1 = computeTamTai3Phalanges(mk(1));
    const r2 = computeTamTai3Phalanges(mk(2.5));
    expect(r1.dominantTier).toBe("dia");
    expect(r1.mean.diaRatio).toBeCloseTo(0.4444, 3);
    expect(r2.mean).toEqual(r1.mean);
  });

  it("EyeShen nối vectơ Purkinje–Hirschberg, tách cứng trần 65% ảnh tĩnh và 100% đa khung động", () => {
    const purkinjeInput = {
      innerCorner: { x: 0.4, y: 0.5 },
      outerCorner: { x: 0.6, y: 0.5 },
      irisCenter: { x: 0.5, y: 0.5 },
      glintPoint: { x: 0.5, y: 0.5 },
    };
    const dyn = analyzeEyeShen({
      mode: "multi_frame_dynamic",
      gazeOffsets: [0.02, 0.03, 0.02],
      durationMs: 6000,
      blinkTimestampsMs: [1500, 4200],
      purkinjeInput,
    });
    const stat = analyzeEyeShen({
      mode: "single_image_static",
      gazeOffsets: [0.02, 0.03, 0.02],
      purkinjeInput,
    });
    expect(dyn.confidenceCapPct).toBe(100);
    expect(dyn.pillars.find((p) => p.key === "dinh_quang").score).toBeGreaterThan(80);
    expect(stat.confidenceCapPct).toBe(65);

    const eyeInput = { mode: "multi_frame_dynamic", purkinjeInput: { ...purkinjeInput, innerCorner: { ...purkinjeInput.innerCorner }, outerCorner: { ...purkinjeInput.outerCorner }, irisCenter: { ...purkinjeInput.irisCenter }, glintPoint: { ...purkinjeInput.glintPoint }, radius: 0.04 } };
    expect(zeroizeEyeShenInput(eyeInput)).toEqual({ zeroized: true });
    expect(eyeInput.purkinjeInput.innerCorner).toEqual({ x: 0, y: 0 });
    expect(eyeInput.purkinjeInput.outerCorner).toEqual({ x: 0, y: 0 });
    expect(eyeInput.purkinjeInput.irisCenter).toEqual({ x: 0, y: 0 });
    expect(eyeInput.purkinjeInput.glintPoint).toEqual({ x: 0, y: 0 });
    expect(eyeInput.purkinjeInput.radius).toBe(0);
  });

  it("POS-rPPG bao gồm đúng bin 2.80 Hz (P3-1) và PBR 5 hành sạch màu tím khớp AvatarGift", () => {
    const rppg = createPosRppgCollector();
    expect(rppg.estimate().reason).toBe("can_da_khung_dong");
    const fps = 30;
    const totalFrames = 180; // 6 giây @ 30 fps
    const targetHz = 2.8;
    for (let i = 0; i < totalFrames; i += 1) {
      const tSec = i / fps;
      const wave = Math.sin(2 * Math.PI * targetHz * tSec);
      rppg.pushSample({
        r: 160 + 1.0 * wave,
        g: 120 + 6.0 * wave,
        b: 100 + 0.5 * wave,
        timestampMs: tSec * 1000,
      });
    }
    const rppgRes = rppg.estimate();
    expect(rppgRes.ok).toBe(true);
    expect(rppgRes.bpmEstimate).toBe(168);
    expect(rppgRes.confidence).toBeGreaterThan(0.7);
    rppg.zeroize();
    expect(rppg.getBufferState()).toEqual({
      disposed: true,
      frameCount: 0,
      maxFrames: 300,
      staticLocked: false,
      rSumAbs: 0,
      gSumAbs: 0,
      bSumAbs: 0,
      tsSumAbs: 0,
    });

    for (const id of Object.keys(NGU_HANH_MATERIALS)) {
      const m = createNguHanhPhysicalMaterial(id, { lowPower: true });
      const spec = buildAvatarGiftSpec({ sourceMode: "single_image_static", element: id });
      expect(isAllowedBrandHex(spec.material.primary)).toBe(true);
      expect(m.userData.nguHanhId).toBe(id);
      m.dispose();
    }
  });
});
