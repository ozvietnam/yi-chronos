import { describe, expect, it } from "vitest";
import { chiaChuongSach } from "./chiaChuongSach.js";

describe("chiaChuongSach", () => {
  it("tách theo tiêu đề Markdown và chữ Chương/Quyển thật", () => {
    const md = [
      "Lời nói đầu rất ngắn.",
      "",
      "## Chương 1: Thiên Can",
      "Giáp mộc tham thiên.",
      "",
      "## Chương 2: Địa Chi",
      "Tý thủy vượng phương Bắc.",
      "",
      "Chương 3: Ngũ Hành",
      "Kim sinh Thủy.",
    ].join("\n");
    const out = chiaChuongSach(md);
    expect(out).toHaveLength(4);
    expect(out.map((x) => x.title)).toEqual([
      "Mở đầu",
      "Chương 1: Thiên Can",
      "Chương 2: Địa Chi",
      "Chương 3: Ngũ Hành",
    ]);
    expect(out[1].content).toContain("Giáp mộc tham thiên.");
    expect(out[3].content).toContain("Kim sinh Thủy.");
  });

  it("không cắt giữa câu hoặc đoạn văn khi 1 chương vượt trần ký tự", () => {
    const p1 = "Đây là đoạn một đủ dài. ".repeat(12).trim();
    const p2 = "Đây là đoạn hai cũng đủ dài. ".repeat(12).trim();
    const p3 = "Đây là đoạn ba kết thúc trọn vẹn. ".repeat(12).trim();
    const md = `## Chương 1: Dài\n\n${p1}\n\n${p2}\n\n${p3}`;
    const out = chiaChuongSach(md, 420);
    expect(out.length).toBeGreaterThanOrEqual(2);
    expect(out[0].content.endsWith("trọn vẹn.") || out[0].content.endsWith("đủ dài.")).toBe(true);
    expect(out[out.length - 1].content).toContain("đoạn ba kết thúc trọn vẹn.");
    expect(out[0].title).toContain("Chương 1: Dài (1/");
  });

  it("xử lý chuỗi rỗng an toàn", () => {
    expect(chiaChuongSach("")).toEqual([{ title: "Nội dung", content: "" }]);
  });
});
