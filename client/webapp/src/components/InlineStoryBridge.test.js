import fs from "node:fs";
import path from "node:path";
import { createApp, h, nextTick, ref } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  BRIDGE_CONFIRM_HIDE_MS,
  CADENCE_BEATS,
  CADENCE_DEFER_KEY,
  CADENCE_INDUSTRIES,
  CADENCE_PROVINCES,
  CADENCE_ROLES,
  LIFE_CONCERN_CARDS,
  buildDeterministicBridgeEcho,
  buildThanSoCastPayload,
  clearSoulmateCadenceState,
  computeCompletedBeatIds,
  pickActiveBridges,
  readDeferredIds,
  resolveCadenceStorageKey,
  useSoulmateCadence,
} from "../composables/useSoulmateCadence.js";
import InlineStoryBridge from "./InlineStoryBridge.vue";

const COMPONENT_PATH = path.resolve(__dirname, "InlineStoryBridge.vue");
const COMPOSABLE_PATH = path.resolve(__dirname, "../composables/useSoulmateCadence.js");

let app = null;
let host = null;

function mountBridge(props = {}, listeners = {}) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(InlineStoryBridge, {
    ...props,
    ...listeners,
  });
  app.mount(host);
  return host;
}

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  vi.restoreAllMocks();
});

afterEach(() => {
  if (app) {
    app.unmount();
    app = null;
  }
  if (host) {
    host.remove();
    host = null;
  }
});

