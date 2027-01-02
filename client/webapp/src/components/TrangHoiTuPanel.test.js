import { afterEach, beforeEach, expect, it, vi } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";

let app, host, calls;
const { mockPerson, mockAuth } = vi.hoisted(() => ({
  mockPerson: { current: null },
  mockAuth: { current: null },
}));

const MOCK_REPORT = {
  schema_version: "2.0.0",
  case_label: "ho_so_tham_chieu",
  zero_pii: true,
  snapshot_digest: "abc123def456",
  latency_ms: 142.5,
  adr0042_note: null,
  active_convention: {
    is_early_zi_window: true,
    requested: "auto",
    selected: "early",
    la_a_summary: { convention: "early", label: "Lá A" },
    la_b_summary: { convention: "late", label: "Lá B" },
    note_vi: "Giờ sinh nằm trong khung Dạ Tý (23:00–23:59).",
  },
  overview: {
    schools_count: 8,
    schools_included: ["bat_tu", "tu_vi", "ha_lac", "thiet_ban", "than_so", "hoang_cuc", "dong_y_van_khi", "phong_thuy"],
    concordance_pct: 75.0,
    dominant_tempo_vi: "Nhịp cân bằng — ưu tiên giữ đà ổn định.",
    resonant_elements: ["Thủy"],
    axes_active: ["t_0", "t_now"],
  },
  domains: {
    su_nghiep: {
      title_vi: "Sự nghiệp & định hướng",
      target_tab: "bat-tu",
      agreeing_schools: ["bat_tu", "tu_vi", "hoang_cuc"],
      summary_vi: "Trụ ngày ổn định, giữ đà dài hạn.",
      citations: [
        {
          card_id: "BT-01",
          school: "bat_tu",
          cts_urn: "urn:yi:bat-tu:01",
          epistemic_tier: "TIER_B_MEASURED_CORPUS",
          statement_vi: "Giữ gốc vững trước khi phát.",
          is_reversed: false,
        },
      ],
    },
    tai_chinh: {
      title_vi: "Tài chính & nguồn lực",
      target_tab: "tu-vi",
      agreeing_schools: ["tu_vi", "ha_lac"],
      summary_vi: "Cung Tài cân bằng.",
      citations: [],
    },
    tinh_cam_gia_dao: {
      title_vi: "Tình cảm & gia đạo",
      target_tab: "gieo-duyen",
      agreeing_schools: ["tu_vi", "thiet_ban"],
      summary_vi: "Giao tiếp minh bạch.",
      citations: [],
    },
    suc_khoe: {
      title_vi: "Sức khỏe & nhịp năng lượng",
      target_tab: "health",
      agreeing_schools: ["dong_y_van_khi", "bat_tu"],
      summary_vi: "Giữ nhịp ngủ đều.",
      citations: [],
    },
    thoi_diem_phuong_vi: {
      title_vi: "Thời điểm & phương vị",
      target_tab: "phong-thuy",
      agreeing_schools: ["phong_thuy"],
      summary_vi: "Chọn ngày thuận theo lịch.",
      citations: [],
    },
  },
  divergences: [
    {
      chu_de: "Quy ước giờ Dạ Tý (23:00–23:59)",
      goc_nhin_a: "Lá A: sang ngày mới",
      goc_nhin_b: "Lá B: giữ ngày gốc",
      ly_do: "Cổ thư có hai quy ước cắt ngày.",
      cach_dung: "Đổi qua lại công tắc 早/晚子 để đối chiếu.",
    },
  ],
  actions: [
    { so: 1, can_cu_phai: "Bát Tự", viec_nen_lam: "Giữ nhịp làm việc sâu.", viec_nen_tranh: "Tránh ôm dồn." },
    { so: 2, can_cu_phai: "Tử Vi", viec_nen_lam: "Chốt mục tiêu quý.", viec_nen_tranh: "Tránh suy diễn đơn lẻ." },
    { so: 3, can_cu_phai: "Trạch Nhật", viec_nen_lam: "Ưu tiên ngày thuận.", viec_nen_tranh: "Tránh lo quá mức." },
  ],
  auspicious_windows: [
    { date: "2026-12-31", lunar_label: "23/11 âm", can_chi_day: "Kỷ Mão", truc: "Khai", hoang_hac: "Thiên Đức", flags_ky: [], owner_note: "Hợp tuổi", score: 84 },
    { date: "2027-01-03", lunar_label: "26/11 âm", can_chi_day: "Nhâm Ngọ", truc: "Thành", hoang_hac: "Ngọc Đường", flags_ky: ["Sát chủ"], owner_note: "", score: 78 },
    { date: "2027-01-06", lunar_label: "29/11 âm", can_chi_day: "Ất Dậu", truc: "Định", hoang_hac: "Thanh Long", flags_ky: [], owner_note: "", score: 75 },
  ],
  ung_nghiem_saved: [],
  school_details: { bat_tu: { summary_vi: "Phe mình 45%" } },
  errors_by_school: {},
  paradigm_guard: "Đọc đồng dạng 12 môn để đối chiếu cấu trúc — không phán định định mệnh.",
};

vi.mock("../stores/userDataStore.js", async () => {
  const { computed, ref } = await import("vue");
  const holder = ref({ person_key: "self", display_name: "Ca 23:30", birth_datetime_local: "1988-06-05T23:30:00", gender: "nam", timezone: "Asia/Ho_Chi_Minh" });
  mockPerson.current = holder;
  return {
    activePerson: holder,
    persons: computed(() => (holder.value ? [holder.value] : [])),
    personLabel: (p) => p?.display_name || p?.person_key || "Bản thân",
  };
});
vi.mock("../stores/authStore.js", async () => {
  const { ref } = await import("vue");
  const auth = ref(true);
  mockAuth.current = auth;
  return {
    currentUser: ref({ user_id: 1, display_name: "Test User" }),
    sessionToken: ref("tok-test"),
    isAuthenticated: auth,
  };
});
vi.mock("./ActivePersonBar.vue", () => ({
  default: { template: "<div class='mock-person-bar'></div>" },
}));
vi.mock("./GioDongHo.vue", () => ({
  default: { props: ["sinh", "chiNho"], template: "<div class='mock-gio-dong-ho'></div>" },
}));

