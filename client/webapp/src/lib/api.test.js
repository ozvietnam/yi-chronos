import { afterEach, describe, expect, it, vi } from "vitest";
import { castBatTu, castLucHao, getSkyNow, thanSoCompatibilityPdf, thanSoReportPdf } from "./api.js";
import { sessionToken } from "../stores/authStore.js";

afterEach(() => {
  sessionToken.value = null;
  if (typeof window !== "undefined") window.localStorage.clear();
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

  it("giữ detail tiếng Việt ở 422 và ẩn mảng Pydantic object / HTML non-JSON", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 422,
        text: async () => '{"detail":"Ngày giờ sinh không hợp lệ."}',
      })),
    );
    await expect(getSkyNow()).rejects.toMatchObject({
      status: 422,
      message: "Ngày giờ sinh không hợp lệ.",
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 422,
        text: async () => '{"detail":[{"loc":["query","lat"],"msg":"bad"}]}',
      })),
    );
    await expect(getSkyNow()).rejects.not.toThrow(/\[object Object\]|query/);

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 502,
        text: async () => "<html>Bad Gateway</html>",
      })),
    );
    await expect(getSkyNow()).rejects.not.toThrow(/<html>|Bad Gateway/);

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        status: 200,
        text: async () => "<html>oops</html>",
      })),
    );
    await expect(getSkyNow()).rejects.toThrow("Phản hồi từ máy chủ chưa hợp lệ");
  });

  it("castLucHao vẫn fallback sang /calculate khi gặp HTTP 404 (không gãy isHttp404)", async () => {
    const mockFetch = vi
      .fn()
      .mockResolvedValueOnce({
        ok: false,
        status: 404,
        text: async () => '{"detail":"Not Found"}',
      })
      .mockResolvedValueOnce({
        ok: true,
        status: 200,
        text: async () => '{"luc_hao_state":{"ok":true},"calculated_at_utc":"2027-01-01T00:00:00Z"}',
      });
    vi.stubGlobal("fetch", mockFetch);
    const out = await castLucHao({ question_text: "test" });
    expect(out.luc_hao_state).toEqual({ ok: true });
    expect(mockFetch).toHaveBeenCalledTimes(2);
    expect(mockFetch.mock.calls[1][0]).toContain("/calculate");
  });

  it("thanSoReportPdf và thanSoCompatibilityPdf chuyển lỗi 429/500/422 qua loiDeHieu", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 429,
        text: async () => '{"detail":"rate_limited"}',
      })),
    );
    await expect(
      thanSoReportPdf({ name: "Nguyen Van A", birthDate: "1990-05-15" }),
    ).rejects.toMatchObject({
      status: 429,
      message: expect.stringContaining("thử khá nhiều lần"),
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 422,
        text: async () => '{"detail":"Ngày sinh không hợp lệ."}',
      })),
    );
    await expect(
      thanSoCompatibilityPdf({
        nameA: "A",
        birthDateA: "bad",
        nameB: "B",
        birthDateB: "1992-01-01",
      }),
    ).rejects.toMatchObject({
      status: 422,
      message: "Ngày sinh không hợp lệ.",
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 500,
        text: async () => "<html>Internal Error</html>",
      })),
    );
    await expect(
      thanSoReportPdf({ name: "A", birthDate: "1990-05-15" }),
    ).rejects.toMatchObject({
      status: 500,
      message: expect.stringContaining("Máy chủ đang bận"),
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 401,
        text: async () => '{"detail":"Authentication required"}',
      })),
    );
    await expect(
      thanSoReportPdf({ name: "A", birthDate: "1990-05-15" }),
    ).rejects.toMatchObject({
      status: 401,
      message: expect.stringContaining("cần tài khoản"),
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 422,
        text: async () => '{"detail":[{"loc":["body","birth_date"],"msg":"bad"}]}',
      })),
    );
    await expect(
      thanSoCompatibilityPdf({
        nameA: "A",
        birthDateA: "bad",
        nameB: "B",
        birthDateB: "1992-01-01",
      }),
    ).rejects.not.toThrow(/\[object Object\]|birth_date|\{/);

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 502,
        text: async () => "<html>Bad Gateway</html>",
      })),
    );
    await expect(
      thanSoReportPdf({ name: "A", birthDate: "1990-05-15" }),
    ).rejects.not.toThrow(/<html>|Bad Gateway/);
  });

  it("P1-Auth-Cast: POST /api/bat-tu/cast đính X-Session-Token khi localStorage có token và không gửi header rỗng khi thiếu", async () => {
    const mockFetch = vi.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => '{"bat_tu_state":{}}',
    }));
    vi.stubGlobal("fetch", mockFetch);

    // 1. Có token tiêm thẳng trong localStorage (sessionToken trong bộ nhớ còn null)
    sessionToken.value = null;
    window.localStorage.setItem("yi-chronos-auth-v1", JSON.stringify({ token: "tok-ls-406" }));
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    expect(mockFetch).toHaveBeenCalledTimes(1);
    const [url1, opts1] = mockFetch.mock.calls[0];
    expect(url1).toContain("/api/bat-tu/cast");
    expect(opts1.credentials).toBe("include");
    expect(opts1.headers["Content-Type"]).toBe("application/json");
    expect(opts1.headers["X-Session-Token"]).toBe("tok-ls-406");

    // 2. Không có token (và localStorage trống / whitespace) -> không gửi X-Session-Token rỗng
    window.localStorage.setItem("yi-chronos-auth-v1", JSON.stringify({ token: "   " }));
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    expect(mockFetch).toHaveBeenCalledTimes(2);
    const [, opts2] = mockFetch.mock.calls[1];
    expect(opts2.credentials).toBe("include");
    expect(opts2.headers).not.toHaveProperty("X-Session-Token");

    window.localStorage.clear();
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    expect(mockFetch).toHaveBeenCalledTimes(3);
    const [, opts3] = mockFetch.mock.calls[2];
    expect(opts3.headers).not.toHaveProperty("X-Session-Token");
  });
});
