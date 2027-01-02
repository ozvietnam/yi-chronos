import { afterEach, describe, expect, it } from "vitest";
import { createApp, h, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import MuoiHaiCung from "./MuoiHaiCung.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  host?.remove();
});

describe("MuoiHaiCung — cỡ chữ thoáng 56+ & lọc nô bộc không phân biệt hoa/thường", () => {
  it("nhân 100% font-size rem/px với var(--btk-scale, 1) và giữ .mhc.mhc-comfort sau .mhc", () => {
    const src = fs.readFileSync(path.join(__dirname, "MuoiHaiCung.vue"), "utf8");
    const fixedLines = src.split("\n").filter((l) => /font-size:\s*[0-9.]+(?:rem|px);/.test(l));
    expect(fixedLines).toHaveLength(0);
    expect(src.indexOf(".mhc.mhc-comfort")).toBeGreaterThan(src.indexOf(".mhc {"));
  });

  it("bật .mhc-comfort khi comfort=true và đổi 'nô bộc' thường sang 'Cộng sự'", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () =>
        h(MuoiHaiCung, {
          comfort: true,
          cung: [
            {
              cung: "no_boc",
              ten: "nô bộc",
              noi_ve: "bạn bè và nô bộc",
              sao: [],
              cau: [],
              khac: [],
              hien: 0,
            },
          ],
        }),
    });
    app.mount(host);
    await nextTick();
    expect(host.querySelector(".mhc")?.classList.contains("mhc-comfort")).toBe(true);
    expect(host.textContent.toLowerCase()).not.toContain("nô bộc");
    expect(host.textContent).toContain("Cộng sự");
  });
});
