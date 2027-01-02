import fs from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
  window.history.replaceState({}, "", "/");
});

describe("GieoDuyenPanel — ghi chú tỷ lệ nền thực chứng & liên kết PDF (Đợt 229)", () => {
  it("hiển thị ghi chú đối xứng 10.000 cặp, tỷ lệ nền không lộ mã L4–L5 và liên kết PDF an toàn", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "guest" }),
    })));
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      const note = host.querySelector('[data-test="gieo-duyen-base-rate-note"]')?.textContent || "";
      expect(note).toContain("10.000");
      expect(note).toContain("0,00%");
      expect(note).toContain("2,82%");
      expect(note).toContain("1,00%");
      expect(note).toContain("2,00%");
      expect(note).toContain("35,67%");
      expect(note).toContain("214/600");
      expect(note).toContain("một phía");
      expect(note).not.toContain("L4–L5");

      const link = host.querySelector('[data-test="gieo-duyen-pdf-link"]');
      expect(link?.getAttribute("href")).toBe(
        "/api/library/restored-books/tinh-duyen-lien-mon-thuc-chung-tong-hop/export-pdf",
      );
      expect(link?.getAttribute("target")).toBe("_blank");
      expect(link?.getAttribute("rel")).toBe("noopener noreferrer");
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("hiện lời nhắc + nút mở tab Hồ sơ khi chưa chọn ngày sinh (YICHRONOS-343-P2-02)", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => ({ status: "guest" }) })));
    const navEvents = [];
    const onNav = (e) => navEvents.push(e.detail);
    window.addEventListener("yi-nav-tab", onNav);
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      const hint = host.querySelector('[data-test="gieo-duyen-missing-birth"]');
      expect(hint).not.toBeNull();
      expect(hint.textContent).toContain("Nhập ngày sinh");
      const cta = host.querySelector("button.gd-run");
      expect(cta).not.toBeNull();
      expect(cta.disabled).toBe(false);
      cta.click();
      const { nextTick } = await import("vue");
      await nextTick();
      expect(host.querySelector('.gd-err[role="alert"]')?.textContent).toContain("chọn hồ sơ hoặc nhập ngày sinh");
      const btn = hint.querySelector("button");
      expect(btn).not.toBeNull();
      btn.click();
      expect(navEvents).toEqual(["profiles"]);
    } finally {
      window.removeEventListener("yi-nav-tab", onNav);
      app.unmount();
      host.remove();
    }
  });

  it("dịch lỗi HTTP 429 tuvi_cast/rate_limited sang tiếng Việt thân thiện trên Xem duyên của tôi (YICHRONOS-343-P2-01)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/duyen")) {
        return {
          ok: false,
          status: 429,
          json: async () => ({
            ok: false,
            error: "rate_limited",
            detail: "Vượt giới hạn tuvi_cast: tối đa 120 lần / 3600s. Thử lại sau.",
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "guest" }) };
    }));
    const { nextTick, ref } = await import("vue");
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activeBirthDatetime: ref("1990-05-15T10:30"),
        activePerson: ref({ name: "Test", gender: "nam" }),
      };
    });
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      await nextTick();
      const runBtn = host.querySelector("button.gd-run");
      expect(runBtn.hasAttribute("disabled")).toBe(false);
      runBtn.click();
      await vi.waitFor(() => {
        const errText = host.querySelector(".gd-err")?.textContent || "";
        expect(errText).toContain("Bạn vừa thử khá nhiều lần");
        expect(errText).not.toMatch(/tuvi_cast|3600s|rate_limited/);
      });
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      app.unmount();
      host.remove();
    }
  });

  it("dịch lỗi HTTP 502 kèm JSON null an toàn sang câu tiếng Việt thân thiện", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/duyen")) {
        return {
          ok: false,
          status: 502,
          json: async () => null,
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "guest" }) };
    }));
    const { nextTick, ref } = await import("vue");
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activeBirthDatetime: ref("1990-05-15T10:30"),
        activePerson: ref({ name: "Test", gender: "nam" }),
      };
    });
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      await nextTick();
      host.querySelector("button.gd-run").click();
      await vi.waitFor(() => {
        const errText = host.querySelector(".gd-err")?.textContent || "";
        expect(errText).toContain("Máy chủ đang bận");
      });
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      app.unmount();
      host.remove();
    }
  });
});

