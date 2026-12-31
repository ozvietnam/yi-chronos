import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";
import { lucHaoFailureHint } from "../lib/api.js";

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), "utf8");

describe("Ca 306b — UX Lục Hào, Gieo Duyên, Nhịp giờ & điều hướng di động", () => {
  it("lucHaoFailureHint trả lời mời đăng nhập sạch trên 401 và không rò lệnh dev ở production", () => {
    const err401 = new Error('HTTP 401: {"detail":"Authentication required (web session hoặc X-API-Key + X-User-Id)"}');
    err401.status = 401;
    const msg401 = lucHaoFailureHint(err401, false);
    expect(msg401).toContain("đăng nhập");
    for (const leak of ["HTTP 401", "X-API-Key", "lsof", "uvicorn", ".env", "backend"]) {
      expect(msg401).not.toContain(leak);
    }

    const msgProd = lucHaoFailureHint(new Error("HTTP 500: boom"), false);
    for (const leak of ["lsof", "uvicorn", "VITE_DEV_PROXY_TARGET", ".env", "backend"]) {
      expect(msgProd).not.toContain(leak);
    }
  });

  it("api.js chặn portMismatchSetupHint và thông báo uvicorn khi không ở chế độ dev", () => {
    const src = read("../lib/api.js");
    expect(src).toMatch(/export function portMismatchSetupHint\(\)[\s\S]{0,60}if \(!import\.meta\.env\.DEV\) return "";/);
    expect(src).toMatch(/export function getApiBaseDisplay\(\)[\s\S]{0,60}if \(!import\.meta\.env\.DEV\) return "";/);
  });

  it("MaiHoaClock3D chỉ chạy probe backend ở dev và mời khách đăng nhập trước khi giữ ô gieo", () => {
    const src = read("MaiHoaClock3D.vue");
    expect(src).toContain("IS_DEV && backendProbe.loading");
    expect(src).toContain("if (!IS_DEV) return false;");
    expect(src).toContain("if (!isAuthenticated.value)");
  });

  it("GieoDuyenPanel và LucHaoResultPage xử lý HTTP 401 bằng thông điệp tiếng Việt gọn", () => {
    const gd = read("GieoDuyenPanel.vue");
    expect(gd).toContain("if (r.status === 401)");
    expect(gd).not.toContain('("Lỗi: " + (d.error || "thử lại"))');

    const lh = read("LucHaoResultPage.vue");
    expect(lh).toContain("Bạn cần đăng nhập để lưu hồ sơ nghiệm.");
    expect(lh).not.toContain("Kiểm tra backend rồi thử lại.");
  });

  it("GPSPanel ẩn mã rule_id, Việt hóa nhãn chế độ/mảng đời sống và bắt 401", () => {
    const src = read("GPSPanel.vue");
    expect(src).not.toContain("t.rule_id");
    expect(src).toContain("runtimeModeLabel(");
    expect(src).toContain("DOMAIN_LABEL_VI[p.domain]");
    expect(src).toContain("isAuthError(err)");
  });

  it("main.css cho phép .main-tabs xuống dòng trên màn <= 640px để không khuất nút Khám phá thêm", () => {
    const css = read("../styles/main.css");
    expect(css).toMatch(
      /@media \(max-width: 640px\)\s*\{\s*\.workspace-editorial \.main-tabs\s*\{[^}]*flex-wrap:\s*wrap;[^}]*overflow-x:\s*visible;/
    );
  });
});