describe("useSoulmateCadence — 4 nhịp cầu nối tất định (< 30ms, 0 LLM, 0 chat)", () => {
  it("định nghĩa đủ 4 nhịp, 6 vị thế, 6 ngành Ngũ hành và 6 thẻ tâm sự", () => {
    expect(CADENCE_BEATS.map((b) => b.id)).toEqual([
      "beat_1_name",
      "beat_2_career_place",
      "beat_3_dilemma_check",
      "beat_4_season_return",
    ]);
    expect(CADENCE_ROLES.map((r) => r.id)).toEqual([
      "chu_dn",
      "quan_ly",
      "chuyen_gia",
      "nhan_vien",
      "sinh_vien",
      "tu_do",
    ]);
    expect(CADENCE_INDUSTRIES.map((i) => i.id)).toEqual([
      "thuong_mai_xnk",
      "tai_chinh_bds",
      "cong_nghe_sx",
      "y_duoc_giao_duc",
      "nghe_thuat_tt",
      "dich_vu_doi_song",
    ]);
    expect(LIFE_CONCERN_CARDS.map((c) => c.id)).toEqual([
      "mo_rong_lam_an",
      "doi_viec",
      "giu_an_toan_tien",
      "go_khuc_mac_tinh_cam",
      "huong_di_con_cai",
      "hoi_phuc_nang_luong",
    ]);
    expect(CADENCE_PROVINCES.length).toBeGreaterThanOrEqual(20);
    expect(CADENCE_DEFER_KEY).toBe("yi.soulmate-cadence.deferred.v1");
  });

  it("giới hạn <= 2 cầu nối mỗi lượt và bỏ qua nhịp đã xong hoặc đã để lúc khác", () => {
    expect(pickActiveBridges().map((b) => b.id)).toEqual([
      "beat_1_name",
      "beat_2_career_place",
    ]);
    expect(pickActiveBridges({ sessionLimit: 99 }).length).toBeLessThanOrEqual(2);
    expect(pickActiveBridges({ sessionLimit: 1 }).map((b) => b.id)).toEqual(["beat_1_name"]);
    expect(pickActiveBridges({ sessionLimit: 0 })).toEqual([]);

    expect(
      pickActiveBridges({
        completedIds: ["beat_1_name"],
        deferredIds: ["beat_2_career_place"],
      }).map((b) => b.id),
    ).toEqual(["beat_3_dilemma_check", "beat_4_season_return"]);

    expect(
      pickActiveBridges({
        completedIds: CADENCE_BEATS.map((b) => b.id),
      }),
    ).toEqual([]);
  });

  it("sinh câu đồng cảm tất định cho đủ 36 cặp vị thế × ngành trong < 30ms và 0 fetch", () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);

    const start = performance.now();
    const seen = new Set();
    for (const role of CADENCE_ROLES) {
      for (const industry of CADENCE_INDUSTRIES) {
        const echo = buildDeterministicBridgeEcho("beat_2_career_place", {
          role: role.id,
          industry: industry.id,
          province: "Hà Nội",
        });
        expect(echo).toContain(role.label);
        expect(echo).toContain(industry.label);
        expect(echo).toContain("Hà Nội");
        seen.add(echo);
      }
    }
    const elapsed = performance.now() - start;

    expect(seen.size).toBe(36);
    expect(elapsed).toBeLessThan(30);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("P1 #1: cô lập khóa lưu theo userId/personKey, không fallback guest khi đăng nhập thiếu khóa, lọc whitelist và xóa sạch khi logout", async () => {
    expect(resolveCadenceStorageKey()).toBe(`${CADENCE_DEFER_KEY}:guest`);
    expect(resolveCadenceStorageKey({ userId: "u_1", personKey: "p_1", isAuthenticated: true }))
      .toBe(`${CADENCE_DEFER_KEY}:user:u_1:p_1`);
    expect(resolveCadenceStorageKey({ userId: "u_1", isAuthenticated: true })).toBeNull();
    expect(resolveCadenceStorageKey({ personKey: "p_1", isAuthenticated: true })).toBeNull();
    expect(resolveCadenceStorageKey({ isAuthenticated: true })).toBeNull();

    // Khi đăng nhập thiếu userId/personKey: chỉ giữ in-memory, tuyệt đối không ghi khóa :guest
    const partialAuth = useSoulmateCadence({ isAuthenticated: true, userId: "u_missing_person" });
    partialAuth.deferBeat("beat_1_name");
    expect(partialAuth.deferredIds.value).toEqual(["beat_1_name"]);
    expect(localStorage.getItem(`${CADENCE_DEFER_KEY}:guest`)).toBeNull();
    expect(localStorage.length).toBe(0);

    // Hai tài khoản khác nhau không nhìn thấy dữ liệu của nhau
    const uid = ref("u_alpha");
    const pkey = ref("p_one");
    const scoped = useSoulmateCadence({ userId: uid, personKey: pkey, isAuthenticated: true });
    scoped.deferBeat("beat_1_name");
    expect(JSON.parse(localStorage.getItem(`${CADENCE_DEFER_KEY}:user:u_alpha:p_one`))).toEqual([
      "beat_1_name",
    ]);

    uid.value = "u_beta";
    await nextTick();
    expect(scoped.deferredIds.value).toEqual([]);

    // Lọc whitelist theo CADENCE_BEATS khi đọc
    const guestKey = `${CADENCE_DEFER_KEY}:guest`;
    localStorage.setItem(
      guestKey,
      JSON.stringify(["beat_2_career_place", "toString", "__proto__", "la_lung"]),
    );
    expect(readDeferredIds(guestKey)).toEqual(["beat_2_career_place"]);

    // logout(): xóa sạch mọi phân mảnh ở cả localStorage & sessionStorage, giữ khóa khác
    localStorage.setItem("other.app.key", "keep");
    sessionStorage.setItem(`${CADENCE_DEFER_KEY}:user:u_alpha:p_one`, "[]");
    sessionStorage.setItem("other.session.key", "keep");
    clearSoulmateCadenceState();
    expect(localStorage.getItem(guestKey)).toBeNull();
    expect(localStorage.getItem(`${CADENCE_DEFER_KEY}:user:u_alpha:p_one`)).toBeNull();
    expect(sessionStorage.getItem(`${CADENCE_DEFER_KEY}:user:u_alpha:p_one`)).toBeNull();
    expect(localStorage.getItem("other.app.key")).toBe("keep");
    expect(sessionStorage.getItem("other.session.key")).toBe("keep");
  });

  it("P1 #2: chặn tra cứu Object.prototype (toString / constructor / __proto__) trên mọi bảng tra", () => {
    const careerEcho = buildDeterministicBridgeEcho("beat_2_career_place", {
      role: "toString",
      industry: "constructor",
    });
    expect(careerEcho).not.toContain("native code");
    expect(careerEcho).not.toContain("function");
    expect(careerEcho).toContain("Chỉ cần chọn một vị thế");

    const dilemmaEcho = buildDeterministicBridgeEcho("beat_3_dilemma_check", {
      concern: "__proto__",
    });
    expect(dilemmaEcho).not.toContain("native code");
    expect(dilemmaEcho).not.toContain("Object");
    expect(dilemmaEcho).toContain("bận tâm");
  });

  it("P2 #1: buildThanSoCastPayload chỉ sinh payload hợp lệ và kẹp target_year trong [1900, 2100]", () => {
    expect(buildThanSoCastPayload({ full_birth_name: "", birth_date: "1994-05-12" })).toBeNull();
    expect(buildThanSoCastPayload({ full_birth_name: "Nguyễn An", birth_date: "" })).toBeNull();
    expect(buildThanSoCastPayload({ full_birth_name: "Nguyễn An", birth_date: "2024-02-30" })).toBeNull();
    expect(buildThanSoCastPayload({ full_birth_name: "Nguyễn An", birth_date: "1994/05/12" })).toBeNull();

    expect(
      buildThanSoCastPayload({
        full_birth_name: "  Nguyễn Minh An ",
        current_name: " Minh An ",
        birth_date: "1994-05-12",
        target_year: 1800,
      }),
    ).toEqual({
      name: "Nguyễn Minh An",
      birth_date: "1994-05-12",
      current_name: "Minh An",
      target_year: 1900,
      name_order: "vn",
    });

    expect(
      buildThanSoCastPayload({
        full_birth_name: "Nguyễn Minh An",
        birth_date: "1994-05-12",
        target_year: 2500,
      }).target_year,
    ).toBe(2100);
  });
});

