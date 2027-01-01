import { describe, expect, it } from "vitest";
import {
  CARD_HEIGHT,
  CARD_WIDTH,
  drawMirrorCardToCanvas,
  sanitizeCardText,
  wrapCardLines,
} from "./nhanTuongCardPng.js";
import { buildThreeLayer2027Report } from "./nhanTuongLocalAnalyzer.js";

function makeFakeCtx() {
  const fills = [];
  return {
    fills,
    fillStyle: "",
    strokeStyle: "",
    lineWidth: 1,
    font: "",
    textBaseline: "top",
    measureText: (s) => ({ width: s.length * 10 }),
    fillRect: () => {},
    beginPath: () => {},
    moveTo: () => {},
    lineTo: () => {},
    quadraticCurveTo: () => {},
    closePath: () => {},
    fill: () => {},
    stroke: () => {},
    fillText: (text) => {
      fills.push(text);
    },
  };
}

describe("nhanTuongCardPng (100% cục bộ · không gửi ảnh đi)", () => {
  it("ngắt dòng an toàn và lọc sạch thuật ngữ kỹ thuật", () => {
    const fakeCtx = makeFakeCtx();
    const lines = wrapCardLines(
      fakeCtx,
      "Đây là một dòng tiếng Việt dài để kiểm tra tự động ngắt dòng vừa khung thẻ 2027",
      200,
      2,
    );
    expect(lines.length).toBeLessThanOrEqual(2);
    expect(lines[1]).toContain("…");
    expect(sanitizeCardText("t_now Iron Rule Zero-Storage PII FACS ADR-0057 card-nt-01")).toBe("");
  });

  it("vẽ đủ 3 tầng 2027 chuẩn 1080×1350 không rò từ cấm hay màu tím AI", () => {
    const rep = buildThreeLayer2027Report({
      sleepHours: 7.5,
      stressLevel: 2,
      postureSteady: true,
      voiceTone: "am_vung",
      manualPalmShape: "square",
      manualFpPattern: "whorl",
    });
    const fakeCanvas = { width: 0, height: 0 };
    const fakeCtx = makeFakeCtx();
    const ok = drawMirrorCardToCanvas(fakeCanvas, rep, { ctx: fakeCtx, dateLabel: "02/01/2027" });
    expect(ok).toBe(true);
    expect(fakeCanvas.width).toBe(CARD_WIDTH);
    expect(fakeCanvas.height).toBe(CARD_HEIGHT);

    const joined = fakeCtx.fills.join(" ");
    expect(joined).toContain("TẦNG 1");
    expect(joined).toContain("TẦNG 2");
    expect(joined).toContain("TẦNG 3");
    expect(joined).toContain("02/01/2027");
    expect(joined).toContain("kinhdich.online");
    expect(joined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|PII|FACS|ADR-|card-nt-/);
  });
});
