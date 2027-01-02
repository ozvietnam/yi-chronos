import { afterEach, describe, expect, it, vi } from "vitest";
import {
  GIFT_CARD_HEIGHT,
  GIFT_CARD_WIDTH,
  NGU_HANH_MATERIALS,
  buildAvatarGiftSpec,
  renderAvatarGiftCardPng,
  zeroizeGiftMeshCopy,
} from "./nhanTuongAvatar3dGift.js";

function makeFakeCanvas() {
  const fills = [];
  const textCalls = [];
  const strokeColors = [];
  const rectCalls = [];
  const ctx = {
    fills,
    textCalls,
    strokeColors,
    rectCalls,
    fillStyle: "",
    strokeStyle: "",
    lineWidth: 1,
    font: "",
    textAlign: "left",
    textBaseline: "top",
    globalAlpha: 1,
    measureText: (s) => ({ width: String(s).length * 10 }),
    save: () => {},
    restore: () => {},
    fillRect: (x, y, w, h) => rectCalls.push({ x, y, w, h, fillStyle: ctx.fillStyle }),
    beginPath: () => {},
    moveTo: () => {},
    lineTo: () => {},
    quadraticCurveTo: () => {},
    arc: () => {},
    closePath: () => {},
    fill: () => {},
    stroke: () => strokeColors.push(ctx.strokeStyle),
    createRadialGradient: () => ({ addColorStop: () => {} }),
    fillText: (text, x, y) => {
      fills.push(String(text));
      textCalls.push({ text: String(text), x, y, fillStyle: ctx.fillStyle });
    },
  };
  const canvas = {
    width: 0,
    height: 0,
    getContext: (kind) => (kind === "2d" ? ctx : null),
    toDataURL: vi.fn(() => "data:image/png;base64,MOCKPNG"),
    toBlob: vi.fn((cb) => cb(new Blob(["png-gift"], { type: "image/png" }))),
  };
  return { canvas, ctx };
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("nhanTuongAvatar3dGift (0066-B)", () => {
  it("chuẩn hóa 5 chất liệu Ngũ Hành đúng mã màu thương hiệu và sạch tím AI", () => {
    expect(NGU_HANH_MATERIALS.kim.nameVi).toBe("Bạch Kim");
    expect(NGU_HANH_MATERIALS.kim.primary).toBe("#d8d4ca");
    expect(NGU_HANH_MATERIALS.kim.secondary).toBe("#9aa3ad");
    expect(NGU_HANH_MATERIALS.kim.hanInk).toBe("#14100c");

    expect(NGU_HANH_MATERIALS.moc.nameVi).toBe("Ngọc Bích");
    expect(NGU_HANH_MATERIALS.moc.primary).toBe("#4e7d63");
    expect(NGU_HANH_MATERIALS.moc.secondary).toBe("#9ecbb3");
    expect(NGU_HANH_MATERIALS.moc.hanInk).toBe("#fffaf0");

    expect(NGU_HANH_MATERIALS.thuy.nameVi).toBe("Mặc Lam");
    expect(NGU_HANH_MATERIALS.thuy.primary).toBe("#2c4a5e");
    expect(NGU_HANH_MATERIALS.thuy.secondary).toBe("#6f96aa");
    expect(NGU_HANH_MATERIALS.thuy.hanInk).toBe("#fffaf0");

    expect(NGU_HANH_MATERIALS.hoa.nameVi).toBe("Chu Sa Đồng Đỏ");
    expect(NGU_HANH_MATERIALS.hoa.primary).toBe("#b84a32");
    expect(NGU_HANH_MATERIALS.hoa.secondary).toBe("#df8d64");
    expect(NGU_HANH_MATERIALS.hoa.hanInk).toBe("#fffaf0");

    expect(NGU_HANH_MATERIALS.tho.nameVi).toBe("Sơn Mài Hổ Phách");
    expect(NGU_HANH_MATERIALS.tho.primary).toBe("#b68635");
    expect(NGU_HANH_MATERIALS.tho.secondary).toBe("#e8be5a");
    expect(NGU_HANH_MATERIALS.tho.hanInk).toBe("#14100c");

    const serialized = JSON.stringify(NGU_HANH_MATERIALS).toLowerCase();
    expect(serialized).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  });

  it("buildAvatarGiftSpec chấp nhận cả single_image_static và multi_angle_5 kèm lời chúc trung tính", () => {
    const single = buildAvatarGiftSpec({
      sourceMode: "single_image_static",
      element: "moc",
      symmetryScore: 0.87,
      solarTermVi: "Lập Xuân",
      hasMesh478: false,
    });
    expect(single.width).toBe(1080);
    expect(single.height).toBe(1350);
    expect(single.sourceMode).toBe("single_image_static");
    expect(single.sourceLabelVi).toBe("1 ảnh tĩnh");
    expect(single.orbitMarkers).toBe(1);
    expect(single.symmetryScore).toBe(87);
    expect(single.hasMesh478).toBe(false);
    expect(single.blessingVi).not.toMatch(/phát tài|trúng số|gặp hạn|đại cát|tử nạn|đoán vận/i);

    const multi = buildAvatarGiftSpec({
      sourceMode: "multi_angle_5",
      element: "hoa",
      symmetryScore: 92,
      solarTermVi: "Thanh Minh",
      blessingVi: "Chúc bình an mỗi ngày ADR-0066 PII FACS",
      hasMesh478: true,
    });
    expect(multi.sourceMode).toBe("multi_angle_5");
    expect(multi.sourceLabelVi).toBe("5 góc 3D");
    expect(multi.orbitMarkers).toBe(5);
    expect(multi.symmetryScore).toBe(92);
    expect(multi.hasMesh478).toBe(true);
    expect(multi.blessingVi).toBe("Chúc bình an mỗi ngày");
    expect(multi.blessingVi).not.toMatch(/ADR-|PII|FACS|t_now|t_0|Iron Rule|Zero-Storage|Cheirognomy|card-nt-/i);
  });

  it("renderAvatarGiftCardPng vẽ đủ 1080×1350 nội bộ, 0 fetch, 0 CDN và trả no_canvas khi jsdom thiếu 2D context", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const spec = buildAvatarGiftSpec({
      sourceMode: "multi_angle_5",
      element: "thuy",
      symmetryScore: 88,
      solarTermVi: "Đông Chí",
      hasMesh478: true,
    });

    const { canvas, ctx } = makeFakeCanvas();
    const res = await renderAvatarGiftCardPng(spec, {
      canvas,
      dateLabel: "02/01/2027",
    });

    expect(res.ok).toBe(true);
    expect(res.width).toBe(GIFT_CARD_WIDTH);
    expect(res.height).toBe(GIFT_CARD_HEIGHT);
    expect(canvas.width).toBe(1080);
    expect(canvas.height).toBe(1350);
    expect(res.element).toBe("thuy");
    expect(res.sourceMode).toBe("multi_angle_5");
    expect(res.dataUrl).toContain("MOCKPNG");

    const joined = ctx.fills.join(" ");
    expect(joined).toContain("Mặc Lam");
    expect(joined).toContain("5 góc 3D");
    expect(joined).toContain("Đông Chí");
    expect(joined).toContain("88/100");
    expect(joined).toContain("02/01/2027");
    expect(joined).toContain("kinhdich.online");
    expect(ctx.textCalls.find((c) => c.text === "水")?.fillStyle).toBe("#fffaf0");
    expect(joined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/i);
    expect(ctx.strokeColors.join(" ").toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(fetchSpy).not.toHaveBeenCalled();

    // Kiểm tra cắt gọn an toàn cho termText (<=40) & footerLine (<=80)
    const longSpec = buildAvatarGiftSpec({
      sourceMode: "single_image_static",
      element: "kim",
      solarTermVi: "Tiết khí rất dài vượt quá giới hạn bốn mươi ký tự để thử nghiệm",
    });
    const longMock = makeFakeCanvas();
    await renderAvatarGiftCardPng(longSpec, {
      canvas: longMock.canvas,
      dateLabel: "02/01/2027 rất dài thử nghiệm cắt",
    });
    expect(longMock.ctx.textCalls.find((c) => c.text === "金")?.fillStyle).toBe("#14100c");
    const longTerm = longMock.ctx.fills.find((t) => t.startsWith("Tiết khí:"));
    const longFooter = longMock.ctx.fills.find((t) => t.startsWith("Ngày xuất:"));
    expect(longTerm.length).toBeLessThanOrEqual(40);
    expect(longTerm.endsWith("…")).toBe(true);
    expect(longFooter.length).toBeLessThanOrEqual(80);
    expect(longFooter.endsWith("…")).toBe(true);

    // Fallback khi thiếu canvas 2D (jsdom mặc định)
    const bareCanvas = { width: 0, height: 0, getContext: () => null };
    const noCanvasRes = await renderAvatarGiftCardPng(spec, { canvas: bareCanvas });
    expect(noCanvasRes).toEqual({
      ok: false,
      reason: "no_canvas",
      width: 1080,
      height: 1350,
    });
  });

  it("zeroizeGiftMeshCopy xóa trắng Float32Array và bỏ qua an toàn kiểu khác", () => {
    const mesh = new Float32Array([0.12, -0.45, 0.89, 1.5]);
    expect(zeroizeGiftMeshCopy(mesh)).toBe(true);
    expect(Array.from(mesh)).toEqual([0, 0, 0, 0]);

    expect(zeroizeGiftMeshCopy(null)).toBe(false);
    expect(zeroizeGiftMeshCopy([1, 2, 3])).toBe(false);
    expect(zeroizeGiftMeshCopy(new Uint8Array([1, 2, 3]))).toBe(false);
  });
});