describe("GieoDuyenPanel — Ca 381: responsive .gd-other-row & tiêu đề Tình duyên theo giới tính", () => {
  it("gắn class riêng cho input tên/select giới tính trong .gd-other-row và override width: 100% ở desktop + grid ở <=640px", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "guest" }),
    })));
    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    app.mount(host);
    try {
      const modeBtns = [...host.querySelectorAll(".gd-mode button")];
      modeBtns.find((b) => b.textContent.includes("So nhiều người")).click();
      await nextTick();

      const rows = host.querySelectorAll(".gd-other-row");
      expect(rows.length).toBeGreaterThanOrEqual(2);
      for (const row of rows) {
        const nameInput = row.querySelector("input.gd-other-name");
        const genderSelect = row.querySelector("select.gd-other-gender");
        const pickerSel = row.querySelector(".pp .pp-sel");
        expect(nameInput).not.toBeNull();
        expect(nameInput.getAttribute("style") || "").not.toContain("flex:1");
        expect(genderSelect).not.toBeNull();
        expect(pickerSel).not.toBeNull();
      }

      const src = fs.readFileSync(path.resolve(process.cwd(), "src/components/GieoDuyenPanel.vue"), "utf8");
      const styleBlock = src.slice(src.indexOf("<style scoped>"));
      expect(styleBlock).toMatch(/\.gd-other-row\s*\{[^}]*flex-wrap:\s*wrap/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-name\s*\{[^}]*width:\s*auto/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-name\s*\{[^}]*min-width:\s*120px/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-gender\s*\{[^}]*flex:\s*0\s+0\s+128px/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-gender\s*\{[^}]*width:\s*auto/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-gender\s*\{[^}]*min-width:\s*128px/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+\.gd-other-gender\s*\{[^}]*min-height:\s*44px/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+:deep\(\.pp-sel\)\s*\{[^}]*width:\s*auto/);
      expect(styleBlock).toMatch(/\.gd-other-row\s+:deep\(\.pp-sel\)\s*\{[^}]*min-width:\s*0/);
      expect(styleBlock).toMatch(/@media\s*\(max-width:\s*640px\)\s*\{[\s\S]*?\.gd-other-row\s*\{[^}]*display:\s*grid/);
      expect(styleBlock).toMatch(/@media\s*\(max-width:\s*640px\)\s*\{[\s\S]*?\.gd-other-row\s+\.gd-other-gender\s*\{[^}]*width:\s*100%[^}]*min-width:\s*0[^}]*min-height:\s*44px/);
      expect(styleBlock).toMatch(/\.gd-other-gender:last-child\s*\{[^}]*grid-column:\s*1\s*\/\s*-1/);
      expect(styleBlock).not.toMatch(/transition\s*:\s*all\b/i);
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("hiển thị tiêu đề tab Tình duyên đúng theo giới tính từ URL, props và hồ sơ (không mặc định Nữ mệnh)", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "guest" }),
    })));
    const { ref } = await import("vue");

    // 1. Không xác định giới tính -> "💍 Tình duyên"
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return { ...actual, activePerson: ref(null), activeBirthDatetime: ref("") };
    });
    const { default: PanelUnknown } = await import("./GieoDuyenPanel.vue");
    let host = document.createElement("div");
    document.body.appendChild(host);
    let app = createApp(PanelUnknown);
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Tình duyên");
    } finally {
      app.unmount();
      host.remove();
    }

    // 2. URL mang ?gender=nam -> "💍 Nam mệnh — Tình duyên"
    window.history.replaceState({}, "", "/?birth=1990-05-15T10:30&gender=nam");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(PanelUnknown);
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Nam mệnh — Tình duyên");
    } finally {
      app.unmount();
      host.remove();
    }

    // 3. URL slug kabala mang -nu -> "💍 Nữ mệnh — Tình duyên"
    window.history.replaceState({}, "", "/?birth=1992-03-14-08-nu");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(PanelUnknown);
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Nữ mệnh — Tình duyên");
    } finally {
      app.unmount();
      host.remove();
    }

    // 4. Props gender="nam" thắng khi hồ sơ trống hoặc khác
    window.history.replaceState({}, "", "/");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(PanelUnknown, { gender: "nam" });
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Nam mệnh — Tình duyên");
    } finally {
      app.unmount();
      host.remove();
    }

    // 5. Hồ sơ activePerson mang gender="nữ" -> "💍 Nữ mệnh — Tình duyên"
    vi.doUnmock("../stores/userDataStore.js");
    vi.resetModules();
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activePerson: ref({ name: "Lan", gender: "nữ", birth_datetime_local: "1994-08-20T09:00" }),
        activeBirthDatetime: ref("1994-08-20T09:00"),
      };
    });
    const { default: PanelFemale } = await import("./GieoDuyenPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(PanelFemale);
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Nữ mệnh — Tình duyên");
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      app.unmount();
      host.remove();
    }

    // 6. NFD "nư\u0303" / "NƯ\u0303" và "male"/"female" chuẩn hoá đúng
    for (const [input, expected] of [
      ["nư\u0303", "💍 Nữ mệnh — Tình duyên"],
      ["NƯ\u0303", "💍 Nữ mệnh — Tình duyên"],
      ["female", "💍 Nữ mệnh — Tình duyên"],
      ["male", "💍 Nam mệnh — Tình duyên"],
    ]) {
      vi.resetModules();
      vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
        const actual = await importOriginal();
        return { ...actual, activePerson: ref(null), activeBirthDatetime: ref("") };
      });
      const { default: PanelNfd } = await import("./GieoDuyenPanel.vue");
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp(PanelNfd, { gender: input });
      app.mount(host);
      try {
        [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
        await nextTick();
        expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe(expected);
      } finally {
        vi.doUnmock("../stores/userDataStore.js");
        app.unmount();
        host.remove();
      }
    }

    // 7. activePerson có gender rỗng thì KHÔNG fallback sang currentPerson.gender
    vi.resetModules();
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activePerson: ref({ name: "Người xem", gender: "", birth_datetime_local: "1995-01-01T09:00" }),
        activeBirthDatetime: ref("1995-01-01T09:00"),
      };
    });
    vi.doMock("../stores/authStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        currentPerson: ref({ name: "Chủ TK", gender: "nữ" }),
      };
    });
    const { default: PanelNoLeak } = await import("./GieoDuyenPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(PanelNoLeak);
    app.mount(host);
    try {
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      expect(host.querySelector("section.gd-tool h3")?.textContent?.trim()).toBe("💍 Tình duyên");
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
      vi.doUnmock("../stores/authStore.js");
      app.unmount();
      host.remove();
    }
  });
});

