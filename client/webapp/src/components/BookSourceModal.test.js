import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import BookSourceModal from "./BookSourceModal.vue";
import GlobalBookSourceModal from "./GlobalBookSourceModal.vue";
import {
  BOOK_SOURCE_EVENT,
  closeBookSource,
  matchQuoteIndex,
  resolveBookSourceDetail,
  sanitizeBookSlug,
  splitTextWithHighlight,
} from "../composables/useBookSourceModal.js";

const SAMPLE_BOOK_CONTENT = {
  status: "ok",
  book_id: "chu-dich-ban-nghia",
  title: "Chu Dịch Bản Nghĩa",
  title_orig: "周易本義",
  author: "Chu Hi",
  subject_label: "Kinh Dịch & Triết học",
  public_domain: true,
  source_license_spdx: "PUBLIC-DOMAIN",
  content_md: [
    "## Chương 1: Đạo lý quẻ Kiền",
    "Kiền: Nguyên, Hanh, Lợi, Trinh.",
    "Thử an toàn: <script>window.__xss=1</script> và <img src=x onerror=alert(1)>",
  ].join("\n"),
};

const SAMPLE_MONOGRAPH = {
  title_vi: "Chuyên khảo Thái Âm tại Tý",
  title_zh: "太陰居子",
  source_license_spdx: "PUBLIC-DOMAIN",
  summary_vi: "Tổng hợp cấu trúc ánh sáng và nhịp nghỉ.",
  source_quote_zh: "太陰居子",
  discourse_claims: [{ claim_id: "c1", statement_vi: "Ưu tiên chiều sâu tĩnh lặng." }],
};

async function flush(times = 5) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

let mountedApp = null;
let rootEl = null;

function mountGlobal() {
  rootEl = document.createElement("div");
  document.body.appendChild(rootEl);
  mountedApp = createApp(GlobalBookSourceModal);
  mountedApp.mount(rootEl);
  return rootEl;
}

function mountDirect(props) {
  rootEl = document.createElement("div");
  document.body.appendChild(rootEl);
  mountedApp = createApp(BookSourceModal, props);
  mountedApp.mount(rootEl);
  return rootEl;
}

beforeEach(() => {
  closeBookSource();
  document.body.innerHTML = "";
});

afterEach(() => {
  closeBookSource();
  if (mountedApp) {
    mountedApp.unmount();
    mountedApp = null;
  }
  if (rootEl && rootEl.parentNode) {
    rootEl.parentNode.removeChild(rootEl);
    rootEl = null;
  }
  vi.unstubAllGlobals();
  delete window.__xss;
});

