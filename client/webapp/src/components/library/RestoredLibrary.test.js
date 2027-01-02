import { afterEach, expect, it, vi } from "vitest";
import { createApp } from "vue";
import RestoredLibrary from "./RestoredLibrary.vue";

const BOOKS = [
  {
    book_id: "trich-thien-tuy-binh-chu-nham-thiet-tieu",
    title: "Trích Thiên Tủy Bình Chú — Nhậm Thiết Tiều",
    category: "Tứ Trụ — Bát Tự",
    subject_id: "bat_tu",
    subject_label: "Tứ Trụ — Bát Tự",
    maturity_rung: "NAC_2_SACH_CHUONG",
    maturity_label: "Nấc 2 · Đã tách chương sạch",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: true,
    total_pages: 202,
    chars: 120000,
    is_reference_stub: false,
  },
  {
    book_id: "tu-vi-ham-so",
    title: "Tử Vi Hàm Số",
    category: "Tử Vi Đẩu Số",
    subject_id: "tu_vi",
    subject_label: "Tử Vi Đẩu Số",
    maturity_rung: "NAC_1_CHU_THO",
    maturity_label: "Nấc 1 · Chữ thô",
    extractor: "ocr+gemma",
    source_quality_rank: 1,
    upgraded_from_doc_gg: false,
    total_pages: 180,
    chars: 95000,
    is_reference_stub: false,
  },
  {
    book_id: "balliett-philosophy-of-numbers",
    title: "Triết Lý Các Con Số — Balliett (nguyên tác tiếng Anh)",
    category: "Tham khảo ngoài môn",
    subject_id: "tham_khao_ngoai_mon",
    subject_label: "Tham khảo ngoài môn",
    maturity_rung: "NAC_2_SACH_CHUONG",
    maturity_label: "Nấc 2 · Đã tách chương sạch",
    extractor: "markitdown",
    source_quality_rank: 2,
    upgraded_from_doc_gg: false,
    total_pages: 2,
    chars: 4000,
    is_reference_stub: true,
  },
];

const BOOK_CONTENT = {
  status: "ok",
  book_id: "trich-thien-tuy-binh-chu-nham-thiet-tieu",
  title: "Trích Thiên Tủy Bình Chú — Nhậm Thiết Tiều",
  category: "Tứ Trụ — Bát Tự",
  subject_id: "bat_tu",
  subject_label: "Tứ Trụ — Bát Tự",
  maturity_rung: "NAC_2_SACH_CHUONG",
  maturity_label: "Nấc 2 · Đã tách chương sạch",
  extractor: "lop_chu",
  source_quality_rank: 3,
  upgraded_from_doc_gg: true,
  content_md: "# Chương 1\n\nNội dung Can chi thông luận.\n\n# Chương 2\n\nNội dung Thể dụng.",
  chars: 68,
  lexicon_4cot: [
    {
      id: "bat-loc",
      schoolTags: ["tu_binh", "bat_tu"],
      hanCo: {
        glyphTraditional: "不祿",
        glyphSimplified: "不禄",
        sourceQuote: "直至子运会水局不禄",
        sourceOrigin: "Trích Thiên Tủy",
      },
      hanThuong: {
        modernMandarin: "逝世",
        modernFalseFriendZh: "易误读为没有薪水",
      },
      viet: {
        hanViet: "Bất lộc",
        thuanVietNgan: "Qua đời / Mất thọ",
      },
      vietGiaiNghia: {
        domainMeaningVi: "Uyển ngữ chỉ việc hết tuổi thọ trong bình chú Tứ Trụ cổ.",
        falseFriendVi: "Không phải mất lương hay thất nghiệp.",
        modernMechanismBridgeVi: "Kết thúc chu kỳ vận hạn.",
      },
    },
  ],
  homonym_warnings: [
    {
      pairId: "homonym-01-the-dung",
      titleVi: "Thể Dụng (Bát Tự vs Mai Hoa)",
      boundaryRuleVi: "Trong Bát Tự là khí chất gốc và dụng thần điều phối.",
      forbiddenConfusionVi: "Không trộn với quẻ Thể và quẻ Dụng trong Mai Hoa.",
      currentSchool: { schoolTags: ["bat_tu"], domainMeaningVi: "Tương quan bản khí và dụng thần." },
      otherSchool: { schoolTags: ["mai_hoa"], domainMeaningVi: "Quẻ chủ và quẻ biến." },
    },
  ],
};