const tra = (data, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(data) });
const flush = async () => { for (let i = 0; i < 6; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };

beforeEach(() => {
  calls = [];
  if (mockPerson.current) {
    mockPerson.current.value = { person_key: "self", display_name: "Ca 23:30", birth_datetime_local: "1988-06-05T23:30:00", gender: "nam", timezone: "Asia/Ho_Chi_Minh" };
  }
  if (mockAuth.current) mockAuth.current.value = true;
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).includes("/ung-nghiem")) {
      return tra({ status: "ok", saved: { id: "uj_1", domain: "su_nghiep", outcome: "dung", created_at_utc: "2026-12-30T00:00:00+00:00" } });
    }
    return tra(MOCK_REPORT);
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: TrangHoiTuPanel } = await import("./TrangHoiTuPanel.vue");
  const opened = [];
  app = createApp(TrangHoiTuPanel, { onOpenPage: (tab) => opened.push(tab) });
  app.mount(host);
  await flush();
  return opened;
}

it("dựng đủ 5 khối đúng schema v2.0.0: 3 trục SVG, 5 mặt, trích cổ tịch, phân xử/3 đòn bẩy/3 ngày & thuần Việt", async () => {
  const opened = await mountPanel();
  expect(host.textContent).toContain("Trang Hội Tụ 12 Môn");
  expect(host.textContent).toContain("75%");
  expect(host.textContent).toContain("8 môn tham gia");
  expect(host.textContent).not.toContain("早/晚子");
  expect(host.textContent).toContain("Tý sớm / Tý muộn");
  expect(Array.from(host.querySelectorAll(".ht-code")).map((el) => el.textContent.trim())).toEqual(["Gốc", "Hỏi", "Nay"]);
  expect(host.textContent).toContain("trục câu hỏi");
  for (const bad of ["t_0", "t_q", "t_n", "t₀", "TRỤC T_Q", "ADR-0042"]) {
    expect(host.textContent).not.toContain(bad);
  }
  expect(host.querySelectorAll(".ht-gauge").length).toBe(3);
  expect(host.querySelectorAll(".ht-facet-card").length).toBe(5);
  expect(host.querySelectorAll(".ht-lever-item").length).toBe(3);
  expect(host.querySelectorAll(".ht-day-card").length).toBe(3);
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

  host.querySelector(".ht-cite-toggle").click();
  await flush();
  expect(host.textContent).toContain("Giữ gốc vững trước khi phát.");
  expect(host.textContent).toContain("Đo kiểm trên kho cổ thư");
  expect(host.textContent).not.toContain("TIER_B_MEASURED_CORPUS");

  host.querySelector(".ht-inline-jump").click();
  await flush();
  expect(opened).toContain("bat-tu");

  const src = fs.readFileSync(path.resolve(__dirname, "TrangHoiTuPanel.vue"), "utf8");
  expect(src).toContain("lib/dongHo.js");
  expect(src).toContain("@media print");
  expect(src).not.toMatch(/--read-ink|--read-card-bg|\bv-html\s*=/);
});

it("chuyển Song Lá Dạ Tý (early <-> late), lọc mặt đời sống và gửi dấu ấn ứng nghiệm 1 chạm", async () => {
  await mountPanel();
  const ziBtns = host.querySelectorAll(".ht-zi-btn");
  expect(ziBtns.length).toBe(2);
  ziBtns[1].click();
  await flush();
  const lateCall = calls.filter(([u]) => u === "/api/cross-paradigm/trang-hoi-tu").at(-1);
  expect(lateCall?.[1]?.zi_convention).toBe("late");
  expect(lateCall?.[1]?.person_key).toBe("self");

  const chips = host.querySelectorAll(".ht-facet-chip");
  chips[1].click();
  await flush();
  expect(host.querySelectorAll(".ht-facet-card").length).toBe(1);

  const fbBtns = host.querySelectorAll(".ht-fb-btn");
  fbBtns[0].click();
  await flush();
  const fbCall = calls.find(([u]) => u === "/api/cross-paradigm/trang-hoi-tu/ung-nghiem");
  expect(fbCall?.[1]?.outcome).toBe("dung");
  expect(fbCall?.[1]?.domain).toBe("su_nghiep");
  expect(host.textContent).toContain("Đã lưu dấu ấn ứng nghiệm");
});

it("reset ziConvention về auto khi đổi hồ sơ 23:30 -> ban ngày và tự tải lại khi đổi múi giờ", async () => {
  await mountPanel();
  host.querySelectorAll(".ht-zi-btn")[1].click();
  await flush();
  expect(calls.filter(([u]) => u === "/api/cross-paradigm/trang-hoi-tu").at(-1)?.[1]?.zi_convention).toBe("late");

  const prevCount = calls.length;
  mockPerson.current.value = { person_key: "day1", display_name: "Ca sáng", birth_datetime_local: "1990-05-10T09:30:00", gender: "nữ", timezone: "Asia/Ho_Chi_Minh" };
  await flush();
  const afterSwitch = calls.slice(prevCount).filter(([u]) => u === "/api/cross-paradigm/trang-hoi-tu");
  expect(afterSwitch.length).toBe(1);
  expect(afterSwitch[0][1].zi_convention).toBe("auto");

  // Đổi timezone (đồng hồ 1943–1975) tự gọi lại API
  const beforeTz = calls.length;
  mockPerson.current.value = { ...mockPerson.current.value, timezone: "Etc/GMT-8" };
  await flush();
  const afterTz = calls.slice(beforeTz).filter(([u]) => u === "/api/cross-paradigm/trang-hoi-tu");
  expect(afterTz.length).toBe(1);
  expect(afterTz[0][1].timezone).toBe("Etc/GMT-8");
});