describe("useBookSourceModal helpers", () => {
  it("matchQuoteIndex chuẩn hóa NFC, khớp tuyến tính không phân biệt hoa/thường và không ReDoS", () => {
    const text = "Đầu đoạn   Kiền: Nguyên,\nHanh, Lợi, Trinh.   Cuối đoạn";
    expect(matchQuoteIndex(text, "kiền: nguyên, hanh, lợi, trinh.")).toBe(11);
    expect(matchQuoteIndex(text, "không có trong văn bản")).toBe(-1);

    const nfdText = "Kiền: Nguyên, Hanh".normalize("NFD");
    expect(matchQuoteIndex(nfdText, "Kiền: Nguyên".normalize("NFC"))).toBe(0);
    expect(splitTextWithHighlight(nfdText, "Kiền: Nguyên".normalize("NFC"))[0]).toEqual({
      text: "Kiền: Nguyên",
      highlight: true,
    });

    const hostile = `${"a".repeat(200)}([a+]+)+$`;
    const t0 = Date.now();
    expect(matchQuoteIndex("abc ".repeat(200), hostile)).toBe(-1);
    expect(Date.now() - t0).toBeLessThan(100);
  });

  it("sanitizeBookSlug và resolveBookSourceDetail chặn traversal, non-PD và bỏ qua libSubTab trần", () => {
    expect(sanitizeBookSlug("../etc/passwd")).toBe("");
    expect(sanitizeBookSlug("a/b")).toBe("");
    expect(sanitizeBookSlug("chu-dich-ban-nghia")).toBe("chu-dich-ban-nghia");

    // Chỉ có libSubTab (từ LaBanNguoiMoi) → null để App.vue chuyển tab Thư viện
    expect(resolveBookSourceDetail({ source: "la-ban-nguoi-moi", libSubTab: "sach" })).toBeNull();
    expect(resolveBookSourceDetail({})).toBeNull();

    // Non-PD hoặc SPDX khác PUBLIC-DOMAIN → null
    expect(resolveBookSourceDetail({ slug: "thiet-ban-than-so", public_domain: false })).toBeNull();
    expect(resolveBookSourceDetail({ slug: "sach-noi-bo", source_license_spdx: "PROPRIETARY" })).toBeNull();

    // Traversal → null
    expect(resolveBookSourceDetail({ bookId: "../secret" })).toBeNull();
    expect(resolveBookSourceDetail({ monographSlug: "a\\b" })).toBeNull();

    // Hợp lệ cho sách và chuyên khảo
    expect(resolveBookSourceDetail({ slug: "chu-dich-ban-nghia", title: "Chu Dịch" })).toMatchObject({
      kind: "book",
      id: "chu-dich-ban-nghia",
      title: "Chu Dịch",
    });
    expect(resolveBookSourceDetail({ monographSlug: "thai-am-tai-ty" })).toMatchObject({
      kind: "monograph",
      id: "thai-am-tai-ty",
    });
  });
});

