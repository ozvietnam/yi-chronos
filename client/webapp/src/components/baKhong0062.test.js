/**
 * baKhong0062.test.js — kiểm chứng Mặt tiền decisions/0062 ("Ba Không": 0 Chat, 0 LLM, 0 Xu)
 * và hoàn tất bố cục decisions/0060 (Gương Bản Ngã + KhayMotCham + cỡ chữ +15% nhóm 56+).
 */
import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("./UniverseCore.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./vutru/VuTruLucNay.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));
vi.mock("./SkyChartPanel.vue", () => ({ __esModule: true, __v_isVNode: false, default: { render: () => null } }));

import App from "../App.vue";
import UserBadge from "./UserBadge.vue";
import { currentUser, needsProfileSetup, sessionToken } from "../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../stores/userDataStore.js";

const SRC_DIR = path.resolve(__dirname, "..");

async function flush() {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

const CUNG_SAMPLE = [
  { cung: "menh", ten: "Mệnh", noi_ve: "tính cách", chi: "hoi", sao: ["Liêm Trinh"], muon_sao: false, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
  { cung: "tai_bach", ten: "Tài Bạch", noi_ve: "tiền bạc", chi: "ti", sao: ["Tử Vi"], muon_sao: false, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
];

describe("decisions/0062 — App.vue gỡ Chat/hoi-hermes, giữ yi:open-book-source & scroll-margin-top", () => {
  let app, host;

  beforeEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    if (!window.matchMedia) {
      window.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {} });
    }
    window.scrollTo = () => {};
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      status: 200,
      headers: { get: () => "application/json" },
      json: async () => ({}),
      text: async () => "{}",
    })));
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    vi.unstubAllGlobals();
  });

  it("source App.vue: 0 YiHermesChat, 0 hoi-hermes trong NAV_USER_GROUPS, gắn GlobalBookSourceModal, giữ yi:open-book-source & scroll-margin-top", () => {
    const appSrc = fs.readFileSync(path.join(SRC_DIR, "App.vue"), "utf8");
    expect(appSrc).not.toContain("YiHermesChat");
    expect(appSrc).toContain("<GlobalBookSourceModal");
    expect(appSrc).not.toContain("Hỏi chuyên gia");
    expect(appSrc).toContain("yi:open-book-source");
    expect(appSrc).toMatch(/@media\s*\(max-width:\s*980px\)[\s\S]*scroll-margin-top:\s*72px;/);

    const navMatch = appSrc.match(/const NAV_USER_GROUPS = (\[[\s\S]*?\n\]);/);
    expect(navMatch).toBeTruthy();
    expect(navMatch[1]).not.toContain("hoi-hermes");
    expect(appSrc).not.toMatch(/class="tab-phu"[^>]*hoi-hermes/);
  });

  it("đã đăng nhập cũng không mount nút chat và chuyển hướng mềm hoi-hermes về trang-chu", async () => {
    currentUser.value = { id: 7, email: "u@example.com", display_name: "An", role: "user" };
    sessionToken.value = "tok-0062";
    needsProfileSetup.value = false;
    apiPersons.value = [];
    apiActivePersonKey.value = null;

    app = createApp(App);
    app.config.warnHandler = () => {};
    app.mount(host);
    await flush();

    expect(host.querySelector(".hermes-fab")).toBeNull();
    expect(host.textContent).not.toContain("Hỏi chuyên gia");

    window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: "hoi-hermes" }));
    await flush();
    expect(host.textContent).toContain("Xem lá số của bạn");
    expect(host.textContent).not.toContain("Hỏi chuyên gia");
  });
});