it("xử lý chuẩn 503 (cầu dao kiểm định), 422 mảng, cảnh báo hướng cửa và hoàn tác lỗi 403 khi gửi dấu ấn", async () => {
  // 1) 503 khi cầu dao YI_TRANG_HOI_TU_API_ENABLED đang OFF
  vi.stubGlobal("fetch", vi.fn(() => tra({ detail: "Đang chạy kiểm định phản biện trước khi mở chính thức." }, false, 503)));
  await mountPanel();
  expect(host.querySelector(".ht-pending-gate")).not.toBeNull();
  expect(host.textContent).toContain("Đang chạy kiểm định phản biện");
  app.unmount();
  host.remove();

  // 2) 422 dạng mảng Pydantic
  vi.stubGlobal("fetch", vi.fn(() => tra({ detail: [{ loc: ["body", "facing_deg"], msg: "phải nhỏ hơn 360" }] }, false, 422)));
  await mountPanel();
  expect(host.querySelector(".ht-error").textContent).toContain("facing_deg: phải nhỏ hơn 360");
  app.unmount();
  host.remove();

  // 3) Hướng cửa sai + guest không gọi POST /ung-nghiem + 403 rollback class .active
  mockAuth.current.value = false;
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).includes("/ung-nghiem")) return tra({ detail: "Cần đăng nhập" }, false, 403);
    return tra(MOCK_REPORT);
  }));
  await mountPanel();
  const degInput = host.querySelector(".ht-input-deg");
  degInput.value = "400";
  degInput.dispatchEvent(new Event("input"));
  host.querySelector(".ht-run-btn").click();
  await flush();
  expect(host.querySelector(".ht-facing-warn")).not.toBeNull();

  // Guest bấm phản hồi -> không gọi POST
  const beforeFb = calls.filter(([u]) => u.includes("/ung-nghiem")).length;
  host.querySelectorAll(".ht-fb-btn")[0].click();
  await flush();
  expect(calls.filter(([u]) => u.includes("/ung-nghiem")).length).toBe(beforeFb);
  expect(host.textContent).toContain("Đăng nhập để lưu dài hạn");

  // Đã đăng nhập nhưng server trả 403 -> hoàn tác trạng thái active
  mockAuth.current.value = true;
  host.querySelectorAll(".ht-fb-btn")[0].click();
  await flush();
  expect(host.querySelectorAll(".ht-fb-btn")[0].classList.contains("active")).toBe(false);
  expect(host.textContent).toContain("Đăng nhập để lưu dài hạn");
});

it("gỡ tiền tố ADR-0042: nếu phản hồi cũ gửi về và đổi sang nhãn thuần Việt", async () => {
  vi.stubGlobal("fetch", vi.fn(() => tra({
    ...MOCK_REPORT,
    adr0042_note: "ADR-0042: lực nâng đỡ đạt 84.5% (>= 80%).",
  })));
  await mountPanel();
  expect(host.querySelector(".ht-adr-note")?.textContent).toContain("Lưu ý đối chiếu: lực nâng đỡ đạt 84.5%");
  expect(host.textContent).not.toContain("ADR-0042");
});

it("decisions/0052: Tầng 1 mở sẵn đời thường (0 Hán Việt nghề/0 %/0 câu máy chủ), Tầng 2 và Tầng 3 mặc định đóng", async () => {
  vi.stubGlobal("fetch", vi.fn(() => tra({
    ...MOCK_REPORT,
    adr0042_note: "ADR-0042: lực nâng đỡ đạt 84.5% (>= 80%).",
    domains: {
      ...MOCK_REPORT.domains,
      su_nghiep: {
        ...MOCK_REPORT.domains.su_nghiep,
        summary_vi: "Trụ ngày ổn định; KHÔNG tự ý đổi dụng thần đã tính của máy chủ.",
        citations: [
          {
            card_id: "BT-01",
            school: "bat_tu",
            cts_urn: "urn:yi:bat-tu:01",
            epistemic_tier: "TIER_B_MEASURED_CORPUS",
            statement_vi: "Giữ gốc vững trước khi phát. Khi chạm biên ngoại lệ, KHÔNG tự ý đổi dụng thần đã tính của máy chủ.",
            is_reversed: false,
          },
        ],
      },
    },
  })));
  await mountPanel();

  const tier1Text = Array.from(host.querySelectorAll('[data-tier="1"]'))
    .map((el) => {
      const clone = el.cloneNode(true);
      clone.querySelectorAll('[data-tier="3"]').forEach((n) => n.remove());
      return clone.textContent;
    })
    .join(" ");
  expect(tier1Text).toContain("Thời điểm này hợp giữ nhịp ổn định");
  expect(tier1Text).toContain("1 · Nhịp thực tế lúc này");
  expect(tier1Text).toContain("2 · Chỗ dễ căng hoặc vấp");
  expect(tier1Text).toContain("3 · Một việc làm ngay");
  expect(tier1Text).toContain("31/12/2026");

  for (const banned of [
    "Trụ ngày",
    "Cung Tài",
    "Kiêu Thần",
    "Thực Thần",
    "Dụng Thần",
    "75%",
    "84.5%",
    "lực nâng đỡ",
    "KHÔNG tự ý đổi dụng thần",
    "máy chủ",
    "ADR-0042",
    "Giữ gốc vững trước khi phát",
  ]) {
    expect(tier1Text).not.toContain(banned);
  }

  // Tầng 1 chỉ hiện plain summary, KHÔNG bung nguyên văn citations khi chưa bấm
  const citeBox = host.querySelector(".ht-cite-box");
  expect(citeBox?.style?.display).toBe("none");

  // Tầng 2 mặc định ĐÓNG
  const tier2 = host.querySelector("details.ht-tier2-details");
  expect(tier2).not.toBeNull();
  expect(tier2.hasAttribute("open")).toBe(false);

  // Mở Tầng 3 citations cũng không còn câu nhắc máy chủ hoặc dấu câu thừa
  host.querySelector(".ht-cite-toggle").click();
  await flush();
  const citeText = host.querySelector(".ht-cite-box").textContent;
  expect(citeText).toContain("Giữ gốc vững trước khi phát");
  expect(citeText).toContain("Trụ ngày ổn định");
  expect(citeText).not.toContain("KHÔNG tự ý đổi dụng thần");
  expect(citeText).not.toContain("máy chủ");
  expect(citeText).not.toContain("ổn định;");
  app.unmount();
  host.remove();

  // Kiểm nhánh fallback can_boi_duong & lọc plain_overview cũ
  vi.stubGlobal("fetch", vi.fn(() => tra({
    ...MOCK_REPORT,
    overview: {
      ...MOCK_REPORT.overview,
      dominant_tempo_vi: "Nhịp bồi dưỡng — ưu tiên củng cố nền tảng, nghỉ ngơi và giảm quá tải.",
    },
  })));
  await mountPanel();
  const bdText = host.querySelector(".ht-tier1-hero").textContent;
  expect(bdText).toContain("bồi dưỡng nền tảng và giảm tải");
});

