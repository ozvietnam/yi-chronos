import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import BuKhuyetTang7Card from "./BuKhuyetTang7Card.vue";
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
  const app = createApp(BuKhuyetTang7Card, props);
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

const SAMPLE_SOURCES = [
  { book_id: "bat-tu-trich-thien-tuy-nguyen-ban-pd", title_vi: "Trích Thiên Tủy Nguyên Bản" },
  { book_id: "balliett-philosophy-of-numbers", title_vi: "Triết Lý Con Số Balliett" },
];

const SAMPLE_SUMMARY = {
  method_id: "bu_khuyet_tang_7_v1",
  reference_year: 2027,
  reference_year_can_chi: "Đinh Mùi",
  solar_term_boundary_note:
    "Năm Cá Nhân dương lịch đổi từ 01/01/2027, còn Lưu Niên tiết khí chỉ chuyển trọn sang Đinh Mùi từ Lập Xuân 04/02/2027.",
  self_year_cross: {
    reference_year: 2027,
    reference_year_can_chi: "Đinh Mùi",
    reference_year_stem_element: "hỏa",
    reference_year_branch_element: "thổ",
    lap_xuan_local_date: "04/02/2027",
    before_lap_xuan: false,
    solar_term_boundary_note:
      "Năm Cá Nhân dương lịch đổi từ 01/01/2027, còn Lưu Niên tiết khí chỉ chuyển trọn sang Đinh Mùi từ Lập Xuân 04/02/2027.",
    dung_than_element: "mộc",
    personal_year: 4,
    personal_year_element: "mộc",
    personal_year_root_theme: "xây nếp bền vững",
    luu_nien_verdict: "thuận",
    element_bridge: {
      bridge_note:
        "Năm Cá Nhân 4 mang khí Mộc (xây nếp bền vững) gặp Dụng Thần Mộc: cùng hành nên nhân đôi sự mạch lạc.",
    },
    summary_10s: "Năm 2027 (Đinh Mùi): đà mở thoáng, cộng hưởng năm cá nhân 4 (xây nếp bền vững).",
    priority_action: "Việc nên làm trước năm 2027: triển khai nhánh thử nghiệm nhỏ ngay đầu xuân.",
    framing_note: "Đây là góc nhìn tự soi nhịp thời gian giữa lịch dương và lịch tiết khí.",
    sources: SAMPLE_SOURCES,
  },
  companion_count: 3,
  skipped_count: 0,
  by_relation: { spouse: 1, child: 1, partner: 1 },
  top_complement_elements: ["mộc", "thủy"],
  overall_note:
    "Đã tổng hợp 3 hồ sơ Tầng 7 cho năm 2027 (Đinh Mùi); các hành được tiếp sức nhiều nhất gồm Mộc, Thủy.",
  items: [
    {
      method_id: "bu_khuyet_tang_7_v1",
      relation: "spouse",
      relation_label_vi: "Bạn đời / Người thương",
      slot_index: 1,
      slot_label: "Người thương #1",
      ba_dong_bu_tru: [
        "Mạch khí lứa đôi: bạn nhận khí Mộc từ nửa kia, trao lại hơi ấm Hỏa; trụ ngày lục hợp tạo duyên gần gũi.",
        "Góc Thần Số tình cảm: Đường Đời 3–6 bắt sóng tự nhiên — Sứ Mệnh 5×7.",
        "Vào 2027 (Đinh Mùi): bạn ở Năm Cá Nhân 4 gặp nhịp 7 — gợi ý nhỏ: thử một thói quen dạo mát cuối tuần.",
      ],
      harmony_score: {
        harmony_pct: 78,
        harmony_label: "Thuận nhịp",
        listen_points_count: 0,
        score_basis: "55% Bát Tự + 45% Thần Số Học",
      },
      ngu_hanh_complement: {
        available: true,
        self_dung_than: "mộc",
        partner_dung_than: "hỏa",
        common_dung_than: false,
        partner_helps_self: ["mộc"],
        self_helps_partner: ["hỏa"],
      },
      year_cross: {
        self_personal_year: 4,
        partner_personal_year: 7,
        pair_year_note: "Năm 2027 (Đinh Mùi): bạn đang xây nếp bền vững còn phía kia đào sâu chiêm nghiệm.",
        priority_action: "Thử một thói quen dạo mát cuối tuần.",
      },
      data_completeness: {
        notes: [],
      },
      framing_note: "Nội dung soi chiều bù trừ và thói quen phối hợp giữa hai cá nhân.",
      sources: SAMPLE_SOURCES,
    },
    {
      method_id: "bu_khuyet_tang_7_v1",
      relation: "child",
      relation_label_vi: "Con cái",
      slot_index: 2,
      slot_label: "Con #1",
      ba_dong_bu_tru: [
        "Dòng khí cha mẹ – con: bé mang nét Thủy làm dịu khoảng thiếu của bạn.",
        "Góc Thần Số cha mẹ – con: Đường Đời 3–1 dễ hiểu mong muốn của con.",
        "Mùa học 2027 (Đinh Mùi): cùng giữ giờ ngủ đều và góc đọc sách yên.",
      ],
      harmony_score: {
        harmony_pct: 64,
        harmony_label: "Bổ trợ cân bằng",
        listen_points_count: 1,
        score_basis: "55% Bát Tự + 45% Thần Số Học",
      },
      ngu_hanh_complement: {
        available: true,
        self_dung_than: "mộc",
        partner_dung_than: "mộc",
        common_dung_than: true,
        partner_helps_self: ["thủy"],
        self_helps_partner: [],
      },
      year_cross: {
        self_personal_year: 4,
        partner_personal_year: 9,
        pair_year_note: "Năm 2027 (Đinh Mùi): lắng nghe nỗi ngại trước khi góp ý.",
        priority_action: "Thủ thỉ chuyện lớp vào buổi chiều muộn.",
      },
      data_completeness: {
        notes: ["Chưa có giờ sinh nên phần Ngũ hành tạm đọc theo năm–tháng–ngày."],
      },
      framing_note: "Không phán hợp khắc định mệnh.",
      sources: SAMPLE_SOURCES,
    },
    {
      method_id: "bu_khuyet_tang_7_v1",
      relation: "partner",
      relation_label_vi: "Cộng sự",
      slot_index: 3,
      slot_label: "Cộng sự #1",
      ba_dong_bu_tru: [
        "Cấu trúc phối hợp việc: cộng sự vá phần Thủy, bạn bổ sung đúng mảng Hỏa.",
        "Góc Thần Số cộng sự: Đường Đời 3–8 khác gu làm nên tách vai rõ.",
        "Chu kỳ việc 2027 (Đinh Mùi): chốt rõ quyền quyết ngay đầu dự án.",
      ],
      harmony_score: {
        harmony_pct: 46,
        harmony_label: "Cần lắng nghe thêm",
        listen_points_count: 2,
        score_basis: "55% Bát Tự + 45% Thần Số Học",
      },
      ngu_hanh_complement: {
        available: true,
        self_dung_than: "mộc",
        partner_dung_than: "thổ",
        common_dung_than: false,
        partner_helps_self: ["thủy"],
        self_helps_partner: ["hỏa"],
      },
      year_cross: {
        self_personal_year: 4,
        partner_personal_year: 5,
        pair_year_note: "Năm 2027 (Đinh Mùi): chia chặng kiểm thử gọn theo tuần.",
        priority_action: "Ghi biên bản gọn sau mỗi buổi bàn.",
      },
      data_completeness: {
        notes: [],
      },
      framing_note: "Nội dung soi chiều bù trừ trong công việc.",
      sources: SAMPLE_SOURCES,
    },
  ],
  sources: SAMPLE_SOURCES,
  elapsed_ms: 4.5,
  zero_llm: true,
};

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  currentUser.value = null;
  sessionToken.value = null;
  resetSoulmateStateForTest();
});