describe("InlineStoryBridge.vue — nếp gấp giấy tương tác nhẹ trong mạch đọc", () => {
  it("P1 #2: không mở aside rỗng khi beatId hoặc beat.id là constructor / toString", async () => {
    mountBridge({ beatId: "constructor" });
    await nextTick();
    expect(host.querySelector("aside")).toBeNull();
    app.unmount();
    host.remove();

    mountBridge({ beat: { id: "toString", title: "x" } });
    await nextTick();
    expect(host.querySelector("aside")).toBeNull();
  });

  it("beat_1_name: chặn chỉ nhập tên thường gọi, gắn aria-invalid/describedby/maxlength, emit chuẩn khi đủ họ tên", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const submits = [];
    const timGio = [];

    mountBridge(
      { beatId: "beat_1_name", initialData: { birth_date: "1992-08-19" } },
      {
        onBridgeSubmit: (p) => submits.push(p),
        onBridgeOpenTimGioSinh: (p) => timGio.push(p),
      },
    );
    await nextTick();

    const birthInput = host.querySelector('[data-test="isb-input-birth-name"]');
    const currentInput = host.querySelector('[data-test="isb-input-current-name"]');
    const form = host.querySelector('[data-test="isb-form-name"]');

    expect(birthInput.getAttribute("maxlength")).toBe("120");
    expect(currentInput.getAttribute("maxlength")).toBe("120");

    // Chỉ nhập tên thường gọi, thiếu họ tên khai sinh -> báo nhẹ, không emit bridge-submit
    currentInput.value = "Gia Bảo";
    currentInput.dispatchEvent(new Event("input"));
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await nextTick();

    const errEl = host.querySelector('[data-test="isb-name-error"]');
    expect(errEl.textContent).toContain("họ tên khai sinh");
    expect(birthInput.getAttribute("aria-invalid")).toBe("true");
    expect(birthInput.getAttribute("aria-describedby")).toBe(errEl.id);
    expect(submits).toHaveLength(0);

    // Nhập đủ họ tên khai sinh -> nở echo < 30ms và emit bridge-submit
    birthInput.value = "Trần Gia Bảo";
    birthInput.dispatchEvent(new Event("input"));
    const start = performance.now();
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await nextTick();
    const elapsed = performance.now() - start;

    expect(elapsed).toBeLessThan(30);
    expect(fetchMock).not.toHaveBeenCalled();
    expect(submits).toHaveLength(1);
    expect(submits[0].payload.than_so_payload).toEqual({
      name: "Trần Gia Bảo",
      birth_date: "1992-08-19",
      current_name: "Gia Bảo",
      target_year: 2027,
      name_order: "vn",
    });
    expect(host.querySelector('[data-test="isb-echo"]').textContent).toContain("Trần Gia Bảo");
    expect(birthInput.getAttribute("aria-invalid")).toBe("false");

    host.querySelector('[data-test="isb-open-tim-gio-sinh"]').click();
    expect(timGio).toEqual([{ beatId: "beat_1_name" }]);
  });

  it("beat_1_name: khi thiếu birth_date hợp lệ thì than_so_payload là null (tránh HTTP 422)", async () => {
    const submits = [];
    mountBridge({ beatId: "beat_1_name" }, { onBridgeSubmit: (p) => submits.push(p) });
    await nextTick();

    const birthInput = host.querySelector('[data-test="isb-input-birth-name"]');
    birthInput.value = "Lê Thanh Hà";
    birthInput.dispatchEvent(new Event("input"));
    host.querySelector('[data-test="isb-form-name"]').dispatchEvent(new Event("submit", { cancelable: true }));
    await nextTick();

    expect(submits).toHaveLength(1);
    expect(submits[0].payload.than_so_payload).toBeNull();
  });

  it("P2 #2: không reset deferredLocally và không ghi đè input đang gõ khi initialData đổi tham chiếu", async () => {
    const initialDataRef = ref({ full_birth_name: "" });
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () =>
        h(InlineStoryBridge, {
          beatId: "beat_1_name",
          initialData: initialDataRef.value,
        }),
    });
    app.mount(host);
    await nextTick();

    const birthInput = host.querySelector('[data-test="isb-input-birth-name"]');
    birthInput.value = "Phạm Đang Gõ";
    birthInput.dispatchEvent(new Event("input"));
    await nextTick();

    // Parent re-render cấp object initialData mới
    initialDataRef.value = { full_birth_name: "Giá Trị Cũ" };
    await nextTick();
    expect(birthInput.value).toBe("Phạm Đang Gõ");

    // Bấm "Để lúc khác" rồi parent đổi tham chiếu initialData -> vẫn ẩn!
    host.querySelector('[data-test="isb-defer"]').click();
    await nextTick();
    expect(host.querySelector('[data-test="isb-beat_1_name"]')).toBeNull();

    initialDataRef.value = { full_birth_name: "Tham Chiếu Mới" };
    await nextTick();
    expect(host.querySelector('[data-test="isb-beat_1_name"]')).toBeNull();
  });

  it("P2 #3: beat_2_career_place tách bridge-change khi chạm chip lẻ và bridge-submit khi bấm nút xác nhận", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const changes = [];
    const submits = [];

    mountBridge(
      { beatId: "beat_2_career_place" },
      {
        onBridgeChange: (p) => changes.push(p),
        onBridgeSubmit: (p) => submits.push(p),
      },
    );
    await nextTick();

    expect(host.querySelectorAll('[data-test^="isb-role-"]')).toHaveLength(6);
    expect(host.querySelectorAll('[data-test^="isb-industry-"]')).toHaveLength(6);

    host.querySelector('[data-test="isb-role-chu_dn"]').click();
    await nextTick();
    host.querySelector('[data-test="isb-industry-thuong_mai_xnk"]').click();
    await nextTick();
    const select = host.querySelector('[data-test="isb-province-select"]');
    select.value = "Đà Nẵng";
    select.dispatchEvent(new Event("change"));
    await nextTick();

    expect(changes).toHaveLength(3);
    expect(submits).toHaveLength(0);
    const echo = host.querySelector('[data-test="isb-echo"]').textContent;
    expect(echo).toContain("Chủ doanh nghiệp");
    expect(echo).toContain("Thương mại & XNK");
    expect(echo).toContain("Đà Nẵng");

    host.querySelector('[data-test="isb-submit-career"]').click();
    await nextTick();
    expect(submits).toEqual([
      {
        beatId: "beat_2_career_place",
        payload: { role: "chu_dn", industry: "thuong_mai_xnk", province: "Đà Nẵng" },
      },
    ]);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("P2 #3 & P3: beat_3_dilemma_check toggle bỏ chọn pickNod, tách bridge-change và bridge-submit", async () => {
    const changes = [];
    const submits = [];
    mountBridge(
      { beatId: "beat_3_dilemma_check" },
      {
        onBridgeChange: (p) => changes.push(p),
        onBridgeSubmit: (p) => submits.push(p),
      },
    );
    await nextTick();

    expect(host.querySelectorAll('[data-test^="isb-concern-"]')).toHaveLength(6);
    const yesBtn = host.querySelector('[data-test="isb-nod-dung"]');
    const cardBtn = host.querySelector('[data-test="isb-concern-giu_an_toan_tien"]');

    yesBtn.click();
    await nextTick();
    expect(yesBtn.getAttribute("aria-pressed")).toBe("true");

    // Bấm lần 2 để bỏ chọn
    yesBtn.click();
    await nextTick();
    expect(yesBtn.getAttribute("aria-pressed")).toBe("false");

    yesBtn.click();
    cardBtn.click();
    await nextTick();
    expect(submits).toHaveLength(0);
    expect(changes[changes.length - 1]).toEqual({
      beatId: "beat_3_dilemma_check",
      payload: { nod: "dung", concern: "giu_an_toan_tien" },
    });
    expect(host.querySelector('[data-test="isb-echo"]').textContent).toContain("Giữ an toàn tiền");

    host.querySelector('[data-test="isb-submit-dilemma"]').click();
    await nextTick();
    expect(submits).toEqual([
      {
        beatId: "beat_3_dilemma_check",
        payload: { nod: "dung", concern: "giu_an_toan_tien" },
      },
    ]);
  });

  it("beat_4_season_return & P3: aria-label của nút Để lúc khác theo activeBeat.deferLabel", async () => {
    const deferred = [];
    const family = [];
    const mirror = [];
    const submits = [];
    const timGio = [];

    mountBridge(
      { beat: { id: "beat_4_season_return", deferLabel: "Gác lại sau" } },
      {
        onBridgeDefer: (p) => deferred.push(p),
        onBridgeOpenFamily: (p) => family.push(p),
        onBridgeOpenMirror: (p) => mirror.push(p),
        onBridgeSubmit: (p) => submits.push(p),
        onBridgeOpenTimGioSinh: (p) => timGio.push(p),
      },
    );
    await nextTick();

    const deferBtn = host.querySelector('[data-test="isb-defer"]');
    expect(deferBtn.getAttribute("aria-label")).toBe("Gác lại sau");

    host.querySelector('[data-test="isb-open-family"]').click();
    host.querySelector('[data-test="isb-open-mirror"]').click();
    host.querySelector('[data-test="isb-season-opt-in"]').click();
    host.querySelector('[data-test="isb-open-tim-gio-sinh"]').click();
    await nextTick();

    expect(family).toEqual([{ beatId: "beat_4_season_return" }]);
    expect(mirror).toEqual([{ beatId: "beat_4_season_return" }]);
    expect(timGio).toEqual([{ beatId: "beat_4_season_return" }]);
    expect(submits).toEqual([
      { beatId: "beat_4_season_return", payload: { season_opt_in: true } },
    ]);

    deferBtn.click();
    await nextTick();
    expect(deferred).toEqual([{ beatId: "beat_4_season_return" }]);
    expect(host.querySelector('[data-test="isb-beat_4_season_return"]')).toBeNull();
  });

  it("decisions/0064: computeCompletedBeatIds suy đúng nhịp đã xong từ layers hồ sơ (không ẩn nhầm)", () => {
    expect(BRIDGE_CONFIRM_HIDE_MS).toBe(1500);
    expect(computeCompletedBeatIds({})).toEqual([]);
    // Chỉ có birth_place (từ KhayMotCham) không ẩn nhầm beat_2 (living_city)
    expect(computeCompletedBeatIds({ location: { birth_place: "Hà Nội" } })).toEqual([]);
    // Chỉ có journal.note không ẩn nhầm beat_4 (season_opt_in)
    expect(computeCompletedBeatIds({ journal: { note: "Ghi chú" } })).toEqual([]);
    expect(
      computeCompletedBeatIds({
        full_name: { full_birth_name: "Nguyễn Minh An" },
        career: { role: "chu_dn" },
        dilemma: { concern: "tien_bac" },
        journal: { season_opt_in: true },
      }),
    ).toEqual([
      "beat_1_name",
      "beat_2_career_place",
      "beat_3_dilemma_check",
      "beat_4_season_return",
    ]);
  });

  it("decisions/0064: lưu thành công hiện xác nhận 1.5s rồi ẩn vĩnh viễn; completed=true từ server ẩn ngay; lỗi không ẩn; clearTimeout khi đổi scope/unmount", async () => {
    vi.useFakeTimers();
    try {
      // 1. Mount lại sau F5 với completed=true (kể cả saved=true) -> ẩn ngay, không bật timer/emit
      const alreadyHiddenEvents = [];
      mountBridge(
        { beatId: "beat_1_name", completed: true, saved: true },
        { onBridgeHidden: (p) => alreadyHiddenEvents.push(p) },
      );
      await nextTick();
      vi.advanceTimersByTime(3000);
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_1_name"]')).toBeNull();
      expect(alreadyHiddenEvents).toHaveLength(0);
      app.unmount();
      host.remove();

      // 2. Chưa lưu xong (saved=false) -> không ẩn dù quá 1500ms
      const savedRef = ref(false);
      const scopeRef = ref("u_101:42");
      const hiddenEvents = [];
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({
        render: () =>
          h(InlineStoryBridge, {
            beatId: "beat_2_career_place",
            saved: savedRef.value,
            scopeKey: scopeRef.value,
            onBridgeHidden: (p) => hiddenEvents.push(p),
          }),
      });
      app.mount(host);
      await nextTick();
      vi.advanceTimersByTime(3000);
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_2_career_place"]')).not.toBeNull();
      expect(hiddenEvents).toHaveLength(0);

      // 3. Lưu thành công -> hiện isb-confirm đúng 1500ms rồi ẩn vĩnh viễn và emit bridge-hidden
      savedRef.value = true;
      await nextTick();
      expect(host.querySelector('[data-test="isb-confirm"]')).not.toBeNull();
      vi.advanceTimersByTime(1499);
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_2_career_place"]')).not.toBeNull();
      expect(hiddenEvents).toHaveLength(0);

      vi.advanceTimersByTime(1);
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_2_career_place"]')).toBeNull();
      expect(hiddenEvents).toEqual([{ beatId: "beat_2_career_place" }]);

      // 4. Đổi scopeKey (đổi person.id) giữa lúc đang đếm 1.5s -> hủy timer cũ, không rò state
      savedRef.value = false;
      scopeRef.value = "u_101:99";
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_2_career_place"]')).not.toBeNull();
      savedRef.value = true;
      await nextTick();
      expect(host.querySelector('[data-test="isb-confirm"]')).not.toBeNull();
      savedRef.value = false;
      scopeRef.value = "u_202:5";
      await nextTick();
      vi.advanceTimersByTime(2000);
      await nextTick();
      expect(host.querySelector('[data-test="isb-beat_2_career_place"]')).not.toBeNull();
      expect(host.querySelector('[data-test="isb-confirm"]')).toBeNull();
      expect(hiddenEvents).toHaveLength(1);

      // 5. Unmount giữa lúc đang đếm -> clearTimeout sạch, không emit bridge-hidden
      savedRef.value = true;
      await nextTick();
      app.unmount();
      app = null;
      vi.advanceTimersByTime(2000);
      expect(hiddenEvents).toHaveLength(1);
    } finally {
      vi.useRealTimers();
    }
  });

  it("khóa tĩnh vệ sinh: 0 v-html, 0 new RegExp(, 0 fetch LLM, 0 tím AI, 0 từ cấm UI, 0 CJK, nút >= 44px", () => {
    const vueSrc = fs.readFileSync(COMPONENT_PATH, "utf8");
    const compSrc = fs.readFileSync(COMPOSABLE_PATH, "utf8");

    expect(vueSrc).not.toContain("v-html");
    expect(compSrc).not.toContain("v-html");
    expect(vueSrc).not.toContain("new RegExp(");
    expect(compSrc).not.toContain("new RegExp(");

    expect(vueSrc).not.toMatch(/\/api\/ai\/|\/api\/hermes\/chat|\/api\/chat/);
    expect(compSrc).not.toMatch(/\/api\/ai\/|\/api\/hermes\/chat|\/api\/chat/);
    expect(compSrc).not.toMatch(/\bfetch\s*\(/);
    expect(vueSrc).not.toMatch(/\bfetch\s*\(/);

    expect(vueSrc).toContain("var(--read-surface)");
    expect(vueSrc).toContain("var(--read-text)");
    expect(vueSrc).toContain("min-height: 44px");
    expect(vueSrc).toMatch(/\.isb-chip[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.isb-defer[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.isb-input[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toContain("box-sizing: border-box");
    expect(vueSrc).toContain("flex-wrap: wrap");
    expect(vueSrc).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc|purple|violet|indigo/i);
    expect(vueSrc).not.toMatch(/(?:^|[;\s])(?:-webkit-)?(?:backdrop-filter|filter|transform|perspective|contain|will-change|container-type)\s*:/i);

    // Không lọt từ ngữ kỹ thuật, tiền ảo, tên công cụ nội bộ hoặc chữ CJK.
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(vueSrc).not.toMatch(/Hermes|token|LLM|ADR-|SP_|urn:yi:/i);
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])AI(?:$|[^\p{L}\p{N}])/u);
    expect(vueSrc).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/u);
    expect(compSrc).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/u);
  });
});
