import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import ClassicalMonographShelf from "./ClassicalMonographShelf.vue";

const SAMPLES = [
  {
    slug: "nhan-tuong-bg-c6-thanh-am",
    title_vi: "Băng Giám ch.6 (Thanh Âm)",
    title_zh: "冰鑑・聲音章第六",
    source_quote_zh: "聲主張，音主斂",
    summary_vi: "Phân biệt lực phát và dư âm.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
  },
  {
    slug: "nhan-tuong-galton-finger-prints-1892",
    title_vi: "Francis Galton (1892)",
    title_zh: "Finger Prints",
    source_quote_zh: "",
    summary_vi: "Ba họ vân tay chuẩn trên 5.000 ngón.",
    primary_source_url: "javascript:alert(1)",
  },
  {
    slug: "nhan-tuong-mayi-ngu-phap-thanh-am",
    title_vi: "Ma Y Thần Tướng — Ngũ Pháp",
    title_zh: "麻衣神相・五法",
    source_quote_zh: "求全在聲",
    summary_vi: "Trọng thần và giọng sáng rõ.",
    primary_source_url: "https://zh.wikisource.org/wiki/test",
  },
  {
    slug: "nhan-tuong-bg-c1-than-cot",
    title_vi: "Băng Giám ch.1 (URL hỏng)",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Mẫu kiểm tra URL lỗi.",
    primary_source_url: "https://",
  },
  {
    slug: "nhan-tuong-bang-giam-quan-dong-tinh",
    title_vi: "Băng Giám — Quan động tĩnh",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Xét hành động và sự điềm tĩnh.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
  },
  {
    slug: "nhan-tuong-tuan-tu-hinh-bat-thang-tam-thuat",
    title_vi: "Tuân Tử — Hình bất thắng tâm",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Tâm và phương pháp đứng trước hình tướng.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90",
  },
  {
    slug: "nhan-tuong-nhan-luan-quyen-ha-than-an-khi-tinh",
    title_vi: "Nhân Luân — Thần an khí tĩnh",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Giữ thăng bằng trước khen chê.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB",
  },
  {
    slug: "nhan-tuong-tam-tuong-va-hinh-khi-than",
    title_vi: "Tâm Tướng — Hình < Khí < Thần < Tâm",
    title_zh: "",
    source_quote_zh: "",
    summary_vi: "Thứ bậc bốn tầng đọc tướng.",
    primary_source_url: "https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87",
  },
];

