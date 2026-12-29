import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host, calls;
const tra = (data, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(data) });

beforeEach(() => {
  vi.resetModules();
  calls = [];
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url) === "/api/thiet-ban/stats") {
      return tra({ total: 12009, seq_range: [991, 13000] });
    }
    if (String(url) === "/api/thiet-ban/kao-khac") {
      return tra({
        nam_tru: "Giáp Tý",
        que: "Thủy Địa Tỷ",
        ket_qua: "khớp",
        sinh_tieu_du_doan: "蛇 (Rắn)",
        nguon_phu_mau: "hien",
        adr_0002_note: "Ghi chú ADR-0002",
      });
    }
    if (String(url).startsWith("/api/thiet-ban/verse/")) {
      return tra({ verse: { seq_no: 2472, volume: "子集", zh: "示例条文", vi: "Điều mẫu", do_tin: "đã đối với ảnh sách" } });
    }
    return tra({ status: "ok", ban_menh: { so: 2472 } });
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

const cho = async () => { for (let i = 0; i < 6; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: ThietBanPanel } = await import("./ThietBanPanel.vue");
  app = createApp(ThietBanPanel);
  app.mount(host);
  await cho();
}

it("hiển thị tổng quan 18.767 điều văn và khung 96/120 Khảo Khắc, không tím AI", async () => {
  await mountPanel();
  expect(host.textContent).toContain("18.767");
  expect(host.textContent).toContain("96 / 120 khắc");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
});

it("chuyển sang Khảo Khắc và gửi đúng sinh tiêu cha mẹ", async () => {
  await mountPanel();
  const tabs = host.querySelectorAll(".tb-tabs button");
  tabs[1].click();
  await cho();
  const cha = host.querySelector(".tb-select-cha");
  cha.value = "Tỵ";
  cha.dispatchEvent(new Event("change"));
  await cho();
  host.querySelector(".tb-run-btn").click();
  await cho();
  const kkCall = calls.find(([u]) => u === "/api/thiet-ban/kao-khac");
  expect(kkCall?.[1]?.cha_chi).toBe("Tỵ");
  expect(host.textContent).toContain("Thủy Địa Tỷ");
});

it("tra cứu điều văn theo số và kiểm biên số lỗi", async () => {
  await mountPanel();
  host.querySelectorAll(".tb-tabs button")[3].click();
  await cho();
  const inp = host.querySelector(".tb-input-seq");
  inp.value = "99999";
  inp.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tb-lookup-btn").click();
  await cho();
  expect(host.querySelector(".tb-error")?.textContent).toContain("1–13.000");

  inp.value = "2472";
  inp.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tb-lookup-btn").click();
  await cho();
  expect(host.textContent).toContain("Điều số 2472");
  expect(host.textContent).toContain("示例条文");
});
