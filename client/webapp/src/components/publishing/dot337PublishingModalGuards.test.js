import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import AddBookModal from "./AddBookModal.vue";
import EditMetadataModal from "./EditMetadataModal.vue";
import OcrJobModal from "./OcrJobModal.vue";
import PlanReviewModal from "./PlanReviewModal.vue";

async function flush(n = 8) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

function mount(comp, props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(comp, props);
  app.mount(host);
  return { host, app };
}

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

const BOOK = { book_id: "tu vi/q1", title_vi: "Tử Vi Quyển 1", page_count: 100 };

describe("Đợt 337 — chắn JSON HTTP 200 HTML/mảng/thiếu khóa ở 4 modal xuất bản", () => {
  it("OcrJobModal chắn HTML 200, FastAPI array detail, lỗi mạng raw & encodeURIComponent; đối chứng dương phát submitted", async () => {
    const submitted = [];
    const urls = [];
    let mode = "html";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      if (mode === "html") return new Response("<html>502</html>", { status: 200 });
      if (mode === "422") return new Response(JSON.stringify({ detail: [{ msg: "bad" }] }), { status: 422 });
      if (mode === "net") throw new Error("ECONNREFUSED secret-host");
      return new Response(JSON.stringify({ job: { id: "ocr-1" } }), { status: 200 });
    }));
    const m = mount(OcrJobModal, { book: BOOK, onSubmitted: (j) => submitted.push(j) });
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(urls[0]).toContain("tu%20vi%2Fq1");
    expect(submitted).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Gửi yêu cầu thất bại");

    mode = "422";
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Gửi yêu cầu thất bại");
    expect(m.host.querySelector(".error-msg")?.textContent).not.toContain("[object");

    mode = "net";
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Mạng bị gián đoạn");
    expect(m.host.querySelector(".error-msg")?.textContent).not.toContain("secret-host");

    mode = "ok";
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(submitted).toEqual([{ id: "ocr-1" }]);
    m.app.unmount();
  });

  it("AddBookModal chắn temp_id rỗng/whitespace, suggested_metadata mảng, cover_url sai kiểu & finalize HTML 200; đối chứng dương phát added", async () => {
    const added = [];
    let uploadResp = () => new Response(JSON.stringify({ temp_id: "   " }), { status: 200 });
    let finalizeResp = () => new Response("<html>bad</html>", { status: 200 });
    const finalizeUrls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.endsWith("/upload")) return uploadResp();
      if (url.endsWith("/finalize")) finalizeUrls.push(url);
      return finalizeResp();
    }));
    const m = mount(AddBookModal, { onAdded: (b) => added.push(b) });
    await flush();

    const input = m.host.querySelector('input[type="file"]');
    const file = new File(["%PDF-1.4"], "sach.pdf", { type: "application/pdf" });
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    input.dispatchEvent(new Event("change"));
    await flush();
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Tải lên thất bại");

    uploadResp = () => new Response(
      JSON.stringify({ temp_id: "tmp-1", cover_url: ["bad"], suggested_metadata: [] }),
      { status: 200 },
    );
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    input.dispatchEvent(new Event("change"));
    await flush();
    expect(m.host.textContent).toContain("Bước 2");
    expect(m.host.querySelector(".cover-preview img")).toBeNull();

    const inputs = m.host.querySelectorAll('input[type="text"]');
    inputs[0].value = "sach-mau"; inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "Sách Mẫu"; inputs[1].dispatchEvent(new Event("input"));
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(m.host.textContent).toContain("Bước 3");
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(finalizeUrls.length).toBe(1);
    expect(added).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Hoàn tất thêm sách thất bại");

    finalizeResp = () => new Response(JSON.stringify({ book: { book_id: "sach-mau" } }), { status: 200 });
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(added).toEqual([{ book_id: "sach-mau" }]);
    m.app.unmount();
  });

  it("EditMetadataModal chắn JSON mảng & HTML 200; đối chứng dương phát updated", async () => {
    const updated = [];
    let lastUrl = "";
    let mode = "arr";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      lastUrl = url;
      if (mode === "arr") return new Response("[]", { status: 200 });
      if (mode === "html") return new Response("<html>502</html>", { status: 200 });
      return new Response(JSON.stringify({ book: { book_id: "tu vi/q1", title_vi: "Mới" } }), { status: 200 });
    }));
    const m = mount(EditMetadataModal, { book: BOOK, onUpdated: (b) => updated.push(b) });
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(lastUrl).toContain("tu%20vi%2Fq1");
    expect(updated).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Lưu thất bại");

    mode = "html";
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(updated).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Lưu thất bại");

    mode = "ok";
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(updated).toEqual([{ book_id: "tu vi/q1", title_vi: "Mới" }]);
    m.app.unmount();
  });

  it("PlanReviewModal chắn HTML 200, không crash khi HTTP 200 thiếu profile, giữ form khi submitOcr lỗi & đối chứng dương phát ocr-submitted", async () => {
    const emitted = [];
    const urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response("<html>err</html>", { status: 200 });
    }));
    const m1 = mount(PlanReviewModal, { book: BOOK });
    await flush();
    expect(urls[0]).toContain("tu%20vi%2Fq1");
    expect(m1.host.querySelector(".error-state")?.textContent).toContain("Chưa có kế hoạch dịch");
    m1.app.unmount();

    // Backend thật trả HTTP 200 { status: "ok", book_id } không có profile -> không văng TypeError
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ status: "ok", book_id: BOOK.book_id }), { status: 200 })));
    const mNoProfile = mount(PlanReviewModal, { book: BOOK });
    await flush();
    expect(mNoProfile.host.querySelector(".plan-section")).not.toBeNull();
    expect(mNoProfile.host.querySelector(".profile-grid")).toBeNull();
    mNoProfile.app.unmount();

    let postMode = "html";
    const postUrls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (opts?.method === "POST") {
        postUrls.push(url);
        if (postMode === "html") return new Response("<html>500</html>", { status: 200 });
        return new Response(JSON.stringify({ job: { id: "ocr-p1" } }), { status: 200 });
      }
      return new Response(JSON.stringify({
        profile: { columns: 2, density: "medium", script: "han", page_count: 100 },
        ocr_config: { workers: 2, formula_enable: false, language: "ch" },
      }), { status: 200 });
    }));
    const m2 = mount(PlanReviewModal, { book: BOOK, onOcrSubmitted: (j) => emitted.push(j) });
    await flush();
    expect(m2.host.querySelector(".plan-section")).not.toBeNull();
    m2.host.querySelector(".btn-primary").click();
    await flush();
    expect(postUrls[0]).toContain("tu%20vi%2Fq1");
    expect(emitted).toEqual([]);
    expect(m2.host.querySelector(".plan-section")).not.toBeNull();
    expect(m2.host.querySelector(".error-msg")?.textContent).toContain("Gửi yêu cầu thất bại");

    postMode = "ok";
    m2.host.querySelector(".btn-primary").click();
    await flush();
    expect(emitted).toEqual([{ id: "ocr-p1" }]);
    m2.app.unmount();
  });
});
