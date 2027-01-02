import { readFileSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";

describe("OnboardingModal layout guard (852x780 & 360x800)", () => {
  it("ghim nút 'Lưu và bắt đầu' luôn hiển thị với flex column + body cuộn riêng + min-height 44px", () => {
    const src = readFileSync(path.resolve(__dirname, "OnboardingModal.vue"), "utf8");
    expect(src).toMatch(/\.ob-modal\s*\{[^}]*max-height:\s*calc\(100dvh\s*-\s*32px\)/);
    expect(src).toMatch(/\.ob-modal\s*\{[^}]*display:\s*flex/);
    expect(src).toMatch(/\.ob-modal\s*\{[^}]*flex-direction:\s*column/);
    expect(src).toMatch(/\.ob-body\s*\{[^}]*overflow-y:\s*auto/);
    expect(src).toMatch(/\.ob-actions\s*\{[^}]*flex-shrink:\s*0/);
    expect(src).toMatch(/\.ob-submit\s*\{[^}]*min-height:\s*44px/);
    expect(src).toMatch(/\.ob-skip\s*\{[^}]*min-height:\s*44px/);
    expect(src).toContain("Lưu và bắt đầu");
  });
});
