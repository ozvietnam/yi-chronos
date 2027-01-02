import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser, sessionToken } from "../stores/authStore.js";
import { apiActivePersonKey } from "../stores/userDataStore.js";
import DeepReadingPanel from "./DeepReadingPanel.vue";

const PERSONS = [
  { person_key: "dr-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
  { person_key: "dr-b", name: "B", gender: "nữ", birth_datetime_local: "1995-08-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
];

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

let app;
let host;
beforeEach(async () => {
  localStorage.clear();
  sessionToken.value = "tok-mau";
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ persons: PERSONS }), { status: 200 })));
  currentUser.value = { id: 1, role: "user" };
  await flush();
  apiActivePersonKey.value = "dr-a";
  host = document.createElement("div");
  document.body.appendChild(host);
});

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  currentUser.value = null;
  sessionToken.value = "";
  localStorage.clear();
  vi.unstubAllGlobals();
});

describe("DeepReadingPanel — khóa race đổi người, chặn non-JSON/mảng & dừng pollJob khi 404 (Đợt 317)", () => {
  it("hủy kết quả loadLatest về trễ của người A khi đã chuyển sang người B", async () => {
    let thaA = null;
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      if (u.includes("person_key=dr-a")) {
        return new Promise((res) => {
          thaA = () => res(new Response(JSON.stringify({
            status: "done",
            phe_menh: { khai_de: "BAI_CUA_NGUOI_A_TRE" },
          }), { status: 200 }));
        });
      }
      if (u.includes("person_key=dr-b")) {
        return Promise.resolve(new Response(JSON.stringify({
          status: "done",
          phe_menh: { khai_de: "BAI_CUA_NGUOI_B" },
        }), { status: 200 }));
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));

    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(typeof thaA).toBe("function");

    apiActivePersonKey.value = "dr-b";
    await flush();
    expect(host.textContent).toContain("BAI_CUA_NGUOI_B");

    thaA();
    await flush();
    expect(host.textContent).not.toContain("BAI_CUA_NGUOI_A_TRE");
  });

  it("báo lỗi sạch khi enqueue trả HTTP 200 [] và dừng pollJob khi job trả 404", async () => {
    let jobCalls = 0;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/enqueue")) return new Response("[]", { status: 200 });
      if (u.includes("/job/j-404")) {
        jobCalls += 1;
        return new Response("<html>Not Found</html>", { status: 404 });
      }
      return new Response("{}", { status: 200 });
    }));

    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "j-404", person_key: "dr-a" }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(jobCalls).toBe(1);
    expect(host.textContent).toContain("Không tìm thấy tiến trình bài đọc sâu.");
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();

    host.querySelector(".dr-run").click();
    await flush();
    expect(host.textContent).toContain("Dữ liệu bài đọc sâu không hợp lệ.");
  });

  it("resumePending bỏ qua job của người khác hoặc thiếu person_key & pollJob hủy phản hồi về trễ của A khi đổi sang B", async () => {
    let thaPollA = null;
    const calledUrls = [];
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      calledUrls.push(u);
      if (u.includes("/job/j-legacy")) return Promise.resolve(new Response("{}", { status: 200 }));
      if (u.includes("/job/j-a")) {
        return new Promise((res) => {
          thaPollA = () => res(new Response(JSON.stringify({
            state: "SUCCESS",
            result: { status: "done", phe_menh: { khai_de: "POLL_TRE_CUA_A" } },
          }), { status: 200 }));
        });
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));

    // Không có person_key -> không được resume nhầm & xóa luôn bản cũ khỏi localStorage
    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "j-legacy" }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(calledUrls.some((u) => u.includes("j-legacy"))).toBe(false);
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();
    app.unmount();

    // Job của người khác (person_key=dr-b trong khi đang mở dr-a) -> không resume nhầm & giữ nguyên trong localStorage
    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "j-other", person_key: "dr-b" }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(calledUrls.some((u) => u.includes("j-other"))).toBe(false);
    expect(localStorage.getItem("yi_deep_reading_job")).toContain("j-other");
    app.unmount();

    // Đúng person_key=dr-a -> bắt đầu poll; đổi sang dr-b rồi mới thả poll A -> không được đè lên B
    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "j-a", person_key: "dr-a" }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(typeof thaPollA).toBe("function");

    apiActivePersonKey.value = "dr-b";
    await flush();
    thaPollA();
    await flush();
    expect(host.textContent).not.toContain("POLL_TRE_CUA_A");
  });
});

