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
