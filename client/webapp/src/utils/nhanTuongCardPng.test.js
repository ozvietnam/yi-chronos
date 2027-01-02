import { afterEach, describe, expect, it, vi } from "vitest";
import {
  CARD_HEIGHT,
  CARD_WIDTH,
  drawMirrorCardToCanvas,
  exportMirrorCardPng,
  sanitizeCardText,
  shareOrDownloadMirrorCardPng,
  wrapCardLines,
} from "./nhanTuongCardPng.js";
import { buildThreeLayer2027Report } from "./nhanTuongLocalAnalyzer.js";

function makeFakeCtx() {
  const fills = [];
  const textCalls = [];
  const strokeColors = [];
  const ctx = {
    fills,
    textCalls,
    strokeColors,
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
    stroke: () => {
      strokeColors.push(ctx.strokeStyle);
    },
    fillText: (text, x, y) => {
      fills.push(text);
      textCalls.push({ text, x, y, fillStyle: ctx.fillStyle });
    },
  };
  return ctx;
}

function makeSampleReport() {
  return buildThreeLayer2027Report({
    sleepHours: 7.5,
    stressLevel: 2,
    postureSteady: true,
    voiceTone: "am_vung",
    manualPalmShape: "square",
    manualFpPattern: "whorl",
  });
}

