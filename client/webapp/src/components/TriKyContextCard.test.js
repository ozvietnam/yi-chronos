import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  ACTIVE_DILEMMAS,
  CAREER_INDUSTRIES,
  CAREER_ROLES,
  LAYER8_SCHEMA,
  SOULMATE_RINGS,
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
});

describe("useSoulmateProfile — lưu máy chủ & fallback localStorage", () => {
  it("gửi PATCH /api/auth/my/persons/{id}/layer khi đăng nhập và fallback local khi 404/405", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce({ ok: true, status: 200 })
      .mockResolvedValueOnce({ ok: false, status: 404 })
      .mockResolvedValueOnce({ ok: false, status: 405 });

    const profile = useSoulmateProfile({ personId: "p_01", isLoggedIn: true });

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
    const stored = JSON.parse(localStorage.getItem("yi_soulmate_layers_v1:p_01"));
    expect(stored.dilemma).toEqual({ active_dilemma: "doi_viec" });

    const r3 = await profile.saveLayer(
      "location",
      { birth_place: "Đà Nẵng" },
      { fetchFn: fetchMock },
    );
    expect(r3).toMatchObject({ ok: true, persisted: "local", fallbackStatus: 405 });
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
