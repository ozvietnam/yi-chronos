import { describe, expect, it } from "vitest";
import {
  DEFAULT_NGU_NHAC_POINTS,
  DEFAULT_PALM_BOX,
  DEFAULT_TAM_DINH_LINES,
  analyzeFaceCanvasPixels,
  analyzeFingerprintCanvasPixels,
  analyzePalmCanvasPixels,
  buildThreeLayer2027Report,
  computeNguNhacBalance,
  computeTamDinhRatios,
  zeroizeCanvasAndBuffer,
} from "./nhanTuongLocalAnalyzer.js";

function makeSyntheticImageData(width, height, fillFn) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const [r, g, b] = fillFn(x, y, width, height);
      const i = (y * width + x) * 4;
      data[i] = r;
      data[i + 1] = g;
      data[i + 2] = b;
      data[i + 3] = 255;
    }
  }
  return { data, width, height };
}

describe("nhanTuongLocalAnalyzer (100% cục bộ · 0 byte tải lên)", () => {
  it("tính đúng tỷ lệ Tam Đình cân đối và phát hiện chênh lệch", () => {
    const even = computeTamDinhRatios(DEFAULT_TAM_DINH_LINES);
    expect(even.thuong + even.trung + even.ha).toBeGreaterThanOrEqual(0.99);
    expect(even.spread).toBeLessThan(0.12);

    const skewed = computeTamDinhRatios({ hairline: 0.05, brow: 0.50, noseBase: 0.68, chin: 0.90 });
    expect(skewed.thuong).toBeGreaterThan(skewed.trung);
    expect(skewed.noteVi).toContain("trán");
  });

  it("cảnh báo méo mũi khi chụp cận cảnh (< 100 cm) trên Ngũ Nhạc", () => {
    const near = computeNguNhacBalance(DEFAULT_NGU_NHAC_POINTS, 30);
    expect(near.selfieDistorted).toBe(true);
    expect(near.noteVi).toContain("29–30%");

    const far = computeNguNhacBalance(DEFAULT_NGU_NHAC_POINTS, 150);
    expect(far.selfieDistorted).toBe(false);
  });

  it("phát hiện thiếu sáng và ánh sáng nghiêng trên bộ đệm pixel mặt cục bộ", () => {
    const dark = makeSyntheticImageData(60, 80, () => [40, 40, 40]);
    const resDark = analyzeFaceCanvasPixels(dark, DEFAULT_TAM_DINH_LINES, DEFAULT_NGU_NHAC_POINTS, 150);
    expect(resDark.hasPixels).toBe(true);
    expect(resDark.lighting.isLowLight).toBe(true);

    const uneven = makeSyntheticImageData(60, 80, (x, _y, w) => (x < w / 2 ? [200, 190, 180] : [70, 65, 60]));
    const resUneven = analyzeFaceCanvasPixels(uneven, DEFAULT_TAM_DINH_LINES, DEFAULT_NGU_NHAC_POINTS, 150);
    expect(resUneven.lighting.isUnevenLight).toBe(true);
  });

  it("ước lượng độ rõ nếp chỉ tay và nhóm vân tay vòm từ ảnh tổng hợp", () => {
    const crispPalm = makeSyntheticImageData(60, 80, (_x, y) => ((y % 4) < 2 ? [210, 190, 170] : [90, 70, 60]));
    const pRes = analyzePalmCanvasPixels(crispPalm, DEFAULT_PALM_BOX, "chua_ro");
    expect(pRes.clarity.level).toBe("ro");

    const archFp = makeSyntheticImageData(64, 64, (_x, y) => {
      const v = Math.sin(y * 0.9) > 0 ? 220 : 40;
      return [v, v, v];
    });
    const fpRes = analyzeFingerprintCanvasPixels(archFp);
    expect(fpRes.patternHint).toBe("arch");
  });

  it("xóa sạch toàn bộ byte pixel và thu gọn canvas về 0x0", () => {
    const img = makeSyntheticImageData(12, 12, () => [180, 120, 90]);
    let cleared = false;
    const fakeCtx = { clearRect: () => { cleared = true; } };
    const fakeCanvas = { width: 12, height: 12 };
    zeroizeCanvasAndBuffer(fakeCanvas, fakeCtx, img);
    expect(cleared).toBe(true);
    expect(fakeCanvas.width).toBe(0);
    expect(fakeCanvas.height).toBe(0);
    expect(img.data.every((b) => b === 0)).toBe(true);
  });

  it("xuất luận giải 3 tầng 2027 đúng thứ bậc 10/20/30/40 và sạch thuật ngữ cấm", () => {
    const rep = buildThreeLayer2027Report({
      sleepHours: 5.5,
      stressLevel: 4,
      postureSteady: false,
      manualPalmShape: "square",
      manualFpPattern: "loop",
      hasFaceManual: true,
    });
    expect(rep.zeroUploadConfirmed).toBe(true);
    expect(rep.tier2.principleVi).toBe("Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%)");
    expect(rep.tier3.habits).toHaveLength(3);
    const flat = JSON.stringify(rep);
    for (const forbidden of ["t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "FACS", "Cheirognomy", "ADR-"]) {
      expect(flat).not.toContain(forbidden);
    }
  });

  it("cá nhân hóa 3 bước thực hành và 4 tầng theo giọng nói, ánh sáng, góc máy và mẫu vân (<= 220 ký tự)", () => {
    const rushed = buildThreeLayer2027Report({
      sleepHours: 7.5,
      stressLevel: 2,
      postureSteady: true,
      voiceTone: "nhanh_cang",
      manualFpPattern: "whorl",
      faceResult: {
        tamDinh: { thuong: 0.33, trung: 0.34, ha: 0.33, noteVi: "Ba phần cân đối." },
        nguNhac: { selfieDistorted: true, noteVi: "Ảnh gần dễ làm rộng sống mũi." },
        lighting: { isLowLight: true, lightNoteVi: "Khung hình hơi tối." },
      },
    });
    const calm = buildThreeLayer2027Report({
      sleepHours: 5.0,
      stressLevel: 5,
      postureSteady: false,
      voiceTone: "khe_met",
      manualPalmShape: "conic",
      manualFpPattern: "arch",
    });

    expect(rushed.tier2.layers[0].detail).toContain("góc máy gần");
    expect(rushed.tier2.layers[1].detail).toContain("hạ tốc độ");
    expect(rushed.tier2.layers[3].detail).toContain("vân xoáy");
    expect(rushed.tier3.habits[1]).toContain("hít 4 nhịp");
    expect(rushed.tier3.habits[2]).toContain("bản nháp");

    expect(calm.tier2.layers[1].detail).toContain("nghỉ nói ngắn");
    expect(calm.tier2.layers[2].detail).toContain("vai gồng");
    expect(calm.tier2.layers[3].detail).toContain("vân vòm");
    expect(calm.tier3.habits[0]).toContain("45 phút");
    expect(calm.tier3.habits[1]).toContain("nước ấm");
    expect(calm.tier3.habits[2]).toContain("chia sẻ 1 việc chưa gấp");
    expect(rushed.tier3.habits).not.toEqual(calm.tier3.habits);

    for (const rep of [rushed, calm]) {
      for (const layer of rep.tier2.layers) {
        expect(layer.detail.length).toBeLessThanOrEqual(220);
      }
      for (const h of rep.tier3.habits) {
        expect(h.length).toBeLessThanOrEqual(220);
      }
      const flat = JSON.stringify(rep);
      for (const forbidden of ["t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "FACS", "Cheirognomy", "ADR-", "Hz", "RMS", "PCM", "RAM"]) {
        expect(flat).not.toContain(forbidden);
      }
    }
  });
});