const flush = () => new Promise((r) => setTimeout(r));

async function mountLibrary() {
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url) => {
      if (String(url).includes("/list")) {
        return {
          ok: true,
          json: async () => ({
            status: "ok",
            total_books: BOOKS.length,
            total_pages: 384,
            total_chars: 219000,
            books: BOOKS,
            categories: {},
          }),
        };
      }
      if (String(url).includes("/content")) {
        return { ok: true, json: async () => BOOK_CONTENT };
      }
      return { ok: true, json: async () => ({ status: "ok", hits: [] }) };
    })
  );
  const el = document.createElement("div");
  createApp(RestoredLibrary).mount(el);
  await flush();
  await flush();
  return el;
}

afterEach(() => vi.unstubAllGlobals());

it("mặc định ẩn bản tham khảo ngoài môn EN và cho phép lọc kệ môn + nguồn sạch", async () => {
  const el = await mountLibrary();
  expect(el.textContent).toContain("Trích Thiên Tủy Bình Chú");
  expect(el.textContent).toContain("Tử Vi Hàm Số");
  expect(el.textContent).not.toContain("Triết Lý Các Con Số");
  expect(el.textContent).toContain("Bản văn số hóa");
  expect(el.textContent).toContain("Bản phục chế");

  // Lọc chỉ giữ lớp chữ sạch
  const cleanBtn = [...el.querySelectorAll(".filter-chip")].find((b) =>
    b.textContent.includes("Lớp chữ sạch")
  );
  cleanBtn.click();
  await flush();
  expect(el.textContent).toContain("Trích Thiên Tủy Bình Chú");
  expect(el.textContent).not.toContain("Tử Vi Hàm Số");

  // Trả về tất cả nguồn rồi bật tham khảo ngoài môn
  const allSrcBtn = [...el.querySelectorAll(".filter-chip")].find((b) =>
    b.textContent.includes("Tất cả nguồn")
  );
  allSrcBtn.click();
  await flush();
  const refBtn = [...el.querySelectorAll(".filter-chip")].find((b) =>
    b.textContent.includes("Tham khảo ngoài môn (1)")
  );
  expect(refBtn.getAttribute("aria-pressed")).toBe("false");
  refBtn.click();
  await flush();
  expect(refBtn.getAttribute("aria-pressed")).toBe("true");
  expect(el.textContent).toContain("Triết Lý Các Con Số");
  expect(el.querySelector(".rlib-head h2")).toBeTruthy();
  expect(el.querySelector(".rlib-cat h3")).toBeTruthy();
  expect(el.querySelector(".rlib-cat h4")).toBeNull();
});

it("mở sách hiển thị chia chương thật và ngăn kéo từ điển cổ thư 4 cột", async () => {
  const el = await mountLibrary();
  const firstBook = el.querySelector(".rlib-cat li");
  firstBook.click();
  await flush();
  await flush();

  // Có mục lục tách theo chương thật
  const tocOptions = [...el.querySelectorAll(".reader-toc-select option")].map((o) =>
    o.textContent.trim()
  );
  expect(tocOptions).toHaveLength(2);
  expect(tocOptions[0]).toContain("Chương 1");
  expect(tocOptions[1]).toContain("Chương 2");

  // Ngăn kéo từ điển 4 cột thu gọn mặc định và đủ 4 cột khi mở
  const drawer = el.querySelector("details.td4");
  expect(drawer).toBeTruthy();
  expect(drawer.hasAttribute("open")).toBe(false);
  expect(drawer.textContent).toContain("Từ điển cổ thư 4 cột trong sách này");
  expect(drawer.textContent).toContain("1 mục");
  expect(drawer.textContent).toContain("1 lưu ý đồng danh");

  drawer.setAttribute("open", "");
  const headers = [...drawer.querySelectorAll("thead th")].map((th) => th.textContent.trim());
  expect(headers).toEqual([
    "Chữ Hán cổ & câu trích gốc",
    "Hán hiện đại & bẫy dễ nhầm",
    "Âm Hán-Việt & nghĩa gọn",
    "Giải nghĩa chuyên môn & phân giới đa phái",
  ]);
  expect(drawer.textContent).toContain("Bất lộc");
  expect(drawer.textContent).toContain("不祿");
  expect(drawer.textContent).toContain("Thể Dụng (Bát Tự vs Mai Hoa)");
});

