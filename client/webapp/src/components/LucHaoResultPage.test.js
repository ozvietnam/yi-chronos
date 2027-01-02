// @vitest-environment jsdom
import fs from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import LucHaoResultPage from "./LucHaoResultPage.vue";
import {
  decisionQualityLabel,
  paceBucketLabel,
  strategyModeLabel,
  timingUnitHintLabel,
} from "../utils/lucHaoLabels.js";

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

      const copyBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Sao chép Markdown"));
      expect(copyBtn).toBeTruthy();
      copyBtn.click();
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(writeText).toHaveBeenCalledTimes(1);
      expect(host.querySelector('p.ok-msg[role="status"][aria-live="polite"]')?.textContent).toContain("Đã sao chép");

      Object.defineProperty(navigator, "clipboard", { configurable: true, value: undefined });
      copyBtn.click();
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(host.querySelector("p.ok-msg")).toBeNull();
      expect(host.querySelector('p.err-msg[role="alert"]')?.textContent).toContain("Không sao chép được");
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

  it("Việt hóa đầy đủ nhãn Thước đo, Ứng kỳ, Lời khuyên, Phản hồi và 28-tú", async () => {
    expect(decisionQualityLabel("favorable")).toBe("Thuận lợi");
    expect(decisionQualityLabel("mixed")).toBe("Đan xen");
    expect(decisionQualityLabel("regret-risk")).toBe("Rủi ro hối tiếc");
    expect(decisionQualityLabel(null)).toBe("Đan xen");
    expect(decisionQualityLabel("tuy_chinh")).toBe("tuy_chinh");

    expect(strategyModeLabel("execute")).toBe("Triển khai có kiểm soát");
    expect(strategyModeLabel("reframe")).toBe("Điều chỉnh hướng tiếp cận");
    expect(strategyModeLabel("stabilize")).toBe("Giữ ổn định");
    expect(strategyModeLabel(undefined)).toBe("Giữ ổn định");

    expect(paceBucketLabel("fast")).toBe("Nhanh");
    expect(paceBucketLabel("medium")).toBe("Trung bình");
    expect(paceBucketLabel("slow")).toBe("Chậm");
    expect(paceBucketLabel(null)).toBe("Trung bình");
    expect(paceBucketLabel("vua")).toBe("vua");

    expect(timingUnitHintLabel("day_or_hour")).toBe("Ngày hoặc giờ");
    expect(timingUnitHintLabel("day_or_week")).toBe("Ngày hoặc tuần");
    expect(timingUnitHintLabel("month_or_year")).toBe("Tháng hoặc năm");
    expect(timingUnitHintLabel(null)).toBe("Ngày hoặc tuần");

    const richResult = {
      ...SAMPLE_RESULT,
      timing_prediction: {
        best_match: { offset_days: 3, branch: "Mùi", reason: "Hợp ngày" },
        pace_bucket: "fast",
        timing_unit_hint: "day_or_hour",
      },
      ruler_profile: {
        id: "tam_thien_v1",
        confidence: "high",
        layers: {
          context: "Trợ lực",
          process: "Ổn định",
          timing: "Gần",
          action: "Làm nhỏ",
        },
        decision_quality: "favorable",
        strategy_mode: "execute",
        posture_mode: "advance",
        leverage_mode: "normal",
        coalition_strength: "high",
        conflict_mode: "negotiate_first",
        counterparty_risk: "normal_watch",
        scope_gate: "small_ok_big_wait",
        triple_condition_check: {
          timing_ready: true,
          resource_ready: true,
          social_ready: true,
          score: "3/3",
          allow_execute: true,
        },
        one_line_verdict: "Triển khai từng bước.",
        tradeoff_hint: "Giữ nguồn lực.",
        evidence_gate: { status: "ready", note: "Đủ dữ kiện." },
        pair_dynamics: "thunder_wind",
        timing_dual_view: { forward_offsets: [1, 3], reverse_check_offsets: [2, 3, 4] },
        virtue_anchor: "Giữ chuẩn mực.",
        reverse_probe: { best_offset_days: 3, check_offsets: [2, 3, 4], note: "Kiểm tra." },
        staged_plan: { prepare: "Chuẩn bị dữ liệu.", trigger: "Ngày thứ 3.", push: "Mở rộng dần." },
        recovery_cycle: { is_recovery_case: true, reentry_window: [2, 3], note: "Dựng nền." },
        notes: "Ghi chú mẫu.",
      },
      jingfang_scaffold: {
        ...SAMPLE_RESULT.jingfang_scaffold,
        primary_xiu: {
          name_vi: "Giác",
          name_cn: "角",
          quadrant: "Đông",
          spirit: "Thanh Long",
          element_7yao: "Mộc",
          animal: "Giao",
        },
      },
    };
    const host = mountResult(richResult);
    await nextTick();

    expect(host.textContent).toContain("Thẻ gắn (ngăn cách bằng dấu phẩy)");
    expect(host.textContent).not.toContain("Tags (phẩy ngăn cách)");

    const tabs = [...host.querySelectorAll(".insight-tabs button")];
    tabs[1].click();
    await nextTick();
    const tab2Text = host.textContent;
    for (const label of [
      "Thước đo đang dùng",
      "Tam Thiên v1 · Độ tin cậy",
      "Bối cảnh",
      "Diễn tiến",
      "Thời điểm",
      "Hành động",
      "Chất lượng quyết định",
      "Thuận lợi",
      "Hướng chiến lược",
      "Triển khai có kiểm soát",
      "Tư thế hành động",
      "Mức đòn bẩy",
      "Sức mạnh hợp lực",
      "Cách xử lý xung đột",
      "Rủi ro đối tác",
      "Phạm vi triển khai",
      "Kiểm tra tam yếu tố",
      "Cho phép triển khai",
      "Tóm tắt một dòng",
      "Gợi ý đánh đổi",
      "Ngưỡng bằng chứng",
      "Động lực cặp quẻ",
      "Ứng kỳ hai chiều",
      "Chiều thuận:",
      "Kiểm tra ngược:",
      "Điểm neo đức hạnh",
      "Dò kiểm đảo pha",
      "Kế hoạch theo chặng",
      "Chuẩn bị:",
      "Kích hoạt:",
      "Mở rộng:",
      "Chu kỳ phục hồi",
      "Tình huống phục hồi",
      "Thời điểm quay lại:",
      "Nhanh",
      "Ngày hoặc giờ",
    ]) {
      expect(tab2Text).toContain(label);
    }
    for (const forbidden of [
      "Ruler đang dùng",
      "confidence:",
      "Decision quality",
      "Strategy mode",
      "Posture mode",
      "Leverage mode",
      "Coalition strength",
      "Conflict mode",
      "Counterparty risk",
      "Scope gate",
      "Triple condition check",
      "Cho phép execute",
      "One-line verdict",
      "Tradeoff hint",
      "Evidence gate",
      "Pair dynamics",
      "Timing dual view",
      "Reverse check:",
      "Virtue anchor",
      "Reverse probe",
      "Staged plan",
      "Recovery cycle",
      "Case phục hồi",
      "Re-entry:",
      "day_or_hour",
    ]) {
      expect(tab2Text).not.toContain(forbidden);
    }

    tabs[2].click();
    await nextTick();
    expect(host.textContent).toContain("dốc toàn lực");
    expect(host.textContent).not.toContain("all-in");

    tabs[3].click();
    await nextTick();
    expect(host.textContent).toContain("Biểu tượng: Giao");
    expect(host.textContent).not.toContain("Totem:");
  });

  it("gỡ thuật ngữ nội bộ LLM/hậu nghiệm ở khối ghi nhận đối chiếu thực tế và giữ nguyên value API", async () => {
    const host = mountResult(SAMPLE_RESULT);
    await nextTick();

    const submitBtn = host.querySelector(".submit-feedback-btn");
    const block = submitBtn?.closest(".analysis-block");
    expect(block?.querySelector("h4")?.textContent).toBe("Ghi nhận đối chiếu thực tế");
    expect(submitBtn?.textContent).toBe("Gửi ghi nhận đối chiếu");

    const options = [...(block?.querySelectorAll("select option") || [])]
      .slice(0, 4)
      .map((el) => ({ value: el.getAttribute("value"), text: el.textContent.trim() }));
    expect(options).toEqual([
      { value: "matched", text: "Khớp" },
      { value: "partly", text: "Khớp một phần" },
      { value: "false", text: "Chưa khớp" },
      { value: "unknown", text: "Chưa rõ" },
    ]);

    submitBtn.click();
    await nextTick();
    expect(block?.querySelector('p.err-msg[role="alert"]')?.textContent).toContain("gửi ghi nhận đối chiếu");
    expect(host.textContent).not.toContain("Phản hồi hậu nghiệm");
    expect(host.textContent).not.toContain("phản hồi hậu nghiệm");
    expect(host.textContent).not.toContain("huấn luyện LLM");
  });

  it("giữ sàn cỡ chữ CSS >= 12px (0.75rem) trong LucHaoResultPage (Ca 410)", () => {
    const src = fs.readFileSync(path.resolve(__dirname, "LucHaoResultPage.vue"), "utf8");
    const style = src.match(/<style\b[^>]*>([\s\S]*?)<\/style>/)?.[1] || "";
    const decls = [...style.matchAll(/font-size\s*:\s*([^;}\n]+)/g)];
    expect(decls.length).toBeGreaterThan(0);
    for (const [, raw] of decls) {
      const val = raw.trim();
      const mPx = val.match(/^([0-9.]+)px$/) || val.match(/^calc\(\s*([0-9.]+)px\s*\*\s*var\(--reading-scale(?:,\s*1)?\)\s*\)$/);
      const mRem = val.match(/^([0-9.]+)rem$/) || val.match(/^([0-9.]+)em$/);
      const px = mPx ? Number(mPx[1]) : mRem ? Number(mRem[1]) * 16 : NaN;
      expect(px, `font-size không hợp lệ hoặc < 12px: ${val}`).toBeGreaterThanOrEqual(12);
    }
  });
});
