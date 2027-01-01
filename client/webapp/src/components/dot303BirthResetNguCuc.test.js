import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import { activePersonId, persons } from "../stores/profileStore.js";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import NguCucLibraryPanel from "./NguCucLibraryPanel.vue";

let app;
afterEach(() => {
  app?.unmount();
  app = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 303 — useActivePersonBirth xóa giờ sinh cũ khi chuyển sang hồ sơ trống & NguCuc kiểm resp.ok", () => {
  it("chuyển từ hồ sơ có giờ sinh sang hồ sơ không có giờ sinh sẽ xóa birthRef và gọi onClear thay vì onReady", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const onReady = vi.fn();
    const onClear = vi.fn();
    const birthRef = ref("");
    try {
      persons.value = [
        { id: "p-has", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
        { id: "p-none", name: "C", gender: "nữ", birth_datetime_local: "", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "p-has";
      app = createApp({
        setup() {
          useActivePersonBirth(birthRef, { onReady, onClear });
          return () => null;
        },
      });
      app.mount(document.createElement("div"));
      await flush();
      expect(birthRef.value).toBe("1990-05-15T08:30");
      expect(onReady).toHaveBeenCalledTimes(1);

      activePersonId.value = "p-none";
      await flush();
      expect(birthRef.value).toBe("");
      expect(onClear).toHaveBeenCalledTimes(1);
      expect(onReady).toHaveBeenCalledTimes(1);
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("xử lý sạch sửa xóa giờ sinh cùng người, đổi người khác múi giờ chỉ gọi onClear 1 lần, chuỗi toàn khoảng trắng & đăng xuất (Đợt 306)", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const onReady = vi.fn();
    const onClear = vi.fn();
    const form = { birth: "" };
    const birthRef = { get value() { return form.birth; }, set value(v) { form.birth = v; } };
    try {
      persons.value = [
        { id: "e-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
        { id: "e-b", name: "B", gender: "nữ", birth_datetime_local: "   ", timezone: "Asia/Tokyo" },
      ];
      activePersonId.value = "e-a";
      app = createApp({
        setup() {
          useActivePersonBirth(birthRef, { onReady, onClear });
          return () => null;
        },
      });
      app.mount(document.createElement("div"));
      await flush();
      expect(form.birth).toBe("1990-05-15T08:30");

      // Sửa xóa trắng giờ sinh của CÙNG người e-a -> phải xóa form.birth & gọi onClear 1 lần
      persons.value = [
        { id: "e-a", name: "A", gender: "nam", birth_datetime_local: "", timezone: "Asia/Ho_Chi_Minh" },
        persons.value[1],
      ];
      await flush();
      expect(form.birth).toBe("");
      expect(onClear).toHaveBeenCalledTimes(1);

      // Quay lại e-a có giờ sinh rồi chuyển sang e-b (khoảng trắng + múi giờ khác) -> onClear chỉ tăng đúng 1 lần
      persons.value = [
        { id: "e-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
        persons.value[1],
      ];
      await flush();
      expect(form.birth).toBe("1990-05-15T08:30");
      onClear.mockClear();
      activePersonId.value = "e-b";
      await flush();
      expect(form.birth).toBe("");
      expect(onClear).toHaveBeenCalledTimes(1);

      // Đăng xuất (activePerson -> null) với getter/setter kiểu PersonalResonance
      persons.value = [
        { id: "e-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "e-a";
      await flush();
      expect(form.birth).toBe("1990-05-15T08:30");
      onClear.mockClear();
      activePersonId.value = null;
      await flush();
      expect(form.birth).toBe("");
      expect(onClear).toHaveBeenCalledTimes(1);
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("giữ nguyên giờ sinh người dùng sửa tay nếu cùng hồ sơ bị xóa trắng giờ sinh (Đợt 308)", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    const onReady = vi.fn();
    const onClear = vi.fn();
    const birthRef = ref("");
    try {
      persons.value = [
        { id: "m-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
      ];
      activePersonId.value = "m-a";
      app = createApp({
        setup() {
          useActivePersonBirth(birthRef, { onReady, onClear });
          return () => null;
        },
      });
      app.mount(document.createElement("div"));
      await flush();
      expect(birthRef.value).toBe("1990-05-15T08:30");

      // Giả lập người dùng sửa tay ô ngày sinh khác với lastSynced
      birthRef.value = "2001-01-02T03:04";
      persons.value = [
        { id: "m-a", name: "A", gender: "nam", birth_datetime_local: "", timezone: "Asia/Ho_Chi_Minh" },
      ];
      await flush();
      expect(birthRef.value).toBe("2001-01-02T03:04");
      expect(onClear).not.toHaveBeenCalled();
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("NguCucLibraryPanel báo HTTP 502 rõ ràng khi API trả HTML lỗi", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad Gateway</html>", { status: 502 })));
    const host = document.createElement("div");
    app = createApp({ render: () => h(NguCucLibraryPanel) });
    app.mount(host);
    host.querySelector(".ncl-toggle").click();
    await flush();
    expect(host.textContent).toContain("HTTP 502");
  });
});