it("hiển thị kệ Nhân Tướng Học, bảng Markdown an toàn và nút tải PDF chỉ cho sách công cộng", async () => {
  const pdBook = {
    book_id: "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
    title: "Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp",
    category: "Nhân Tướng Học",
    subject_id: "nhan_tuong",
    subject_label: "Nhân Tướng Học",
    maturity_rung: "NAC_4_XUAT_BAN",
    maturity_label: "Nấc 4 · Bản dịch/chú chuẩn",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: false,
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 8,
    chars: 11000,
    is_reference_stub: false,
  };
  const pdContent = {
    ...pdBook,
    status: "ok",
    content_md:
      "# Chương 1\n\n> Nguyên văn cổ điển.\n\n| Cổ văn | Giải nghĩa |\n|---|---|\n| 神骨 | <script>alert(1)</script> |",
    lexicon_4cot: [],
    homonym_warnings: [],
  };

  global.fetch = vi.fn(async (url) => {
    const s = String(url);
    if (s.includes("/api/library/restored-books/list")) {
      return { ok: true, json: async () => ({ books: [...BOOKS, pdBook], total_books: 4, total_pages: 392, total_chars: 230000 }) };
    }
    if (s.includes("nhan-tuong-than-tuong-thiet-quan-dao-hua-phu/content")) {
      return { ok: true, json: async () => pdContent };
    }
    return { ok: true, json: async () => BOOK_CONTENT };
  });

  const el = document.createElement("div");
  document.body.appendChild(el);
  createApp(RestoredLibrary).mount(el);
  await flush();
  await flush();

  // Sách non-PD không có nút tải PDF
  const nonPdItem = [...el.querySelectorAll(".rlib-cat li")].find((li) => li.textContent.includes("Trích Thiên Tủy"));
  nonPdItem.click();
  await flush();
  await flush();
  expect(el.querySelector(".pd-pdf-link")).toBeNull();

  // Sách PD kệ Nhân Tướng Học có nhãn "Tư liệu công cộng", nút tải PDF và bảng được thoát HTML an toàn
  const pdItem = [...el.querySelectorAll(".rlib-cat li")].find((li) => li.textContent.includes("Thiết Quan Đao"));
  pdItem.click();
  await flush();
  await flush();
  expect(el.querySelector(".pd-badge")?.textContent?.trim()).toBe("Tư liệu công cộng");
  expect(el.querySelector(".pd-pdf-link")?.getAttribute("href")).toContain("/export-pdf");
  expect(el.querySelector(".md-table")).toBeTruthy();
  expect(el.querySelector(".reader-body blockquote")).toBeTruthy();
  expect(el.querySelector(".reader-body")?.innerHTML).not.toContain("<script>");
  expect(el.querySelector(".reader-body")?.textContent).toContain("<script>alert(1)</script>");
});

