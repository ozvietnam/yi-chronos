import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

let app, host;

const MOCK_CAST = {
  schema_version: "1.0",
  input: {
    name_raw: "Nguyễn Văn An",
    name_normalized: "NGUYEN VAN AN",
    birth_date: "1990-05-15",
  },
  core: {
    life_path: { value: 3, karmic_debt: null },
    expression: { value: 7, parts: [{ part: "NGUYEN", raw: 31, reduced: 4, karmic_debt: null }] },
    soul_urge: { value: 9 },
    personality: { value: 7 },
    birthday: { value: 6 },
    maturity: { value: 1 },
    breakdown: [{ letter: "N", value: 5, is_vowel: false }],
  },
  reading: {
    paradigm_note: "Đọc cấu trúc đồng dạng, không bói cát hung.",
    core: {
      life_path: { archetype_vi: "Người sáng tạo", plain_vi: "Diễn đạt rõ ràng." },
      expression: { archetype_vi: "Người nghiên cứu", plain_vi: "Đi sâu vào gốc." },
      soul_urge: { archetype_vi: "Người sẻ chia", plain_vi: "Ưa điều trọn vẹn." },
      personality: { archetype_vi: "Người điềm tĩnh", plain_vi: "Chậm rãi quan sát." },
      birthday: { archetype_vi: "Người chăm lo", plain_vi: "Giữ nếp gia đình." },
      maturity: { archetype_vi: "Người mở đường", plain_vi: "Chủ động định hướng." },
    },
    plain_summary: {
      title_vi: "Tóm tắt dễ đọc",
      intro_vi: "Ba ý chính cần giữ.",
      bullets: ["Giữ nhịp viết mỗi sáng."],
      one_practice_vi: "Ghi 3 dòng cuối ngày.",
    },
    karmic_debts: [],
  },
  cycles: {
    age: 36,
    personal_year: { value: 4, target_year: 2026 },
    personal_month: { value: 9 },
    personal_day: { value: 5 },
    essence: { value: 6 },
    duality: { essence: 6, personal_year: 4 },
    transits: {
      physical: { letter: "N" },
      mental: { letter: "A" },
      spiritual: { letter: "V" },
    },
    age_digit: { value: 9 },
    pinnacles: [{ index: 1, value: 2, age_range: "0–33" }],
    challenges: [{ index: 1, value: 1, main: false }],
    period_cycles: [{ index: 1, name_vi: "Chu kỳ đầu", value: 5, age_range: "0–33" }],
    personal_year_calendar: [{ year: 2026, personal_year: 4 }],
    personal_calendar: [{ label: "2026-01", personal_month: 5, personal_year: 4 }],
    personal_day_window: [{ offset: 1, date: "2026-01-01", personal_year: 4, personal_month: 5, personal_day: 6 }],
    transit_timeline: [{ age: 36, physical: { letter: "N" }, mental: { letter: "A" }, spiritual: { letter: "V" }, essence: 6 }],
  },
  extended: {
    attitude: { value: 2 },
    balance: { value: 4 },
    rational_thought: { value: 1 },
    subconscious_self: { value: 7 },
    hidden_passion: { values: [5] },
    karmic_lessons: { values: [8] },
    cornerstone: { letter: "N", value: 5 },
    capstone: { letter: "N", value: 5 },
    first_vowel: { letter: "U", value: 3 },
    bridges: {
      life_path_expression: { value: 4 },
      soul_personality: { value: 2 },
      life_path_birthday: { value: 3 },
    },
    planes_of_expression: { planes: { physical: { name_vi: "Thể chất", value: 4 } } },
    minor: { expression: { value: 1 }, soul_urge: { value: 1 }, personality: { value: 9 } },
    inclusion_table: {
      name_vi: "Bảng bao hàm",
      provenance: "Decoz",
      frequency: { 1: 1, 5: 2 },
      average: 1,
      above_average: [5],
      below_average: [2],
      note: "Cân bằng.",
    },
  },
  balliett: {
    provenance: { note: "Tài liệu tham khảo 1911." },
    life_song: {
      birth_digit: 6,
      keynote: "La",
      colors: ["gold"],
      colors_vi: ["vàng ấm"],
      spiritual_birthday: { days_in_month: [6, 15, 24], yi_reframe: "Ngày tự soi lại nhịp sống." },
      practice_vi: "Hít thở chậm 5 phút.",
    },
  },
  deep_reading: {
    disclaimer: "Tham khảo tự soi, không thay thế quyết định thực tế.",
    synthesis: { read: "Đọc tổng hợp.", gap: "Chỗ lệch.", improve: "Việc nhỏ.", steps: ["Bước 1."] },
    cycles: {
      personal_year: { read: "Năm xây nền.", improve: ["Gọn việc lớn."] },
      duality: { read: "Song hành 6×4." },
    },
    layers: {
      balliett_tone: { read: "Đọc âm sắc.", gap: "Lệch nhịp.", improve: "Nghỉ ngắn." },
    },
    core: {
      life_path: { name_vi: "Đường Đời", value: 3, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
      expression: { name_vi: "Sứ Mệnh", value: 7, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
      soul_urge: { name_vi: "Linh Hồn", value: 9, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
      personality: { name_vi: "Nhân Cách", value: 7, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
      birthday: { name_vi: "Ngày Sinh", value: 6, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
      maturity: { name_vi: "Trưởng Thành", value: 1, read: "Đọc.", gap: "Lệch.", improve: "Việc nhỏ." },
    },
  },
  method_audit: {
    note: "Soi công thức.",
    decoz_method_a: { value: 3, karmic_debt: null },
    shortcut_digit_string: { value: 3 },
    shortcut_unit_sum: { value: 3 },
    diverged: false,
    karmic_hidden_by_shortcut: false,
    expression: {
      note: "Cộng từng từ.",
      decoz_per_part: { value: 7, parts: [] },
      flat_full_name_shortcut: { value: 7 },
    },
  },
};

const tra = (d, ok = true, status = 200) =>
  Promise.resolve({
    ok,
    status,
    text: () => Promise.resolve(JSON.stringify(d)),
    json: () => Promise.resolve(d),
  });

beforeEach(() => {
  vi.resetModules();
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).includes("/api/than-so/glossary")) return tra({ numbers: {} });
    if (String(url).includes("/api/than-so/cast")) return tra(MOCK_CAST);
    if (String(url).includes("/api/than-so/compatibility")) {
      return tra({
        overall: { percent: 78, label_vi: "Bổ trợ", read: "Đồng nhịp.", gap: "Khác tốc độ.", improve: "Chốt lịch tuần." },
        paradigm_note: "Đọc cấu trúc đôi.",
        disclaimer: "Không phán hợp/khắc.",
        aspects: [{ key: "lp", name_vi: "Đường Đời", a: 3, b: 6, label_vi: "Hỗ trợ", read: "Bù trừ.", gap: "Lệch nhỏ.", improve: "Lắng nghe." }],
      });
    }
    return tra({});
  }));
});

