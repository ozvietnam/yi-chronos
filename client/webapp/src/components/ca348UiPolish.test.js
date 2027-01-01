import fs from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

describe("Ca 348 UX & Việt hóa (YICHRONOS-345-MH-01 / LIB-01 / DV-01)", () => {
  let app, host;

  afterEach(() => {
    app?.unmount();
    app = null;
    host?.remove();
    vi.unstubAllGlobals();
  });

  it("PersonalQuaiPanel dùng 'Giờ thuận nhất:' thay cho 'Best giờ:'", () => {
    const src = fs.readFileSync(
      path.resolve(process.cwd(), "src/components/PersonalQuaiPanel.vue"),
      "utf8"
    );
    expect(src).not.toContain("Best giờ:");
    expect(src).toContain("Giờ thuận nhất:");
  });

  it("VongSaoLibraryPanel dùng 'Nguyên văn đối chiếu', tiêu đề trung thực và placeholder theo dữ liệu thật", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({
        status: "ok",
        stars: [
          {
            sao_vi: "Hóa Lộc",
            sao_zh: "化祿",
            items: [{ text: "Trích mẫu", source: "Nguồn cổ", quote: "化祿" }],
            cung_items: [],
            ket_hop_items: [],
          },
          { sao_vi: "Thiên Không", sao_zh: "天空", items: [], cung_items: [], ket_hop_items: [] },
        ],
        disclaimer: "Đối chiếu nguồn cổ",
      }),
    })));
    host = document.createElement("div");
    document.body.appendChild(host);
    const { default: VongSaoLibraryPanel } = await import("./VongSaoLibraryPanel.vue");
    app = createApp(VongSaoLibraryPanel);
    app.mount(host);
    await nextTick();

    host.querySelector("button.vsl-toggle").click();
    await vi.waitFor(() => {
      const input = host.querySelector("input.vsl-search");
      expect(input).not.toBeNull();
      expect(input.getAttribute("placeholder")).toContain("Hóa Lộc, Thiên Không");
      expect(input.getAttribute("placeholder")).not.toContain("Kình Dương");
    });
    const txt = host.textContent || "";
    expect(txt).toContain("danh mục đã đối chiếu nguồn cổ");
    expect(txt).not.toContain("danh sách đầy đủ");
    expect(txt).not.toContain("quote gốc");
  });

  it("dai-van.html bỏ 'Lưu niên 2026 Bính', '91/91' và giải nghĩa thuật ngữ Tầng 1", () => {
    const html = fs.readFileSync(
      path.resolve(process.cwd(), "public/dai-van.html"),
      "utf8"
    );
    expect(html).not.toContain("Lưu niên 2026 Bính");
    expect(html).not.toContain("91/91");
    expect(html).not.toContain("hàm tất định");
    expect(html).toContain("không có sao chính đứng trực tiếp");
    expect(html).toContain("dễ nảy sinh nút thắt cần gỡ");
    expect(html).toContain("chủ động nắm nhịp");
    expect(html).toContain("công thức cố định từ ngày giờ sinh");
  });
});