it("hỗ trợ lọc Tư liệu công cộng, hiển thị tên gốc/tác giả và nhãn tiếng Việt đủ mọi trường phái ở ngăn 4 cột", async () => {
  const multiSchoolBook = {
    book_id: "phong-thuy-hoang-de-trach-kinh-pd",
    title: "Hoàng Đế Trạch Kinh — Nhị Thập Tứ Lộ",
    title_orig: "黃帝宅經",
    author: "Tương truyền Hoàng Đế · Tứ Khố Toàn Thư",
    category: "Lịch Pháp & Phong Thủy",
    subject_id: "lich_phong_thuy",
    subject_label: "Lịch Pháp & Phong Thủy",
    maturity_rung: "NAC_4_XUAT_BAN",
    maturity_label: "Nấc 4 · Bản dịch/chú chuẩn",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: false,
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 10,
    chars: 32000,
    is_reference_stub: false,
  };
  const multiSchoolContent = {
    ...multiSchoolBook,
    status: "ok",
    content_md: "# Quyển Thượng\n\nLuận Nhị thập tứ lộ 二十四路 và Khí mạch.",
    lexicon_4cot: [
      {
        id: "pt-24-lo",
        schoolTags: ["phong_thuy", "trach_nhat"],
        hanCo: { glyphTraditional: "二十四路" },
        viet: { hanViet: "Nhị thập tứ lộ" },
        vietGiaiNghia: { domainMeaningVi: "24 phương vị quanh nhà ở." },
      },
      {
        id: "dy-dung-binh",
        schoolTags: ["dong_y_van_khi"],
        hanCo: { glyphTraditional: "容平" },
        viet: { hanViet: "Dung bình" },
        vietGiaiNghia: { domainMeaningVi: "Trạng thái Kim vận bình hòa." },
      },
    ],
    homonym_warnings: [],
  };

  global.fetch = vi.fn(async (url) => {
    const s = String(url);
    if (s.includes("/api/library/restored-books/list")) {
      return {
        ok: true,
        json: async () => ({
          books: [...BOOKS, multiSchoolBook],
          total_books: 4,
          total_pages: 394,
          total_chars: 251000,
        }),
      };
    }
    if (s.includes("phong-thuy-hoang-de-trach-kinh-pd/content")) {
      return { ok: true, json: async () => multiSchoolContent };
    }
    return { ok: true, json: async () => BOOK_CONTENT };
  });

  const el = document.createElement("div");
  document.body.appendChild(el);
  createApp(RestoredLibrary).mount(el);
  await flush();
  await flush();

  // Có nút lọc "Tư liệu công cộng (1)" và khi bấm chỉ còn đúng sách PD
  const pdBtn = [...el.querySelectorAll(".filter-chip")].find((b) =>
    b.textContent.includes("Tư liệu công cộng (1)")
  );
  expect(pdBtn).toBeTruthy();
  pdBtn.click();
  await flush();
  expect(el.textContent).toContain("Hoàng Đế Trạch Kinh");
  expect(el.textContent).toContain("黃帝宅經");
  expect(el.textContent).not.toContain("Trích Thiên Tủy Bình Chú");

  // Mở sách kiểm tra submeta và nhãn trường phái tiếng Việt (không rò snake_case)
  el.querySelector(".rlib-cat li").click();
  await flush();
  await flush();
  expect(el.querySelector(".reader-submeta")?.textContent).toContain("黃帝宅經");
  const drawerText = el.querySelector("details.td4")?.textContent || "";
  expect(drawerText).toContain("Phong Thủy");
  expect(drawerText).toContain("Trạch Nhật");
  expect(drawerText).toContain("Đông Y · Ngũ Vận Lục Khí");
  expect(drawerText).not.toContain("dong_y_van_khi");
  expect(drawerText).not.toContain("trach_nhat");
});