afterEach(() => {
  if (app) app.unmount();
  if (host) host.remove();
  vi.unstubAllGlobals();
});

const cho = async () => {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

async function dung() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: ThanSoPanel } = await import("./ThanSoPanel.vue");
  app = createApp(ThanSoPanel);
  app.mount(host);
  await cho();
}

describe("ThanSoPanel — P0 UI, Việt hóa & token --read-*", () => {
  it("đặt ActivePersonBar ngoài lưới .ts-form 4 cột và khôi phục ô nhập ngày sinh", async () => {
    await dung();
    const form = host.querySelector(".ts-form");
    const apb = host.querySelector(".apb");
    expect(form).not.toBeNull();
    expect(apb).not.toBeNull();
    expect(form.contains(apb)).toBe(false);

    const dateInput = form.querySelector('input[type="date"]');
    expect(dateInput).not.toBeNull();
  });

  it("đặt thẻ Chu kỳ năm mới ngay sau thẻ Đường đời và Việt hóa sạch nhãn tiếng Anh", async () => {
    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();

    const resultChildren = Array.from(host.querySelector(".ts-result").children);
    const heroIdx = resultChildren.findIndex((el) => el.classList.contains("ts-hero"));
    const cyclesIdx = resultChildren.findIndex((el) => el.classList.contains("ts-cycles-band"));
    expect(heroIdx).toBe(0);
    expect(cyclesIdx).toBe(1);

    const text = host.textContent;
    for (const forbidden of [
      "Essence · tuổi",
      "Duality",
      "Transit P ",
      "Lịch Personal Month",
      "PY/PM/PD",
      "Transit / Essence",
      "Số mở rộng · Inclusion · Balliett",
      "Cornerstone",
      "Capstone",
      "First Vowel",
      "Age Digit",
      "Birth digit",
      "Spiritual Birthday",
      "Paradigm · disclaimer",
      "Method A",
      "READ→GAP→IMPROVE",
      "Iron Rule",
      "dual lens",
      "present BOTH",
      "Kiểm chứng công thức Life Path",
      "Expression 3 ()",
      "ADR-",
      "()",
    ]) {
      expect(text).not.toContain(forbidden);
    }

    const rgiLabels = Array.from(host.querySelectorAll(".ts-rgi-k")).map((el) => el.textContent.trim());
    expect(rgiLabels.length).toBeGreaterThan(0);
    for (const lbl of rgiLabels) {
      expect(["Đọc", "Chỗ lệch", "Việc nhỏ", "Luyện", "Tránh"]).toContain(lbl);
    }
    expect(text).toContain("Chu kỳ năm mới & hiện tại");
    expect(text).toContain("Lịch Tháng Cá Nhân");
    expect(text).toContain("Bảng bao hàm");

    // Khóa cứng cả phần tương hợp chưa mở cũng không còn Read/Gap/Improve
    const fs = await import("node:fs");
    const path = await import("node:path");
    const tsSrc = fs.readFileSync(path.resolve(process.cwd(), "src/components/ThanSoPanel.vue"), "utf8");
    expect(tsSrc).not.toMatch(/class="ts-rgi-k[^"]*">(?:Read|Gap|Improve)</);
    expect(tsSrc).not.toMatch(/Minor|Cornerstone|Capstone|First Vowel|Age Digit|Spiritual Birthday|Birth digit|PY\/PM\/PD|Shortcut|Flat/);
  });

  it("chỉ dùng token --read-* ở style scoped, sạch biến cũ và sạch màu tím AI", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const readComp = (f) => fs.readFileSync(path.resolve(process.cwd(), "src/components", f), "utf8");

    const tsSrc = readComp("ThanSoPanel.vue");
    expect(tsSrc).not.toMatch(/var\(--(?:accent-gold|accent-gold-soft|accent-teal|accent-red|border-soft|border-medium|border-accent|bg-input|text-primary|text-secondary|text-muted|text-faint)\b/);
    expect(tsSrc).not.toContain("rgba(255, 255, 255, 0.035)");
    expect(tsSrc).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc/i);

    const gdSrc = readComp("GieoDuyenPanel.vue");
    expect(gdSrc).not.toMatch(/gd-purple|#6a4a9c|#f5f0fa|#d8cce8|#c3a6ec|#4d4068|106,74,156/i);

    const siSrc = readComp("SchoolIcon.vue");
    expect(siSrc).not.toMatch(/violet|indigo|purple/i);
  });

  it("khi mở từ liên kết ?birth= thì không đổ nhãn Hồ sơ từ liên kết vào ô Họ tên khai sinh và hiện hướng dẫn rõ", async () => {
    const { ref } = await import("vue");
    const { URL_DRIVEN_PERSON_NAME } = await import("../composables/useBirthShare.js");
    vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
      const actual = await importOriginal();
      return {
        ...actual,
        activePerson: ref({
          person_key: "url_1",
          name: URL_DRIVEN_PERSON_NAME,
          birth_datetime_local: "1988-06-05T23:30:00",
        }),
        persons: ref([]),
      };
    });
    try {
      await dung();
      const nameInput = host.querySelector('.ts-form input[type="text"]');
      const dateInput = host.querySelector('.ts-form input[type="date"]');
      expect(nameInput.value).toBe("");
      expect(dateInput.value).toBe("1988-06-05");
      expect(host.textContent).toContain("Hồ sơ từ liên kết");
      expect(host.textContent).not.toContain("Khách (từ URL)");
      expect(host.textContent).toContain("Họ tên khai sinh");
    } finally {
      vi.doUnmock("../stores/userDataStore.js");
    }
  });

  it.each(["Khách (từ URL)", "👤 Khách (từ URL)"])(
    "nhận diện nhãn cũ %s như hồ sơ tạm từ liên kết (không đổ vào ô Họ tên khai sinh)",
    async (legacyName) => {
      const { ref } = await import("vue");
      vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
        const actual = await importOriginal();
        return {
          ...actual,
          activePerson: ref({
            person_key: "url_legacy",
            name: legacyName,
            birth_datetime_local: "1988-06-05T23:30:00",
          }),
          persons: ref([]),
        };
      });
      try {
        await dung();
        const nameInput = host.querySelector('.ts-form input[type="text"]');
        const dateInput = host.querySelector('.ts-form input[type="date"]');
        expect(nameInput.value).toBe("");
        expect(dateInput.value).toBe("1988-06-05");
        expect(host.querySelector(".ts-url-hint")?.textContent).toContain("Hồ sơ từ liên kết");
      } finally {
        vi.doUnmock("../stores/userDataStore.js");
      }
    },
  );

  it("hiện liên kết tải PDF Balliett và Tổng tập Thần Số Học v1.0, không gắn sách khóa bản quyền", async () => {
    await dung();
    const links = [...host.querySelectorAll(".ts-pdf-quicklinks a")].map((a) => ({
      href: a.getAttribute("href"),
      target: a.getAttribute("target"),
      rel: a.getAttribute("rel"),
    }));
    expect(links).toEqual([
      {
        href: "/api/library/restored-books/balliett-philosophy-of-numbers/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
      {
        href: "/api/library/restored-books/than-so-thuc-chung-tong-hop/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
    ]);
    expect(host.innerHTML).not.toContain("cheiro-book-of-numbers/export-pdf");
    expect(host.innerHTML).not.toContain("campbell-your-days-are-numbered/export-pdf");
  });

  it("hiển thị ghi chú tỷ lệ nền trực tiếp trên DOM khi bấm So tương hợp", async () => {
    const compatPayload = {
      paradigm_note: "Đọc đồng dạng, không đoán định.",
      disclaimer: "Tham khảo tự soi.",
      overall: {
        percent: 71,
        label_vi: "Cần quan sát",
        read: "Tổng hợp 71/100.",
        gap: "Chỗ lệch thử.",
        improve: "Việc nhỏ thử.",
        base_rate_note: "Góc nhìn tham chiếu: trung bình 71,2/100 trên toàn bộ phân bố lý thuyết.",
      },
      aspects: [
        { key: "life_path", name_vi: "Số Đường Đời", a: 3, b: 6, label_vi: "Thuận khí", read: "Đọc.", gap: "Lệch.", improve: "Làm." },
      ],
    };
    const origFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      if (String(url).includes("/api/than-so/compatibility")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => compatPayload,
          text: async () => JSON.stringify(compatPayload),
        };
      }
      return origFetch(url, opts);
    }));
    await dung();
    const setVal = (sel, val) => {
      const el = host.querySelector(sel);
      el.value = val;
      el.dispatchEvent(new Event("input"));
    };
    setVal('.ts-form input[type="text"]', "Nguyễn Văn An");
    setVal('.ts-form input[type="date"]', "1990-05-15");
    setVal('.ts-form-compat input[type="text"]', "Trần Thị Bình");
    setVal('.ts-form-compat input[type="date"]', "1992-04-15");
    await nextTick();
    host.querySelector(".ts-form-compat").dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
    for (let i = 0; i < 8; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
    expect(host.querySelector(".ts-base-rate")?.textContent).toContain("71,2/100");
  });

  it("hiện gợi ý giữ số chủ 11/2 và 22/4 khi tổng gốc năm cá nhân là 29 hoặc 22, ẩn khi không có số chủ", async () => {
    const runCase = async (raw, value, targetYear = 2027) => {
      if (app) { app.unmount(); app = null; }
      if (host) { host.remove(); host = null; }
      vi.resetModules();
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/api/than-so/glossary")) return tra({ numbers: {} });
        if (String(url).includes("/api/than-so/cast")) {
          return tra({
            ...MOCK_CAST,
            cycles: {
              ...MOCK_CAST.cycles,
              personal_year: { value, raw, target_year: targetYear },
            },
          });
        }
        return tra({});
      }));
      await dung();
      const nameInput = host.querySelector('.ts-form input[type="text"]');
      const dateInput = host.querySelector('.ts-form input[type="date"]');
      nameInput.value = "Nguyễn Văn An";
      nameInput.dispatchEvent(new Event("input"));
      dateInput.value = "1990-05-15";
      dateInput.dispatchEvent(new Event("input"));
      await nextTick();
      host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
      await cho();
    };

    await runCase(29, 2, 2027);
    expect(host.querySelector('[data-test="py-master-hint-hero"]')?.textContent).toContain("Giữ số chủ: 11/2");
    expect(host.querySelector('[data-test="py-master-hint-pill"]')?.textContent).toContain("Giữ số chủ: 11/2");
    expect(host.querySelector('[data-test="py-master-hint-note"]')?.textContent).toContain("gốc 29");

    await runCase(22, 4, 2027);
    expect(host.querySelector('[data-test="py-master-hint-hero"]')?.textContent).toContain("Giữ số chủ: 22/4");
    expect(host.querySelector('[data-test="py-master-hint-note"]')?.textContent).toContain("tổng gốc 22");

    await runCase(13, 4, 2027);
    expect(host.querySelector('[data-test="py-master-hint-hero"]')).toBeNull();
    expect(host.querySelector('[data-test="py-master-hint-pill"]')).toBeNull();
    expect(host.querySelector('[data-test="py-master-hint-note"]')).toBeNull();
    expect(host.querySelector('[data-test="challenge-base-rate"]')?.textContent).toContain("25,95%");
    expect(host.querySelector('[data-test="method-audit-base-rate"]')?.textContent).toContain("20,90%");
    expect(host.querySelector('[data-test="method-audit-base-rate"]')?.textContent).toContain("0/55.152");
  });

  it("hiện tỷ lệ nền 25,20% ở khung Bài học kèm khi người dùng có bài học kèm", async () => {
    if (app) { app.unmount(); app = null; }
    if (host) { host.remove(); host = null; }
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/than-so/glossary")) return tra({ numbers: {} });
      if (String(url).includes("/api/than-so/cast")) {
        return tra({
          ...MOCK_CAST,
          reading: {
            ...MOCK_CAST.reading,
            karmic_debts: [{ number: 14, reduces_to: 5, source: "Đường Đời", where_vi: "tổng gốc 14", theme_vi: "Điều độ", plain_vi: "Giữ nhịp." }],
          },
        });
      }
      return tra({});
    }));
    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    expect(host.querySelector('[data-test="karmic-base-rate"]')?.textContent).toContain("25,20%");
  });

  it("hiện thông báo tiếng Việt thân thiện khi /api/than-so/cast trả HTTP 429 (không lộ raw JSON)", async () => {
    if (app) { app.unmount(); app = null; }
    if (host) { host.remove(); host = null; }
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/than-so/glossary")) return tra({ numbers: {} });
      if (String(url).includes("/api/than-so/cast")) {
        return {
          ok: false,
          status: 429,
          headers: new Headers({ "content-type": "application/json" }),
          text: async () => JSON.stringify({ ok: false, error: "rate_limited", retry_after_seconds: 12 }),
          json: async () => ({ ok: false, error: "rate_limited", retry_after_seconds: 12 }),
        };
      }
      return tra({});
    }));
    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    expect(host.textContent).toContain("Bạn vừa thử khá nhiều lần. Xin chờ một lát rồi thử lại.");
    expect(host.textContent).not.toContain("rate_limited");
    expect(host.textContent).not.toContain("retry_after_seconds");
  });

  it("ẩn raw JSON khi tải PDF (/api/than-so/report-pdf) gặp HTTP 429", async () => {
    if (app) { app.unmount(); app = null; }
    if (host) { host.remove(); host = null; }
    vi.resetModules();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/than-so/glossary")) return tra({ numbers: {} });
      if (String(url).includes("/api/than-so/cast")) return tra(MOCK_CAST);
      if (String(url).includes("/api/than-so/report-pdf")) {
        return {
          ok: false,
          status: 429,
          text: async () => JSON.stringify({ ok: false, error: "rate_limited", retry_after_seconds: 12 }),
        };
      }
      return tra({});
    }));
    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    const pdfBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("PDF"));
    pdfBtn.click();
    await cho();
    expect(host.textContent).toContain("Bạn vừa thử khá nhiều lần. Xin chờ một lát rồi thử lại.");
    expect(host.textContent).not.toContain("rate_limited");
  });

  it("hiển thị ghi chú tỷ lệ nền 200 năm (1900–2099) cho số chủ 11/22/33", async () => {
    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    const lpNote = host.querySelector('[data-test="lp-200y-base-rate"]')?.textContent || "";
    expect(lpNote).toContain("73.049 ngày");
    expect(lpNote).toContain("10,02%");
    expect(lpNote).toContain("11,30%");
    expect(lpNote).toContain("0 ngày số 33");
  });

  it("sao chép chỉ số Thần Số không kèm họ tên hay ngày sinh cá nhân và xóa trạng thái khi lập lại", async () => {
    const origClip = navigator.clipboard;
    const copied = [];
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      await dung();
      const nameInput = host.querySelector('.ts-form input[type="text"]');
      const dateInput = host.querySelector('.ts-form input[type="date"]');
      nameInput.value = "Nguyễn Văn An";
      nameInput.dispatchEvent(new Event("input"));
      dateInput.value = "1990-05-15";
      dateInput.dispatchEvent(new Event("input"));
      await nextTick();
      host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
      await cho();

      const copyBtn = host.querySelector('[data-test="ts-copy-btn"]');
      expect(copyBtn).not.toBeNull();
      copyBtn.click();
      await cho();

      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Số Đường Đời: 3");
      expect(copied[0]).toContain("Số Sứ Mệnh: 7");
      expect(copied[0]).toContain("Số Linh Hồn: 9");
      expect(copied[0]).toContain("Năm cá nhân 2026: 4");
      expect(copied[0]).toContain("kinhdich.online");
      expect(copied[0]).not.toMatch(/Nguyễn Văn An|NGUYEN VAN AN|1990-05-15|1990|person_key/i);

      const status = host.querySelector('[data-test="ts-copy-status"]');
      expect(status?.getAttribute("role")).toBe("status");
      expect(status?.getAttribute("aria-live")).toBe("polite");

      host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
      await cho();
      expect(host.querySelector('[data-test="ts-copy-status"]')).toBeNull();
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    }
  });

  it("báo lỗi thân thiện khi trình duyệt từ chối clipboard lúc sao chép chỉ số", async () => {
    const origClip = navigator.clipboard;
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
      });
      await dung();
      const nameInput = host.querySelector('.ts-form input[type="text"]');
      const dateInput = host.querySelector('.ts-form input[type="date"]');
      nameInput.value = "Nguyễn Văn An";
      nameInput.dispatchEvent(new Event("input"));
      dateInput.value = "1990-05-15";
      dateInput.dispatchEvent(new Event("input"));
      await nextTick();
      host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
      await cho();

      host.querySelector('[data-test="ts-copy-btn"]').click();
      await cho();
      expect(host.querySelector('[data-test="ts-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    }
  });

  it("hiển thị Cặp Hình Tượng Kép (decisions/0054) cho đủ 12 Số Đường Đời và cấm ngôn từ đoán vận", async () => {
    const { THAN_SO_HINH_TUONG, layHinhTuongThanSo } = await import("../lib/thanSoHinhTuong.js");
    const keys = Object.keys(THAN_SO_HINH_TUONG).map(Number);
    expect(keys.sort((a, b) => a - b)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]);
    for (const num of keys) {
      const item = layHinhTuongThanSo(num);
      expect(item?.nhan.length).toBeGreaterThan(2);
      expect(item?.thien_nhien.length).toBeGreaterThan(10);
      expect(item?.doi_song_2027.length).toBeGreaterThan(10);
      expect(item?.cam_lai.length).toBeGreaterThan(10);
      const text = `${item.nhan} ${item.thien_nhien} ${item.doi_song_2027} ${item.cam_lai}`.toLowerCase();
      expect(text).not.toMatch(/chắc chắn sẽ|đại gia|giàu sang|nghiệp chướng|chết chóc|tai họa|đoán vận/);
    }
    expect(layHinhTuongThanSo(99)).toBeNull();
    expect(layHinhTuongThanSo(NaN)).toBeNull();

    await dung();
    const nameInput = host.querySelector('.ts-form input[type="text"]');
    const dateInput = host.querySelector('.ts-form input[type="date"]');
    nameInput.value = "Nguyễn Văn An";
    nameInput.dispatchEvent(new Event("input"));
    dateInput.value = "1990-05-15";
    dateInput.dispatchEvent(new Event("input"));
    await nextTick();
    host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();

    const card = host.querySelector('[data-test="than-so-dual-imagery"]');
    expect(card).toBeTruthy();
    expect(host.querySelector(".ts-hero .ts-hero-body")?.contains(card)).toBe(true);
    expect(card.textContent).toContain("Người truyền cảm hứng");
    expect(card.textContent).toContain("Thiên nhiên:");
    expect(card.textContent).toContain("Đời sống 2027:");
    expect(card.textContent).toContain("Cách giữ nhịp:");
    expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  });

  it("Balliett Life Song ưu tiên colors_vi và fallback đúng sang colors khi colors_vi rỗng []", async () => {
    const submitAndReadBalliett = async (castPayload) => {
      vi.stubGlobal("fetch", vi.fn((url) => {
        if (String(url).includes("/api/than-so/cast")) return tra(castPayload);
        return tra({ numbers: {} });
      }));
      await dung();
      const nameInput = host.querySelector('.ts-form input[type="text"]');
      const dateInput = host.querySelector('.ts-form input[type="date"]');
      nameInput.value = "Nguyễn Văn An";
      nameInput.dispatchEvent(new Event("input"));
      dateInput.value = "1990-05-15";
      dateInput.dispatchEvent(new Event("input"));
      await nextTick();
      host.querySelector(".ts-form").dispatchEvent(new Event("submit", { cancelable: true }));
      await cho();
      const balliettFold = Array.from(host.querySelectorAll("details.ts-fold")).find((d) =>
        d.textContent.includes("Âm sắc Balliett")
      );
      if (balliettFold) {
        balliettFold.open = true;
        await cho();
      }
      return host.querySelector(".ts-balliett")?.textContent || "";
    };

    const withVi = await submitAndReadBalliett(MOCK_CAST);
    expect(withVi).toContain("vàng ấm");
    expect(withVi).not.toContain("gold");

    app.unmount();
    host.remove();
    const emptyViCast = {
      ...MOCK_CAST,
      balliett: {
        ...MOCK_CAST.balliett,
        life_song: { ...MOCK_CAST.balliett.life_song, colors_vi: [], colors: ["gold"] },
      },
    };
    const fallbackText = await submitAndReadBalliett(emptyViCast);
    expect(fallbackText).toContain("gold");
  });

  it(".ts-hero-glow nằm gọn trong khung .ts-hero (không tràn inset âm trên 360px/390px)", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const vueSrc = fs.readFileSync(path.resolve(process.cwd(), "src/components/ThanSoPanel.vue"), "utf8");
    const m = vueSrc.match(/\.ts-hero-glow\s*\{([^}]*)\}/);
    expect(m).not.toBeNull();
    const block = m[1];
    expect(block).toContain("inset: 0;");
    expect(block).toContain("radial-gradient(circle at 100% 0%, var(--read-note-bg), transparent 65%)");
    expect(block).toContain("pointer-events: none;");
    expect(block).not.toMatch(/inset:\s*-/);
    expect(block).not.toContain("height: 140%");
  });

  it("giữ sàn cỡ chữ tối thiểu 12px / 0.75rem trong toàn bộ style scoped (kể cả .ts-cal-py)", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const vueSrc = fs.readFileSync(path.resolve(process.cwd(), "src/components/ThanSoPanel.vue"), "utf8");
    const styleMatch = vueSrc.match(/<style scoped>([\s\S]*?)<\/style>/);
    expect(styleMatch).not.toBeNull();
    const css = styleMatch[1];

    const tooSmall = [];
    for (const m of css.matchAll(/font-size:\s*([0-9]*\.?[0-9]+)(px|rem)\b/g)) {
      const val = Number(m[1]);
      const unit = m[2];
      const px = unit === "rem" ? val * 16 : val;
      if (px < 12) tooSmall.push(m[0]);
    }
    expect(tooSmall).toEqual([]);
    expect(css).toMatch(/\.ts-cal-py\s*\{[^}]*font-size:\s*0\.75rem;/);
  });
});
