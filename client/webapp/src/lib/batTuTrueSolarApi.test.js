import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  batTuHonNhan,
  batTuLuanGiai,
  batTuLucThan,
  batTuLuuNien,
  batTuSucKhoe,
  batTuSuNghiep,
  batTuTaiVan,
  downloadBatTuBaoMenhPdf,
} from "./api.js";

const BASE_ARGS = {
  birthDatetimeLocal: "1990-02-15T23:10",
  timezone: "Asia/Ho_Chi_Minh",
  gender: "nam",
};

const TARGET_APIS = [
  { name: "batTuLuanGiai", fn: batTuLuanGiai, path: "/api/bat-tu/luan-giai" },
  { name: "downloadBatTuBaoMenhPdf", fn: downloadBatTuBaoMenhPdf, path: "/api/bat-tu/bao-menh-pdf", isPdf: true },
  { name: "batTuLuuNien", fn: batTuLuuNien, path: "/api/bat-tu/luu-nien" },
  { name: "batTuHonNhan", fn: batTuHonNhan, path: "/api/bat-tu/hon-nhan" },
  { name: "batTuSuNghiep", fn: batTuSuNghiep, path: "/api/bat-tu/su-nghiep" },
  { name: "batTuTaiVan", fn: batTuTaiVan, path: "/api/bat-tu/tai-van" },
  { name: "batTuLucThan", fn: batTuLucThan, path: "/api/bat-tu/luc-than" },
  { name: "batTuSucKhoe", fn: batTuSucKhoe, path: "/api/bat-tu/suc-khoe" },
];

const INVALID_LONGITUDES = [
  Number.NaN,
  Number.POSITIVE_INFINITY,
  Number.NEGATIVE_INFINITY,
  181,
  -181,
  true,
  "",
  null,
  "103.02",
];

let originalFetch;
let fetchMock;

function lastBody() {
  const [, init] = fetchMock.mock.calls.at(-1);
  return JSON.parse(init.body);
}

beforeEach(() => {
  originalFetch = globalThis.fetch;
  fetchMock = vi.fn(async (url) => {
    if (String(url).includes("/bao-menh-pdf")) {
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/pdf" }),
        blob: async () => new Blob(["%PDF-1.4 sample"], { type: "application/pdf" }),
      };
    }
    return {
      ok: true,
      status: 200,
      text: async () => "{}",
    };
  });
  globalThis.fetch = fetchMock;
});

afterEach(() => {
  globalThis.fetch = originalFetch;
  vi.restoreAllMocks();
});

describe("Bát Tự True Solar location sync & NaN fallback", () => {
  for (const { name, fn, path } of TARGET_APIS) {
    describe(name, () => {
      it("gửi birth_province & birth_longitude hợp lệ (gồm biên -180, 0, 180)", async () => {
        await fn({
          ...BASE_ARGS,
          birthProvince: "  Điện Biên  ",
          birthLongitude: 103.02,
        });
        expect(fetchMock.mock.calls.at(-1)[0]).toContain(path);
        expect(lastBody()).toMatchObject({
          birth_datetime_local: BASE_ARGS.birthDatetimeLocal,
          timezone: BASE_ARGS.timezone,
          gender: BASE_ARGS.gender,
          birth_province: "Điện Biên",
          birth_longitude: 103.02,
        });

        for (const lon of [0, -180, 180]) {
          await fn({ ...BASE_ARGS, birthLongitude: lon });
          expect(lastBody().birth_longitude).toBe(lon);
        }
      });

      it("chọn đúng camelCase 0 thay vì snake_case khác", async () => {
        await fn({ ...BASE_ARGS, birthLongitude: 0, birth_longitude: 105.5 });
        expect(lastBody().birth_longitude).toBe(0);
      });

      it("bỏ qua các kinh độ không hợp lệ", async () => {
        for (const badLon of INVALID_LONGITUDES) {
          await fn({ ...BASE_ARGS, birthLongitude: badLon });
          const body = lastBody();
          expect(Object.hasOwn(body, "birth_longitude")).toBe(false);
          expect(Object.hasOwn(body, "birth_province")).toBe(false);
        }
      });

      it("fallback từ birthLongitude lỗi (gồm NaN) sang birth_longitude hợp lệ", async () => {
        for (const badLon of INVALID_LONGITUDES) {
          await fn({ ...BASE_ARGS, birthLongitude: badLon, birth_longitude: 105.5 });
          expect(lastBody().birth_longitude).toBe(105.5);
        }
      });

      it("fallback từ birthProvince toàn khoảng trắng sang birth_province hợp lệ", async () => {
        await fn({ ...BASE_ARGS, birthProvince: "   ", birth_province: "  TP.HCM  " });
        expect(lastBody().birth_province).toBe("TP.HCM");
      });

      it("không gắn khóa vị trí khi không truyền nơi sinh", async () => {
        await fn({ ...BASE_ARGS });
        const body = lastBody();
        expect(Object.hasOwn(body, "birth_province")).toBe(false);
        expect(Object.hasOwn(body, "birth_longitude")).toBe(false);
      });
    });
  }
});