it("bộ đếm kệ chính không lệch giả do sách tham khảo bị ẩn và ẩn title_orig tiếng Việt không dấu [Ca 394]", async () => {
  const unaccentedViBook = {
    book_id: "lich-trung-tay-kinh-tinh-dong-di-khao-pd",
    title: "Trung Tây Kinh Tinh Đồng Dị Khảo (Tứ Khố Toàn Thư — 2Q & Phát Phàm 9 Tắc)",
    title_orig: "Trung Tay Kinh Tinh Dong Di Khao (Tu Kho Toan Thu ban)",
    author: "Mai Văn Mịch (Nhĩ Biểu / Nhĩ Tố, Tuyên Thành — 1689)",
    category: "Lịch Pháp & Phong Thủy",
    subject_id: "lich_phong_thuy",
    subject_label: "Lịch Pháp & Phong Thủy",
    maturity_rung: "NAC_4_XUAT_BAN",
    maturity_label: "Nấc 4 · Bản dịch/chú chuẩn",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: false,
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 42,
    chars: 50000,
    is_reference_stub: false,
  };
  const enRefBook = {
    ...BOOKS[2],
    title_orig: "The Philosophy of Numbers: Their Tone and Colors",
    author: "L. Dow Balliett",
  };
  const mixedList = [BOOKS[0], BOOKS[1], unaccentedViBook, enRefBook];

  global.fetch = vi.fn(async (url) => {
    const s = String(url);
    if (s.includes("/list")) {
      return {
        ok: true,
        json: async () => ({
          status: "ok",
          total_books: mixedList.length,
          total_pages: 426,
          total_chars: 269000,
          books: mixedList,
          categories: {},
        }),
      };
    }
    if (s.includes("lich-trung-tay-kinh-tinh-dong-di-khao-pd/content")) {
      return {
        ok: true,
        json: async () => ({
          ...unaccentedViBook,
          status: "ok",
          content_md: "# Quyển 1\n\nNội dung khảo cứu tinh tú.",
          lexicon_4cot: [],
          homonym_warnings: [],
        }),
      };
    }
    return { ok: true, json: async () => BOOK_CONTENT };
  });

  const el = document.createElement("div");
  document.body.appendChild(el);
  createApp(RestoredLibrary).mount(el);
  await flush();
  await flush();

  // Mặc định: 3 / 3 sách (ghi chú rõ ẩn 1 tham khảo ngoài môn), KHÔNG lệch 3 / 4
  const subtitle = el.querySelector(".subtitle")?.textContent || "";
  expect(subtitle).toContain("Hiển thị 3 / 3 sách (ẩn 1 tham khảo ngoài môn)");

  // Không lộ title_orig tiếng Việt không dấu nhưng vẫn giữ tác giả sạch
  expect(el.textContent).not.toContain("Trung Tay Kinh Tinh Dong Di Khao (Tu Kho Toan Thu ban)");
  expect(el.textContent).toContain("Mai Văn Mịch");

  // Mở sách kiểm tra reader-submeta cũng không lộ chuỗi không dấu
  const targetLi = [...el.querySelectorAll(".rlib-cat li")].find((li) =>
    li.textContent.includes("Trung Tây Kinh Tinh Đồng Dị Khảo")
  );
  expect(targetLi).toBeTruthy();
  targetLi.click();
  await flush();
  await flush();
  const readerSub = el.querySelector(".reader-submeta")?.textContent || "";
  expect(readerSub).toContain("Mai Văn Mịch");
  expect(readerSub).not.toContain("Tu Kho Toan Thu ban");

  // Khi bật "Tham khảo ngoài môn (1)": hiện đủ 4 / 4 sách và giữ nguyên tên gốc tiếng Anh thật
  const refBtn = [...el.querySelectorAll(".filter-chip")].find((b) =>
    b.textContent.includes("Tham khảo ngoài môn (1)")
  );
  refBtn.click();
  await flush();
  expect(el.querySelector(".subtitle")?.textContent || "").toContain("Hiển thị 4 / 4 sách");
  expect(el.querySelector(".subtitle")?.textContent || "").not.toContain("ẩn");
  expect(el.textContent).toContain("The Philosophy of Numbers: Their Tone and Colors");
  // Metadata gốc vẫn giữ nguyên trên object nguồn (không đột biến)
  expect(unaccentedViBook.title_orig).toBe("Trung Tay Kinh Tinh Dong Di Khao (Tu Kho Toan Thu ban)");

  el.remove();
});