describe("GieoDuyenPanel — decisions/0062: 0 xu mặt tiền (Ca 400 Wave 54)", () => {
  const XU_PRICE_LEAK_RE = /19\s*xu|30\s*xu|50\s*xu|99\s*xu|1\s*xu\s*=|không đủ xu|trừ xu|mở ví|điểm danh nhận xu|mã quà|số dư:/i;

  it("source sạch 30/50/99 xu, charged_xu, xu_balance và hướng dẫn mở ví", () => {
    const src = fs.readFileSync(path.resolve(process.cwd(), "src/components/GieoDuyenPanel.vue"), "utf8");
    expect(src).not.toMatch(XU_PRICE_LEAK_RE);
    expect(src).not.toMatch(/charged_xu|xu_balance|NapXuQrModal/);
  });

  it("hiển thị nhãn hồ sơ nội bộ ở Tình duyên, Phác họa và Song phái; xử lý 402 và 200 không lộ xu", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/auth/me")) {
        return { ok: true, status: 200, json: async () => ({ status: "ok", user: { id: 1, role: "user" }, person: null }) };
      }
      if (u.includes("/api/cross-paradigm/hon-nhan")) {
        return { ok: false, status: 402, json: async () => ({ detail: { need_xu: 30, xu_balance: 0 } }) };
      }
      if (u.includes("/api/cross-paradigm/tinh-duyen/phac-hoa")) {
        return { ok: false, status: 402, json: async () => ({ detail: { need_xu: 50, xu_balance: 5 } }) };
      }
      if (u.includes("/api/cross-paradigm/tinh-duyen")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            cached: false,
            charged_xu: 30,
            xu_balance: 120,
            display: { sections: [{ id: "ph", kind: "cta", title: "Phác họa", action: "/api/cross-paradigm/tinh-duyen/phac-hoa" }] },
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({ status: "ok" }) };
    }));

    const auth = await import("../stores/authStore.js");
    auth.authReady.value = true;
    auth.currentUser.value = { id: 1, role: "user" };
    auth.sessionToken.value = "tok-0062";

    const { default: GieoDuyenPanel } = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(GieoDuyenPanel);
    const vm = app.mount(host);
    try {
      // Tab Đã có đôi -> nút luận sâu song phái không chứa 30 xu; 402 không lộ xu
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Đã có đôi")).click();
      await nextTick();
      const spBtn = host.querySelector(".gd-sp-open");
      expect(spBtn?.textContent).toContain("hồ sơ nội bộ");
      expect(spBtn?.textContent).not.toMatch(XU_PRICE_LEAK_RE);
      await vm.$.setupState.openSongPhai();
      await nextTick();
      expect(vm.$.setupState.spErr).toContain("hồ sơ nội bộ");
      expect(vm.$.setupState.spErr).not.toMatch(XU_PRICE_LEAK_RE);

      // Tab Tình duyên -> nút xem không chứa 30 xu; 200 có charged_xu/xu_balance cũng không lộ xu
      [...host.querySelectorAll(".gd-mode button")].find((b) => b.textContent.includes("Tình duyên")).click();
      await nextTick();
      const tdBtn = host.querySelector("button.gd-run");
      expect(tdBtn?.textContent).toContain("hồ sơ nội bộ");
      expect(tdBtn?.textContent).not.toMatch(XU_PRICE_LEAK_RE);
      await vm.$.setupState.runTinhDuyen();
      await nextTick();
      expect(host.textContent).not.toMatch(XU_PRICE_LEAK_RE);
      expect(host.textContent).not.toContain("120");

      // Mở form Phác họa -> nút không chứa 50 xu; 402 không lộ xu
      const openPh = [...host.querySelectorAll("button.gd-soft-btn")].find((b) => b.textContent.includes("Phác họa"));
      expect(openPh).toBeTruthy();
      openPh.click();
      await nextTick();
      const phBtn = host.querySelector(".gd-ph-run");
      expect(phBtn?.textContent).toContain("hồ sơ nội bộ");
      expect(phBtn?.textContent).not.toMatch(XU_PRICE_LEAK_RE);
      await vm.$.setupState.runPhacHoa();
      await nextTick();
      expect(vm.$.setupState.phErr).toContain("hồ sơ nội bộ");
      expect(vm.$.setupState.phErr).not.toMatch(XU_PRICE_LEAK_RE);

      // Trường hợp cached=true -> thông báo bản đã lưu sạch chữ "trừ xu"
      vm.$.setupState.tdRes = { cached: true, display: { sections: [] } };
      await nextTick();
      expect(host.textContent).toContain("Bản đã lưu trong hồ sơ nội bộ");
      expect(host.textContent).not.toMatch(XU_PRICE_LEAK_RE);

      // Trường hợp runTinhDuyen nhận HTTP 402 -> không lộ xu
      vi.stubGlobal("fetch", vi.fn(async () => ({
        ok: false,
        status: 402,
        json: async () => ({ detail: { need_xu: 30, xu_balance: 0 } }),
      })));
      await vm.$.setupState.runTinhDuyen();
      await nextTick();
      expect(vm.$.setupState.tdErr).toContain("hồ sơ nội bộ");
      expect(vm.$.setupState.tdErr).not.toMatch(XU_PRICE_LEAK_RE);
    } finally {
      auth.currentUser.value = null;
      auth.sessionToken.value = null;
      app.unmount();
      host.remove();
    }
  });
});
