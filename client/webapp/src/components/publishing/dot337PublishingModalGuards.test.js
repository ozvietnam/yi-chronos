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
  it("OcrJobModal chắn HTML 200 & encodeURIComponent book_id; đối chứng dương phát submitted", async () => {
    const submitted = [];
    let urls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      urls.push(url);
      return new Response("<html>502</html>", { status: 200 });
    }));
    const m = mount(OcrJobModal, { book: BOOK, onSubmitted: (j) => submitted.push(j) });
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(urls[0]).toContain("tu%20vi%2Fq1");
    expect(submitted).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Gửi yêu cầu thất bại");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ job: { id: "ocr-1" } }), { status: 200 })));
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(submitted).toEqual([{ id: "ocr-1" }]);
    m.app.unmount();
  });

  it("AddBookModal chắn upload thiếu temp_id / suggested_metadata lỗi và finalize HTML 200", async () => {
    const added = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.endsWith("/upload")) return new Response(JSON.stringify({}), { status: 200 });
      return new Response("<html>bad</html>", { status: 200 });
    }));
    const m = mount(AddBookModal, { onAdded: (b) => added.push(b) });
    await flush();

    const input = m.host.querySelector('input[type="file"]');
    const file = new File(["%PDF-1.4"], "sach.pdf", { type: "application/pdf" });
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    input.dispatchEvent(new Event("change"));
    await flush();
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Tải lên thất bại");

    // Upload hợp lệ (thiếu suggested_metadata) -> không văng TypeError, chuyển bước 2
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.endsWith("/upload")) {
        return new Response(JSON.stringify({ temp_id: "tmp-1", cover_url: "" }), { status: 200 });
      }
      return new Response("<html>bad</html>", { status: 200 });
    }));
    Object.defineProperty(input, "files", { value: [file], configurable: true });
    input.dispatchEvent(new Event("change"));
    await flush();
    expect(m.host.textContent).toContain("Bước 2");

    const inputs = m.host.querySelectorAll('input[type="text"]');
    inputs[0].value = "sach-mau"; inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "Sách Mẫu"; inputs[1].dispatchEvent(new Event("input"));
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(added).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Hoàn tất thêm sách thất bại");
    m.app.unmount();
  });

  it("EditMetadataModal chắn JSON mảng/HTML 200; đối chứng dương phát updated", async () => {
    const updated = [];
    let lastUrl = "";
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      lastUrl = url;
      return new Response("[]", { status: 200 });
    }));
    const m = mount(EditMetadataModal, { book: BOOK, onUpdated: (b) => updated.push(b) });
    await flush();
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(lastUrl).toContain("tu%20vi%2Fq1");
    expect(updated).toEqual([]);
    expect(m.host.querySelector(".error-msg")?.textContent).toContain("Lưu thất bại");

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ book: { book_id: "tu vi/q1", title_vi: "Mới" } }), { status: 200 })));
    m.host.querySelector(".btn-primary").click();
    await flush();
    expect(updated).toEqual([{ book_id: "tu vi/q1", title_vi: "Mới" }]);
    m.app.unmount();
  });

  it("PlanReviewModal chắn plan HTML 200 và giữ nguyên biểu mẫu OCR khi submitOcr lỗi", async () => {
    const emitted = [];
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>err</html>", { status: 200 })));
    const m1 = mount(PlanReviewModal, { book: BOOK });
    await flush();
    expect(m1.host.querySelector(".error-state")?.textContent).toContain("Chưa có kế hoạch dịch");
    m1.app.unmount();

    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (opts?.method === "POST") return new Response("<html>500</html>", { status: 200 });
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
    expect(emitted).toEqual([]);
    // Biểu mẫu OCR VẪN hiển thị, submitError nằm trong .error-msg (không xóa mất form!)
    expect(m2.host.querySelector(".plan-section")).not.toBeNull();
    expect(m2.host.querySelector(".error-msg")?.textContent).toContain("Gửi yêu cầu thất bại");
    m2.app.unmount();
  });
});
