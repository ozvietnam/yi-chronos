/**
 * LaBanNguoiMoi.test.js — khóa chặt ADR-0059 (Phần 1):
 * - La Bàn Người Mới có đúng 4 nhu cầu đời thường, phát event chuyển tab đúng,
 *   phát yi:open-book-source cho mục sách gốc, thu gọn có aria-expanded & localStorage.
 * - Nút tương tác >= 44px, dùng bảng màu --read-*, 0 tím AI, 0 thuật ngữ Tầng 1.
 * - Toàn bộ 25 mục trong NAV_USER_GROUPS của App.vue có phụ đề desc bình dân (6–8 chữ, sạch từ cấm)
 *   và render đầy đủ trong NavDropdown khi mở menu (0062 đã gỡ hoi-hermes).
 */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("./UniverseCore.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./vutru/VuTruLucNay.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./SkyChartPanel.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));

import LaBanNguoiMoi from "./LaBanNguoiMoi.vue";
import App from "../App.vue";
import { currentUser, needsProfileSetup, sessionToken } from "../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../stores/userDataStore.js";

const FORBIDDEN_TERMS = [
  "dụng thần",
  "đại vận",
  "hỉ thần",
  "hỷ thần",
  "kỵ thần",
  "lưu niên",
  "tứ hóa",
  "phi tinh",
  "thể dụng",
  "adr-",
  "pdf",
  "render",
  "llm",
  "api",
  "schema",
  "json",
];

const AI_PURPLE_HEXES = ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"];

function countWords(text) {
  return String(text || "").trim().split(/\s+/).filter(Boolean).length;
}

function readSrc(relPath) {
  return readFileSync(resolve(process.cwd(), relPath), "utf-8");
}

function extractNavUserGroupsFromApp() {
  const appSrc = readSrc("src/App.vue");
  const match = appSrc.match(/const NAV_USER_GROUPS = (\[[\s\S]*?\n\]);/);
  if (!match) throw new Error("Không tìm thấy NAV_USER_GROUPS trong App.vue");
  const items = [];
  const itemRe = /\{\s*id:\s*"([^"]+)",\s*icon:\s*"([^"]+)",\s*label:\s*"([^"]+)"(?:,\s*desc:\s*"([^"]*)")?\s*\}/g;
  let m;
  while ((m = itemRe.exec(match[1])) !== null) {
    items.push({ id: m[1], icon: m[2], label: m[3], desc: m[4] ?? "" });
  }
  return items;
}

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("LaBanNguoiMoi — 4 nhu cầu đời thường & A11y", () => {
  let app;
  let host;

  beforeEach(() => {
    window.localStorage.clear();
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    document.body.innerHTML = "";
  });

  it("hiện đúng 4 thẻ nhu cầu, mặc định mở, phát đúng event chuyển tab và yi:open-book-source", async () => {
    const selected = [];
    const bookEvents = [];
    const onBook = (e) => bookEvents.push(e.detail);
    window.addEventListener("yi:open-book-source", onBook);

    app = createApp(LaBanNguoiMoi, {
      currentYear: 2027,
      onSelect: (payload) => selected.push(payload),
    });
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Hiểu ngay → Nguyên lý → Mở trang sách gốc");
    const cards = [...host.querySelectorAll(".lbnm-card")];
    expect(cards).toHaveLength(4);
    expect(cards.map((c) => c.querySelector(".lbnm-card-title")?.textContent?.trim())).toEqual([
      "Hiểu bản thân",
      "Xem năm 2027",
      "Gỡ rối một việc",
      "Đối chiếu sách gốc",
    ]);

    cards.forEach((c) => c.click());
    await flush();

    expect(selected).toEqual([
      { id: "hieu-ban-than", tab: "hoi-tu" },
      { id: "xem-nam-2027", tab: "tu-vi" },
      { id: "go-roi-mot-viec", tab: "maihoa" },
      { id: "doi-chieu-sach-goc", tab: "library", libSubTab: "sach" },
    ]);
    expect(bookEvents).toHaveLength(1);
    expect(bookEvents[0]).toMatchObject({ source: "la-ban-nguoi-moi", libSubTab: "sach" });

    window.removeEventListener("yi:open-book-source", onBook);
  });

  it("thu gọn / mở rộng cập nhật aria-expanded, ẩn/hiện lưới và ghi nhớ localStorage", async () => {
    app = createApp(LaBanNguoiMoi);
    app.mount(host);
    await flush();

    const toggle = host.querySelector(".lbnm-toggle");
    const grid = host.querySelector("#lbnm-grid");
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    expect(toggle.getAttribute("aria-controls")).toBe("lbnm-grid");
    expect(grid.style.display).not.toBe("none");

    toggle.click();
    await flush();
    expect(toggle.getAttribute("aria-expanded")).toBe("false");
    expect(toggle.textContent).toContain("Mở gợi ý");
    expect(grid.style.display).toBe("none");
    expect(window.localStorage.getItem("yi_la_ban_collapsed")).toBe("1");

    app.unmount();
    app = createApp(LaBanNguoiMoi);
    app.mount(host);
    await flush();
    expect(host.querySelector(".lbnm-toggle").getAttribute("aria-expanded")).toBe("false");
    expect(host.querySelector("#lbnm-grid").style.display).toBe("none");

    host.querySelector(".lbnm-toggle").click();
    await flush();
    expect(window.localStorage.getItem("yi_la_ban_collapsed")).toBeNull();
  });

  it("đạt chuẩn nút >= 44px, dùng hệ màu --read-*, 0 tím AI và sạch từ chuyên môn Tầng 1", () => {
    const src = readSrc("src/components/LaBanNguoiMoi.vue");
    const lower = src.toLowerCase();

    expect(src).toContain("min-height: 44px;");
    expect(src).toContain("min-width: 44px;");
    expect(src).toMatch(/\.lbnm-card\s*\{[\s\S]*?min-height:\s*(5[6-9]|[6-9]\d)px;/);
    expect(src).toContain("var(--read-surface)");
    expect(src).toContain("var(--read-border)");
    for (const hex of AI_PURPLE_HEXES) {
      expect(lower).not.toContain(hex);
    }
    const visibleText = src.slice(src.indexOf("const needs"), src.indexOf("</template>")).toLowerCase();
    for (const term of FORBIDDEN_TERMS) {
      expect(visibleText).not.toContain(term);
    }
  });
});

describe("NAV_USER_GROUPS & App.vue — phụ đề bình dân 6–8 chữ và listener yi:open-book-source", () => {
  let app;
  let host;

  beforeEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        status: 200,
        headers: { get: () => "application/json" },
        json: async () => ({}),
        text: async () => "{}",
      })),
    );
    if (!window.matchMedia) {
      window.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
    }
    window.scrollTo = () => {};
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    vi.unstubAllGlobals();
  });

  it("toàn bộ 25 mục NAV_USER_GROUPS đều có phụ đề desc thuần Việt 6–8 chữ và không dính từ cấm", () => {
    const items = extractNavUserGroupsFromApp();
    expect(items).toHaveLength(25);

    for (const item of items) {
      const wc = countWords(item.desc);
      expect(item.desc, `Thiếu desc cho mục ${item.id}`).toBeTruthy();
      expect(wc, `desc mục ${item.id} ("${item.desc}") có ${wc} chữ`).toBeGreaterThanOrEqual(6);
      expect(wc, `desc mục ${item.id} ("${item.desc}") có ${wc} chữ`).toBeLessThanOrEqual(8);
      const lower = item.desc.toLowerCase();
      for (const term of FORBIDDEN_TERMS) {
        expect(lower, `desc mục ${item.id} chứa từ cấm "${term}"`).not.toContain(term);
      }
    }
  });

  it("đăng nhập hiện La Bàn Người Mới, mở 4 nhóm đều hiện phụ đề .nav-dd-desc và bắt được yi:open-book-source", async () => {
    currentUser.value = { id: 42, email: "reader@example.com", display_name: "Người Đọc", role: "user" };
    sessionToken.value = "tok-la-ban";
    needsProfileSetup.value = false;
    apiPersons.value = [];
    apiActivePersonKey.value = null;

    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    // La Bàn hiện ngay trên trang đầu khi đã đăng nhập
    expect(host.querySelector(".lbnm")).not.toBeNull();

    // Mở lần lượt 4 nhóm menu để kiểm phụ đề thực sự render cho đủ 25 mục
    const triggers = [...host.querySelectorAll(".main-tabs .nav-dd-trigger")];
    expect(triggers).toHaveLength(4);
    let renderedDescCount = 0;
    for (const trig of triggers) {
      trig.click();
      await flush();
      const openMenu = [...document.body.querySelectorAll(".nav-dd-menu")].find(
        (el) => el.style.display !== "none"
      );
      expect(openMenu).toBeTruthy();
      const menuItems = [...openMenu.querySelectorAll(".nav-dd-item")];
      for (const mi of menuItems) {
        const descEl = mi.querySelector(".nav-dd-desc");
        expect(descEl?.textContent?.trim(), `Thiếu .nav-dd-desc ở ${mi.textContent}`).toBeTruthy();
        renderedDescCount += 1;
      }
    }
    expect(renderedDescCount).toBe(25);

    // Phát sự kiện yi:open-book-source có preventDefault (khi modal đã nhận) → ở lại trang đầu
    const intercept = (e) => { e.preventDefault(); };
    window.addEventListener("yi:open-book-source", intercept);
    window.dispatchEvent(new CustomEvent("yi:open-book-source", { cancelable: true, detail: { libSubTab: "sach" } }));
    await flush();
    expect(host.querySelector('section[aria-label="Thư viện"]')).toBeNull();
    expect(host.querySelector(".lbnm")).not.toBeNull();
    window.removeEventListener("yi:open-book-source", intercept);

    // Phát sự kiện yi:open-book-source → App chuyển sang Thư viện sách cổ số hóa
    window.dispatchEvent(new CustomEvent("yi:open-book-source", { detail: { libSubTab: "sach" } }));
    await flush();
    expect(host.querySelector('section[aria-label="Thư viện"]')).not.toBeNull();
    expect(host.querySelector(".lbnm")).toBeNull();
  });

  it("khách chưa đăng nhập không thấy La Bàn Người Mới", async () => {
    currentUser.value = null;
    sessionToken.value = null;
    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();
    expect(host.querySelector(".lbnm")).toBeNull();
  });
});
