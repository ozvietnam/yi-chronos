import { afterEach, describe, expect, it, vi } from "vitest";
import { batTuLuanGiai, castBatTu, castLucHao, downloadBatTuBaoMenhPdf, getSkyNow, request, thanSoCompatibilityPdf, thanSoReportPdf } from "./api.js";
import { logout, sessionToken } from "../stores/authStore.js";

afterEach(() => {
  sessionToken.value = null;
  if (typeof window !== "undefined") window.localStorage.clear();
  vi.restoreAllMocks();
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

  it("P1-Auth-Cast bảo mật: không rò X-Session-Token/cookie ra URL ngoài, xóa token sau logout, chịu lỗi localStorage và tôn trọng x-session-token chữ thường", async () => {
    const mockFetch = vi.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => '{"ok":true}',
    }));
    vi.stubGlobal("fetch", mockFetch);

    sessionToken.value = "tok-secret-406";
    window.localStorage.setItem("yi-chronos-auth-v1", JSON.stringify({ token: "tok-secret-406" }));

    // 1. URL ngoài (https://, //, /\) -> không gắn X-Session-Token và mặc định credentials !== "include"
    await request("https://evil.example/steal");
    await request("//evil.example/steal");
    await request("/\\evil.example/steal");
    await request("/api/ok\nheader");
    for (let i = 0; i < 4; i += 1) {
      const [, opts] = mockFetch.mock.calls[i];
      const headerKeys = Object.keys(opts.headers).map((k) => k.toLowerCase());
      expect(headerKeys).not.toContain("x-session-token");
      expect(opts.credentials).not.toBe("include");
      expect(opts.credentials).toBe("omit");
    }

    // 1b. URL ngoài khi caller tự truyền credentials vẫn tôn trọng caller (nhưng vẫn không gắn X-Session-Token)
    await request("https://evil.example/explicit", { credentials: "same-origin" });
    const [, optsExplicit] = mockFetch.mock.calls[4];
    expect(optsExplicit.credentials).toBe("same-origin");
    expect(Object.keys(optsExplicit.headers).map((k) => k.toLowerCase())).not.toContain("x-session-token");

    // 2. Override x-session-token chữ thường không tạo 2 header trùng nhau
    await request("/api/bat-tu/cast", {
      method: "POST",
      headers: { "x-session-token": "tok-custom-lower" },
      body: JSON.stringify({}),
    });
    const [, optsLower] = mockFetch.mock.calls[5];
    expect(optsLower.credentials).toBe("include");
    expect(optsLower.headers["Content-Type"]).toBe("application/json");
    expect(optsLower.headers["x-session-token"]).toBe("tok-custom-lower");
    expect(optsLower.headers).not.toHaveProperty("X-Session-Token");
    expect(Object.keys(optsLower.headers).filter((k) => k.toLowerCase() === "x-session-token")).toHaveLength(1);

    // 3. logout() xong không còn gửi token cũ
    await logout();
    mockFetch.mockClear();
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    expect(mockFetch).toHaveBeenCalledTimes(1);
    const [, optsAfterLogout] = mockFetch.mock.calls[0];
    expect(Object.keys(optsAfterLogout.headers).map((k) => k.toLowerCase())).not.toContain("x-session-token");

    // 4. localStorage JSON hỏng -> không crash, không gửi X-Session-Token
    window.localStorage.setItem("yi-chronos-auth-v1", "{bad-json");
    mockFetch.mockClear();
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    const [, optsBadJson] = mockFetch.mock.calls[0];
    expect(Object.keys(optsBadJson.headers).map((k) => k.toLowerCase())).not.toContain("x-session-token");

    // 5. localStorage throw SecurityError -> không crash, không gửi X-Session-Token
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new DOMException("blocked", "SecurityError");
    });
    mockFetch.mockClear();
    await castBatTu({ birthDatetimeLocal: "1994-07-08T10:00", gender: "nam" });
    const [, optsSecErr] = mockFetch.mock.calls[0];
    expect(Object.keys(optsSecErr.headers).map((k) => k.toLowerCase())).not.toContain("x-session-token");
  });
});

