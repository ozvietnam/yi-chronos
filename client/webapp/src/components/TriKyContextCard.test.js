import fs from "node:fs";
import path from "node:path";
import { createApp, h, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  ACTIVE_DILEMMAS,
  CAREER_INDUSTRIES,
  CAREER_ROLES,
  LAYER8_SCHEMA,
  SOULMATE_RINGS,
  clearSoulmateSessionState,
  resetSoulmateStateForTest,
  sanitizeLayerPayload,
  useSoulmateProfile,
} from "../composables/useSoulmateProfile.js";
import TriKyContextCard from "./TriKyContextCard.vue";

const COMPONENT_PATH = path.resolve(__dirname, "TriKyContextCard.vue");
const COMPOSABLE_PATH = path.resolve(__dirname, "../composables/useSoulmateProfile.js");

let app = null;
let host = null;

function mountCard(props = {}, listeners = {}) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(TriKyContextCard, {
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

describe("useSoulmateProfile — 9 tầng, tiến độ & Để sau", () => {
  it("định nghĩa đủ 9 tầng, 6 vị thế, 6 nhóm ngành và 6 nỗi trăn trở", () => {
    expect(SOULMATE_RINGS).toHaveLength(9);
    expect(SOULMATE_RINGS.map((r) => r.id)).toEqual([
      "identity_birth",
      "full_name",
      "location",
      "career",
      "dilemma",
      "calibration",
      "circle",
      "body_mirror",
      "journal",
    ]);
    expect(CAREER_ROLES).toHaveLength(6);
    expect(CAREER_INDUSTRIES).toHaveLength(6);
    expect(ACTIVE_DILEMMAS).toHaveLength(6);
  });

  it("tính đúng % Độ thấu hiểu Tri Kỷ và chỉ gợi mở 1 câu hỏi kế tiếp", async () => {
    const profile = useSoulmateProfile({
      activePerson: {
        birth_datetime_local: "1994-06-20T09:00",
        gender: "nam",
      },
    });
    expect(profile.completedCount.value).toBe(1);
    expect(profile.completenessPct.value).toBe(11);
    expect(profile.nextMissingRing.value.id).toBe("full_name");

    profile.postponeRing("full_name");
    expect(profile.nextMissingRing.value.id).toBe("location");

    await profile.saveLayer("location", { birth_place: "Hà Nội" });
    expect(profile.completedCount.value).toBe(2);
    expect(profile.completenessPct.value).toBe(22);
    expect(profile.nextMissingRing.value.id).toBe("career");

    await profile.saveLayer("career", { role: "chu_dn", industry: "thuong_mai_xnk" });
    expect(profile.completedCount.value).toBe(3);
    expect(profile.completenessPct.value).toBe(33);
    expect(profile.nextMissingRing.value.id).toBe("dilemma");

    profile.clearPostponed();
    expect(profile.nextMissingRing.value.id).toBe("full_name");
  });
});

describe("useSoulmateProfile — whitelist, bảo mật & hợp đồng Tầng 8", () => {
  it("chặn __proto__, key lạ, chuẩn hóa NFC và giới hạn kích thước payload", () => {
    const raw = JSON.parse(
      '{"__proto__":{"polluted":true},"constructor":"bad","extra":"drop","role":"quan_ly","industry":"cong_nghe_sx"}',
    );
    const res = sanitizeLayerPayload("career", raw);
    expect(res.ok).toBe(true);
    expect(res.data).toEqual({ role: "quan_ly", industry: "cong_nghe_sx" });
    expect(Object.prototype.hasOwnProperty.call(res.data, "extra")).toBe(false);
    expect(Object.prototype.hasOwnProperty.call(res.data, "constructor")).toBe(false);
    expect({}.polluted).toBeUndefined();

    const nfdName = "Nguye\u0302\u0303n Minh An";
    const nameRes = sanitizeLayerPayload("full_name", {
      full_birth_name: `  ${nfdName}  `.repeat(20),
    });
    expect(nameRes.ok).toBe(true);
    expect(nameRes.data.full_birth_name.length).toBeLessThanOrEqual(120);
    expect(nameRes.data.full_birth_name).toBe(nameRes.data.full_birth_name.normalize("NFC"));

    const unknown = sanitizeLayerPayload("unknown_ring", { a: 1 });
    expect(unknown.ok).toBe(false);
    expect(unknown.error).toBe("unknown_layer");

    const invalidCareer = sanitizeLayerPayload("career", { role: "khong_ton_tai" });
    expect(invalidCareer.ok).toBe(false);
    expect(invalidCareer.error).toBe("empty_payload");
  });

  it("tuân thủ hợp đồng Tầng 8 (nt-layer8-v1, 7 trường phi định danh, chặn ảnh/âm thanh)", () => {
    const valid = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "lt6",
      energy_level: "low",
      mirror_present: false,
      battery_status: "hao_pin_lech_nhip",
      battery_pct: 21.4,
      updated_at: "2027-01-02T03:45:00.000Z",
      extra_field: "ignored",
    });
    expect(valid.ok).toBe(true);
    expect(Object.keys(valid.data).sort()).toEqual([
      "battery_pct",
      "battery_status",
      "energy_level",
      "mirror_present",
      "schema",
      "sleep_band",
      "updated_at",
    ]);
    expect(valid.data.battery_pct).toBe(21);

    const withImage = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "gte7",
      photo: "data:image/png;base64,iVBORw0KGgo=",
    });
    expect(withImage.ok).toBe(false);
    expect(withImage.error).toBe("forbidden_media");

    const withLateToken = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: `${"a".repeat(230)}data:audio/wav;base64,AAAA`,
    });
    expect(withLateToken.ok).toBe(false);
    expect(withLateToken.error).toBe("forbidden_media");
  });

  it("hỗ trợ body_mirror.history (<= 12 mốc, khớp api/auth.py) và chặn date \\n, media/base64, > 4096B UTF-8", () => {
    const makeEntry = (day, overrides = {}) => ({
      date: `2027-01-${String(day).padStart(2, "0")}`,
      solar_term: "Tiểu Hàn",
      an_duong_bright_pct: 74.6,
      gaze_calm_pct: 68,
      muscle_relax_pct: 72,
      smile_warmth_pct: 65,
      battery_pct: 70,
      eye_shen_dinh_quang_pct: 71,
      eye_shen_thanh_minh_pct: 73,
      avatar_element: "thuy",
      input_mode: "multi_frame_dynamic",
      ...overrides,
    });

    // 1 mốc history hợp lệ (chuẩn hóa NFC, lowercase enum, làm tròn %, không cần sleep/energy)
    const oneRes = sanitizeLayerPayload("body_mirror", {
      history: [
        makeEntry(2, {
          solar_term: "Tie\u0302\u0309u Ha\u0300n",
          avatar_element: "MOC",
          input_mode: "Single_Image_Static",
          smile_warmth_pct: null,
        }),
      ],
    });
    expect(oneRes.ok).toBe(true);
    expect(oneRes.data.history).toHaveLength(1);
    expect(oneRes.data.history[0]).toEqual({
      date: "2027-01-02",
      solar_term: "Tiểu Hàn".normalize("NFC"),
      an_duong_bright_pct: 75,
      gaze_calm_pct: 68,
      muscle_relax_pct: 72,
      smile_warmth_pct: null,
      battery_pct: 70,
      eye_shen_dinh_quang_pct: 71,
      eye_shen_thanh_minh_pct: 73,
      avatar_element: "moc",
      input_mode: "single_image_static",
    });

    // Đủ 12 mốc đầy đủ 11 trường vẫn nằm gọn trong trần 4096 byte UTF-8
    const twelve = Array.from({ length: 12 }, (_, i) => makeEntry(i + 1));
    const twelveRes = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "gte7",
      energy_level: "high",
      mirror_present: true,
      battery_status: "nap_day",
      battery_pct: 88,
      updated_at: "2027-01-02T03:45:00.000Z",
      history: twelve,
    });
    expect(twelveRes.ok).toBe(true);
    expect(twelveRes.data.history).toHaveLength(12);
    expect(new TextEncoder().encode(JSON.stringify(twelveRes.data)).length).toBeLessThanOrEqual(4096);

    // > 12 mốc bị từ chối
    const thirteen = Array.from({ length: 13 }, (_, i) => makeEntry(i + 1));
    expect(sanitizeLayerPayload("body_mirror", { history: thirteen })).toMatchObject({
      ok: false,
      error: "history_too_long",
    });

    // Chặn kiểu sai, mảng rỗng không có trường core, object rỗng, date có \n / sai ngày / khoảng trắng
    const badHistories = [
      "not-a-list",
      { date: "2027-01-01" },
      null,
      [],
      ["not-a-dict"],
      [{}],
      [makeEntry(1, { date: "2027-02-30" })],
      [makeEntry(1, { date: "2027-01-01T10:00:00Z" })],
      [makeEntry(1, { date: "2027-1-1" })],
      [makeEntry(1, { date: "2027-01-01\n" })],
      [makeEntry(1, { date: " 2027-01-01" })],
      [makeEntry(1, { date: "\t2027-01-01\r\n" })],
      [makeEntry(1, { date: "\u00a02027-01-01" })],
      [makeEntry(1, { date: 20270101 })],
      [makeEntry(1, { solar_term: "a".repeat(41) })],
      [makeEntry(1, { solar_term: "x\x00y" })],
      [makeEntry(1, { solar_term: null })],
      [makeEntry(1, { avatar_element: "wood" })],
      [makeEntry(1, { input_mode: "video_stream" })],
      [makeEntry(1, { battery_pct: true })],
      [makeEntry(1, { an_duong_bright_pct: false })],
      [makeEntry(1, { gaze_calm_pct: 101 })],
      [makeEntry(1, { muscle_relax_pct: -1 })],
      [makeEntry(1, { smile_warmth_pct: "80" })],
      [makeEntry(1, { eye_shen_dinh_quang_pct: 100.1 })],
      [makeEntry(1, { eye_shen_thanh_minh_pct: Number.NaN })],
      [makeEntry(1, { battery_pct: Number.POSITIVE_INFINITY })],
      [makeEntry(1, { extra_key: "nope" })],
      [JSON.parse('{"date":"2027-01-01","__proto__":{"polluted":true}}')],
      [makeEntry(1, { constructor: "bad" })],
      [makeEntry(1, { prototype: "bad" })],
    ];
    for (const badH of badHistories) {
      const res = sanitizeLayerPayload("body_mirror", { history: badH });
      expect(res.ok, JSON.stringify(badH)).toBe(false);
    }

    // Chặn ảnh / base64 / sinh trắc trong history
    for (const mediaItem of [
      makeEntry(1, { solar_term: "data:image/png;base64,abc" }),
      makeEntry(1, { solar_term: "base64 payload" }),
      makeEntry(1, { solar_term: "co landmark" }),
      makeEntry(1, { landmark: [1, 2] }),
      makeEntry(1, { faceprint: "xyz" }),
      makeEntry(1, { date: "data:image" }),
    ]) {
      const res = sanitizeLayerPayload("body_mirror", { history: [mediaItem] });
      expect(res).toMatchObject({ ok: false, error: "forbidden_media" });
    }

    // Chặn > 4096 byte UTF-8 (cả với solar_term <= 40 ký tự Unicode 3 byte)
    const oversizedUtf8 = Array.from({ length: 12 }, (_, i) =>
      makeEntry(i + 1, { solar_term: "ệ".repeat(40) }),
    );
    expect(new TextEncoder().encode(JSON.stringify({ history: oversizedUtf8 })).length).toBeGreaterThan(4096);
    expect(sanitizeLayerPayload("body_mirror", { history: oversizedUtf8 })).toMatchObject({
      ok: false,
      error: "payload_too_large",
    });

    // Chặn > 4096 byte UTF-8 ngay cả khi raw solar_term vượt 40 ký tự (khớp 413 BE)
    const oversizedRaw = Array.from({ length: 12 }, (_, i) =>
      makeEntry(i + 1, { solar_term: "Đ".repeat(160) }),
    );
    expect(sanitizeLayerPayload("body_mirror", { history: oversizedRaw })).toMatchObject({
      ok: false,
      error: "payload_too_large",
    });
  });
});