it("decisions/0054 & 0053 Vòng 2: hiện thẻ 'Hình ảnh dễ liên tưởng' + Nội tâm sâu & Cửa sáng hành động (0 ẩn dụ phong kiến)", async () => {
  await mountPanel();
  const imgCard = host.querySelector('[data-test="ht-imagery-card"]');
  expect(imgCard).not.toBeNull();
  expect(imgCard.textContent).toContain("Hình ảnh dễ liên tưởng");
  expect(imgCard.textContent).toContain("dòng sông chảy êm");
  expect(imgCard.textContent).toContain("đài kiểm soát");

  const depth = host.querySelector('[data-test="ht-depth-grid"]');
  expect(depth).not.toBeNull();
  expect(depth.textContent).toContain("Nội tâm sâu");
  expect(depth.textContent).toContain("Cửa sáng hành động");
  expect(depth.textContent).toContain("31/12/2026");

  const tier1Text = host.querySelector(".ht-tier1-hero").textContent.toLowerCase();
  for (const bad of ["hàn nho", "tể phụ", "bách quan", "triều củng", "thê thiếp", "quan phủ", "kiêu thần", "dụng thần", "máy chủ", "%"]) {
    expect(tier1Text).not.toContain(bad);
  }
  app.unmount();
  host.remove();

  // Kiểm nối nhan_tuong_doi_chieu_15s (#1372) & an toàn khi axes_active / date kiểu lạ
  vi.stubGlobal("fetch", vi.fn(() => tra({
    ...MOCK_REPORT,
    overview: {
      ...MOCK_REPORT.overview,
      axes_active: { invalid: true },
      concordance_tied: true,
      nhan_tuong_doi_chieu_15s: {
        tieu_de_15s: "Đối chiếu hôm nay với nền ban đầu",
        nhan_trang_thai_vi: "Đang làm sáng rõ",
        mot_cau_doi_chieu_15s: "Ánh mắt và giọng nói hôm nay giữ nhịp vững.",
        mot_viec_hom_nay_vi: "Ngủ sớm hơn nửa tiếng tối nay.",
      },
    },
    auspicious_windows: [{ date: { y: 2027 } }],
    school_details: { bat_tu: { adr0042_extreme: true } },
  })));
  await mountPanel();
  const bridge = host.querySelector('[data-test="ht-nt-bridge"]');
  expect(bridge).not.toBeNull();
  expect(bridge.textContent).toContain("Ánh mắt và giọng nói hôm nay giữ nhịp vững.");
  expect(host.querySelector('[data-test="ht-imagery-card"]').textContent).toContain("thủy điện cao áp");
  expect(host.querySelector('[data-test="ht-imagery-card"]').textContent).toContain("hai bản đồ song song");
  expect(host.textContent).not.toContain("[object Object]");
});

it("hiển thị 2–3 Định Lý Gốc Trung Đạo vận hành trên lá số bên trong Tầng 2 (mặc định đóng)", async () => {
  vi.stubGlobal("fetch", vi.fn(() => tra({
    ...MOCK_REPORT,
    dinh_ly_van_hanh: [
      {
        id: "bat_tu_dung_than",
        mon: "Bát Tự",
        ten: "Đúng điểm đỡ giúp bớt gồng",
        ly_do_khop: "Nền lực đang cần nâng đỡ đúng điểm.",
        tom_tat_doi_thuong: "Tựa đúng chỗ sẽ nhẹ sức hơn.",
        tuong_thien_nhien: "Mầm cây có đất tơi.",
        tuong_hien_dai_thuan: "Đúng công cụ làm nhẹ việc.",
        tuong_hien_dai_qua_tai: "Ôm thêm việc khi pin yếu.",
        khe_tinh_thuc: "Hôm nay việc nào đang gồng quá mức?",
      },
      {
        id: "vo_chinh_dieu",
        mon: "Tử Vi",
        ten: "Khoảng trống linh hoạt không phải thiếu gốc",
        ly_do_khop: "Cung chính không có chính tinh cố định.",
      },
    ],
  })));
  await mountPanel();
  const tier2 = host.querySelector('details[data-tier="2"]');
  expect(tier2?.hasAttribute("open")).toBe(false);
  const section = tier2?.querySelector('[data-test="hoi-tu-dinh-ly-van-hanh"]');
  expect(section).not.toBeNull();
  const cards = section.querySelectorAll(".ht-theorem-card");
  expect(cards.length).toBe(2);
  expect(cards[0].textContent).toContain("Bát Tự");
  expect(cards[0].textContent).toContain("Đúng điểm đỡ giúp bớt gồng");
  expect(cards[0].textContent).toContain("Nền lực đang cần nâng đỡ đúng điểm.");
  const more = cards[0].querySelector("details.ht-theorem-more");
  expect(more?.hasAttribute("open")).toBe(false);
  expect(more?.textContent).toContain("Mầm cây có đất tơi.");
});

