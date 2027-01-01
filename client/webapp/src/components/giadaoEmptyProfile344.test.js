import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

describe("Gia đạo & ActivePersonBar — không tạo/chọn hồ sơ rỗng (YICHRONOS-344-P2-02)", () => {
  let host;
  let app;

  beforeEach(() => {
    localStorage.clear();
    vi.resetModules();
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    app = null;
    host?.remove();
    localStorage.clear();
    vi.unstubAllGlobals();
  });

  it("mở FamilySystemPanel khi chưa có dữ liệu không ghi hồ sơ rỗng vào profileStore", async () => {
    const profileStore = await import("../stores/profileStore.js");
    profileStore.persons.value = [];
    profileStore.activePersonId.value = null;
    const { default: FamilySystemPanel } = await import("./FamilySystemPanel.vue");
    app = createApp(FamilySystemPanel);
    app.mount(host);
    await nextTick();
    expect(profileStore.persons.value).toEqual([]);
    expect(profileStore.activePersonId.value).toBeNull();
  });

  it("addPerson role=self rỗng ngày sinh không chiếm activePersonId", async () => {
    const profileStore = await import("../stores/profileStore.js");
    profileStore.persons.value = [];
    profileStore.activePersonId.value = null;
    profileStore.addPerson({ role: "self", name: "", birth_datetime_local: "" });
    expect(profileStore.activePersonId.value).toBeNull();
    const real = profileStore.addPerson({
      role: "self",
      name: "Người mẫu",
      birth_datetime_local: "1990-01-15T06:00",
    });
    expect(profileStore.activePersonId.value).toBe(real.id);
  });

  it("ActivePersonBar ẩn 'sinh — dương' và hiện nút nhập ngày sinh khi hồ sơ rỗng ngày sinh", async () => {
    const profileStore = await import("../stores/profileStore.js");
    const ghost = profileStore.addPerson({ role: "self", name: "", birth_datetime_local: "" });
    profileStore.activePersonId.value = ghost.id;
    const { default: ActivePersonBar } = await import("./ActivePersonBar.vue");
    app = createApp(ActivePersonBar);
    app.mount(host);
    await nextTick();
    const txt = host.textContent || "";
    expect(txt).toContain("+ Nhập ngày sinh ở tab Hồ sơ");
    expect(txt).not.toContain("sinh — dương");
  });
});
