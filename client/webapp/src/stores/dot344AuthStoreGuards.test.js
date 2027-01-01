import { afterEach, describe, expect, it, vi } from "vitest";

const html200 = () =>
  new Response("<html>502</html>", { status: 200, headers: { "Content-Type": "text/html" } });

afterEach(() => {
  vi.unstubAllGlobals();
  window.localStorage.clear();
});

async function loadFreshAuth(meRes) {
  vi.resetModules();
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url).includes("/api/auth/me")) return meRes ? meRes() : new Response(JSON.stringify({ status: "guest" }), { status: 200 });
    return new Response("{}", { status: 200 });
  }));
  const mod = await import("./authStore.js");
  await new Promise((r) => setTimeout(r, 10));
  return mod;
}

describe("Đợt 344 — authStore chặn HTTP 200 HTML/mảng/thiếu khóa & chống đua /me cũ", () => {
  it("login và signup từ chối HTML 200, mảng rỗng, hoặc thiếu user/session_token; chấp nhận tải hợp lệ", async () => {
    const auth = await loadFreshAuth();
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    for (const bad of [
      html200,
      () => new Response("[]", { status: 200 }),
      () => new Response(JSON.stringify({ user: { id: 1 }, session_token: "" }), { status: 200 }),
      () => new Response(JSON.stringify({ user: "bad", session_token: "tok" }), { status: 200 }),
    ]) {
      fetchSpy.mockResolvedValueOnce(bad());
      const r1 = await auth.login("a@example.test", "pw");
      expect(r1.ok).toBe(false);
      expect(auth.currentUser.value).toBeNull();
      expect(auth.sessionToken.value).toBeNull();

      fetchSpy.mockResolvedValueOnce(bad());
      const r2 = await auth.signup("a@example.test", "A", "pw");
      expect(r2.ok).toBe(false);
      expect(auth.currentUser.value).toBeNull();
      expect(auth.sessionToken.value).toBeNull();
    }

    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ detail: [{ msg: "err" }] }), { status: 422 }));
    const r422 = await auth.login("a@example.test", "pw");
    expect(r422).toEqual({ ok: false, error: "Đăng nhập thất bại" });

    fetchSpy
      .mockResolvedValueOnce(new Response(JSON.stringify({ user: { id: 7, role: "user" }, person: { id: 11 }, session_token: "tok-ok" }), { status: 200 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ status: "ok", user: { id: 7, role: "user" }, person: { id: 11 }, needs_profile_setup: false }), { status: 200 }));
    const rOk = await auth.login("a@example.test", "pw");
    expect(rOk.ok).toBe(true);
    expect(auth.currentUser.value).toEqual({ id: 7, role: "user" });
    expect(auth.sessionToken.value).toBe("tok-ok");
  });

  it("switchPerson, setupProfile, listUsers, listPersons, changePassword, registerUser, forgot/resetPassword chặn phản hồi xấu", async () => {
    const auth = await loadFreshAuth();
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    fetchSpy.mockResolvedValueOnce(html200());
    await expect(auth.switchPerson(1)).rejects.toThrow("chưa hợp lệ");
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ ok: true }), { status: 200 }));
    await expect(auth.switchPerson(1)).rejects.toThrow("chưa hợp lệ");

    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ ok: true }), { status: 200 }));
    await expect(auth.setupProfile({ gender: "nam" })).rejects.toThrow("chưa hợp lệ");
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ person: { id: 9, name: "Hồ sơ mẫu" } }), { status: 200 }));
    await auth.setupProfile({ gender: "nam" });
    expect(auth.currentPerson.value).toEqual({ id: 9, name: "Hồ sơ mẫu" });
    expect(auth.needsProfileSetup.value).toBe(false);

    fetchSpy.mockResolvedValueOnce(html200());
    await expect(auth.listUsers()).rejects.toThrow("invalid payload");
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ users: [] }), { status: 200 }));
    expect(await auth.listUsers()).toEqual({ users: [] });

    fetchSpy.mockResolvedValueOnce(html200());
    await expect(auth.listPersons()).rejects.toThrow("invalid payload");
    fetchSpy.mockResolvedValueOnce(new Response("[]", { status: 200 }));
    expect(await auth.listPersons()).toEqual([]);

    fetchSpy.mockResolvedValueOnce(html200());
    await expect(auth.changePassword("old", "new")).rejects.toThrow("chưa hợp lệ");
    fetchSpy.mockResolvedValueOnce(html200());
    await expect(auth.registerUser({ email: "b@example.test" })).rejects.toThrow("chưa hợp lệ");

    fetchSpy.mockResolvedValueOnce(html200());
    expect((await auth.forgotPassword("a@example.test")).ok).toBe(false);
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ message: "Đã gửi" }), { status: 200 }));
    expect(await auth.forgotPassword("a@example.test")).toEqual({ ok: true, message: "Đã gửi" });

    fetchSpy.mockResolvedValueOnce(new Response("[]", { status: 200 }));
    expect((await auth.resetPassword("tok", "pw")).ok).toBe(false);
    fetchSpy.mockResolvedValueOnce(new Response(JSON.stringify({ message: "Xong" }), { status: 200 }));
    expect(await auth.resetPassword("tok", "pw")).toEqual({ ok: true, message: "Xong" });
  });

  it("logout, signup và login lỗi vẫn bật authReady khi ngắt /api/auth/me khởi động; không hồi sinh currentUser cũ", async () => {
    let releaseMe;
    vi.resetModules();
    window.localStorage.setItem("yi-chronos-auth-v1", JSON.stringify({ token: "   " }));
    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url).includes("/api/auth/me")) {
        return new Promise((resolve) => {
          releaseMe = () => resolve(new Response(JSON.stringify({ status: "ok", user: { id: 99, role: "user" }, person: { id: 1 } }), { status: 200 }));
        });
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));
    const auth = await import("./authStore.js");
    expect(auth.sessionToken.value).toBeNull();
    expect(auth.authReady.value).toBe(false);
    await auth.logout();
    expect(auth.authReady.value).toBe(true);
    releaseMe();
    await Promise.resolve();
    await Promise.resolve();
    expect(auth.currentUser.value).toBeNull();
    expect(auth.currentPerson.value).toBeNull();

    // signup ngắt bootstrap /me phải mở khóa authReady
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url).includes("/api/auth/me")) return new Promise(() => {});
      if (String(url).includes("/api/auth/signup")) {
        return Promise.resolve(new Response(JSON.stringify({ user: { id: 12 }, person: null, session_token: "tok-s" }), { status: 200 }));
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));
    const auth2 = await import("./authStore.js");
    const sRes = await auth2.signup("s@example.test", "S", "pw");
    expect(sRes.ok).toBe(true);
    expect(auth2.authReady.value).toBe(true);

    // login bị logout ngắt giữa chừng lúc chờ /me phải trả ok: false
    vi.resetModules();
    let releaseLoginMe;
    let meCalls = 0;
    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url).includes("/api/auth/me")) {
        meCalls += 1;
        if (meCalls === 1) return Promise.resolve(new Response(JSON.stringify({ status: "guest" }), { status: 200 }));
        return new Promise((resolve) => {
          releaseLoginMe = () => resolve(new Response(JSON.stringify({ status: "ok", user: { id: 5 } }), { status: 200 }));
        });
      }
      if (String(url).includes("/api/auth/login")) {
        return Promise.resolve(new Response(JSON.stringify({ user: { id: 5 }, session_token: "tok-l" }), { status: 200 }));
      }
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));
    const auth3 = await import("./authStore.js");
    await new Promise((r) => setTimeout(r, 10));
    const loginPromise = auth3.login("l@example.test", "pw");
    await vi.waitFor(() => expect(releaseLoginMe).toBeTypeOf("function"));
    await auth3.logout();
    releaseLoginMe();
    const lRes = await loginPromise;
    expect(lRes.ok).toBe(false);
    expect(auth3.currentUser.value).toBeNull();
  });

  it("changePassword bị logout ngắt không gọi lại /api/auth/me", async () => {
    const auth = await loadFreshAuth();
    let releasePw;
    let meCount = 0;
    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url).includes("/api/auth/change-password")) {
        return new Promise((resolve) => {
          releasePw = () => resolve(new Response(JSON.stringify({ ok: true }), { status: 200 }));
        });
      }
      if (String(url).includes("/api/auth/me")) meCount += 1;
      return Promise.resolve(new Response("{}", { status: 200 }));
    }));
    const p = auth.changePassword("old", "new");
    await vi.waitFor(() => expect(releasePw).toBeTypeOf("function"));
    await auth.logout();
    releasePw();
    await p;
    expect(meCount).toBe(0);
  });
});
