import { afterEach, describe, expect, it, vi } from "vitest";
import {
  CARD_FOOTER,
  CARD_HEIGHT,
  CARD_LABEL,
  CARD_WIDTH,
  buildHoiTuCardLines,
  downloadHoiTuCardPng,
  renderHoiTuCardPng,
  sanitizeHoiTuCardText,
  wrapCardLines,
} from "./hoiTuCardPng.js";

function makeFakeCtx() {
  const fills = [];
  const fillCalls = [];
  const colors = [];
  return {
    fills,
    fillCalls,
    colors,
    _fillStyle: "",
    _strokeStyle: "",
    get fillStyle() { return this._fillStyle; },
    set fillStyle(v) { this._fillStyle = v; colors.push(String(v)); },
    get strokeStyle() { return this._strokeStyle; },
    set strokeStyle(v) { this._strokeStyle = v; colors.push(String(v)); },
    lineWidth: 1,
    font: "",
    textBaseline: "top",
    measureText: (s) => ({ width: String(s).length * 11 }),
    fillRect: () => {},
    beginPath: () => {},
    moveTo: () => {},
    lineTo: () => {},
    quadraticCurveTo: () => {},
    closePath: () => {},
    fill: () => {},
    stroke: () => {},
    fillText: (text, x, y) => {
      fills.push(String(text));
      fillCalls.push({ text: String(text), x, y, color: colors.at(-1) || "" });
    },
  };
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("hoiTuCardPng (1080×1350 · Giấy dó ấm · Zero-PII)", () => {
  it("khóa Zero-PII tuyệt đối dù input chứa ngày sinh, giờ sinh, năm sinh, giới tính, tỉnh thành, tên, email hay ?birth=", () => {
    const card = buildHoiTuCardLines({
      birth_datetime_local: "1992-08-14T23:30:00",
      birth_date: "1992-08-14",
      birth_time: "23:30",
      birth_year: 1992,
      gender: "nam",
      birth_province: "Đà Nẵng",
      display_name: "Trần Minh Khoa",
      email: "khach.rieng@example.com",
      share_url: "https://kinhdich.online/?birth=1992-08-14T23:30",
      plain_overview: {
        headline_vi: "Giữ nhịp đều cho Trần Minh Khoa (1992-08-14T23:30:00, Đà Nẵng, khach.rieng@example.com, ?birth=1992-08-14).",
        imagery_vi: "Giống dòng sông êm 14/08/1992 — tựa đài kiểm soát lúc 23:30.",
        tempo_vi: "Đi chắc từng bước trong năm sinh: 1992, email: an@test.vn.",
        action_now_vi: "Chốt một việc ưu tiên. Gợi ý ngày thuận gần nhất: 03/01/2027.",
      },
    });

    const joined = card.lines.join(" ");
    expect(card.label).toBe(CARD_LABEL);
    expect(card.footer).toBe(CARD_FOOTER);
    expect(joined).toContain("03/01/2027");
    for (const leaked of [
      "1992-08-14",
      "14/08/1992",
      "23:30",
      "1992",
      "Đà Nẵng",
      "Trần Minh Khoa",
      "khach.rieng@example.com",
      "an@test.vn",
      "?birth=",
      "năm sinh:",
    ]) {
      expect(joined).not.toContain(leaked);
    }
  });

  it("lọc sạch %, ADR-, tier_ (không phân biệt hoa/thường), Ngô Tất Tố và các biến thể dụng/kỵ/hỉ thần", () => {
    const cleaned = sanitizeHoiTuCardText(
      "Đạt 84.5% theo ADR-0054 tier_b_measured (Ngô Tất Tố, Kinh Dịch trọn bộ) — tăng dụng/kỵ thần, giữ hỉ/kỵ thần, tránh hỉ-thần hỷ-thần kỵ-thần dụng-thần ổn định 100%.",
    );
    expect(cleaned).not.toMatch(/%|ADR-|tier_|Ngô Tất Tố|Kinh Dịch trọn bộ|dụng thần|kỵ thần|hỉ thần|hỷ thần|dụng\/kỵ|hỉ\/kỵ|hỉ-thần|hỷ-thần|kỵ-thần|dụng-thần/i);
    expect(cleaned).toContain("tăng");
    expect(cleaned).toContain("ổn định");

    const card = buildHoiTuCardLines({
      headline_vi: "Nhịp 75% ADR-0042 Ngô Tất Tố tier_a",
      imagery_vi: "Dòng suối cần dưỡng dụng/kỵ thần",
      tempo_vi: "Tránh kỵ-thần và giữ hỷ-thần ổn định",
      action_now_vi: "Ngủ sớm 30 phút, giảm bớt ôm dồn.",
    });
    const bodyOnly = [card.headline, card.imagery, card.tempo, card.actionNow].join(" ");
    expect(bodyOnly).not.toMatch(/%|ADR-|tier_|Ngô Tất Tố|dụng|kỵ-thần|hỷ-thần/i);
  });

  it("chạy tuyến tính O(n) trên chuỗi 40k ký tự (< 100ms) và wrapCardLines(maxLines=1) cắt có dấu …", () => {
    const samples = [
      `${"a".repeat(40000)}@`,
      `${"1".repeat(40000)}%`,
      `${"x".repeat(39990)}${",".repeat(10)} `,
      `${"a.".repeat(19995)}!`,
    ];
    for (const s of samples) {
      const t0 = performance.now();
      sanitizeHoiTuCardText(s);
      const dt = performance.now() - t0;
      expect(dt, `chậm bất thường: ${dt.toFixed(2)}ms`).toBeLessThan(100);
    }

    const fakeCtx = makeFakeCtx();
    const oneLine = wrapCardLines(
      fakeCtx,
      "Một dòng rất dài cần được cắt bớt gọn gàng kèm dấu ba chấm ngay ở dòng đầu tiên",
      220,
      1,
    );
    expect(oneLine).toHaveLength(1);
    expect(oneLine[0].endsWith("…")).toBe(true);
    expect(fakeCtx.measureText(oneLine[0]).width).toBeLessThanOrEqual(220);
  });

  it("khi cả 4 khối đầy tối đa maxLines, đáy actionBox vẫn cao hơn footerRuleY ít nhất 24px và chữ kicker đạt WCAG AA", () => {
    const longSentence = "Đây là đoạn văn bản tiếng Việt rất dài lặp lại nhiều lần để ép tất cả bốn khối nội dung phải chạm trần số dòng tối đa nhằm kiểm chứng không bao giờ tràn đè đường kẻ chân trang. ";
    const fakeCanvas = { width: 0, height: 0 };
    const fakeCtx = makeFakeCtx();
    const res = renderHoiTuCardPng(
      {
        headline_vi: longSentence.repeat(4),
        imagery_vi: longSentence.repeat(6),
        tempo_vi: longSentence.repeat(5),
        action_now_vi: longSentence.repeat(5),
      },
      { canvas: fakeCanvas, ctx: fakeCtx },
    );

    expect(res.ok).toBe(true);
    expect(res.actionBoxBottom).toBeLessThanOrEqual(res.footerRuleY - 24);
    const bodyCalls = fakeCtx.fillCalls.filter((c) => !c.text.includes("12 môn Đông phương") && !c.text.includes("kinhdich.online"));
    for (const c of bodyCalls) {
      expect(c.y).toBeLessThan(res.footerRuleY - 8);
    }
    const imageryKicker = fakeCtx.fillCalls.find((c) => c.text === "HÌNH ẢNH DỄ LIÊN TƯỞNG");
    const tempoKicker = fakeCtx.fillCalls.find((c) => c.text === "01 · NHỊP THỰC TẾ LÚC NÀY");
    expect(imageryKicker?.color.toLowerCase()).toBe("#6e501f");
    expect(tempoKicker?.color.toLowerCase()).toBe("#6e501f");
  });

  it("vẽ chuẩn 1080×1350 bảng màu giấy dó ấm / mực tàu / son ấn / vàng kim trầm, 0 tím AI", () => {
    const fakeCanvas = { width: 0, height: 0 };
    const fakeCtx = makeFakeCtx();
    const res = renderHoiTuCardPng(
      {
        headline_vi: "Thời điểm này hợp giữ nhịp ổn định và củng cố nền tảng.",
        imagery_vi: "Giống dòng sông chảy êm giữa hai bờ kè vững — tựa đài kiểm soát giữ nhịp đều từng chặng.",
        tempo_vi: "Ưu tiên hoàn thiện từng việc chính và giữ sức bền.",
        action_now_vi: "Chọn đúng một việc ưu tiên hôm nay và nghỉ ngơi đủ.",
      },
      { canvas: fakeCanvas, ctx: fakeCtx },
    );

    expect(res.ok).toBe(true);
    expect(fakeCanvas.width).toBe(CARD_WIDTH);
    expect(fakeCanvas.height).toBe(CARD_HEIGHT);
    expect(CARD_WIDTH).toBe(1080);
    expect(CARD_HEIGHT).toBe(1350);

    const text = fakeCtx.fills.join(" ");
    expect(text).toContain(CARD_LABEL);
    expect(text).toContain("HÌNH ẢNH DỄ LIÊN TƯỞNG");
    expect(text).toContain("12 môn Đông phương");
    expect(text).toContain("Zero-PII");
    expect(text).toContain("kinhdich.online");

    const colorDump = fakeCtx.colors.join(" ").toLowerCase();
    expect(colorDump).toContain("#f8f4ec");
    expect(colorDump).toContain("#1f1c18");
    expect(colorDump).toContain("#a62c2b");
    expect(colorDump).toContain("#b08d57");
    expect(colorDump).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  });

  it("tải PNG cục bộ qua anchor, giải phóng canvas về 0×0, và fallback Web Share khi thiếu createObjectURL", async () => {
    const fakeCtx = makeFakeCtx();
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: () => fakeCtx,
      toBlob: (cb) => cb(new Blob(["png-bytes"], { type: "image/png" })),
    };
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    URL.createObjectURL = vi.fn(() => "blob:mock-hoi-tu");
    URL.revokeObjectURL = vi.fn();
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});

    try {
      const dlRes = await downloadHoiTuCardPng(
        { headline_vi: "Nhịp đều", imagery_vi: "Suối trong", tempo_vi: "Đi chậm", action_now_vi: "Ngủ sớm" },
        { canvas: fakeCanvas, ctx: fakeCtx },
      );
      expect(dlRes.ok).toBe(true);
      expect(dlRes.method).toBe("download");
      expect(clickSpy).toHaveBeenCalledTimes(1);
      expect(fakeCanvas.width).toBe(0);
      expect(fakeCanvas.height).toBe(0);

      // Fallback sang Web Share API khi createObjectURL không khả dụng
      URL.createObjectURL = undefined;
      const shareMock = vi.fn().mockResolvedValue(undefined);
      const canShareMock = vi.fn(() => true);
      vi.stubGlobal("navigator", { share: shareMock, canShare: canShareMock });

      const shareRes = await downloadHoiTuCardPng(
        { headline_vi: "Nhịp đều", imagery_vi: "Suối trong", tempo_vi: "Đi chậm", action_now_vi: "Ngủ sớm" },
        { canvas: fakeCanvas, ctx: fakeCtx },
      );
      expect(shareRes.ok).toBe(true);
      expect(shareRes.method).toBe("share");
      expect(shareMock).toHaveBeenCalledTimes(1);
      expect(fakeCanvas.width).toBe(0);
      expect(fakeCanvas.height).toBe(0);
    } finally {
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
    }
  });
});
