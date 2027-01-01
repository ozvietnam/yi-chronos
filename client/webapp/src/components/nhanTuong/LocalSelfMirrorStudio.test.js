import { createApp, h, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import LocalSelfMirrorStudio from "./LocalSelfMirrorStudio.vue";
import { clearLocalMirrorSummary, loadLocalMirrorSummary } from "../../utils/localMirrorBridge.js";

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

    // Chuyển qua cả 3 trạm Mặt / Chỉ Tay / Vân Tay
    const tabs = host.querySelectorAll("button[role='tab']");
    expect(tabs.length).toBe(3);
    tabs[1].click();
    await nextTick();
    tabs[2].click();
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
});
