import { afterEach, describe, expect, it, vi } from "vitest";
import { logout } from "./authStore.js";

afterEach(() => {
  localStorage.clear();
  vi.unstubAllGlobals();
});

describe("Đợt 335 — logout() xóa job đang chờ khỏi localStorage trên trình duyệt dùng chung", () => {
  it("xóa sạch yi_council_job và yi_deep_reading_job khi đăng xuất", async () => {
    localStorage.setItem("yi_council_job", JSON.stringify({ job_id: "c1", person_key: "self" }));
    localStorage.setItem("yi_deep_reading_job", JSON.stringify({ job_id: "d1", person_key: "self" }));
    vi.stubGlobal("fetch", vi.fn(async () => new Response("{}", { status: 200 })));

    await logout();

    expect(localStorage.getItem("yi_council_job")).toBeNull();
    expect(localStorage.getItem("yi_deep_reading_job")).toBeNull();
  });
});
