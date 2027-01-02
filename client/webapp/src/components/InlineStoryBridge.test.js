import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  CADENCE_BEATS,
  CADENCE_DEFER_KEY,
  CADENCE_INDUSTRIES,
  CADENCE_PROVINCES,
  CADENCE_ROLES,
  LIFE_CONCERN_CARDS,
  buildDeterministicBridgeEcho,
  buildThanSoCastPayload,
  pickActiveBridges,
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
    expect(typeof CADENCE_DEFER_KEY).toBe("string");
    expect(CADENCE_DEFER_KEY.length).toBeGreaterThan(5);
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

  it("ánh xạ sạch dữ liệu sang hợp đồng POST /api/than-so/cast và lưu trạng thái để lúc khác", () => {
    const payload = buildThanSoCastPayload({
      full_birth_name: "  Nguyễn Minh An ",
      current_name: " Minh An ",
      birth_date: "1994-05-12",
      target_year: 2027,
    });
    expect(payload).toEqual({
      name: "Nguyễn Minh An",
      birth_date: "1994-05-12",
      current_name: "Minh An",
      target_year: 2027,
      name_order: "vn",
    });

    const cadence = useSoulmateCadence({ sessionLimit: 2 });
    expect(cadence.activeBridges.value.map((b) => b.id)).toEqual([
      "beat_1_name",
      "beat_2_career_place",
    ]);
    cadence.deferBeat("beat_1_name");
    expect(JSON.parse(localStorage.getItem(CADENCE_DEFER_KEY))).toEqual(["beat_1_name"]);
    expect(cadence.activeBridges.value.map((b) => b.id)).toEqual([
      "beat_2_career_place",
      "beat_3_dilemma_check",
    ]);
    cadence.markCompleted("beat_2_career_place");
    expect(cadence.activeBridges.value.map((b) => b.id)).toEqual([
      "beat_3_dilemma_check",
      "beat_4_season_return",
    ]);
  });
});