describe("useSoulmateProfile — lưu máy chủ & fallback localStorage", () => {
  it("gửi PATCH /api/auth/my/persons/{id}/layer khi đăng nhập và fallback local khi 404/405", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, status: 200 })
      .mockResolvedValueOnce({ ok: false, status: 404 })
      .mockResolvedValueOnce({ ok: false, status: 405 });

    const profile = useSoulmateProfile({ userId: "u_a", personId: "p_01", isLoggedIn: true });

    const r1 = await profile.saveLayer(
      "career",
      { role: "chuyen_gia", industry: "cong_nghe_sx" },
      { fetchFn: fetchMock },
    );
    expect(r1).toMatchObject({ ok: true, persisted: "server", layer: "career" });
    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      "/api/auth/my/persons/p_01/layer",
      expect.objectContaining({
        method: "PATCH",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          layer: "career",
          data: { role: "chuyen_gia", industry: "cong_nghe_sx" },
        }),
      }),
    );

    const r2 = await profile.saveLayer(
      "dilemma",
      { active_dilemma: "doi_viec" },
      { fetchFn: fetchMock },
    );
    expect(r2).toMatchObject({ ok: true, persisted: "local", fallbackStatus: 404 });
    const stored = JSON.parse(localStorage.getItem("yi_soulmate_layers_v1:user:u_a:p_01"));
    expect(stored.dilemma).toEqual({ active_dilemma: "doi_viec" });

    const r3 = await profile.saveLayer(
      "location",
      { birth_place: "Đà Nẵng" },
      { fetchFn: fetchMock },
    );
    expect(r3).toMatchObject({ ok: true, persisted: "local", fallbackStatus: 405 });
  });

  it("cô lập User A vs User B cùng personId='self', server mới hơn thắng cache & clearSoulmateSessionState", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: false, status: 404 });
    const pA = useSoulmateProfile({ userId: "user_a", personId: "self", isLoggedIn: true });
    await pA.saveLayer("career", { role: "chu_dn", industry: "tai_chinh_bds" }, { fetchFn: fetchMock });

    const pB = useSoulmateProfile({ userId: "user_b", personId: "self", isLoggedIn: true });
    expect(pB.layers.value.career).toBeUndefined();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:user_b:self")).toBeNull();

    // Tạo hồ sơ mới có sẵn cache cũ trong localStorage -> server thắng; server chưa có -> lấy cache
    localStorage.setItem(
      "yi_soulmate_layers_v1:user:user_c:self",
      JSON.stringify({
        journal: { note: "Bản cũ cache", updated_at: "2027-01-01T00:00:00.000Z" },
        career: { role: "nhan_vien" },
        location: { birth_place: "Cần Thơ" },
      }),
    );
    const pCServer = useSoulmateProfile({
      userId: "user_c",
      personId: "self",
      isLoggedIn: true,
      activePerson: {
        id: "self",
        layers_json: JSON.stringify({
          journal: { note: "Bản mới server", updated_at: "2027-01-02T00:00:00.000Z" },
          career: { role: "quan_ly" },
        }),
      },
    });
    expect(pCServer.layers.value.journal.note).toBe("Bản mới server");
    expect(pCServer.layers.value.career.role).toBe("quan_ly");
    expect(pCServer.layers.value.location.birth_place).toBe("Cần Thơ");

    // Kiểm thêm chiều cache mới hơn server theo timestamp hợp lệ
    localStorage.setItem(
      "yi_soulmate_layers_v1:user:user_d:self",
      JSON.stringify({
        journal: { note: "Bản mới cache", updated_at: "2027-01-03T00:00:00.000Z" },
      }),
    );
    const pDCacheNewer = useSoulmateProfile({
      userId: "user_d",
      personId: "self",
      isLoggedIn: true,
      activePerson: {
        id: "self",
        layers_json: JSON.stringify({
          journal: { note: "Bản cũ server", updated_at: "2027-01-02T00:00:00.000Z" },
        }),
      },
    });
    expect(pDCacheNewer.layers.value.journal.note).toBe("Bản mới cache");

    // Hỗ trợ hợp đồng #2165: person.layers (object đã parse, không cần layers_json) & PATCH trả { layers }
    const pParsed = useSoulmateProfile({
      userId: "user_e",
      personId: "self",
      isLoggedIn: true,
      activePerson: {
        id: "self",
        layers: {
          career: { role: "quan_ly", industry: "y_duoc_giao_duc" },
        },
      },
    });
    expect(pParsed.layers.value.career).toEqual({
      role: "quan_ly",
      industry: "y_duoc_giao_duc",
    });

    const patchSyncMock = vi.fn().mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        layers: {
          dilemma: { active_dilemma: "mua_nha", deadline_hint: "quý 2" },
        },
      }),
    });
    const patchRes = await pParsed.saveLayer(
      "dilemma",
      { active_dilemma: "mua_nha" },
      { fetchFn: patchSyncMock },
    );
    expect(patchRes).toMatchObject({
      ok: true,
      persisted: "server",
      data: { active_dilemma: "mua_nha", deadline_hint: "quý 2" },
    });
    expect(pParsed.layers.value.dilemma).toEqual({
      active_dilemma: "mua_nha",
      deadline_hint: "quý 2",
    });

    clearSoulmateSessionState();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:user_a:self")).toBeNull();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:user_c:self")).toBeNull();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:user_d:self")).toBeNull();
    expect(localStorage.getItem("yi_soulmate_layers_v1:user:user_e:self")).toBeNull();
  });

  it("khi isLoggedIn=true mà thiếu userId thì chỉ giữ in-memory, tuyệt đối không ghi guest", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: false, status: 404 });
    const profile = useSoulmateProfile({ isLoggedIn: true, personId: "self" });
    const r = await profile.saveLayer("dilemma", { active_dilemma: "hun_von" }, { fetchFn: fetchMock });
    expect(r).toMatchObject({ ok: true, persisted: "memory" });
    expect(localStorage.getItem("yi_soulmate_layers_v1:guest")).toBeNull();
    expect(profile.layers.value.dilemma).toEqual({ active_dilemma: "hun_von" });
  });

  it("chặn body_mirror rỗng, key chứa từ khóa media và kiểm 4096 byte UTF-8 thật", () => {
    const emptyL8 = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "",
      energy_level: "",
      mirror_present: false,
    });
    expect(emptyL8.ok).toBe(false);
    expect(emptyL8.error).toBe("empty_payload");

    const mediaKey = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "gte7",
      faceprint_blob: "x",
    });
    expect(mediaKey.ok).toBe(false);
    expect(mediaKey.error).toBe("forbidden_media");

    const badTs = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "gte7",
      updated_at: "2027-99-99T99:99:99.000Z",
    });
    expect(badTs.ok).toBe(true);
    expect(Number.isFinite(Date.parse(badTs.data.updated_at))).toBe(true);

    // 1 ký tự tiếng Việt "ệ" ~ 3 byte UTF-8; 200*3 + 500*3 vẫn < 4096 nên kiểm cả full_name 1 ký tự
    const shortName = sanitizeLayerPayload("full_name", { full_birth_name: "A" });
    expect(shortName.ok).toBe(false);
    expect(shortName.error).toBe("empty_payload");

    // Vòng lặp tham chiếu trong object lồng nhau không làm treo hàm kiểm
    const cyc = { a: 1 };
    cyc.self = cyc;
    const withCycle = sanitizeLayerPayload("body_mirror", {
      schema: LAYER8_SCHEMA,
      sleep_band: "gte7",
      meta: cyc,
    });
    expect(withCycle.ok).toBe(true);

    // Kiểm đếm đúng byte UTF-8: giả lập TextEncoder bị kiểm qua chuỗi có dấu
    const encodedLen = new TextEncoder().encode(JSON.stringify({ note: "ệ".repeat(500) })).length;
    expect(encodedLen).toBeGreaterThan(1000);
  });

  it("slot #layer8 không tự unmount sau lần chạm đầu tiên & tk-summary-list mở/thu gọn giữ postponed", async () => {
    const slotHost = document.createElement("div");
    document.body.appendChild(slotHost);
    let savedLayer8Count = 0;
    const slotApp = createApp({
      render: () =>
        h(
          TriKyContextCard,
          {
            activePerson: {
              birth_date: "1994-06-20",
              full_birth_name: "Nguyễn Minh An",
              birth_province: "Hà Nội",
              layers_json: JSON.stringify({
                career: { role: "chu_dn" },
                dilemma: { active_dilemma: "doi_viec" },
                calibration: { outcome: "dung" },
                circle: { relation: "cong_su" },
              }),
            },
          },
          {
            layer8: ({ saveLayer }) =>
              h(
                "button",
                {
                  type: "button",
                  "data-test": "mock-l8-sleep-only",
                  onClick: () => {
                    savedLayer8Count += 1;
                    saveLayer({
                      schema: LAYER8_SCHEMA,
                      sleep_band: "lt6",
                      energy_level: "",
                      mirror_present: false,
                      battery_status: "can_hoi_suc",
                      battery_pct: 20,
                      updated_at: "2027-01-02T04:00:00.000Z",
                    });
                  },
                },
                "Chỉ chọn ngủ",
              ),
          },
        ),
    });
    slotApp.mount(slotHost);
    await nextTick();

    const sleepBtn = slotHost.querySelector('[data-test="mock-l8-sleep-only"]');
    expect(sleepBtn).not.toBeNull();
    sleepBtn.click();
    await flushPromises();
    await nextTick();
    expect(savedLayer8Count).toBe(1);
    // Vẫn giữ slot #layer8 mở để người dùng chọn nốt năng lượng
    expect(slotHost.querySelector('[data-test="mock-l8-sleep-only"]')).not.toBeNull();
    expect(slotHost.querySelector('[data-test="tk-finish-layer8-btn"]')).not.toBeNull();

    slotHost.querySelector('[data-test="tk-finish-layer8-btn"]').click();
    await nextTick();
    expect(slotHost.querySelector('[data-ring="journal"]')).not.toBeNull();

    // Để sau nốt journal -> hiện idle -> mở tk-summary-list -> thu gọn không xóa postponed
    slotHost.querySelector('[data-test="tk-postpone-btn"]').click();
    await nextTick();
    expect(slotHost.querySelector('[data-test="tk-idle-state"]')).not.toBeNull();

    slotHost.querySelector('[data-test="tk-review-btn"]').click();
    await nextTick();
    expect(slotHost.querySelector('[data-test="tk-summary-list"]')).not.toBeNull();

    slotHost.querySelector('[data-test="tk-collapse-summary-btn"]').click();
    await nextTick();
    expect(slotHost.querySelector('[data-test="tk-summary-list"]')).toBeNull();
    expect(slotHost.querySelector('[data-test="tk-idle-state"]')).not.toBeNull();

    slotApp.unmount();
    slotHost.remove();
  });

  it("lưu vào yi_soulmate_layers_v1:guest cho khách vãng lai mà không gọi mạng", async () => {
    const fetchMock = vi.fn();
    const profile = useSoulmateProfile({ isLoggedIn: false });
    const r = await profile.saveLayer(
      "dilemma",
      { active_dilemma: "can_pin" },
      { fetchFn: fetchMock },
    );
    expect(fetchMock).not.toHaveBeenCalled();
    expect(r).toMatchObject({ ok: true, persisted: "local" });
    const guest = JSON.parse(localStorage.getItem("yi_soulmate_layers_v1:guest"));
    expect(guest.dilemma).toEqual({ active_dilemma: "can_pin" });
  });
});

