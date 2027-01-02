import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import BookSourceModal from "./BookSourceModal.vue";
import {
  BOOK_SOURCE_EVENT,
  closeBookSource,
  matchQuoteIndex,
  openBookSource,
  sanitizeBookSlug,
  splitTextWithHighlight,
} from "../composables/useBookSourceModal.js";

const SAMPLE_BOOKS = [
  {
    book_id: "chu-dich-ban-nghia",
    title: "Chu Dịch Bản Nghĩa",
    title_orig: "周易本義",
    author: "Chu Hi",
    category: "Kinh Dịch & Triết học",
    subject_id: "kinh_dich",
    subject_label: "Kinh Dịch & Triết học",
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 120,
    chars: 85000,
  },
  {
    book_id: "trich-thien-tuy",
    title: "Trích Thiên Tủy",
    title_orig: "滴天髓",
    author: "Lưu Bá Ôn",
    category: "Tứ Trụ — Bát Tự",
    subject_id: "bat_tu",
    subject_label: "Tứ Trụ — Bát Tự",
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 96,
    chars: 64000,
  },
  {
    book_id: "thiet-ban-than-so",
    title: "Thiết Bản Thần Số (nội bộ)",
    category: "Hà Lạc, Hoàng Cực & Thiết Bản",
    subject_id: "ha_lac_hoang_cuc",
    subject_label: "Hà Lạc, Hoàng Cực & Thiết Bản",
    public_domain: false,
    source_license_spdx: null,
    total_pages: 200,
    chars: 110000,
  },
];

const SAMPLE_CONTENT = {
  status: "ok",
  book_id: "chu-dich-ban-nghia",
  title: "Chu Dịch Bản Nghĩa",
  title_orig: "周易本義",
  author: "Chu Hi",
  subject_label: "Kinh Dịch & Triết học",
  maturity_label: "Nấc 3 · Đã xuất bản PDF",
  public_domain: true,
  source_license_spdx: "PUBLIC-DOMAIN",
  content_md: [
    "# Chương 1: Khởi đầu",
    "<!-- page 1 -->",
    "Phần mở đầu của bản văn cổ thư.",
    "",
    "# Chương 2: Đạo lý quẻ Kiền",
    "<!-- page 12 -->",
    "Kiền: Nguyên, Hanh, Lợi, Trinh.",
    "Người xưa xem tượng trời vận hành không ngừng để tự rèn mình mỗi ngày.",
    "Thử XSS: <script>window.__xss=1</script> và <img src=x onerror=alert(1)>",
  ].join("\n"),
};

const flush = async () => {
  await new Promise((r) => setTimeout(r, 0));
  await nextTick();
  await new Promise((r) => setTimeout(r, 0));
  await nextTick();
};

let mountedApp = null;
let rootEl = null;

function mountModal() {
  rootEl = document.createElement("div");
  document.body.appendChild(rootEl);
  mountedApp = createApp(BookSourceModal);
  mountedApp.mount(rootEl);
  return rootEl;
}

function stubFetch(handler) {
  const fn = vi.fn(handler);
  vi.stubGlobal("fetch", fn);
  return fn;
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
  it("matchQuoteIndex khớp tuyến tính không phân biệt hoa/thường và khoảng trắng, không ReDoS", () => {
    const text = "Đầu đoạn   Kiền: Nguyên,\nHanh, Lợi, Trinh.   Cuối đoạn";
    expect(matchQuoteIndex(text, "kiền: nguyên, hanh, lợi, trinh.")).toBe(11);
    expect(matchQuoteIndex(text, "không có trong văn bản")).toBe(-1);

    // Chuỗi chứa nhiều ký tự regex đặc biệt + lặp dài không được gây treo hoặc ném lỗi
    const hostile = `${"a".repeat(200)}([a+]+)+$`;
    const t0 = Date.now();
    expect(matchQuoteIndex("abc ".repeat(200), hostile)).toBe(-1);
    expect(Date.now() - t0).toBeLessThan(100);
  });

  it("splitTextWithHighlight tách text thuần an toàn và sanitizeBookSlug chặn path traversal", () => {
    const segs = splitTextWithHighlight("A <script>x</script> B", "<script>x</script>");
    expect(segs).toEqual([
      { text: "A ", highlight: false },
      { text: "<script>x</script>", highlight: true },
      { text: " B", highlight: false },
    ]);
    expect(sanitizeBookSlug("../etc/passwd")).toBe("");
    expect(sanitizeBookSlug("a/b")).toBe("");
    expect(sanitizeBookSlug("chu-dich-ban-nghia")).toBe("chu-dich-ban-nghia");
  });
});

