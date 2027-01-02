import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

import KyMonPanel from "./KyMonPanel.vue";
import MyPublicationsPanel from "./MyPublicationsPanel.vue";
import UserBadge from "./UserBadge.vue";

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

const jsonRes = (body, status = 200) => Promise.resolve(
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }),
);

describe("Ca 397 — A11y modal (role, aria-modal, Escape, focus restore/trap) & CSS mobile", () => {
  let app, host;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    app = null;
    host?.remove();
    host = null;
    document.body.innerHTML = "";
    vi.unstubAllGlobals();
    localStorage.clear();
  });

  it("KyMonPanel .km-modal gắn role=dialog aria-modal aria-labelledby, đóng bằng Escape và khôi phục focus", async () => {
    const cungWiki = {
      Tốn: { zh: "巽", direction: "Đông Nam", ngu_hanh: "Mộc", desc: "Thuận nhập", kinh_dich_que: "Tốn vi Phong" },
    };
    const cellLy = {
      cung_vn: "Ly",
      cung_zh: "離",
      direction: "Nam",
      lo_thu_num: 9,
      is_trung: false,
      than: null,
      tinh: null,
      mon: null,
      thien_ban: null,
      dia_ban: null,
    };
    vi.stubGlobal("fetch", vi.fn((url) => {
      const s = String(url);
      if (s === "/api/ky-mon/wiki") return jsonRes({ wiki: { cung: cungWiki } });
      if (s === "/api/ky-mon/tasks") return jsonRes({ tasks: [] });
      if (s === "/api/ky-mon/cast") {
        return jsonRes({
          ky_mon_state: {
            tiet_khi_vn: "Lập Xuân",
            bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
            palaces: { Ly: cellLy },
            cach_cuc_detected: [],
            paradigm_note: "Tham khảo.",
          },
        });
      }
      return jsonRes({});
    }));

    app = createApp(KyMonPanel);
    app.mount(host);
    await flush();

    host.querySelector(".km-actions .btn-primary").click();
    await flush();

    // Mở chi tiết bàn 3×3
    const summary = host.querySelector(".km-grid-details > summary");
    summary?.click();
    await flush();

    const trigger = host.querySelector(".km-cell-header.km-cell-clickable");
    expect(trigger).not.toBeNull();
    expect(trigger.getAttribute("role")).toBe("button");
    expect(trigger.getAttribute("tabindex")).toBe("0");
    trigger.focus();
    trigger.click();
    await flush();

    const dlg = host.querySelector('.km-modal[role="dialog"][aria-modal="true"]');
    expect(dlg).not.toBeNull();
    const labelId = dlg.getAttribute("aria-labelledby");
    expect(labelId).toBe("km-cung-modal-title");
    expect(dlg.querySelector(`#${labelId}`)?.textContent).toContain("Cung Tốn");

    const closeBtn = dlg.querySelector(".km-modal-close");
    expect(document.activeElement).toBe(closeBtn);

    // Tab giữ focus bên trong modal
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Tab", cancelable: true }));
    expect(dlg.contains(document.activeElement)).toBe(true);

    // Escape đóng modal và trả focus về ô cung vừa mở
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", cancelable: true }));
    await flush();
    expect(host.querySelector(".km-modal-overlay")).toBeNull();
    expect(document.activeElement).toBe(trigger);
  });

  it("MyPublicationsPanel .pub-modal gắn role=dialog aria-modal aria-labelledby, focus trap & khôi phục focus khi Escape", async () => {
    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url).includes("/shares/mine")) return jsonRes({ shares: [] });
      return jsonRes({
        publications: [{ id: 7, title: "Bản lưu thử", person_key: "self", total_chars: 250, formats: {} }],
      });
    }));

    app = createApp(MyPublicationsPanel);
    app.mount(host);
    await flush();

    const openBtn = host.querySelector(".pub-btn-share");
    expect(openBtn).not.toBeNull();
    openBtn.focus();
    openBtn.click();
    await flush();

    const dlg = document.body.querySelector('.pub-modal[role="dialog"][aria-modal="true"]');
    expect(dlg).not.toBeNull();
    const labelId = dlg.getAttribute("aria-labelledby");
    expect(labelId).toBe("pub-share-modal-title");
    expect(dlg.querySelector(`#${labelId}`)?.textContent).toContain("Bản lưu thử");

    const closeBtn = dlg.querySelector(".pub-modal-close");
    expect(document.activeElement).toBe(closeBtn);

    // Shift+Tab từ nút đầu vòng xuống nút cuối trong modal
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Tab", shiftKey: true, cancelable: true }));
    expect(document.activeElement).toBe(dlg.querySelector(".pub-modal-create"));

    // Escape đóng và trả focus về nút Chia sẻ
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", cancelable: true }));
    await flush();
    expect(document.body.querySelector(".pub-modal-bg")).toBeNull();
    expect(document.activeElement).toBe(openBtn);
  });

  it("UserBadge .ub-modal giữ focus trong modal và trả focus về nút mở khi bấm Escape", async () => {
    app = createApp(UserBadge);
    app.mount(host);
    await flush();

    const openBtn = host.querySelector(".ub-guest");
    openBtn.focus();
    openBtn.click();
    await flush();

    const dlg = document.body.querySelector('.ub-modal[role="dialog"][aria-modal="true"]');
    expect(dlg).not.toBeNull();
    expect(dlg.contains(document.activeElement)).toBe(true);

    // Shift+Tab từ nút đầu tiên phải nhảy xuống phần tử cuối trong modal
    const buttons = [...dlg.querySelectorAll('a[href], button:not([disabled]), input:not([disabled])')];
    buttons[0].focus();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Tab", shiftKey: true, cancelable: true }));
    expect(document.activeElement).toBe(buttons[buttons.length - 1]);

    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", cancelable: true }));
    await flush();
    expect(document.body.querySelector(".ub-modal-backdrop")).toBeNull();
    expect(document.activeElement).toBe(openBtn);
  });

  it("App.vue đặt scroll-margin-top trên mobile cho .main-tabs sticky & PhongThuyPanel chặn tràn bảng 360px", () => {
    const appVue = fs.readFileSync(path.resolve(__dirname, "../App.vue"), "utf8");
    expect(appVue).toMatch(/@media\s*\(max-width:\s*980px\)[\s\S]*scroll-margin-top:\s*72px;/);
    expect(appVue).not.toContain("<BookSourceModal");

    const ptVue = fs.readFileSync(path.resolve(__dirname, "./PhongThuyPanel.vue"), "utf8");
    expect(ptVue).toMatch(/\.pt-table-wrap\s*\{[^}]*min-width:\s*0;[^}]*max-width:\s*100%;[^}]*overflow-x:\s*auto;/);
    expect(ptVue).toMatch(/\.pt-panel\s*\{[^}]*min-width:\s*0;[^}]*max-width:\s*100%;/);
    expect(ptVue).toMatch(/\.pt-results\s*\{[^}]*min-width:\s*0;[^}]*max-width:\s*100%;/);
  });
});
