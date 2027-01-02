import { describe, expect, it, vi } from "vitest";
import {
  CARD_FOOTER,
  CARD_HEIGHT,
  CARD_PALETTE,
  CARD_TITLE,
  CARD_WIDTH,
  buildTongVan2027CardLines,
  downloadTongVan2027CardPng,
  renderTongVan2027CardPng,
  sanitizeTongVanCardText,
  wrapCardLines,
} from "./tongVan2027CardPng.js";

function makeFakeCtx() {
  const fills = [];
  const colors = [];
  return {
    fills,
    colors,
    set fillStyle(val) {
      this._fillStyle = val;
      colors.push(String(val));
    },
    get fillStyle() {
      return this._fillStyle;
    },
    set strokeStyle(val) {
      this._strokeStyle = val;
      colors.push(String(val));
    },
    get strokeStyle() {
      return this._strokeStyle;
    },
    lineWidth: 1,
    font: "",
    textBaseline: "top",
    textAlign: "left",
    measureText: (s) => ({ width: String(s).length * 10 }),
    fillRect: () => {},
    strokeRect: () => {},
    beginPath: () => {},
    moveTo: () => {},
    lineTo: () => {},
    quadraticCurveTo: () => {},
    closePath: () => {},
    fill: () => {},
    stroke: () => {},
    fillText: (text) => {
      fills.push(String(text));
    },
  };
}