function installDomCanvasMock({ blob = new Blob(["png"], { type: "image/png" }), throwDraw = false } = {}) {
  const createdCanvas = {
    width: 0,
    height: 0,
    getContext: () => (throwDraw ? null : makeFakeCtx()),
    toBlob: (cb) => cb(blob),
  };
  const anchor = {
    href: "",
    download: "",
    click: vi.fn(),
    remove: vi.fn(),
  };
  const createObjectURL = vi.fn(() => "blob:mock-card-png");
  const revokeObjectURL = vi.fn();

  vi.stubGlobal("document", {
    createElement: (tag) => (tag === "canvas" ? createdCanvas : anchor),
    body: {
      appendChild: vi.fn(),
    },
  });
  vi.stubGlobal("URL", {
    createObjectURL,
    revokeObjectURL,
  });

  return { createdCanvas, anchor, createObjectURL, revokeObjectURL };
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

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

  it("vẽ đủ 3 tầng 2027 và 4 nhãn trạm chuẩn 1080×1350 không rò từ cấm hay màu tím AI", () => {
    const rep = makeSampleReport();
    const fakeCanvas = { width: 0, height: 0 };
    const fakeCtx = makeFakeCtx();
    const ok = drawMirrorCardToCanvas(fakeCanvas, rep, {
      ctx: fakeCtx,
      dateLabel: "02/01/2027",
      stationFlags: { face: true, palm: false, fp: true, voice: false },
    });
    expect(ok).toBe(true);
    expect(fakeCanvas.width).toBe(CARD_WIDTH);
    expect(fakeCanvas.height).toBe(CARD_HEIGHT);

    const joined = fakeCtx.fills.join(" ");
    expect(joined).toContain("TẦNG 1");
    expect(joined).toContain("TẦNG 2");
    expect(joined).toContain("TẦNG 3");
    expect(joined).toContain("02/01/2027");
    expect(joined).toContain("kinhdich.online");
    expect(joined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|PII|FACS|ADR-|card-nt-|data:image\/|data:audio\//i);

    // 4 nhãn trạm nằm sạch giữa header (116..134) và Tầng 1 (204)
    const stationLabels = ["Mặt", "Chỉ tay", "Vân tay", "Thanh âm"];
    const stationCalls = stationLabels.map((lbl) => fakeCtx.textCalls.find((c) => c.text === lbl));
    expect(stationCalls.every(Boolean)).toBe(true);
    for (const c of stationCalls) {
      expect(c.y).toBeGreaterThan(134);
      expect(c.y).toBeLessThan(204);
    }
    expect(stationCalls[0].fillStyle).toBe("#e8be5a");
    expect(stationCalls[1].fillStyle).toBe("rgba(240,230,213,0.45)");
    expect(stationCalls[2].fillStyle).toBe("#e8be5a");
    expect(stationCalls[3].fillStyle).toBe("rgba(240,230,213,0.45)");

    // Tương thích ngược khi không truyền options.stationFlags -> fallback report.stationsUsed
    const fakeCtxFallback = makeFakeCtx();
    drawMirrorCardToCanvas(
      { width: 0, height: 0 },
      { ...rep, stationsUsed: { face: false, palm: true, fp: false, voice: true } },
      { ctx: fakeCtxFallback },
    );
    expect(fakeCtxFallback.textCalls.find((c) => c.text === "Mặt")?.fillStyle).toBe("rgba(240,230,213,0.45)");
    expect(fakeCtxFallback.textCalls.find((c) => c.text === "Chỉ tay")?.fillStyle).toBe("#e8be5a");
    expect(fakeCtxFallback.textCalls.find((c) => c.text === "Vân tay")?.fillStyle).toBe("rgba(240,230,213,0.45)");
    expect(fakeCtxFallback.textCalls.find((c) => c.text === "Thanh âm")?.fillStyle).toBe("#e8be5a");

    // Fallback mảng stationsUsed (ví dụ caller cũ chưa chuyển sang object)
    const fakeCtxArray = makeFakeCtx();
    drawMirrorCardToCanvas(
      { width: 0, height: 0 },
      { ...rep, stationsUsed: ["face", "Vân tay"] },
      { ctx: fakeCtxArray },
    );
    expect(fakeCtxArray.textCalls.find((c) => c.text === "Mặt")?.fillStyle).toBe("#e8be5a");
    expect(fakeCtxArray.textCalls.find((c) => c.text === "Chỉ tay")?.fillStyle).toBe("rgba(240,230,213,0.45)");
    expect(fakeCtxArray.textCalls.find((c) => c.text === "Vân tay")?.fillStyle).toBe("#e8be5a");
    expect(fakeCtxArray.textCalls.find((c) => c.text === "Thanh âm")?.fillStyle).toBe("rgba(240,230,213,0.45)");

    // Fallback channelsUsed thật từ buildThreeLayer2027Report() khi không có stationFlags/stationsUsed
    const fakeCtxChannels = makeFakeCtx();
    drawMirrorCardToCanvas({ width: 0, height: 0 }, rep, { ctx: fakeCtxChannels });
    expect(fakeCtxChannels.textCalls.find((c) => c.text === "Mặt")?.fillStyle).toBe("rgba(240,230,213,0.45)");
    expect(fakeCtxChannels.textCalls.find((c) => c.text === "Chỉ tay")?.fillStyle).toBe("#e8be5a");
    expect(fakeCtxChannels.textCalls.find((c) => c.text === "Vân tay")?.fillStyle).toBe("#e8be5a");
    expect(fakeCtxChannels.textCalls.find((c) => c.text === "Thanh âm")?.fillStyle).toBe("#e8be5a");

    // Không chứa màu tím AI trong stroke/fill text
    const allColors = [
      ...fakeCtx.textCalls.map((c) => c.fillStyle),
      ...fakeCtx.strokeColors,
    ].join(" ");
    expect(allColors).not.toMatch(/purple|violet|indigo|#7c3aed|#8b5cf6|#a855f7|#9333ea/i);
  });

  it("shareOrDownloadMirrorCardPng trả mode=shared khi navigator hỗ trợ chia sẻ tệp PNG", async () => {
    const rep = makeSampleReport();
    const { createdCanvas, anchor } = installDomCanvasMock();
    const canShare = vi.fn(() => true);
    const share = vi.fn(async () => {});
    vi.stubGlobal("navigator", { canShare, share });

    const res = await shareOrDownloadMirrorCardPng(rep, "test-2027.png", {
      stationFlags: { face: true, palm: true, fp: false, voice: false },
    });

    expect(res).toEqual({ mode: "shared" });
    expect(canShare).toHaveBeenCalledTimes(1);
    expect(share).toHaveBeenCalledTimes(1);
    expect(share.mock.calls[0][0].title).toBe("Thẻ tự soi 2027");
    expect(share.mock.calls[0][0].files[0].name).toBe("test-2027.png");
    expect(anchor.click).not.toHaveBeenCalled();
    expect(createdCanvas.width).toBe(0);
    expect(createdCanvas.height).toBe(0);
  });

  it("shareOrDownloadMirrorCardPng trả mode=cancelled khi người dùng hủy (AbortError), không tải lặp", async () => {
    const rep = makeSampleReport();
    const { createdCanvas, anchor } = installDomCanvasMock();
    const abortErr = Object.assign(new Error("User cancelled"), { name: "AbortError" });
    vi.stubGlobal("navigator", {
      canShare: () => true,
      share: vi.fn(async () => {
        throw abortErr;
      }),
    });

    const res = await shareOrDownloadMirrorCardPng(rep, "test-cancel.png");

    expect(res).toEqual({ mode: "cancelled" });
    expect(anchor.click).not.toHaveBeenCalled();
    expect(createdCanvas.width).toBe(0);
    expect(createdCanvas.height).toBe(0);
  });

  it("shareOrDownloadMirrorCardPng fallback tải xuống (mode=downloaded) khi thiếu canShare hoặc share lỗi khác", async () => {
    const rep = makeSampleReport();
    const mock1 = installDomCanvasMock();
    vi.stubGlobal("navigator", {
      canShare: () => false,
      share: vi.fn(),
    });

    const res1 = await shareOrDownloadMirrorCardPng(rep, "desktop.png");
    expect(res1).toEqual({ mode: "downloaded" });
    expect(mock1.anchor.download).toBe("desktop.png");
    expect(mock1.anchor.click).toHaveBeenCalledTimes(1);
    expect(mock1.anchor.remove).toHaveBeenCalledTimes(1);
    expect(mock1.createdCanvas.width).toBe(0);
    expect(mock1.createdCanvas.height).toBe(0);

    const mock2 = installDomCanvasMock();
    vi.stubGlobal("navigator", {
      canShare: () => true,
      share: vi.fn(async () => {
        throw new Error("NotAllowedError");
      }),
    });

    const res2 = await shareOrDownloadMirrorCardPng(rep, "fallback.png");
    expect(res2).toEqual({ mode: "downloaded" });
    expect(mock2.anchor.click).toHaveBeenCalledTimes(1);
    expect(mock2.anchor.remove).toHaveBeenCalledTimes(1);
    expect(mock2.createdCanvas.width).toBe(0);
    expect(mock2.createdCanvas.height).toBe(0);
  });

  it("shareOrDownloadMirrorCardPng trả mode=failed khi lỗi canvas/blob và exportMirrorCardPng giữ Promise<boolean>", async () => {
    const rep = makeSampleReport();
    const mockNoBlob = installDomCanvasMock({ blob: null });
    expect(await shareOrDownloadMirrorCardPng(rep)).toEqual({ mode: "failed" });
    expect(mockNoBlob.createdCanvas.width).toBe(0);
    expect(mockNoBlob.createdCanvas.height).toBe(0);

    const mockNoCtx = installDomCanvasMock({ throwDraw: true });
    expect(await shareOrDownloadMirrorCardPng(rep)).toEqual({ mode: "failed" });
    expect(mockNoCtx.createdCanvas.width).toBe(0);
    expect(mockNoCtx.createdCanvas.height).toBe(0);

    const mockExport = installDomCanvasMock();
    const ok = await exportMirrorCardPng(rep, "compat.png");
    expect(ok).toBe(true);
    expect(mockExport.anchor.download).toBe("compat.png");
    expect(mockExport.anchor.click).toHaveBeenCalledTimes(1);
    expect(mockExport.anchor.remove).toHaveBeenCalledTimes(1);
    expect(mockExport.createdCanvas.width).toBe(0);
    expect(mockExport.createdCanvas.height).toBe(0);
  });
});