it("hiện tóm tắt Nhân Tướng tự soi tại máy (0 gửi máy chủ), mở thẳng lại tab cục bộ và cho phép xóa khỏi phiên", async () => {
  const { saveLocalMirrorSummary, clearLocalMirrorSummary, consumeOpenLocalMirrorTab } = await import("../utils/localMirrorBridge.js");
  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T00:00:00.000Z",
    channelsUsed: ["Tướng mặt", "Chỉ tay", "Thanh âm"],
    tier1: {
      headline_vi: "Nhịp hiện tại khá ổn định — chăm nếp sống đều.",
      imagery_nature_vi: "dải mây sáng buổi sớm",
      imagery_modern_vi: "bàn làm việc gọn gàng",
      action_now_vi: "Ngủ sớm hơn 30 phút tối nay.",
    },
    tier2: { summaryVi: "Tam Đình 33–34–33% · Vuông vức" },
    tier3: { habits: ["Ngày 1–2: đón nắng sớm.", "Ngày 3–5: thả lỏng vai."] },
  });
  const opened = await mountPanel();
  const card = host.querySelector('[data-test="ht-local-mirror-bridge"]');
  expect(card).not.toBeNull();
  expect(card.textContent).toContain("0 ảnh gửi máy chủ");
  expect(card.textContent).toContain("Nhịp hiện tại khá ổn định");
  expect(card.textContent).toContain("Tam Đình 33–34–33%");
  expect(card.textContent).toContain("dải mây sáng buổi sớm");
  expect(card.textContent).toContain("bàn làm việc gọn gàng");
  const chips = Array.from(card.querySelectorAll(".ht-bridge-chip")).map((el) => el.textContent.trim());
  expect(chips).toEqual(["Tướng mặt", "Chỉ tay", "Thanh âm"]);
  const habitsDetails = card.querySelector("details.ht-bridge-habits");
  expect(habitsDetails).not.toBeNull();
  expect(habitsDetails.hasAttribute("open")).toBe(false);
  expect(habitsDetails.textContent).toContain("Ngày 3–5: thả lỏng vai.");

  const buttons = Array.from(card.querySelectorAll("button"));
  buttons.find((b) => b.textContent.includes("Mở lại Phòng Tự Soi")).click();
  await flush();
  expect(opened).toContain("nhan-tuong");
  expect(consumeOpenLocalMirrorTab()).toBe(true);
  expect(consumeOpenLocalMirrorTab()).toBe(false);

  buttons.find((b) => b.textContent.includes("Xóa khỏi phiên")).click();
  await flush();
  expect(host.querySelector('[data-test="ht-local-mirror-bridge"]')).toBeNull();
  clearLocalMirrorSummary();
});

it("decisions/0054: hiển thị nút Xuất thẻ ảnh Hội Tụ (PNG) kèm chú thích Zero-PII và vẽ cục bộ khi bấm", async () => {
  const hoiTuCardMod = await import("../utils/hoiTuCardPng.js");
  const spy = vi.spyOn(hoiTuCardMod, "downloadHoiTuCardPng").mockResolvedValue({
    ok: true,
    method: "download",
    filename: "yi-hoi-tu-dinh-mui-2027.png",
  });

  await mountPanel();
  const btn = host.querySelector('[data-test="ht-export-png-btn"]');
  expect(btn).not.toBeNull();
  expect(btn.textContent).toContain("Xuất thẻ ảnh Hội Tụ (PNG)");
  expect(host.textContent).toContain("Vẽ 100% tại máy · Không kèm ngày sinh");

  btn.click();
  await flush();
  expect(spy).toHaveBeenCalledTimes(1);
  const [payload, opts] = spy.mock.calls[0];
  expect(payload.headline_vi).toBeTruthy();
  expect(payload.imagery_vi).toBeTruthy();
  expect(payload.tempo_vi).toBeTruthy();
  expect(payload.action_now_vi).toBeTruthy();
  expect(opts.blockedTerms).toContain("1988-06-05T23:30:00");
  expect(opts.blockedTerms).toContain("05/06/1988");
  expect(opts.blockedTerms).toContain("1988");
  expect(opts.blockedTerms).toContain("23:30");
  expect(opts.blockedTerms).toContain("Ca 23:30");
  const built = hoiTuCardMod.buildHoiTuCardLines(
    {
      ...payload,
      headline_vi: `${payload.headline_vi} (1988, 23:30)`,
    },
    opts,
  );
  const cardText = built.lines.join(" ");
  expect(cardText).not.toContain("1988");
  expect(cardText).not.toContain("23:30");
  expect(host.querySelector(".ht-share-status")?.textContent).toContain("1080×1350");

  const src = fs.readFileSync(path.resolve(__dirname, "TrangHoiTuPanel.vue"), "utf8");
  expect(src).toMatch(/\.ht-share-png-btn\s*\{[^}]*min-height:\s*44px/);
  expect(src).not.toMatch(/transition:\s*all\b/);
  spy.mockRestore();
});