it("bảo toàn nguyên vẹn 5 tên gốc/phụ đề Anh–Pháp và sách ngoại ngữ có chú thích ngắn trong ngoặc [Ca 394 V2]", async () => {
  const preservedCases = [
    {
      book_id: "nhan-tuong-montaigne-1877-pd",
      title: "Montaigne · Diện Mạo — Of Physiognomy (Cotton dịch, 1877 · Internet Archive)",
      title_orig: "Essays of Montaigne, Book III, Ch. XII: Of Physiognomy (1580 / 1877)",
    },
    {
      book_id: "nhan-tuong-rousseau-1892-pd",
      title: "Jean-Jacques Rousseau · Émile (©1892 / in lại 1918 · New York & London)",
      title_orig: "Émile, or Treatise on Education (©1892 / reprint 1918)",
    },
    {
      book_id: "nhan-tuong-lavater-pocket-1817-pd",
      title: "The Pocket Lavater — Đọc Phản Biện (Lavater, Herder & Porta, 1817 · Gutenberg #57030)",
      title_orig: "The Pocket Lavater; or, The Science of Physiognomy (1817)",
    },
    {
      book_id: "nhan-tuong-spectator-1894-pd",
      title: "The Spectator · Niềm Vui & Chân Thành (1894 · London)",
      title_orig: "The Spectator: Selected Essays (1894)",
    },
    {
      book_id: "nhan-tuong-coleridge-1907-pd",
      title: "S. T. Coleridge · Biographia Literaria (gốc 1817 / Oxford 1907)",
      title_orig: "Biographia Literaria, Vol. I (1817 / ed. 1907)",
    },
    {
      book_id: "de-materia-medica-latin-pd",
      title: "Dược liệu cổ — De Materia Medica",
      title_orig: "De Materia Medica (ban thao)",
    },
  ].map((item) => ({
    ...item,
    author: "Tác giả kiểm chứng",
    category: "Nhân Tướng Học",
    subject_id: "nhan_tuong",
    subject_label: "Nhân Tướng Học",
    maturity_rung: "NAC_4_XUAT_BAN",
    maturity_label: "Nấc 4 · Bản dịch/chú chuẩn",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: false,
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 10,
    chars: 5000,
    is_reference_stub: false,
  }));

  const unaccentedBook = {
    book_id: "lich-trung-tay-kinh-tinh-dong-di-khao-pd",
    title: "Trung Tây Kinh Tinh Đồng Dị Khảo (Tứ Khố Toàn Thư — 2Q & Phát Phàm 9 Tắc)",
    title_orig: "Trung Tay Kinh Tinh Dong Di Khao (Tu Kho Toan Thu ban)",
    author: "Mai Văn Mịch",
    category: "Lịch Pháp & Phong Thủy",
    subject_id: "lich_phong_thuy",
    subject_label: "Lịch Pháp & Phong Thủy",
    maturity_rung: "NAC_4_XUAT_BAN",
    maturity_label: "Nấc 4 · Bản dịch/chú chuẩn",
    extractor: "lop_chu",
    source_quality_rank: 3,
    upgraded_from_doc_gg: false,
    public_domain: true,
    source_license_spdx: "PUBLIC-DOMAIN",
    total_pages: 42,
    chars: 50000,
    is_reference_stub: false,
  };

  const list = [...preservedCases, unaccentedBook];
  global.fetch = vi.fn(async (url) => {
    if (String(url).includes("/list")) {
      return {
        ok: true,
        json: async () => ({
          status: "ok",
          total_books: list.length,
          total_pages: 102,
          total_chars: 80000,
          books: list,
          categories: {},
        }),
      };
    }
    return { ok: true, json: async () => BOOK_CONTENT };
  });

  const el = document.createElement("div");
  document.body.appendChild(el);
  createApp(RestoredLibrary).mount(el);
  await flush();
  await flush();

  const text = el.textContent || "";
  for (const item of preservedCases) {
    expect(text, item.book_id).toContain(item.title_orig);
  }
  expect(text).not.toContain("Trung Tay Kinh Tinh Dong Di Khao (Tu Kho Toan Thu ban)");
  expect(text).toContain("Mai Văn Mịch");

  el.remove();
});



