import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import TuViLaSoPanel from "./TuViLaSoPanel.vue";

let mounted = [];

afterEach(() => {
  mounted.splice(0).forEach(({ app, host }) => {
    app.unmount();
    host.remove();
  });
  vi.unstubAllGlobals();
});

describe("TuViLaSoPanel — liên kết tải nhanh PDF phạm vi công cộng (Đợt 178)", () => {
  it("hiển thị 2 liên kết export-pdf ở chân bảng với rel an toàn, không đặt lên thanh nút lập lá số", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({}), { status: 200 })),
    );
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(TuViLaSoPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const headerActionLinks = [...host.querySelectorAll(".tvls-actions a")];
    expect(headerActionLinks).toEqual([]);

    const links = [...host.querySelectorAll(".tvls-pdf-quicklinks a")].map((a) => ({
      href: a.getAttribute("href"),
      target: a.getAttribute("target"),
      rel: a.getAttribute("rel"),
    }));
    expect(links).toEqual([
      {
        href: "/api/library/restored-books/tu-vi-thuc-chung-tong-hop/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
      {
        href: "/api/library/restored-books/tu-vi-dau-so-toan-thu-viet/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
    ]);
  });
});
