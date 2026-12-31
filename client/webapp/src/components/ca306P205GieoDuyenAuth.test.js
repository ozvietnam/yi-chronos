import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp } from "vue";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.resetModules();
});

async function mountPanel() {
  const auth = await import("../stores/authStore.js");
  const mod = await import("./GieoDuyenPanel.vue");
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(mod.default);
  const vm = app.mount(host);
  return {
    auth,
    vm,
    cleanup() {
      app.unmount();
      host.remove();
    },
  };
}

describe("YICHRONOS-306-P2-05 — GieoDuyenPanel gửi _authHeaders/credentials & chặn khách bắn 401", () => {
  it("khi đã biết là khách (authReady=true, chưa đăng nhập) thì không bắn POST 401", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const { auth, vm, cleanup } = await mountPanel();
    try {
      auth.authReady.value = true;
      auth.currentUser.value = null;
      auth.sessionToken.value = null;
      fetchMock.mockClear();

      vm.$.setupState.db = "1990-05-15T08:30";
      await vm.$.setupState.runDuyenTho();
      expect(vm.$.setupState.dtho).toContain("đăng nhập");

      vm.$.setupState.soMe = { ten: "An", birth: "1990-05-15T08:30", gender: "nam" };
      vm.$.setupState.soOthers = [{ ten: "Bình", birth: "1992-07-01T10:00", gender: "nữ" }];
      await vm.$.setupState.runSoSanh();
      expect(vm.$.setupState.soErr).toContain("đăng nhập");

      await vm.$.setupState.openSongPhai();
      expect(vm.$.setupState.spErr).toContain("Đăng nhập");

      await vm.$.setupState.runTinhDuyen();
      expect(vm.$.setupState.tdErr).toContain("Đăng nhập");

      expect(fetchMock).not.toHaveBeenCalled();
    } finally {
      cleanup();
    }
  });

  it("khi đã đăng nhập thì cả 4 tuyến require_caller đều kèm X-Session-Token và credentials: include", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/api/auth/me")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ status: "ok", user: { id: 1, role: "user" }, person: null }),
        };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({ narrative: "Lời tâm tình thử", khia_canh: [] }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);
    const { auth, vm, cleanup } = await mountPanel();
    try {
      auth.authReady.value = true;
      auth.currentUser.value = { id: 1, role: "user" };
      auth.sessionToken.value = "tok-p2-05";
      fetchMock.mockClear();

      vm.$.setupState.db = "1990-05-15T08:30";
      await vm.$.setupState.runDuyenTho();

      vm.$.setupState.soMe = { ten: "An", birth: "1990-05-15T08:30", gender: "nam" };
      vm.$.setupState.soOthers = [{ ten: "Bình", birth: "1992-07-01T10:00", gender: "nữ" }];
      await vm.$.setupState.runSoSanh();

      await vm.$.setupState.openSongPhai();
      await vm.$.setupState.runTinhDuyen();

      const targetCalls = fetchMock.mock.calls.filter(
        ([url]) => String(url).startsWith("/api/tu-vi/") || String(url).startsWith("/api/cross-paradigm/"),
      );
      expect(targetCalls).toHaveLength(4);
      expect(targetCalls.map((c) => c[0])).toEqual([
        "/api/tu-vi/duyen-tho",
        "/api/tu-vi/so-sanh-duyen",
        "/api/cross-paradigm/hon-nhan",
        "/api/cross-paradigm/tinh-duyen",
      ]);
      for (const [, opts] of targetCalls) {
        expect(opts.method).toBe("POST");
        expect(opts.credentials).toBe("include");
        expect(opts.headers["X-Session-Token"]).toBe("tok-p2-05");
        expect(opts.headers["Content-Type"]).toBe("application/json");
      }
    } finally {
      cleanup();
    }
  });
});