it("P0 user thật: ẩn urn:yi:*, mở BookSourceModal qua yi:open-book-source, và đẩy ký hiệu cổ học khỏi Tầng 1", async () => {
  const openedBooks = [];
  const onBook = (ev) => openedBooks.push(ev.detail);
  window.addEventListener("yi:open-book-source", onBook);
  try {
    vi.stubGlobal("fetch", vi.fn(() => tra({
      ...MOCK_REPORT,
      plain_overview: {
        headline_vi: "Năm 2026 (Kỷ Tỵ·Mậu Thìn): nghiêng thử nghiệm gọn nhẹ, mạch Tụng–Quải tại Tý — đóng khung đúng việc cốt lõi.",
        imagery_vi: "Như giàn dây leo bám khung gỗ mộc — ngày Kỷ Tỵ, giờ Mậu Thìn, mệnh Tý — tựa bảng việc tách lớp chính và phụ.",
        imagery_nature_vi: "giàn dây leo bám khung gỗ mộc",
        imagery_modern_vi: "bảng việc tách lớp chính và phụ",
        tempo_vi: "Năm 2026 (Kỷ Tỵ · Mậu Thìn · đường 8): đổi mới ở quy mô nhỏ có giới hạn; nền thổ mượn mộc, mệnh Tý, Tụng→Quải.",
        tension_vi: "Mạch mộc/thổ (đường 8): dễ mở thêm nhánh mới khi việc cũ chưa chín. Kỷ Tỵ nhắc làm dứt điểm từng mục thay vì nhảy việc.",
        action_now_vi: "Buổi sáng ổn định. Hướng Đoài/Tý quẻ Sư, sau đó họp khách hàng. Mộc·Kỷ Tỵ: viết rõ tiêu chí hoàn tất cho dự án đang chạy. Đường 8 (5/thử nghiệm gọn nhẹ): phân bổ nguồn lực hợp lý. Mốc 07/01/2027 (Thu).",
      },
      domains: {
        ...MOCK_REPORT.domains,
        su_nghiep: {
          ...MOCK_REPORT.domains.su_nghiep,
          plain_summary_vi: "Chắt lọc đầu việc cốt lõi (đổi mới ở quy mô nhỏ có giới hạn, từ Tụng sang Quải, đường 8, mệnh Tý): phân bổ nguồn lực theo tỷ trọng thực.",
          citations: [
            {
              card_id: "BT-URN",
              school: "bat_tu",
              cts_urn: "urn:yi:wikisource:tam-menh-thong-hoi:p2:8786-8819",
              epistemic_tier: "TIER_B_MEASURED_CORPUS",
              statement_vi: "Giữ nhịp bảo dưỡng–tích lũy (đảo dấu trên 18,99% số lá).",
              is_reversed: true,
            },
          ],
        },
        thoi_diem_phuong_vi: {
          ...MOCK_REPORT.domains.thoi_diem_phuong_vi,
          plain_summary_vi: "Ưu tiên giảm đèn gắt ban đêm, hướng Tây Bắc hoặc Đông Bắc — góc Đoài, mệnh Tý (ngày 27/3 âm lịch); Kỷ Tỵ · Mậu Thìn. Mốc 07/01/2027 (Thu).",
        },
      },
      school_details: {
        bat_tu: { day_pillar: "Kỷ Tỵ", hour_pillar: "Mậu Thìn" },
        tu_vi: { menh_branch: "Tý" },
        ha_lac: { tien_thien: "Tụng", hau_thien: "Quải" },
        than_so: { life_path: 8 },
        phong_thuy: { cung_phi: "Đoài" },
        hoang_cuc: { nam_que_vi: "Sư" },
      },
    })));
    await mountPanel();

    const tier1Text = Array.from(host.querySelectorAll('[data-tier="1"]'))
      .map((el) => {
        const clone = el.cloneNode(true);
        clone.querySelectorAll('[data-tier="3"]').forEach((n) => n.remove());
        return clone.textContent;
      })
      .join(" ");
    expect(tier1Text).not.toContain("Tụng–Quải tại Tý");
    expect(tier1Text).not.toContain("Tụng→Quải");
    expect(tier1Text).not.toContain("đường 8");
    expect(tier1Text).not.toContain("Đường 8");
    expect(tier1Text).not.toContain("góc Đoài");
    expect(tier1Text).not.toContain("mệnh Tý");
    expect(tier1Text).not.toContain("uải");
    expect(tier1Text).not.toContain("ngày, giờ");
    expect(tier1Text).not.toContain("urn:yi:");
    expect(tier1Text).not.toContain("18,99%");
    expect(tier1Text).toContain("Buổi sáng ổn định. Sau đó họp khách hàng.");

    const techDetails = host.querySelector("details.ht-tier1-tech");
    expect(techDetails).not.toBeNull();
    expect(techDetails.hasAttribute("open")).toBe(false);
    expect(techDetails.textContent).toContain("Đường đời 8");
    expect(techDetails.textContent).toContain("Cung Đoài");

    host.querySelector(".ht-cite-toggle").click();
    await flush();
    const citeText = host.querySelector(".ht-cite-box").textContent;
    expect(citeText).not.toContain("urn:yi:");
    expect(citeText).not.toContain("18,99%");
    expect(citeText).toContain("Tam Mệnh Thông Hội (phần 2)");

    const bookBtn = host.querySelector(".ht-cite-book-btn");
    expect(bookBtn).not.toBeNull();
    bookBtn.click();
    await flush();
    expect(openedBooks).toEqual([{ bookSlug: "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd", title: "Tam Mệnh Thông Hội (phần 2)" }]);
  } finally {
    window.removeEventListener("yi:open-book-source", onBook);
  }
});

it("hiện thẻ mời 1 chạm Phòng Tự Soi (decisions/0060) khi chưa có tóm tắt, kèm Truy Xuất 3 Lớp và link sách gốc", async () => {
  const { clearLocalMirrorSummary, consumeOpenLocalMirrorTab } = await import("../utils/localMirrorBridge.js");
  clearLocalMirrorSummary();
  const opened = await mountPanel();
  expect(host.querySelector('[data-test="ht-local-mirror-bridge"]')).toBeNull();
  const invite = host.querySelector('[data-test="ht-local-mirror-invite"]');
  expect(invite).not.toBeNull();
  expect(invite.textContent).toContain("Ghép sắc diện & thần khí hôm nay vào lá số gốc");
  expect(invite.textContent).toContain("Không gửi ảnh lên máy chủ");
  expect(invite.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-|Cheirognomy|FACS/);

  const trace = invite.querySelector("details.ht-bridge-trace");
  expect(trace).not.toBeNull();
  expect(trace.hasAttribute("open")).toBe(false);
  expect(trace.textContent).toContain("Dáng vẻ 10%");
  expect(trace.textContent).toContain("Thói quen & lòng thành 40%");
  const links = Array.from(trace.querySelectorAll("a.ht-bridge-pdf-link"));
  expect(links).toHaveLength(3);
  for (const a of links) {
    expect(a.getAttribute("href")).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
    expect(a.getAttribute("target")).toBe("_blank");
    expect(a.getAttribute("rel")).toBe("noopener noreferrer");
  }

  const cta = invite.querySelector('[data-test="ht-local-mirror-invite-btn"]');
  expect(cta).not.toBeNull();
  cta.click();
  await flush();
  expect(opened).toContain("nhan-tuong");
  expect(consumeOpenLocalMirrorTab()).toBe(true);
  expect(consumeOpenLocalMirrorTab()).toBe(false);
  clearLocalMirrorSummary();

  const src = fs.readFileSync(path.resolve(__dirname, "TrangHoiTuPanel.vue"), "utf8");
  expect(src).toMatch(/\.ht-bridge-invite-btn\s*\{[^}]*min-height:\s*44px/);
});

