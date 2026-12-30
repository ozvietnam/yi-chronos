import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import ClassicalMonographShelf from "./ClassicalMonographShelf.vue";

const SAMPLES = [
  {
    slug: "nhan-tuong-bg-c6-thanh-am",
    title_vi: "Băng Giám ch.6 (Thanh Âm)",
    title_zh: "冰鑑・聲音章第六",
    source_quote_zh: "聲主張，音主斂",
    summary_vi: "Phân biệt lực phát và dư âm.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
  },
  {
    slug: "nhan-tuong-galton-finger-prints-1892",
    title_vi: "Francis Galton (1892)",
    title_zh: "Finger Prints",
    source_quote_zh: "",
    summary_vi: "Ba họ vân tay chuẩn trên 5.000 ngón.",
    primary_source_url: "javascript:alert(1)",
  },
  {
    slug: "nhan-tuong-mayi-ngu-phap-thanh-am",
    title_vi: "Ma Y Thần Tướng — Ngũ Pháp",
    title_zh: "麻衣神相・五法",
    source_quote_zh: "求全在聲",
    summary_vi: "Trọng thần và giọng sáng rõ.",
    primary_source_url: "https://zh.wikisource.org/wiki/test",
  },
  {
    slug: "nhan-tuong-bg-c1-than-cot",
    title_vi: "Băng Giám ch.1 (URL hỏng)",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Mẫu kiểm tra URL lỗi.",
    primary_source_url: "https://",
  },
];

describe("ClassicalMonographShelf — tra cứu chuyên khảo cổ tịch", () => {
  it("lọc đúng theo nhóm sách, tìm từ khóa và chặn liên kết không phải https://", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ClassicalMonographShelf, { monographs: SAMPLES });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    expect(host.querySelectorAll(".cm-item").length).toBe(4);
    // Chặn cả javascript: lẫn URL hỏng "https://"
    expect(host.querySelectorAll("a.cm-src").length).toBe(2);
    expect(host.innerHTML).not.toContain("javascript:");

    // Lọc nhóm Băng Giám
    const bgBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Băng Giám"));
    bgBtn.click();
    await nextTick();
    expect(host.querySelectorAll(".cm-item").length).toBe(2);
    expect(host.textContent).toContain("聲主張，音主斂");

    // Trở về Tất cả rồi tìm từ khóa
    const allBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Tất cả"));
    allBtn.click();
    await nextTick();
    const input = host.querySelector("input.cm-search");
    input.value = "5.000";
    input.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".cm-item").length).toBe(1);
    expect(host.textContent).toContain("Galton");

    const src = fs.readFileSync(path.resolve(__dirname, "ClassicalMonographShelf.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    app.unmount();
    host.remove();
  });
});
