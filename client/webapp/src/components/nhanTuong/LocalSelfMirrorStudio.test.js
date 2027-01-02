import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import * as voiceMeter from "../../utils/nhanTuongVoiceMeter.js";
import * as astEval from "../../utils/nhanTuongAstEval.js";
import * as khiSacAnalyzer from "../../utils/nhanTuongKhiSacAnalyzer.js";
import * as localAnalyzer from "../../utils/nhanTuongLocalAnalyzer.js";
import LocalSelfMirrorStudio from "./LocalSelfMirrorStudio.vue";
import { buildNhanTuong6dPayload, clearLocalMirrorSummary, loadLocalMirrorSummary } from "../../utils/localMirrorBridge.js";

function findChildByName(vnode, name) {
  if (!vnode) return null;
  if (vnode.component?.type?.__name === name || vnode.type?.__name === name) {
    return vnode.component;
  }
  if (Array.isArray(vnode.children)) {
    for (const child of vnode.children) {
      const found = findChildByName(child, name);
      if (found) return found;
    }
  }
  if (vnode.component?.subTree) {
    return findChildByName(vnode.component.subTree, name);
  }
  return null;
}

describe("LocalSelfMirrorStudio (100% cục bộ · 0 byte tải lên)", () => {
  let app = null;
  let host = null;

  afterEach(() => {
    if (app) app.unmount();
    if (host) host.remove();
    clearLocalMirrorSummary();
    vi.restoreAllMocks();
  });

  it("xuất luận giải 3 tầng 2027 và chuyển sang Trang Hội Tụ với 0 lời gọi fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const events = { hoiTu: 0, reports: [] };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () =>
        h(LocalSelfMirrorStudio, {
          onOpenHoiTu: () => {
            events.hoiTu += 1;
          },
          onReportReady: (r) => {
            events.reports.push(r);
          },
        }),
    });
    app.mount(host);
    await nextTick();

    // Không rò thuật ngữ nội bộ hay tím AI
    const txt = host.textContent;
    for (const bad of ["t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "FACS", "Cheirognomy", "ADR-"]) {
      expect(txt).not.toContain(bad);
    }

    // Chuyển qua cả 4 trạm Mặt / Chỉ Tay / Vân Tay / Thanh Âm
    const tabs = host.querySelectorAll("button[role='tab']");
    expect(tabs.length).toBe(4);
    tabs[1].click();
    await nextTick();
    tabs[2].click();
    await nextTick();
    tabs[3].click();
    await nextTick();
    tabs[0].click();
    await nextTick();

    // Bật cảnh báo selfie gần
    const presetButtons = Array.from(host.querySelectorAll("button.lsm-chip"));
    presetButtons.find((b) => b.textContent.includes("~30 cm")).click();
    await nextTick();
    expect(host.textContent).toContain("29–30%");

    // Xuất luận giải 3 tầng tại máy
    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();

    expect(events.reports.length).toBe(1);
    expect(host.textContent).toContain("Tầng 1 · Góc nhìn đời thường 2027");
    expect(host.textContent).toContain("Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%)");
    expect(host.textContent).toContain("Tầng 3 · Thực hành 7 ngày tự chuyển hóa");
    expect(host.textContent).toContain("xóa sạch toàn bộ ảnh tạm");

    // Bấm mở Trang Hội Tụ -> lưu cầu nối phi định danh trong tab
    const bridgeBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Mở đối chiếu trên Trang Hội Tụ"),
    );
    bridgeBtn.click();
    await nextTick();

    expect(events.hoiTu).toBe(1);
    expect(loadLocalMirrorSummary()?.schema).toBe("nt-local-mirror-v1");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("gắn srcObject sau nextTick khi mở camera trực tiếp và dừng track khi unmount", async () => {
    const stopSpy = vi.fn();
    const fakeStream = { getTracks: () => [{ stop: stopSpy }] };
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: { getUserMedia: vi.fn().mockResolvedValue(fakeStream) },
    });
    const origPlay = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = vi.fn().mockResolvedValue();
    try {
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({ render: () => h(LocalSelfMirrorStudio) });
      app.mount(host);
      await nextTick();

      const openBtn = Array.from(host.querySelectorAll("button")).find((b) =>
        b.textContent.includes("Mở camera trước"),
      );
      openBtn.click();
      await Promise.resolve();
      await nextTick();
      await Promise.resolve();
      await nextTick();

      const video = host.querySelector("video");
      expect(video).not.toBeNull();
      expect(video.srcObject).toBe(fakeStream);

      app.unmount();
      app = null;
      expect(stopSpy).toHaveBeenCalledTimes(1);
    } finally {
      HTMLMediaElement.prototype.play = origPlay;
    }
  });

  it("hỗ trợ xem nhanh 3 dạng vân tay SVG, tải lịch 7 ngày (.ics) và sao chép tóm tắt 2027 với 0 fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const writeText = vi.fn().mockResolvedValue();
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
    const prevCreate = URL.createObjectURL;
    const prevRevoke = URL.revokeObjectURL;
    const prevClick = HTMLAnchorElement.prototype.click;
    const createSpy = vi.fn(() => "blob:yi-lsm-ics");
    const revokeSpy = vi.fn();
    let clickedName = "";
    URL.createObjectURL = createSpy;
    URL.revokeObjectURL = revokeSpy;
    HTMLAnchorElement.prototype.click = function mockClick() {
      clickedName = this.download || "";
    };
    vi.useFakeTimers();
    try {
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({ render: () => h(LocalSelfMirrorStudio) });
      app.mount(host);
      await nextTick();

      const tabs = host.querySelectorAll("button[role='tab']");
      tabs[0].click();
      await nextTick();
      const overlay = host.querySelector(".lsm-overlay");
      expect(host.textContent).toContain("32% · 36% · 32%");
      const namDotBefore = overlay.querySelector("circle.lsm-peak-dot");
      expect(namDotBefore.getAttribute("cy")).toBe("25");
      overlay.getBoundingClientRect = () => ({ left: 0, top: 0, width: 100, height: 100 });
      overlay.dispatchEvent(new PointerEvent("pointerdown", { clientX: 50, clientY: 14, pointerId: 1 }));
      overlay.dispatchEvent(new PointerEvent("pointermove", { clientX: 50, clientY: 20, pointerId: 1 }));
      overlay.dispatchEvent(new PointerEvent("pointerup", { clientX: 50, clientY: 20, pointerId: 1 }));
      overlay.dispatchEvent(new MouseEvent("click", { clientX: 50, clientY: 20 }));
      await nextTick();
      expect(host.textContent).toContain("26% · 39% · 35%");
      expect(overlay.querySelector("circle.lsm-peak-dot").getAttribute("cy")).toBe("25");

      tabs[1].click();
      await nextTick();
      expect(host.querySelector(".lsm-palm-silhouette")).not.toBeNull();

      tabs[2].click();
      await nextTick();
      const archBtn = Array.from(host.querySelectorAll("button.lsm-chip")).find((b) =>
        b.textContent.includes("Vòm"),
      );
      expect(archBtn).toBeTruthy();
      archBtn.click();
      await nextTick();
      expect(host.querySelectorAll(".lsm-fp-svg .lsm-ridge").length).toBe(4);

      const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
        b.textContent.includes("Xuất luận giải 3 tầng 2027"),
      );
      submitBtn.click();
      await nextTick();

      host.querySelector(".lsm-copy-btn").click();
      await Promise.resolve();
      await nextTick();
      expect(writeText).toHaveBeenCalledTimes(1);
      expect(writeText.mock.calls[0][0]).toContain("Phòng Tự Soi Nhân Tướng 2027");

      host.querySelector(".lsm-ics-btn").click();
      await nextTick();
      expect(createSpy).toHaveBeenCalledTimes(1);
      expect(clickedName).toBe("yi-tu-soi-7-ngay.ics");
      vi.advanceTimersByTime(1000);
      expect(revokeSpy).toHaveBeenCalledWith("blob:yi-lsm-ics");

      // Kiểm đánh dấu 3 bước tự rèn Tầng 3 (chỉ giữ trong RAM) & nút In / Lưu PDF
      expect(host.querySelector(".lsm-habit-progress")?.textContent).toContain("0/3");
      const step1 = host.querySelector('input[aria-label="Đánh dấu bước 1"]');
      step1.click();
      await nextTick();
      expect(host.querySelector(".lsm-habit-progress")?.textContent).toContain("1/3");
      step1.click();
      await nextTick();
      expect(host.querySelector(".lsm-habit-progress")?.textContent).toContain("0/3");

      const prevPrint = window.print;
      const printSpy = vi.fn();
      window.print = printSpy;
      try {
        host.querySelector(".lsm-print-btn").click();
        expect(printSpy).toHaveBeenCalledTimes(1);
      } finally {
        window.print = prevPrint;
      }
      expect(host.querySelector(".lsm-png-btn")?.textContent).toContain("PNG");
      expect(fetchSpy).not.toHaveBeenCalled();
    } finally {
      vi.useRealTimers();
      URL.createObjectURL = prevCreate;
      URL.revokeObjectURL = prevRevoke;
      HTMLAnchorElement.prototype.click = prevClick;
    }
  });

  it("trạm 4 Thanh Âm đo cục bộ 5 giây, tự điền voiceTone, gộp vào Tầng 2 Khí (20%) và hủy signal khi unmount", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    let capturedSignal = null;
    vi.spyOn(voiceMeter, "measureMicrophone5s").mockImplementation(async ({ signal }) => {
      capturedSignal = signal;
      return {
        suggestedCode: "trong_vang",
        suggestedAmDuAm: "thu_gon_deu",
        thanhScore: 82,
        amScore: 76,
        classicalNoteVi: "Thanh sáng và âm lắng đều.",
        summaryVi: "Nhịp giọng sáng, rõ chữ (không lưu ghi âm).",
      };
    });

    const reports = [];
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () => h(LocalSelfMirrorStudio, { onReportReady: (r) => reports.push(r) }),
    });
    app.mount(host);
    await nextTick();

    const tabs = host.querySelectorAll("button[role='tab']");
    tabs[3].click();
    await nextTick();

    host.querySelector(".lsm-voice-btn").click();
    await Promise.resolve();
    await nextTick();
    await Promise.resolve();
    await nextTick();

    expect(capturedSignal).not.toBeNull();
    expect(host.querySelector(".lsm-voice-metrics")?.textContent).toContain("82");
    expect(host.querySelector(".lsm-voice-metrics")?.textContent).toContain("76");
    expect(host.querySelector('select[aria-label="Chọn nhịp giọng nói"]').value).toBe("am_vung");

    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();

    expect(reports.length).toBe(1);
    expect(reports[0].channelsUsed).toContain("Thanh âm");
    expect(reports[0].tier2.layers[1].detail).toContain("Thanh 82");
    expect(reports[0].tier2.layers[1].detail).toContain("Âm 76");
    expect(fetchSpy).not.toHaveBeenCalled();

    // Kiểm bấm "Dừng đo" mở khóa lại nút đo ngay (không kẹt disabled) và hủy đo khi unmount
    let pendingSignal = null;
    vi.spyOn(voiceMeter, "measureMicrophone5s").mockImplementation(({ signal }) => {
      pendingSignal = signal;
      return new Promise(() => {});
    });
    const voiceBtn = host.querySelector(".lsm-voice-btn");
    voiceBtn.click();
    await nextTick();
    expect(voiceBtn.disabled).toBe(true);
    const stopBtn = Array.from(host.querySelectorAll("button")).find((b) =>
      b.textContent.includes("Dừng đo"),
    );
    expect(stopBtn).toBeTruthy();
    stopBtn.click();
    await nextTick();
    expect(pendingSignal?.aborted).toBe(true);
    expect(voiceBtn.disabled).toBe(false);

    let unmountSignal = null;
    vi.spyOn(voiceMeter, "measureMicrophone5s").mockImplementation(({ signal }) => {
      unmountSignal = signal;
      return new Promise(() => {});
    });
    voiceBtn.click();
    await nextTick();
    app.unmount();
    app = null;
    expect(unmountSignal?.aborted).toBe(true);
  });

  it("nút Đặt lại khung chuẩn và chấm trạng thái trên 4 tab hoạt động chính xác", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const tabs = host.querySelectorAll("button[role='tab']");
    expect(host.querySelectorAll(".lsm-tab-dot").length).toBe(0);

    // Dời đường chân mày -> hiện chấm ở tab 1 và tỷ lệ Tam Đình thay đổi
    const sliders = host.querySelectorAll(".lsm-station input[type='range']");
    sliders[0].value = "0.28";
    sliders[0].dispatchEvent(new Event("input"));
    await nextTick();
    expect(tabs[0].querySelector(".lsm-tab-dot")).toBeTruthy();
    expect(tabs[0].getAttribute("aria-label")).toContain("đã thiết lập");
    const nearBtn = Array.from(host.querySelectorAll("button.lsm-chip")).find((b) =>
      b.textContent.includes("~30 cm"),
    );
    nearBtn.click();
    await nextTick();
    expect(host.querySelector(".lsm-warn")?.textContent).toContain("~30 cm");

    // Đặt lại khung chuẩn ở Tướng Mặt
    host.querySelector(".lsm-reset-face-btn").click();
    await nextTick();
    expect(tabs[0].querySelector(".lsm-tab-dot")).toBeNull();
    expect(host.textContent).not.toContain("dễ làm mũi trông rộng");

    // Tab 2 Chỉ Tay: chọn dáng tay hợp lệ -> hiện chấm -> đặt lại xóa chấm
    tabs[1].click();
    await nextTick();
    const palmSel = host.querySelector('select[aria-label="Chọn dáng bàn tay"]');
    palmSel.value = "square";
    palmSel.dispatchEvent(new Event("change"));
    await nextTick();
    expect(palmSel.value).toBe("square");
    expect(tabs[1].querySelector(".lsm-tab-dot")).toBeTruthy();
    host.querySelector(".lsm-reset-palm-btn").click();
    await nextTick();
    expect(palmSel.value).toBe("chua_ro");
    expect(tabs[1].querySelector(".lsm-tab-dot")).toBeNull();

    // Tab 3 Vân Tay: chọn mẫu nhanh -> hiện chấm
    tabs[2].click();
    await nextTick();
    const whorlBtn = Array.from(host.querySelectorAll("button.lsm-chip")).find((b) =>
      b.textContent.includes("Xoáy"),
    );
    whorlBtn.click();
    await nextTick();
    expect(tabs[2].querySelector(".lsm-tab-dot")).toBeTruthy();
  });

  it("hỗ trợ 3 kịch bản thử nhanh 1 chạm (0 fetch) và điều hướng bàn phím trên 4 tab", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const quickBtns = host.querySelectorAll("button.lsm-quick-btn");
    expect(quickBtns).toHaveLength(3);
    // Chọn trước góc chụp gần (~30 cm) rồi bấm thử nhanh -> tự reset về ~1,5 m (không rò cảnh báo méo mũi)
    const nearBtn = Array.from(host.querySelectorAll("button.lsm-chip")).find((b) =>
      b.textContent.includes("~30 cm"),
    );
    nearBtn.click();
    await nextTick();
    expect(host.querySelector(".lsm-warn")?.textContent).toContain("~30 cm");

    quickBtns[2].click();
    await nextTick();
    expect(quickBtns[2].classList.contains("is-selected")).toBe(true);
    expect(host.querySelector(".lsm-report")?.textContent).toContain("vân xoáy");
    expect(host.querySelector(".lsm-report")?.textContent).not.toContain("góc máy gần");
    expect(host.querySelector(".lsm-print-only")?.textContent).toContain("Ngày xuất:");

    const tabList = host.querySelector('[role="tablist"]');
    const tabs = host.querySelectorAll('button[role="tab"]');
    expect(tabs[0].getAttribute("aria-selected")).toBe("true");
    tabList.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowLeft", bubbles: true }));
    await nextTick();
    expect(tabs[3].getAttribute("aria-selected")).toBe("true");
    tabList.dispatchEvent(new KeyboardEvent("keydown", { key: "Home", bubbles: true }));
    await nextTick();
    expect(tabs[0].getAttribute("aria-selected")).toBe("true");
    tabList.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }));
    await nextTick();
    expect(tabs[1].getAttribute("aria-selected")).toBe("true");
    expect(tabs[1].getAttribute("tabindex")).toBe("0");
    expect(tabs[0].getAttribute("tabindex")).toBe("-1");
    tabList.dispatchEvent(new KeyboardEvent("keydown", { key: "End", bubbles: true }));
    await nextTick();
    expect(tabs[3].getAttribute("aria-selected")).toBe("true");

    // Nút "Đo nhịp giọng 5 giây" nằm trước khung gợi ý câu đọc để nổi ngay màn hình đầu điện thoại
    const voiceBtn = host.querySelector(".lsm-voice-btn");
    const promptBox = host.querySelector(".vrp-box");
    expect(voiceBtn.compareDocumentPosition(promptBox) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    const resetBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
      b.textContent.includes("Xóa sạch phiên"),
    );
    resetBtn.click();
    await nextTick();
    expect(quickBtns[2].classList.contains("is-selected")).toBe(false);
    expect(host.querySelector(".lsm-report")).toBeNull();
    expect(host.querySelectorAll(".lsm-tab-dot").length).toBe(0);
    expect(host.querySelector('select[aria-label="Chọn dáng bàn tay"]').value).toBe("chua_ro");
    expect(host.querySelector('select[aria-label="Chọn nhóm vân tay"]').value).toBe("chua_ro");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("nối bộ thẻ AST 40 mục vào báo cáo 3 tầng, hiển thị gọn sạch 0 mã thẻ và 0 gọi mạng", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const quickBtns = host.querySelectorAll("button.lsm-quick-btn");
    quickBtns[1].click();
    await nextTick();

    const details = host.querySelector("details.lsm-ast-details");
    expect(details).not.toBeNull();
    expect(details.hasAttribute("open")).toBe(false);
    const items = details.querySelectorAll(".lsm-ast-item");
    expect(items.length).toBeGreaterThanOrEqual(1);
    expect(items.length).toBeLessThanOrEqual(6);
    const text = details.textContent || "";
    expect(text).not.toMatch(/card-nt-|t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|Cheirognomy|FACS/);
    expect(fetchSpy).not.toHaveBeenCalled();

    const resetBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
      b.textContent.includes("Xóa sạch phiên"),
    );
    resetBtn.click();
    await nextTick();
    expect(host.querySelector("details.lsm-ast-details")).toBeNull();
  });

  it("chạy được luồng nút tự gợi ý Tam Đình, lọc biên chỉ tay và đèn trợ sáng camera cục bộ", async () => {
    const applyConstraints = vi.fn().mockResolvedValue(undefined);
    const stopTrack = vi.fn();
    const fakeTrack = {
      stop: stopTrack,
      getCapabilities: () => ({ torch: true, focusMode: ["continuous"], zoom: { min: 1, max: 3, step: 0.5 } }),
      applyConstraints,
    };
    const origMedia = navigator.mediaDevices;
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: {
        getUserMedia: vi.fn().mockResolvedValue({
          getTracks: () => [fakeTrack],
          getVideoTracks: () => [fakeTrack],
        }),
      },
    });
    try {
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp(LocalSelfMirrorStudio);
      app.mount(host);
      await nextTick();

      const camBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Mở camera trước"),
      );
      camBtn.click();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();

      const torchBtn = host.querySelector("button.lsm-torch-btn");
      expect(torchBtn).not.toBeNull();
      expect(torchBtn.textContent).toContain("Bật đèn trợ sáng");
      torchBtn.click();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      expect(applyConstraints).toHaveBeenCalledWith({ advanced: [{ focusMode: "continuous" }, { zoom: 2 }, { torch: true }] });
      expect(torchBtn.textContent).toContain("Tắt đèn trợ sáng");

      const stopBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Tắt camera"),
      );
      stopBtn.click();
      await nextTick();
      expect(stopTrack).toHaveBeenCalled();

      // Kiểm chứng P2-1: chụp ảnh mặt mới phải xóa kết quả gợi ý Tam Đình / trục giữa cũ
      const origGetCtx = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = vi.fn(() => ({
        drawImage: vi.fn(),
        putImageData: vi.fn(),
        clearRect: vi.fn(),
        getImageData: () => ({ data: new Uint8ClampedArray(64 * 64 * 4).fill(140), width: 64, height: 64 }),
      }));
      try {
        camBtn.click();
        await new Promise((r) => setTimeout(r, 0));
        await nextTick();
        const capBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
          b.textContent.includes("Chụp vào khung tại máy"),
        );
        capBtn.click();
        await nextTick();
        const autoBtn = host.querySelector("button.lsm-face-auto-btn");
        expect(autoBtn).not.toBeNull();
        autoBtn.click();
        await nextTick();
        expect(host.querySelector(".lsm-face-auto-note")).not.toBeNull();

        camBtn.click();
        await new Promise((r) => setTimeout(r, 0));
        await nextTick();
        const capBtn2 = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
          b.textContent.includes("Chụp vào khung tại máy"),
        );
        capBtn2.click();
        await nextTick();
        expect(host.querySelector(".lsm-face-auto-note")).toBeNull();
      } finally {
        HTMLCanvasElement.prototype.getContext = origGetCtx;
      }
    } finally {
      Object.defineProperty(navigator, "mediaDevices", { configurable: true, value: origMedia });
    }
  });

  it("đo độ nét xem trước trực tiếp mỗi 700ms khi mở camera vân tay và xóa sạch bộ đệm & timer khi tắt", async () => {
    const stopTrack = vi.fn();
    const fakeTrack = { stop: stopTrack, getCapabilities: () => ({}), applyConstraints: vi.fn() };
    const origMedia = navigator.mediaDevices;
    const origGetCtx = HTMLCanvasElement.prototype.getContext;
    const sampledPixels = new Uint8ClampedArray(160 * 120 * 4);
    for (let y = 0; y < 120; y += 1) {
      const v = Math.round(130 + 60 * Math.sin(y * 0.9));
      for (let x = 0; x < 160; x += 1) {
        const i = (y * 160 + x) * 4;
        sampledPixels[i] = v;
        sampledPixels[i + 1] = v;
        sampledPixels[i + 2] = v;
        sampledPixels[i + 3] = 255;
      }
    }
    const fakeSample = { data: sampledPixels, width: 160, height: 120 };
    HTMLCanvasElement.prototype.getContext = vi.fn(() => ({
      drawImage: vi.fn(),
      putImageData: vi.fn(),
      clearRect: vi.fn(),
      getImageData: () => fakeSample,
    }));
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: {
        getUserMedia: vi.fn().mockResolvedValue({
          getTracks: () => [fakeTrack],
          getVideoTracks: () => [fakeTrack],
        }),
      },
    });
    vi.useFakeTimers();
    try {
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp(LocalSelfMirrorStudio);
      app.mount(host);
      await nextTick();

      const fpCamBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Mở camera cận cảnh"),
      );
      fpCamBtn.click();
      await vi.advanceTimersByTimeAsync(10);
      await nextTick();

      const video = host.querySelector("video.lsm-video");
      expect(video).not.toBeNull();
      Object.defineProperty(video, "videoWidth", { configurable: true, value: 320 });
      Object.defineProperty(video, "videoHeight", { configurable: true, value: 240 });

      await vi.advanceTimersByTimeAsync(720);
      await nextTick();

      const liveBox = host.querySelector(".lsm-live-sharp");
      expect(liveBox).not.toBeNull();
      expect(liveBox.textContent).toContain("Độ nét xem trước:");
      // Bộ đệm tạm phải được ghi đè 0 ngay sau khi đo
      expect(sampledPixels.every((b) => b === 0)).toBe(true);

      const stopBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Tắt camera"),
      );
      stopBtn.click();
      await nextTick();
      expect(host.querySelector(".lsm-live-sharp")).toBeNull();
      expect(stopTrack).toHaveBeenCalled();
    } finally {
      vi.useRealTimers();
      HTMLCanvasElement.prototype.getContext = origGetCtx;
      Object.defineProperty(navigator, "mediaDevices", { configurable: true, value: origMedia });
    }
  });

  it("mở tùy chọn chi tiết Trạm 2–3–4 (đóng mặc định), khớp thẻ AST đảo chiều và đặt lại sạch khi xóa phiên", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const factsSpy = vi.spyOn(astEval, "buildLocalStationFacts");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const optPanels = Array.from(host.querySelectorAll("details.lsm-opt-details"));
    expect(optPanels).toHaveLength(3);
    for (const panel of optPanels) {
      expect(panel.hasAttribute("open")).toBe(false);
    }
    expect(optPanels[0].querySelector("summary")?.textContent).toContain("Tùy chọn chi tiết (tay đo, 3 đường chính, 2D:4D)");
    expect(optPanels[1].querySelector("summary")?.textContent).toContain("Tùy chọn số ngón đã tự đối chiếu");
    expect(optPanels[2].querySelector("summary")?.textContent).toContain("Tùy chọn nhịp thở mỗi phút");

    for (const panel of optPanels) {
      panel.open = true;
    }
    const handSel = host.querySelector('select[aria-label="Chọn bàn tay đo"]');
    const tamSel = host.querySelector('select[aria-label="Chọn đường Tâm đạo"]');
    const triSel = host.querySelector('select[aria-label="Chọn đường Trí đạo"]');
    const sinhSel = host.querySelector('select[aria-label="Chọn đường Sinh đạo"]');
    const ratioInput = host.querySelector('input[aria-label="Tỷ lệ 2D:4D (tùy chọn)"]');
    const fpCountSel = host.querySelector('select[aria-label="Số ngón tay đã tự đối chiếu"]');
    const breathInput = host.querySelector('input[aria-label="Nhịp thở mỗi phút"]');

    handSel.value = "left";
    handSel.dispatchEvent(new Event("change"));
    sinhSel.value = "ngan";
    sinhSel.dispatchEvent(new Event("change"));
    ratioInput.value = "0.96";
    ratioInput.dispatchEvent(new Event("input"));
    fpCountSel.value = "10";
    fpCountSel.dispatchEvent(new Event("change"));
    breathInput.value = "20";
    breathInput.dispatchEvent(new Event("input"));
    await nextTick();

    const tabs = host.querySelectorAll('button[role="tab"]');
    expect(tabs[1].querySelector(".lsm-tab-dot")).toBeTruthy();
    expect(tabs[2].querySelector(".lsm-tab-dot")).toBeTruthy();
    expect(tabs[3].querySelector(".lsm-tab-dot")).toBeTruthy();

    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();

    expect(factsSpy).toHaveBeenCalledTimes(1);
    const passed = factsSpy.mock.calls[0][0];
    expect(passed.palmHand).toBe("left");
    expect(passed.palmLines).toEqual({ sinh: "ngan" });
    expect(passed.ratio2d4d).toBe(0.96);
    expect(passed.ratio2d4dManual).toBe(true);
    expect(passed.fpFingerCount).toBe(10);
    expect(passed.breathRatePerMin).toBe(20);

    const astText = host.querySelector("details.lsm-ast-details")?.textContent || "";
    expect(astText).toContain("Bác bỏ dứt khoát nỗi lo tuổi thọ từ đường Sinh đạo ngắn hoặc đứt");
    expect(astText).toContain("Cần hết sức thận trọng với con số tỷ lệ 2D:4D này");
    expect(astText).toContain("18 nhịp mỗi phút trở lên");
    expect(astText).not.toMatch(/card-nt-|t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|Cheirognomy|FACS/);

    // Bấm Xóa sạch phiên -> đặt lại sạch mọi trường mới
    const resetBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
      b.textContent.includes("Xóa sạch phiên"),
    );
    resetBtn.click();
    await nextTick();

    expect(handSel.value).toBe("");
    expect(tamSel.value).toBe("");
    expect(triSel.value).toBe("");
    expect(sinhSel.value).toBe("");
    expect(ratioInput.value).toBe("");
    expect(fpCountSel.value).toBe("1");
    expect(breathInput.value).toBe("");
    expect(host.querySelectorAll(".lsm-tab-dot").length).toBe(0);

    // Xuất lại khi chưa nhập tùy chọn (hoặc ngoài biên) -> không gửi khóa rỗng/ngoài biên
    ratioInput.value = "0.5";
    ratioInput.dispatchEvent(new Event("input"));
    breathInput.value = "40";
    breathInput.dispatchEvent(new Event("input"));
    await nextTick();
    submitBtn.click();
    await nextTick();

    const passedAfterReset = factsSpy.mock.calls[1][0];
    expect("palmHand" in passedAfterReset).toBe(false);
    expect("palmLines" in passedAfterReset).toBe(false);
    expect("ratio2d4d" in passedAfterReset).toBe(false);
    expect("ratio2d4dManual" in passedAfterReset).toBe(false);
    expect("breathRatePerMin" in passedAfterReset).toBe(false);
    expect(passedAfterReset.fpFingerCount).toBe(1);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("gắn đủ 4 Ngăn kéo Truy Xuất 3 Lớp (decisions/0059) và applyQuickDemo xóa sạch 7 trường chi tiết cũ", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const drawers = host.querySelectorAll(".ntt-shell");
    expect(drawers.length).toBe(4);
    expect(Array.from(drawers).map((d) => d.getAttribute("data-station"))).toEqual([
      "face",
      "palm",
      "fp",
      "voice",
    ]);

    // Kiểm mở hộp đọc sách gốc ngay trong trạm 1 không gọi mạng
    drawers[0].querySelector(".ntt-btn-sources").click();
    await nextTick();
    drawers[0].querySelector(".ntt-open-book-btn").click();
    await nextTick();
    expect(document.body.querySelector('[role="dialog"] a.ntt-pdf-cta')?.getAttribute("href")).toContain(
      "/api/library/restored-books/",
    );
    window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await nextTick();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();

    // Đặt tùy chọn chi tiết cũ rồi bấm thử nhanh 1 chạm -> phải đặt lại sạch (P3-1 từ #2133)
    const handSel = host.querySelector('select[aria-label="Chọn bàn tay đo"]');
    const breathInput = host.querySelector('input[aria-label="Nhịp thở mỗi phút"]');
    handSel.value = "left";
    handSel.dispatchEvent(new Event("change"));
    breathInput.value = "20";
    breathInput.dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelectorAll("button.lsm-quick-btn")[0].click();
    await nextTick();
    expect(handSel.value).toBe("");
    expect(breathInput.value).toBe("");
    expect(host.querySelector("button.lsm-png-btn")?.textContent).toContain("Chia sẻ");
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("hiện nhãn tiếng Việt bình dân Tam Đình (trán · mũi · cằm) & ký hiệu Ngũ Nhạc T/G1/M/G2/C ngay trên khung mặt", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();
    const zones = [...host.querySelectorAll(".lsm-zone-pill")].map((el) => el.textContent.trim());
    expect(zones).toEqual(["Thượng đình Trán", "Trung đình Mũi", "Hạ đình Cằm"]);
    const peaks = [...host.querySelectorAll(".lsm-peak-tag")].map((el) => el.textContent.trim());
    expect(peaks).toEqual(["T", "G1", "M", "G2", "C"]);
    expect(host.textContent).toContain("3 khoảng mặt (trán · mũi · cằm):");
    expect(host.textContent).not.toContain("Tỷ lệ Tam Đình hiện tại:");
    expect(host.textContent).toContain("G1 · Gò má trái");
  });

  it("không bịa điểm Thanh Minh 22/100 hay thổi phồng confidencePct khi thiếu ánh sáng hoặc giá trị không hữu hạn", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const scannerComp = findChildByName(app._instance.subTree, "FaceIdGuidedScanner");
    expect(scannerComp).not.toBeNull();

    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "thap",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 80 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
        khi_sac_dong: { available: false, brightness: 0, contrast: 0 },
        co_bieu_cam_52: { available: false, tensionScore: 95 },
      },
    });
    await nextTick();

    const drawer = host.querySelector('details[data-test="lsm-eyeshen-drawer"]');
    expect(drawer).not.toBeNull();
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await nextTick();

    const eyeCardComp = findChildByName(app._instance.subTree, "EyeShenMirrorCard");
    expect(eyeCardComp).not.toBeNull();
    const analysis = eyeCardComp.props.analysis;
    const thanhMinh = analysis.pillars.find((p) => p.key === "thanh_minh");
    const tangThan = analysis.pillars.find((p) => p.key === "tang_than");
    expect(tangThan.measured).toBe(true);
    expect(thanhMinh.measured).toBe(false);
    expect(thanhMinh.score).toBeNull();
    expect(analysis.confidencePct).toBe(22);

    const cardText = drawer.textContent || "";
    expect(cardText).toContain("22% / 65%");
    expect(cardText).not.toContain("43% / 65%");
    expect(cardText).not.toContain("Tạm mờ sáng");
    expect(cardText).not.toContain("22/100");

    // Khi dữ liệu không hữu hạn hoặc available=true với ánh sáng hợp lệ
    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "thap",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 80 },
        khe_mat: { leftOpenRatio: null, rightOpenRatio: NaN },
        khi_sac_dong: { available: true, brightness: null, contrast: Infinity },
        co_bieu_cam_52: { available: true, tensionScore: NaN },
      },
    });
    await nextTick();
    expect(eyeCardComp.props.analysis.pillars.find((p) => p.key === "tang_than").measured).toBe(false);
    expect(eyeCardComp.props.analysis.pillars.find((p) => p.key === "thanh_minh").measured).toBe(false);
    expect(eyeCardComp.props.analysis.confidencePct).toBe(0);

    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "trung_binh",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 82 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
        khi_sac_dong: { available: true, brightness: 165, contrast: 72 },
        co_bieu_cam_52: { available: true, tensionScore: 10 },
      },
    });
    await nextTick();
    expect(eyeCardComp.props.analysis.pillars.find((p) => p.key === "thanh_minh").measured).toBe(true);
    expect(eyeCardComp.props.analysis.pillars.find((p) => p.key === "thanh_minh").score).not.toBeNull();
    expect(eyeCardComp.props.analysis.confidencePct).toBe(43);
  });

  it("gửi sang Hội Tụ khi chưa có dữ liệu 3D vẫn giữ gói v1 sạch và gửi tay/giọng phi định danh khi người dùng chọn", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    // 1. Không có 3D/mắt/tay/giọng -> vẫn lưu v1 an toàn, không có nhan_tuong_6d giả
    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();
    const bridgeBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Mở đối chiếu trên Trang Hội Tụ"),
    );
    bridgeBtn.click();
    await nextTick();

    const v1Only = loadLocalMirrorSummary();
    expect(v1Only?.schema).toBe("nt-local-mirror-v1");
    expect(v1Only?.nhan_tuong_6d).toBeUndefined();
    expect(buildNhanTuong6dPayload(v1Only)).toBeNull();

    // 2. Chọn dáng tay, tỷ lệ 2D:4D và giọng nói -> gửi tay_am_3d thật, không bịa 3D/mắt/khí
    const tabs = host.querySelectorAll("button[role='tab']");
    tabs[1].click();
    await nextTick();
    const palmSel = host.querySelector('select[aria-label="Chọn dáng bàn tay"]');
    palmSel.value = "square";
    palmSel.dispatchEvent(new Event("change"));
    const optPanel = host.querySelector("details.lsm-opt-details");
    optPanel.open = true;
    const ratioInput = host.querySelector('input[aria-label="Tỷ lệ 2D:4D (tùy chọn)"]');
    ratioInput.value = "0.96";
    ratioInput.dispatchEvent(new Event("input"));
    tabs[3].click();
    await nextTick();
    const voiceSel = host.querySelector('select[aria-label="Chọn nhịp giọng nói"]');
    voiceSel.value = "am_vung";
    voiceSel.dispatchEvent(new Event("change"));
    await nextTick();

    submitBtn.click();
    await nextTick();
    const bridgeBtn2 = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Mở đối chiếu trên Trang Hội Tụ"),
    );
    bridgeBtn2.click();
    await nextTick();

    const partial = loadLocalMirrorSummary();
    expect(buildNhanTuong6dPayload(partial)).toEqual({
      tay_am_3d: {
        hand_mode: "vuông vức",
        finger_ratio_band: "cân bằng",
        voice_tone_band: "ấm vững",
      },
    });
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("nhận quét 3D từ FaceIdGuidedScanner và phát thật nhan_tuong_6d (khóa trần 65%, tắt rPPG, chặn khi_sac_dong.available=false, 0 ảnh/PII)", async () => {
    const makeScanPayload = (khiSacAvailable) => ({
      mode: "3d_478",
      frameCount: 1,
      confidence: "cao",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        tam_dinh_3d: { thuong: 0.34, trung: 0.34, ha: 0.32, spread: 0.02 },
        can_xung_3d: { score: 88 },
        khi_sac_dong: { available: khiSacAvailable, brightness: 220 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
      },
      eyeShen: {
        mode: "single_image_static",
        pillars: [
          { key: "dinh_quang", measured: false, score: null },
          { key: "tang_than", measured: true, score: 86 },
          { key: "thanh_minh", measured: true, score: 52.4 },
          { key: "hoa_khi", measured: true, score: 78 },
        ],
      },
    });

    vi.resetModules();
    try {
      vi.doMock("./FaceIdGuidedScanner.vue", async () => {
        const { defineComponent, h: renderH } = await import("vue");
        return {
          default: defineComponent({
            name: "FaceIdGuidedScanner",
            emits: ["scan-complete", "fallback-manual"],
            setup(_, { emit }) {
              return () =>
                renderH("div", [
                  renderH(
                    "button",
                    {
                      type: "button",
                      class: "mock-scan-no-light",
                      onClick: () => emit("scan-complete", makeScanPayload(false)),
                    },
                    "mock-scan-no-light",
                  ),
                  renderH(
                    "button",
                    {
                      type: "button",
                      class: "mock-scan-with-light",
                      onClick: () => emit("scan-complete", makeScanPayload(true)),
                    },
                    "mock-scan-with-light",
                  ),
                ]);
            },
          }),
        };
      });

      const vueFresh = await import("vue");
      const { default: StudioFresh } = await import("./LocalSelfMirrorStudio.vue");
      const bridgeFresh = await import("../../utils/localMirrorBridge.js");
      bridgeFresh.clearLocalMirrorSummary();
      const fetchSpy = vi.spyOn(globalThis, "fetch");

      host = document.createElement("div");
      document.body.appendChild(host);
      app = vueFresh.createApp(StudioFresh);
      app.mount(host);
      await vueFresh.nextTick();

      // 1. khi_sac_dong.available = false -> không bịa an_duong_bright_pct
      host.querySelector(".mock-scan-no-light").click();
      await vueFresh.nextTick();
      await vueFresh.nextTick();

      const bridgeBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
        b.textContent.includes("Mở đối chiếu trên Trang Hội Tụ"),
      );
      bridgeBtn.click();
      await vueFresh.nextTick();

      const savedNoLight = bridgeFresh.loadLocalMirrorSummary();
      const payloadNoLight = bridgeFresh.buildNhanTuong6dPayload(savedNoLight);
      expect(savedNoLight?.schema).toBe("nt-local-mirror-v1");
      expect(payloadNoLight).toEqual({
        cot_cach_3d: "Tam Đình 3D cân đối 34–34–32% · cân xứng 88/100",
        nhan_than_4d: {
          input_mode: "single_image_static",
          tang_than_pct: 65,
          thanh_minh_pct: 52.4,
          hoa_khi_pct: 65,
        },
        menh_tuong_anchor: expect.any(String),
        duong_than_focus: "Bồi trụ Thanh Minh qua ánh sáng dịu buổi sáng",
      });
      expect(payloadNoLight.khi_sac_tiet_khi).toBeUndefined();
      const rawJsonNoLight = window.sessionStorage.getItem(bridgeFresh.LOCAL_MIRROR_STORAGE_KEY) || "";
      expect(rawJsonNoLight).not.toMatch(/data:[a-z0-9.+-]+\/|;base64,|base64|embedding|landmark|faceprint|voiceprint|minutiae|blob:/i);

      // 2. khi_sac_dong.available = true -> điền an_duong_bright_pct nhưng khóa trần <= 65% và tắt rppg_calm_pct
      host.querySelector(".mock-scan-with-light").click();
      await vueFresh.nextTick();
      await vueFresh.nextTick();
      const bridgeBtn2 = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
        b.textContent.includes("Mở đối chiếu trên Trang Hội Tụ"),
      );
      bridgeBtn2.click();
      await vueFresh.nextTick();

      const payloadWithLight = bridgeFresh.buildNhanTuong6dPayload(bridgeFresh.loadLocalMirrorSummary());
      expect(payloadWithLight.khi_sac_tiet_khi).toEqual({ an_duong_bright_pct: 65 });
      expect(payloadWithLight.khi_sac_tiet_khi.rppg_calm_pct).toBeUndefined();
      expect(fetchSpy).not.toHaveBeenCalled();
    } finally {
      vi.doUnmock("./FaceIdGuidedScanner.vue");
      vi.resetModules();
    }
  });

  it("hiển thị thật trích dẫn Thái Thanh trong [data-test='deep-portrait-0069'] khi khớp điều kiện và mở trần .lsm-ast-details (16 + Xem thêm)", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const full3dMetrics = {
      son_can: { depthRatio: 0.048 },
      chuan_dau: { protrusionRatio: 0.11 },
      canh_mui: { widthRatio: 0.25 },
      go_ma_z: { prominenceRatio: 0.17 },
      thien_dinh: { widthRatio: 0.72, curvatureRatio: 0.08 },
      an_duong: { widthRatio: 0.14 },
      dien_trach: { meanRatio: 0.085 },
      long_may: { lengthRatio: 0.31, archHeightRatio: 0.12 },
      khe_mat: { meanOpenRatio: 0.29, asymRatio: 0.02 },
      con_nguoi_10: { symmetryScore: 91, gazeCenterScore: 70 },
      nhan_trung: { lengthRatio: 0.21 },
      moi: { fullnessRatio: 0.2, widthRatio: 0.34 },
      cam_dia_cac: { lengthRatio: 0.21 },
      quai_ham: { widthRatio: 0.76, jawAngleDeg: 121 },
      tam_dinh_3d: { thuong: 0.34, trung: 0.34, ha: 0.32, spread: 0.02 },
      can_xung_3d: { score: 87, pairCount: 16 },
      co_bieu_cam_52: { available: true, tensionScore: 28, balanceScore: 92 },
      khi_sac_dong: { available: true, brightness: 148, evennessScore: 84, stabilityScore: 86, summaryVi: "Ánh sáng đều và ổn định." },
    };
    const { toAstFacts3d } = await import("../../utils/nhanTuong3dAnthropometry.js");
    const astFacts3d = toAstFacts3d(full3dMetrics);

    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const findChildByName = (vnode, name) => {
      if (!vnode) return null;
      if (vnode.component?.type?.__name === name || vnode.type?.__name === name) return vnode.component;
      if (Array.isArray(vnode.children)) {
        for (const child of vnode.children) {
          const found = findChildByName(child, name);
          if (found) return found;
        }
      }
      if (vnode.component?.subTree) return findChildByName(vnode.component.subTree, name);
      return null;
    };

    const scannerComp = findChildByName(app._instance.subTree, "FaceIdGuidedScanner");
    expect(scannerComp).not.toBeNull();
    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "cao",
      astFacts3d,
      metrics18: full3dMetrics,
      eyeShen: {
        mode: "single_image_static",
        confidenceCapPct: 65,
        overallScore: 70,
        pillars: [
          { key: "dinh_quang", titleVi: "Định Quang động", measured: false, score: null, statusLabelVi: "Cần đa khung", observationVi: "Ảnh tĩnh.", careTipVi: "Soi thêm." },
          { key: "tang_than", titleVi: "Tàng Thần", measured: true, score: 80, statusLabelVi: "Thư thái", observationVi: "Cân đối.", careTipVi: "Ngủ đủ." },
        ],
      },
    });
    await nextTick();
    await nextTick();

    const deepBox = host.querySelector('[data-test="deep-portrait-0069"]');
    expect(deepBox).not.toBeNull();
    expect(deepBox.textContent).toContain("Thái Thanh Thần Giám");
    const sourceLine = deepBox.querySelector('[data-test="deep-portrait-sources"]');
    expect(sourceLine).not.toBeNull();
    expect(sourceLine.textContent).toContain("Thần Tướng Toàn Biên");
    expect(sourceLine.textContent).toContain("Ma Y Thần Tướng");
    expect(sourceLine.textContent).toContain("Thái Thanh Thần Giám");
    expect(deepBox.textContent).not.toMatch(/card-nt-|https?:\/\//i);

    const astDetails = host.querySelector("details.lsm-ast-details");
    expect(astDetails).not.toBeNull();
    const initialItems = astDetails.querySelectorAll(".lsm-ast-item");
    expect(initialItems.length).toBe(16);
    const countNote = astDetails.querySelector('[data-test="lsm-ast-count-note"]');
    expect(countNote).not.toBeNull();
    expect(countNote.textContent).toMatch(/Hiển thị 16\/\d+ thẻ khớp/);

    const moreBtn = astDetails.querySelector("button.lsm-ast-more-btn");
    expect(moreBtn).not.toBeNull();
    moreBtn.click();
    await nextTick();
    const expandedItems = astDetails.querySelectorAll(".lsm-ast-item");
    expect(expandedItems.length).toBeGreaterThan(16);
    expect(astDetails.querySelector('[data-test="lsm-ast-count-note"]')).toBeNull();
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("giữ trần mặc định 6 thẻ .lsm-ast-details khi không có face3d dù có > 6 thẻ khớp", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    // Bật đủ tùy chọn tay/vân/giọng/nhịp thở (không quét 3D) để có > 6 thẻ khớp
    const tabs = host.querySelectorAll('button[role="tab"]');
    tabs[1].click();
    await nextTick();
    const palmSel = host.querySelector('select[aria-label="Chọn dáng bàn tay"]');
    palmSel.value = "square";
    palmSel.dispatchEvent(new Event("change"));
    const optPanels = host.querySelectorAll("details.lsm-opt-details");
    optPanels.forEach((p) => {
      p.open = true;
    });
    const handSel = host.querySelector('select[aria-label="Chọn bàn tay đo"]');
    handSel.value = "left";
    handSel.dispatchEvent(new Event("change"));
    const sinhSel = host.querySelector('select[aria-label="Chọn đường Sinh đạo"]');
    sinhSel.value = "ngan";
    sinhSel.dispatchEvent(new Event("change"));
    const ratioInput = host.querySelector('input[aria-label="Tỷ lệ 2D:4D (tùy chọn)"]');
    ratioInput.value = "0.96";
    ratioInput.dispatchEvent(new Event("input"));
    const fpCountSel = host.querySelector('select[aria-label="Số ngón tay đã tự đối chiếu"]');
    fpCountSel.value = "10";
    fpCountSel.dispatchEvent(new Event("change"));
    const breathInput = host.querySelector('input[aria-label="Nhịp thở mỗi phút"]');
    breathInput.value = "20";
    breathInput.dispatchEvent(new Event("input"));
    const voiceSel = host.querySelector('select[aria-label="Chọn nhịp giọng nói"]');
    voiceSel.value = "nhanh_cang";
    voiceSel.dispatchEvent(new Event("change"));
    await nextTick();

    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();

    const astDetails = host.querySelector("details.lsm-ast-details");
    expect(astDetails).not.toBeNull();
    expect(astDetails.querySelectorAll(".lsm-ast-item").length).toBe(6);
    expect(astDetails.querySelector('[data-test="lsm-ast-count-note"]')?.textContent).toMatch(/Hiển thị 6\/\d+ thẻ khớp/);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("gắn lazy KhiSac24TietMirrorCard (Trạm 1) & BanTay3dMirrorCard (Trạm 2) với fail-closed thật khi thiếu ảnh và giữ trần 65%", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const khiSacSpy = vi.spyOn(khiSacAnalyzer, "analyzeKhiSac24Tiet");
    const palmSpy = vi.spyOn(localAnalyzer, "analyzePalmCanvasPixels");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LocalSelfMirrorStudio);
    app.mount(host);
    await nextTick();

    const khiSacDrawer = host.querySelector('details[data-test="lsm-khisac-drawer"]');
    expect(khiSacDrawer).not.toBeNull();
    expect(khiSacDrawer.open).toBe(false);
    expect(findChildByName(app._instance.subTree, "KhiSac24TietMirrorCard")).toBeNull();

    khiSacDrawer.open = true;
    khiSacDrawer.dispatchEvent(new Event("toggle"));
    await nextTick();

    const khiSacComp = findChildByName(app._instance.subTree, "KhiSac24TietMirrorCard");
    expect(khiSacComp).not.toBeNull();
    expect(khiSacSpy).not.toHaveBeenCalled();
    expect(khiSacComp.props.analysis.mode).toBe("awaiting_image");
    expect(khiSacComp.props.analysis.dynamicQualified).toBe(false);
    expect(khiSacComp.props.analysis.confidenceCapPct).toBe(65);
    expect(khiSacComp.props.analysis.confidencePct).toBe(0);
    expect(khiSacComp.props.analysis.overallScore).toBeNull();
    expect(khiSacComp.props.analysis.matchedCards).toEqual([]);
    expect(khiSacComp.props.analysis.pillars).toHaveLength(4);
    for (const pillar of khiSacComp.props.analysis.pillars) {
      expect(pillar.measured).toBe(false);
      expect(pillar.score).toBeNull();
      expect(pillar.status).toBe("pending");
      expect(pillar.statusLabelVi).toBe("Chưa đủ dữ kiện");
    }
    const khiSacText = khiSacDrawer.textContent || "";
    expect(khiSacText).toContain("Ảnh tĩnh · trần 65%");
    expect(khiSacText).toContain("0% / 65%");
    expect(khiSacText).toContain("Chưa đủ dữ kiện");
    expect(khiSacText).not.toContain("81/100");
    expect(khiSacText).not.toContain("73/100");
    expect(khiSacText).not.toContain("94/100");
    expect(khiSacText).not.toContain("75/100");
    expect(khiSacText).not.toContain("Chỉ số điều dưỡng");
    expect(khiSacText).not.toContain("sáng đều");
    expect(khiSacText).not.toMatch(/card-nt-|https?:\/\/|t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|Cheirognomy|FACS/i);

    const tabs = host.querySelectorAll('button[role="tab"]');
    tabs[1].click();
    await nextTick();

    const banTayDrawer = host.querySelector('details[data-test="lsm-bantay3d-drawer"]');
    expect(banTayDrawer).not.toBeNull();
    expect(banTayDrawer.open).toBe(false);
    expect(findChildByName(app._instance.subTree, "BanTay3dMirrorCard")).toBeNull();

    banTayDrawer.open = true;
    banTayDrawer.dispatchEvent(new Event("toggle"));
    await nextTick();

    const banTayComp = findChildByName(app._instance.subTree, "BanTay3dMirrorCard");
    expect(banTayComp).not.toBeNull();
    expect(palmSpy).not.toHaveBeenCalled();
    expect(banTayComp.props.analysis.calibrated3d).toBe(false);
    expect(banTayComp.props.analysis.confidenceCapPct).toBe(65);
    expect(banTayComp.props.analysis.confidencePct).toBe(0);
    expect(banTayComp.props.analysis.matchedCards).toEqual([]);
    expect(banTayDrawer.textContent || "").toContain("0% / 65%");
    expect(banTayDrawer.textContent || "").toContain("Chờ khung hình");
    expect(banTayDrawer.textContent || "").toContain("Cần ảnh hoặc quét bàn tay để đo");

    // Chỉ nhập 2D:4D khi 0 ảnh tay / 0 khớp -> tuyệt đối không vọt 65%, không gọi analyzePalmCanvasPixels và không bắn thẻ tả gò/nếp tay
    const ratioInput = host.querySelector('input[aria-label="Tỷ lệ 2D:4D (tùy chọn)"]');
    ratioInput.value = "0.96";
    ratioInput.dispatchEvent(new Event("input"));
    await nextTick();

    expect(palmSpy).not.toHaveBeenCalled();
    expect(banTayComp.props.analysis.calibrated3d).toBe(false);
    expect(banTayComp.props.analysis.confidenceCapPct).toBe(65);
    expect(banTayComp.props.analysis.confidencePct).toBe(0);
    expect(banTayComp.props.analysis.matchedCards).toEqual([]);
    const banTayText = banTayDrawer.textContent || "";
    expect(banTayText).toContain("0% / 65%");
    expect(banTayText).not.toContain("65% / 65%");
    expect(banTayText).toContain("Khóa phối cảnh · trần 65%");
    expect(banTayText).toContain("Cần ảnh hoặc quét bàn tay để đo");
    expect(banTayText).toContain("Tự đo ~46%");
    expect(banTayText).toContain("khoảng 46%");
    expect(banTayText).not.toContain("mô cái");
    expect(banTayText).not.toContain("mô út");
    expect(banTayText).not.toContain("nếp gập sắc nét");
    expect(banTayText).not.toMatch(/card-nt-|https?:\/\/|t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|Cheirognomy|FACS/i);

    // Kéo thanh palmBox khi vẫn 0 ảnh tay -> BanTay vẫn fail-closed 0% / 65% và matchedCards rỗng
    const palmSliders = banTayDrawer.closest(".lsm-station").querySelectorAll("input[type='range']");
    palmSliders[0].value = "0.52";
    palmSliders[0].dispatchEvent(new Event("input"));
    await nextTick();
    expect(banTayComp.props.analysis.confidencePct).toBe(0);
    expect(banTayComp.props.analysis.matchedCards).toEqual([]);
    expect(banTayDrawer.textContent || "").toContain("0% / 65%");

    // Khi m18.khi_sac_dong.available === false (kể cả đã có ảnh mặt thủ công) -> không rơi về bịa điểm
    tabs[0].click();
    await nextTick();
    const scannerComp = findChildByName(app._instance.subTree, "FaceIdGuidedScanner");
    const origMedia = navigator.mediaDevices;
    const origGetCtx = HTMLCanvasElement.prototype.getContext;
    const fakeTrack = { stop: vi.fn(), getCapabilities: () => ({}), applyConstraints: vi.fn() };
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: {
        getUserMedia: vi.fn().mockResolvedValue({
          getTracks: () => [fakeTrack],
          getVideoTracks: () => [fakeTrack],
        }),
      },
    });
    HTMLCanvasElement.prototype.getContext = vi.fn(() => ({
      drawImage: vi.fn(),
      putImageData: vi.fn(),
      clearRect: vi.fn(),
      getImageData: () => ({ data: new Uint8ClampedArray(64 * 64 * 4).fill(150), width: 64, height: 64 }),
    }));
    try {
      const camBtn = Array.from(host.querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Mở camera trước"),
      );
      camBtn.click();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      const capBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
        b.textContent.includes("Chụp vào khung tại máy"),
      );
      capBtn.click();
      await nextTick();
    } finally {
      HTMLCanvasElement.prototype.getContext = origGetCtx;
      Object.defineProperty(navigator, "mediaDevices", { configurable: true, value: origMedia });
    }

    khiSacSpy.mockClear();
    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "thap",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 80 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
        khi_sac_dong: { available: false, brightness: 0, contrast: 0, evennessScore: 0 },
        co_bieu_cam_52: { available: false, tensionScore: 0 },
      },
    });
    await nextTick();
    expect(khiSacSpy).not.toHaveBeenCalled();
    expect(khiSacComp.props.analysis.mode).toBe("awaiting_image");
    expect(khiSacComp.props.analysis.confidencePct).toBe(0);
    expect(khiSacComp.props.analysis.overallScore).toBeNull();
    expect(khiSacComp.props.analysis.matchedCards).toEqual([]);
    expect(khiSacDrawer.textContent || "").toContain("0% / 65%");
    expect(khiSacDrawer.textContent || "").toContain("Chưa đủ dữ kiện");
    expect(khiSacDrawer.textContent || "").not.toContain("81/100");
    expect(khiSacDrawer.textContent || "").not.toContain("sáng đều");

    // Khi available === true nhưng không có số liệu hữu hạn -> vẫn fail-closed
    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "thap",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 80 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
        khi_sac_dong: { available: true, brightness: null, contrast: Infinity, evennessScore: NaN },
        co_bieu_cam_52: { available: true, tensionScore: 10 },
      },
    });
    await nextTick();
    expect(khiSacSpy).not.toHaveBeenCalled();
    expect(khiSacComp.props.analysis.confidencePct).toBe(0);
    expect(khiSacComp.props.analysis.matchedCards).toEqual([]);

    // Khi có dữ liệu ánh sáng hợp lệ kèm lóa sáng -> không gán lightingFlicker=true, không lấy rawKs.contrast (độ nét) làm clarityScore, vẫn giữ trần 65%
    scannerComp.emit("scan-complete", {
      mode: "3d_478",
      frameCount: 1,
      confidence: "trung_binh",
      astFacts3d: { face3d: { available: true } },
      metrics18: {
        can_xung_3d: { score: 82 },
        khe_mat: { leftOpenRatio: 0.32, rightOpenRatio: 0.32 },
        khi_sac_dong: { available: true, contrast: 72, evennessScore: 40, isOverExposed: true, isLowLight: false, isUnevenLight: false },
        co_bieu_cam_52: { available: true, tensionScore: 10 },
      },
    });
    await nextTick();
    expect(khiSacSpy).toHaveBeenCalledTimes(1);
    const passedKsInput = khiSacSpy.mock.calls[0][0];
    expect(passedKsInput.lightingFlicker).toBe(false);
    expect(passedKsInput.clarityScore).toBeUndefined();
    expect(passedKsInput.lightingEvenness).toBe(0.4);
    expect(khiSacComp.props.analysis.confidenceCapPct).toBe(65);
    expect(khiSacComp.props.analysis.confidencePct).toBe(55);
    expect(khiSacComp.props.analysis.limitationNoteVi).toContain("lóa sắc da thật");

    // 1) Fail-closed trong Chân Dung 6 Phần khi vẫn 0 ảnh bàn tay: không rò kết quả/trích dẫn tay 3D
    const submitBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
      b.textContent.includes("Xuất luận giải 3 tầng 2027"),
    );
    submitBtn.click();
    await nextTick();
    const deepBoxIdle = host.querySelector('[data-test="deep-portrait-0069"]');
    expect(deepBoxIdle).not.toBeNull();
    const sec4Idle = Array.from(deepBoxIdle.querySelectorAll(".lsm-dp-card")).find((el) =>
      (el.textContent || "").includes("4. Dáng Tay 3D & Thanh Âm"),
    );
    expect(sec4Idle).not.toBeUndefined();
    expect(sec4Idle.textContent || "").not.toContain("đo trong không gian 3D");
    expect(sec4Idle.textContent || "").not.toContain("Đối chiếu thận trọng");
    expect(sec4Idle.textContent || "").not.toContain("46%");

    // 2) Khi thật sự có ảnh bàn tay cục bộ -> banTay3d.confidencePct > 0 -> Mục 4 nối thật cảnh báo 46% & Đối chiếu thận trọng
    tabs[1].click();
    await nextTick();
    const origMediaPalm = navigator.mediaDevices;
    const origGetCtxPalm = HTMLCanvasElement.prototype.getContext;
    const fakePalmTrack = { stop: vi.fn(), getCapabilities: () => ({}), applyConstraints: vi.fn() };
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: {
        getUserMedia: vi.fn().mockResolvedValue({
          getTracks: () => [fakePalmTrack],
          getVideoTracks: () => [fakePalmTrack],
        }),
      },
    });
    HTMLCanvasElement.prototype.getContext = vi.fn(() => ({
      drawImage: vi.fn(),
      putImageData: vi.fn(),
      clearRect: vi.fn(),
      getImageData: () => ({ data: new Uint8ClampedArray(64 * 64 * 4).fill(150), width: 64, height: 64 }),
    }));
    try {
      const palmCamBtn = Array.from(host.querySelectorAll(".lsm-station")[1].querySelectorAll("button.lsm-btn-ghost")).find((b) =>
        b.textContent.includes("Mở camera"),
      );
      palmCamBtn.click();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      const palmCapBtn = Array.from(host.querySelectorAll("button.lsm-btn-primary")).find((b) =>
        b.textContent.includes("Chụp vào khung tại máy"),
      );
      palmCapBtn.click();
      await nextTick();
    } finally {
      HTMLCanvasElement.prototype.getContext = origGetCtxPalm;
      Object.defineProperty(navigator, "mediaDevices", { configurable: true, value: origMediaPalm });
    }

    expect(banTayComp.props.analysis.confidencePct).toBeGreaterThan(0);
    submitBtn.click();
    await nextTick();

    const deepBox = host.querySelector('[data-test="deep-portrait-0069"]');
    expect(deepBox).not.toBeNull();
    const sec4Card = Array.from(deepBox.querySelectorAll(".lsm-dp-card")).find((el) =>
      (el.textContent || "").includes("4. Dáng Tay 3D & Thanh Âm"),
    );
    expect(sec4Card).not.toBeUndefined();
    const sec4Text = sec4Card.textContent || "";
    expect(sec4Text).toContain("46%");
    expect(sec4Text).toContain("Đối chiếu thận trọng");
    expect(sec4Text).not.toContain("đo trong không gian 3D");
    expect(deepBox.textContent || "").not.toMatch(/card-nt-|https?:\/\/|t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|Cheirognomy|FACS/i);
    expect(fetchSpy).not.toHaveBeenCalled();
  });
});