it("decisions/0069: gửi tóm tắt 6 chiều phi định danh lên trang-hoi-tu, hiển thị thẻ 6 chiều × lá số và ẩn sạch khi xóa", async () => {
  const { saveLocalMirrorSummary, clearLocalMirrorSummary, consumeOpenLocalMirrorTab } = await import("../utils/localMirrorBridge.js");
  clearLocalMirrorSummary();
  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T00:00:00.000Z",
    channelsUsed: ["Tướng mặt 3D", "Bàn tay 3D", "Thanh âm"],
    tier1: { headline_vi: "Câu ngắn cũ không nên thay thế thẻ 6 chiều." },
    nhan_tuong_6d: {
      cot_cach_3d: "Tam Đình cân đối 33–34–33%",
      nhan_than_4d: {
        dinh_quang_pct: 90, // ảnh tĩnh -> phải khóa trần 65%
        tang_than_pct: 48,
        thanh_minh_pct: 60,
        hoa_khi_pct: 62,
        input_mode: "single_image_static",
      },
      khi_sac_tiet_khi: { an_duong_bright_pct: 72, solar_term: "Tiểu Hàn", rppg_calm_pct: 68 },
      tay_am_3d: { hand_mode: "vuông vức", finger_ratio_band: "cân bằng", voice_tone_band: "ấm đều" },
      menh_tuong_anchor: "Giữ nếp ngủ đều để sáng nét gốc",
      duong_than_focus: "Bồi trụ Tàng Thần qua giấc ngủ sâu",
    },
  });

  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    return tra({
      ...MOCK_REPORT,
      overview: {
        ...MOCK_REPORT.overview,
        nhan_tuong_status: "included",
        nhan_tuong_doi_chieu_15s: { mot_cau_doi_chieu_15s: "Fallback 1 câu mỏng cũ." },
        nhan_tuong_6d_synthesis: {
          schema: "nhan-tuong-6d-v1",
          zero_media: true,
          zero_llm: true,
          tieu_de_vi: "Đối Chiếu Chân Dung 6 Chiều × Lá Số",
          dimensions_count: 6,
          input_mode: "single_image_static",
          confidence_cap_pct: 65,
          tong_hop_6d_vi: "Đã ghép 6/6 chiều chân dung phi định danh với Tử Vi cung Mệnh Thìn, Bát Tự và Thần Số.",
          duong_than_7_ngay_vi: "Bồi trụ Tàng Thần qua giấc ngủ sâu: ngủ đủ 7–8 giờ.",
          mien_tru_phi_y_te_vi: "Chỉ phục vụ tự soi và dưỡng thần hằng ngày; không thay thế chẩn đoán y khoa.",
          dimensions: [
            { id: "cot_cach_3d", label_vi: "Cốt Cách 3D", has_signal: true, badge_vi: "Tỷ lệ tham chiếu", reading_vi: "Tam Đình cân đối 33–34–33%", cross_ref_vi: "Đối chiếu Tử Vi cung Mệnh Thìn." },
            { id: "nhan_than_4d", label_vi: "Nhãn Thần 4 Trụ", has_signal: true, badge_vi: "Khóa trần 65%", reading_vi: "Định Quang 65% · Tàng Thần 48%", cross_ref_vi: "Đối chiếu Bát Tự.", pillars: [{ key: "dinh_quang", label_vi: "Định Quang", pct: 65 }, { key: "tang_than", label_vi: "Tàng Thần", pct: 48 }] },
            { id: "khi_sac_tiet_khi", label_vi: "Khí Sắc & Tiết Khí", has_signal: true, badge_vi: "Phi y tế", reading_vi: "Tiết khí Tiểu Hàn", cross_ref_vi: "Ghép cùng Bát Tự." },
            { id: "tay_am_3d", label_vi: "Tay & Thanh Âm 3D", has_signal: true, badge_vi: "Phi định danh", reading_vi: "Dáng tay vuông vức", cross_ref_vi: "Đối chiếu Thần Số." },
            { id: "menh_tuong_anchor", label_vi: "Neo Mệnh – Tướng", has_signal: true, badge_vi: "Liên môn", reading_vi: "Giữ nếp ngủ đều", cross_ref_vi: "Kết nối tam giác." },
            { id: "duong_than_focus", label_vi: "Dưỡng Thần 7 Ngày", has_signal: true, badge_vi: "Thực hành nhỏ", reading_vi: "Bồi trụ Tàng Thần", cross_ref_vi: "Ngủ đủ 7–8 giờ." },
          ],
        },
      },
    });
  }));

  const opened = await mountPanel();
  const reqBody = calls.find(([u]) => u === "/api/cross-paradigm/trang-hoi-tu")?.[1];
  expect(reqBody?.nhan_tuong_6d?.nhan_than_4d?.dinh_quang_pct).toBe(65);
  expect(reqBody?.nhan_tuong_6d?.khi_sac_tiet_khi?.an_duong_bright_pct).toBe(65);
  expect(reqBody?.nhan_tuong_6d?.khi_sac_tiet_khi?.rppg_calm_pct).toBeUndefined();
  expect(reqBody?.nhan_tuong_6d?.cot_cach_3d).toBe("Tam Đình cân đối 33–34–33%");

  const card6d = host.querySelector('[data-test="ht-nt-6d-card"]');
  expect(card6d).not.toBeNull();
  expect(card6d.textContent).toContain("Đối Chiếu Chân Dung 6 Chiều × Lá Số");
  expect(card6d.textContent).toContain("Khóa trần 65% (ảnh tĩnh)");
  expect(card6d.textContent).toContain("6/6 chiều phi định danh");
  expect(card6d.querySelectorAll(".ht-nt6d-dim").length).toBe(6);
  expect(host.querySelector('[data-test="ht-nt-bridge"]')).toBeNull();
  expect(host.textContent).not.toContain("Fallback 1 câu mỏng cũ.");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);

  // Bấm xóa khỏi phiên -> ẩn sạch cả thẻ 6D lẫn bridge; nếu nạp lại tóm tắt v1-only cũng KHÔNG lộ thẻ 6D cũ
  const clearBtn = Array.from(host.querySelectorAll('[data-test="ht-local-mirror-bridge"] button'))
    .find((b) => b.textContent.includes("Xóa khỏi phiên"));
  clearBtn.click();
  await flush();
  expect(host.querySelector('[data-test="ht-nt-6d-card"]')).toBeNull();
  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T01:00:00.000Z",
    channelsUsed: ["Tướng mặt"],
    tier1: { headline_vi: "Phiên v1 mới không có 6 chiều." },
  });
  await flush();
  expect(host.querySelector('[data-test="ht-nt-6d-card"]')).toBeNull();
  expect(host.querySelector('[data-test="ht-local-mirror-bridge"]')?.textContent).toContain("Phiên v1 mới không có 6 chiều.");

  // Nạp lại 6D cho hồ sơ A rồi đổi personKey sang B -> phải tự xóa 6D của A & không gửi 6D lên B
  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T02:00:00.000Z",
    channelsUsed: ["Tướng mặt 3D"],
    nhan_tuong_6d: {
      cot_cach_3d: "Cốt cách riêng của hồ sơ A",
      nhan_than_4d: { dinh_quang_pct: 60, input_mode: "single_image_static" },
    },
  });
  await flush();
  expect(host.querySelector('[data-test="ht-nt-6d-card"]')).not.toBeNull();
  const beforeSwitch = calls.length;
  mockPerson.current.value = {
    person_key: "person_b",
    display_name: "Hồ sơ B",
    birth_datetime_local: "1994-03-20T10:15:00",
    gender: "nữ",
    timezone: "Asia/Ho_Chi_Minh",
  };
  await flush();
  const bCalls = calls.slice(beforeSwitch).filter(([u]) => u === "/api/cross-paradigm/trang-hoi-tu");
  expect(bCalls.length).toBeGreaterThanOrEqual(1);
  expect(bCalls.at(-1)?.[1]?.person_key).toBe("person_b");
  expect(bCalls.at(-1)?.[1]?.nhan_tuong_6d).toBeUndefined();
  expect(host.querySelector('[data-test="ht-nt-6d-card"]')).toBeNull();

  const inviteBtn = host.querySelector('[data-test="ht-local-mirror-invite-btn"]');
  expect(inviteBtn).not.toBeNull();
  inviteBtn.click();
  await flush();
  expect(opened).toContain("nhan-tuong");
  expect(consumeOpenLocalMirrorTab()).toBe(true);
  clearLocalMirrorSummary();

  const src = fs.readFileSync(path.resolve(__dirname, "TrangHoiTuPanel.vue"), "utf8");
  const startIdx = src.indexOf(".ht-nt6d-card");
  const endIdx = src.indexOf("/* ── Bản in PDF", startIdx);
  const nt6dBlock = src.slice(startIdx, endIdx > startIdx ? endIdx : undefined);
  expect(nt6dBlock).not.toMatch(/font-size:\s*0?\.[0-6]\d*rem|font-size:\s*(?:[0-9]|1[01])px/);
  expect(nt6dBlock).not.toMatch(/font-size:\s*0?\.7[0-4]\d*rem/);
  expect(nt6dBlock).not.toMatch(/--read-ink|--read-card-bg|transition:\s*all\b/);
  expect(nt6dBlock).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/i);
});

