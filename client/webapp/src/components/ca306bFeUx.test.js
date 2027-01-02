import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, onMounted } from "vue";
import {
  getApiBaseDisplay,
  isAuthError,
  lucHaoFailureHint,
  portMismatchSetupHint,
} from "../lib/api.js";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.resetModules();
});

describe("Ca 306b — UX Lục Hào, Gieo Duyên, Nhịp giờ & điều hướng di động", () => {
  it("isAuthError nhận diện đúng 401 theo status, HTTP 401 và thông điệp xác thực", () => {
    const e1 = new Error("unauthorized");
    e1.status = 401;
    expect(isAuthError(e1)).toBe(true);
    expect(isAuthError(new Error("HTTP 401: denied"))).toBe(true);
    expect(isAuthError(new Error("Authentication required"))).toBe(true);
    expect(isAuthError(new Error("HTTP 500: boom"))).toBe(false);
  });

  it("chế độ production (DEV=false) loại bỏ toàn bộ lệnh dev khỏi helper API", async () => {
    vi.stubEnv("DEV", false);
    vi.resetModules();
    const api = await import("../lib/api.js");
    expect(api.portMismatchSetupHint()).toBe("");
    expect(api.getApiBaseDisplay()).toBe("");

    const err401 = new Error('HTTP 401: {"detail":"Authentication required (web session hoặc X-API-Key + X-User-Id)"}');
    err401.status = 401;
    const msg401 = api.lucHaoFailureHint(err401);
    expect(msg401).toContain("đăng nhập");
    for (const leak of ["HTTP 401", "X-API-Key", "lsof", "uvicorn", ".env", "backend"]) {
      expect(msg401).not.toContain(leak);
    }

    const msgNet = api.lucHaoFailureHint(new Error("Failed to fetch"));
    expect(msgNet).toContain("kiểm tra mạng");
    for (const leak of ["lsof", "uvicorn", "VITE_DEV_PROXY_TARGET", ".env", "backend"]) {
      expect(msgNet).not.toContain(leak);
    }

    const msg500 = api.lucHaoFailureHint(new Error("HTTP 500: boom"));
    for (const leak of ["lsof", "uvicorn", "VITE_DEV_PROXY_TARGET", ".env", "backend"]) {
      expect(msg500).not.toContain(leak);
    }
  });

  it("chế độ dev vẫn giữ gợi ý cổng để kỹ thuật viên sửa lỗi cục bộ", () => {
    expect(import.meta.env.DEV).toBe(true);
    expect(portMismatchSetupHint()).toContain("uvicorn");
    expect(getApiBaseDisplay()).toContain("VITE_API_BASE");
    expect(lucHaoFailureHint(new Error("HTTP 404: missing"))).toContain("uvicorn");
  });

  it("GieoDuyenPanel trả lời mời đăng nhập tiếng Việt ở cả runDuyenTho và runSoSanh khi HTTP 401", async () => {
    const fetchMock = vi.fn(async () => ({
      ok: false,
      status: 401,
      json: async () => ({ detail: "Authentication required" }),
    }));
    vi.stubGlobal("fetch", fetchMock);

    const mod = await import("./GieoDuyenPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(mod.default);
    const vm = app.mount(host);
    try {
      vm.$.setupState.db = "1990-05-15T08:30";
      await vm.$.setupState.runDuyenTho();
      expect(vm.$.setupState.dtho).toContain("đăng nhập");
      expect(vm.$.setupState.dtho).not.toContain("Lỗi: thử lại");

      vm.$.setupState.soMe = { ten: "An", birth: "1990-05-15T08:30", gender: "nam" };
      vm.$.setupState.soOthers = [{ ten: "Bình", birth: "1992-07-01T10:00", gender: "nữ" }];
      await vm.$.setupState.runSoSanh();
      expect(vm.$.setupState.soErr).toContain("đăng nhập");
      expect(vm.$.setupState.soRes).toBeNull();
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("GPSPanel ẩn rule_id, Việt hóa chế độ/mảng đời sống và bắt HTTP 401 thật", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/api/gps-day")) {
        return {
          ok: true,
          status: 200,
          text: async () => JSON.stringify({
            date_local: "2027-01-01",
            day_quai: "Càn",
            day_quai_king_wen: 1,
            day_pillar: "Giáp Tý",
            solar_term: "Đông chí",
            composed_summary: "Tóm tắt thử nghiệm",
            runtime_mode: { mode: "EXPERIMENTAL", message: "Chế độ thử nghiệm cá nhân." },
            triggers: [
              {
                hour_branch: "Ngọ",
                hour_midpoint: 12,
                domain: "decision",
                domain_vi: "Quyết định",
                score: 90,
                action_text: "Chốt việc nhỏ",
                rule_id: "gps:decision:high:Ngọ",
              },
            ],
          }),
        };
      }
      return {
        ok: false,
        status: 401,
        text: async () => JSON.stringify({ detail: "Authentication required" }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);

    const mod = await import("./GPSPanel.vue");
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(mod.default);
    const vm = app.mount(host);
    try {
      vm.$.setupState.inputBirth = "1990-05-15T08:30";
      vm.$.setupState.inputTargetDate = "2027-01-01";
      await vm.$.setupState.computePreview();
      expect(host.textContent).toContain("Thử nghiệm:");
      expect(host.textContent).not.toContain("EXPERIMENTAL:");
      expect(host.textContent).not.toContain("gps:decision:high:Ngọ");
      expect(host.querySelector(".t-rule")).toBeNull();

      await vm.$.setupState.preRegister();
      expect(vm.$.setupState.errorMsg).toContain("đăng nhập");
      expect(vm.$.setupState.errorMsg).not.toContain("HTTP 401");
    } finally {
      app.unmount();
      host.remove();
    }
  });

  it("main.css đặt @media (max-width: 640px) sau @media (max-width: 980px) để giữ padding đáy", () => {
    const css = read("../styles/main.css");
    const idx980 = css.lastIndexOf("@media (max-width: 980px)");
    const idx640 = css.lastIndexOf("@media (max-width: 640px)");
    expect(idx980).toBeGreaterThan(-1);
    expect(idx640).toBeGreaterThan(idx980);
    const tail = css.slice(idx640);
    expect(tail).toMatch(/flex-wrap:\s*wrap/);
    expect(tail).toMatch(/overflow-x:\s*visible/);
    expect(tail).toMatch(/padding:\s*4px 10px 6px/);
  });

  it("MaiHoaClock3D giữ guard authReady && !isAuthenticated và import.meta.env.DEV trực tiếp", () => {
    const src = read("MaiHoaClock3D.vue");
    expect(src).toContain("authReady && !isAuthenticated");
    expect(src).toContain("if (!import.meta.env.DEV) return false;");
    expect(src).not.toContain("const IS_DEV =");
    expect(src).toContain(".cast-login-note {");
  });

  it("MaiHoaClock3D gập công thức mod 8/mod 6 vào <details data-tier='3'> đóng sẵn (Ca 354)", () => {
    const src = read("MaiHoaClock3D.vue");
    expect(src).toMatch(/<details class="formula-details" data-tier="3">[\s\S]*formulaText\.upper[\s\S]*formulaText\.lower[\s\S]*formulaText\.moving[\s\S]*<\/details>/);
    expect(src).not.toMatch(/<details class="formula-details" data-tier="3" open/);
  });

  it("MaiHoaClock3D giữ sàn cỡ chữ CSS >= 12px (0.75rem) (Ca 410)", () => {
    const src = read("MaiHoaClock3D.vue");
    const style = src.match(/<style\b[^>]*>([\s\S]*?)<\/style>/)?.[1] || "";
    const decls = [...style.matchAll(/font-size\s*:\s*([^;}\n]+)/g)];
    expect(decls.length).toBeGreaterThan(0);
    for (const [, raw] of decls) {
      const val = raw.trim();
      const mPx = val.match(/^([0-9.]+)px$/) || val.match(/^calc\(\s*([0-9.]+)px\s*\*\s*var\(--reading-scale(?:,\s*1)?\)\s*\)$/);
      const mRem = val.match(/^([0-9.]+)rem$/) || val.match(/^([0-9.]+)em$/);
      const px = mPx ? Number(mPx[1]) : mRem ? Number(mRem[1]) * 16 : NaN;
      expect(px, `font-size không hợp lệ hoặc < 12px: ${val}`).toBeGreaterThanOrEqual(12);
    }
  });

  it("EclipsesPanel Việt hóa total_or_annular thành 'toàn phần / hình khuyên' (Ca 400 Wave 54)", async () => {
    const src = read("EclipsesPanel.vue");
    expect(src).toContain('total_or_annular: "toàn phần / hình khuyên"');
    expect(src).not.toContain("toàn phần / annular");

    vi.resetModules();
    vi.doMock("../stores/useActivePersonBirth.js", () => ({
      useActivePersonBirth: (birthRef) => {
        birthRef.value = "1990-05-15T08:30";
      },
    }));
    vi.doMock("../lib/dongHo.js", () => ({
      lucSinhThat: vi.fn(async () => new Date("1990-05-15T01:30:00Z")),
    }));
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => JSON.stringify({
        birth_utc: "1990-05-15T01:30:00Z",
        eclipses: [
          {
            date_utc: "2026-08-12T17:45:00Z",
            age_years: 36.2,
            eclipse_type: "solar",
            eclipse_subtype: "total_or_annular",
            eclipse_sign: "leo",
            eclipse_sign_degree: 20.0,
            importance: "major",
            activations: [{ natal_point: "sun", orb_deg: 1.2, importance: "major" }],
          },
        ],
      }),
    })));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const mod = await import("./EclipsesPanel.vue");
    const app = createApp(mod.default);
    const vm = app.mount(host);
    try {
      await vm.$.setupState.load();
      await Promise.resolve();
      expect(host.textContent).toContain("toàn phần / hình khuyên");
      expect(host.textContent).not.toContain("annular");
    } finally {
      app.unmount();
      host.remove();
      vi.doUnmock("../stores/useActivePersonBirth.js");
      vi.doUnmock("../lib/dongHo.js");
    }
  });

  it("GPSPanel khởi tạo inputTargetDate trước useActivePersonBirth để không bật lỗi khi mở kèm ?birth= (Ca 400 Wave 54)", async () => {
    const fetchMock = vi.fn(async () => ({
      ok: true,
      status: 200,
      text: async () => JSON.stringify({
        date_local: "2027-01-03",
        day_quai: "Càn",
        day_quai_king_wen: 1,
        day_pillar: "Giáp Tý",
        solar_term: "Đông chí",
        composed_summary: "Tóm tắt",
        triggers: [],
      }),
    }));
    vi.resetModules();
    vi.stubGlobal("fetch", fetchMock);
    vi.doMock("../stores/useActivePersonBirth.js", () => ({
      useActivePersonBirth: (birthRef, opts = {}) => {
        onMounted(() => {
          birthRef.value = "1990-05-15T08:30";
          opts.onReady?.(birthRef.value);
        });
      },
    }));
    const host = document.createElement("div");
    document.body.appendChild(host);
    const mod = await import("./GPSPanel.vue");
    const app = createApp(mod.default);
    const vm = app.mount(host);
    try {
      await new Promise((r) => setTimeout(r, 0));
      expect(vm.$.setupState.inputTargetDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
      expect(vm.$.setupState.errorMsg).toBe("");
      expect(host.textContent).not.toContain("Cần ngày sinh + ngày mục tiêu");
      const gpsCalls = fetchMock.mock.calls.filter(([url]) => String(url).includes("/api/gps-day"));
      expect(gpsCalls).toHaveLength(1);
      expect(String(gpsCalls[0][0])).toContain(vm.$.setupState.inputTargetDate);
    } finally {
      app.unmount();
      host.remove();
      vi.doUnmock("../stores/useActivePersonBirth.js");
    }
  });
});
