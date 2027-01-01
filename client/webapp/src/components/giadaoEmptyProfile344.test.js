import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

describe("Gia đạo & ActivePersonBar — không tạo/chọn/nhân bản hồ sơ (YICHRONOS-344-P2-02)", () => {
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

  it("chỉ nhập ngày cưới chưa có thành viên không tự tạo family rỗng trong store", async () => {
    const profileStore = await import("../stores/profileStore.js");
    profileStore.persons.value = [];
    profileStore.families.value = [];
    const { default: FamilySystemPanel } = await import("./FamilySystemPanel.vue");
    app = createApp(FamilySystemPanel);
    app.mount(host);
    await nextTick();
    const weddingInput = host.querySelector('input[type="datetime-local"]');
    weddingInput.value = "2020-05-05T10:00";
    weddingInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(profileStore.families.value).toEqual([]);
  });

  it("bấm Tính cộng hưởng nhiều lần (gia đình rỗng & thêm con) không nhân bản person mồ côi", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({ status: "ok", thai_tue_overlay: [], bridges: [] }),
    })));
    const profileStore = await import("../stores/profileStore.js");
    profileStore.persons.value = [];
    profileStore.families.value = [];
    profileStore.activePersonId.value = null;
    const { default: FamilySystemPanel } = await import("./FamilySystemPanel.vue");
    app = createApp(FamilySystemPanel);
    app.mount(host);
    await nextTick();

    const rows = host.querySelectorAll(".member-row");
    const name0 = rows[0].querySelector('input[type="text"]');
    const year0 = rows[0].querySelector('input[type="number"]');
    name0.value = "An"; name0.dispatchEvent(new Event("input"));
    year0.value = "1990"; year0.dispatchEvent(new Event("input"));
    const name1 = rows[1].querySelector('input[type="text"]');
    const year1 = rows[1].querySelector('input[type="number"]');
    name1.value = "Binh"; name1.dispatchEvent(new Event("input"));
    year1.value = "1992"; year1.dispatchEvent(new Event("input"));
    await nextTick();

    const btn = host.querySelector("button.apply-btn");
    btn.click();
    await vi.waitFor(() => expect(profileStore.persons.value.length).toBe(2));
    btn.click();
    await new Promise((r) => setTimeout(r, 25));
    expect(profileStore.persons.value.length).toBe(2);

    host.querySelector(".add-btn").click();
    await nextTick();
    const newRow = host.querySelectorAll(".member-row")[2];
    const name2 = newRow.querySelector('input[type="text"]');
    const year2 = newRow.querySelector('input[type="number"]');
    name2.value = "Be"; name2.dispatchEvent(new Event("input"));
    year2.value = "2020"; year2.dispatchEvent(new Event("input"));
    await nextTick();

    btn.click();
    await vi.waitFor(() => expect(profileStore.persons.value.length).toBe(3));
    btn.click();
    await new Promise((r) => setTimeout(r, 25));
    expect(profileStore.persons.value.length).toBe(3);
  });

  it("addPerson role=self rỗng ngày sinh không chiếm activePersonId", async () => {
    const profileStore = await import("../stores/profileStore.js");
    profileStore.persons.value = [];
    profileStore.activePersonId.value = null;
    profileStore.addPerson({ role: "self", name: "", birth_datetime_local: "   " });
    expect(profileStore.activePersonId.value).toBeNull();
    const real = profileStore.addPerson({
      role: "self",
      name: "Người mẫu",
      birth_datetime_local: "1990-01-15T06:00",
    });
    expect(profileStore.activePersonId.value).toBe(real.id);
  });

  it("ActivePersonBar ẩn 'sinh — dương' và hiện nút nhập ngày sinh khi hồ sơ rỗng", async () => {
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

  it("ActivePersonBar giữ tên & dropdown đổi người khi hồ sơ thật chỉ có birth_year", async () => {
    const profileStore = await import("../stores/profileStore.js");
    const yearOnly = profileStore.addPerson({
      role: "self",
      name: "Nguyen Van A",
      birth_year: 1988,
      birth_datetime_local: "",
    });
    profileStore.addPerson({
      role: "other",
      name: "Tran Thi B",
      birth_datetime_local: "1992-05-10T08:00",
    });
    profileStore.activePersonId.value = yearOnly.id;
    const { default: ActivePersonBar } = await import("./ActivePersonBar.vue");
    app = createApp(ActivePersonBar);
    app.mount(host);
    await nextTick();
    const txt = host.textContent || "";
    expect(txt).toContain("Nguyen Van A");
    expect(txt).toContain("sinh 1988");
    expect(txt).not.toContain("sinh — dương");
    expect(txt).not.toContain("Chưa có hồ sơ");
    expect(host.querySelector("select.apb-switch")).not.toBeNull();
  });
});
