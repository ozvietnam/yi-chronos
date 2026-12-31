import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import LucHaoResultPage from "./LucHaoResultPage.vue";

let mounted = [];

afterEach(() => {
  mounted.splice(0).forEach(({ app, host }) => {
    app.unmount();
    host.remove();
  });
  vi.unstubAllGlobals();
});

const SAMPLE_RESULT = {
  cast_id: "lh-sample",
  cast_datetime_local: "2027-02-06T08:00",
  question_text: "Kiểm tra hiển thị tỷ lệ nền",
  day_stem: "Bính",
  day_branch: "Thìn",
  verdict: { text: "Tham khảo theo quy ước cổ truyền" },
  primary_hexagram: { name_vi: "Thủy Lôi Truân", binary: "010001", king_wen_index: 3 },
  transformed_hexagram: { name_vi: "Thủy Lôi Truân", binary: "010001", king_wen_index: 3 },
  moving_lines: [],
  moving_line_analysis: [],
  the_line: { line_position: 2, branch: "Dần", element: "Mộc" },
  ung_line: { line_position: 5, branch: "Tuất", element: "Thổ" },
  dung_than: { line_position: 1, branch: "Tý", element: "Thủy", luc_than: "Huynh Đệ" },
  energy_flow_summary: "",
  timing_prediction: { best_match: { offset_days: 3, branch: "Mùi" }, pace_bucket: "vua", timing_unit_hint: "ngày" },
  lines: [
    { line_position: 1, symbol: "⚊", branch: "Tý", element: "Thủy", luc_than: "Huynh Đệ", moving: false, is_tuan_khong: true },
  ],
  jingfang_scaffold: {
    palace_trigram: "Khảm",
    palace_position_name: "Nhị thế",
    palace_element: "Thủy",
    shih_yao_position: 2,
    ying_yao_position: 5,
    shen_yao_position: 1,
    najia_per_yao: [
      { yao_position: 1, stem: "Mậu", branch: "Tý", element: "Thủy", luc_than: "Huynh Đệ" },
    ],
    hidden_lines: [
      { luc_than: "Thê Tài", stem: "Mậu", branch: "Ngọ", element: "Hỏa", visible_yao_position: 3, visible_yao_luc_than: "Phụ Mẫu" },
    ],
  },
};

describe("LucHaoResultPage — ghi chú tỷ lệ nền 3.840 bàn (Đợt 188)", () => {
  it("hiển thị tỷ lệ nền Tuần Không ở Tab 2 và tỷ lệ nền Phục Thần ở Tab 4", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({}), { status: 404 })),
    );
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LucHaoResultPage, { result: SAMPLE_RESULT }) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const tabs = [...host.querySelectorAll(".insight-tabs button")];
    tabs[1].click();
    await nextTick();
    const baseNote = host.querySelector('[data-test="luc-hao-64x60-base-rate"]');
    expect(baseNote?.textContent).toContain("3.840 bàn");
    expect(baseNote?.textContent).toContain("79,69%");
    expect(baseNote?.textContent).toContain("16,67%");
    expect(baseNote?.textContent).toContain("82,20%");

    tabs[3].click();
    await nextTick();
    const ptNote = host.querySelector('[data-test="luc-hao-phuc-than-base-rate"]');
    expect(ptNote?.textContent).toContain("68,75%");
    expect(ptNote?.textContent).toContain("44/64");
    expect(ptNote?.textContent).toContain("mỗi loại vắng 25,00%");
    expect(ptNote?.textContent).toContain("64/64");
    const pdfLink = host.querySelector('a[href="/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/export-pdf"]');
    expect(pdfLink?.textContent).toContain("Lục Hào · Mai Hoa · Liên Hoa Thực Chứng v1.0");
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
  });

  it("copyMarkdown xóa thông báo cũ và gắn role='status'/'alert' đầy đủ khi thành công và khi thiếu clipboard", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({}), { status: 404 })),
    );
    const writeText = vi.fn(async () => {});
    const prevClip = navigator.clipboard;
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
    try {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp({ render: () => h(LucHaoResultPage, { result: SAMPLE_RESULT }) });
      app.mount(host);
      mounted.push({ app, host });
      await nextTick();

      const copyBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Copy Markdown"));
      expect(copyBtn).toBeTruthy();
      copyBtn.click();
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(writeText).toHaveBeenCalledTimes(1);
      expect(host.querySelector('p.ok-msg[role="status"][aria-live="polite"]')?.textContent).toContain("Đã copy");

      Object.defineProperty(navigator, "clipboard", { configurable: true, value: undefined });
      copyBtn.click();
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(host.querySelector("p.ok-msg")).toBeNull();
      expect(host.querySelector('p.err-msg[role="alert"]')?.textContent).toContain("Không copy được");
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: prevClip });
    }
  });
});
