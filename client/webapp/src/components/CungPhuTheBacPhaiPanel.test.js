import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";

const src = readFileSync(resolve(__dirname, "CungPhuTheBacPhaiPanel.vue"), "utf8");

describe("CungPhuTheBacPhaiPanel ruleColor is_neutral", () => {
  it("prioritizes is_neutral before is_cat and maps to neutral class", () => {
    const fnMatch = src.match(/function ruleColor\(rule\)\s*\{[\s\S]*?\n\}/);
    expect(fnMatch).not.toBeNull();
    const fn = new Function("rule", fnMatch[0].replace(/function ruleColor\(rule\)\s*\{/, "").replace(/\n\}$/, ""));
    expect(fn(null)).toBe("muted");
    expect(fn({ detected: false, is_cat: true })).toBe("muted");
    expect(fn({ detected: true, is_neutral: true, is_cat: false })).toBe("neutral");
    expect(fn({ detected: true, is_neutral: true, is_cat: true })).toBe("neutral");
    expect(fn({ detected: true, is_cat: true })).toBe("success");
    expect(fn({ detected: true, is_cat: false })).toBe("warning");
  });

  it("defines .rule .neutral CSS using repository text token", () => {
    expect(src).toMatch(/\.rule \.neutral\s*\{\s*color:\s*var\(--read-text-soft\);/);
  });
});
