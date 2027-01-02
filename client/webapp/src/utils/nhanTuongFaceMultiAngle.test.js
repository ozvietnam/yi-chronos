import { describe, expect, it } from "vitest";
import {
  SCAN_HEIGHT,
  SCAN_TICK_COUNT,
  SCAN_WIDTH,
  SKIP_AFTER_MS,
  analyzeFaceFrame128x160,
  buildMultiAngleInsight,
  createScanStateMachine,
} from "./nhanTuongFaceMultiAngle.js";

function makeSyntheticFrame({ bright = 140, leftBias = 0, topBias = 0 } = {}) {
  const data = new Uint8ClampedArray(SCAN_WIDTH * SCAN_HEIGHT * 4);
  for (let y = 0; y < SCAN_HEIGHT; y += 1) {
    for (let x = 0; x < SCAN_WIDTH; x += 1) {
      const idx = (y * SCAN_WIDTH + x) * 4;
      const lr = x >= SCAN_WIDTH / 2 ? leftBias : -leftBias;
      const ud = y < SCAN_HEIGHT / 2 ? topBias : -topBias;
      const v = Math.max(0, Math.min(255, Math.round(bright + lr + ud)));
      data[idx] = v;
      data[idx + 1] = v;
      data[idx + 2] = v;
      data[idx + 3] = 255;
    }
  }
  return { width: SCAN_WIDTH, height: SCAN_HEIGHT, data };
}

describe("nhanTuongFaceMultiAngle (decisions/0064)", () => {
  it("xóa sạch pixel về 0 ngay sau khi phân tích 1 khung hình 128×160", () => {
    const frame = makeSyntheticFrame({ bright: 130 });
    expect(frame.data[0]).toBe(130);
    const metrics = analyzeFaceFrame128x160(frame);
    expect(metrics.valid).toBe(true);
    expect(metrics.centered).toBe(true);
    // Kiểm tra toàn bộ pixel bị xóa về 0
    let nonZero = 0;
    for (let i = 0; i < frame.data.length; i += 1) {
      if (frame.data[i] !== 0) nonZero += 1;
    }
    expect(nonZero).toBe(0);
  });

  it("chạy trọn 4 góc xoay + 32 vạch sáng (thẳng -> trái -> phải -> ngẩng) và hỗ trợ bỏ qua sau 5 giây", () => {
    const sm = createScanStateMachine({ skipAfterMs: SKIP_AFTER_MS });
    let snap = sm.start(0);
    expect(snap.currentStep.id).toBe("front");
    expect(snap.tickStates).toHaveLength(SCAN_TICK_COUNT);
    expect(snap.canSkipCurrent).toBe(false);

    // Chưa đủ 5s chưa mở nút bỏ qua
    snap = sm.ingestFrame({ valid: false, yaw: 0, pitch: 0, brightness: 10, sharpness: 0, centered: false }, 2000);
    expect(snap.canSkipCurrent).toBe(false);
    // Đủ 5s mở nút bỏ qua
    snap = sm.ingestFrame({ valid: false, yaw: 0, pitch: 0, brightness: 10, sharpness: 0, centered: false }, 5100);
    expect(snap.canSkipCurrent).toBe(true);

    // 2 khung hợp lệ khóa góc 1 (front)
    const frontM = { valid: true, yaw: 0.01, pitch: 0.0, brightness: 130, sharpness: 40, centered: true };
    sm.ingestFrame(frontM, 5200);
    snap = sm.ingestFrame(frontM, 5310);
    expect(snap.currentStep.id).toBe("left");

    // 2 khung yaw <= -0.14 khóa góc 2 (left)
    const leftM = { valid: true, yaw: -0.2, pitch: 0.0, brightness: 125, sharpness: 35, centered: true };
    sm.ingestFrame(leftM, 5420);
    snap = sm.ingestFrame(leftM, 5530);
    expect(snap.currentStep.id).toBe("right");

    // 2 khung yaw >= +0.14 khóa góc 3 (right)
    const rightM = { valid: true, yaw: 0.22, pitch: 0.0, brightness: 128, sharpness: 38, centered: true };
    sm.ingestFrame(rightM, 5640);
    snap = sm.ingestFrame(rightM, 5750);
    expect(snap.currentStep.id).toBe("up");

    // Thử bỏ qua góc 4 -> hoàn tất 4/4
    snap = sm.skipCurrentAngle(10800);
    expect(snap.done).toBe(true);
    expect(snap.doneCount).toBe(4);
    expect(snap.summary.anglesCompleted).toBe(3);
    expect(snap.summary.skippedAngles).toEqual(["up"]);
    expect(snap.summary.zeroBytesRetained).toBe(true);

    // Kiểm tra báo cáo 3 tầng Ngũ Nhạc 3 chiều + Băng Giám sạch từ cấm UI
    const insight = buildMultiAngleInsight(snap.summary);
    expect(insight.tiers).toHaveLength(3);
    expect(insight.layer8Payload.schema).toBe("nt-layer8-v1");
    expect(insight.layer8Payload.mirror_present).toBe(true);
    const joined = [insight.headline_vi, ...insight.tiers.map((t) => `${t.label} ${t.text}`)].join(" ");
    expect(joined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/i);
  });

  it("phát hiện độ lệch trái/phải (yaw) và ngẩng nhẹ (pitch) trên khung tổng hợp", () => {
    const leftBright = analyzeFaceFrame128x160(makeSyntheticFrame({ bright: 120, leftBias: -45 }));
    const rightBright = analyzeFaceFrame128x160(makeSyntheticFrame({ bright: 120, leftBias: 45 }));
    const upBright = analyzeFaceFrame128x160(makeSyntheticFrame({ bright: 120, topBias: 35 }));
    expect(leftBright.yaw).toBeLessThanOrEqual(-0.14);
    expect(rightBright.yaw).toBeGreaterThanOrEqual(0.14);
    expect(upBright.pitch).toBeGreaterThanOrEqual(0.09);
  });

  it("P2-1: nền tối quanh khung (luma < 28) không làm nổ trọng tâm khuôn mặt ở chính giữa", () => {
    const data = new Uint8ClampedArray(SCAN_WIDTH * SCAN_HEIGHT * 4);
    for (let y = 0; y < SCAN_HEIGHT; y += 1) {
      for (let x = 0; x < SCAN_WIDTH; x += 1) {
        const idx = (y * SCAN_WIDTH + x) * 4;
        const inFace = x >= 42 && x < 86 && y >= 48 && y < 112;
        const v = inFace ? 140 : 10; // nền rất tối xung quanh
        data[idx] = v;
        data[idx + 1] = v;
        data[idx + 2] = v;
        data[idx + 3] = 255;
      }
    }
    const m = analyzeFaceFrame128x160({ width: SCAN_WIDTH, height: SCAN_HEIGHT, data });
    expect(m.valid).toBe(true);
    expect(m.centered).toBe(true);
    expect(Math.abs(m.yaw)).toBeLessThan(0.05);
    expect(Math.abs(m.pitch)).toBeLessThan(0.05);
  });
});
