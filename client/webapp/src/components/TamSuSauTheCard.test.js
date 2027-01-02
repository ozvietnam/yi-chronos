import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import TamSuSauTheCard from "./TamSuSauTheCard.vue";
import {
  STORAGE_PREFIX,
  resetSoulmateStateForTest,
  useSoulmateProfile,
} from "../composables/useSoulmateProfile.js";
import { currentUser, sessionToken } from "../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../stores/userDataStore.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const mountedApps = [];

function mountCard(props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(TamSuSauTheCard, props);
  app.mount(host);
  mountedApps.push({ app, host });
  return { host, app };
}

async function flush(times = 6) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

function makeResponse({ ok = true, status = 200, jsonImpl } = {}) {
  return {
    ok,
    status,
    json: jsonImpl || (async () => ({})),
  };
}

const SAMPLE_CARDS = [
  { id: "mo_rong_lam_an", title: "Mở rộng làm ăn", subtitle: "Ký kết", short_prompt: "Bước rộng?", icon: "compass" },
  { id: "doi_viec", title: "Đổi việc", subtitle: "Chuyển chỗ làm", short_prompt: "Đi hay ở?", icon: "route" },
  { id: "giu_an_toan_tien", title: "Giữ an toàn tiền", subtitle: "Dự phòng", short_prompt: "Giữ chặt?", icon: "shield" },
  { id: "go_khuc_mac_tinh_cam", title: "Gỡ khúc mắc tình cảm", subtitle: "Hòa khí", short_prompt: "Nói sao?", icon: "heart" },
  { id: "huong_di_con_cai", title: "Hướng đi con cái", subtitle: "Học hành", short_prompt: "Nâng đỡ?", icon: "sprout" },
  { id: "hoi_phuc_nang_luong", title: "Hồi phục năng lượng", subtitle: "Nghỉ ngơi", short_prompt: "Nạp sức?", icon: "leaf" },
];

const SAMPLE_RESULT = {
  method_id: "tam_su_6_the_v1",
  card: SAMPLE_CARDS[0],
  reference_year: 2027,
  reference_year_can_chi: "Đinh Mùi",
  as_of_date: "2027-02-10",
  tom_tat_10s: "Tuần này nên đi từng bước chắc tay, ưu tiên kiểm tra phản hồi khách trước khi tăng quy mô.",
  hanh_dong_tuan_nay: [
    "Chọn ngày 12/02 để gửi đề xuất thử nghiệm nhỏ gọn.",
    "Đặt bàn trao đổi hướng Đông Nam cho cuộc gọi quan trọng.",
    "Giữ nhịp số 4: đều đặn củng cố quy trình sẵn có.",
  ],
  signals: {
    trach_nhat: { best_day: { date: "2027-02-12", can_chi_day: "Giáp Tý", truc: "Khai", compat_note: "Hòa nhịp tuổi" } },
    ky_mon: { best_direction: "Đông Nam", mon: "Sinh", mon_friendly: "gieo mầm nuôi dưỡng" },
    mai_hoa: { chanh: "Tấn", bien: "Dự" },
    luu_nguyet: { year_can_chi: "Đinh Mùi", note_vi: "Đã đối chiếu 12 tháng tiết khí năm 2027." },
    than_so: { available: true, personal_year: 4 },
  },
  boundary_note: "Năm Cá Nhân dương lịch đổi từ 01/01/2027, lịch tiết khí chuyển sau Lập Xuân.",
  framing_note: "Nội dung giúp bạn tự soi nhịp sống tuần này, không phải tiên đoán cố định.",
  sources: [
    { book_id: "bat-tu-trich-thien-tuy-nguyen-ban-pd", title_vi: "Trích Thiên Tủy Nguyên Bản" },
    { book_id: "ky-mon-don-giap-dien-nghia-pd", title_vi: "Kỳ Môn Độn Giáp Diễn Nghĩa" },
  ],
  elapsed_ms: 4.2,
  zero_llm: true,
};

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  resetSoulmateStateForTest();
});

