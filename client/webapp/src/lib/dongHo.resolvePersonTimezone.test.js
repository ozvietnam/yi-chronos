import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
  document.body.innerHTML = "";
});

describe("Đợt 240 — resolvePersonTimezone dùng chung & sửa YiHermesChat ADR-0040", () => {
  it("resolvePersonTimezone ưu tiên múi giờ nước ngoài, ngược lại lấy muiCua(birth)", async () => {
    const { resolvePersonTimezone, nhoMui } = await import("./dongHo.js");
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = [{
      id: "r1",
      role: "self",
      name: "Khách 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    }];
    activePersonId.value = "r1";
    expect(resolvePersonTimezone(persons.value[0])).toBe("Asia/Ho_Chi_Minh");

    nhoMui("1970-06-15T01:30", "Etc/GMT-8");
    expect(resolvePersonTimezone(persons.value[0])).toBe("Etc/GMT-8");
    expect(resolvePersonTimezone({ birth_datetime_local: "1970-06-15T01:30", timezone: "" })).toBe("Etc/GMT-8");
    expect(resolvePersonTimezone({ birth_datetime_local: "1970-06-15T01:30", timezone: "Asia/Tokyo" })).toBe("Asia/Tokyo");
    expect(resolvePersonTimezone({ birth_datetime_local: "1990-06-15T08:00", timezone: "" })).toBe("Asia/Ho_Chi_Minh");
    nhoMui("1970-06-15T01:30", "");
  });

  it("YiHermesChat gửi active_person_timezone Etc/GMT-8 theo nhoMui phiên khi hồ sơ 1970 chưa lưu DB", async () => {
    const goi = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body ? JSON.parse(opt.body) : null });
      return {
        ok: true,
        status: 200,
        json: async () => ({ reply: "Chào bạn", provider: "test" }),
        text: async () => JSON.stringify({ reply: "Chào bạn" }),
      };
    }));
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    const { nhoMui } = await import("./dongHo.js");
    persons.value = [{
      id: "h1",
      role: "self",
      name: "Khách 1970",
      birth_datetime_local: "1970-06-15T01:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
    }];
    activePersonId.value = "h1";
    nhoMui("1970-06-15T01:30", "Etc/GMT-8");

    const { default: YiHermesChat } = await import("../components/YiHermesChat.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(YiHermesChat, { inline: true });
    const vm = app.mount(host);
    try {
      vm.$.setupState.inputText = "Xin chào";
      await vm.$.setupState.sendMessage();
      await nextTick();
      const hit = goi.find((g) => g.url.includes("hermes") || g.body?.active_person_timezone);
      expect(hit?.body?.context?.active_person_timezone ?? hit?.body?.active_person_timezone).toBe("Etc/GMT-8");
    } finally {
      nhoMui("1970-06-15T01:30", "");
      app.unmount();
      host.remove();
    }
  });
});
