import { afterEach, describe, expect, it, vi } from "vitest";
import { getSkyNow } from "./api.js";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("lib/api.js loiDeHieu formatting", () => {
  it("chuyển HTTP 429 JSON thô sang câu tiếng Việt thân thiện", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 429,
        text: async () => '{"ok":false,"error":"rate_limited","retry_after_seconds":12}',
      })),
    );
    await expect(getSkyNow()).rejects.toMatchObject({
      status: 429,
      message: expect.stringContaining("thử khá nhiều lần"),
    });
    await expect(getSkyNow()).rejects.not.toThrow(/rate_limited|HTTP 429|\{/);
  });

  it("chuyển HTTP 500 JSON thô sang câu tiếng Việt thân thiện", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 500,
        text: async () => '{"detail":"Traceback secret"}',
      })),
    );
    await expect(getSkyNow()).rejects.toMatchObject({
      status: 500,
      message: expect.stringContaining("Máy chủ đang bận"),
    });
    await expect(getSkyNow()).rejects.not.toThrow(/Traceback|HTTP 500|\{/);
  });

  it("giữ mã lỗi 401 để isAuthError nhận diện và trả câu tiếng Việt", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 401,
        text: async () => '{"detail":"Authentication required"}',
      })),
    );
    await expect(getSkyNow()).rejects.toMatchObject({
      status: 401,
      message: expect.stringContaining("cần tài khoản"),
    });
  });
});