afterEach(() => {
  while (mountedApps.length) {
    const entry = mountedApps.pop();
    entry.app.unmount();
    entry.host.remove();
  }
  currentUser.value = null;
  sessionToken.value = null;
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  resetSoulmateStateForTest();
  document.body.innerHTML = "";
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe("TamSuSauTheCard (Bee 30, decisions/0062)", () => {
  it("hiển thị ngay 6 thẻ ở 0ms, không có ô chat hay bảng giá, và không lưu PII vào localStorage", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) }),
    );
    const { host } = mountCard({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
      fullBirthName: "Nguyễn Thị Lan Anh",
      currentName: "Lan Anh",
    });

    // Trước khi flush (0ms): 6 thẻ phải có sẵn ngay lập tức!
    const btnsImmediate = host.querySelectorAll("[data-card-id]");
    expect(btnsImmediate).toHaveLength(6);
    expect(host.textContent).toContain("Mở rộng làm ăn");
    expect(host.textContent).toContain("Đổi việc");
    expect(host.textContent).toContain("Giữ an toàn tiền");
    expect(host.textContent).toContain("Gỡ khúc mắc tình cảm");
    expect(host.textContent).toContain("Hướng đi con cái");
    expect(host.textContent).toContain("Hồi phục năng lượng");

    // Nguyên tắc Ba Không
    expect(host.querySelector("input, textarea")).toBeNull();
    expect(host.textContent.toLowerCase()).not.toMatch(/\bxu\b|bảng giá|thanh toán/);

    await flush();
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("chạm 1 thẻ gọi POST API, nhúng TruyXuat3LopDrawer mở sách gốc PD và nút 'Để lúc khác' đóng gọn", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      if (String(url).includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (String(url).includes("/tam-su-6-the") && opts?.method === "POST") {
        return makeResponse({ jsonImpl: async () => SAMPLE_RESULT });
      }
      if (String(url).includes("/api/library/restored-books/")) {
        return makeResponse({
          jsonImpl: async () => ({
            status: "ok",
            title: "Trích Thiên Tủy Nguyên Bản",
            public_domain: true,
            content_md: "## Thiên can\n\nNội dung đối chiếu.",
          }),
        });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    const { host } = mountCard({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
      fullBirthName: "Nguyễn Thị Lan Anh",
      currentName: "Lan Anh",
      asOfIso: "2027-02-10T09:30:00",
      referenceYear: 2027,
      timezone: "Asia/Ho_Chi_Minh",
    });
    await flush();

    const firstBtn = host.querySelector('[data-card-id="mo_rong_lam_an"]');
    firstBtn.focus();
    firstBtn.click();
    await flush();

    const postCall = fetchSpy.mock.calls.find(
      ([u, o]) => String(u).endsWith("/api/cross-paradigm/tam-su-6-the") && o?.method === "POST",
    );
    expect(postCall).toBeTruthy();
    const sentBody = JSON.parse(postCall[1].body);
    expect(sentBody).toEqual({
      card_id: "mo_rong_lam_an",
      birth_datetime_local: "1992-07-24T14:30:00",
      gender: "nữ",
      full_birth_name: "Nguyễn Thị Lan Anh",
      current_name: "Lan Anh",
      as_of_iso: "2027-02-10T09:30:00",
      reference_year: 2027,
      timezone: "Asia/Ho_Chi_Minh",
    });

    const panel = host.querySelector('[data-test="ts6-result-panel"]');
    expect(panel).not.toBeNull();
    expect(panel.textContent).toContain("Năm Đinh Mùi 2027");
    expect(panel.textContent).toContain("đi từng bước chắc tay");
    expect(panel.querySelector('[data-tier="1"]')).not.toBeNull();
    expect(panel.querySelector('[data-tier="2"]')).not.toBeNull();
    expect(panel.querySelector('[data-tier="3"]')).not.toBeNull();
    expect(firstBtn.getAttribute("aria-pressed")).toBe("true");
    expect(panel.querySelector('[data-test="ts6-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
    expect(localStorage.length).toBe(1);
    expect(localStorage.key(0)).toBe(`${STORAGE_PREFIX}guest`);
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`))).toEqual({
      dilemma: { concern: "mo_rong_lam_an" },
    });
    expect(localStorage.getItem(`${STORAGE_PREFIX}guest`)).not.toContain("Lan Anh");
    expect(localStorage.getItem(`${STORAGE_PREFIX}guest`)).not.toContain("1992-07-24");
    expect(sessionStorage.length).toBe(0);

    // Mở tầng 3 và bấm mở sách gốc qua TruyXuat3LopDrawer → BookSourceModal
    const l3 = panel.querySelector('[data-tier="3"]');
    l3.open = true;
    const openBookBtn = l3.querySelector(".tx3l-open-btn");
    expect(openBookBtn).not.toBeNull();
    openBookBtn.click();
    await flush();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/library/restored-books/bat-tu-trich-thien-tuy-nguyen-ban-pd/content",
      expect.objectContaining({ method: "GET" }),
    );
    document.body.querySelector(".bsm-close")?.click();
    await flush();

    // Bấm "Để lúc khác" trong cửa sổ 1.5s vừa lưu → ẩn ngay lưới 6 nút trong cùng phiên, giữ thẳng lời giải đáp
    host.querySelector('[data-test="ts6-dismiss"]').click();
    await flush();
    expect(host.querySelector('[data-test="ts6-saved-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-card-grid"]')).toBeNull();
    expect(host.querySelectorAll("[data-card-id]")).toHaveLength(0);
    expect(host.querySelector('[data-test="ts6-dismiss"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("đi từng bước chắc tay");
  });

  it("xử lý êm lỗi mạng, 503 và 422 bằng lời Việt ấm áp, không lộ lỗi kỹ thuật", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    // 503
    fetchSpy.mockImplementation(async (url, opts) => {
      if (opts?.method === "POST") return makeResponse({ ok: false, status: 503 });
      return makeResponse({ ok: false, status: 503 });
    });
    const { host } = mountCard();
    await flush();
    host.querySelector('[data-card-id="doi_viec"]').click();
    await flush();
    const err503 = host.querySelector('[data-test="ts6-error"]');
    expect(err503.textContent).toContain("tạm bận");
    expect(err503.textContent).not.toMatch(/503|JSON|exception|traceback/i);

    // 422
    fetchSpy.mockResolvedValueOnce(makeResponse({ ok: false, status: 422 }));
    host.querySelector('[data-test="ts6-retry"]').click();
    await flush();
    const err422 = host.querySelector('[data-test="ts6-error"]');
    expect(err422.textContent).toContain("ngày giờ sinh");
    expect(err422.textContent).not.toMatch(/422|pydantic|validation/i);

    // Network failure
    fetchSpy.mockRejectedValueOnce(new TypeError("Failed to fetch"));
    host.querySelector('[data-test="ts6-retry"]').click();
    await flush();
    const errNet = host.querySelector('[data-test="ts6-error"]');
    expect(errNet.textContent).toContain("gián đoạn");
    expect(errNet.textContent).not.toMatch(/Failed to fetch|TypeError/i);
  });

  it("chống ghi đè race-condition khi chạm liên tiếp 2 thẻ khác nhau", async () => {
    let resolveSlow;
    const slowPromise = new Promise((resolve) => {
      resolveSlow = resolve;
    });
    vi.spyOn(globalThis, "fetch").mockImplementation((url, opts) => {
      if (String(url).includes("/cards")) {
        return Promise.resolve(makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) }));
      }
      const body = JSON.parse(opts.body);
      if (body.card_id === "doi_viec") return slowPromise;
      return Promise.resolve(
        makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_RESULT,
            card: SAMPLE_CARDS[5],
            tom_tat_10s: "Nhịp nghỉ tối nay thật sâu và nhẹ lòng.",
          }),
        }),
      );
    });

    const { host } = mountCard();
    await flush();
    host.querySelector('[data-card-id="doi_viec"]').click();
    await flush(2);
    host.querySelector('[data-card-id="hoi_phuc_nang_luong"]').click();
    await flush();

    resolveSlow(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_RESULT,
          card: SAMPLE_CARDS[1],
          tom_tat_10s: "Phản hồi cũ không được ghi đè.",
        }),
      }),
    );
    await flush();

    const panel = host.querySelector('[data-test="ts6-result-panel"]');
    expect(panel.textContent).toContain("Nhịp nghỉ tối nay thật sâu");
    expect(panel.textContent).not.toContain("Phản hồi cũ không được ghi đè");
  });

  it("gắn aria-labelledby duy nhất cho panel region và hỗ trợ Escape (bỏ qua nếu defaultPrevented)", async () => {
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      if (String(url).includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (String(url).includes("/tam-su-6-the") && opts?.method === "POST") {
        const body = JSON.parse(opts.body || "{}");
        if (body.card_id === "doi_viec") {
          return makeResponse({ ok: false, status: 503 });
        }
        return makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_RESULT,
            tom_tat_10s: "Nhịp đọc PUBLIC_DOMAIN SP_DEMO_99 urn:yi:wikisource:test:1 測試 rất êm.",
          }),
        });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    const first = mountCard();
    const second = mountCard();
    await flush();

    const btnA = first.host.querySelector('[data-card-id="mo_rong_lam_an"]');
    const btnB = second.host.querySelector('[data-card-id="doi_viec"]');
    btnA.click();
    btnB.click();
    await flush();

    const panelA = first.host.querySelector('[data-test="ts6-result-panel"]');
    const panelB = second.host.querySelector('[data-test="ts6-result-panel"]');
    const labelA = panelA.querySelector(".ts6-panel-label");
    const labelB = panelB.querySelector(".ts6-panel-label");

    expect(panelA.getAttribute("role")).toBe("region");
    expect(labelA.id).toBeTruthy();
    expect(panelA.getAttribute("aria-labelledby")).toBe(labelA.id);
    expect(labelB.id).toBeTruthy();
    expect(panelB.getAttribute("aria-labelledby")).toBe(labelB.id);
    expect(labelA.id).not.toBe(labelB.id);

    // Kiểm làm sạch runtime cho mã thô / CJK
    expect(panelA.textContent).not.toContain("PUBLIC_DOMAIN");
    expect(panelA.textContent).not.toContain("SP_DEMO_99");
    expect(panelA.textContent).not.toContain("urn:yi:");
    expect(panelA.textContent).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);
    expect(panelA.textContent).toContain("cổ thư phạm vi công cộng");

    // Escape đã bị chặn (defaultPrevented, vd BookSourceModal / lớp con) → không đóng panel
    const dismissA = panelA.querySelector('[data-test="ts6-dismiss"]');
    dismissA.focus();
    const preventedEsc = new KeyboardEvent("keydown", {
      key: "Escape",
      bubbles: true,
      cancelable: true,
    });
    preventedEsc.preventDefault();
    dismissA.dispatchEvent(preventedEsc);
    await flush();
    expect(first.host.querySelector('[data-test="ts6-result-panel"]')).not.toBeNull();

    // Escape bình thường trong panel vừa lưu → ẩn ngay lưới 6 nút trong cùng phiên, giữ lời giải đáp
    const normalEsc = new KeyboardEvent("keydown", {
      key: "Escape",
      bubbles: true,
      cancelable: true,
    });
    dismissA.dispatchEvent(normalEsc);
    await flush();
    expect(normalEsc.defaultPrevented).toBe(true);
    expect(first.host.querySelector('[data-test="ts6-card-grid"]')).toBeNull();
    expect(first.host.querySelector('[data-test="ts6-dismiss"]')).toBeNull();
    expect(first.host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("cổ thư phạm vi công cộng");
    // Panel thứ hai vẫn mở độc lập
    expect(second.host.querySelector('[data-test="ts6-result-panel"]')).not.toBeNull();

    // Với trạng thái chưa lưu (lỗi 503): Escape đóng panel và trả focus về thẻ vừa chọn
    resetSoulmateStateForTest();
    const unsaved = mountCard();
    await flush();
    const unsavedBtn = unsaved.host.querySelector('[data-card-id="doi_viec"]');
    unsavedBtn.click();
    await flush();
    const unsavedDismiss = unsaved.host.querySelector('[data-test="ts6-dismiss"]');
    expect(unsavedDismiss).not.toBeNull();
    unsavedDismiss.focus();
    const escUnsaved = new KeyboardEvent("keydown", {
      key: "Escape",
      bubbles: true,
      cancelable: true,
    });
    unsavedDismiss.dispatchEvent(escUnsaved);
    await flush();
    expect(escUnsaved.defaultPrevented).toBe(true);
    expect(unsaved.host.querySelector('[data-test="ts6-result-panel"]')).toBeNull();
    expect(document.activeElement).toBe(unsavedBtn);
  });

  it("chọn 1 thẻ → lưu vào useSoulmateProfile, hiện badge 1.5s rồi ẩn vĩnh viễn lưới 6 nút (decisions/0064)", async () => {
    vi.useFakeTimers();
    const clearSpy = vi.spyOn(globalThis, "clearTimeout");
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      if (String(url).includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (String(url).includes("/tam-su-6-the") && opts?.method === "POST") {
        return makeResponse({ jsonImpl: async () => SAMPLE_RESULT });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    const { host, app } = mountCard({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
    });
    await vi.runAllTimersAsync();
    await nextTick();

    host.querySelector('[data-card-id="mo_rong_lam_an"]').click();
    await Promise.resolve();
    await Promise.resolve();
    await Promise.resolve();
    await nextTick();
    await nextTick();

    // Đang trong nhịp 1.5s: badge "✓ Đã lưu vào hồ sơ" hiển thị rõ
    expect(host.querySelector('[data-test="ts6-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`))).toEqual({
      dilemma: { concern: "mo_rong_lam_an" },
    });

    // Sau 1.5s: lưới 6 nút chọn ẩn vĩnh viễn, chỉ giữ thẳng lời giải đáp + TruyXuat3LopDrawer
    await vi.advanceTimersByTimeAsync(1500);
    await nextTick();

    expect(host.querySelector('[data-test="ts6-saved-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-card-grid"]')).toBeNull();
    expect(host.querySelectorAll("[data-card-id]")).toHaveLength(0);
    expect(host.querySelector('[data-test="ts6-dismiss"]')).toBeNull();
    expect(host.textContent).not.toContain("Bạn đang bận lòng điều gì tuần này?");
    expect(host.textContent).toContain("Sổ tay Hồ sơ Tri Kỷ");
    expect(host.querySelector('[data-test="ts6-result-panel"]').textContent).toContain("đi từng bước chắc tay");
    expect(host.querySelector('[data-tier="1"]')).not.toBeNull();
    expect(host.querySelector('[data-tier="3"]')).not.toBeNull();

    // Kiểm dọn timer khi unmount đang còn nhịp badge
    const fresh = mountCard();
    resetSoulmateStateForTest();
    await vi.runAllTimersAsync();
    await nextTick();
    fresh.host.querySelector('[data-card-id="doi_viec"]').click();
    await Promise.resolve();
    await Promise.resolve();
    await Promise.resolve();
    await nextTick();
    clearSpy.mockClear();
    fresh.app.unmount();
    fresh.host.remove();
    mountedApps.pop();
    expect(clearSpy).toHaveBeenCalled();

    app.unmount();
    host.remove();
    mountedApps.pop();
  });

  it("mount lại (mô phỏng F5) khi đã lưu dilemma.concern → 0ms ẩn lưới chọn và tự gọi thẳng POST hiển thị lời giải đáp", async () => {
    const profile = useSoulmateProfile({ isLoggedIn: false });
    await profile.saveLayer("dilemma", {
      concern: "doi_viec",
      active_dilemma: "hun_von",
    });

    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      if (String(url).endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        return makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_RESULT,
            card: SAMPLE_CARDS[1],
            tom_tat_10s: "Trước khi đổi việc, bồi đắp thêm một kỹ năng nền trong quý này.",
          }),
        });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    const { host } = mountCard({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
    });

    // Ngay tại 0ms: không hiện lại lưới 6 nút hỏi lại!
    expect(host.querySelector('[data-test="ts6-card-grid"]')).toBeNull();
    expect(host.querySelectorAll("[data-card-id]")).toHaveLength(0);
    expect(host.textContent).not.toContain("Bạn đang bận lòng điều gì tuần này?");
    expect(host.querySelector('[data-test="ts6-dismiss"]')).toBeNull();

    await flush();

    // Không tốn GET /cards, gọi thẳng POST cho card_id đã lưu
    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(String(fetchSpy.mock.calls[0][0])).toContain("/api/cross-paradigm/tam-su-6-the");
    expect(JSON.parse(fetchSpy.mock.calls[0][1].body).card_id).toBe("doi_viec");
    expect(host.querySelector('[data-test="ts6-result-panel"]').textContent).toContain("bồi đắp thêm một kỹ năng nền");
    expect(host.querySelector('[data-test="ts6-card-grid"]')).toBeNull();
    // Bảo toàn active_dilemma sẵn có và không rò PII
    const stored = JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`));
    expect(stored.dilemma).toEqual({ concern: "doi_viec", active_dilemma: "hun_von" });
    expect(sessionStorage.length).toBe(0);
  });

  it("đã đăng nhập + PATCH /layer trả 404/405/lỗi mạng → khóa requireServer, không ghi localStorage và không hiện badge giả (Bee 46)", async () => {
    const scenarios = [
      { label: "404", impl: async () => makeResponse({ ok: false, status: 404 }) },
      { label: "405", impl: async () => makeResponse({ ok: false, status: 405 }) },
      { label: "network", impl: async () => { throw new TypeError("Failed to fetch"); } },
    ];

    for (const sc of scenarios) {
      resetSoulmateStateForTest();
      localStorage.clear();
      const layerCalls = [];
      const person = { id: 42, person_key: "p42", relationship: "self", layers_json: {} };

      vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
        const s = String(url);
        if (s.includes("/api/auth/my/persons/42/layer") && opts?.method === "PATCH") {
          layerCalls.push({ url: s, method: opts.method, headers: opts.headers, credentials: opts.credentials, body: opts.body });
          return sc.impl();
        }
        if (s.includes("/api/auth/my/persons")) {
          return makeResponse({ jsonImpl: async () => ({ status: "ok", persons: [person] }) });
        }
        if (s.includes("/tam-su-6-the/cards")) {
          return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
        }
        if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
          return makeResponse({ jsonImpl: async () => SAMPLE_RESULT });
        }
        return makeResponse({ ok: false, status: 404 });
      });

      currentUser.value = { user_id: 99 };
      sessionToken.value = `tok-${sc.label}`;
      await flush();
      apiPersons.value = [person];
      apiActivePersonKey.value = "p42";
      await nextTick();

      const { host, app } = mountCard({
        birthDatetimeLocal: "1992-07-24T14:30:00",
        gender: "nữ",
      });
      await flush();

      host.querySelector('[data-card-id="mo_rong_lam_an"]').click();
      await flush();

      expect(layerCalls, sc.label).toHaveLength(1);
      expect(layerCalls[0].method, sc.label).toBe("PATCH");
      expect(layerCalls[0].credentials, sc.label).toBe("include");
      expect(layerCalls[0].headers["X-Session-Token"], sc.label).toBe(`tok-${sc.label}`);
      expect(JSON.parse(layerCalls[0].body), sc.label).toEqual({
        layer: "dilemma",
        data: { concern: "mo_rong_lam_an" },
      });

      const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
      expect(soulmateKeys, sc.label).toEqual([]);
      expect(host.querySelector('[data-test="ts6-saved-badge"]'), sc.label).toBeNull();
      expect(host.querySelector('[data-test="ts6-card-grid"]'), sc.label).not.toBeNull();
      expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent, sc.label).toContain("đi từng bước chắc tay");

      app.unmount();
      host.remove();
      mountedApps.pop();
      currentUser.value = null;
      sessionToken.value = null;
      apiPersons.value = [];
      apiActivePersonKey.value = null;
      vi.restoreAllMocks();
    }
  });

  it("đã đăng nhập + PATCH /layer trả 200 → gửi đúng dilemma bảo toàn active_dilemma/deadline_hint và hiện badge đã lưu", async () => {
    const layerCalls = [];
    const person = {
      id: 42,
      person_key: "p42",
      relationship: "self",
      layers_json: {
        dilemma: {
          active_dilemma: "hun_von",
          deadline_hint: "Q2 2027",
        },
      },
    };

    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/42/layer") && opts?.method === "PATCH") {
        const parsed = JSON.parse(opts.body || "{}");
        layerCalls.push({ url: s, method: opts.method, headers: opts.headers, body: parsed });
        return makeResponse({
          jsonImpl: async () => ({
            status: "ok",
            layers: { dilemma: parsed.data },
          }),
        });
      }
      if (s.includes("/api/auth/my/persons")) {
        return makeResponse({ jsonImpl: async () => ({ status: "ok", persons: [person] }) });
      }
      if (s.includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        return makeResponse({ jsonImpl: async () => SAMPLE_RESULT });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    currentUser.value = { user_id: 99 };
    sessionToken.value = "tok-ok";
    await flush();
    apiPersons.value = [person];
    apiActivePersonKey.value = "p42";
    await nextTick();

    const { host } = mountCard({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
    });
    await flush();

    host.querySelector('[data-card-id="mo_rong_lam_an"]').click();
    await flush();

    expect(layerCalls).toHaveLength(1);
    expect(layerCalls[0].method).toBe("PATCH");
    expect(layerCalls[0].headers["X-Session-Token"]).toBe("tok-ok");
    expect(layerCalls[0].body).toEqual({
      layer: "dilemma",
      data: {
        concern: "mo_rong_lam_an",
        active_dilemma: "hun_von",
        deadline_hint: "Q2 2027",
      },
    });
    expect(host.querySelector('[data-test="ts6-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
  });

  it("đã đăng nhập nhưng thiếu personId số (persisted='memory') → không ghi localStorage và không bật badge Đã lưu giả", async () => {
    const layerCalls = [];
    const person = { id: "temp-draft", person_key: "temp-draft", relationship: "self", layers_json: {} };

    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/") && s.endsWith("/layer")) {
        layerCalls.push(s);
        return makeResponse({ ok: false, status: 404 });
      }
      if (s.includes("/api/auth/my/persons")) {
        return makeResponse({ jsonImpl: async () => ({ status: "ok", persons: [person] }) });
      }
      if (s.includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        return makeResponse({ jsonImpl: async () => SAMPLE_RESULT });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    currentUser.value = { user_id: 99 };
    sessionToken.value = "tok-mem";
    await flush();
    apiPersons.value = [person];
    apiActivePersonKey.value = "temp-draft";
    await nextTick();

    const { host } = mountCard();
    await flush();

    host.querySelector('[data-card-id="doi_viec"]').click();
    await flush();

    expect(layerCalls).toEqual([]);
    const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
    expect(soulmateKeys).toEqual([]);
    expect(host.querySelector('[data-test="ts6-saved-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("đi từng bước chắc tay");
  });

  it("đổi activePerson sang hồ sơ khác chưa có savedCardId khi POST đang bay → 0 PATCH /layer và 0 ghi localStorage sang hồ sơ mới (Bee 48)", async () => {
    const layerCalls = [];
    let resolvePost;
    const deferredPost = new Promise((resolve) => {
      resolvePost = resolve;
    });
    const personA = { id: 42, person_key: "p42", relationship: "self", layers_json: {} };
    const personB = { id: 77, person_key: "p77", relationship: "partner", layers_json: {} };

    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/") && s.endsWith("/layer") && opts?.method === "PATCH") {
        layerCalls.push({ url: s, body: opts.body });
        return makeResponse({ jsonImpl: async () => ({ status: "ok", layers: {} }) });
      }
      if (s.includes("/api/auth/my/persons")) {
        return makeResponse({ jsonImpl: async () => ({ status: "ok", persons: [personA, personB] }) });
      }
      if (s.includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        return deferredPost;
      }
      return makeResponse({ ok: false, status: 404 });
    });

    currentUser.value = { user_id: 99 };
    sessionToken.value = "tok-snap";
    await flush();
    apiPersons.value = [personA, personB];
    apiActivePersonKey.value = "p42";
    await nextTick();

    const { host } = mountCard();
    await flush();

    host.querySelector('[data-card-id="mo_rong_lam_an"]').click();
    await flush(2);

    // Đang chờ POST: đổi sang hồ sơ B cũng chưa có savedCardId
    apiActivePersonKey.value = "p77";
    await nextTick();

    resolvePost(makeResponse({ jsonImpl: async () => SAMPLE_RESULT }));
    await flush();

    expect(layerCalls).toEqual([]);
    const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
    expect(soulmateKeys).toEqual([]);
    expect(sessionStorage.length).toBe(0);
    expect(host.querySelector('[data-test="ts6-saved-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-result-panel"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-card-grid"]')).not.toBeNull();
  });

  it("đã đăng nhập nhưng thiếu personId số (mem: RAM-only) và existing.concern === cleanId → không bật badge Đã lưu giả (Bee 48)", async () => {
    vi.useFakeTimers();
    const ramLayerCalls = [];
    let postCalls = 0;
    const personDb = { id: 42, person_key: "p42", relationship: "self", layers_json: {} };
    const personRam = {
      id: "temp-draft",
      person_key: "temp-draft",
      relationship: "partner",
      layers_json: { dilemma: { concern: "doi_viec" } },
    };

    const flushMicrotasks = async (times = 8) => {
      for (let i = 0; i < times; i += 1) {
        await Promise.resolve();
        await nextTick();
      }
    };

    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/42/layer") && opts?.method === "PATCH") {
        const parsed = JSON.parse(opts.body || "{}");
        return makeResponse({ jsonImpl: async () => ({ status: "ok", layers: { dilemma: parsed.data } }) });
      }
      if (s.includes("/api/auth/my/persons/") && s.endsWith("/layer")) {
        ramLayerCalls.push(s);
        return makeResponse({ ok: false, status: 404 });
      }
      if (s.includes("/api/auth/my/persons")) {
        return makeResponse({ jsonImpl: async () => ({ status: "ok", persons: [personDb, personRam] }) });
      }
      if (s.includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        postCalls += 1;
        return makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_RESULT,
            card: SAMPLE_CARDS[1],
          }),
        });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    currentUser.value = { user_id: 99 };
    sessionToken.value = "tok-ram-dup";
    await flushMicrotasks();
    apiPersons.value = [personDb, personRam];
    apiActivePersonKey.value = "p42";
    await nextTick();

    const { host } = mountCard();
    await flushMicrotasks();

    // Lưu trên hồ sơ thật p42 để mở cửa sổ grace 1.5s giữ lưới 6 nút còn bấm được
    host.querySelector('[data-card-id="doi_viec"]').click();
    await flushMicrotasks();
    expect(postCalls).toBe(1);
    expect(host.querySelector('[data-test="ts6-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
    expect(host.querySelector('[data-test="ts6-card-grid"]')).not.toBeNull();
    const p42Key = `${STORAGE_PREFIX}user:99:42`;
    const p42RawBefore = localStorage.getItem(p42Key);

    // Chuyển sang hồ sơ RAM-only có sẵn dilemma.concern === "doi_viec" trong lúc cửa sổ grace còn mở
    apiActivePersonKey.value = "temp-draft";
    await nextTick();
    host.querySelector('[data-card-id="doi_viec"]').click();
    await flushMicrotasks();

    expect(postCalls).toBe(2);
    expect(ramLayerCalls).toEqual([]);
    const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
    expect(soulmateKeys).toEqual([p42Key]);
    expect(localStorage.getItem(p42Key)).toBe(p42RawBefore);
    expect(host.querySelector('[data-test="ts6-saved-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("đi từng bước chắc tay");
  });

  it("gửi birth_province/birth_longitude hợp lệ (kể cả 0°), bỏ qua giá trị rác và reset refetch khi đổi tỉnh/kinh độ (Bee 59)", async () => {
    const sentBodies = [];
    const layerCalls = [];
    let resolveSlow;
    const slowPromise = new Promise((resolve) => {
      resolveSlow = resolve;
    });

    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/") && s.endsWith("/layer")) {
        layerCalls.push(opts?.body);
        return makeResponse({ jsonImpl: async () => ({ status: "ok", layers: {} }) });
      }
      if (s.includes("/tam-su-6-the/cards")) {
        return makeResponse({ jsonImpl: async () => ({ cards: SAMPLE_CARDS, zero_llm: true }) });
      }
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the") && opts?.method === "POST") {
        const body = JSON.parse(opts.body || "{}");
        sentBodies.push(body);
        if (body.birth_province === "Hà Nội") return slowPromise;
        return makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_RESULT,
            tom_tat_10s: `Kết quả cho ${body.birth_province || "mặc định"} (${body.birth_longitude ?? "không-kinh-độ"}).`,
          }),
        });
      }
      return makeResponse({ ok: false, status: 404 });
    });

    const { defineComponent, h, reactive } = await import("vue");
    const longProv = `  ${"Đ".repeat(90)}  `;
    const state = reactive({
      birthDatetimeLocal: "1992-07-24T14:30:00",
      gender: "nữ",
      birthProvince: "  Điện Biên  ",
      birthLongitude: 103.02,
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(defineComponent({ render: () => h(TamSuSauTheCard, { ...state }) }));
    app.mount(host);
    mountedApps.push({ app, host });
    await flush();

    // 1. Điện Biên + 103.02
    host.querySelector('[data-card-id="mo_rong_lam_an"]').click();
    await flush();
    expect(sentBodies[0].birth_province).toBe("Điện Biên");
    expect(sentBodies[0].birth_longitude).toBe(103.02);
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("Điện Biên (103.02)");

    // 2. Chấp nhận 0 độ hợp lệ (và "0") — đổi kinh độ xóa kết quả cũ & refetch không lưu lại layer
    state.birthLongitude = 0;
    await flush();
    expect(sentBodies[1].birth_longitude).toBe(0);
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("Điện Biên (0)");

    state.birthProvince = longProv;
    state.birthLongitude = "0";
    await flush();
    expect(sentBodies[2].birth_province).toHaveLength(80);
    expect(sentBodies[2].birth_longitude).toBe(0);

    // 3. Bỏ qua null / "" / "   " / NaN / Infinity / 999 / true
    app.config.warnHandler = () => {};
    for (const bad of [null, "", "   ", Number.NaN, Number.POSITIVE_INFINITY, 999, -181, true, false]) {
      state.birthProvince = "";
      state.birthLongitude = bad;
      await flush();
      const last = sentBodies.at(-1);
      expect(last).not.toHaveProperty("birth_province");
      expect(last).not.toHaveProperty("birth_longitude");
    }
    app.config.warnHandler = undefined;

    // 4. Đổi tỉnh đang bay (Hà Nội pending -> Đà Nẵng xong) → xóa sạch cũ & bỏ qua phản hồi trễ
    state.birthProvince = "Hà Nội";
    state.birthLongitude = 105.85;
    await flush(2);
    expect(host.querySelector('[data-test="ts6-loading"]')).not.toBeNull();
    expect(host.textContent).not.toContain("Điện Biên");

    state.birthProvince = "Đà Nẵng";
    state.birthLongitude = 108.2;
    await flush();
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("Đà Nẵng (108.2)");

    resolveSlow(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_RESULT,
          tom_tat_10s: "Phản hồi Hà Nội cũ không được ghi đè.",
        }),
      }),
    );
    await flush();
    expect(host.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("Đà Nẵng (108.2)");
    expect(host.textContent).not.toContain("Phản hồi Hà Nội cũ");
    expect(layerCalls).toEqual([]);
  });

  it("tuân thủ tuyệt đối chuẩn token --read-*, 0 màu thô, 0 tím AI, 0 !important, 0 v-html, 0 new RegExp(, 0 mã thô/CJK", () => {
    const src = fs.readFileSync(path.join(__dirname, "TamSuSauTheCard.vue"), "utf8");
    const srcWithoutSanitizer = src.replace("const RAW_URN_RE = /urn:yi:\\S+/gi;", "");
    expect(src).not.toContain("new RegExp(");
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(/);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(src).not.toContain("!important");
    expect(src).not.toContain("v-html");
    expect(src).not.toContain("localStorage");
    expect(src).not.toContain("sessionStorage");
    expect(src).not.toContain("PUBLIC_DOMAIN");
    expect(srcWithoutSanitizer).not.toContain("urn:yi:");
    expect(src).not.toMatch(/\bSP_[A-Z0-9_]+/);
    expect(src).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);
    expect(src).not.toMatch(/<input|<textarea/i);

    const vars = [...src.matchAll(/var\(\s*(--[a-z0-9-]+)/gi)].map((m) => m[1]);
    expect(vars.length).toBeGreaterThan(10);
    for (const v of vars) {
      expect(v.startsWith("--read-"), `Chỉ được dùng token --read-*, gặp ${v}`).toBe(true);
    }
  });
});