afterEach(() => {
  while (mountedApps.length) {
    const entry = mountedApps.pop();
    entry.app.unmount();
    entry.host.remove();
  }
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  currentUser.value = null;
  sessionToken.value = null;
  resetSoulmateStateForTest();
  document.body.innerHTML = "";
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe("BuKhuyetTang7Card (Bee 37, decisions/0063)", () => {
  it("hiển thị 0ms với summary truyền sẵn (0 fetch), đủ 3 vai trò, 3 dòng bù trừ, toggle gọn và mở sách gốc", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({
        jsonImpl: async () => ({
          status: "ok",
          title: "Trích Thiên Tủy Nguyên Bản",
          public_domain: true,
          content_md: "## Thiên can\n\nNội dung cổ thư.",
        }),
      }),
    );

    const { host } = mountCard({ summary: SAMPLE_SUMMARY });

    // Ngay tại 0ms (trước flush): hiển thị đầy đủ và không gọi API
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(host.querySelector('[data-test="bkt7-year-badge"]').textContent).toContain("Đinh Mùi 2027");
    expect(host.querySelector('[data-test="bkt7-boundary-note"]').textContent).toContain("01/01/2027");
    expect(host.querySelector('[data-test="bkt7-boundary-note"]').textContent).toContain("Lập Xuân 04/02/2027");

    // Đủ 3 vai trò spouse / child / partner và mỗi người đúng 3 dòng bù trừ
    const item0 = host.querySelector('[data-test="bkt7-item-0"]');
    const item1 = host.querySelector('[data-test="bkt7-item-1"]');
    const item2 = host.querySelector('[data-test="bkt7-item-2"]');
    expect(item0.getAttribute("data-relation")).toBe("spouse");
    expect(item0.textContent).toContain("Bạn đời / Người thương");
    expect(item0.querySelectorAll('[data-test="bkt7-three-lines"] li')).toHaveLength(3);
    expect(item0.textContent).toContain("Thuận nhịp");
    expect(item0.textContent).toContain("Nhịp khá êm");

    expect(item1.getAttribute("data-relation")).toBe("child");
    expect(item1.textContent).toContain("Con cái");
    expect(item1.querySelectorAll('[data-test="bkt7-three-lines"] li')).toHaveLength(3);
    expect(item1.textContent).toContain("Cần lắng nghe: 1 điểm");

    expect(item2.getAttribute("data-relation")).toBe("partner");
    expect(item2.textContent).toContain("Cộng sự");
    expect(item2.querySelectorAll('[data-test="bkt7-three-lines"] li')).toHaveLength(3);
    expect(item2.textContent).toContain("Cần lắng nghe: 2 điểm");

    // Ba Không
    expect(host.querySelector("input, textarea, select")).toBeNull();
    expect(host.textContent.toLowerCase()).not.toMatch(/(?:^|[^\p{L}\p{N}_])xu(?:[^\p{L}\p{N}_]|$)|bảng giá|thanh toán/iu);

    // Đóng gọn / Xem tiếp từng người đồng hành
    const toggleBtn = host.querySelector('[data-test="bkt7-toggle-0"]');
    const body0 = host.querySelector('[data-test="bkt7-body-0"]');
    expect(toggleBtn.getAttribute("aria-expanded")).toBe("true");
    expect(toggleBtn.textContent.trim()).toBe("Thu gọn");
    expect(body0.hidden).toBe(false);

    toggleBtn.click();
    await nextTick();
    expect(toggleBtn.getAttribute("aria-expanded")).toBe("false");
    expect(toggleBtn.textContent.trim()).toBe("Xem tiếp");
    expect(body0.hidden).toBe(true);

    toggleBtn.click();
    await nextTick();
    expect(toggleBtn.getAttribute("aria-expanded")).toBe("true");
    expect(body0.hidden).toBe(false);

    // Mở TruyXuat3LopDrawer tầng 3 → gọi đọc cổ thư phạm vi công cộng
    const drawer = host.querySelector('[data-test="bkt7-drawer"]');
    expect(drawer).not.toBeNull();
    const l3 = drawer.querySelector('[data-tier="3"]');
    expect(l3).not.toBeNull();
    l3.open = true;
    const openBookBtn = l3.querySelector(".tx3l-open-btn");
    expect(openBookBtn).not.toBeNull();
    openBookBtn.click();
    await flush();

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/library/restored-books/bat-tu-trich-thien-tuy-nguyen-ban-pd/content",
      expect.objectContaining({ method: "GET" }),
    );
    document.body.querySelector(".bsm-close")?.click();
    await flush();
    expect(host.querySelector('[data-test="bkt7-empty"]')).toBeNull();
    // summary tĩnh mặc định (persistCircle=false, không companions) không ghi bẩn circle.count
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("tự gọi POST endpoint khi chưa có summary nhưng có selfProfile và companions >= 1", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({ jsonImpl: async () => SAMPLE_SUMMARY }),
    );

    const selfProfile = { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" };
    const companions = [
      { relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" },
    ];

    const { host } = mountCard({
      selfProfile,
      companions,
      referenceYear: 2027,
      timezone: "Asia/Ho_Chi_Minh",
    });

    await flush();

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    const [url, opts] = fetchSpy.mock.calls[0];
    expect(url).toBe("/api/cross-paradigm/bu-khuyet-tang-7");
    expect(opts.method).toBe("POST");
    expect(JSON.parse(opts.body)).toEqual({
      self_profile: selfProfile,
      companions,
      reference_year: 2027,
      timezone: "Asia/Ho_Chi_Minh",
    });
    expect(host.querySelector('[data-test="bkt7-item-0"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-empty"]')).toBeNull();
    const rawStored = localStorage.getItem(`${STORAGE_PREFIX}guest`);
    expect(JSON.parse(rawStored)).toEqual({ circle: { count: 3 } });
    expect(rawStored).not.toContain("1988-03-12");
    expect(rawStored).not.toContain("1992-07-24");
    expect(sessionStorage.length).toBe(0);
  });

  it("hiện lời mời ấm áp khi rỗng companions (không fetch, không lỗi) hoặc summary có items rỗng", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    const emptyMount = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [],
    });
    await flush();

    expect(fetchSpy).not.toHaveBeenCalled();
    expect(emptyMount.host.querySelector('[data-test="bkt7-error"]')).toBeNull();
    const emptyBox = emptyMount.host.querySelector('[data-test="bkt7-empty"]');
    expect(emptyBox).not.toBeNull();
    expect(emptyBox.textContent).toContain("người thương hoặc cộng sự");
    expect(emptyMount.host.querySelector("input, textarea, select")).toBeNull();
    expect(emptyMount.host.textContent.toLowerCase()).not.toMatch(/(?:^|[^\p{L}\p{N}_])xu(?:[^\p{L}\p{N}_]|$)|bảng giá|thanh toán/iu);

    const summaryEmpty = mountCard({
      summary: {
        ...SAMPLE_SUMMARY,
        companion_count: 0,
        items: [],
      },
    });
    await flush();
    expect(summaryEmpty.host.querySelector('[data-test="bkt7-year-cross"]')).not.toBeNull();
    expect(summaryEmpty.host.querySelector('[data-test="bkt7-empty"]')).not.toBeNull();
    expect(summaryEmpty.host.querySelector('[data-test="bkt7-drawer"]')).not.toBeNull();
  });

  it("xử lý êm lỗi 404, 503, 422 và lỗi mạng bằng lời Việt ấm áp, không lộ lỗi kỹ thuật", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    fetchSpy.mockResolvedValueOnce(makeResponse({ ok: false, status: 404 }));
    const { host } = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00" },
      companions: [{ relation: "partner", birth_datetime_local: "1990-05-10" }],
      endpoint: "/api/custom/tang7",
    });
    await flush();
    expect(fetchSpy.mock.calls[0][0]).toBe("/api/custom/tang7");
    const err404 = host.querySelector('[data-test="bkt7-error"]');
    expect(err404.textContent).toContain("chưa sẵn sàng");
    expect(err404.textContent).not.toMatch(/404|not found|json|exception/i);

    fetchSpy.mockResolvedValueOnce(makeResponse({ ok: false, status: 503 }));
    host.querySelector('[data-test="bkt7-retry"]').click();
    await flush();
    const err503 = host.querySelector('[data-test="bkt7-error"]');
    expect(err503.textContent).toContain("tạm bận");
    expect(err503.textContent).not.toMatch(/503|traceback|exception/i);

    fetchSpy.mockResolvedValueOnce(makeResponse({ ok: false, status: 422 }));
    host.querySelector('[data-test="bkt7-retry"]').click();
    await flush();
    const err422 = host.querySelector('[data-test="bkt7-error"]');
    expect(err422.textContent).toContain("ngày sinh");
    expect(err422.textContent).not.toMatch(/422|pydantic|validation/i);

    fetchSpy.mockRejectedValueOnce(new TypeError("Failed to fetch"));
    host.querySelector('[data-test="bkt7-retry"]').click();
    await flush();
    const errNet = host.querySelector('[data-test="bkt7-error"]');
    expect(errNet.textContent).toContain("gián đoạn");
    expect(errNet.textContent).not.toMatch(/Failed to fetch|TypeError/i);
  });

  it("chống race-condition bằng AbortController và sequence counter, hủy request khi unmount", async () => {
    const signals = [];
    let resolveFirst;
    const firstPromise = new Promise((resolve) => {
      resolveFirst = resolve;
    });

    vi.spyOn(globalThis, "fetch").mockImplementation((_url, opts) => {
      signals.push(opts.signal);
      const body = JSON.parse(opts.body);
      if (body.reference_year === 2027) return firstPromise;
      return Promise.resolve(
        makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_SUMMARY,
            reference_year: 2028,
            reference_year_can_chi: "Mậu Thân",
            overall_note: "Bản mới năm 2028 luôn thắng.",
          }),
        }),
      );
    });

    const host = document.createElement("div");
    document.body.appendChild(host);
    const propsState = {
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00" },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00" }],
      referenceYear: 2027,
    };

    const { defineComponent, h, reactive } = await import("vue");
    const reactiveProps = reactive({ ...propsState });
    const Wrapper = defineComponent({
      render() {
        return h(BuKhuyetTang7Card, { ...reactiveProps });
      },
    });
    const app = createApp(Wrapper);
    app.mount(host);
    mountedApps.push({ app, host });

    await flush(2);
    expect(signals).toHaveLength(1);
    expect(signals[0].aborted).toBe(false);

    // Đổi năm → abort request cũ và bắn request mới
    reactiveProps.referenceYear = 2028;
    await flush();
    expect(signals).toHaveLength(2);
    expect(signals[0].aborted).toBe(true);

    // Request cũ về muộn → không được phép ghi đè dữ liệu 2028
    resolveFirst(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_SUMMARY,
          overall_note: "Bản cũ 2027 không được ghi đè.",
        }),
      }),
    );
    await flush();
    expect(host.textContent).toContain("Bản mới năm 2028 luôn thắng.");
    expect(host.textContent).not.toContain("Bản cũ 2027 không được ghi đè.");

    // Unmount khi đang fetch dở → abort sạch
    let neverResolve;
    globalThis.fetch.mockImplementationOnce((_url, opts) => {
      signals.push(opts.signal);
      return new Promise((resolve) => {
        neverResolve = resolve;
      });
    });
    reactiveProps.referenceYear = 2029;
    await flush(2);
    expect(signals).toHaveLength(3);
    expect(signals[2].aborted).toBe(false);
    app.unmount();
    host.remove();
    mountedApps.pop();
    expect(signals[2].aborted).toBe(true);
    if (neverResolve) neverResolve(makeResponse({ ok: false, status: 500 }));
  });

  it("không trùng id DOM khi mount nhiều instance và lọc sạch chuỗi thô / CJK", () => {
    const dirtySummary = {
      ...SAMPLE_SUMMARY,
      overall_note: "Nguồn PUBLIC_DOMAIN SP_INTERNAL_99 urn:yi:book:123 天干",
    };
    const first = mountCard({ summary: dirtySummary });
    const second = mountCard({ summary: SAMPLE_SUMMARY });

    const allIds = [...document.querySelectorAll("[id]")].map((el) => el.id);
    expect(allIds.length).toBeGreaterThan(6);
    expect(new Set(allIds).size).toBe(allIds.length);

    const regions = [...document.querySelectorAll('[role="region"]')];
    expect(regions.length).toBeGreaterThan(4);
    for (const region of regions) {
      const labelledBy = region.getAttribute("aria-labelledby");
      expect(labelledBy).toBeTruthy();
      expect(document.getElementById(labelledBy)).not.toBeNull();
    }

    const noteText = first.host.querySelector('[data-test="bkt7-overall-note"]').textContent;
    expect(noteText).toContain("cổ thư phạm vi công cộng");
    expect(noteText).not.toContain("PUBLIC_DOMAIN");
    expect(noteText).not.toMatch(/\bSP_[A-Z0-9_]+/);
    expect(noteText).not.toContain("urn:yi:");
    expect(noteText).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);
    expect(second.host.querySelector('[data-test="bkt7-year-badge"]').textContent).toContain("2027");
  });

  it("đã có dữ liệu hoặc hồ sơ đã ghi nhận vòng circle → ẩn lời mời thêm người lặp lại, 0 PII (decisions/0064)", async () => {
    vi.useFakeTimers();
    const withData = mountCard({ summary: SAMPLE_SUMMARY, persistCircle: true });
    await Promise.resolve();
    await nextTick();
    expect(withData.host.querySelector('[data-test="bkt7-empty"]')).toBeNull();
    expect(withData.host.querySelector('[data-test="bkt7-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
    expect(withData.host.querySelector('[data-test="bkt7-drawer"]')).not.toBeNull();
    await vi.advanceTimersByTimeAsync(1500);
    await nextTick();
    expect(withData.host.querySelector('[data-test="bkt7-saved-badge"]')).toBeNull();
    withData.app.unmount();
    withData.host.remove();
    mountedApps.pop();

    // Mô phỏng F5: hồ sơ đã có vòng circle (1 người) nhưng chưa truyền companions → không hiện lời mời thêm người!
    resetSoulmateStateForTest();
    const profile = useSoulmateProfile({ isLoggedIn: false });
    await profile.saveLayer("circle", { count: 1, relation: "nguoi_thuong" });

    const reloaded = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [],
    });
    await nextTick();
    expect(reloaded.host.querySelector('[data-test="bkt7-empty"]')).toBeNull();
    expect(reloaded.host.querySelector('[data-test="bkt7-saved-note"]')?.textContent).toContain("1 người đồng hành");
    expect(reloaded.host.textContent).not.toContain("Mời bạn thêm một người thương");
    expect(localStorage.getItem(`${STORAGE_PREFIX}guest`)).not.toContain("1988-03-12");
  });

  it("summary mẫu/tạm (companions rỗng hoặc tĩnh thắng, persistCircle=false) → 0 lượt ghi circle.count (Bee 43)", async () => {
    currentUser.value = { user_id: "u_demo_guard" };
    sessionToken.value = "tok_demo_guard";
    apiPersons.value = [{ id: 42, person_key: "self", relationship: "self", layers: {} }];
    apiActivePersonKey.value = "self";
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(makeResponse({ ok: false, status: 500 }));
    await flush(1);
    fetchSpy.mockClear();

    mountCard({ summary: SAMPLE_SUMMARY, companions: [] });
    await flush();
    expect(localStorage.length).toBe(0);
    expect(fetchSpy).not.toHaveBeenCalled();

    // Kể cả khi companions có phần tử, summary tĩnh vẫn thắng nên không ghi nếu persistCircle=false
    mountCard({
      summary: SAMPLE_SUMMARY,
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00" }],
    });
    await flush();
    expect(localStorage.length).toBe(0);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("bảo toàn relation/label cũ khi ghi circle.count từ companions thật hoặc persistCircle=true (Bee 43)", async () => {
    const seedProfile = useSoulmateProfile({ isLoggedIn: false });
    await seedProfile.saveLayer("circle", { count: 1, relation: "nguoi_thuong", label: "Bạn đời" });

    // Trường hợp 1: persistCircle=true với summary
    const m1 = mountCard({ summary: SAMPLE_SUMMARY, persistCircle: true });
    await flush();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`))).toEqual({
      circle: { count: 3, relation: "nguoi_thuong", label: "Bạn đời" },
    });
    m1.app.unmount();
    m1.host.remove();
    mountedApps.pop();

    // Trường hợp 2: companions thật fetch về (không truyền summary, persistCircle mặc định false)
    localStorage.clear();
    resetSoulmateStateForTest();
    const seedProfile2 = useSoulmateProfile({ isLoggedIn: false });
    await seedProfile2.saveLayer("circle", { count: 1, relation: "nguoi_thuong", label: "Đồng hành" });

    vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_SUMMARY,
          items: SAMPLE_SUMMARY.items.slice(0, 2),
        }),
      }),
    );

    const { host } = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" }],
    });
    await flush();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`))).toEqual({
      circle: { count: 2, relation: "nguoi_thuong", label: "Đồng hành" },
    });
    expect(host.querySelector('[data-test="bkt7-saved-badge"]')).not.toBeNull();
  });

  it("đã đăng nhập + PATCH /layer trả 404/405/lỗi mạng → requireServer chặn fallback localStorage (Bee 43)", async () => {
    const scenarios = [
      { label: "404", respond: () => Promise.resolve(makeResponse({ ok: false, status: 404 })) },
      { label: "405", respond: () => Promise.resolve(makeResponse({ ok: false, status: 405 })) },
      { label: "network", respond: () => Promise.reject(new TypeError("Failed to fetch")) },
    ];

    for (const sc of scenarios) {
      localStorage.clear();
      resetSoulmateStateForTest();
      currentUser.value = { user_id: "u_bee43_srv" };
      sessionToken.value = "tok_bee43_srv";
      apiPersons.value = [
        { id: 77, person_key: "self", relationship: "self", layers: {} },
      ];
      apiActivePersonKey.value = "self";

      const patchCalls = [];
      const tang7Calls = [];
      const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts = {}) => {
        const s = String(url);
        if (s.includes("/api/auth/my/persons/77/layer")) {
          patchCalls.push({ url: s, opts });
          return sc.respond();
        }
        if (s.includes("/api/cross-paradigm/bu-khuyet-tang-7")) {
          tang7Calls.push({ url: s, opts });
          return makeResponse({ jsonImpl: async () => SAMPLE_SUMMARY });
        }
        return makeResponse({ ok: false, status: 500 });
      });

      const { host, app } = mountCard({
        selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
        companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" }],
      });
      await flush();

      expect(tang7Calls, sc.label).toHaveLength(1);
      expect(patchCalls, sc.label).toHaveLength(1);
      expect(patchCalls[0].opts.method, sc.label).toBe("PATCH");
      expect(patchCalls[0].opts.headers["X-Session-Token"], sc.label).toBe("tok_bee43_srv");
      expect(JSON.parse(patchCalls[0].opts.body), sc.label).toEqual({
        layer: "circle",
        data: { count: 3 },
      });
      const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
      expect(soulmateKeys, sc.label).toEqual([]);
      expect(host.querySelector('[data-test="bkt7-saved-badge"]'), sc.label).toBeNull();

      app.unmount();
      host.remove();
      mountedApps.pop();
      fetchSpy.mockRestore();
    }
  });

  it("đăng nhập thiếu id số (persisted === 'memory') → không bật bkt7-saved-badge (Bee 47, P3 #1)", async () => {
    currentUser.value = { user_id: "u_bee47_mem" };
    sessionToken.value = "tok_bee47_mem";
    apiPersons.value = [
      { id: "", person_key: "self", relationship: "self", layers: {} },
    ];
    apiActivePersonKey.value = "self";

    const patchCalls = [];
    const tang7Calls = [];
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts = {}) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/")) {
        patchCalls.push({ url: s, opts });
        return makeResponse({ ok: true, status: 200 });
      }
      if (s.includes("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7Calls.push({ url: s, opts });
        return makeResponse({ jsonImpl: async () => SAMPLE_SUMMARY });
      }
      return makeResponse({ ok: false, status: 500 });
    });

    const { host } = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" }],
    });
    await flush();

    expect(tang7Calls).toHaveLength(1);
    expect(patchCalls).toHaveLength(0);
    expect(host.querySelector('[data-test="bkt7-item-0"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-saved-badge"]')).toBeNull();
    const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
    expect(soulmateKeys).toEqual([]);
  });

  it("đổi selfProfile/companions từ bộ A sang bộ B (đang fetch pending) → xóa sạch dữ liệu cũ ngay (Bee 47, P3 #2)", async () => {
    let resolveB;
    const pendingB = new Promise((resolve) => {
      resolveB = resolve;
    });

    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation((_url, opts) => {
      const body = JSON.parse(opts.body);
      if (body.self_profile?.birth_datetime_local === "1988-03-12T06:15:00") {
        return Promise.resolve(
          makeResponse({
            jsonImpl: async () => ({
              ...SAMPLE_SUMMARY,
              reference_year: 2027,
              reference_year_can_chi: "Đinh Mùi",
              overall_note: "Bản hồ sơ A cần bị xóa khi đổi sang B.",
            }),
          }),
        );
      }
      return pendingB;
    });

    const { defineComponent, h, reactive } = await import("vue");
    const reactiveProps = reactive({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" }],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(
      defineComponent({
        render() {
          return h(BuKhuyetTang7Card, { ...reactiveProps });
        },
      }),
    );
    app.mount(host);
    mountedApps.push({ app, host });

    await flush();
    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(host.querySelector('[data-test="bkt7-item-0"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-year-badge"]').textContent).toContain("Đinh Mùi 2027");
    expect(host.querySelector('[data-test="bkt7-overall-note"]').textContent).toContain("Bản hồ sơ A");

    // Đổi sang bộ B đang pending → xóa sạch item, yearBadge và overallNote cũ ngay lập tức
    reactiveProps.selfProfile = { birth_datetime_local: "1991-09-20T08:00:00", gender: "nữ" };
    reactiveProps.companions = [{ relation: "partner", birth_datetime_local: "1989-11-05T10:30:00", gender: "nam" }];
    await flush(2);

    expect(fetchSpy).toHaveBeenCalledTimes(2);
    expect(host.querySelector('[data-test="bkt7-loading"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-item-0"]')).toBeNull();
    expect(host.querySelector('[data-test="bkt7-year-badge"]')).toBeNull();
    expect(host.querySelector('[data-test="bkt7-overall-note"]')).toBeNull();
    expect(host.textContent).not.toContain("Bản hồ sơ A");

    resolveB(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_SUMMARY,
          reference_year: 2028,
          reference_year_can_chi: "Mậu Thân",
          overall_note: "Bản hồ sơ B mới nạp xong.",
        }),
      }),
    );
    await flush();
    expect(host.querySelector('[data-test="bkt7-loading"]')).toBeNull();
    expect(host.querySelector('[data-test="bkt7-item-0"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-year-badge"]').textContent).toContain("Mậu Thân 2028");
    expect(host.querySelector('[data-test="bkt7-overall-note"]').textContent).toContain("Bản hồ sơ B mới nạp xong.");
    expect(host.textContent).not.toContain("Bản hồ sơ A");
  });

  it("đổi activePerson.id từ '' sang số 88 (normalizedItems.length không đổi) → tự gọi PATCH circle (Bee 47, P3 #3)", async () => {
    currentUser.value = { user_id: "u_bee47_pid" };
    sessionToken.value = "tok_bee47_pid";
    apiPersons.value = [
      { id: "", person_key: "self", relationship: "self", layers: {} },
    ];
    apiActivePersonKey.value = "self";

    const patchCalls = [];
    const tang7Calls = [];
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url, opts = {}) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/88/layer")) {
        patchCalls.push({ url: s, opts });
        return makeResponse({
          ok: true,
          status: 200,
          jsonImpl: async () => ({ layers: { circle: { count: 3 } } }),
        });
      }
      if (s.includes("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7Calls.push({ url: s, opts });
        return makeResponse({ jsonImpl: async () => SAMPLE_SUMMARY });
      }
      return makeResponse({ ok: false, status: 500 });
    });

    const { host } = mountCard({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam" },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ" }],
    });
    await flush();

    expect(tang7Calls).toHaveLength(1);
    expect(host.querySelectorAll('[data-test^="bkt7-item-"]')).toHaveLength(3);
    expect(patchCalls).toHaveLength(0);
    expect(host.querySelector('[data-test="bkt7-saved-badge"]')).toBeNull();

    // Khi id số mới nạp xong từ "" sang 88 (normalizedItems.length vẫn là 3)
    apiPersons.value = [
      { id: 88, person_key: "self", relationship: "self", layers: {} },
    ];
    await flush();

    expect(tang7Calls).toHaveLength(1);
    expect(patchCalls).toHaveLength(1);
    expect(patchCalls[0].url).toBe("/api/auth/my/persons/88/layer");
    expect(patchCalls[0].opts.method).toBe("PATCH");
    expect(patchCalls[0].opts.headers["X-Session-Token"]).toBe("tok_bee47_pid");
    expect(JSON.parse(patchCalls[0].opts.body)).toEqual({
      layer: "circle",
      data: { count: 3 },
    });
    expect(host.querySelector('[data-test="bkt7-saved-badge"]')?.textContent).toContain("✓ Đã lưu vào hồ sơ");
  });

  it("đổi birth_longitude (kể cả 0°) hoặc birth_province trên selfProfile/companions → xóa fetchedSummary cũ và refetch sạch (Bee 59)", async () => {
    const sentBodies = [];
    let resolveZero;
    const pendingZero = new Promise((resolve) => {
      resolveZero = resolve;
    });

    vi.spyOn(globalThis, "fetch").mockImplementation((_url, opts) => {
      const body = JSON.parse(opts.body || "{}");
      sentBodies.push(body);
      if (body.self_profile?.birth_longitude === 0) return pendingZero;
      return Promise.resolve(
        makeResponse({
          jsonImpl: async () => ({
            ...SAMPLE_SUMMARY,
            overall_note: `Tổng hợp kinh độ ${body.self_profile?.birth_longitude}.`,
          }),
        }),
      );
    });

    const { defineComponent, h, reactive } = await import("vue");
    const state = reactive({
      selfProfile: { birth_datetime_local: "1988-03-12T06:15:00", gender: "nam", birth_province: "Hà Nội", birth_longitude: 105.85 },
      companions: [{ relation: "spouse", birth_datetime_local: "1992-07-24T14:30:00", gender: "nữ", birth_longitude: 103.02 }],
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(defineComponent({ render: () => h(BuKhuyetTang7Card, { ...state }) }));
    app.mount(host);
    mountedApps.push({ app, host });

    await flush();
    expect(sentBodies).toHaveLength(1);
    expect(sentBodies[0].self_profile.birth_longitude).toBe(105.85);
    expect(sentBodies[0].companions[0].birth_longitude).toBe(103.02);
    expect(host.querySelector('[data-test="bkt7-overall-note"]')?.textContent).toContain("105.85");

    // Đổi sang 0° → xóa ngay note cũ và gửi đúng số 0
    state.selfProfile = { ...state.selfProfile, birth_province: "London", birth_longitude: 0 };
    state.companions = [{ ...state.companions[0], birth_longitude: 0 }];
    await flush(2);
    expect(sentBodies).toHaveLength(2);
    expect(sentBodies[1].self_profile.birth_longitude).toBe(0);
    expect(sentBodies[1].companions[0].birth_longitude).toBe(0);
    expect(host.querySelector('[data-test="bkt7-loading"]')).not.toBeNull();
    expect(host.querySelector('[data-test="bkt7-overall-note"]')).toBeNull();

    resolveZero(
      makeResponse({
        jsonImpl: async () => ({
          ...SAMPLE_SUMMARY,
          overall_note: "Tổng hợp kinh độ 0.",
        }),
      }),
    );
    await flush();
    expect(host.querySelector('[data-test="bkt7-overall-note"]')?.textContent).toContain("Tổng hợp kinh độ 0.");
  });

  it("tuân thủ tuyệt đối chuẩn 0062/0063: token --read-*, 0 màu thô, 0 tím AI, 0 !important, 0 new RegExp, 0 v-html, 0 mã thô/CJK", () => {
    const src = fs.readFileSync(path.join(__dirname, "BuKhuyetTang7Card.vue"), "utf8");
    expect(src).not.toMatch(/#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(/);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(src).not.toContain("!important");
    expect(src).not.toContain("v-html");
    expect(src).not.toContain("new RegExp(");
    expect(src).not.toContain("localStorage");
    expect(src).not.toContain("sessionStorage");
    expect(src).not.toContain("PUBLIC_DOMAIN");
    expect(src).not.toContain("urn:yi:");
    expect(src).not.toMatch(/\bSP_[A-Z0-9_]+/);
    expect(src).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);
    expect(src).not.toMatch(/<input|<textarea|<select/i);
    expect(src.toLowerCase()).not.toMatch(/(?:^|[^\p{L}\p{N}_])xu(?:[^\p{L}\p{N}_]|$)|bảng giá|thanh toán/iu);

    const vars = [...src.matchAll(/var\(\s*(--[a-z0-9-]+)/gi)].map((m) => m[1]);
    expect(vars.length).toBeGreaterThan(20);
    for (const v of vars) {
      expect(v.startsWith("--read-"), `Chỉ được dùng token --read-*, gặp ${v}`).toBe(true);
    }
  });

  it("Ca 410: 0 rule CSS font-size dưới 12px / 0.75rem trong BuKhuyetTang7Card.vue", () => {
    const src = fs.readFileSync(path.join(__dirname, "BuKhuyetTang7Card.vue"), "utf8");
    const styleIdx = src.indexOf("<style");
    const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
    const hits = [];
    for (const m of style.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em)$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em)\s*\*\s*var\([^)]+\)\s*\)$/i);
      const mm = plain || scaled;
      if (!mm) continue;
      const px = mm[2].toLowerCase() === "px" ? Number(mm[1]) : Number(mm[1]) * 16;
      if (px < 12) hits.push(raw);
    }
    expect(hits).toEqual([]);
  });
});
