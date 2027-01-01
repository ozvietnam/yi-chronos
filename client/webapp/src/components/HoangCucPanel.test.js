import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

const SAMPLE_THE_CUC = {
  status: "ok",
  vi_tri: {
    year: 2027,
    can_chi: "Đinh Mùi",
    nguyen: { label: "Nguyên Giáp Tý", start: 1, end: 129600 },
    hoi: { label: "Hội Ngọ", note: "trung điểm chu kỳ" },
    van: { label: "Vận Quý Mão", start: 1984, end: 2343 },
    the: { label: "Thế Đinh Mùi", start: 2014, end: 2043, nam_trong_the: 14, so_toan_nguyen: 72 },
  },
  nam_que: { han: "困", viet: "Trạch Thủy Khốn", the_que: "Đỉnh" },
  atoms_lien_quan: [],
};

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("HoangCucPanel", () => {
  let app, host, prevPersons, prevActive, origClip;

  beforeEach(async () => {
    origClip = navigator.clipboard;
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    prevPersons = persons.value;
    prevActive = activePersonId.value;
    persons.value = [{
      id: "hc-test-id",
      name: "Nguyễn Văn Mẫu",
      birth_datetime_local: "1990-05-15T08:00",
      gender: "nam",
    }];
    activePersonId.value = "hc-test-id";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/hoang-cuc/the-cuc")) {
        return { ok: true, status: 200, json: async () => SAMPLE_THE_CUC };
      }
      if (u.includes("/api/hoang-cuc/timeline")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(async () => {
    app?.unmount();
    host?.remove();
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = prevPersons;
    activePersonId.value = prevActive;
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    vi.unstubAllGlobals();
  });

  it("định vị Nguyên–Hội–Vận–Thế và sao chép tóm tắt không kèm năm sinh/tuổi/tên cá nhân", async () => {
    const copied = [];
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();

    const copyBtn = host.querySelector('[data-test="hc-copy-btn"]');
    expect(copyBtn).toBeTruthy();
    copyBtn.click();
    await flush();

    expect(copied.length).toBe(1);
    expect(copied[0]).toContain("Năm 2027 (Đinh Mùi)");
    expect(copied[0]).toContain("Nguyên Giáp Tý");
    expect(copied[0]).toContain("Trạch Thủy Khốn");
    expect(copied[0]).toContain("kinhdich.online");
    expect(copied[0]).not.toMatch(/1990|Nguyễn Văn Mẫu|hc-test-id|person_key|37 tuổi|tuổi cá nhân\s*\d/i);

    const status = host.querySelector('[data-test="hc-copy-status"]');
    expect(status?.getAttribute("role")).toBe("status");
    expect(status?.getAttribute("aria-live")).toBe("polite");

    host.querySelector(".hc-form button").click();
    await flush();
    expect(host.querySelector('[data-test="hc-copy-status"]')).toBeNull();
  });

  it("báo lỗi thân thiện khi trình duyệt từ chối clipboard", async () => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
    });
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();

    host.querySelector('[data-test="hc-copy-btn"]').click();
    await flush();
    expect(host.querySelector('[data-test="hc-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");
  });

  it("gắn role='alert' cho thông báo lỗi định vị Hoàng Cực", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: false,
      status: 500,
      json: async () => ({ detail: "Lỗi máy chủ" }),
    })));
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();
    const errEl = host.querySelector('p.hc-err[role="alert"]');
    expect(errEl).toBeTruthy();
    expect(errEl?.textContent.trim().length).toBeGreaterThan(0);
  });

  it("chuẩn hóa alias gender ('nu'/'female'/NFD) khi dựng URL do-nam.svg", async () => {
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = [{
      id: "hc-nu-id",
      name: "Mẫu Nữ",
      birth_datetime_local: "1992-07-07T08:00",
      gender: "nu",
    }];
    activePersonId.value = "hc-nu-id";
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();
    const img = host.querySelector('img[src*="/api/hoang-cuc/do-nam.svg"]');
    expect(img).toBeTruthy();
    expect(decodeURIComponent(img.getAttribute("src"))).toContain("gender=nữ");
  });

  it("không nhân đôi biểu tượng 👤 khi activePerson mang nhãn Hồ sơ từ liên kết (YICHRONOS-344-P2-01)", async () => {
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = [{
      id: "hc-url-guest",
      name: "👤 Hồ sơ từ liên kết",
      birth_datetime_local: "1990-01-15T06:00",
      gender: "nam",
    }];
    activePersonId.value = "hc-url-guest";
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();
    const me = host.querySelector(".hc-me")?.textContent || "";
    expect(me).toContain("Hồ sơ từ liên kết");
    expect(me).not.toContain("URL");
    expect(me).not.toContain("👤 👤");
    expect((me.match(/👤/g) || []).length).toBe(1);
  });

  it("hiện 2 thẻ Cặp Hình Tượng Kép cho quẻ năm khác thượng/hạ, gộp 1 thẻ khi thuần quái và chặn __proto__ (0054)", async () => {
    let payload = {
      ...SAMPLE_THE_CUC,
      nam_que: { han: "革", viet: "Cách", the_que: "Cách", upper_trigram: "Đoài", lower_trigram: "Ly" },
    };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/hoang-cuc/the-cuc")) return { ok: true, status: 200, json: async () => payload };
      if (u.includes("/api/hoang-cuc/timeline")) return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
    app = createApp(HoangCucPanel);
    app.mount(host);
    await flush();

    const hint = host.querySelector(".hc-hint")?.textContent || "";
    expect(/[\u4e00-\u9fff]/.test(hint)).toBe(false);
    let cards = host.querySelectorAll('[data-test="hoang-cuc-dual-imagery"] .hc-dual-card');
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Ngoại quái (bối cảnh ngoài) · Đoài");
    expect(cards[1].textContent).toContain("Nội quái (nội lực trong) · Ly");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[0].textContent).toContain("Cách giữ nhịp:");

    payload = {
      ...SAMPLE_THE_CUC,
      nam_que: { han: "乾", viet: "Càn", the_que: "Càn", upper_trigram: "Càn", lower_trigram: "Càn" },
    };
    host.querySelector(".hc-form button").click();
    await flush();
    cards = host.querySelectorAll('[data-test="hoang-cuc-dual-imagery"] .hc-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Ngoại & Nội quái đồng khí · Càn");

    payload = {
      ...SAMPLE_THE_CUC,
      nam_que: { han: "x", viet: "x", upper_trigram: "__proto__", lower_trigram: "constructor" },
    };
    host.querySelector(".hc-form button").click();
    await flush();
    expect(host.querySelector('[data-test="hoang-cuc-dual-imagery"]')).toBeNull();
    expect(host.textContent).not.toContain("[object Object]");
    expect(host.textContent).not.toContain("[native code]");
  });

  it("ngày 02/01/2027 (trước Tết Đinh Mùi 06/02/2027): ghi chú năm âm Bính Ngọ 2026, tuổi dương/âm, ẩn chữ Hán 师 và giải thích nhãn Đời sống 2027", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2027-01-02T03:00:00Z"));
    const copied = [];
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });
    const payload2026 = {
      status: "ok",
      vi_tri: {
        year: 2026,
        can_chi: "Bính Ngọ",
        nguyen: { label: "Nguyên Giáp Tý", start: 1, end: 129600 },
        hoi: { label: "Hội Ngọ", note: "trung điểm chu kỳ" },
        van: { label: "Vận Quý Mão", start: 1984, end: 2343 },
        the: { label: "Thế Đinh Mùi", start: 2014, end: 2043, nam_trong_the: 13, so_toan_nguyen: 72 },
      },
      nam_que: { han: "师", viet: "Sư", the_que: "Đỉnh", upper_trigram: "Khôn", lower_trigram: "Khảm" },
      atoms_lien_quan: [],
    };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/hoang-cuc/the-cuc")) return { ok: true, status: 200, json: async () => payload2026 };
      if (u.includes("/api/hoang-cuc/timeline")) return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    try {
      const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
      app = createApp(HoangCucPanel);
      app.mount(host);
      await flush();

      const me = host.querySelector(".hc-me")?.textContent || "";
      expect(me).toContain("36 tuổi dương · 37 tuổi âm lịch");
      expect(me).toContain("năm âm lịch Bính Ngọ 2026 (trước Tết Đinh Mùi 06/02/2027)");

      const nq = host.querySelector(".hc-namque")?.textContent || "";
      expect(nq).toContain("Năm-quẻ 2026");
      expect(nq).toContain("năm âm lịch Bính Ngọ 2026 (trước Tết Đinh Mùi 06/02/2027)");
      expect(nq).toContain("36 tuổi dương · 37 tuổi âm lịch");
      expect(nq).toContain("Sư");
      expect(nq).not.toContain("师");

      const scope = host.querySelector(".hc-dual-scope")?.textContent || "";
      expect(scope).toContain("Đời sống 2027");
      expect(scope).toContain("năm âm lịch Bính Ngọ 2026");

      host.querySelector('[data-test="hc-copy-btn"]').click();
      await flush();
      expect(copied[0]).toContain("Năm-quẻ: Sư");
      expect(copied[0]).not.toContain("师");
    } finally {
      vi.useRealTimers();
    }
  });

  it("sau Tết Đinh Mùi (07/02/2027): không còn ghi chú trước Tết Đinh Mùi và tính đúng tuổi 37 dương / 38 âm", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2027-02-07T03:00:00Z"));
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/hoang-cuc/the-cuc")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            ...SAMPLE_THE_CUC,
            nam_que: { ...SAMPLE_THE_CUC.nam_que, upper_trigram: "Càn", lower_trigram: "Cấn" },
          }),
        };
      }
      if (u.includes("/api/hoang-cuc/timeline")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    try {
      const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
      app = createApp(HoangCucPanel);
      app.mount(host);
      await flush();

      const me = host.querySelector(".hc-me")?.textContent || "";
      expect(me).toContain("37 tuổi dương · 38 tuổi âm lịch");
      expect(me).not.toContain("trước Tết Đinh Mùi");
      expect(host.querySelector('[data-test="hoang-cuc-dual-imagery"]')).toBeTruthy();
      expect(host.querySelector(".hc-dual-scope")).toBeNull();
    } finally {
      vi.useRealTimers();
    }
  });

  it("tự nhập năm 2025 / 2030 trong ngày 02/01/2027 không hiện chú thích trước Tết Đinh Mùi trên Năm-quẻ", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2027-01-02T03:00:00Z"));
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/hoang-cuc/the-cuc")) {
        const y = Number(new URL(u, "http://local").searchParams.get("year"));
        return {
          ok: true,
          status: 200,
          json: async () => ({
            ...SAMPLE_THE_CUC,
            vi_tri: { ...SAMPLE_THE_CUC.vi_tri, year: y, can_chi: y === 2025 ? "Ất Tỵ" : "Canh Tuất" },
            nam_que: { han: "革", viet: "Cách", the_que: "Đỉnh", upper_trigram: "Đoài", lower_trigram: "Ly" },
          }),
        };
      }
      if (u.includes("/api/hoang-cuc/timeline")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", marks: [] }) };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    try {
      const { default: HoangCucPanel } = await import("./HoangCucPanel.vue");
      app = createApp(HoangCucPanel);
      app.mount(host);
      await flush();

      const yearInput = host.querySelector('.hc-form input[type="number"]');
      const locateBtn = host.querySelector(".hc-form button");
      for (const y of [2025, 2030]) {
        yearInput.value = String(y);
        yearInput.dispatchEvent(new Event("input"));
        locateBtn.click();
        await flush();

        const nq = host.querySelector(".hc-namque")?.textContent || "";
        expect(nq).toContain(`Năm-quẻ ${y}`);
        expect(nq).not.toContain("trước Tết Đinh Mùi");
        expect(host.querySelector(".hc-pos")?.textContent).not.toContain("năm âm lịch Bính Ngọ 2026");
        const scope = host.querySelector(".hc-dual-scope")?.textContent || "";
        expect(scope).toContain(`năm ${y}`);
        expect(scope).not.toContain("Bính Ngọ 2026");
      }
    } finally {
      vi.useRealTimers();
    }
  });
});