describe("DeepReadingPanel — decisions/0062: 0 xu mặt tiền (Ca 400 Wave 54)", () => {
  const XU_PRICE_LEAK_RE = /19\s*xu|30\s*xu|50\s*xu|99\s*xu|1\s*xu\s*=|trừ xu|mất xu|mất thêm xu|nạp thêm|ví của bạn|mã qr/i;

  it("source sạch nhãn xu và không nạp NapXuQrModal", () => {
    const src = fs.readFileSync(path.resolve(process.cwd(), "src/components/DeepReadingPanel.vue"), "utf8");
    expect(src).not.toContain("NapXuQrModal");
    expect(src).not.toMatch(XU_PRICE_LEAK_RE);
  });

  it("nút mở bài, thông báo 402, bản đã lưu và lỗi FAILURE đều sạch 99 xu / nạp QR", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/enqueue")) {
        return new Response(JSON.stringify({ status: "insufficient_xu", code: 402, need: 99, have: 10 }), { status: 200 });
      }
      if (u.includes("/latest")) {
        return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
      }
      if (u.includes("/job/j-fail")) {
        return new Response(JSON.stringify({ state: "FAILURE" }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));

    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();

    // Trạng thái ban đầu
    const runBtn = host.querySelector(".dr-run");
    expect(runBtn?.textContent).toContain("hồ sơ nội bộ");
    expect(host.textContent).not.toMatch(XU_PRICE_LEAK_RE);

    // Enqueue trả insufficient_xu / 402 -> chỉ hiện thông báo nội bộ, 0 NapXuQrModal, 0 xu
    runBtn.click();
    await flush();
    const notice = host.querySelector('[data-test="dr-internal-notice"]');
    expect(notice?.textContent).toContain("hồ sơ nội bộ");
    expect(notice?.textContent).toContain("đọc trực tiếp từ cổ thư");
    expect(host.textContent).not.toMatch(XU_PRICE_LEAK_RE);
    expect(document.body.querySelector(".nqr-sub")).toBeNull();
    app.unmount();

    // Khi có bản đã lưu -> nút soạn lại và chú thích lưu không chứa 99 xu / không mất xu
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/latest")) {
        return new Response(JSON.stringify({ status: "done", phe_menh: { khai_de: "Nội dung đã lưu." } }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(host.querySelector(".dr-rerun")?.textContent).toContain("hồ sơ nội bộ");
    expect(host.textContent).toContain("Bài đã lưu trong hồ sơ nội bộ.");
    expect(host.textContent).not.toMatch(XU_PRICE_LEAK_RE);
    app.unmount();

    // Khi job FAILURE -> thông báo lỗi không nhắc xu hay hoàn lại
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/job/j-fail")) {
        return new Response(JSON.stringify({ state: "FAILURE" }), { status: 200 });
      }
      return new Response("{}", { status: 200 });
    }));
    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "j-fail", person_key: "dr-a" }));
    app = createApp({ render: () => h(DeepReadingPanel) });
    app.mount(host);
    await flush();
    expect(host.querySelector(".dr-err")?.textContent).toContain("Hệ thống gặp trục trặc");
    expect(host.querySelector(".dr-err")?.textContent).not.toMatch(XU_PRICE_LEAK_RE);
    expect(host.querySelector(".dr-err")?.textContent).not.toContain("hoàn lại");
  });
});
