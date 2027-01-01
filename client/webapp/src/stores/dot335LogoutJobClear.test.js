import { afterEach, describe, expect, it, vi } from "vitest";
import { login, logout, signup } from "./authStore.js";

afterEach(() => {
  localStorage.clear();
  vi.unstubAllGlobals();
});

function seedJobs() {
  localStorage.setItem("yi_council_job", JSON.stringify({ job_id: "c1", person_key: "self" }));
  localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "d1", person_key: "self" }));
}

describe("Đợt 335 — authStore xóa job đang chờ khỏi localStorage trên trình duyệt dùng chung", () => {
  it("xóa sạch yi_council_job và yi_deep_reading_job khi đăng xuất (kể cả khi fetch lỗi mạng)", async () => {
    seedJobs();
    vi.stubGlobal("fetch", vi.fn(async () => new Response("{}", { status: 200 })));
    await logout();
    expect(localStorage.getItem("yi_council_job")).toBeNull();
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();

    seedJobs();
    vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("offline"); }));
    await logout();
    expect(localStorage.getItem("yi_council_job")).toBeNull();
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();
  });

  it("xóa sạch job cũ khi login() / signup() thành công (tránh phiên hết hạn rò sang tài khoản mới)", async () => {
    seedJobs();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (url === "/api/auth/login") {
        return new Response(JSON.stringify({ user: { user_id: 2 }, person: null, session_token: "tok" }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", user: { user_id: 2 }, person: null }), { status: 200 });
    }));
    const r1 = await login("a@example.com", "secret123");
    expect(r1.ok).toBe(true);
    expect(localStorage.getItem("yi_council_job")).toBeNull();
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();

    seedJobs();
    vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ user: { user_id: 3 }, person: null, session_token: "tok2" }), { status: 200 })));
    const r2 = await signup("b@example.com", "User B", "secret123");
    expect(r2.ok).toBe(true);
    expect(localStorage.getItem("yi_council_job")).toBeNull();
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();
  });
});