describe("tongVan2027CardPng (1080×1350 · Giấy dó · Zero-PII)", () => {
  it("khóa Zero-PII: đầu vào chứa ngày sinh, giới tính, tỉnh, tên, email, ?birth= nhưng 0 lọt ra lines", () => {
    const payload = {
      birth_datetime_local: "1990-05-17T08:30:00",
      gender: "nữ",
      birth_province: "Đà Nẵng",
      name: "Trần Minh Thư",
      email: "minhthu@example.com",
      query: "?birth=1990-05-17T08:30",
      bat_tu: {
        year_can_chi: "Đinh Mùi",
        verdict: "hỗn tạp",
        verdict_label_vi:
          "nhịp năm cân bằng cho Trần Minh Thư 1990-05-17T08:30 giới tính nữ minhthu@example.com ?birth=1990-05-17 Đà Nẵng",
        thanh_troc_label_vi: "Đan xen, cần điều tiết",
        phe_minh_pct: 48.5,
      },
      ha_lac: {
        age_2027: 38,
        tien_thien_quai: "Quải",
        hau_thien_quai: "Kiền",
        active_stage: { quai_name_vi: "Quải", line_position: 3, age_start: 35, age_end: 43 },
      },
      mai_hoa_tet: {
        chanh_quai: "Quải",
        bien_quai: "Đại Tráng",
        moving_line: 2,
        the_dung_summary_vi: "Thể và Dụng tương hòa",
      },
      synthesis: {
        plain_summary_vi:
          "Trần Minh Thư sinh 1990-05-17 email minhthu@example.com ?birth=1990-05-17 tại Đà Nẵng.",
      },
    };

    const card = buildTongVan2027CardLines(payload);
    const joined = card.lines.join(" ");

    expect(card.title).toBe(CARD_TITLE);
    expect(card.footer).toBe(CARD_FOOTER);
    expect(card.hexagram).toBe("Quải → Đại Tráng");
    expect(card.actions.length).toBeGreaterThanOrEqual(1);
    expect(card.actions.length).toBeLessThanOrEqual(2);

    expect(joined).not.toContain("1990-05-17");
    expect(joined).not.toContain("08:30");
    expect(joined).not.toContain("1990");
    expect(joined).not.toContain("Trần Minh Thư");
    expect(joined).not.toContain("minhthu@example.com");
    expect(joined).not.toContain("Đà Nẵng");
    expect(joined).not.toContain("?birth=");
    expect(joined).not.toMatch(/(?<![\p{L}\p{N}])nữ(?![\p{L}\p{N}])/iu);
    expect(joined).not.toContain("38");
    expect(joined).not.toContain("35–43");
    expect(joined).not.toContain("Sinh email");
    expect(joined).not.toContain("%");
  });

  it("không cắt nhầm từ tiếng Việt 'năm' khi gender là 'nam'", () => {
    const clean = sanitizeTongVanCardText("Nhịp năm Đinh Mùi 2027 hài hòa, giới tính nam.", ["nam"]);
    expect(clean).toContain("năm Đinh Mùi 2027");
    expect(clean).not.toMatch(/(?<![\p{L}\p{N}])nam(?![\p{L}\p{N}])/iu);
  });

  it("lọc sạch thuật ngữ chuyên sâu, phần trăm và tên dịch giả hiện đại", () => {
    const card = buildTongVan2027CardLines({
      bat_tu: {
        verdict: "thuận",
        verdict_label_vi:
          "nhịp năm thuận với dụng thần 62,5%, hỉ thần, hỷ thần, kỵ thần, Nhật chủ, đại vận, hào 2 động, Thể và Dụng, Ngô Tất Tố",
      },
      mai_hoa_tet: { chanh_quai: "Dự", bien_quai: "Tấn", moving_line: 2 },
      synthesis: {
        plain_summary_vi:
          "Nhật chủ Giáp Mộc (nội lực 45,2%; tổng thể: rõ ràng). Năm Đinh Mùi 2027 trên đại vận Kỷ Mão (32–41 tuổi): dụng thần hỗ trợ. Hà Lạc ở quẻ Quải hào 3 (35–43 tuổi). Lời hào: theo Ngô Tất Tố. Nền Tết 2027 Dự → Tấn (hào 2 động): Thể và Dụng cân bằng nhờ bồi đắp hỷ thần và tiết chế kỵ thần. Giữ nhịp làm việc đều đặn trong năm 2027.",
      },
    });

    const joined = card.lines.join(" ");
    expect(joined).not.toMatch(/dụng thần|hỉ thần|hỷ thần|kỵ thần|Nhật chủ|đại vận|hào\s*\d+\s*động|Thể và Dụng|Ngô Tất Tố|%/i);
    expect(joined).not.toContain(",,");
    expect(joined).toContain("Dự → Tấn");
    expect(joined).toContain("Giữ nhịp làm việc đều đặn trong năm 2027.");
  });

  it("vẽ canvas đúng kích thước 1080×1350, bảng màu giấy dó và không có màu tím AI", () => {
    const fakeCanvas = { width: 0, height: 0 };
    const fakeCtx = makeFakeCtx();
    const res = renderTongVan2027CardPng(
      {
        bat_tu: { verdict: "bình", verdict_label_vi: "nhịp năm trung hòa" },
        mai_hoa_tet: { chanh_quai: "Dự", bien_quai: "Tấn", moving_line: 2 },
        synthesis: { plain_summary_vi: "Tổng vận năm Đinh Mùi 2027 cân đối." },
      },
      { canvas: fakeCanvas, ctx: fakeCtx },
    );

    expect(res.ok).toBe(true);
    expect(res.width).toBe(1080);
    expect(res.height).toBe(1350);
    expect(fakeCanvas.width).toBe(CARD_WIDTH);
    expect(fakeCanvas.height).toBe(CARD_HEIGHT);

    const joinedText = fakeCtx.fills.join(" ");
    expect(joinedText).toContain(CARD_TITLE);
    expect(joinedText).toContain("Dự → Tấn");
    expect(joinedText).toContain(CARD_FOOTER);

    expect(fakeCtx.colors).toContain(CARD_PALETTE.paper);
    expect(fakeCtx.colors).toContain(CARD_PALETTE.ink);
    expect(fakeCtx.colors).toContain(CARD_PALETTE.seal);
    expect(fakeCtx.colors).toContain(CARD_PALETTE.gold);
    // Kiểm không có sắc tím/indigo/violet (RGB: B > G + 25 && R > G + 15)
    for (const c of fakeCtx.colors) {
      expect(c).not.toMatch(/purple|violet|indigo/i);
      const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(c);
      if (m) {
        const r = parseInt(m[1], 16);
        const g = parseInt(m[2], 16);
        const b = parseInt(m[3], 16);
        const isPurple = b > g + 25 && r > g + 15;
        expect(isPurple, `phát hiện màu tím không hợp lệ: ${c}`).toBe(false);
      }
    }
  });

  it("ngắt dòng an toàn không tràn biên kể cả khi gặp chuỗi dài không khoảng trắng", () => {
    const fakeCtx = makeFakeCtx();
    const lines = wrapCardLines(fakeCtx, "A".repeat(120), 200, 3);
    expect(lines.length).toBeLessThanOrEqual(3);
    for (const line of lines) {
      expect(fakeCtx.measureText(line).width).toBeLessThanOrEqual(200);
    }
  });

  it("ưu tiên navigator.share khi trình duyệt hỗ trợ chia sẻ tệp PNG và thu hồi canvas về 0×0", async () => {
    const fakeCtx = makeFakeCtx();
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: () => fakeCtx,
      toBlob: (cb) => cb(new Blob(["png-bytes"], { type: "image/png" })),
    };
    const fakeDoc = {
      createElement: (tag) => (tag === "canvas" ? fakeCanvas : { click: vi.fn(), remove: vi.fn() }),
      body: { appendChild: vi.fn() },
    };
    const shareMock = vi.fn(async () => {});
    const canShareMock = vi.fn(() => true);

    const res = await downloadTongVan2027CardPng(
      { bat_tu: { verdict_label_vi: "nhịp năm trung hòa" } },
      "yi-tong-van-2027.png",
      {
        documentObj: fakeDoc,
        navigatorObj: { canShare: canShareMock, share: shareMock },
      },
    );

    expect(res).toEqual({ ok: true, method: "share", filename: "yi-tong-van-2027.png" });
    expect(canShareMock).toHaveBeenCalledTimes(1);
    expect(shareMock).toHaveBeenCalledTimes(1);
    expect(fakeCanvas.width).toBe(0);
    expect(fakeCanvas.height).toBe(0);
  });

  it("rơi xuống tải tệp PNG trực tiếp khi navigator.share không khả dụng", async () => {
    const fakeCtx = makeFakeCtx();
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: () => fakeCtx,
      toBlob: (cb) => cb(new Blob(["png-bytes"], { type: "image/png" })),
    };
    const clickMock = vi.fn();
    const removeMock = vi.fn();
    const fakeDoc = {
      createElement: (tag) => (tag === "canvas" ? fakeCanvas : { href: "", download: "", click: clickMock, remove: removeMock }),
      body: { appendChild: vi.fn() },
    };
    const urlObj = {
      createObjectURL: vi.fn(() => "blob:mock-2027"),
      revokeObjectURL: vi.fn(),
    };

    const res = await downloadTongVan2027CardPng(
      { bat_tu: { verdict_label_vi: "nhịp năm trung hòa" } },
      "yi-tong-van-2027.png",
      {
        documentObj: fakeDoc,
        navigatorObj: {},
        urlObj,
      },
    );

    expect(res).toEqual({ ok: true, method: "download", filename: "yi-tong-van-2027.png" });
    expect(urlObj.createObjectURL).toHaveBeenCalledTimes(1);
    expect(clickMock).toHaveBeenCalledTimes(1);
    expect(removeMock).toHaveBeenCalledTimes(1);
    expect(fakeCanvas.width).toBe(0);
    expect(fakeCanvas.height).toBe(0);
  });

  it("trả method cancelled và không tự tải đè khi người dùng đóng hộp thoại chia sẻ", async () => {
    const fakeCtx = makeFakeCtx();
    const fakeCanvas = {
      width: 0,
      height: 0,
      getContext: () => fakeCtx,
      toBlob: (cb) => cb(new Blob(["png-bytes"], { type: "image/png" })),
    };
    const clickMock = vi.fn();
    const fakeDoc = {
      createElement: (tag) => (tag === "canvas" ? fakeCanvas : { click: clickMock, remove: vi.fn() }),
      body: { appendChild: vi.fn() },
    };
    const abortErr = new Error("User cancelled");
    abortErr.name = "AbortError";

    const res = await downloadTongVan2027CardPng(
      { bat_tu: { verdict_label_vi: "nhịp năm trung hòa" } },
      "yi-tong-van-2027.png",
      {
        documentObj: fakeDoc,
        navigatorObj: { canShare: () => true, share: async () => { throw abortErr; } },
      },
    );

    expect(res).toEqual({ ok: false, method: "cancelled", filename: "yi-tong-van-2027.png" });
    expect(clickMock).not.toHaveBeenCalled();
  });
});
