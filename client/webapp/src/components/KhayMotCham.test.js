import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick, ref } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  CONCERN_CHIPS,
  concernToDomain,
  matchesGenderLens,
  normalizeGender,
  resolveLifeStage,
  useLifeStageGenderLens,
} from "../composables/useLifeStageGenderLens.js";
import { resetSoulmateStateForTest, useSoulmateProfile } from "../composables/useSoulmateProfile.js";
import KhayMotCham from "./KhayMotCham.vue";

vi.mock("../stores/authStore.js", () => ({
  sessionToken: { value: "tok-test-0060" },
}));

const COMPONENT_PATH = path.resolve(__dirname, "KhayMotCham.vue");
const COMPOSABLE_PATH = path.resolve(__dirname, "../composables/useLifeStageGenderLens.js");

let app = null;
let host = null;

function mountKhay(props = {}, listeners = {}) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(KhayMotCham, {
    ...props,
    ...listeners,
  });
  app.mount(host);
  return host;
}

function flushPromises() {
  return new Promise((resolve) => setTimeout(resolve, 0));
}

beforeEach(() => {
  localStorage.clear();
  sessionStorage.clear();
  resetSoulmateStateForTest();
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

describe("useLifeStageGenderLens — 4 nhóm tuổi & fallback an toàn", () => {
  it("phân loại chính xác 4 tuổi mốc 22 / 33 / 47 / 62", () => {
    const k = resolveLifeStage({ birthDatetimeLocal: "2005-03-10T08:00", referenceYear: 2027 });
    expect(k.age).toBe(22);
    expect(k.stage).toBe("khoi_lap");
    expect(k.autoLargeFont).toBe(false);
    expect(k.fontScale).toBe(1.0);
    expect(k.priorities).toEqual(["Năng lực bẩm sinh", "Hướng nghề/học", "Rung động & Kết nối"]);

    const b = resolveLifeStage({ birthDatetimeLocal: "1994-06-20T09:30", referenceYear: 2027 });
    expect(b.age).toBe(33);
    expect(b.stage).toBe("but_pha");
    expect(b.autoLargeFont).toBe(false);
    expect(b.fontScale).toBe(1.0);
    expect(b.priorities).toEqual([
      "Đòn bẩy Sự nghiệp & Tiền bạc 2027",
      "Chống cạn pin",
      "Bạn đời/Gia đình nhỏ",
    ]);

    const g = resolveLifeStage({ birthDatetimeLocal: "1980-11-05T14:00", referenceYear: 2027 });
    expect(g.age).toBe(47);
    expect(g.stage).toBe("giu_co_nghiep");
    expect(g.autoLargeFont).toBe(false);
    expect(g.fontScale).toBe(1.0);
    expect(g.priorities).toEqual([
      "Giữ lộc & Quản trị cộng sự",
      "Gia đạo & Con cái",
      "Sức khỏe chuyển vận",
    ]);

    const a = resolveLifeStage({ birthDatetimeLocal: "1965-01-12T06:15", referenceYear: 2027 });
    expect(a.age).toBe(62);
    expect(a.stage).toBe("an_hoa");
    expect(a.autoLargeFont).toBe(true);
    expect(a.fontScale).toBe(1.15);
    expect(a.priorities).toEqual([
      "Sức khỏe Đông Y theo mùa",
      "Phúc đức con cháu",
      "Điểm tựa an tâm",
    ]);
  });

  it("kiểm soát đúng các ngưỡng biên 17 / 18 / 25 / 26 / 39 / 40 / 55 / 56", () => {
    expect(resolveLifeStage({ birthDatetimeLocal: "2010-01-01", referenceYear: 2027 }).stage).toBe("chung");
    expect(resolveLifeStage({ birthDatetimeLocal: "2009-01-01", referenceYear: 2027 }).stage).toBe("khoi_lap");
    expect(resolveLifeStage({ birthDatetimeLocal: "2002-01-01", referenceYear: 2027 }).stage).toBe("khoi_lap");
    expect(resolveLifeStage({ birthDatetimeLocal: "2001-01-01", referenceYear: 2027 }).stage).toBe("but_pha");
    expect(resolveLifeStage({ birthDatetimeLocal: "1988-01-01", referenceYear: 2027 }).stage).toBe("but_pha");
    expect(resolveLifeStage({ birthDatetimeLocal: "1987-01-01", referenceYear: 2027 }).stage).toBe("giu_co_nghiep");
    expect(resolveLifeStage({ birthDatetimeLocal: "1972-01-01", referenceYear: 2027 }).stage).toBe("giu_co_nghiep");
    expect(resolveLifeStage({ birthDatetimeLocal: "1971-01-01", referenceYear: 2027 }).stage).toBe("an_hoa");
    expect(resolveLifeStage({ birthDatetimeLocal: "1971-01-01", referenceYear: 2027 }).autoLargeFont).toBe(true);
  });

  it("trả fallback an toàn `chung` khi dưới 18, thiếu ngày sinh hoặc dữ liệu lỗi", () => {
    for (const bad of [
      {},
      { birthDatetimeLocal: "", referenceYear: 2027 },
      { birthDatetimeLocal: null, referenceYear: 2027 },
      { birthDatetimeLocal: "khong-hop-le", referenceYear: 2027 },
      { birthDatetimeLocal: "2050-01-01", referenceYear: 2027 },
      { birthDatetimeLocal: "1890-01-01", referenceYear: 2027 },
    ]) {
      const r = resolveLifeStage(bad);
      expect(r.stage).toBe("chung");
      expect(r.autoLargeFont).toBe(false);
      expect(r.fontScale).toBe(1.0);
    }
    const minor = resolveLifeStage({ birthDatetimeLocal: "2015-05-05", referenceYear: 2027 });
    expect(minor.stage).toBe("chung");
    expect(minor.age).toBe(12);
    expect(minor.autoLargeFont).toBe(false);
  });

  it("chuẩn hóa giới tính NFD/NFC và chặn 100% câu lệch giới tính", () => {
    const nfdNu = "nu\u031b\u0303"; // NFD của "nữ"
    expect(normalizeGender(nfdNu)).toBe("nữ");
    expect(normalizeGender("NỮ")).toBe("nữ");
    expect(normalizeGender("nu")).toBe("nữ");
    expect(normalizeGender("Female")).toBe("nữ");
    expect(normalizeGender("NAM")).toBe("nam");
    expect(normalizeGender("male")).toBe("nam");
    expect(normalizeGender("khác")).toBeNull();
    expect(normalizeGender(null)).toBeNull();

    for (const phrase of [
      "Luận riêng cho nữ mệnh mùa thu",
      `Cách xem của ${"nữ mệnh".normalize("NFD")} đầu năm`,
      "Lời khuyên cho phái nữ tuổi trẻ",
      "Quan niệm xưa nói khắc chồng",
      "Dấu hiệu dễ tái giá",
      "Sách cũ bàn chuyện đàn bà",
    ]) {
      expect(matchesGenderLens(phrase, "nam")).toBe(false);
    }

    for (const phrase of [
      "Luận riêng cho nam mệnh đầu xuân",
      "Phái nam cần giữ nhịp nghỉ",
      "Câu cũ cảnh báo khắc vợ",
      "Người đàn ông coi trọng chữ tín",
    ]) {
      expect(matchesGenderLens(phrase, "nữ")).toBe(false);
    }

    expect(matchesGenderLens("Giữ nhịp nghỉ đều giúp tinh thần vững vàng", "nam")).toBe(true);
    expect(matchesGenderLens("Giữ nhịp nghỉ đều giúp tinh thần vững vàng", "nữ")).toBe(true);
    expect(matchesGenderLens("Lời nhắc cho nữ mệnh", null)).toBe(true);
  });

  it("cung cấp 5 CONCERN_CHIPS khớp miền hợp lệ backend và reactive ref", () => {
    expect(CONCERN_CHIPS.map((c) => c.id)).toEqual([
      "su_nghiep",
      "tien_bac",
      "tinh_cam",
      "suc_khoe",
      "quyet_dinh",
    ]);
    expect(concernToDomain("su_nghiep")).toBe("su_nghiep");
    expect(concernToDomain("tien_bac")).toBe("tai_chinh");
    expect(concernToDomain("tinh_cam")).toBe("tinh_cam_gia_dao");
    expect(concernToDomain("suc_khoe")).toBe("suc_khoe");
    expect(concernToDomain("quyet_dinh")).toBe("thoi_diem_phuong_vi");
    expect(concernToDomain("la_lung")).toBe("tong_quan");

    const person = ref({ birth_datetime_local: "1964-02-02T07:00", gender: "nu\u031b\u0303" });
    const state = useLifeStageGenderLens(person, { referenceYear: 2027 });
    expect(state.age.value).toBe(63);
    expect(state.stage.value).toBe("an_hoa");
    expect(state.gender.value).toBe("nữ");
    expect(state.autoLargeFont.value).toBe(true);
    expect(state.fontScale.value).toBe(1.15);
    expect(state.concernOrder.value[0]).toBe("suc_khoe");

    person.value = { birth_datetime_local: "1994-05-05T08:00", gender: "nam" };
    expect(state.stage.value).toBe("but_pha");
    expect(state.gender.value).toBe("nam");
    expect(state.autoLargeFont.value).toBe(false);
    expect(state.fontScale.value).toBe(1.0);
  });
});

describe("KhayMotCham.vue — thu thập lũy tiến Bậc 2 & Bậc 3", () => {
  it("hiện đủ 5 chip aria-pressed, lưu localStorage/profile, emit, gọi onSavePerson và ẩn từng mục sau khi chọn (decisions/0064)", async () => {
    const onSavePerson = vi.fn();
    const emittedConcerns = [];
    const emittedProvinces = [];

    mountKhay(
      {
        activePerson: { birth_datetime_local: "1962-04-04T06:00", gender: "nữ" },
        personKey: "ho_so_1",
        referenceYear: 2027,
        onSavePerson,
      },
      {
        "onUpdate:concern": (v) => emittedConcerns.push(v),
        "onUpdate:birthProvince": (v) => emittedProvinces.push(v),
      },
    );
    await nextTick();

    expect(host.querySelector('[data-test="kmc-large-font-hint"]')?.textContent).toContain("+15%");
    const chips = host.querySelectorAll('[data-test^="kmc-concern-"]');
    expect(chips).toHaveLength(5);
    expect(chips[0].getAttribute("data-test")).toBe("kmc-concern-suc_khoe");

    const btnTien = host.querySelector('[data-test="kmc-concern-tien_bac"]');
    expect(btnTien.getAttribute("aria-pressed")).toBe("false");
    btnTien.click();
    await flushPromises();
    await nextTick();

    expect(emittedConcerns).toEqual(["tien_bac"]);
    expect(onSavePerson).toHaveBeenCalledWith({ concern: "tien_bac" });
    // Luật Sắt 0064: mục đã trả lời thì ẩn hẳn khỏi KhayMotCham
    expect(host.querySelector('[data-test="kmc-step-concern"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-province"]')).not.toBeNull();

    const select = host.querySelector('[data-test="kmc-province-select"]');
    select.value = "Đà Nẵng";
    select.dispatchEvent(new Event("change"));
    await flushPromises();
    await nextTick();

    expect(emittedProvinces).toEqual(["Đà Nẵng"]);
    expect(onSavePerson).toHaveBeenCalledWith({ birth_province: "Đà Nẵng" });
    expect(host.querySelector('[data-test="kmc-step-province"]')).toBeNull();

    const saved = JSON.parse(localStorage.getItem("yi.mot-cham.v1:ho_so_1"));
    expect(saved).toEqual({ concern: "tien_bac", birthProvince: "Đà Nẵng" });
    const guestLayers = JSON.parse(localStorage.getItem("yi_soulmate_layers_v1:guest"));
    expect(guestLayers.dilemma.concern).toBe("tien_bac");
    expect(guestLayers.location.birth_place).toBe("Đà Nẵng");
  });

  it("gọi POST ung-nghiem + PATCH /layer cho calibration, giữ sống living_city khi lưu birth_place và ẩn cả hộp khi đủ 3 mục", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/ung-nghiem")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({ status: "ok", saved: { id: "uj_1" } }),
        };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({ status: "ok", layers: {} }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);

    const savedEvents = [];
    mountKhay(
      {
        userId: 101,
        personId: 42,
        isLoggedIn: true,
        activePerson: {
          id: 42,
          person_key: "p_demo",
          birth_datetime_local: "1994-07-08T10:00",
          gender: "nam",
          name: "Không gửi tên",
          layers: { location: { living_city: "Hồ Chí Minh" } },
        },
        personKey: "p_demo",
        ziConvention: "early",
        concordancePct: 78,
        snapshotDigest: "deadbeef1234",
      },
      {
        onFeedbackSaved: (p) => savedEvents.push(p),
      },
    );
    await nextTick();

    // 1. Chọn mối bận tâm -> PATCH /layer dilemma
    host.querySelector('[data-test="kmc-concern-tien_bac"]').click();
    await flushPromises();
    await nextTick();
    const dilemmaCall = fetchMock.mock.calls.find(
      ([u, i]) => u === "/api/auth/my/persons/42/layer" && JSON.parse(i.body).layer === "dilemma",
    );
    expect(dilemmaCall).toBeTruthy();
    expect(JSON.parse(dilemmaCall[1].body)).toEqual({
      layer: "dilemma",
      data: { concern: "tien_bac" },
    });
    expect(host.querySelector('[data-test="kmc-step-concern"]')).toBeNull();

    // 2. Chọn tỉnh sinh -> PATCH /my/persons/42 { birth_place } + PATCH /layer location (giữ living_city)
    const select = host.querySelector('[data-test="kmc-province-select"]');
    select.value = "Hà Nội";
    select.dispatchEvent(new Event("change"));
    await flushPromises();
    await nextTick();
    const personPatch = fetchMock.mock.calls.find(([u, i]) => u === "/api/auth/my/persons/42" && i.method === "PATCH");
    expect(personPatch).toBeTruthy();
    expect(JSON.parse(personPatch[1].body)).toEqual({ birth_place: "Hà Nội" });
    const locCall = fetchMock.mock.calls.find(
      ([u, i]) => u === "/api/auth/my/persons/42/layer" && JSON.parse(i.body).layer === "location",
    );
    expect(locCall).toBeTruthy();
    expect(JSON.parse(locCall[1].body)).toEqual({
      layer: "location",
      data: { living_city: "Hồ Chí Minh", birth_place: "Hà Nội" },
    });
    expect(host.querySelector('[data-test="kmc-step-province"]')).toBeNull();

    // 3. Đối chiếu ứng nghiệm -> POST ung-nghiem (Zero-PII) + PATCH /layer calibration
    const btnDung = host.querySelector('[data-test="kmc-fb-dung"]');
    btnDung.click();
    await flushPromises();
    await nextTick();

    const fbCall = fetchMock.mock.calls.find(([u]) => u === "/api/cross-paradigm/trang-hoi-tu/ung-nghiem");
    expect(fbCall).toBeTruthy();
    const [url, init] = fbCall;
    expect(url).toBe("/api/cross-paradigm/trang-hoi-tu/ung-nghiem");
    expect(init.method).toBe("POST");
    expect(init.credentials).toBe("include");
    expect(init.headers["X-Session-Token"]).toBe("tok-test-0060");

    const payload = JSON.parse(init.body);
    expect(payload).toEqual({
      outcome: "dung",
      domain: "tai_chinh",
      person_key: "p_demo",
      zi_convention: "early",
      query_topic: "",
      concordance_pct: 78,
      snapshot_digest: "deadbeef1234",
      note: "",
    });
    expect(payload).not.toHaveProperty("birth_datetime_local");
    expect(payload).not.toHaveProperty("birth_province");
    expect(payload).not.toHaveProperty("gender");
    expect(payload).not.toHaveProperty("name");

    const calCall = fetchMock.mock.calls.find(
      ([u, i]) => u === "/api/auth/my/persons/42/layer" && JSON.parse(i.body).layer === "calibration",
    );
    expect(calCall).toBeTruthy();
    expect(JSON.parse(calCall[1].body)).toEqual({
      layer: "calibration",
      data: { outcome: "dung" },
    });

    expect(savedEvents).toEqual([{ outcome: "dung", domain: "tai_chinh" }]);
    // Đủ 3 mục đã trả lời -> ẩn cả hộp KhayMotCham
    expect(host.querySelector(".kmc-tray")).toBeNull();
  });

  it("tải lại F5 / máy khác (localStorage trống) từ dữ liệu server: ẩn từng mục đã trả lời hoặc ẩn cả hộp", async () => {
    mountKhay({
      userId: 101,
      personId: 55,
      isLoggedIn: true,
      activePerson: {
        id: 55,
        person_key: "self",
        birth_datetime_local: "1990-02-03T08:00",
        birth_place: "Đà Nẵng",
        gender: "nữ",
        layers: {
          dilemma: { concern: "suc_khoe" },
          location: { living_city: "Hồ Chí Minh" },
        },
      },
      personKey: "self",
    });
    await nextTick();
    // concern và birth_place đã có trên server -> ẩn 2 mục, giữ lại feedback
    expect(host.querySelector('[data-test="kmc-step-concern"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-province"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).not.toBeNull();
    app.unmount();
    host.remove();

    resetSoulmateStateForTest();
    mountKhay({
      userId: 101,
      personId: 56,
      isLoggedIn: true,
      activePerson: {
        id: 56,
        person_key: "self",
        birth_datetime_local: "1990-02-03T08:00",
        birth_place: "Đà Nẵng",
        gender: "nữ",
        layers: {
          dilemma: { concern: "suc_khoe" },
          calibration: { outcome: "dung" },
        },
      },
      personKey: "self",
    });
    await nextTick();
    // Đủ 3 mục trên server -> ẩn hẳn cả hộp KhayMotCham ngay cả khi localStorage trống
    expect(host.querySelector(".kmc-tray")).toBeNull();
  });

  it("lỗi HTTP 401/429/500 khi lưu concern, tỉnh sinh hoặc feedback đều KHÔNG ẩn vĩnh viễn", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: false, status: 401 })
      .mockResolvedValueOnce({ ok: false, status: 429 })
      .mockResolvedValueOnce({ ok: false, status: 500 });
    vi.stubGlobal("fetch", fetchMock);

    mountKhay({
      userId: 101,
      personId: 77,
      isLoggedIn: true,
      personKey: "p_err",
      activePerson: { id: 77, person_key: "p_err", birth_datetime_local: "1995-01-01T08:00", gender: "nam" },
    });
    await nextTick();

    host.querySelector('[data-test="kmc-concern-su_nghiep"]').click();
    await flushPromises();
    await nextTick();
    expect(host.querySelector('[data-test="kmc-step-concern"]')).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-step-status"]').textContent).toContain("đăng nhập");

    const select = host.querySelector('[data-test="kmc-province-select"]');
    select.value = "Hà Nội";
    select.dispatchEvent(new Event("change"));
    await flushPromises();
    await nextTick();
    expect(host.querySelector('[data-test="kmc-step-province"]')).not.toBeNull();
    expect(select.value).toBe("");
    expect(host.querySelector('[data-test="kmc-step-status"]').textContent).toContain("Chưa lưu được");

    host.querySelector('[data-test="kmc-fb-dung"]').click();
    await flushPromises();
    await nextTick();
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-fb-status"]').textContent).toContain("Chưa kết nối được");
  });

  it("P1 V2: lỗi mạng (reject) và HTTP 404/405 với requireServer KHÔNG ghi local giả và KHÔNG ẩn vĩnh viễn", async () => {
    const fetchMock = vi
      .fn()
      // 1. concern -> 404
      .mockResolvedValueOnce({ ok: false, status: 404 })
      // 2. concern -> 405
      .mockResolvedValueOnce({ ok: false, status: 405 })
      // 3. concern -> network reject
      .mockRejectedValueOnce(new Error("offline"))
      // 4. birth_place PATCH /my/persons/88 -> 404 (không được bỏ qua!)
      .mockResolvedValueOnce({ ok: false, status: 404 })
      // 5. birth_place PATCH /my/persons/88 -> 405
      .mockResolvedValueOnce({ ok: false, status: 405 })
      // 6. birth_place PATCH /my/persons/88 -> network reject
      .mockRejectedValueOnce(new Error("offline"))
      // 7. feedback: POST ung-nghiem 200 nhưng PATCH /layer calibration trả 404
      .mockResolvedValueOnce({ ok: true, status: 200, json: async () => ({ status: "ok" }) })
      .mockResolvedValueOnce({ ok: false, status: 404 });
    vi.stubGlobal("fetch", fetchMock);

    mountKhay({
      userId: 101,
      personId: 88,
      isLoggedIn: true,
      personKey: "p_offline",
      storageKey: "u_101_p_offline",
      activePerson: { id: 88, person_key: "p_offline", birth_datetime_local: "1995-01-01T08:00", gender: "nam" },
    });
    await nextTick();

    for (let i = 0; i < 3; i += 1) {
      host.querySelector('[data-test="kmc-concern-su_nghiep"]').click();
      await flushPromises();
      await nextTick();
      expect(host.querySelector('[data-test="kmc-step-concern"]')).not.toBeNull();
    }

    const select = host.querySelector('[data-test="kmc-province-select"]');
    for (let i = 0; i < 3; i += 1) {
      select.value = "Hà Nội";
      select.dispatchEvent(new Event("change"));
      await flushPromises();
      await nextTick();
      expect(host.querySelector('[data-test="kmc-step-province"]')).not.toBeNull();
      expect(select.value).toBe("");
    }

    host.querySelector('[data-test="kmc-fb-dung"]').click();
    await flushPromises();
    await nextTick();
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-fb-status"]').textContent).toContain("Chưa kết nối được");

    // Tuyệt đối không ghi localStorage giả khi máy chủ chưa xác nhận
    expect(localStorage.getItem("yi.mot-cham.v1:u_101_p_offline")).toBeNull();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:101:88")).toBeNull();
  });

  it("P2 #6 V2: clearLayer xóa luôn bản serverConfirmedByScope để không rò lại giá trị cũ", async () => {
    const fetchMock = vi.fn().mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ layers: { location: { living_city: "Hồ Chí Minh", birth_place: "Huế" } } }),
    });
    const profile = useSoulmateProfile({
      userId: 101,
      personId: 91,
      isLoggedIn: true,
      activePerson: { id: 91, layers: { location: { living_city: "Hồ Chí Minh" } } },
    });
    const saved = await profile.saveLayer(
      "location",
      { living_city: "Hồ Chí Minh", birth_place: "Huế" },
      { fetchFn: fetchMock, requireServer: true },
    );
    expect(saved.ok).toBe(true);
    expect(profile.layers.value.location.birth_place).toBe("Huế");

    expect(profile.clearLayer("location")).toBe(true);
    expect(profile.layers.value.location.birth_place).toBeUndefined();
  });

  it("chế độ hideAnswered=false (BatTuPanel) giữ nguyên các mục để lọc liên tục", async () => {
    const emitted = [];
    mountKhay(
      {
        hideAnswered: false,
        personKey: "battu_filter",
        activePerson: { birth_datetime_local: "1994-06-20T09:00", gender: "nam" },
      },
      { "onUpdate:concern": (v) => emitted.push(v) },
    );
    await nextTick();

    host.querySelector('[data-test="kmc-concern-suc_khoe"]').click();
    await nextTick();
    host.querySelector('[data-test="kmc-concern-quyet_dinh"]').click();
    await nextTick();
    expect(emitted).toEqual(["suc_khoe", "quyet_dinh"]);
    expect(host.querySelector('[data-test="kmc-step-concern"]')).not.toBeNull();
  });

  it("nhánh hideAnswered=false khi đã đăng nhập với personId số KHÔNG ghi khóa yi.mot-cham.v1: vào localStorage", async () => {
    const emittedConcerns = [];
    const emittedProvinces = [];
    const onSavePerson = vi.fn();

    mountKhay(
      {
        hideAnswered: false,
        userId: 101,
        personId: 42,
        isLoggedIn: true,
        personKey: "p_42",
        activePerson: {
          id: 42,
          person_key: "p_42",
          birth_datetime_local: "1994-06-20T09:00",
          gender: "nam",
        },
      },
      {
        "onUpdate:concern": (v) => emittedConcerns.push(v),
        "onUpdate:birthProvince": (v) => emittedProvinces.push(v),
        onSavePerson,
      },
    );
    await nextTick();

    host.querySelector('[data-test="kmc-concern-suc_khoe"]').click();
    await flushPromises();
    await nextTick();

    const select = host.querySelector('[data-test="kmc-province-select"]');
    select.value = "Đà Nẵng";
    select.dispatchEvent(new Event("change"));
    await flushPromises();
    await nextTick();

    expect(emittedConcerns).toEqual(["suc_khoe"]);
    expect(emittedProvinces).toEqual(["Đà Nẵng"]);
    expect(onSavePerson).toHaveBeenCalledWith({ concern: "suc_khoe" });
    expect(onSavePerson).toHaveBeenCalledWith({ birth_province: "Đà Nẵng" });
    expect(host.querySelector('[data-test="kmc-step-concern"]')).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-step-province"]')).not.toBeNull();

    const motChamKeys = Object.keys(localStorage).filter((k) => k.startsWith("yi.mot-cham.v1:"));
    expect(motChamKeys).toEqual([]);
  });

  it("P1-Guest-KMC: khách thuần bấm kmc-fb-dung KHÔNG gọi POST /ung-nghiem, lưu cục bộ, ẩn hàng feedback và remount (F5) vẫn ẩn", async () => {
    const fetchMock = vi.fn(async () => ({
      ok: false,
      status: 401,
      json: async () => ({ detail: "Authentication required" }),
    }));
    vi.stubGlobal("fetch", fetchMock);

    const savedEvents = [];
    mountKhay(
      {
        isLoggedIn: false,
        personKey: "p_guest_pure",
        concern: "quyet_dinh",
        activePerson: { birth_datetime_local: "1994-07-08T10:00", gender: "nam" },
      },
      {
        onFeedbackSaved: (p) => savedEvents.push(p),
      },
    );
    await nextTick();

    const btnDung = host.querySelector('[data-test="kmc-fb-dung"]');
    expect(btnDung).not.toBeNull();
    btnDung.click();
    await flushPromises();
    await nextTick();

    const ungNghiemCalls = fetchMock.mock.calls.filter(([u]) => String(u).includes("/ung-nghiem"));
    expect(ungNghiemCalls).toHaveLength(0);
    expect(fetchMock).not.toHaveBeenCalled();

    const guestLayers = JSON.parse(localStorage.getItem("yi_soulmate_layers_v1:guest"));
    expect(guestLayers.calibration).toEqual({ outcome: "dung" });
    expect(savedEvents).toEqual([{ outcome: "dung", domain: "thoi_diem_phuong_vi" }]);
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-fb-status"]').textContent).toBe(
      "Đã lưu tạm trên máy này — đăng nhập để đồng bộ xuyên thiết bị.",
    );

    // Mô phỏng F5: unmount và reset module (xóa bộ nhớ reactive nhưng giữ nguyên localStorage)
    app.unmount();
    host.remove();
    vi.resetModules();
    const { default: KhayMotChamFresh } = await import("./KhayMotCham.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(KhayMotChamFresh, {
      isLoggedIn: false,
      personKey: "p_guest_pure",
      concern: "quyet_dinh",
      activePerson: { birth_datetime_local: "1994-07-08T10:00", gender: "nam" },
    });
    app.mount(host);
    await nextTick();

    expect(host.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("P1-Guest-KMC cạnh biên: khách đã trả lời sẵn concern + birth_province rồi bấm kmc-fb-dung → chỉ còn header + thông báo saved_local, 0 nút cũ, F5 ẩn sạch cả hộp", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    localStorage.setItem(
      "yi_soulmate_layers_v1:guest",
      JSON.stringify({
        dilemma: { concern: "suc_khoe" },
        location: { birth_place: "Hà Nội" },
      }),
    );

    mountKhay({
      isLoggedIn: false,
      personKey: "p_guest_last_step",
      activePerson: { birth_datetime_local: "1994-07-08T10:00", gender: "nam" },
    });
    await nextTick();

    expect(host.querySelector('[data-test="kmc-step-concern"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-province"]')).toBeNull();
    const btnDung = host.querySelector('[data-test="kmc-fb-dung"]');
    expect(btnDung).not.toBeNull();

    btnDung.click();
    await flushPromises();
    await nextTick();

    expect(fetchMock).not.toHaveBeenCalled();
    expect(host.querySelector(".kmc-tray")).not.toBeNull();
    expect(host.querySelector(".kmc-head")).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-fb-status"]')?.textContent).toBe(
      "Đã lưu tạm trên máy này — đăng nhập để đồng bộ xuyên thiết bị.",
    );
    expect(host.querySelector('[data-test="kmc-step-concern"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-province"]')).toBeNull();
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();
    expect(host.querySelectorAll("button")).toHaveLength(0);
    expect(host.querySelectorAll("select")).toHaveLength(0);

    // Mô phỏng F5: unmount + resetModules (giữ nguyên localStorage)
    app.unmount();
    host.remove();
    vi.resetModules();
    const { default: KhayMotChamFresh } = await import("./KhayMotCham.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(KhayMotChamFresh, {
      isLoggedIn: false,
      personKey: "p_guest_last_step",
      activePerson: { birth_datetime_local: "1994-07-08T10:00", gender: "nam" },
    });
    app.mount(host);
    await nextTick();

    expect(host.querySelector(".kmc-tray")).toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("xử lý êm HTTP 401, 503 và mất mạng — không lộ JSON thô, không crash", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({
        ok: false,
        status: 401,
        json: async () => ({ detail: '{"raw":"secret"}' }),
      })
      .mockResolvedValueOnce({
        ok: false,
        status: 503,
        json: async () => ({ detail: "internal_gate_off" }),
      })
      .mockRejectedValueOnce(new Error("Network down"));
    vi.stubGlobal("fetch", fetchMock);

    mountKhay({ isLoggedIn: true, personKey: "p_user_err", concern: "quyet_dinh" });
    await nextTick();

    const btnKhac = host.querySelector('[data-test="kmc-fb-khac"]');
    btnKhac.click();
    await flushPromises();
    await nextTick();

    const status1 = host.querySelector('[data-test="kmc-fb-status"]').textContent;
    expect(status1).toContain("đăng nhập");
    expect(status1).not.toContain("{");
    expect(status1).not.toContain("secret");
    expect(btnKhac.getAttribute("aria-pressed")).toBe("false");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).outcome).toBe("chua_khop");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).domain).toBe("thoi_diem_phuong_vi");

    btnKhac.click();
    await flushPromises();
    await nextTick();
    const status2 = host.querySelector('[data-test="kmc-fb-status"]').textContent;
    expect(status2).toContain("kiểm định");
    expect(status2).not.toContain("internal_gate_off");

    btnKhac.click();
    await flushPromises();
    await nextTick();
    const status3 = host.querySelector('[data-test="kmc-fb-status"]').textContent;
    expect(status3).toContain("Chưa kết nối được máy chủ");
    expect(status3).not.toContain("Network down");
  });

  it("tuân thủ cổng thẩm mỹ & chạm mobile: nút >= 44px, token --read-*, 0 tím AI, 0 bảng giá xu", () => {
    const vueSrc = fs.readFileSync(COMPONENT_PATH, "utf8");
    const compSrc = fs.readFileSync(COMPOSABLE_PATH, "utf8");

    expect(vueSrc).toMatch(/\.kmc-chip[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.kmc-select[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toContain("var(--read-surface)");
    expect(vueSrc).toContain("var(--read-text)");
    expect(vueSrc).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc|purple|violet|indigo/i);
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(compSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(vueSrc).toContain("box-sizing: border-box");
    expect(vueSrc).toContain("flex-wrap: wrap");
    expect(vueSrc).not.toMatch(/(?:^|[;\s])(?:-webkit-)?(?:backdrop-filter|filter|transform|perspective|contain|will-change|container-type)\s*:/i);
  });
});