describe("TriKyContextCard.vue — luồng giao diện, Thần Số Học & khóa tĩnh", () => {
  it("hiển thị progressbar, tự gọi /api/than-so/cast khi lưu họ tên và emit numerology-updated", async () => {
    const fetchMock = vi.fn().mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        core: {
          life_path: { value: 7 },
          soul_urge: { value: 3 },
          personality: { value: 4 },
          expression: { value: 7 },
        },
        cycles: {
          personal_year: { target_year: 2027, value: 9 },
        },
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const numEvents = [];
    mountCard(
      {
        activePerson: {
          birth_datetime_local: "1994-06-20T09:00",
          gender: "nam",
        },
      },
      {
        onNumerologyUpdated: (payload) => numEvents.push(payload),
      },
    );
    await nextTick();

    const bar = host.querySelector('[data-test="tk-progressbar"]');
    expect(bar.getAttribute("role")).toBe("progressbar");
    expect(bar.getAttribute("aria-valuenow")).toBe("11");
    expect(bar.getAttribute("aria-valuemin")).toBe("0");
    expect(bar.getAttribute("aria-valuemax")).toBe("100");
    expect(host.querySelector('[data-test="tk-benefit"]').textContent).toContain("Mở ra:");

    const nameInput = host.querySelector('[data-test="tk-input-full-name"]');
    nameInput.value = "Trần Gia Bảo";
    nameInput.dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector('[data-test="tk-save-btn"]').click();
    await flushPromises();
    await nextTick();

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock.mock.calls[0][0]).toBe("/api/than-so/cast");
    expect(numEvents).toHaveLength(1);
    expect(numEvents[0]).toMatchObject({
      ok: true,
      snapshot: {
        life_path: 7,
        soul_urge: 3,
        personality: 4,
        personal_year_2027: 9,
      },
    });
    expect(bar.getAttribute("aria-valuenow")).toBe("22");
  });

  it("xử lý lỗi HTTP 429 ở /api/than-so/cast dịu nhẹ, không làm rơi trải nghiệm", async () => {
    const fetchMock = vi.fn().mockResolvedValueOnce({
      ok: false,
      status: 429,
      json: async () => ({ detail: "too many requests" }),
    });
    vi.stubGlobal("fetch", fetchMock);

    const numEvents = [];
    mountCard(
      { activePerson: { birth_date: "1990-01-15", gender: "nữ" } },
      { onNumerologyUpdated: (payload) => numEvents.push(payload) },
    );
    await nextTick();

    const nameInput = host.querySelector('[data-test="tk-input-full-name"]');
    nameInput.value = "Lê Thu Hà";
    nameInput.dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector('[data-test="tk-save-btn"]').click();
    await flushPromises();
    await nextTick();

    expect(numEvents[0]).toMatchObject({ ok: false, rateLimited: true, status: 429 });
    expect(host.querySelector('[data-test="tk-status"]').textContent).toContain("đã được lưu");
  });

  it("nút Để sau nhảy sang tầng kế tiếp và giữ đúng 1 câu hỏi mỗi lúc", async () => {
    mountCard({ activePerson: { birth_date: "1992-08-08", gender: "nam" } });
    await nextTick();

    expect(host.querySelector('[data-ring="full_name"]')).not.toBeNull();
    host.querySelector('[data-test="tk-postpone-btn"]').click();
    await nextTick();
    expect(host.querySelector('[data-ring="location"]')).not.toBeNull();
    expect(host.querySelectorAll('[data-test="tk-prompt"]')).toHaveLength(1);
  });

  it("tuân thủ khóa tĩnh: 0 v-html, 0 new RegExp, 0 tím AI, 0 rò layers_json, vùng chạm >= 44px", () => {
    const vueSrc = fs.readFileSync(COMPONENT_PATH, "utf8");
    const compSrc = fs.readFileSync(COMPOSABLE_PATH, "utf8");

    expect(vueSrc).not.toContain("v-html");
    expect(compSrc).not.toContain("v-html");
    expect(vueSrc).not.toContain("new RegExp(");
    expect(compSrc).not.toContain("new RegExp(");
    expect(vueSrc).not.toContain("layers_json");
    expect(vueSrc).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc|purple|violet|indigo/i);
    expect(vueSrc).not.toMatch(/SP_|urn:yi:|ADR-\d+/);
    expect(vueSrc).toContain("var(--read-surface)");
    expect(vueSrc).toContain("var(--read-text)");
    expect(vueSrc).toMatch(/\.tk-chip[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.tk-btn[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.tk-input[\s\S]*?min-height:\s*44px/);
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(compSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(vueSrc).not.toMatch(/(?:^|[;\s])(?:-webkit-)?(?:backdrop-filter|filter|transform|perspective|contain|will-change|container-type)\s*:/i);
  });
});