describe("BookSourceModal", () => {
  it("mở qua openBookSource với slug, hiển thị breadcrumb 3 lớp, tự nhảy chương và tô sáng <mark> chống XSS", async () => {
    const scrollSpy = vi.fn();
    Element.prototype.scrollIntoView = scrollSpy;

    const fetchMock = stubFetch(async (url) => {
      if (String(url).includes("/chu-dich-ban-nghia/content")) {
        return { ok: true, status: 200, json: async () => SAMPLE_CONTENT };
      }
      return { ok: false, status: 404, json: async () => ({ detail: "nope" }) };
    });

    const el = mountModal();
    openBookSource({
      slug: "chu-dich-ban-nghia",
      title: "Chu Dịch Bản Nghĩa",
      quote: "<script>window.__xss=1</script>",
      pageHint: "tr. 12",
    });
    await flush();

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/library/restored-books/chu-dich-ban-nghia/content");

    const dialog = el.querySelector('[role="dialog"]');
    expect(dialog).not.toBeNull();
    expect(dialog.getAttribute("aria-modal")).toBe("true");
    expect(dialog.textContent).toContain("1. Hiểu ngay");
    expect(dialog.textContent).toContain("2. Nguyên lý");
    expect(dialog.textContent).toContain("3. Trang sách gốc");

    // Tô sáng <mark> chữ thường, KHÔNG thực thi hay chèn thẻ <script>/<img> thật
    const mark = dialog.querySelector("mark.bsm-mark");
    expect(mark).not.toBeNull();
    expect(mark.textContent).toBe("<script>window.__xss=1</script>");
    expect(dialog.querySelector("script")).toBeNull();
    expect(dialog.querySelector("img")).toBeNull();
    expect(dialog.textContent).toContain("<img src=x onerror=alert(1)>");
    expect(window.__xss).toBeUndefined();
    expect(scrollSpy).toHaveBeenCalled();

    // Đảm bảo đã tự nhảy sang Chương 2 chứa câu trích
    const toc = dialog.querySelector("select.bsm-toc-select");
    expect(toc).not.toBeNull();
    expect(toc.value).toBe("1");
  });

  it("không khớp câu trích thì tự nhảy gần gợi ý trang <!-- page N --> và báo nhẹ", async () => {
    const scrollSpy = vi.fn();
    Element.prototype.scrollIntoView = scrollSpy;

    stubFetch(async () => ({ ok: true, status: 200, json: async () => SAMPLE_CONTENT }));

    const el = mountModal();
    openBookSource({
      slug: "chu-dich-ban-nghia",
      quote: "câu trích không tồn tại trong bản văn",
      pageHint: "tr. 12",
    });
    await flush();

    const toc = el.querySelector("select.bsm-toc-select");
    expect(toc.value).toBe("1");
    expect(el.textContent).toContain("đã mở gần trang 12");
    expect(scrollSpy).toHaveBeenCalled();
  });

  it("mở không có slug qua sự kiện yi:open-book-source, lọc chỉ PD, tìm kiếm tại chỗ và bấm đọc ngay", async () => {
    const fetchMock = stubFetch(async (url) => {
      if (String(url).includes("/restored-books/list")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ status: "ok", total_books: 3, books: SAMPLE_BOOKS }),
        };
      }
      if (String(url).includes("/trich-thien-tuy/content")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            ...SAMPLE_CONTENT,
            book_id: "trich-thien-tuy",
            title: "Trích Thiên Tủy",
            content_md: "# Chương 1\nThiên đạo hữu âm dương.",
          }),
        };
      }
      return { ok: false, status: 404, json: async () => ({}) };
    });

    const el = mountModal();
    window.dispatchEvent(new CustomEvent(BOOK_SOURCE_EVENT, { detail: {} }));
    await flush();

    expect(String(fetchMock.mock.calls[0][0])).toContain("/api/library/restored-books/list");
    // Ẩn sách public_domain: false
    expect(el.textContent).toContain("Chu Dịch Bản Nghĩa");
    expect(el.textContent).toContain("Trích Thiên Tủy");
    expect(el.textContent).not.toContain("Thiết Bản Thần Số");

    // Tìm theo môn (không dấu)
    const input = el.querySelector(".bsm-search-input");
    input.value = "bat tu";
    input.dispatchEvent(new Event("input"));
    await flush();
    expect(el.textContent).toContain("Trích Thiên Tủy");
    expect(el.textContent).not.toContain("Chu Dịch Bản Nghĩa");

    // Bấm vào sách để đọc ngay trong cùng hộp
    el.querySelector(".bsm-book-item").click();
    await flush();
    expect(el.textContent).toContain("Thiên đạo hữu âm dương.");
  });

  it("xử lý lỗi 403 (khóa bản quyền), 404 và payload status not_found êm, không rò JSON thô", async () => {
    stubFetch(async (url) => {
      const s = String(url);
      if (s.includes("/thiet-ban-than-so/content")) {
        return { ok: false, status: 403, json: async () => ({ detail: "RAW_SECRET_DETAIL_403" }) };
      }
      if (s.includes("/missing-http/content")) {
        return { ok: false, status: 404, json: async () => ({ detail: "RAW_SECRET_DETAIL_404" }) };
      }
      if (s.includes("/missing-body/content")) {
        return { ok: true, status: 200, json: async () => ({ status: "not_found", reason: "RAW_PATH_LEAK" }) };
      }
      return { ok: false, status: 500, json: async () => ({}) };
    });

    const el = mountModal();

    openBookSource({ slug: "thiet-ban-than-so", title: "Thiết Bản Thần Số" });
    await flush();
    expect(el.textContent).toContain("Giới hạn bản quyền ấn phẩm");
    expect(el.textContent).not.toContain("RAW_SECRET_DETAIL_403");

    openBookSource({ slug: "missing-http" });
    await flush();
    expect(el.textContent).toContain("Chưa tìm thấy bản sách gốc");
    expect(el.textContent).not.toContain("RAW_SECRET_DETAIL_404");

    openBookSource({ slug: "missing-body" });
    await flush();
    expect(el.textContent).toContain("Chưa tìm thấy bản sách gốc");
    expect(el.textContent).not.toContain("RAW_PATH_LEAK");
  });

  it("đóng bằng ESC và trả focus về nút kích hoạt ban đầu", async () => {
    stubFetch(async () => ({ ok: true, status: 200, json: async () => ({ status: "ok", books: SAMPLE_BOOKS }) }));

    const el = mountModal();
    const trigger = document.createElement("button");
    trigger.textContent = "Đối chiếu sách gốc";
    document.body.appendChild(trigger);
    trigger.focus();

    openBookSource({});
    await flush();
    expect(el.querySelector('[role="dialog"]')).not.toBeNull();

    window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await flush();
    expect(el.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(trigger);
  });

  it("khóa tĩnh: 0 v-html, 0 tím AI, có nút >= 44px và dùng token --read-*", () => {
    const vuePath = path.resolve(process.cwd(), "src/components/BookSourceModal.vue");
    const src = fs.readFileSync(vuePath, "utf8");
    expect(src).not.toContain("v-html");
    expect(src).toMatch(/min-height:\s*44px/);
    expect(src).toMatch(/min-width:\s*44px/);
    expect(src).toContain("var(--read-");
    expect(src).not.toMatch(/#(?:6366f1|8b5cf6|a855f7|7c3aed|9333ea)|\b(?:purple|violet|indigo)\b/i);
  });
});
