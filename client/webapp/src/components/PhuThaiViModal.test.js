import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import PhuThaiViModal from "./PhuThaiViModal.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("PhuThaiViModal — chặn mảng JSON, fallback HTML, AbortController khi đóng & mở lại (Đợt 308)", () => {
  it("hiển thị dữ liệu tầng 3 khi /api/yi-publishing/phu/phu-thai-vi hợp lệ", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/phu/phu-thai-vi")) {
        return new Response(JSON.stringify({
          status: "ok",
          passages: [{ hanviet: "Thái Vi chi phú", luangiai: "Luận giải mẫu", giaithichdande: "Giải thích dễ hiểu mẫu" }],
        }), { status: 200 });
      }
      return new Response("{}", { status: 404 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(PhuThaiViModal, { visible: true }) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Thái Vi chi phú");
    expect(host.textContent).toContain("Giải thích dễ hiểu mẫu");
  });

  it("chuyển sang fallback trang 16–17 khi tầng 3 trả HTTP 200 HTML non-JSON & bỏ qua vùng/dòng sai kiểu", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/phu/phu-thai-vi")) return new Response("<html>SPA</html>", { status: 200 });
      if (u.endsWith("/16")) {
        return new Response(JSON.stringify({
          status: "ok",
          regions: [
            null,
            { type: "text", lines: "sai-kieu" },
            { type: "text", lines: [null, { translation: { text_vi: "Câu phú tr.16", text_vi_luangiai: "" } }] },
          ],
        }), { status: 200 });
      }
      if (u.endsWith("/17")) {
        return new Response(JSON.stringify({ status: "ok", regions: "sai-kieu" }), { status: 200 });
      }
      return new Response("{}", { status: 404 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(PhuThaiViModal, { visible: true }) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Câu phú tr.16");
    expect(host.querySelector(".ptv-error")).toBeNull();
  });

  it("báo lỗi sạch khi fallback trang 16 trả HTTP 200 mảng JSON []", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/phu/phu-thai-vi")) return new Response("[]", { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(PhuThaiViModal, { visible: true }) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu trang Phú Thái Vi không hợp lệ.");
  });

  it("hủy fetch đang treo bằng AbortController khi đóng modal và tải lại được khi mở lại", async () => {
    let callIdx = 0;
    let firstSignal = null;
    let resolveFirst = null;
    vi.stubGlobal("fetch", vi.fn((_url, opts) => {
      callIdx += 1;
      if (callIdx === 1) {
        firstSignal = opts?.signal || null;
        return new Promise((res) => {
          resolveFirst = () => res(new Response(JSON.stringify({
            status: "ok",
            passages: [{ hanviet: "DU_LIEU_CU_TRE", luangiai: "", giaithichdande: "" }],
          }), { status: 200 }));
        });
      }
      return Promise.resolve(new Response(JSON.stringify({
        status: "ok",
        passages: [{ hanviet: "DU_LIEU_MOI_LAN_2", luangiai: "", giaithichdande: "" }],
      }), { status: 200 }));
    }));
    const visible = ref(true);
    const host = document.createElement("div");
    app = createApp({ render: () => h(PhuThaiViModal, { visible: visible.value }) });
    app.mount(host);
    await flush();
    expect(firstSignal).toBeTruthy();
    expect(firstSignal.aborted).toBe(false);

    visible.value = false;
    await flush();
    expect(firstSignal.aborted).toBe(true);

    resolveFirst();
    await flush();

    visible.value = true;
    await flush();
    expect(host.textContent).toContain("DU_LIEU_MOI_LAN_2");
    expect(host.textContent).not.toContain("DU_LIEU_CU_TRE");
  });

  it("lọc bỏ phần tử null / [] trong passages tầng 3 để rơi sạch về fallback trang 16–17 (Đợt 314)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/phu/phu-thai-vi")) {
        return new Response(JSON.stringify({ status: "ok", passages: [null, []] }), { status: 200 });
      }
      if (u.endsWith("/16")) {
        return new Response(JSON.stringify({
          status: "ok",
          regions: [{ type: "text", lines: [{ translation: { text_vi: "FALLBACK_SAU_LOC", text_vi_luangiai: "" } }] }],
        }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", regions: [] }), { status: 200 });
    }));
    const host = document.createElement("div");
    app = createApp({ render: () => h(PhuThaiViModal, { visible: true }) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("FALLBACK_SAU_LOC");
  });
});
