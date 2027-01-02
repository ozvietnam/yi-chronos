/**
 * ProfilesPanel.test.js — Kiểm thử hồi quy Ca 396:
 * Tạo hồ sơ `1992-08-20T15:45 nữ` rồi bấm `Chép đường dẫn` phải giữ đủ phút (:45),
 * giới tính (gender=nu) và múi giờ (tz=Asia/Ho_Chi_Minh), và mở lại URL đó khôi phục đúng hồ sơ.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

async function flush(n = 8) {
  for (let i = 0; i < n; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

let host;
let app;
let copiedText = "";

beforeEach(() => {
  copiedText = "";
  localStorage.clear();
  window.history.replaceState({}, "", "/");
  Object.defineProperty(navigator, "clipboard", {
    configurable: true,
    value: {
      writeText: vi.fn(async (text) => {
        copiedText = text;
      }),
    },
  });
  host = document.createElement("div");
  document.body.appendChild(host);
});

afterEach(() => {
  if (app) {
    app.unmount();
    app = null;
  }
  document.body.innerHTML = "";
  localStorage.clear();
  window.history.replaceState({}, "", "/");
  vi.restoreAllMocks();
});

describe("ProfilesPanel + BirthShareButton (Ca 396)", () => {
  it("tạo hồ sơ 1992-08-20T15:45 nữ rồi bấm Chép đường dẫn giữ đủ phút, giới tính và múi giờ", async () => {
    vi.resetModules();
    const { default: ProfilesPanel } = await import("./ProfilesPanel.vue");
    app = createApp(ProfilesPanel);
    app.mount(host);
    await flush();

    const nameInput = host.querySelector('input[placeholder="vd: Nguyễn Văn A"]');
    const genderSelect = host.querySelector(".form-grid select option[value='nữ']")?.closest("select");
    const dtInput = host.querySelector('.form-grid input[type="datetime-local"]');
    const addBtn = host.querySelector(".primary-add");

    expect(nameInput).not.toBeNull();
    expect(genderSelect).not.toBeNull();
    expect(dtInput).not.toBeNull();
    expect(addBtn).not.toBeNull();

    nameInput.value = "Mẫu Thử";
    nameInput.dispatchEvent(new Event("input"));
    genderSelect.value = "nữ";
    genderSelect.dispatchEvent(new Event("change"));
    dtInput.value = "1992-08-20T15:45";
    dtInput.dispatchEvent(new Event("input"));
    await flush();

    addBtn.click();
    await flush();

    const copyBtn = host.querySelector(".share-btn:not(.secondary)");
    expect(copyBtn).not.toBeNull();
    copyBtn.click();
    await flush();

    expect(copiedText).toBeTruthy();
    const shared = new URL(copiedText);
    expect(shared.searchParams.get("birth")).toBe("1992-08-20T15:45");
    expect(shared.searchParams.get("gender")).toBe("nu");
    expect(shared.searchParams.get("tz")).toBe("Asia/Ho_Chi_Minh");

    // Round-trip mở lại URL chia sẻ trên phiên mới
    app.unmount();
    app = null;
    vi.resetModules();
    localStorage.clear();
    window.history.replaceState({}, "", shared.search);
    const { applyBirthFromUrlOnMount } = await import("../composables/useBirthShare.js");
    const { activePerson } = await import("../stores/profileStore.js");
    const parsed = applyBirthFromUrlOnMount();
    expect(parsed).toMatchObject({
      birthDatetimeLocal: "1992-08-20T15:45:00",
      gender: "nữ",
      timezone: "Asia/Ho_Chi_Minh",
      source: "iso",
    });
    expect(activePerson.value).toMatchObject({
      birth_datetime_local: "1992-08-20T15:45:00",
      gender: "nữ",
      timezone: "Asia/Ho_Chi_Minh",
    });
  });
});
