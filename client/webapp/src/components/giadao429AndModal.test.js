import { describe, it, expect, vi, afterEach } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("../lib/api", () => ({
  postFamilyResonance: vi.fn(),
}));

import { postFamilyResonance } from "../lib/api";
import { loadProfilesState } from "../lib/profilesStorage.js";
import FamilySystemPanel from "./FamilySystemPanel.vue";
import UserBadge from "./UserBadge.vue";

afterEach(() => {
  vi.clearAllMocks();
  document.body.innerHTML = "";
  localStorage.clear();
});

async function flush() {
  for (let i = 0; i < 4; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("Gia đạo 429, hồ sơ mặc định & trợ năng modal UserBadge", () => {
  it("FamilySystemPanel hiển thị thông báo tiếng Việt khi gặp HTTP 429 (không lộ raw JSON)", async () => {
    postFamilyResonance.mockRejectedValueOnce(
      new Error('HTTP 429: {"ok":false,"error":"rate_limited","retry_after_seconds":12}'),
    );
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FamilySystemPanel);
    app.mount(host);
    await flush();

    const nameInput = host.querySelector('input[type="text"]');
    const yearInput = host.querySelector('input[type="number"]');
    nameInput.value = "An";
    nameInput.dispatchEvent(new Event("input"));
    yearInput.value = "1995";
    yearInput.dispatchEvent(new Event("input"));
    await flush();

    host.querySelector(".apply-btn").click();
    await flush();

    expect(host.textContent).toContain("Bạn vừa thử khá nhiều lần");
    expect(host.textContent).not.toContain("rate_limited");
    expect(host.textContent).not.toContain("{");
    app.unmount();
  });

  it("FamilySystemPanel giữ nguyên thông báo tiếng Việt hợp lệ ở lỗi 422 JSON và ẩn lỗi dev khi mất mạng", async () => {
    const err422 = new Error('HTTP 422: {"detail":"Ngày giờ sinh không hợp lệ."}');
    err422.status = 422;
    postFamilyResonance.mockRejectedValueOnce(err422);
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(FamilySystemPanel);
    app.mount(host);
    await flush();
    host.querySelector('input[type="text"]').value = "An";
    host.querySelector('input[type="text"]').dispatchEvent(new Event("input"));
    host.querySelector('input[type="number"]').value = "1995";
    host.querySelector('input[type="number"]').dispatchEvent(new Event("input"));
    await flush();
    host.querySelector(".apply-btn").click();
    await flush();
    expect(host.textContent).toContain("Ngày giờ sinh không hợp lệ.");
    expect(host.textContent).not.toContain("HTTP 422");

    postFamilyResonance.mockRejectedValueOnce(
      new Error("TypeError: Failed to fetch. Backend cần chạy tại http://127.0.0.1:8000 (vd: ./scripts/dev-up.sh)"),
    );
    host.querySelector(".apply-btn").click();
    await flush();
    expect(host.textContent).toContain("Máy chủ đang bận hoặc mạng bị rớt");
    expect(host.textContent).not.toContain("dev-up.sh");
    app.unmount();
  });

  it("loadProfilesState khởi tạo nhãn rỗng thay vì 'Hồ sơ mẫu (cần điền)'", () => {
    const state = loadProfilesState();
    expect(state.profiles[0].label).toBe("");
  });

  it("UserBadge gắn role=dialog aria-modal và đóng bằng phím Escape", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(UserBadge);
    app.mount(host);
    await flush();

    host.querySelector(".ub-guest").click();
    await flush();
    const dlg = document.body.querySelector('.ub-modal[role="dialog"][aria-modal="true"]');
    expect(dlg).not.toBeNull();

    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await flush();
    expect(document.body.querySelector(".ub-modal-backdrop")).toBeNull();
    app.unmount();
  });
});
