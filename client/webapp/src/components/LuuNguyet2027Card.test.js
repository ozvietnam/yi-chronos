import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import LuuNguyet2027Card from "./LuuNguyet2027Card.vue";

function makeYear2027() {
  return {
    years: [
      {
        year: 2027,
        year_stem: "Đinh",
        months: Array.from({ length: 12 }, (_, idx) => ({
          month: idx + 1,
          month_can_chi: `Tháng ${idx + 1} âm`,
          hoa: {
            "Lộc": { star: "Thiên Lương", branch: "Tỵ", palace: idx === 0 ? "Nô Bộc" : "Quan Lộc" },
            "Quyền": { star: "Tử Vi", branch: "Thìn", palace: "Điền Trạch" },
            "Khoa": { star: "Tả Phù", branch: "Mùi", palace: "Thiên Di" },
            "Kỵ": { star: "Vũ Khúc", branch: "Tý", palace: "Tài Bạch" },
          },
        })),
      },
    ],
  };
}

describe("LuuNguyet2027Card", () => {
  let app, host, fetchSpy;
  const flush = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };

  beforeEach(() => {
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    fetchSpy = vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => makeYear2027(),
    }));
    vi.stubGlobal("fetch", fetchSpy);
  });

  afterEach(() => {
    if (app) app.unmount();
    vi.unstubAllGlobals();
  });

  it("không gọi API khi chưa mở ngăn; khi mở với ngày sinh thì hiện đủ 12 tháng và đổi Nô Bộc thành Cộng sự", async () => {
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    await flush();
    expect(fetchSpy).not.toHaveBeenCalled();

    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(fetchSpy.mock.calls[0][0]).toContain("/api/tu-vi/luu-nguyet?");
    expect(fetchSpy.mock.calls[0][0]).toContain("year_start=2027&year_end=2027");
    expect(host.querySelectorAll(".ln27-card")).toHaveLength(12);
    expect(host.textContent).toContain("Cộng sự");
    expect(host.textContent).not.toContain("Nô Bộc");
    expect(host.textContent).toContain("Thuận lợi");
    expect(host.textContent).toContain("Cần giữ nhịp");
  });

  it("chưa có ngày sinh thì hướng dẫn rõ và không gọi mạng", async () => {
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy).not.toHaveBeenCalled();
    expect(host.querySelector('[data-test="ln27-empty"]')).not.toBeNull();
  });

  it("khi API lỗi thì báo câu dễ hiểu không lộ mã HTTP", async () => {
    fetchSpy.mockResolvedValue({ ok: false, status: 500, json: async () => ({ detail: "boom" }) });
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    const err = host.querySelector('[role="alert"]').textContent;
    expect(err).not.toContain("500");
    expect(err).not.toContain("boom");
  });
});
