import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import KyMonPanel from "./KyMonPanel.vue";
import ThietBanPanel from "./ThietBanPanel.vue";

async function flush(n = 10) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

function mount(comp) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(comp);
  app.mount(host);
  return { host, app };
}

afterEach(() => {
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 341 — chắn JSON HTTP 200 HTML/mảng/partial & khóa đua ở KyMonPanel / ThietBanPanel", () => {
  it("KyMonPanel chắn HTML 200 & partial JSON ở cả readPersonalChart và cast (không crash render)", async () => {
    let personalResp = () => new Response("<html>502</html>", { status: 200 });
    let castResp = () => new Response("<html>502</html>", { status: 200 });
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/api/ky-mon/personal-reading")) return personalResp();
      if (url.includes("/api/ky-mon/cast")) return castResp();
      if (url.includes("/api/ky-mon/tasks")) return new Response(JSON.stringify({ tasks: [null] }), { status: 200 });
      return new Response("[]", { status: 200 });
    }));
    const m = mount(KyMonPanel);
    await flush();
    expect(m.host.querySelector(".km-error")).toBeNull();

    // readPersonalChart: HTML 200 -> 422 array -> thiếu insights -> [null] lọc sạch
    const personalBtn = m.host.querySelector(".km-personal-btn");
    expect(personalBtn).not.toBeNull();
    personalBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")?.textContent).not.toContain("SyntaxError");

    personalResp = () => new Response(JSON.stringify({ detail: [{ msg: "bad" }] }), { status: 422 });
    personalBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")?.textContent).not.toContain("[object");

    personalResp = () => new Response(JSON.stringify({
      ky_mon_state: { thien_ban: "bad" },
      personal_insights: [null, { id: "i1", label: "Đọc thử", elements: [null] }],
    }), { status: 200 });
    personalBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")).toBeNull();
    expect(m.host.querySelector(".km-personal-count")?.textContent).toContain("1 mối liên hệ");

    // cast: HTML 200 -> thiếu ky_mon_state -> partial task_analysis/cach_cuc_detected=[null] -> đối chứng dương
    const castBtn = m.host.querySelector(".km-actions .btn-primary");
    expect(castBtn).not.toBeNull();
    castBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")?.textContent).not.toContain("SyntaxError");

    castResp = () => new Response(JSON.stringify({ ok: true }), { status: 200 });
    castBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")).not.toBeNull();

    castResp = () => new Response(JSON.stringify({
      ky_mon_state: {
        bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng Nguyên" },
        thien_ban: "bad",
        task_analysis: {},
        cach_cuc_detected: [null, { name: "Cách mẫu" }],
      },
    }), { status: 200 });
    castBtn.click();
    await flush();
    expect(m.host.querySelector(".km-error")).toBeNull();
    expect(m.host.textContent).toContain("Cách mẫu");
    m.app.unmount();
  });

  it("ThietBanPanel chắn HTML 200 / mảng / partial JSON ở stats, lap-so, gia-tac, verse & search (có đối chứng dương thật)", async () => {
    let lapSoResp = () => new Response("[]", { status: 200 });
    let giaTacResp = () => new Response(JSON.stringify({ quai: [null, { tru: "Năm", que: "Càn", vi: "Lời mẫu" }] }), { status: 200 });
    let verseResp = () => new Response(JSON.stringify({}), { status: 200 });
    let searchResp = () => new Response(JSON.stringify({ results: "bad" }), { status: 200 });
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url.includes("/stats") || url.includes("/overview")) return new Response("<html>502</html>", { status: 200 });
      if (url.includes("/lap-so")) return lapSoResp();
      if (url.includes("/bat-quai-gia-tac")) return giaTacResp();
      if (url.includes("/verse/")) return verseResp();
      if (url.includes("/search")) return searchResp();
      return new Response("{}", { status: 200 });
    }));
    const m = mount(ThietBanPanel);
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();

    const runBtn = m.host.querySelector(".tb-run-btn");
    expect(runBtn).not.toBeNull();
    runBtn.click();
    await flush();
    expect(m.host.querySelector(".tb-error")?.textContent).not.toContain("SyntaxError");

    lapSoResp = () => new Response(JSON.stringify({
      status: "ok",
      ban_menh: { ban_menh_dieu_van: { muc: [{ vi: "Câu bản mệnh mẫu" }] } },
    }), { status: 200 });
    runBtn.click();
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();
    expect(m.host.textContent).toContain("Câu bản mệnh mẫu");

    // Tab Gia Tắc: quai=[null, {...}] không crash
    const tabs = m.host.querySelectorAll(".tb-tabs button");
    const giaTacTab = Array.from(tabs).find((b) => b.textContent.includes("Gia Tắc"));
    expect(giaTacTab).not.toBeUndefined();
    giaTacTab.click();
    await flush();
    const giaTacRun = Array.from(m.host.querySelectorAll("button")).find((b) => b.textContent.includes("Gia Tắc") && b.classList.contains("btn-primary"));
    expect(giaTacRun).not.toBeUndefined();
    giaTacRun.click();
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();
    expect(m.host.textContent).toContain("Lời mẫu");

    // Tab Tra cứu: verse {} và search { results: "bad" } báo lỗi thay vì im lặng rỗng
    const traCuuTab = Array.from(tabs).find((b) => b.textContent.includes("Tra Điều Văn"));
    expect(traCuuTab).not.toBeUndefined();
    traCuuTab.click();
    await flush();
    m.host.querySelector(".tb-lookup-btn").click();
    await flush();
    expect(m.host.querySelector(".tb-error")).not.toBeNull();

    const searchIn = m.host.querySelector(".tb-input-search");
    expect(searchIn).not.toBeNull();
    searchIn.value = "phụ mẫu";
    searchIn.dispatchEvent(new Event("input"));
    await flush();
    m.host.querySelector(".tb-search-btn").click();
    await flush();
    expect(m.host.querySelector(".tb-error")).not.toBeNull();

    searchResp = () => new Response(JSON.stringify({ results: [null, { seq_no: 101, volume: "Bản chính", vi: "Điều mẫu 101", zh: "示例" }] }), { status: 200 });
    m.host.querySelector(".tb-search-btn").click();
    await flush();
    expect(m.host.querySelector(".tb-error")).toBeNull();
    expect(m.host.textContent).toContain("Điều mẫu 101");
    m.app.unmount();
  });
});
