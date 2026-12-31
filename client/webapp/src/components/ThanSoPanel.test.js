import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

const mockCastThanSo = vi.fn();
const mockThanSoGlossary = vi.fn();

vi.mock("../lib/api.js", () => ({
  castThanSo: (...args) => mockCastThanSo(...args),
  thanSoReportPdf: vi.fn(),
  thanSoGlossary: (...args) => mockThanSoGlossary(...args),
  thanSoCompatibility: vi.fn(),
  thanSoCompatibilityPdf: vi.fn(),
}));

const SAMPLE_RESULT = {
  input: { name_raw: "Nguyễn Văn Mẫu", birth_date: "1992-08-15" },
  core: {
    life_path: { value: 8, karmic_debt: null },
    expression: { value: 6 },
    soul_urge: { value: 3 },
    personality: { value: 3 },
    birthday: { value: 6 },
    maturity: { value: 5 },
  },
  reading: {
    core: {
      life_path: { archetype_vi: "Kiến tạo & kỷ luật", plain_vi: "Tổ chức dài hạn." },
    },
    karmic_debts: [],
  },
  cycles: {
    personal_year: { target_year: 2027, value: 4, raw: 22 },
    personal_month: { value: 6 },
  },
};

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("ThanSoPanel", () => {
  let app, host, prevPersons, prevActive, origClip;

  beforeEach(async () => {
    vi.clearAllMocks();
    mockCastThanSo.mockResolvedValue(SAMPLE_RESULT);
    mockThanSoGlossary.mockResolvedValue({ numbers: {} });
    origClip = navigator.clipboard;
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    prevPersons = persons.value;
    prevActive = activePersonId.value;
    persons.value = [{
      id: "ts-test-profile",
      name: "Nguyễn Văn Mẫu",
      birth_datetime_local: "1992-08-15T08:00",
      gender: "nam",
    }];
    activePersonId.value = "ts-test-profile";
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({}),
    })));
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(async () => {
    app?.unmount();
    host?.remove();
    const { persons, activePersonId } = await import("../stores/profileStore.js");
    persons.value = prevPersons;
    activePersonId.value = prevActive;
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    vi.unstubAllGlobals();
  });

  it("tự đồng bộ hồ sơ đang xem, hiển thị gợi ý số chủ 22/4 và liên kết PDF phạm vi công cộng an toàn", async () => {
    const { default: ThanSoPanel } = await import("./ThanSoPanel.vue");
    app = createApp(ThanSoPanel);
    app.mount(host);
    await flush();

    expect(mockCastThanSo).toHaveBeenCalledTimes(1);
    expect(mockCastThanSo).toHaveBeenCalledWith(expect.objectContaining({
      name: "Nguyễn Văn Mẫu",
      birthDate: "1992-08-15",
    }));
    expect(host.querySelector('[data-test="py-master-hint-hero"]')?.textContent).toContain("Giữ số chủ: 22/4");
    expect(host.querySelector('[data-test="lp-200y-base-rate"]')?.textContent).toContain("10,02%");

    const pdfLinks = [...host.querySelectorAll('a[href*="/export-pdf"]')];
    expect(pdfLinks.length).toBeGreaterThanOrEqual(2);
    for (const a of pdfLinks) {
      expect(a.getAttribute("target")).toBe("_blank");
      expect(a.getAttribute("rel")).toBe("noopener noreferrer");
    }
  });

  it("sao chép chỉ số Thần Số không kèm họ tên, ngày sinh hay mã hồ sơ và xóa trạng thái khi lập lại", async () => {
    const copied = [];
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });

    const { default: ThanSoPanel } = await import("./ThanSoPanel.vue");
    app = createApp(ThanSoPanel);
    app.mount(host);
    await flush();

    const copyBtn = host.querySelector('[data-test="ts-copy-btn"]');
    expect(copyBtn).not.toBeNull();
    copyBtn.click();
    await flush();

    expect(copied.length).toBe(1);
    expect(copied[0]).toContain("Số Đường Đời: 8");
    expect(copied[0]).toContain("Số Sứ Mệnh: 6");
    expect(copied[0]).toContain("Năm cá nhân 2027: 4");
    expect(copied[0]).toContain("Giữ số chủ: 22/4");
    expect(copied[0]).toContain("kinhdich.online");
    expect(copied[0]).not.toMatch(/Nguyễn Văn Mẫu|1992-08-15|1992|ts-test-profile|person_key/i);

    const status = host.querySelector('[data-test="ts-copy-status"]');
    expect(status?.getAttribute("role")).toBe("status");
    expect(status?.getAttribute("aria-live")).toBe("polite");

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    expect(host.querySelector('[data-test="ts-copy-status"]')).toBeNull();
  });

  it("báo lỗi thân thiện khi trình duyệt từ chối clipboard", async () => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
    });

    const { default: ThanSoPanel } = await import("./ThanSoPanel.vue");
    app = createApp(ThanSoPanel);
    app.mount(host);
    await flush();

    host.querySelector('[data-test="ts-copy-btn"]').click();
    await flush();

    expect(host.querySelector('[data-test="ts-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");
  });
});