it("decisions/0069 preview cục bộ: fail-closed badge 65% khi thiếu trụ đa khung động và sạch khi chỉ có tiết khí", async () => {
  const { saveLocalMirrorSummary, clearLocalMirrorSummary } = await import("../utils/localMirrorBridge.js");
  clearLocalMirrorSummary();
  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T03:00:00.000Z",
    channelsUsed: ["Khí sắc"],
    nhan_tuong_6d: {
      nhan_than_4d: { input_mode: "multi_frame_dynamic" }, // 0 trụ % -> fail-closed
      khi_sac_tiet_khi: { an_duong_bright_pct: 90, rppg_calm_pct: 80 },
    },
  });
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    return tra({ ...MOCK_REPORT, overview: { ...MOCK_REPORT.overview, nhan_tuong_6d_synthesis: null } });
  }));
  await mountPanel();
  const card = host.querySelector('[data-test="ht-nt-6d-card"]');
  expect(card).not.toBeNull();
  expect(card.textContent).toContain("Phi y tế · Khóa trần 65%");
  expect(card.textContent).toContain("65%");
  expect(card.textContent).not.toContain("90%");
  expect(card.textContent).not.toContain("80%");
  expect(card.textContent).toContain("khi chưa xác nhận đa khung động");

  saveLocalMirrorSummary({
    generatedAt: "2027-01-02T03:01:00.000Z",
    channelsUsed: ["Khí sắc"],
    nhan_tuong_6d: {
      khi_sac_tiet_khi: { solar_term: "Tiểu Hàn" },
    },
  });
  await flush();
  const solarCard = host.querySelector('[data-test="ht-nt-6d-card"]');
  expect(solarCard.textContent).toContain("Tiểu Hàn");
  expect(solarCard.textContent).not.toContain("Khóa trần 65%");
  expect(solarCard.textContent).toContain("khi chưa xác nhận đa khung động");
  clearLocalMirrorSummary();
});

it("Ca 410: 0 rule CSS font-size dưới 12px / 0.75rem (gồm em/pt/calc SCALE_MIN=0.9 và <small>) trong TrangHoiTuPanel.vue", () => {
  const src = fs.readFileSync(path.resolve(__dirname, "TrangHoiTuPanel.vue"), "utf8");
  const styleIdx = src.indexOf("<style");
  const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
  const hits = [];
  for (const m of style.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
    const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
    const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)$/i);
    const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
    const mm = plain || scaled;
    if (!mm) continue;
    const unit = mm[2].toLowerCase();
    const val = Number(mm[1]);
    const basePx = unit === "px" ? val : unit === "pt" ? val * (4 / 3) : val * 16;
    const effPx = scaled ? basePx * 0.9 : basePx;
    if (effPx < 12) hits.push(raw);
  }
  expect(hits).toEqual([]);
  expect(style).toMatch(/\.ht-history-row small\s*\{[^}]*font-size:\s*0\.75rem\s*;/);
  expect(style).toMatch(/\.ht-axis-title small\s*\{[^}]*font-size:\s*0\.76rem\s*;/);
  expect(style).toMatch(/\.ht-code\s*\{[^}]*font-size:\s*0\.75rem\s*;/);
});