describe("InlineStoryBridge.vue — nếp gấp giấy tương tác nhẹ trong mạch đọc", () => {
  it("beat_1_name: nhập họ tên khai sinh + tên thường gọi, hiện echo < 30ms và emit bridge-submit / tim-gio-sinh", async () => {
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

    const form = host.querySelector('[data-test="isb-form-name"]');
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await nextTick();
    expect(host.querySelector('[data-test="isb-name-error"]').textContent).toContain("điền");
    expect(submits).toHaveLength(0);

    const birthInput = host.querySelector('[data-test="isb-input-birth-name"]');
    const currentInput = host.querySelector('[data-test="isb-input-current-name"]');
    birthInput.value = "Trần Gia Bảo";
    birthInput.dispatchEvent(new Event("input"));
    currentInput.value = "Gia Bảo";
    currentInput.dispatchEvent(new Event("input"));

    const start = performance.now();
    form.dispatchEvent(new Event("submit", { cancelable: true }));
    await nextTick();
    const elapsed = performance.now() - start;

    expect(elapsed).toBeLessThan(30);
    expect(fetchMock).not.toHaveBeenCalled();
    expect(submits).toHaveLength(1);
    expect(submits[0].beatId).toBe("beat_1_name");
    expect(submits[0].payload.full_birth_name).toBe("Trần Gia Bảo");
    expect(submits[0].payload.current_name).toBe("Gia Bảo");
    expect(submits[0].payload.than_so_payload.name).toBe("Trần Gia Bảo");
    expect(submits[0].payload.than_so_payload.target_year).toBe(2027);
    expect(host.querySelector('[data-test="isb-echo"]').textContent).toContain("Trần Gia Bảo");

    host.querySelector('[data-test="isb-open-tim-gio-sinh"]').click();
    expect(timGio).toEqual([{ beatId: "beat_1_name" }]);
  });

  it("beat_2_career_place: chọn 1 chạm vị thế × ngành × tỉnh thành, hiện echo ngay và không gọi mạng", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const submits = [];

    mountBridge(
      { beatId: "beat_2_career_place" },
      { onBridgeSubmit: (p) => submits.push(p) },
    );
    await nextTick();

    expect(host.querySelectorAll('[data-test^="isb-role-"]')).toHaveLength(6);
    expect(host.querySelectorAll('[data-test^="isb-industry-"]')).toHaveLength(6);

    const roleBtn = host.querySelector('[data-test="isb-role-chu_dn"]');
    const indBtn = host.querySelector('[data-test="isb-industry-thuong_mai_xnk"]');
    roleBtn.click();
    await nextTick();
    indBtn.click();
    await nextTick();

    const select = host.querySelector('[data-test="isb-province-select"]');
    select.value = "Đà Nẵng";
    select.dispatchEvent(new Event("change"));
    await nextTick();

    expect(roleBtn.getAttribute("aria-pressed")).toBe("true");
    expect(indBtn.getAttribute("aria-pressed")).toBe("true");
    expect(submits[submits.length - 1]).toEqual({
      beatId: "beat_2_career_place",
      payload: {
        role: "chu_dn",
        industry: "thuong_mai_xnk",
        province: "Đà Nẵng",
      },
    });
    const echo = host.querySelector('[data-test="isb-echo"]').textContent;
    expect(echo).toContain("Chủ doanh nghiệp");
    expect(echo).toContain("Thương mại & XNK");
    expect(echo).toContain("Đà Nẵng");
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("beat_3_dilemma_check: 2 nút gật đầu tâm giao & 6 thẻ tâm sự hoạt động đúng", async () => {
    const submits = [];
    mountBridge(
      { beatId: "beat_3_dilemma_check" },
      { onBridgeSubmit: (p) => submits.push(p) },
    );
    await nextTick();

    expect(host.querySelectorAll('[data-test^="isb-concern-"]')).toHaveLength(6);
    const yesBtn = host.querySelector('[data-test="isb-nod-dung"]');
    const diffBtn = host.querySelector('[data-test="isb-nod-khac"]');
    const cardBtn = host.querySelector('[data-test="isb-concern-giu_an_toan_tien"]');

    yesBtn.click();
    await nextTick();
    expect(yesBtn.getAttribute("aria-pressed")).toBe("true");
    expect(diffBtn.getAttribute("aria-pressed")).toBe("false");

    cardBtn.click();
    await nextTick();
    expect(cardBtn.getAttribute("aria-pressed")).toBe("true");
    expect(submits[submits.length - 1]).toEqual({
      beatId: "beat_3_dilemma_check",
      payload: { nod: "dung", concern: "giu_an_toan_tien" },
    });
    expect(host.querySelector('[data-test="isb-echo"]').textContent).toContain("Giữ an toàn tiền");

    diffBtn.click();
    await nextTick();
    expect(diffBtn.getAttribute("aria-pressed")).toBe("true");
    expect(yesBtn.getAttribute("aria-pressed")).toBe("false");
  });

  it("beat_4_season_return & nút Để lúc khác phát đúng sự kiện và ẩn gọn khi tạm gác", async () => {
    const deferred = [];
    const family = [];
    const mirror = [];
    const submits = [];
    const timGio = [];

    mountBridge(
      { beatId: "beat_4_season_return" },
      {
        onBridgeDefer: (p) => deferred.push(p),
        onBridgeOpenFamily: (p) => family.push(p),
        onBridgeOpenMirror: (p) => mirror.push(p),
        onBridgeSubmit: (p) => submits.push(p),
        onBridgeOpenTimGioSinh: (p) => timGio.push(p),
      },
    );
    await nextTick();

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

    host.querySelector('[data-test="isb-defer"]').click();
    await nextTick();
    expect(deferred).toEqual([{ beatId: "beat_4_season_return" }]);
    expect(host.querySelector('[data-test="isb-beat_4_season_return"]')).toBeNull();
  });

  it("khóa tĩnh vệ sinh: 0 v-html, 0 new RegExp(, 0 fetch LLM, 0 tím AI, 0 từ cấm UI, nút >= 44px", () => {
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

    // Không lọt từ ngữ kỹ thuật, tiền ảo hoặc tên công cụ nội bộ trong giao diện khách đọc.
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])/iu);
    expect(vueSrc).not.toMatch(/Hermes|token|LLM|ADR-|SP_|urn:yi:/i);
    expect(vueSrc).not.toMatch(/(?:^|[^\p{L}\p{N}])AI(?:$|[^\p{L}\p{N}])/u);
    expect(vueSrc).not.toMatch(/[这那们说为与过对时国来发经]/u);
  });
});