describe("GlobalBookSourceModal & BookSourceModal (ADR-0059)", () => {
  it("yi:open-book-source có slug/bookId hợp lệ thì preventDefault + handledByModal và mở BookSourceModal (0 XSS)", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/chu-dich-ban-nghia/content")) {
        return { ok: true, status: 200, json: async () => SAMPLE_BOOK_CONTENT };
      }
      return { ok: false, status: 404, json: async () => ({}) };
    });
    vi.stubGlobal("fetch", fetchMock);

    mountGlobal();
    const evt = new CustomEvent(BOOK_SOURCE_EVENT, {
      cancelable: true,
      detail: {
        slug: "chu-dich-ban-nghia",
        title: "Chu Dịch Bản Nghĩa",
        quote: "Kiền: Nguyên, Hanh, Lợi, Trinh.",
      },
    });
    window.dispatchEvent(evt);
    await flush();

    expect(evt.defaultPrevented).toBe(true);
    expect(evt.detail.handledByModal).toBe(true);
    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/library/restored-books/chu-dich-ban-nghia/content");

    const dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog).not.toBeNull();
    expect(dialog.getAttribute("aria-modal")).toBe("true");
    expect(dialog.textContent).toContain("Chu Dịch Bản Nghĩa");
    expect(dialog.textContent).toContain("cổ thư phạm vi công cộng");
    expect(dialog.querySelector("script")).toBeNull();
    expect(dialog.querySelector("img")).toBeNull();
    expect(window.__xss).toBeUndefined();
  });

  it("yi:open-book-source với monographSlug mở đúng API chuyên khảo", async () => {
    const fetchMock = vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => SAMPLE_MONOGRAPH,
    }));
    vi.stubGlobal("fetch", fetchMock);

    mountGlobal();
    const evt = new CustomEvent(BOOK_SOURCE_EVENT, {
      cancelable: true,
      detail: { monographSlug: "thai-am-tai-ty" },
    });
    window.dispatchEvent(evt);
    await flush();

    expect(evt.defaultPrevented).toBe(true);
    expect(evt.detail.handledByModal).toBe(true);
    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/wiki-12-tang/monographs/thai-am-tai-ty");
    expect(document.body.textContent).toContain("Chuyên khảo Thái Âm tại Tý");
  });

  it("yi:open-book-source chỉ mang libSubTab: 'sach' hoặc non-PD/traversal thì KHÔNG chặn để App.vue xử lý", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    mountGlobal();

    const libEvt = new CustomEvent(BOOK_SOURCE_EVENT, {
      cancelable: true,
      detail: { source: "la-ban-nguoi-moi", libSubTab: "sach" },
    });
    window.dispatchEvent(libEvt);
    await flush(2);
    expect(libEvt.defaultPrevented).toBe(false);
    expect(libEvt.detail.handledByModal).toBeUndefined();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();

    const lockedEvt = new CustomEvent(BOOK_SOURCE_EVENT, {
      cancelable: true,
      detail: { slug: "thiet-ban-than-so", public_domain: false },
    });
    window.dispatchEvent(lockedEvt);
    await flush(2);
    expect(lockedEvt.defaultPrevented).toBe(false);
    expect(lockedEvt.detail.handledByModal).toBeUndefined();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("giữ vòng focus Tab/Shift+Tab trong BookSourceModal (kể cả từ ngoài dialog) và đóng bằng ESC trả focus", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({ ok: true, status: 200, json: async () => SAMPLE_BOOK_CONTENT }))
    );

    const trigger = document.createElement("button");
    trigger.textContent = "Mở sách";
    document.body.appendChild(trigger);
    trigger.focus();

    mountGlobal();
    window.dispatchEvent(
      new CustomEvent(BOOK_SOURCE_EVENT, {
        cancelable: true,
        detail: { slug: "chu-dich-ban-nghia" },
      })
    );
    await flush();

    const dialog = document.body.querySelector('[role="dialog"]');
    const focusables = [...dialog.querySelectorAll('a[href], button:not([disabled])')];
    expect(focusables.length).toBeGreaterThanOrEqual(2);
    const first = focusables[0];
    const last = focusables[focusables.length - 1];

    // Focus đang ngoài dialog -> Tab kéo về phần tử đầu
    trigger.focus();
    const tabOutside = new KeyboardEvent("keydown", { key: "Tab", cancelable: true });
    document.dispatchEvent(tabOutside);
    expect(tabOutside.defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(first);

    // Focus đang ngoài dialog -> Shift+Tab kéo về phần tử cuối
    trigger.focus();
    const shiftOutside = new KeyboardEvent("keydown", { key: "Tab", shiftKey: true, cancelable: true });
    document.dispatchEvent(shiftOutside);
    expect(shiftOutside.defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(last);

    // Cuối -> Tab quay về đầu
    last.focus();
    const tabWrap = new KeyboardEvent("keydown", { key: "Tab", cancelable: true });
    document.dispatchEvent(tabWrap);
    expect(tabWrap.defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(first);

    // Đầu -> Shift+Tab quay về cuối
    first.focus();
    const shiftWrap = new KeyboardEvent("keydown", { key: "Tab", shiftKey: true, cancelable: true });
    document.dispatchEvent(shiftWrap);
    expect(shiftWrap.defaultPrevented).toBe(true);
    expect(document.activeElement).toBe(last);

    // ESC đóng và trả focus về nút trigger ban đầu
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", cancelable: true }));
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(trigger);
  });

  it("khóa tĩnh: chỉ 1 BookSourceModal (z-index 2400), 0 v-html, 0 tím AI, nút >= 44px", () => {
    const vueSrc = fs.readFileSync(path.resolve(process.cwd(), "src/components/BookSourceModal.vue"), "utf8");
    const globalSrc = fs.readFileSync(path.resolve(process.cwd(), "src/components/GlobalBookSourceModal.vue"), "utf8");
    expect(vueSrc).not.toContain("v-html");
    expect(globalSrc).not.toContain("v-html");
    expect(vueSrc).toMatch(/z-index:\s*2400/);
    expect(vueSrc).toMatch(/min-height:\s*44px/);
    expect(vueSrc).toContain("var(--read-");
    expect(vueSrc).not.toMatch(/#(?:6366f1|8b5cf6|a855f7|7c3aed|9333ea)|\b(?:purple|violet|indigo)\b/i);
    expect(globalSrc).toContain("<BookSourceModal");

    // Kiểm mount trực tiếp BookSourceModal với prop open=false không mở dialog
    mountDirect({ open: false, source: null });
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
  });
});
