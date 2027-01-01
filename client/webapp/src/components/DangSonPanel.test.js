import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

function jsonResp(body, ok = true, status = 200) {
  return { ok, status, text: async () => JSON.stringify(body) };
}

function makeNatal(chi = "Tý", year = 2026) {
  return {
    dia_ban: {
      menh_chi: chi,
      cuc: "Thủy nhị cục",
      tu_vi_chi: "Dần",
      year_can_chi: "Bính Ngọ",
      cung: [{ chi, is_menh: true, chinh_tinh: [{ name: "Tử Vi", ngu_hanh: "thổ", do_sang: "đắc", hoa: "Quyền" }] }],
    },
    luu_nien: { year, can_chi: "Bính Ngọ", tu_hoa: { "Lộc": "Thiên Đồng", "Quyền": "Thiên Cơ", "Kỵ": "Liêm Trinh" } },
  };
}

function makeRhythm(year = 2026, locPalace = "Nô Bộc") {
  return {
    years: [{
      year,
      year_stem: "Bính",
      months: [{ month: 1, month_can_chi: "Canh Dần", hoa: { "Lộc": { palace: locPalace }, "Kỵ": { palace: "(phụ tinh)" } } }],
    }],
  };
}

describe("DangSonPanel", () => {
  let app, host, fetchSpy, prevPersons, prevActive;

  const flush = async () => {
    for (let i = 0; i < 6; i += 1) {
      await Promise.resolve();
      await nextTick();
    }
  };

  beforeEach(async () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2027-01-01T10:00:00+07:00"));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    prevPersons = persons.value;
    prevActive = activePersonId.value;
    persons.value = [
      { id: "p1", name: "Mẫu A", birth_datetime_local: "1990-05-15T08:00", gender: "nam" },
      { id: "p2", name: "Mẫu B", birth_datetime_local: "1992-08-20T14:00", gender: "nữ" },
      { id: "p3", name: "Mẫu C (trùng giờ)", birth_datetime_local: "1990-05-15T08:00", gender: "nữ" },
      { id: "p70", name: "Mẫu 1970", birth_datetime_local: "1970-06-15T08:00", gender: "nam" },
    ];
    activePersonId.value = "p1";
    fetchSpy = vi.fn(async (url) => {
      if (String(url).includes("/api/natal-universe")) return jsonResp(makeNatal("Tý", 2026));
      if (String(url).includes("/api/tu-vi/luu-nguyet")) return jsonResp(makeRhythm(2026));
      return jsonResp({});
    });
    vi.stubGlobal("fetch", fetchSpy);
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(async () => {
    app?.unmount();
    host?.remove();
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    nhoMui("1970-06-15T08:00", undefined);
    persons.value = prevPersons;
    activePersonId.value = prevActive;
    vi.useRealTimers();
    vi.unstubAllGlobals();
  });

  it("truyền year=2026 (âm lịch VN) tới /api/natal-universe và đổi Nô Bộc/phụ tinh ở nhịp tháng", async () => {
    const { default: DangSonPanel } = await import("./DangSonPanel.vue");
    app = createApp(DangSonPanel);
    app.mount(host);
    const btns = host.querySelectorAll(".ds-btn");
    btns[0].click();
    btns[1].click();
    await flush();

    const natalCalls = fetchSpy.mock.calls.filter(([u]) => String(u).includes("/api/natal-universe"));
    const rhythmCalls = fetchSpy.mock.calls.filter(([u]) => String(u).includes("/api/tu-vi/luu-nguyet"));
    expect(natalCalls).toHaveLength(1);
    expect(rhythmCalls).toHaveLength(1);
    expect(String(natalCalls[0][0])).toContain("year=2026");
    expect(String(rhythmCalls[0][0])).toContain("year_start=2026&year_end=2031");
    expect(host.querySelector(".ds-struct")?.textContent).toContain("Thủy nhị cục");
    expect(host.textContent).toContain("Cộng sự");
    expect(host.textContent).not.toContain("Nô Bộc");
    expect(host.textContent).toContain("Sao phụ");
    expect(host.textContent).not.toContain("(phụ tinh)");

    // Đổi hồ sơ trùng ngày giờ sinh (p1 -> p3): vẫn phải xóa sạch dữ liệu cũ
    const { activePersonId } = await import("../stores/profileStore.js");
    activePersonId.value = "p3";
    await flush();
    expect(host.querySelector(".ds-struct")).toBeNull();
    expect(host.querySelector(".ds-months")).toBeNull();
  });

  it("xóa sạch dữ liệu và bỏ qua phản hồi muộn khi chuyển hồ sơ activePersonId", async () => {
    let resolveLateNatal;
    let resolveLateRhythm;
    fetchSpy.mockImplementation((url) => {
      if (String(url).includes("/api/natal-universe")) {
        return new Promise((r) => { resolveLateNatal = r; });
      }
      return new Promise((r) => { resolveLateRhythm = r; });
    });

    const { default: DangSonPanel } = await import("./DangSonPanel.vue");
    const { activePersonId } = await import("../stores/profileStore.js");
    app = createApp(DangSonPanel);
    app.mount(host);
    const btns = host.querySelectorAll(".ds-btn");
    btns[0].click();
    btns[1].click();
    await flush();

    activePersonId.value = "p2";
    await flush();
    resolveLateNatal(jsonResp(makeNatal("Ngọ", 2026)));
    resolveLateRhythm(jsonResp(makeRhythm(2026, "Tài Bạch")));
    await flush();

    expect(host.querySelector(".ds-struct")).toBeNull();
    expect(host.querySelector(".ds-months")).toBeNull();
  });

  it("báo lỗi role='alert' sạch khi máy chủ trả 500 hoặc payload sai kiểu []", async () => {
    fetchSpy
      .mockResolvedValueOnce(jsonResp({ detail: "raw-boom" }, false, 500))
      .mockResolvedValueOnce(jsonResp([]));
    const { default: DangSonPanel } = await import("./DangSonPanel.vue");
    app = createApp(DangSonPanel);
    app.mount(host);
    const btns = host.querySelectorAll(".ds-btn");
    btns[0].click();
    btns[1].click();
    await flush();

    const alerts = host.querySelectorAll('p.ds-err[role="alert"]');
    expect(alerts).toHaveLength(2);
    expect(alerts[0].textContent).not.toContain("500");
    expect(alerts[0].textContent).not.toContain("raw-boom");
    expect(alerts[1].textContent).toContain("Máy chủ");
    expect(host.querySelector(".ds-months")).toBeNull();
  });

  it("xóa sạch dữ liệu khi đổi mui ADR-0040 và lọc lỗi mạng không lộ thông báo thô", async () => {
    const { activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    activePersonId.value = "p70";
    const { default: DangSonPanel } = await import("./DangSonPanel.vue");
    app = createApp(DangSonPanel);
    app.mount(host);
    const btns = host.querySelectorAll(".ds-btn");
    btns[0].click();
    btns[1].click();
    await flush();
    expect(host.querySelector(".ds-struct")).not.toBeNull();
    expect(host.querySelector(".ds-months")).not.toBeNull();

    nhoMui("1970-06-15T08:00", "Etc/GMT-8");
    await flush();
    expect(host.querySelector(".ds-struct")).toBeNull();
    expect(host.querySelector(".ds-months")).toBeNull();

    // Lỗi mạng (!status) không được lộ chuỗi 'Failed to fetch'
    fetchSpy.mockRejectedValueOnce(new TypeError("Failed to fetch"));
    btns[0].click();
    await flush();
    const errText = host.querySelector('p.ds-err[role="alert"]')?.textContent || "";
    expect(errText).not.toContain("Failed to fetch");
    expect(errText.trim().length).toBeGreaterThan(0);
  });
});