describe("decisions/0062 — UserBadge ẩn chip xu/Ví xu và thay bằng 🌿 Hồ sơ Tri Kỷ", () => {
  let app, host, fetchCalls;

  beforeEach(() => {
    window.localStorage.clear();
    document.body.innerHTML = "";
    fetchCalls = [];
    host = document.createElement("div");
    document.body.appendChild(host);
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      fetchCalls.push(String(url));
      return new Response(JSON.stringify({ balance: 500 }), { status: 200 });
    }));
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    vi.unstubAllGlobals();
  });

  it("không gọi /api/wallet, không hiện xu, bấm 🌿 Hồ sơ Tri Kỷ đóng menu và phát đủ sự kiện", async () => {
    const src = fs.readFileSync(path.join(SRC_DIR, "components/UserBadge.vue"), "utf8");
    expect(src).not.toContain("Ví xu của tôi");
    expect(src).not.toContain("ub-xu");
    expect(src).toMatch(/\.ub-soulmate\s*\{[^}]*min-height:\s*44px;/);

    currentUser.value = { id: 12, email: "ban@example.com", display_name: "Lan", role: "user" };
    sessionToken.value = "tok-ub";
    app = createApp(UserBadge);
    app.mount(host);
    await flush();

    expect(fetchCalls.filter((u) => u.includes("/api/wallet"))).toHaveLength(0);
    expect(host.querySelector(".ub-xu")).toBeNull();
    expect(host.textContent).not.toMatch(/(?:^|[^\p{L}])xu(?:$|[^\p{L}])/iu);

    host.querySelector(".ub-pill").click();
    await flush();
    expect(host.textContent).not.toContain("Ví xu");
    expect(host.textContent).not.toMatch(/(?:^|[^\p{L}])xu(?:$|[^\p{L}])/iu);

    const triKyBtn = host.querySelector(".ub-soulmate");
    expect(triKyBtn).not.toBeNull();
    expect(triKyBtn.textContent).toContain("🌿 Hồ sơ Tri Kỷ");

    const navEvents = [];
    const soulmateEvents = [];
    const onNav = (e) => navEvents.push(e.detail);
    const onSoul = () => soulmateEvents.push(true);
    window.addEventListener("yi-nav-tab", onNav);
    window.addEventListener("yi:open-soulmate-profile", onSoul);
    triKyBtn.click();
    await flush();
    window.removeEventListener("yi-nav-tab", onNav);
    window.removeEventListener("yi:open-soulmate-profile", onSoul);

    expect(host.querySelector(".ub-menu")).toBeNull();
    expect(navEvents).toEqual(["trang-chu"]);
    expect(soulmateEvents).toHaveLength(1);
    expect(document.body.querySelector(".wm-card")).toBeNull();
  });
});

