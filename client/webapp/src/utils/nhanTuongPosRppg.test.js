import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import {
  POS_DEFAULTS,
  POS_DISCLAIMER_VI,
  createPosRppgCollector,
} from "./nhanTuongPosRppg.js";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE_TEXT = readFileSync(resolve(HERE, "nhanTuongPosRppg.js"), "utf8");

describe("nhanTuongPosRppg (decisions/0068 — POS-rPPG phi y tế)", () => {
  it("khóa cứng trên 1 ảnh tĩnh (single_image_static) ở cả pushSample và estimate", () => {
    const c1 = createPosRppgCollector();
    const accepted = c1.pushSample({
      r: 182,
      g: 141,
      b: 118,
      timestampMs: 1000,
      mode: "single_image_static",
    });
    expect(accepted).toBe(false);
    expect(c1.getBufferState().staticLocked).toBe(true);
    expect(c1.getBufferState().frameCount).toBe(0);

    const res1 = c1.estimate();
    expect(res1.ok).toBe(false);
    expect(res1.reason).toBe("can_da_khung_dong");
    expect(res1.bpmEstimate).toBeNull();
    expect(res1.disclaimerVi).toBe(POS_DISCLAIMER_VI);

    const c2 = createPosRppgCollector();
    for (let i = 0; i < 150; i += 1) {
      c2.pushSample({
        r: 180 + Math.sin(i * 0.2),
        g: 140 + Math.sin(i * 0.2),
        b: 115 + Math.sin(i * 0.2),
        timestampMs: i * (1000 / 30),
      });
    }
    const res2 = c2.estimate({ mode: "single_image_static" });
    expect(res2.ok).toBe(false);
    expect(res2.reason).toBe("can_da_khung_dong");
    expect(res2.bpmEstimate).toBeNull();
    expect(res2.disclaimerVi).toBe(POS_DISCLAIMER_VI);
  });

  it("khóa cứng khi chuỗi chưa đủ minFrames (<90 khung) hoặc chưa đủ minDurationMs (<3000ms)", () => {
    const shortFrames = createPosRppgCollector();
    for (let i = 0; i < POS_DEFAULTS.minFrames - 1; i += 1) {
      shortFrames.pushSample({
        r: 180,
        g: 140,
        b: 115,
        timestampMs: i * 40,
      });
    }
    const rFrames = shortFrames.estimate();
    expect(rFrames.ok).toBe(false);
    expect(rFrames.reason).toBe("can_da_khung_dong");
    expect(rFrames.bpmEstimate).toBeNull();
    expect(rFrames.frameCount).toBe(89);
    expect(rFrames.disclaimerVi).toBe(POS_DISCLAIMER_VI);

    const shortDuration = createPosRppgCollector();
    for (let i = 0; i < 100; i += 1) {
      shortDuration.pushSample({
        r: 180,
        g: 140,
        b: 115,
        timestampMs: i * 20, // 1980ms < 3000ms
      });
    }
    const rDur = shortDuration.estimate();
    expect(rDur.ok).toBe(false);
    expect(rDur.reason).toBe("can_da_khung_dong");
    expect(rDur.bpmEstimate).toBeNull();
    expect(rDur.durationMs).toBeLessThan(3000);
    expect(rDur.disclaimerVi).toBe(POS_DISCLAIMER_VI);
  });

  it("ước lượng tín hiệu sin tổng hợp ~72 nhịp/phút (1.2 Hz, 150 khung / 5s @30fps) có nhiễu ánh sáng chung trong khoảng [68, 76]", () => {
    const collector = createPosRppgCollector();
    const fps = 30;
    const totalFrames = 150;
    const targetHz = 1.2; // 72 nhịp/phút
    const tBase = 1_700_000_000_000;

    for (let i = 0; i < totalFrames; i += 1) {
      const tSec = i / fps;
      const pulse = Math.sin(2 * Math.PI * targetHz * tSec);
      // Nhiễu ánh sáng chung mạnh hơn biên độ mạch (kết hợp tần số thấp & tần số cao)
      const lightingFactor =
        1 +
        0.08 * Math.sin(2 * Math.PI * 0.3 * tSec) +
        0.05 * Math.sin(2 * Math.PI * 2.1 * tSec);
      // Mô phỏng sắc tố da thực tế: kênh G hấp thụ hemoglobin mạnh nhất.
      const r = (180 + 0.6 * pulse) * lightingFactor;
      const g = (140 + 1.5 * pulse) * lightingFactor;
      const b = (115 + 0.5 * pulse) * lightingFactor;
      collector.pushSample({
        r,
        g,
        b,
        timestampMs: tBase + tSec * 1000,
      });
    }

    const res = collector.estimate();
    expect(res.ok).toBe(true);
    expect(res.reason).toBe("ok");
    expect(res.bpmEstimate).toBeGreaterThanOrEqual(68);
    expect(res.bpmEstimate).toBeLessThanOrEqual(76);
    expect(res.confidence).toBeGreaterThan(0.5);
    expect(res.rhythmBandVi).toBe("Nhịp êm ổn định");
    expect(res.frameCount).toBe(150);
    expect(res.durationMs).toBeGreaterThanOrEqual(4900);
    expect(res.disclaimerVi).toBe(POS_DISCLAIMER_VI);
  });

  it("zeroize() xóa sạch toàn bộ bộ đệm RGB/timestamp về 0 và chặn pushSample sau khi đã xóa trắng", () => {
    const collector = createPosRppgCollector({ maxFrames: 120 });
    for (let i = 0; i < 100; i += 1) {
      collector.pushSample({
        r: 175 + (i % 5),
        g: 138 + (i % 3),
        b: 112 + (i % 4),
        timestampMs: 5000 + i * 33,
      });
    }
    const before = collector.getBufferState();
    expect(before.disposed).toBe(false);
    expect(before.frameCount).toBe(100);
    expect(before.rSumAbs).toBeGreaterThan(0);
    expect(before.gSumAbs).toBeGreaterThan(0);
    expect(before.bSumAbs).toBeGreaterThan(0);
    expect(before.tsSumAbs).toBeGreaterThan(0);

    collector.zeroize();
    const after = collector.getBufferState();
    expect(collector.isDisposed()).toBe(true);
    expect(after.disposed).toBe(true);
    expect(after.frameCount).toBe(0);
    expect(after.rSumAbs).toBe(0);
    expect(after.gSumAbs).toBe(0);
    expect(after.bSumAbs).toBe(0);
    expect(after.tsSumAbs).toBe(0);

    const pushAfter = collector.pushSample({
      r: 190,
      g: 145,
      b: 120,
      timestampMs: 99999,
    });
    expect(pushAfter).toBe(false);
    expect(collector.getBufferState().rSumAbs).toBe(0);
    expect(collector.getBufferState().tsSumAbs).toBe(0);

    const estAfter = collector.estimate();
    expect(estAfter.ok).toBe(false);
    expect(estAfter.reason).toBe("da_xoa_trang");
    expect(estAfter.bpmEstimate).toBeNull();
    expect(estAfter.disclaimerVi).toBe(POS_DISCLAIMER_VI);
  });

  it("không tạo BPM giả trên chuỗi phẳng hoàn toàn và từ chối giá trị không hợp lệ", () => {
    const collector = createPosRppgCollector();
    expect(collector.pushSample({ r: -1, g: 120, b: 100, timestampMs: 0 })).toBe(false);
    expect(collector.pushSample({ r: NaN, g: 120, b: 100, timestampMs: 10 })).toBe(false);
    expect(collector.pushSample({ r: 120, g: 120, b: 100, timestampMs: undefined })).toBe(false);

    for (let i = 0; i < 120; i += 1) {
      collector.pushSample({ r: 180, g: 140, b: 115, timestampMs: i * 40 });
    }
    const res = collector.estimate();
    expect(res.ok).toBe(false);
    expect(res.reason).toBe("tin_hieu_chua_du_ro");
    expect(res.bpmEstimate).toBeNull();
    expect(res.disclaimerVi).toBe(POS_DISCLAIMER_VI);
  });

  it("luôn kèm disclaimerVi phi y tế, 0 fetch/URL ngoài, 0 localStorage và 0 từ cấm UI", () => {
    expect(POS_DISCLAIMER_VI).toBe(
      "Chỉ số tham khảo thư giãn phi y tế tại máy — không dùng để chẩn đoán sức khỏe."
    );
    expect(SOURCE_TEXT).not.toMatch(/\bfetch\s*\(/);
    expect(SOURCE_TEXT).not.toMatch(/https?:\/\//i);
    expect(SOURCE_TEXT).not.toMatch(/\blocalStorage\b|\bsessionStorage\b/);
    expect(SOURCE_TEXT).not.toMatch(
      /t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/
    );
  });
});
