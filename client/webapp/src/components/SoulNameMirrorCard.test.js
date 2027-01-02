import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";
import { afterEach, describe, expect, it, vi } from "vitest";
import SoulNameMirrorCard from "./SoulNameMirrorCard.vue";

const COMPONENT_PATH = path.resolve(__dirname, "SoulNameMirrorCard.vue");

let app = null;
let host = null;

function mountCard(props = {}, listeners = {}) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(SoulNameMirrorCard, { ...props, ...listeners });
  app.mount(host);
  return host;
}

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  vi.unstubAllGlobals();
});

describe("SoulNameMirrorCard.vue — Gương Họ Tên tất định & Cảnh báo Giờ Mặt Trời ±18 phút", () => {
  it("ẩn gọn khi chưa có họ tên và giờ sinh nằm giữa canh", async () => {
    mountCard({
      birthDatetimeLocal: "1990-05-10T08:00",
      birthProvince: "Hà Nội",
    });
    await nextTick();
    expect(host.querySelector('[data-test="soul-name-mirror-card"]')).toBeNull();
  });

  it("tính nhẹ cục bộ 0 mạng, hiển thị bền khi có fullBirthName & currentName", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);

    mountCard({
      fullBirthName: "Nguyễn Minh An",
      currentName: "Minh An",
      birthDate: "1990-05-10",
      birthDatetimeLocal: "1990-05-10T08:00",
      birthProvince: "Hà Nội",
    });
    await nextTick();

    expect(fetchSpy).not.toHaveBeenCalled();
    expect(host.querySelector('[data-test="smm-birth-name"]')?.textContent?.trim()).toBe("Nguyễn Minh An");
    expect(host.querySelector('[data-test="smm-current-name"]')?.textContent).toContain("Minh An");
    expect(host.querySelector('[data-test="smm-tile-life_path"] .smm-tile-val')?.textContent?.trim()).toBe("7");
    expect(host.querySelector('[data-test="smm-tile-py2027"] .smm-tile-val')?.textContent?.trim()).toBe("8");
    expect(host.querySelector('[data-test="smm-tile-expression"]')).not.toBeNull();
    expect(host.querySelector('[data-test="smm-tile-soul_urge"]')).not.toBeNull();
    expect(host.querySelector('[data-test="smm-tile-personality"]')).not.toBeNull();
    expect(host.querySelector('[data-test="smm-name-shift"]')).not.toBeNull();
    expect(host.querySelector('[data-test="smm-archetype"]')).not.toBeNull();
    expect(host.querySelector('[data-test="smm-solar-warning"]')).toBeNull();
  });

  it("ưu tiên tái sử dụng apiSnapshot từ /api/than-so/cast khi có", async () => {
    mountCard({
      fullBirthName: "Trần Gia Bảo",
      birthDate: "1994-06-20",
      apiSnapshot: {
        life_path: 11,
        expression: 5,
        soul_urge: 3,
        personality: 2,
        personal_year_2027: 9,
      },
    });
    await nextTick();

    expect(host.textContent).toContain("Đã đồng bộ bảng tính");
    expect(host.querySelector('[data-test="smm-tile-life_path"] .smm-tile-val')?.textContent?.trim()).toBe("11");
    expect(host.querySelector('[data-test="smm-tile-expression"] .smm-tile-val')?.textContent?.trim()).toBe("5");
    expect(host.querySelector('[data-test="smm-tile-py2027"] .smm-tile-val')?.textContent?.trim()).toBe("9");
  });

  it("cảnh báo Giờ Mặt Trời sát mép ±18 phút (20/03) & vượt ranh đổi canh tại Đà Nẵng (05/11: 08:50 -> Tỵ)", async () => {
    let opened = 0;
    mountCard(
      {
        birthDatetimeLocal: "1995-03-20T08:50",
        timezone: "Asia/Ho_Chi_Minh",
        birthProvince: "Đà Nẵng",
      },
      { onOpenTimGioSinh: () => { opened += 1; } },
    );
    await nextTick();

    const nearWarn = host.querySelector('[data-test="smm-solar-warning"]');
    expect(nearWarn).not.toBeNull();
    expect(nearWarn.classList.contains("is-crossed")).toBe(false);
    expect(nearWarn.textContent).toContain("Đà Nẵng");
    expect(nearWarn.textContent).toContain("±18 phút");

    nearWarn.querySelector('[data-test="smm-open-tim-gio"]').click();
    await nextTick();
    expect(opened).toBe(1);

    app.unmount();
    host.remove();
    mountCard({
      birthDatetimeLocal: "1995-11-05T08:50",
      timezone: "Asia/Ho_Chi_Minh",
      birthProvince: "Đà Nẵng",
    });
    await nextTick();
    const crossedWarn = host.querySelector('[data-test="smm-solar-warning"]');
    expect(crossedWarn).not.toBeNull();
    expect(crossedWarn.classList.contains("is-crossed")).toBe(true);
    expect(crossedWarn.textContent).toContain("Đà Nẵng");
    expect(crossedWarn.textContent).toContain("Thìn");
    expect(crossedWarn.textContent).toContain("Tỵ");
  });

  it("cảnh báo sát mép ±18 phút khi chưa có tỉnh/thành & lưu ý Etc/GMT-8, không crash với ngày giờ lỗi", async () => {
    mountCard({
      birthDatetimeLocal: "1970-06-15T07:05",
      timezone: "Etc/GMT-8",
    });
    await nextTick();
    const warn = host.querySelector('[data-test="smm-solar-warning"]');
    expect(warn).not.toBeNull();
    expect(warn.textContent).toContain("đồng hồ lịch sử");

    app.unmount();
    host.remove();
    mountCard({
      birthDatetimeLocal: "not-a-date",
      birthProvince: "Không tồn tại",
      birthLongitude: "NaN",
    });
    await nextTick();
    expect(host.querySelector('[data-test="soul-name-mirror-card"]')).toBeNull();
  });

  it("tuân thủ khóa tĩnh: 0 v-html, 0 new RegExp, 0 tím AI, 0 xu/chat/LLM, vùng chạm >= 44px, chữ >= 0.75rem", () => {
    const src = fs.readFileSync(COMPONENT_PATH, "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toContain("new RegExp(");
    expect(src).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd|#a5b4fc|purple|violet|indigo/i);
    expect(src).not.toMatch(/(?:^|[^\p{L}\p{N}])xu(?:$|[^\p{L}\p{N}])|Hermes|LLM|ADR-\d+|SP_|urn:yi:/iu);
    expect(src).toContain("var(--read-surface)");
    expect(src).toContain("var(--read-text)");
    expect(src).toContain(":focus-visible");
    expect(src).toMatch(/\.smm-solar-btn[\s\S]*?min-height:\s*44px/);
  });
});
