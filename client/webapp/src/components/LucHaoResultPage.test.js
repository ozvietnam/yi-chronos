// @vitest-environment jsdom
import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import LucHaoResultPage from "./LucHaoResultPage.vue";

vi.mock("../lib/api", () => ({
  getHexagramInterpretationV2: vi.fn().mockResolvedValue({}),
  isAuthError: () => false,
  saveLucHaoCase: vi.fn().mockResolvedValue({}),
  submitLucHaoFeedback: vi.fn().mockResolvedValue({}),
}));

const mounted = [];
afterEach(() => {
  while (mounted.length) {
    const { app, el } = mounted.pop();
    app.unmount();
    el.remove();
  }
});

function mountWith(result) {
  const el = document.createElement("div");
  document.body.appendChild(el);
  const app = createApp(LucHaoResultPage, { result });
  app.mount(el);
  mounted.push({ app, el });
  return el;
}

function makeResult(upper, lower) {
  return {
    question_text: "Hỏi hướng triển khai dự án quý tới",
    verdict: { text: "Nên đi từng bước vững." },
    primary_hexagram: { name_vi: "Thuần Càn", binary: "111111" },
    transformed_hexagram: { name_vi: "Thiên Hỏa Đồng Nhân", binary: "111101" },
    moving_lines: [2],
    the_line: 3,
    ung_line: 6,
    mai_hoa_environment: {
      upper_trigram: upper,
      lower_trigram: lower,
      relation: "tương sinh",
      relation_tag: "favorable",
      moving_line_num: 2,
    },
    jingfang_scaffold: {
      palace_trigram: "Càn",
      palace_position_name: "Bản cung",
      palace_element: "Kim",
      najia_per_yao: [],
      hidden_lines: [],
    },
  };
}

describe("LucHaoResultPage (0054 dual imagery & Việt hóa Tab 4)", () => {
  it("hiện 2 thẻ Cặp Hình Tượng Kép khi Thượng và Hạ khác quẻ", async () => {
    const el = mountWith(makeResult("Càn", "Khôn"));
    await nextTick();
    const box = el.querySelector('[data-test="luc-hao-dual-imagery"]');
    expect(box).toBeTruthy();
    const cards = box.querySelectorAll(".luc-hao-dual-card");
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Quẻ Thượng · Quẻ Càn");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[1].textContent).toContain("Quẻ Hạ · Quẻ Khôn");
  });

  it("gộp 1 thẻ khi Thượng và Hạ cùng quẻ", async () => {
    const el = mountWith(makeResult("Ly", "Ly"));
    await nextTick();
    const cards = el.querySelectorAll(".luc-hao-dual-card");
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Thượng & Hạ cùng quẻ · Quẻ Ly");
  });

  it("ẩn khối hình tượng khi tên quẻ không hợp lệ (âm tính)", async () => {
    const el = mountWith(makeResult("toString", "__proto__"));
    await nextTick();
    expect(el.querySelector('[data-test="luc-hao-dual-imagery"]')).toBeNull();
  });

  it("Tab 4 hiển thị tiếng Việt Kinh Phòng thay vì chữ Hán thô", async () => {
    const el = mountWith(makeResult("Càn", "Ly"));
    await nextTick();
    const tab4 = Array.from(el.querySelectorAll(".insight-tabs button")).find((b) =>
      b.textContent.includes("Tab 4")
    );
    expect(tab4.textContent).toContain("Kinh Phòng");
    expect(tab4.textContent).not.toContain("京房");
    tab4.click();
    await nextTick();
    expect(el.querySelector(".jingfang-block h3").textContent).toBe("Tầng sâu Kinh Phòng");
    expect(el.querySelector(".jf-intro").textContent).toContain("Kinh Phòng Dịch");
  });
});