describe("downloadBatTuBaoMenhPdf (Ca 409)", () => {
  it("gửi POST /api/bat-tu/bao-menh-pdf kèm X-Session-Token khi có, đúng payload và trả Blob PDF", async () => {
    const pdfBlob = new Blob(["%PDF-1.4 sample"], { type: "application/pdf" });
    const mockFetch = vi.fn(async () => ({
      ok: true,
      status: 200,
      headers: new Headers({ "content-type": "application/pdf; charset=binary" }),
      blob: async () => pdfBlob,
    }));
    vi.stubGlobal("fetch", mockFetch);

    sessionToken.value = "tok-pdf-409";
    const controller = new AbortController();
    const out = await downloadBatTuBaoMenhPdf({
      birthDatetimeLocal: "1990-03-15T08:20",
      timezone: "Asia/Ho_Chi_Minh",
      gender: "nữ",
      currentAge: 36,
      signal: controller.signal,
    });
    expect(out).toBe(pdfBlob);
    expect(mockFetch).toHaveBeenCalledTimes(1);
    const [url, opts] = mockFetch.mock.calls[0];
    expect(url).toContain("/api/bat-tu/bao-menh-pdf");
    expect(opts.method).toBe("POST");
    expect(opts.credentials).toBe("include");
    expect(opts.headers["Content-Type"]).toBe("application/json");
    expect(opts.headers.Accept).toBe("application/pdf");
    expect(opts.headers["X-Session-Token"]).toBe("tok-pdf-409");
    expect(opts.signal).toBe(controller.signal);
    expect(JSON.parse(opts.body)).toEqual({
      birth_datetime_local: "1990-03-15T08:20",
      timezone: "Asia/Ho_Chi_Minh",
      gender: "nữ",
      current_age: 36,
    });

    // Không có token & currentAge null -> bỏ qua cả X-Session-Token và current_age
    sessionToken.value = null;
    await downloadBatTuBaoMenhPdf({
      birthDatetimeLocal: "1990-03-15T08:20",
      timezone: "Asia/Ho_Chi_Minh",
      gender: "nam",
      currentAge: null,
    });
    const [, optsNoTok] = mockFetch.mock.calls[1];
    expect(optsNoTok.headers).not.toHaveProperty("X-Session-Token");
    expect(JSON.parse(optsNoTok.body)).toEqual({
      birth_datetime_local: "1990-03-15T08:20",
      timezone: "Asia/Ho_Chi_Minh",
      gender: "nam",
    });
  });

  it("từ chối HTTP 422/500, HTTP 200 JSON/HTML không phải PDF và Blob rỗng", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 422,
        headers: new Headers({ "content-type": "application/json" }),
        text: async () => '{"detail":"Ngày giờ sinh hoặc tham số không hợp lệ."}',
      })),
    );
    await expect(
      downloadBatTuBaoMenhPdf({ birthDatetimeLocal: "bad", timezone: "Asia/Ho_Chi_Minh", gender: "nam" }),
    ).rejects.toMatchObject({
      status: 422,
      message: "Ngày giờ sinh hoặc tham số không hợp lệ.",
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 500,
        headers: new Headers({ "content-type": "application/json" }),
        text: async () => '{"detail":"Traceback secret"}',
      })),
    );
    await expect(
      downloadBatTuBaoMenhPdf({ birthDatetimeLocal: "1990-03-15T08:20", timezone: "Asia/Ho_Chi_Minh", gender: "nam" }),
    ).rejects.toMatchObject({
      status: 500,
      message: expect.stringContaining("Máy chủ đang bận"),
    });

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        text: async () => '{"detail":"Không tạo được PDF."}',
      })),
    );
    await expect(
      downloadBatTuBaoMenhPdf({ birthDatetimeLocal: "1990-03-15T08:20", timezone: "Asia/Ho_Chi_Minh", gender: "nam" }),
    ).rejects.toThrow("Không tạo được PDF.");

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "text/html" }),
        text: async () => "<html>not pdf</html>",
      })),
    );
    await expect(
      downloadBatTuBaoMenhPdf({ birthDatetimeLocal: "1990-03-15T08:20", timezone: "Asia/Ho_Chi_Minh", gender: "nam" }),
    ).rejects.toThrow(/không phải tệp PDF/i);

    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/pdf" }),
        blob: async () => new Blob([], { type: "application/pdf" }),
      })),
    );
    await expect(
      downloadBatTuBaoMenhPdf({ birthDatetimeLocal: "1990-03-15T08:20", timezone: "Asia/Ho_Chi_Minh", gender: "nam" }),
    ).rejects.toThrow(/rỗng/i);
  });

  it("ném lại AbortError nguyên vẹn khi hủy tải Báo Mệnh PDF", async () => {
    const abortErr = new DOMException("The operation was aborted.", "AbortError");
    vi.stubGlobal("fetch", vi.fn(async () => {
      throw abortErr;
    }));
    await expect(
      downloadBatTuBaoMenhPdf({
        birthDatetimeLocal: "1990-03-15T08:20",
        timezone: "Asia/Ho_Chi_Minh",
        gender: "nam",
      }),
    ).rejects.toBe(abortErr);
  });

  it("gửi birth_province và birth_longitude (camelCase/snake_case, gồm 0°) và bỏ qua giá trị rỗng hoặc xấu", async () => {
    const pdfBlob = new Blob(["%PDF-1.4 sample"], { type: "application/pdf" });
    const mockFetch = vi.fn(async (url) => {
      if (String(url).includes("/bao-menh-pdf")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/pdf" }),
          blob: async () => pdfBlob,
        };
      }
      return {
        ok: true,
        status: 200,
        text: async () => '{"luan_giai":{}}',
      };
    });
    vi.stubGlobal("fetch", mockFetch);

    // camelCase hợp lệ (gồm 0°)
    await batTuLuanGiai({
      birthDatetimeLocal: "1990-02-15T23:10",
      gender: "nam",
      birthProvince: "Điện Biên",
      birthLongitude: 103.02,
    });
    await downloadBatTuBaoMenhPdf({
      birthDatetimeLocal: "1990-02-15T23:10",
      gender: "nam",
      birthProvince: "  TP. Hồ Chí Minh  ",
      birthLongitude: 0,
    });
    expect(JSON.parse(mockFetch.mock.calls[0][1].body)).toMatchObject({
      birth_province: "Điện Biên",
      birth_longitude: 103.02,
    });
    expect(JSON.parse(mockFetch.mock.calls[1][1].body)).toMatchObject({
      birth_province: "TP. Hồ Chí Minh",
      birth_longitude: 0,
    });

    // snake_case hợp lệ (và bỏ qua camelCase rỗng)
    await batTuLuanGiai({
      birthDatetimeLocal: "1990-02-15T23:10",
      gender: "nam",
      birthProvince: "   ",
      birth_province: "Hà Nội",
      birth_longitude: 105.85,
    });
    await downloadBatTuBaoMenhPdf({
      birthDatetimeLocal: "1990-02-15T23:10",
      gender: "nam",
      birth_province: "Đà Nẵng",
      birth_longitude: 108.22,
    });
    expect(JSON.parse(mockFetch.mock.calls[2][1].body)).toMatchObject({
      birth_province: "Hà Nội",
      birth_longitude: 105.85,
    });
    expect(JSON.parse(mockFetch.mock.calls[3][1].body)).toMatchObject({
      birth_province: "Đà Nẵng",
      birth_longitude: 108.22,
    });

    // Giá trị rỗng hoặc không hợp lệ -> không gửi khóa
    for (const [prov, lon] of [
      [null, null],
      [undefined, undefined],
      ["", ""],
      ["   ", Number.NaN],
      [null, Number.POSITIVE_INFINITY],
      [null, 181],
      [null, -181],
      [null, true],
      [null, "106.7"],
    ]) {
      await batTuLuanGiai({
        birthDatetimeLocal: "1990-02-15T23:10",
        gender: "nam",
        birthProvince: prov,
        birthLongitude: lon,
      });
      await downloadBatTuBaoMenhPdf({
        birthDatetimeLocal: "1990-02-15T23:10",
        gender: "nam",
        birth_province: prov,
        birth_longitude: lon,
      });
    }
    for (let i = 4; i < mockFetch.mock.calls.length; i += 1) {
      const parsed = JSON.parse(mockFetch.mock.calls[i][1].body);
      expect(Object.hasOwn(parsed, "birth_province")).toBe(false);
      expect(Object.hasOwn(parsed, "birth_longitude")).toBe(false);
    }
  });
});