describe("ClassicalMonographShelf — tra cứu chuyên khảo cổ tịch", () => {
  it("lọc đúng theo nhóm sách, tìm từ khóa và chặn liên kết không phải https://", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ClassicalMonographShelf, { monographs: SAMPLES });
    app.mount(host);
    await nextTick();

    expect(host.querySelector("section")?.getAttribute("role")).toBe("region");
    expect(host.querySelectorAll(".cm-item").length).toBe(8);
    // Chặn cả javascript: lẫn URL hỏng "https://"
    expect(host.querySelectorAll("a.cm-src").length).toBe(6);
    expect(host.innerHTML).not.toContain("javascript:");

    // Lọc nhóm Băng Giám (gồm cả slug rút gọn bg- và đầy đủ bang-giam-)
    const bgBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Băng Giám"));
    bgBtn.click();
    await nextTick();
    expect(host.querySelectorAll(".cm-item").length).toBe(3);
    expect(host.textContent).toContain("聲主張，音主斂");

    // Lọc nhóm Tâm Tướng · Tuân Tử (gồm cả tuan-tu-, nhan-luan-, tam-tuong-)
    const ttBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Tâm Tướng"));
    ttBtn.click();
    await nextTick();
    expect(host.querySelectorAll(".cm-item").length).toBe(3);

    // Trở về Tất cả rồi tìm từ khóa
    const allBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Tất cả"));
    allBtn.click();
    await nextTick();
    const input = host.querySelector("input.cm-search");
    input.value = "5.000";
    input.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".cm-item").length).toBe(1);
    expect(host.textContent).toContain("Galton");

    const src = fs.readFileSync(path.resolve(__dirname, "ClassicalMonographShelf.vue"), "utf-8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(host.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);

    app.unmount();
    host.remove();
  });

  it("tải lười mục lục sách cổ Đông – Tây, lọc theo truyền thống và chặn URL pdf không hợp lệ", async () => {
    const origFetch = globalThis.fetch;
    globalThis.fetch = async () => ({
      ok: true,
      json: async () => ({
        total_books: 3,
        dong_books: 1,
        tay_books: 2,
        total_chapters_all: 3,
        books: [
          { book_id: "nhan-tuong-linh-khu-ngu-sac-pd", tradition: "dong", label_vi: "Linh Khu", chapter_count: 1 },
          { book_id: "nhan-tuong-duchenne-1862-pd", tradition: "tay", label_vi: "Duchenne (1862)", chapter_count: 1 },
          { book_id: "nhan-tuong-tay-phuong-cheiro-galton", tradition: "tay", label_vi: "Galton (1892) · Cheiro (1900)", chapter_count: 1 },
        ],
        chapters: [
          {
            book_id: "nhan-tuong-linh-khu-ngu-sac-pd",
            tradition: "dong",
            book_label_vi: "Linh Khu",
            slug: "lk-01",
            title_vi: "Ngũ Quan & Minh Đường",
            title_zh: "五閱五使",
            source_quote_zh: "明堂者，鼻也。",
            summary_vi: "Nền tảng khí sắc và sự điều hòa.",
            primary_source_url: "https://zh.wikisource.org/wiki/test",
            pdf_url: "/api/library/restored-books/nhan-tuong-linh-khu-ngu-sac-pd/export-pdf",
          },
          {
            book_id: "nhan-tuong-duchenne-1862-pd",
            tradition: "tay",
            book_label_vi: "Duchenne (1862)",
            slug: "dc-01",
            title_vi: "Giải mã cơ mặt quanh mắt",
            title_zh: "Analyse (1862)",
            source_quote_zh: "",
            summary_vi: "Cơ chế nụ cười tự nhiên.",
            primary_source_url: "https://archive.org/details/b2491941x_0001",
            pdf_url: "javascript:alert(1)",
          },
          {
            book_id: "nhan-tuong-tay-phuong-cheiro-galton",
            tradition: "tay",
            book_label_vi: "Galton (1892) · Cheiro (1900)",
            slug: "ch-01",
            title_vi: "Thư giãn cổ và giọng ấm",
            title_zh: "Voice Test",
            source_quote_zh: "",
            summary_vi: "Mở hàm thoải mái, tránh gồng máy móc để thanh âm đều.",
            primary_source_url: "https://archive.org/details/cheiroslanguageo00hamo",
            pdf_url: "/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf",
          },
        ],
      }),
    });

    try {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ClassicalMonographShelf, { monographs: SAMPLES });
      app.mount(host);
      await nextTick();

      host.querySelector(".cm-mode-books").click();
      await Promise.resolve();
      await nextTick();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();

      expect(host.querySelectorAll(".cm-book-item").length).toBe(3);
      expect(host.innerHTML).not.toContain("javascript:");
      // Kiểm đủ 5 nút lọc trụ cột + chống dương tính giả ("thoải mái"/"máy"/"tránh" không khớp "má"/"trán",
      // nhãn "Galton · Cheiro" không kéo chương khác vào "Vân tay")
      const pillarBtns = [...host.querySelectorAll("button.cm-pillar-chip")];
      expect(pillarBtns).toHaveLength(5);
      const faceBtn = pillarBtns.find((b) => b.textContent.includes("Khuôn mặt"));
      expect(faceBtn.textContent).toContain("(2)");
      faceBtn.click();
      await nextTick();
      expect(faceBtn.getAttribute("aria-pressed")).toBe("true");
      expect(host.querySelectorAll(".cm-book-item").length).toBe(2);
      const fingerBtn = pillarBtns.find((b) => b.textContent.includes("Vân tay"));
      expect(fingerBtn.textContent).toContain("(0)");
      const voiceBtn = pillarBtns.find((b) => b.textContent.includes("Thanh âm"));
      expect(voiceBtn.textContent).toContain("(1)");
      voiceBtn.click();
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(1);
      expect(host.textContent).toContain("Thư giãn cổ và giọng ấm");
      const palmBtn = pillarBtns.find((b) => b.textContent.includes("Bàn tay"));
      palmBtn.click();
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(0);
      expect(host.textContent).toContain("Không có chương sách khớp bộ lọc hiện tại.");
      pillarBtns[0].click();
      await nextTick();

      const tayBtn = [...host.querySelectorAll(".cm-chip")].find((b) => b.textContent.includes("Phương Tây"));
      tayBtn.click();
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(2);
      expect(host.textContent).toContain("Duchenne (1862)");
      expect(host.querySelector(".cm-count")?.getAttribute("aria-live")).toBe("polite");
      expect(host.querySelector(".cm-count")?.textContent).toContain("2/3 chương sách");

      // Nút xóa từ khóa tìm chương sách (44px)
      const bookSearch = host.querySelector('input[aria-label="Tìm trong mục lục chương sách cổ"]');
      bookSearch.value = "khong-ton-tai";
      bookSearch.dispatchEvent(new Event("input"));
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(0);
      expect(host.querySelector(".cm-count")?.textContent).toContain("0/3 chương sách");
      host.querySelector('button[aria-label="Xóa từ khóa tìm chương sách"]').click();
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(2);

      // Quay lại thẻ chuyên khảo chọn lọc: kiểm nút xóa từ khóa + đếm aria-live
      host.querySelector(".cm-mode-btn").click();
      await nextTick();
      const coreSearch = host.querySelector('input[aria-label="Tìm trong chuyên khảo cổ tịch"]');
      coreSearch.value = "khong-khop";
      coreSearch.dispatchEvent(new Event("input"));
      await nextTick();
      expect(host.querySelector(".cm-count")?.getAttribute("aria-live")).toBe("polite");
      expect(host.querySelector(".cm-count")?.textContent).toContain("0/");
      host.querySelector('button[aria-label="Xóa từ khóa tìm chuyên khảo"]').click();
      await nextTick();
      expect(host.querySelector(".cm-count")?.textContent).toContain(`${SAMPLES.length}/${SAMPLES.length} chuyên khảo`);

      app.unmount();
      host.remove();
    } finally {
      globalThis.fetch = origFetch;
    }
  });

  it("chuyển sạch ký hiệu **đậm**, *nghiêng*, ***cả hai*** và lồng nhau sang HTML an toàn (không v-html, không lộ dấu *)", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ClassicalMonographShelf, {
      monographs: [
        {
          slug: "nhan-tuong-lavater-test",
          title_vi: "Lavater 1817 (thử định dạng)",
          title_zh: "",
          source_quote_zh: "",
          summary_vi:
            "Đoạn **chữ đậm** và *chữ nghiêng*, kèm ***vừa đậm vừa nghiêng*** và **lồng *Ngọc Quản* bên trong**. Giữ an toàn <img src=x onerror=1>.",
          primary_source_url: "https://archive.org/details/pocketlavater00lava",
        },
      ],
    });
    app.mount(host);
    await nextTick();

    const p = host.querySelector(".cm-summary");
    expect(p).not.toBeNull();
    expect(p.textContent).not.toContain("*");
    expect(p.querySelector("strong")?.textContent).toBe("chữ đậm");
    expect(p.querySelector("em")?.textContent).toBe("chữ nghiêng");
    expect(p.querySelector("strong em")?.textContent).toBe("vừa đậm vừa nghiêng");
    const nestedEm = [...p.querySelectorAll("strong em")].find((el) => el.textContent === "Ngọc Quản");
    expect(nestedEm).toBeTruthy();
    // Không render HTML sống (chống XSS)
    expect(p.querySelector("img")).toBeNull();
    expect(p.textContent).toContain("<img src=x onerror=1>");

    const src = fs.readFileSync(path.resolve(__dirname, "ClassicalMonographShelf.vue"), "utf-8");
    expect(src).toMatch(/\.cm-mode-btn\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.cm-chip\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.cm-search\s*\{[^}]*min-height:\s*44px;/);
    expect(src).toMatch(/\.cm-clear-btn\s*\{[^}]*min-width:\s*44px;/);
    expect(src).toMatch(/\.cm-action-btn\s*\{[^}]*min-height:\s*44px;/);

    const coreInput = host.querySelector("input.cm-search");
    coreInput.value = "bang giam";
    coreInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.textContent).toContain("Băng Giám");

    app.unmount();
    host.remove();
  });

  it("hiện nút Thử lại khi lỗi mạng và nút Đặt lại bộ lọc 1 chạm ở cả 2 thẻ khi rỗng", async () => {
    const origFetch = globalThis.fetch;
    let calls = 0;
    globalThis.fetch = async () => {
      calls += 1;
      if (calls === 1) return { ok: false, status: 503 };
      return {
        ok: true,
        json: async () => ({
          total_books: 1,
          dong_books: 1,
          tay_books: 0,
          total_chapters_all: 1,
          books: [{ book_id: "nhan-tuong-linh-khu-ngu-sac-pd", tradition: "dong", label_vi: "Linh Khu", chapter_count: 1 }],
          chapters: [
            {
              book_id: "nhan-tuong-linh-khu-ngu-sac-pd",
              tradition: "dong",
              book_label_vi: "Linh Khu",
              slug: "lk-01",
              title_vi: "Ngũ Quan",
              summary_vi: "Sắc diện theo mùa.",
            },
          ],
        }),
      };
    };

    try {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(ClassicalMonographShelf, { monographs: SAMPLES });
      app.mount(host);
      await nextTick();

      // Thẻ chuyên khảo chọn lọc: lọc rỗng rồi bấm Đặt lại bộ lọc
      const bgBtn = [...host.querySelectorAll("button.cm-chip")].find((b) => b.textContent.includes("Băng Giám"));
      bgBtn.click();
      const coreInput = host.querySelector('input[aria-label="Tìm trong chuyên khảo cổ tịch"]');
      coreInput.value = "khong-ton-tai";
      coreInput.dispatchEvent(new Event("input"));
      await nextTick();
      expect(host.querySelectorAll(".cm-item").length).toBe(0);
      host.querySelector(".cm-empty-box .cm-action-btn").click();
      await nextTick();
      expect(host.querySelectorAll(".cm-item").length).toBe(SAMPLES.length);

      // Thẻ mục lục sách cổ: lỗi lần đầu -> role="alert" + nút Thử lại -> tải thành công
      host.querySelector(".cm-mode-books").click();
      await Promise.resolve();
      await nextTick();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      expect(host.querySelector('[role="alert"]')?.textContent).toContain("Chưa tải được mục lục sách cổ");
      host.querySelector('[role="alert"] button.cm-action-btn').click();
      await Promise.resolve();
      await nextTick();
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
      expect(calls).toBe(2);
      expect(host.querySelectorAll(".cm-book-item").length).toBe(1);

      // Lọc rỗng nhiều tầng ở thẻ sách -> 1 chạm Đặt lại bộ lọc trả đủ chương
      const tayBtn = [...host.querySelectorAll(".cm-chip")].find((b) => b.textContent.includes("Phương Tây"));
      tayBtn.click();
      const bookInput = host.querySelector('input[aria-label="Tìm trong mục lục chương sách cổ"]');
      bookInput.value = "khong-co";
      bookInput.dispatchEvent(new Event("input"));
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(0);
      host.querySelector(".cm-empty-box .cm-action-btn").click();
      await nextTick();
      expect(host.querySelectorAll(".cm-book-item").length).toBe(1);

      app.unmount();
      host.remove();
    } finally {
      globalThis.fetch = origFetch;
    }
  });
});
