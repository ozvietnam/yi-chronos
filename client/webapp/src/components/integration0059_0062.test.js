/**
 * integration0059_0062.test.js — Kiểm thử tích hợp trọn chuỗi decisions/0059 + 0060 + 0061 + 0062:
 *  1. GlobalBookSourceModal gắn trong App.vue bắt yi:open-book-source (có slug không rời tab; chỉ libSubTab vẫn sang Thư viện).
 *  2. logout() dọn sạch cả 3 tiền tố localStorage (yi.mot-cham.v1:*, yi_soulmate_layers_v1:user:*, yi.soulmate-cadence.deferred.v1:user:*) và cờ pendingOpenSoulmate.
 *  3. UserBadge từ tab khác bấm "🌿 Hồ sơ Tri Kỷ" vẫn đưa App.vue về trang-chu, consumeOpenSoulmateProfile(), cuộn & focus #khay-mot-cham sau khi lá số tải xong.
 *  4. KhayMotCham tách storageKey (u_<uid>_self) khỏi personKey ("self") gửi lên POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem.
 *  5. TrangChu nhúng TriKyContextCard + Tang8BatteryAlertCard (#layer8), TietKhiGreetingCard, và <= 2 InlineStoryBridge (beat_1_name gọi /api/than-so/cast xử lý êm 429; beat_2_career_place gọi PATCH layer khi đăng nhập).
 *  6. TrangHoiTuPanel gắn <= 1 InlineStoryBridge cuối Tầng 1 (beat_1_name khi chưa có tên, beat_3_dilemma_check khi đã có tên) và 0 chữ "xu" / "Hermes" / "LLM".
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("./UniverseCore.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./vutru/VuTruLucNay.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./SkyChartPanel.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));

import App from "../App.vue";
import KhayMotCham from "./KhayMotCham.vue";
import TrangChu from "./TrangChu.vue";
import TrangHoiTuPanel from "./TrangHoiTuPanel.vue";
import {
  consumeOpenSoulmateProfile,
  currentUser,
  logout,
  needsProfileSetup,
  pendingOpenSoulmate,
  sessionToken,
} from "../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../stores/userDataStore.js";
import { resetSoulmateStateForTest } from "../composables/useSoulmateProfile.js";
import { CADENCE_DEFER_KEY } from "../composables/useSoulmateCadence.js";
import { consumeOpenLocalMirrorTab } from "../utils/localMirrorBridge.js";

const CUNG_SAMPLE = [
  { cung: "menh", ten: "Mệnh", noi_ve: "tính cách", chi: "hoi", sao: ["Liêm Trinh"], muon_sao: false, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
  { cung: "tai_bach", ten: "Tài Bạch", noi_ve: "tiền bạc", chi: "ti", sao: ["Tử Vi"], muon_sao: false, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
];

const TOM_TAT_SAMPLE = {
  nam_am: "Canh Ngọ",
  cuc: "Thổ Ngũ Cục",
  bon_the: [
    { ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh", tom_tat: ["Tự chủ, điềm tĩnh."], tu_soi: "?", nguon: ["Toàn Thư"] },
  ],
};

const HOI_TU_MOCK = {
  schema_version: "2.0.0",
  case_label: "ho_so_tham_chieu",
  zero_pii: true,
  snapshot_digest: "digest-int-01",
  latency_ms: 85,
  active_convention: { is_early_zi_window: false, requested: "auto", selected: "early" },
  overview: {
    schools_count: 4,
    schools_included: ["bat_tu", "tu_vi", "ha_lac", "phong_thuy"],
    concordance_pct: 70,
    dominant_tempo_vi: "Nhịp cân bằng.",
    resonant_elements: ["Mộc"],
    axes_active: ["t_0", "t_now"],
  },
  domains: {
    su_nghiep: { title_vi: "Sự nghiệp", target_tab: "bat-tu", agreeing_schools: ["bat_tu"], summary_vi: "Ổn định.", citations: [] },
    tai_chinh: { title_vi: "Tài chính", target_tab: "tu-vi", agreeing_schools: ["tu_vi"], summary_vi: "Giữ nhịp.", citations: [] },
    tinh_cam_gia_dao: { title_vi: "Tình cảm", target_tab: "gieo-duyen", agreeing_schools: ["tu_vi"], summary_vi: "Rõ ràng.", citations: [] },
    suc_khoe: { title_vi: "Sức khỏe", target_tab: "health", agreeing_schools: ["bat_tu"], summary_vi: "Ngủ đều.", citations: [] },
    thoi_diem_phuong_vi: { title_vi: "Thời điểm", target_tab: "phong-thuy", agreeing_schools: ["phong_thuy"], summary_vi: "Thuận ngày.", citations: [] },
  },
  divergences: [],
  actions: [],
  auspicious_windows: [],
  ung_nghiem_saved: [],
};

async function flush(n = 8) {
  for (let i = 0; i < n; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("Tích hợp trọn chuỗi decisions/0059 + 0060 + 0061 + 0062", () => {
  let app, host, calls;

  beforeEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
    resetSoulmateStateForTest();
    document.body.innerHTML = "";
    currentUser.value = null;
    sessionToken.value = null;
    needsProfileSetup.value = false;
    pendingOpenSoulmate.value = false;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    calls = [];
    if (!window.matchMedia) {
      window.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
    }
    window.scrollTo = vi.fn();
    Element.prototype.scrollIntoView = vi.fn();
    host = document.createElement("div");
    document.body.appendChild(host);

    vi.stubGlobal("fetch", vi.fn(async (url, init = {}) => {
      const target = String(url);
      let body = null;
      if (init.body && typeof init.body === "string") {
        try { body = JSON.parse(init.body); } catch { body = init.body; }
      }
      calls.push({ url: target, method: init.method || "GET", body });

      if (target.includes("/api/auth/me")) {
        return new Response(JSON.stringify({ status: "guest" }), { status: 401 });
      }
      if (target.includes("/api/auth/logout")) {
        return new Response(JSON.stringify({ ok: true }), { status: 200 });
      }
      if (target.includes("/api/tu-vi/3-layer/from-birth")) {
        return new Response(JSON.stringify({
          muoi_hai_cung: CUNG_SAMPLE,
          lop_1_chuyen_ve_anh: "## Chuyện\n\nNội dung đối chiếu.",
          la_so_input: { than_palace: "ti" },
          tom_tat_doi_thuong: TOM_TAT_SAMPLE,
        }), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      if (target.includes("/api/cross-paradigm/trang-hoi-tu/ung-nghiem")) {
        return new Response(JSON.stringify({ ok: true, saved: { id: 1, domain: body?.domain || "tong_quan", outcome: body?.outcome || "dung" } }), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      if (target.includes("/api/cross-paradigm/trang-hoi-tu")) {
        return new Response(JSON.stringify(HOI_TU_MOCK), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      if (target.includes("/api/library/restored-books/")) {
        return new Response(JSON.stringify({
          slug: "tu-vi-dau-so-toan-thu",
          title: "Tử Vi Đẩu Số Toàn Thư",
          content_md: "Nguyên văn cổ thư tham chiếu.",
        }), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      if (target.includes("/api/than-so/cast")) {
        return new Response(JSON.stringify({ detail: "Too many requests" }), { status: 429 });
      }
      if (target.includes("/api/auth/my/persons/") && target.endsWith("/layer")) {
        return new Response(JSON.stringify({ ok: true, layers: { [body?.layer]: body?.data } }), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      return new Response(JSON.stringify({}), { status: 200, headers: { "Content-Type": "application/json" } });
    }));
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    pendingOpenSoulmate.value = false;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    vi.unstubAllGlobals();
  });

  it("App.vue gắn GlobalBookSourceModal bắt yi:open-book-source có slug, không đá khỏi tab hiện tại", async () => {
    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    const ev = new CustomEvent("yi:open-book-source", {
      cancelable: true,
      detail: { slug: "tu-vi-dau-so-toan-thu", title: "Tử Vi Đẩu Số Toàn Thư" },
    });
    window.dispatchEvent(ev);
    await flush();

    expect(ev.defaultPrevented).toBe(true);
    expect(ev.detail.handledByModal).toBe(true);
    const dlg = document.body.querySelector('[role="dialog"]');
    expect(dlg).not.toBeNull();
    expect(dlg.textContent).toContain("Nguyên văn cổ thư tham chiếu.");
    // Vẫn đang ở Trang đầu (không nhảy sang Thư viện)
    expect(host.textContent).toContain("Xem lá số của bạn");

    // Yêu cầu chỉ có { libSubTab: "sach" } không kèm slug không bị modal chặn -> chuyển sang Thư viện
    const navEv = new CustomEvent("yi:open-book-source", {
      cancelable: true,
      detail: { libSubTab: "sach" },
    });
    window.dispatchEvent(navEv);
    await flush();
    expect(navEv.defaultPrevented).toBe(false);
    expect(navEv.detail.handledByModal).toBeUndefined();
    expect(host.textContent).toContain("Thư viện sách");
  });

  it("logout() dọn sạch cả 3 tiền tố localStorage và reset pendingOpenSoulmate", async () => {
    window.localStorage.setItem("yi.mot-cham.v1:u_101_self", JSON.stringify({ birthProvince: "Hà Nội" }));
    window.localStorage.setItem("yi.mot-cham.v1:u_202_self", JSON.stringify({ concern: "su_nghiep" }));
    window.localStorage.setItem("yi_soulmate_layers_v1:user:101:self", JSON.stringify({ full_name: { full_birth_name: "An" } }));
    window.sessionStorage.setItem("yi_soulmate_postponed_v1:user:101:self", JSON.stringify(["location"]));
    window.localStorage.setItem(`${CADENCE_DEFER_KEY}:user:101:self`, JSON.stringify(["beat_1_name"]));
    pendingOpenSoulmate.value = true;

    await logout();

    expect(window.localStorage.getItem("yi.mot-cham.v1:u_101_self")).toBeNull();
    expect(window.localStorage.getItem("yi.mot-cham.v1:u_202_self")).toBeNull();
    expect(window.localStorage.getItem("yi_soulmate_layers_v1:user:101:self")).toBeNull();
    expect(window.sessionStorage.getItem("yi_soulmate_postponed_v1:user:101:self")).toBeNull();
    expect(window.localStorage.getItem(`${CADENCE_DEFER_KEY}:user:101:self`)).toBeNull();
    expect(consumeOpenSoulmateProfile()).toBe(false);
  });

  it("UserBadge từ tab khác bấm 🌿 Hồ sơ Tri Kỷ vẫn mở đúng #khay-mot-cham trên TrangChu", async () => {
    currentUser.value = { user_id: 101, email: "an@example.com", display_name: "An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      { person_key: "self", name: "Nguyễn Minh An", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    apiActivePersonKey.value = "self";

    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    // Chuyển sang tab khác (TrangChu unmount)
    window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: "maihoa" }));
    await flush();
    expect(host.querySelector("#khay-mot-cham")).toBeNull();

    Element.prototype.scrollIntoView.mockClear();
    host.querySelector(".ub-pill").click();
    await flush(3);
    host.querySelector(".ub-soulmate").click();
    await flush(12);

    const wrap = host.querySelector("#khay-mot-cham");
    expect(wrap).not.toBeNull();
    expect(pendingOpenSoulmate.value).toBe(false);
    expect(Element.prototype.scrollIntoView).toHaveBeenCalled();
    expect(wrap.contains(document.activeElement)).toBe(true);
  });

  it("KhayMotCham lưu localStorage theo u_101_self nhưng gửi person_key='self' lên POST ung-nghiem", async () => {
    sessionToken.value = "tok-101";
    app = createApp(KhayMotCham, {
      isLoggedIn: true,
      personKey: "self",
      storageKey: "u_101_self",
      activePerson: { person_key: "self", birth_datetime_local: "1990-05-10T08:00:00", gender: "nam" },
    });
    app.mount(host);
    await flush();

    const sel = host.querySelector('[data-test="kmc-province-select"]');
    sel.value = "Đà Nẵng";
    sel.dispatchEvent(new Event("change"));
    await flush();

    expect(window.localStorage.getItem("yi.mot-cham.v1:self")).toBeNull();
    expect(JSON.parse(window.localStorage.getItem("yi.mot-cham.v1:u_101_self") || "{}").birthProvince).toBe("Đà Nẵng");

    host.querySelector('[data-test="kmc-fb-dung"]').click();
    await flush();

    const fbCall = calls.find((c) => c.url.includes("/api/cross-paradigm/trang-hoi-tu/ung-nghiem"));
    expect(fbCall).toBeTruthy();
    expect(fbCall.body.person_key).toBe("self");
    expect(fbCall.body.outcome).toBe("dung");
  });

  it("TrangChu nhúng TriKyContextCard + Tang8BatteryAlertCard, TietKhiGreetingCard và <= 2 InlineStoryBridge (xử lý êm 429)", async () => {
    currentUser.value = { user_id: 101, display_name: "Minh An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      { id: 42, person_key: "self", name: "Nguyễn Minh An", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    apiActivePersonKey.value = "self";

    app = createApp(TrangChu);
    app.mount(host);
    await flush(12);

    // TietKhiGreetingCard nằm gọn trong khu Vận năm 2027
    const tetBanner = host.querySelector('[data-test="tet-2027-banner"]');
    const tkCard = tetBanner?.querySelector('[data-test="tiet-khi-greeting-card"]');
    expect(tkCard).not.toBeNull();
    expect(tkCard.textContent).not.toMatch(/(?:^|[^\p{L}])xu(?:$|[^\p{L}])|Hermes|LLM/iu);

    // TriKyContextCard mở được tầng 8 và nhúng Tang8BatteryAlertCard
    const triKy = host.querySelector('[data-test="tri-ky-context-card"]');
    expect(triKy).not.toBeNull();
    triKy.querySelector('[data-test="tk-postpone-btn"]').click(); // skip first missing ring
    await flush();
    // Mở trực tiếp tầng 8 qua nút "Xem lại / Bổ sung" nếu chưa tới
    const reviewBtn = triKy.querySelector('[data-test="tk-review-btn"]');
    if (reviewBtn) {
      reviewBtn.click();
      await flush();
      triKy.querySelector('[data-test="tk-summary-item-body_mirror"]').click();
      await flush();
    } else {
      for (let i = 0; i < 8 && !triKy.querySelector('[data-test="tang8-battery-card"]'); i += 1) {
        triKy.querySelector('[data-test="tk-postpone-btn"]')?.click();
        await flush();
      }
    }
    expect(triKy.querySelector('[data-test="tang8-battery-card"]')).not.toBeNull();

    // InlineStoryBridge <= 2 thẻ mỗi lượt
    const bridgesWrap = host.querySelector('[data-test="tc-bridges-wrap"]');
    const bridgeEls = bridgesWrap ? bridgesWrap.querySelectorAll("aside.isb-fold") : [];
    expect(bridgeEls.length).toBeGreaterThanOrEqual(1);
    expect(bridgeEls.length).toBeLessThanOrEqual(2);

    // Gửi beat_1_name -> gọi /api/than-so/cast tất định, 429 vẫn lưu an toàn và không crash
    const nameInput = bridgesWrap.querySelector('[data-test="isb-input-birth-name"]');
    expect(nameInput).not.toBeNull();
    nameInput.value = "Nguyễn Minh An";
    nameInput.dispatchEvent(new Event("input"));
    await flush();
    bridgesWrap.querySelector('[data-test="isb-form-name"]').dispatchEvent(new Event("submit", { cancelable: true }));
    await flush(10);

    expect(calls.some((c) => c.url === "/api/than-so/cast" && c.method === "POST")).toBe(true);
    expect(bridgesWrap.textContent).toContain("Tên của bạn đã được lưu");

    // Gửi beat_2_career_place -> PATCH /api/auth/my/persons/self/layer và KHÔNG ghi đè birth_province
    const roleBtn = bridgesWrap.querySelector('[data-test="isb-role-chu_dn"]');
    expect(roleBtn).not.toBeNull();
    roleBtn.click();
    await flush();
    const provSel = bridgesWrap.querySelector('[data-test="isb-province-select"]');
    expect(provSel).not.toBeNull();
    provSel.value = "Hồ Chí Minh";
    provSel.dispatchEvent(new Event("change"));
    await flush();
    bridgesWrap.querySelector('[data-test="isb-submit-career"]').click();
    await flush(10);

    const patchLoc = calls.find(
      (c) => c.url === "/api/auth/my/persons/42/layer" && c.method === "PATCH" && c.body?.layer === "location",
    );
    expect(patchLoc).toBeTruthy();
    expect(patchLoc.body.data.living_city).toBe("Hồ Chí Minh");
    // Không bao giờ gửi /persons/self/layer (backend #2165 yêu cầu person_id: int)
    expect(calls.some((c) => c.url.includes("/persons/self/layer"))).toBe(false);
    // KhayMotCham (birth_province) không bị ghi đè bởi nơi đang sống
    expect(host.querySelector('[data-test="kmc-province-select"]').value).toBe("");
    expect(window.localStorage.getItem("yi.mot-cham.v1:u_101_self")).toBeNull();
  });

  it("P1 + P2: living_city không đè birth_province, openMirror bật cờ local, layer8 giữ chip sau remount, beat_3 trung thực & chặn rỗng", async () => {
    currentUser.value = { user_id: 101, display_name: "Minh An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      {
        id: 42,
        person_key: "self",
        name: "Nguyễn Minh An",
        relationship: "self",
        gender: "nam",
        birth_datetime_local: "1990-05-10T08:00:00",
        birth_province: "Hà Nội",
        timezone: "Asia/Ho_Chi_Minh",
      },
    ];
    apiActivePersonKey.value = "self";
    // Pre-seed layer8 + full_name + career + location theo numeric person_id=42
    window.localStorage.setItem("yi_soulmate_layers_v1:user:101:42", JSON.stringify({
      full_name: { full_birth_name: "Nguyễn Minh An" },
      career: { role: "chu_dn" },
      location: { living_city: "Đà Nẵng", birth_place: "Hà Nội" },
      body_mirror: {
        schema: "nt-layer8-v1",
        sleep_band: "lt6",
        energy_level: "low",
        mirror_present: false,
        battery_status: "hao_pin_lech_nhip",
        battery_pct: 21,
        updated_at: "2027-01-02T00:00:00.000Z",
      },
    }));

    app = createApp(TrangChu);
    app.mount(host);
    await flush(12);

    // P1 + decisions/0064: birth_province đã lưu ("Hà Nội") không bị ghi đè bởi living_city ("Đà Nẵng"), và mục tỉnh sinh được ẩn khỏi KhayMotCham
    const storedLayers = JSON.parse(window.localStorage.getItem("yi_soulmate_layers_v1:user:101:42") || "{}");
    expect(storedLayers.location?.birth_place).toBe("Hà Nội");
    expect(storedLayers.location?.living_city).toBe("Đà Nẵng");
    expect(host.querySelector('[data-test="kmc-province-select"]')).toBeNull();

    // P2 #1: Bấm mở Phòng Tự Soi ở TietKhiGreetingCard -> consumeOpenLocalMirrorTab() === true
    consumeOpenLocalMirrorTab(); // reset
    host.querySelector('[data-test="tiet-khi-greeting-card"] .tkg-cta').click();
    await flush();
    expect(consumeOpenLocalMirrorTab()).toBe(true);

    // P2 #2: Mở Tầng 8 đã lưu qua nút "Xem lại / Bổ sung" trong TriKyContextCard -> chip sleep_band="lt6" & energy_level="low" vẫn sáng
    const triKy = host.querySelector('[data-test="tri-ky-context-card"]');
    for (let i = 0; i < 8 && !triKy.querySelector('[data-test="tk-review-btn"]'); i += 1) {
      triKy.querySelector('[data-test="tk-postpone-btn"]')?.click();
      await flush();
    }
    const reviewBtn = triKy.querySelector('[data-test="tk-review-btn"]');
    expect(reviewBtn).not.toBeNull();
    reviewBtn.click();
    await flush();
    triKy.querySelector('[data-test="tk-summary-item-body_mirror"]').click();
    await flush();
    const t8 = triKy.querySelector('[data-test="tang8-battery-card"]');
    expect(t8).not.toBeNull();
    const pressedLabels = [...t8.querySelectorAll('.t8-chip[aria-pressed="true"]')].map((b) => b.textContent.trim());
    expect(pressedLabels).toEqual(["Dưới 6 giờ", "Đang mệt"]);

    // P2 #4: Gửi beat_3_dilemma_check rỗng -> không đánh dấu xong, báo nhắc chọn
    const bridgesWrap = host.querySelector('[data-test="tc-bridges-wrap"]');
    const b3Submit = bridgesWrap.querySelector('[data-test="isb-submit-dilemma"]');
    expect(b3Submit).not.toBeNull();
    b3Submit.click();
    await flush();
    expect(bridgesWrap.querySelector('[data-test="isb-beat_3_dilemma_check"]')).not.toBeNull();
    expect(bridgesWrap.textContent).toContain("chọn một cảm nhận hoặc mối bận tâm");

    // P2 #5: Chọn "giu_an_toan_tien" + "dung" -> KHÔNG ép sang "ky_hop_dong", gửi domain="tai_chinh"
    bridgesWrap.querySelector('[data-test="isb-concern-giu_an_toan_tien"]').click();
    bridgesWrap.querySelector('[data-test="isb-nod-dung"]').click();
    await flush();
    b3Submit.click();
    await flush(10);

    const dilemmaPatch = calls.find(
      (c) => c.url === "/api/auth/my/persons/42/layer" && c.method === "PATCH" && c.body?.layer === "dilemma",
    );
    expect(dilemmaPatch).toBeTruthy();
    expect(dilemmaPatch.body.data.concern).toBe("giu_an_toan_tien");
    expect(dilemmaPatch.body.data.active_dilemma).toBeUndefined();
    expect(calls.some((c) => c.url.includes("/persons/self/layer"))).toBe(false);

    const fbCall = calls.find((c) => c.url.includes("/api/cross-paradigm/trang-hoi-tu/ung-nghiem"));
    expect(fbCall).toBeTruthy();
    expect(fbCall.body.domain).toBe("tai_chinh");
    expect(fbCall.body.outcome).toBe("dung");
    expect(fbCall.body.person_key).toBe("self");
  });

  it("không gửi /persons/self/layer khi activePerson không có ID số nguyên dương", async () => {
    currentUser.value = { user_id: 101, display_name: "Minh An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      { person_key: "self", name: "Nguyễn Minh An", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    apiActivePersonKey.value = "self";

    app = createApp(TrangChu);
    app.mount(host);
    await flush(12);

    const bridgesWrap = host.querySelector('[data-test="tc-bridges-wrap"]');
    const nameInput = bridgesWrap.querySelector('[data-test="isb-input-birth-name"]');
    expect(nameInput).not.toBeNull();
    nameInput.value = "Nguyễn Minh An";
    nameInput.dispatchEvent(new Event("input"));
    await flush();
    bridgesWrap.querySelector('[data-test="isb-form-name"]').dispatchEvent(new Event("submit", { cancelable: true }));
    await flush(10);

    expect(calls.some((c) => c.url.includes("/api/auth/my/persons/"))).toBe(false);
  });

  it("TrangHoiTuPanel gắn đúng 1 InlineStoryBridge cuối Tầng 1 và 0 chữ xu/Hermes/LLM", async () => {
    currentUser.value = { user_id: 101, display_name: "Minh An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      { id: 42, person_key: "self", display_name: "Khong Co Truong Name", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    apiActivePersonKey.value = "self";

    app = createApp(TrangHoiTuPanel);
    app.mount(host);
    await flush(10);

    const tier1 = host.querySelector('section[data-tier="1"]');
    expect(tier1).not.toBeNull();
    const bridges = tier1.querySelectorAll("aside.isb-fold");
    expect(bridges).toHaveLength(1);
    expect(bridges[0].getAttribute("data-test")).toBe("isb-beat_1_name");
    expect(bridges[0].textContent).not.toMatch(/(?:^|[^\p{L}])xu(?:$|[^\p{L}])|Hermes|LLM/iu);

    // Khi hồ sơ đã có tên -> chuyển sang nhịp beat_3_dilemma_check
    app.unmount();
    apiPersons.value = [
      { id: 42, person_key: "self", name: "Nguyễn Minh An", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    app = createApp(TrangHoiTuPanel);
    app.mount(host);
    await flush(10);

    const bridgesAfter = host.querySelectorAll('section[data-tier="1"] aside.isb-fold');
    expect(bridgesAfter).toHaveLength(1);
    expect(bridgesAfter[0].getAttribute("data-test")).toBe("isb-beat_3_dilemma_check");
    expect(bridgesAfter[0].textContent).not.toMatch(/(?:^|[^\p{L}])xu(?:$|[^\p{L}])|Hermes|LLM/iu);

    // P3 #1: Hoàn tất 1 nhịp (beat_3_dilemma_check) thì ngừng hiện thêm nhịp trong cùng phiên (<= 1)
    bridgesAfter[0].querySelector('[data-test="isb-concern-huong_di_con_cai"]').click();
    bridgesAfter[0].querySelector('[data-test="isb-nod-dung"]').click();
    await flush();
    bridgesAfter[0].querySelector('[data-test="isb-submit-dilemma"]').click();
    await flush(10);
    expect(host.querySelectorAll('section[data-tier="1"] aside.isb-fold')).toHaveLength(0);
    const htDilemmaPatch = calls.filter(
      (c) => c.url === "/api/auth/my/persons/42/layer" && c.method === "PATCH" && c.body?.layer === "dilemma",
    ).at(-1);
    expect(htDilemmaPatch?.body?.data?.concern).toBe("huong_di_con_cai");
    expect(htDilemmaPatch?.body?.data?.active_dilemma).toBeUndefined();
    expect(calls.some((c) => c.url.includes("/persons/self/layer"))).toBe(false);
  });

  it("P1 #2 + P2 #4 V2: onBridgeSubmit đa bước giữ thẻ khi đang chờ/lỗi bước 2 và bỏ qua kết quả cũ khi đổi người", async () => {
    let resolveNumerology = null;
    const origFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, init = {}) => {
      const target = String(url);
      let body = null;
      if (init.body && typeof init.body === "string") {
        try { body = JSON.parse(init.body); } catch { body = init.body; }
      }
      if (target === "/api/than-so/cast") {
        return new Promise((resolve) => {
          resolveNumerology = resolve;
        });
      }
      if (target === "/api/auth/my/persons/42/layer" && body?.layer === "location") {
        return new Response(JSON.stringify({ detail: "boom" }), { status: 500 });
      }
      return origFetch(url, init);
    }));

    currentUser.value = { user_id: 101, display_name: "Minh An", role: "user" };
    sessionToken.value = "tok-101";
    apiPersons.value = [
      { id: 42, person_key: "self", name: "Nguyễn Minh An", relationship: "self", gender: "nam", birth_datetime_local: "1990-05-10T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
      { id: 99, person_key: "other", name: "Trần Khác", relationship: "partner", gender: "nữ", birth_datetime_local: "1992-03-04T09:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    apiActivePersonKey.value = "self";

    app = createApp(TrangChu);
    app.mount(host);
    await flush(12);

    const bridgesWrap = host.querySelector('[data-test="tc-bridges-wrap"]');
    // 1. beat_1_name: PATCH full_name 200 nhưng /api/than-so/cast đang treo -> giữ nguyên thẻ (chưa unmount, chưa hiện isb-confirm)
    const nameInput = bridgesWrap.querySelector('[data-test="isb-input-birth-name"]');
    nameInput.value = "Nguyễn Minh An";
    nameInput.dispatchEvent(new Event("input"));
    await flush();
    bridgesWrap.querySelector('[data-test="isb-form-name"]').dispatchEvent(new Event("submit", { cancelable: true }));
    await flush(6);
    expect(bridgesWrap.querySelector('[data-test="isb-beat_1_name"]')).not.toBeNull();
    expect(bridgesWrap.querySelector('[data-test="isb-confirm"]')).toBeNull();

    // 2. beat_2_career_place: career 200, location 500 -> giữ hiện thẻ để thử lại, báo lỗi (không chuyển sang confirm)
    bridgesWrap.querySelector('[data-test="isb-role-chu_dn"]').click();
    await flush();
    const provSel = bridgesWrap.querySelector('[data-test="isb-province-select"]');
    provSel.value = "Hồ Chí Minh";
    provSel.dispatchEvent(new Event("change"));
    await flush();
    bridgesWrap.querySelector('[data-test="isb-submit-career"]').click();
    await flush(10);
    expect(bridgesWrap.querySelector('[data-test="isb-beat_2_career_place"]')).not.toBeNull();
    expect(bridgesWrap.querySelector('[data-test="isb-beat_2_career_place"] [data-test="isb-confirm"]')).toBeNull();
    expect(bridgesWrap.textContent).toContain("Chưa lưu được đầy đủ");

    // 3. Đổi người (id: 99) trong lúc /api/than-so/cast của người 42 chưa trả về -> không ghi xác nhận/thông báo sang người mới
    apiActivePersonKey.value = "other";
    await flush(10);
    resolveNumerology(new Response(JSON.stringify({
      core: { life_path: { value: 7 } },
      cycles: { personal_year: { target_year: 2027, value: 9 } },
    }), { status: 200 }));
    await flush(10);
    expect(host.querySelector('[data-test="isb-confirm"]')).toBeNull();
    expect(host.textContent).not.toContain("Năm cá nhân 2027: số 9");
  });
});
