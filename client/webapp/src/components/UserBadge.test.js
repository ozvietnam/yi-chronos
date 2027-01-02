import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import UserBadge from "./UserBadge.vue";
import { currentUser, currentPerson } from "../stores/authStore.js";
import { apiPersons, apiActivePersonKey } from "../stores/userDataStore.js";
import {
  AVATAR_BADGE_EVENT,
  buildAvatarBadgeStorageKey,
  clearLocalAvatarBadge,
  saveLocalAvatarBadge,
} from "../utils/avatarBadgeLocal.js";

let app = null;
let host = null;

function mountBadge() {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(UserBadge);
  app.mount(host);
  return host;
}

beforeEach(() => {
  window.localStorage.clear();
  currentUser.value = {
    user_id: 7,
    email: "user@example.com",
    display_name: "Minh An",
    role: "user",
  };
  currentPerson.value = {
    person_key: "self",
    name: "Minh An",
    birth_datetime_local: "1994-06-20T09:00:00",
  };
  apiPersons.value = [currentPerson.value];
  apiActivePersonKey.value = "self";
});

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  currentUser.value = null;
  currentPerson.value = null;
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});

describe("UserBadge.vue — Huy hiệu mini Avatar 3D Ngũ Hành cục bộ", () => {
  it("không hiển thị huy hiệu khi chưa đặt hoặc là khách (giữ nguyên UI cũ)", async () => {
    mountBadge();
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();
    expect(host.querySelector(".ub-avatar")?.textContent).toBe("名");

    currentUser.value = null;
    currentPerson.value = null;
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();
    expect(host.querySelector(".ub-guest")).not.toBeNull();
  });

  it("đồng bộ ngay qua yi:avatar-badge-updated và storage event, đổi người/logout tự ẩn, 0 gọi fetch", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    mountBadge();
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();

    saveLocalAvatarBadge(7, "self", { element: "moc", titleVi: "An" });
    await nextTick();
    let badge = host.querySelector('[data-test="ub-avatar-badge"]');
    expect(badge).not.toBeNull();
    expect(badge.dataset.element).toBe("moc");
    expect(badge.getAttribute("aria-label")).toContain("Mộc");
    expect(badge.getAttribute("title")).toContain("Phỉ Thúy Xanh Ngọc");

    // Storage event cập nhật từ tab khác
    const keySelf = buildAvatarBadgeStorageKey(7, "self");
    window.localStorage.setItem(keySelf, JSON.stringify({ element: "hoa", updatedAt: "2027-01-02T04:00:00Z" }));
    window.dispatchEvent(new StorageEvent("storage", { key: keySelf }));
    await nextTick();
    badge = host.querySelector('[data-test="ub-avatar-badge"]');
    expect(badge.dataset.element).toBe("hoa");
    expect(badge.getAttribute("aria-label")).toContain("Hỏa");

    // Đổi sang hồ sơ khác chưa đặt huy hiệu → tự ẩn
    apiActivePersonKey.value = "spouse";
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();

    // Đặt huy hiệu riêng cho hồ sơ khác → hiện đúng sắc Ngũ Hành
    saveLocalAvatarBadge(7, "spouse", { element: "thuy" });
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')?.dataset.element).toBe("thuy");
    expect(fetchSpy).not.toHaveBeenCalled();

    // Logout → tự ẩn ngay
    currentUser.value = null;
    currentPerson.value = null;
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();
    expect(fetchSpy).not.toHaveBeenCalled();

    // Quay lại user 7/self (userDataStore có thể tự tải /api/auth/my/persons) và xóa huy hiệu → 0 gọi mạng cho huy hiệu
    currentUser.value = { user_id: 7, email: "user@example.com", display_name: "Minh An", role: "user" };
    currentPerson.value = { person_key: "self", name: "Minh An" };
    apiActivePersonKey.value = "self";
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')?.dataset.element).toBe("hoa");
    fetchSpy.mockClear();
    clearLocalAvatarBadge(7, "self");
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();

    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("gỡ sạch listener khi unmount", async () => {
    const removeSpy = vi.spyOn(window, "removeEventListener");
    mountBadge();
    await nextTick();
    app.unmount();
    app = null;
    const removedEvents = removeSpy.mock.calls.map((c) => c[0]);
    expect(removedEvents).toContain(AVATAR_BADGE_EVENT);
    expect(removedEvents).toContain("storage");
  });

  it("chịu lỗi SecurityError từ localStorage, không bắn event giả khi lưu thất bại", async () => {
    const originalDescriptor = Object.getOwnPropertyDescriptor(window, "localStorage");
    const events = [];
    const onEvt = (e) => events.push(e.detail);
    window.addEventListener(AVATAR_BADGE_EVENT, onEvt);
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      get() {
        throw new DOMException("blocked", "SecurityError");
      },
    });
    try {
      expect(saveLocalAvatarBadge(7, "self", { element: "kim" })).toBeNull();
      expect(events).toEqual([]);
      mountBadge();
      await nextTick();
      expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();
    } finally {
      window.removeEventListener(AVATAR_BADGE_EVENT, onEvt);
      if (originalDescriptor) {
        Object.defineProperty(window, "localStorage", originalDescriptor);
      }
    }
  });

  it("bỏ qua JSON hỏng trong localStorage và render escape an toàn khi titleVi chứa HTML", async () => {
    const keySelf = buildAvatarBadgeStorageKey(7, "self");
    window.localStorage.setItem(keySelf, "{corrupt-json");
    mountBadge();
    await nextTick();
    expect(host.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();

    const htmlTitle = "<img src=x onerror=alert(1)>";
    saveLocalAvatarBadge(7, "self", { element: "tho", titleVi: htmlTitle });
    await nextTick();
    const badge = host.querySelector('[data-test="ub-avatar-badge"]');
    expect(badge).not.toBeNull();
    expect(badge.dataset.element).toBe("tho");
    expect(badge.getAttribute("title")).toContain(htmlTitle);
    expect(badge.getAttribute("aria-label")).toContain(htmlTitle);
    expect(host.querySelector("img")).toBeNull();
    expect(badge.children.length).toBe(0);
  });
});
