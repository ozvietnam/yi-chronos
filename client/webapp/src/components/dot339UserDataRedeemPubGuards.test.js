import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { currentUser, sessionToken } from "../stores/authStore.js";
import {
  addMyPerson,
  apiActivePersonKey,
  apiPersons,
  deleteMyPerson,
  isSyncing,
  loadMyPersons,
  syncError,
} from "../stores/userDataStore.js";
import MyPublicationsPanel from "./MyPublicationsPanel.vue";
import RedeemCodeWidget from "./RedeemCodeWidget.vue";

async function flush(n = 10) {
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
  currentUser.value = null;
  sessionToken.value = null;
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  syncError.value = "";
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.clearAllMocks();
});

describe("Đợt 339 — chắn JSON HTTP 200 HTML/mảng & khóa đua cho userDataStore / RedeemCodeWidget / MyPublicationsPanel", () => {
  it("userDataStore chắn persons sai kiểu, lọc null, chặn response cũ sau đăng xuất & encode id", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ persons: "bad" }), { status: 200 })));
    currentUser.value = { user_id: 1, display_name: "An" };
    sessionToken.value = "tok";
    await flush();
    apiPersons.value = [{ person_key: "old", name: "Cũ" }];
    await loadMyPersons();
    expect(syncError.value).toContain("chưa hợp lệ");
    expect(apiPersons.value).toEqual([{ person_key: "old", name: "Cũ" }]);

    // Positive control + lọc null
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
      persons: [null, { person_key: "self", relationship: "self", name: "An" }],
    }), { status: 200 })));
    await loadMyPersons();
    expect(apiPersons.value).toEqual([{ person_key: "self", relationship: "self", name: "An" }]);

    // Stale response sau khi đăng xuất không ghi đè apiPersons
    let resolveStale;
    vi.stubGlobal("fetch", vi.fn(() => new Promise((r) => {
      resolveStale = () => r(new Response(JSON.stringify({ persons: [{ person_key: "leak" }] }), { status: 200 }));
    })));
    const p = loadMyPersons();
    expect(isSyncing.value).toBe(true);
    currentUser.value = null;
    await flush();
    expect(isSyncing.value).toBe(false);
    resolveStale();
    await p;
    expect(apiPersons.value).toEqual([]);
    expect(isSyncing.value).toBe(false);

    // FastAPI 422 array detail + encodeURIComponent id
    const seenUrls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      seenUrls.push(url);
      return new Response(JSON.stringify({ detail: [{ msg: "err" }] }), { status: 422 });
    }));
    await expect(addMyPerson({})).rejects.toThrow("addMyPerson: 422");
    await expect(deleteMyPerson("a/b c")).rejects.toThrow("deleteMyPerson: 422");
    expect(seenUrls[1]).toContain("a%2Fb%20c");
  });

  it("RedeemCodeWidget chắn HTML 200 / mảng (không lộ SyntaxError); đối chứng dương phát redeemed", async () => {
    const emitted = [];
    let mode = "html";
    vi.stubGlobal("fetch", vi.fn(async () => {
      if (mode === "html") return new Response("<html>502</html>", { status: 200 });
      if (mode === "arr") return new Response("[]", { status: 200 });
      if (mode === "proto") return new Response(JSON.stringify({ status: "err", reason: "toString" }), { status: 200 });
      return new Response(JSON.stringify({ status: "ok", xu: 20, balance: 120 }), { status: 200 });
    }));
    const m = mount(RedeemCodeWidget, { onRedeemed: (d) => emitted.push(d) });
    await flush();

    const input = m.host.querySelector(".rw-in");
    input.value = "GIFT20"; input.dispatchEvent(new Event("input"));
    await flush();
    m.host.querySelector(".rw-btn").click();
    await flush();
    expect(emitted).toEqual([]);
    expect(m.host.querySelector(".rw-msg")?.textContent).toContain("Chưa đổi được mã quà");
    expect(m.host.querySelector(".rw-msg")?.textContent).not.toContain("SyntaxError");

    mode = "arr";
    m.host.querySelector(".rw-btn").click();
    await flush();
    expect(emitted).toEqual([]);
    expect(m.host.querySelector(".rw-msg")?.textContent).toContain("Chưa đổi được mã quà");
    expect(m.host.querySelector(".rw-msg")?.textContent).not.toContain("(lỗi)");

    mode = "proto";
    m.host.querySelector(".rw-btn").click();
    await flush();
    expect(m.host.querySelector(".rw-msg")?.textContent).toContain("Không đổi được mã");
    expect(m.host.querySelector(".rw-msg")?.textContent).not.toContain("function");

    mode = "ok";
    m.host.querySelector(".rw-btn").click();
    await flush();
    expect(emitted).toEqual([{ status: "ok", xu: 20, balance: 120 }]);
    expect(m.host.querySelector(".rw-msg")?.textContent).toContain("+20 xu");
    m.app.unmount();
  });

  it("MyPublicationsPanel chắn HTML 200, thiếu formats, shares sai kiểu và share token rỗng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>err</html>", { status: 200 })));
    const m1 = mount(MyPublicationsPanel);
    await flush();
    expect(m1.host.querySelector(".pub-error")?.textContent).toContain("Chưa tải được danh sách bài luận");
    expect(m1.host.querySelector(".pub-error")?.textContent).not.toContain("Unexpected token");
    m1.app.unmount();

    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ publications: "bad" }), { status: 200 })));
    const mBadPubs = mount(MyPublicationsPanel);
    await flush();
    expect(mBadPubs.host.querySelector(".pub-error")?.textContent).toContain("Chưa tải được danh sách bài luận");
    mBadPubs.app.unmount();

    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (url.includes("/shares/mine")) {
        return new Response(JSON.stringify({ shares: "bad" }), { status: 200 });
      }
      if (url === "/api/user/publications/share" && opts?.method === "POST") {
        return new Response(JSON.stringify({ ok: true, token: "" }), { status: 200 });
      }
      return new Response(JSON.stringify({
        publications: [null, { id: 1, title: "Bài thử mẫu", person_key: "self", total_chars: 100 }],
      }), { status: 200 });
    }));
    const m2 = mount(MyPublicationsPanel);
    await flush();
    expect(m2.host.textContent).toContain("Bài thử mẫu");
    expect(m2.host.querySelector(".pub-error")).toBeNull();
    m2.host.querySelector(".pub-btn-share").click();
    await flush();
    document.body.querySelector(".pub-modal-create").click();
    await flush();
    expect(document.body.querySelector(".pub-modal-result")).toBeNull();
    expect(m2.host.querySelector(".pub-error")?.textContent).toContain("Không tạo được đường dẫn chia sẻ");
    m2.app.unmount();
  });
});