describe("decisions/0060 + 0062 — TrangChu gắn KhayMotCham, Gương Bản Ngã trước LaSoLuoi, lọc giới & cỡ chữ 56+", () => {
  let app, host;

  const dat = (el, v) => {
    el.value = v;
    el.dispatchEvent(new Event(el.tagName === "SELECT" ? "change" : "input"));
  };
  const o = (nhan) => host.querySelector(`[aria-label="${nhan}"]`);

  beforeEach(() => {
    vi.resetModules();
    window.localStorage.clear();
    window.sessionStorage.clear();
    document.body.innerHTML = "";
    Element.prototype.scrollIntoView = vi.fn();
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    vi.unstubAllGlobals();
  });

  async function mountWithMock({ tomTat }) {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("from-birth")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            muoi_hai_cung: CUNG_SAMPLE,
            lop_1_chuyen_ve_anh: "## Chuyện\n\nNội dung minh họa.",
            la_so_input: { than_palace: "ti" },
            tom_tat_doi_thuong: tomTat,
          }),
        };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    }));
    const { default: TrangChu } = await import("./TrangChu.vue");
    app = createApp(TrangChu);
    app.mount(host);
    await flush();
  }

  async function submitBirth({ gioi = "nam", d = "10", m = "5", y = "1990", h = "8" }) {
    host.querySelector(`input[value="${gioi}"]`).click();
    dat(o("Ngày sinh"), d);
    dat(o("Tháng sinh"), m);
    dat(o("Năm sinh"), y);
    dat(o("Giờ sinh"), h);
    await flush();
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
  }

  it("hiện Gương Bản Ngã trước LaSoLuoi, lọc câu lệch giới, gắn KhayMotCham và 0 chữ xu/chat mặt tiền", async () => {
    await mountWithMock({
      tomTat: {
        nam_am: "Canh Ngọ",
        cuc: "Thổ Ngũ Cục",
        bon_the: [
          {
            ma: "cot_cach",
            tieu_de: "Tính cách & Điểm mạnh cốt lõi",
            cung_goc: "menh",
            tom_tat: ["Nữ mệnh dễ khắc chồng.", "Tự lập, quyết đoán và rõ ràng."],
            tu_soi: "?",
            nguon: ["Toàn Thư"],
          },
          {
            ma: "viec_tien",
            tieu_de: "Công việc & Tiền bạc",
            cung_goc: "quan_loc",
            tom_tat: ["Hợp việc cần kỷ luật và bền sức."],
            tu_soi: "?",
            nguon: ["Toàn Thư"],
          },
        ],
      },
    });

    await submitBirth({ gioi: "nam", y: "1990" });

    const root = host.querySelector(".tc");
    expect(root.getAttribute("data-life-stage")).toBe("but_pha");
    expect(root.classList.contains("tc-large-font")).toBe(false);

    const guong = host.querySelector('[data-test="guong-ban-nga"]');
    const luoi = host.querySelector(".lsl");
    expect(guong).not.toBeNull();
    expect(luoi).not.toBeNull();
    expect(guong.querySelectorAll(".tc-guong-list li")).toHaveLength(3);
    expect(guong.textContent).toContain("không thay thế quyết định thực tế của bạn");
    expect(guong.textContent).not.toMatch(/nữ mệnh|khắc chồng/i);
    expect(guong.textContent).toContain("Tự lập, quyết đoán và rõ ràng.");
    // Gương Bản Ngã bắt buộc đứng TRƯỚC LaSoLuoi trong thứ tự tài liệu
    expect(guong.compareDocumentPosition(luoi) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    // KhayMotCham đã gắn: chọn tỉnh lưu về hồ sơ khách và ẩn mục tỉnh sinh (decisions/0064)
    const khay = host.querySelector(".kmc-tray");
    expect(khay).not.toBeNull();
    const provSelect = khay.querySelector('[data-test="kmc-province-select"]');
    provSelect.value = "Hồ Chí Minh";
    provSelect.dispatchEvent(new Event("change"));
    await flush();
    const { activePerson } = await import("../stores/userDataStore.js");
    expect(activePerson.value?.birth_province).toBe("Hồ Chí Minh");
    expect(host.querySelector('[data-test="kmc-province-select"]')).toBeNull();

    // 0 chữ xu / chat hiển thị mặt tiền (ngoài khối bảng giá đã ẩn)
    const clone = host.cloneNode(true);
    clone.querySelectorAll('[data-test="pmk-pricing-panel"]').forEach((n) => n.remove());
    expect(clone.textContent).not.toMatch(/tặng xu|\(99 xu\)|Hỏi một câu|Hỏi chuyên gia|\b(19|99)\s*xu\b/i);
  });

  it("nhóm tuổi 56+ tự bật lớp tc-large-font (+15%) trên TrangChu", async () => {
    await mountWithMock({
      tomTat: {
        nam_am: "Ất Tỵ",
        cuc: "Thủy Nhị Cục",
        bon_the: [
          {
            ma: "cot_cach",
            tieu_de: "Tính cách & Điểm mạnh cốt lõi",
            cung_goc: "menh",
            tom_tat: ["Điềm đạm và giữ nguyên tắc."],
            tu_soi: "?",
            nguon: ["Toàn Thư"],
          },
        ],
      },
    });

    await submitBirth({ gioi: "nữ", y: "1965" });

    const root = host.querySelector(".tc");
    expect(root.getAttribute("data-life-stage")).toBe("an_hoa");
    expect(root.classList.contains("tc-large-font")).toBe(true);
    expect(root.style.getPropertyValue("--reading-scale")).toBe("1.15");
    expect(host.querySelector('[data-test="kmc-large-font-hint"]')).not.toBeNull();
  });

  it("P1: cô lập localStorage KhayMotCham theo user_id, không rò chéo giữa User A & User B cùng person_key='self'", async () => {
    const auth = await import("../stores/authStore.js");
    const userStore = await import("../stores/userDataStore.js");
    auth.currentUser.value = { user_id: 101, display_name: "User A", role: "user" };
    auth.sessionToken.value = "tok-a";
    userStore.apiPersons.value = [
      { person_key: "self", name: "User A", relationship: "self", gender: "nam", birth_datetime_local: "1990-01-01T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    userStore.apiActivePersonKey.value = "self";
    await mountWithMock({
      tomTat: {
        nam_am: "Kỷ Tỵ",
        cuc: "Mộc Tam Cục",
        bon_the: [{ ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh", tom_tat: ["Ổn định."], tu_soi: "?", nguon: [] }],
      },
    });
    await flush();

    // User A chọn tỉnh Hồ Chí Minh -> lưu vào u_101_self, KHÔNG ghi vào key trần :self
    const selA = host.querySelector('[data-test="kmc-province-select"]');
    expect(selA).not.toBeNull();
    selA.value = "Hồ Chí Minh";
    selA.dispatchEvent(new Event("change"));
    await flush();
    expect(window.localStorage.getItem("yi.mot-cham.v1:self")).toBeNull();
    expect(JSON.parse(window.localStorage.getItem("yi.mot-cham.v1:u_101_self") || "{}").birthProvince).toBe("Hồ Chí Minh");

    // Đổi sang User B cũng có person_key="self" -> không đọc phải tỉnh của User A
    auth.currentUser.value = { user_id: 202, display_name: "User B", role: "user" };
    auth.sessionToken.value = "tok-b";
    userStore.apiPersons.value = [
      { person_key: "self", name: "User B", relationship: "self", gender: "nữ", birth_datetime_local: "1992-02-02T09:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    userStore.apiActivePersonKey.value = "self";
    await flush();
    const selB = host.querySelector('[data-test="kmc-province-select"]');
    expect(selB.value).toBe("");

    // Không có user_id dù isAuthenticated=true -> dùng anon_self và không ghi localStorage
    auth.currentUser.value = { display_name: "User Khong ID", role: "user" };
    await flush();
    const selAnon = host.querySelector('[data-test="kmc-province-select"]');
    selAnon.value = "Hà Nội";
    selAnon.dispatchEvent(new Event("change"));
    await flush();
    expect(window.localStorage.getItem("yi.mot-cham.v1:anon_self")).toBeNull();

    // Quay lại User A -> dữ liệu vẫn tách biệt theo u_101_self và mục tỉnh sinh đã trả lời tiếp tục ẩn (decisions/0064)
    auth.currentUser.value = { user_id: 101, display_name: "User A", role: "user" };
    auth.sessionToken.value = "tok-a";
    userStore.apiPersons.value = [
      { person_key: "self", name: "User A", relationship: "self", gender: "nam", birth_datetime_local: "1990-01-01T08:00:00", timezone: "Asia/Ho_Chi_Minh" },
    ];
    userStore.apiActivePersonKey.value = "self";
    await flush();
    expect(JSON.parse(window.localStorage.getItem("yi.mot-cham.v1:u_101_self") || "{}").birthProvince).toBe("Hồ Chí Minh");
    expect(host.querySelector('[data-test="kmc-province-select"]')).toBeNull();

    // Dọn store sau ca test
    auth.currentUser.value = null;
    auth.sessionToken.value = null;
    userStore.apiPersons.value = [];
    userStore.apiActivePersonKey.value = null;
  });

  it("P2: sự kiện yi:open-soulmate-profile cuộn và focus an toàn tới #khay-mot-cham", async () => {
    await mountWithMock({
      tomTat: {
        nam_am: "Canh Ngọ",
        cuc: "Thổ Ngũ Cục",
        bon_the: [{ ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh", tom_tat: ["Tự chủ."], tu_soi: "?", nguon: [] }],
      },
    });
    await submitBirth({ gioi: "nam", y: "1990" });

    Element.prototype.scrollIntoView.mockClear();
    window.dispatchEvent(new CustomEvent("yi:open-soulmate-profile"));
    await flush();

    const wrap = host.querySelector("#khay-mot-cham");
    expect(wrap).not.toBeNull();
    expect(Element.prototype.scrollIntoView).toHaveBeenCalledTimes(1);
    expect(wrap.contains(document.activeElement)).toBe(true);
  });
});

describe("decisions/0062 — DocSauMuoiPhan 0 nhãn xu/ví mặt tiền", () => {
  let app, host;

  beforeEach(() => {
    window.localStorage.clear();
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    currentUser.value = null;
    sessionToken.value = null;
    apiPersons.value = [];
    apiActivePersonKey.value = null;
    vi.unstubAllGlobals();
  });

  it("chưa đăng nhập và khi backend trả insufficient_xu đều chỉ hiển thị mô tả hồ sơ nội bộ, 0 xu", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      const u = String(url);
      if (u.includes("/tinh-trang")) {
        return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
      }
      if (opts?.method === "POST") {
        return new Response(
          JSON.stringify({ status: "error", reason: "insufficient_xu", need: 99, have: 0, message: "Không đủ xu" }),
          { status: 200 },
        );
      }
      return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
    }));

    const auth = await import("../stores/authStore.js");
    const userStore = await import("../stores/userDataStore.js");
    const { default: DocSauMuoiPhan } = await import("./laso/DocSauMuoiPhan.vue");
    app = createApp(DocSauMuoiPhan, { laSo: {}, hien: true });
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Bạn cần đăng nhập để dùng luận giải sâu (hồ sơ nội bộ).");
    expect(host.textContent).toContain("Hồ sơ nội bộ");
    expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);

    auth.currentUser.value = { id: 9, email: "u@example.com", display_name: "Minh", role: "user" };
    auth.sessionToken.value = "tok-dsp";
    userStore.apiPersons.value = [{ person_key: "self", name: "Minh", relationship: "self", gender: "nam" }];
    userStore.apiActivePersonKey.value = "self";
    await flush();

    try {
      const btn = host.querySelector(".pms-btn");
      expect(btn).not.toBeNull();
      expect(btn.textContent).toContain("Tạo luận giải SÂU (hồ sơ nội bộ)");
      expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);

      btn.click();
      await flush();
      expect(host.textContent).toContain("tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ)");
      expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);
    } finally {
      auth.currentUser.value = null;
      auth.sessionToken.value = null;
      userStore.apiPersons.value = [];
      userStore.apiActivePersonKey.value = null;
    }
  });

  it("che mọi thông điệp xu/ví ở nhánh pheMenhSau.luu_y (nút Viết lại) và pheMenhSau.error", async () => {
    let postCount = 0;
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      const u = String(url);
      if (u.includes("/tinh-trang")) {
        return new Response(
          JSON.stringify({ status: "ok", phe_menh_sau: { ket_tam_an: "Bài cũ đã lưu." } }),
          { status: 200 },
        );
      }
      if (opts?.method === "POST") {
        postCount += 1;
        if (postCount === 1) {
          return new Response(
            JSON.stringify({
              status: "error",
              reason: "insufficient_xu",
              need: 99,
              have: 0,
              message: "Không đủ xu — cần 99 xu, ví đang có 0 xu.",
            }),
            { status: 200 },
          );
        }
        return new Response(
          JSON.stringify({ status: "error", message: "Bài thiếu phần. Chưa trừ xu." }),
          { status: 200 },
        );
      }
      return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
    }));

    const auth = await import("../stores/authStore.js");
    const userStore = await import("../stores/userDataStore.js");
    auth.currentUser.value = { id: 10, email: "r@example.com", display_name: "An", role: "user" };
    auth.sessionToken.value = "tok-regen";
    userStore.apiPersons.value = [{ person_key: "self", name: "An", relationship: "self", gender: "nam" }];
    userStore.apiActivePersonKey.value = "self";
    const { default: DocSauMuoiPhan } = await import("./laso/DocSauMuoiPhan.vue");
    app = createApp(DocSauMuoiPhan, { laSo: {}, hien: true });
    app.mount(host);
    await flush();

    try {
      expect(host.textContent).toContain("Bài cũ đã lưu.");
      const regenBtn = [...host.querySelectorAll("button")].find((b) => /Viết lại/i.test(b.textContent));
      expect(regenBtn).toBeTruthy();

      regenBtn.click();
      await flush();
      expect(host.textContent).toContain("Bài cũ đã lưu.");
      expect(host.textContent).toContain("tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ)");
      expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);
      expect(host.textContent).not.toMatch(/ví\s+(?:đang\s+có|xu|trung\s+tâm)/iu);

      regenBtn.click();
      await flush();
      expect(host.textContent).toContain("tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ)");
      expect(host.textContent).not.toMatch(/Chưa trừ xu|(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);
    } finally {
      auth.currentUser.value = null;
      auth.sessionToken.value = null;
      userStore.apiPersons.value = [];
      userStore.apiActivePersonKey.value = null;
    }
  });

  it("che thông điệp 'Chưa trừ xu' ở nhánh pheMenhSau.error (chưa có bài cũ)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url, opts) => {
      const u = String(url);
      if (u.includes("/tinh-trang")) return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
      if (opts?.method === "POST") {
        return new Response(
          JSON.stringify({ detail: "Máy viết bài tạm chưa sẵn sàng, chưa trừ xu." }),
          { status: 503 },
        );
      }
      return new Response(JSON.stringify({ status: "empty" }), { status: 200 });
    }));

    const auth = await import("../stores/authStore.js");
    const userStore = await import("../stores/userDataStore.js");
    auth.currentUser.value = { id: 11, email: "e@example.com", display_name: "Lan", role: "user" };
    auth.sessionToken.value = "tok-err";
    userStore.apiPersons.value = [{ person_key: "self", name: "Lan", relationship: "self", gender: "nữ" }];
    userStore.apiActivePersonKey.value = "self";
    const { default: DocSauMuoiPhan } = await import("./laso/DocSauMuoiPhan.vue");
    app = createApp(DocSauMuoiPhan, { laSo: {}, hien: true });
    app.mount(host);
    await flush();

    try {
      const btn = host.querySelector(".pms-btn");
      expect(btn).toBeTruthy();
      btn.click();
      await flush();
      expect(host.textContent).toContain("tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ)");
      expect(host.textContent).not.toMatch(/chưa trừ xu|(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)/iu);
    } finally {
      auth.currentUser.value = null;
      auth.sessionToken.value = null;
      userStore.apiPersons.value = [];
      userStore.apiActivePersonKey.value = null;
    }
  });
});
