// @vitest-environment jsdom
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

function makeDualResult(upper, lower) {
  return {
    ...SAMPLE_RESULT,
    primary_hexagram: { name_vi: "Thuần Càn", binary: "111111" },
    transformed_hexagram: { name_vi: "Thiên Hỏa Đồng Nhân", binary: "111101" },
    moving_lines: [2],
    mai_hoa_environment: {
      upper_trigram: upper,
      lower_trigram: lower,
      relation: "tương sinh",
      relation_tag: "favorable",
      moving_line_num: 2,
    },
  };
}

function mountResult(result) {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => new Response(JSON.stringify({}), { status: 404 })),
  );
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(LucHaoResultPage, { result }) });
  app.mount(host);
  mounted.push({ app, host });
  return host;
}

describe("LucHaoResultPage — ghi chú tỷ lệ nền 3.840 bàn (Đợt 188)", () => {
  it("hiển thị tỷ lệ nền Tuần Không ở Tab 2 và tỷ lệ nền Phục Thần ở Tab 4", async () => {
    const host = mountResult(SAMPLE_RESULT);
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
    const writeText = vi.fn(async () => {});
    const prevClip = navigator.clipboard;
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
    try {
      const host = mountResult(SAMPLE_RESULT);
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

describe("LucHaoResultPage — Cặp Hình Tượng Kép (0054) & Việt hóa Tab 4", () => {
  it("hiện 2 thẻ Cặp Hình Tượng Kép khi Thượng và Hạ khác quẻ", async () => {
    const host = mountResult(makeDualResult("Càn", "Khôn"));
    await nextTick();
    const box = host.querySelector('[data-test="luc-hao-dual-imagery"]');
    expect(box).toBeTruthy();
    const cards = box.querySelectorAll(".luc-hao-dual-card");
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Quẻ Thượng · Quẻ Càn");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[1].textContent).toContain("Quẻ Hạ · Quẻ Khôn");
  });

  it("gộp 1 thẻ khi Thượng và Hạ cùng quẻ", async () => {
    const host = mountResult(makeDualResult("Ly", "Ly"));
    await nextTick();
    const cards = host.querySelectorAll(".luc-hao-dual-card");
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Thượng & Hạ cùng quẻ · Quẻ Ly");
  });

  it("ẩn khối hình tượng khi tên quẻ không hợp lệ (âm tính)", async () => {
    const host = mountResult(makeDualResult("toString", "__proto__"));
    await nextTick();
    expect(host.querySelector('[data-test="luc-hao-dual-imagery"]')).toBeNull();
  });

  it("Tab 4 hiển thị tiếng Việt Kinh Phòng thay vì chữ Hán thô", async () => {
    const host = mountResult(makeDualResult("Càn", "Ly"));
    await nextTick();
    const tab4 = [...host.querySelectorAll(".insight-tabs button")].find((b) =>
      b.textContent.includes("Tab 4"),
    );
    expect(tab4?.textContent).toContain("Kinh Phòng");
    expect(tab4?.textContent).not.toContain("京房");
    tab4.click();
    await nextTick();
    expect(host.querySelector(".jingfang-block h3")?.textContent).toBe("Tầng sâu Kinh Phòng");
    expect(host.querySelector(".jf-intro")?.textContent).toContain("Kinh Phòng Dịch");
    expect(host.querySelector(".jf-intro")?.textContent).toContain("tính theo hành bản cung quẻ Chánh");
    expect(host.querySelector(".jf-intro")?.textContent).not.toContain("TA = nguyên tố cung");
  });
});
