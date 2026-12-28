import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import BanDocSach5Lop from "./BanDocSach5Lop.vue";
import BookCard from "./BookCard.vue";
import LibraryView from "./LibraryView.vue";

const mounted = [];

function mountComp(Comp, props = {}, listeners = {}) {
  const el = document.createElement("div");
  document.body.appendChild(el);
  const app = createApp({
    render: () => h(Comp, { ...props, ...listeners }),
  });
  app.mount(el);
  mounted.push({ app, el });
  return el;
}

afterEach(() => {
  mounted.splice(0).forEach(({ app, el }) => {
    app.unmount();
    el.remove();
  });
  vi.unstubAllGlobals();
});

describe("BanDocSach5Lop", () => {
  it("hiện đủ 5 lớp từ layout.five_layer, bảng từ điển 4 cột và bật/tắt lớp", async () => {
    const emitted = [];
    const layout = {
      regions: [
        {
          region_id: "r1",
          type: "text",
          lines: [
            { line_id: "l1", source_text: "凡看命先定局。" },
            { line_id: "l2", source_text: "紫微居午。" },
          ],
        },
        {
          region_id: "r2",
          type: "text",
          lines: [
            { line_id: "l3", source_text: "若遇魁钺则主贵。" },
          ],
        },
      ],
      five_layer: {
        passages: [
          {
            passage_id: "p1",
            region_id: "r1",
            source_line_ids: ["l1"],
            layer1_han_co: "凡看命先定局。",
            layer2_am_han_viet: "Phàm khán mệnh tiên định cục.",
            layer3_dich_nghia_vi: "Khi xem cấu trúc lá số, trước tiên phải xác định cách cục nền.",
            layer4_terms: [
              {
                han_co: "定局",
                han_thuong: "格局 / tránh nhầm 'chốt chắc'",
                viet: "Định cục",
                giai_nghia: "Xác lập khung ngũ hành và thế đứng ban đầu.",
                source_urn: "tu-vi:q1:p1",
              },
            ],
            layer4_rule: "Đọc khung trước, chi tiết sau.",
            layer5_modern: "Đọc cấu trúc tổng thể của một bối cảnh trước khi xét từng chi tiết nhỏ.",
            is_transliteration_only: false,
            transliteration_overlap: 0.12,
            quality_codes: [],
            is_clean_translation: true,
          },
          {
            passage_id: "p2",
            region_id: "r2",
            source_line_ids: ["l3"],
            layer1_han_co: "若遇魁钺则主贵。",
            layer2_am_han_viet: "Nhược ngộ Khôi Việt tắc chủ quý.",
            layer3_dich_nghia_vi: "Nhược ngộ Khôi Việt tắc chủ quý.",
            layer4_terms: [],
            layer4_rule: "",
            layer5_modern: "",
            is_transliteration_only: true,
            transliteration_overlap: 1.0,
            quality_codes: ["transliteration_only"],
            is_clean_translation: false,
          },
        ],
        dich_lai_available: true,
        sua_han_applied: 3,
        summary: {
          total_passages: 2,
          clean_passages: 1,
          transliteration_warnings: 1,
        },
      },
    };

    const el = mountComp(
      BanDocSach5Lop,
      {
        layout,
        bookId: "tu-vi-q1",
        pageNum: 12,
        pageImageUrl: "/api/yi-publishing/pages/tu-vi-q1/12/image",
      },
      {
        onSelectSourceLine: (payload) => emitted.push(payload),
      }
    );

    const text = el.textContent;
    expect(text).toContain("Bản đọc 5 lớp từ máy chủ");
    expect(text).toContain("2 câu đã khâu");
    expect(text).toContain("1 câu sạch");
    expect(text).toContain("1 cảnh báo phiên âm");
    expect(text).toContain("3 chỗ hiệu đính chữ Hán");
    expect(text).toContain("凡看命先定局。");
    expect(text).toContain("Phàm khán mệnh tiên định cục.");
    expect(text).toContain("Đang hiện âm Hán-Việt — cần bản dịch nghĩa");
    expect(text).toContain("100%");
    expect(text).toContain("Chữ Hán cổ");
    expect(text).toContain("Hán hiện đại & bẫy dễ nhầm");
    expect(text).toContain("Hán-Việt");
    expect(text).toContain("Giải nghĩa chuyên môn");
    expect(text).toContain("Đọc khung trước, chi tiết sau.");
    expect(text).toContain("tu-vi:q1:p1");

    // Bật/tắt lớp 4
    const toggle4 = [...el.querySelectorAll(".b5-toggle")].find((b) =>
      b.textContent.includes("4 · Từ điển")
    );
    toggle4.click();
    await nextTick();
    expect(el.querySelector(".b5-layer-4")).toBeNull();

    // Bấm "Đối chiếu ảnh gốc" ở thẻ câu thứ 2
    const jumpButtons = el.querySelectorAll(".b5-jump-btn");
    jumpButtons[1].click();
    await nextTick();
    expect(emitted).toHaveLength(1);
    expect(emitted[0]).toEqual({
      regionIdx: 1,
      lineIdx: 0,
      regionId: "r2",
      sourceLineIds: ["l3"],
    });
  });

  it("tự khâu câu cổ văn từ layout.regions, ghép liền 定局 / 魁钺, bỏ lặp lời bình và cảnh báo phiên âm >= 70%", async () => {
    const emitted = [];
    const layout = {
      regions: [
        {
          region_id: "hdr-1",
          type: "page_header",
          lines: [{ line_id: "h1", source_text: "卷一", translation: { text_vi: "Quyển một" } }],
        },
        {
          region_id: "txt-1",
          type: "text",
          lines: [
            {
              line_id: "l1",
              source_text: "凡看命先定",
              am_han_viet: "Phàm khán mệnh tiên định",
              translation: { text_vi: "Khi xem cấu trúc lá số trước tiên phải xác định" },
            },
            {
              line_id: "l2",
              source_text: "局。若遇魁",
              am_han_viet: "cục. Nhược ngộ Khôi",
              translation: { text_vi: "nền tảng. Nhược ngộ Khôi" },
            },
            {
              line_id: "l3",
              source_text: "钺，则主贵。",
              am_han_viet: "Việt, tắc chủ quý.",
              translation: { text_vi: "Việt, tắc chủ quý." },
            },
          ],
        },
        {
          region_id: "txt-2",
          type: "text",
          lines: [
            {
              line_id: "l4",
              source_text: "此言星曜配合。",
              translation: { text_vi: "Lời này nói về sự phối hợp các sao." },
            },
            {
              line_id: "l5",
              source_text: "其理甚明。",
              translation: { text_vi: "Lời này nói về sự phối hợp các sao." },
            },
          ],
        },
      ],
    };

    const el = mountComp(
      BanDocSach5Lop,
      { layout, bookId: "tu-vi-fallback", pageNum: 3 },
      {
        onSelectSourceLine: (payload) => emitted.push(payload),
      }
    );

    const cards = el.querySelectorAll(".b5-card");
    // txt-1 tạo 2 câu (定局。 và 魁钺。), txt-2 tạo 2 câu (bỏ header)
    expect(cards).toHaveLength(4);
    expect(el.textContent).toContain("Tự khâu từ dòng quét");

    // Kiểm ghép liền chữ Hán bị ngắt dòng
    expect(cards[0].textContent).toContain("凡看命先定局。");
    expect(cards[1].textContent).toContain("若遇魁钺，则主贵。");

    // Câu 2 trùng Hán-Việt >= 70% phải bật cảnh báo trung thực
    expect(cards[0].textContent).not.toContain("Đang hiện âm Hán-Việt — cần bản dịch nghĩa");
    expect(cards[1].textContent).toContain("Đang hiện âm Hán-Việt — cần bản dịch nghĩa");

    // Câu l4/l5 trong txt-2 lặp nguyên văn lời bình -> câu l5 phải khử lặp & báo trung thực
    expect(cards[2].textContent).toContain("Lời này nói về sự phối hợp các sao.");
    expect(cards[3].textContent).not.toContain("Lời này nói về sự phối hợp các sao.");
    expect(cards[3].textContent).toContain("Lời bình trùng câu ngay trên — cần tách ý dịch riêng");

    // Kiểm emit đối chiếu ảnh gốc cho câu thứ 2 (bắt đầu ở l2, region txt-1 => regionIdx 1, lineIdx 1)
    cards[1].querySelector(".b5-jump-btn").click();
    await nextTick();
    expect(emitted).toEqual([
      {
        regionIdx: 1,
        lineIdx: 1,
        regionId: "txt-1",
        sourceLineIds: ["l2", "l3"],
      },
    ]);

    // Kiểm khâu liền trong cùng 1 câu có 2 dòng lặp lời bình giống hệt nhau
    const dupLayout = {
      regions: [
        {
          region_id: "txt-dup",
          type: "text",
          lines: [
            {
              line_id: "d1",
              source_text: "甲乙木生",
              translation: { text_vi: "Gỗ Giáp Ất sinh vào mùa xuân." },
            },
            {
              line_id: "d2",
              source_text: "于春月。",
              translation: { text_vi: "Gỗ Giáp Ất sinh vào mùa xuân." },
            },
          ],
        },
      ],
    };
    const dupEl = mountComp(BanDocSach5Lop, { layout: dupLayout, bookId: "dup", pageNum: 1 });
    const viText = dupEl.querySelector(".b5-vi-text").textContent.trim();
    expect(viText).toBe("Gỗ Giáp Ất sinh vào mùa xuân.");
  });

  it("khớp đúng shape PR #151 (han_co_text, am_han_viet, vi_text), giữ dấu ngoặc đóng và cảnh báo phiên âm cả khi layer2 rỗng", () => {
    const layout = {
      regions: [
        {
          region_id: "r1",
          type: "text",
          lines: [{ line_id: "l1", source_text: "子曰：「春生。」" }],
        },
        {
          region_id: "r2",
          type: "text",
          lines: [{ line_id: "l2", source_text: "甲乙木" }],
        },
      ],
      five_layer: {
        passages: [
          {
            passage_id: "srv-1",
            region_id: "r1",
            type: "text",
            source_line_ids: ["l1"],
            han_co_text: "子曰：「春生。」",
            am_han_viet: "Tử viết: Xuân sinh.",
            vi_text: "Khổng Tử nói: Mùa xuân là lúc sinh sôi.",
            translation_source: "dich_lai",
            layer4_terms: [],
            layer4_rule: "",
            layer5_modern: "",
            is_transliteration_only: false,
            transliteration_overlap: 0.1,
            quality_codes: [],
            is_clean_translation: true,
          },
          {
            passage_id: "srv-2",
            region_id: "r2",
            type: "text",
            source_line_ids: ["l2"],
            han_co_text: "甲乙木",
            am_han_viet: "",
            vi_text: "Giáp Ất Mộc",
            translation_source: "old",
            layer4_terms: [],
            layer4_rule: "",
            layer5_modern: "",
            is_transliteration_only: false,
            transliteration_overlap: 0.85,
            quality_codes: [],
            is_clean_translation: true,
          },
          {
            passage_id: "srv-3",
            region_id: "r2",
            type: "text",
            source_line_ids: ["l2"],
            han_co_text: "丙丁火",
            am_han_viet: "Bính Đinh Hỏa",
            vi_text: "Lửa 丙丁 ở phương Nam.",
            translation_source: "old",
            layer4_terms: [],
            layer4_rule: "",
            layer5_modern: "",
            is_transliteration_only: false,
            transliteration_overlap: 0.1,
            quality_codes: [],
            is_clean_translation: true,
          },
        ],
        dich_lai_available: true,
        sua_han_applied: 1,
        summary: {
          total_passages: 3,
          clean_passages: 3,
          transliteration_warnings: 0,
        },
      },
    };

    const el = mountComp(BanDocSach5Lop, { layout, bookId: "pr151-shape", pageNum: 2 });
    const text = el.textContent;
    expect(text).toContain("子曰：「春生。」");
    expect(text).toContain("Tử viết: Xuân sinh.");
    expect(text).toContain("Khổng Tử nói: Mùa xuân là lúc sinh sôi.");
    // Cảnh báo phiên âm bật dù am_han_viet rỗng vì transliteration_overlap >= 0.7
    expect(text).toContain("Đang hiện âm Hán-Việt — cần bản dịch nghĩa");
    expect(text).toContain("85%");
    // summary.clean_passages loại cả câu phiên âm lẫn câu còn sót chữ Hán (chỉ còn 1 câu sạch)
    expect(text).toContain("1 câu sạch");
    expect(text).toContain("1 cảnh báo phiên âm");

    // Kiểm không tách dấu ngoặc đóng thành thẻ lẻ khi ngắt dòng
    const quoteLayout = {
      regions: [
        {
          region_id: "q1",
          type: "text",
          lines: [
            { line_id: "ql1", source_text: "「春生。」", translation: { text_vi: "Mùa xuân sinh sôi." } },
            { line_id: "ql2", source_text: "」乙曰夏長。", translation: { text_vi: "Ất nói mùa hạ trưởng thành." } },
          ],
        },
      ],
    };
    const quoteEl = mountComp(BanDocSach5Lop, { layout: quoteLayout, bookId: "q", pageNum: 1 });
    const quoteCards = quoteEl.querySelectorAll(".b5-card");
    expect(quoteCards).toHaveLength(2);
    expect(quoteCards[0].textContent).toContain("「春生。」」");
    expect(quoteCards[1].textContent).toContain("乙曰夏長。");
  });
});

