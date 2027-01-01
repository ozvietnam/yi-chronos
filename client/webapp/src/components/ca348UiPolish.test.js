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

  it("VongSaoLibraryPanel render 'Nguyên văn đối chiếu' trên cả 3 mục và placeholder theo dữ liệu thật", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({
        status: "ok",
        stars: [
          {
            sao_vi: "Hóa Lộc",
            sao_zh: "化祿",
            items: [{ dich: "Trích định nghĩa", nguon: "Nguồn cổ", quote_goc: "化祿" }],
            cung_items: [{ dich: "Trích theo cung", nguon: "Nguồn cổ", quote_goc: "命宮" }],
            ket_hop_items: [{ dich: "Trích kết hợp", nguon: "Nguồn cổ", quote_goc: "同宮" }],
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
    const summaries = Array.from(host.querySelectorAll("details.vsl-quote > summary")).map((el) => el.textContent.trim());
    expect(summaries).toEqual(["Nguyên văn đối chiếu", "Nguyên văn đối chiếu", "Nguyên văn đối chiếu"]);
    const txt = host.textContent || "";
    expect(txt).toContain("danh mục đã đối chiếu nguồn cổ");
    expect(txt).not.toContain("danh sách đầy đủ");
    expect(txt).not.toContain("quote gốc");
  });

  it("VongSaoLibraryPanel không sinh '(vd )…' khi sao_vi trống/undefined", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({
        status: "ok",
        stars: [{ sao_vi: "", sao_zh: "無", items: [], cung_items: [], ket_hop_items: [] }],
        disclaimer: "",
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
      const ph = host.querySelector("input.vsl-search")?.getAttribute("placeholder") || "";
      expect(ph).toBe("Tìm trong 1 phụ/vòng sao…");
      expect(ph).not.toContain("(vd");
    });
  });

  it("dai-van.html đạt <= 160 ký tự meta description, bỏ '91/91'/'Lưu niên 2026 Bính' & giải nghĩa đúng 'hãm'", () => {
    const html = fs.readFileSync(
      path.resolve(process.cwd(), "public/dai-van.html"),
      "utf8"
    );
    const meta = html.match(/<meta\s+name="description"\s+content="([^"]+)"/);
    expect(meta).not.toBeNull();
    expect(meta[1].length).toBeLessThanOrEqual(160);
    expect(html).not.toContain("Lưu niên 2026 Bính");
    expect(html).not.toContain("91/91");
    expect(html).not.toContain("hàm tất định");
    expect(html).not.toContain("Tứ Hóa tất định");
    expect(html).not.toContain("sáng dịu");
    expect(html).toContain("thế tối/sáng yếu");
    expect(html).toContain("không có sao chính đứng trực tiếp");
    expect(html).toContain("công thức cố định từ ngày giờ sinh");
  });
});