describe("BookCard & LibraryView", () => {
  it("kẹp tiến độ <= 100% và hiện huy hiệu Đã hiệu đính chữ Hán", () => {
    const el = mountComp(BookCard, {
      book: {
        book_id: "tu-vi-full",
        title_vi: "Tử Vi Đẩu Số Toàn Thư",
        page_count: 120,
        stage: 5,
        stage_label: "Đang hiệu đính",
        has_dich_lai: true,
        dich_lai_pages_count: 8,
        progress: {
          ocr_pct: 112,
          ocr_pages_done: 120,
          ocr_pages_total: 120,
          translation_pct: 102,
          translation_lines_done: 7100,
          translation_lines_total: 6984,
        },
      },
    });

    expect(el.textContent).toContain("Đã hiệu đính chữ Hán (8 trang)");
    const pcts = [...el.querySelectorAll(".progress-pct")].map((n) => n.textContent.trim());
    expect(pcts).toEqual(["100%", "100%"]);
    expect(el.textContent).not.toContain("102%");
    expect(el.textContent).not.toContain("112%");
  });

  it("ẩn mảnh thử nghiệm mặc định khi tải thư viện và bật/tắt được", async () => {
    const fetchUrls = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url) => {
        const u = String(url);
        fetchUrls.push(u);
        if (u.includes("/books")) {
          return new Response(
            JSON.stringify({
              status: "ok",
              books: [
                { book_id: "tu-vi-chinh", title_vi: "Tử Vi Chính Bản", stage: 5, stage_label: "Đang đọc" },
                { book_id: "tu-vi_first5", title_vi: "Mảnh 5 trang", stage: 1, stage_label: "Thử" },
                { book_id: "test-sample", title_vi: "Bản nháp", stage: 1, stage_label: "Thử" },
              ],
            }),
            { status: 200 }
          );
        }
        return new Response(JSON.stringify({ status: "ok", jobs: [] }), { status: 200 });
      })
    );

    const el = mountComp(LibraryView);
    await vi.waitFor(() => expect(el.textContent).toContain("Tử Vi Chính Bản"));

    expect(fetchUrls.some((u) => u.includes("/api/yi-publishing/books?hide_test=true"))).toBe(true);
    expect(el.textContent).not.toContain("Mảnh 5 trang");
    expect(el.textContent).not.toContain("Bản nháp");

    const toggleBtn = el.querySelector(".btn-toggle-test");
    expect(toggleBtn.textContent).toContain("Hiện mảnh thử nghiệm");
    toggleBtn.click();
    await vi.waitFor(() => expect(el.textContent).toContain("Mảnh 5 trang"));
    expect(el.textContent).toContain("Bản nháp");
  });
});
