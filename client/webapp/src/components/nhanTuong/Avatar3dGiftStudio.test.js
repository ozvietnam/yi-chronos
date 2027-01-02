import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import Avatar3dGiftStudio from "./Avatar3dGiftStudio.vue";
import UserBadge from "../UserBadge.vue";
import { currentPerson, currentUser } from "../../stores/authStore.js";
import { apiActivePersonKey, apiPersons } from "../../stores/userDataStore.js";
import { buildAvatarBadgeStorageKey } from "../../utils/avatarBadgeLocal.js";

function mountStudio(props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(Avatar3dGiftStudio, props);
  app.mount(host);
  return {
    app,
    host,
    unmount() {
      app.unmount();
      host.remove();
    },
  };
}

afterEach(() => {
  window.localStorage.clear();
  currentUser.value = null;
  currentPerson.value = null;
  apiPersons.value = [];
  apiActivePersonKey.value = null;
  vi.restoreAllMocks();
});

describe("Avatar3dGiftStudio (0066-B)", () => {
  it("hiển thị 5 chất liệu Ngũ Hành, chuyển nguồn 1 ảnh tĩnh / 5 góc 3D, fallback SVG khi thiếu WebGL và 0 gọi mạng", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const exported = [];
    const mounted = mountStudio({
      sourceMode: "single_image_static",
      initialElement: "tho",
      symmetryScore: 86,
      solarTermVi: "Lập Xuân",
      onExported: (payload) => exported.push(payload),
    });
    await nextTick();

    // Kiểm đủ 5 nút chất liệu
    for (const id of ["kim", "moc", "thuy", "hoa", "tho"]) {
      expect(mounted.host.querySelector(`[data-test="gift-mat-${id}"]`)).not.toBeNull();
    }
    expect(mounted.host.querySelector('[data-test="gift-svg-fallback"]')).not.toBeNull();
    expect(mounted.host.querySelector('[data-test="gift-source-label"]').textContent.trim()).toBe("1 ảnh tĩnh");

    // Chuyển sang 5 góc 3D & chất liệu Ngọc Bích
    mounted.host.querySelector('[data-test="gift-mode-multi"]').click();
    mounted.host.querySelector('[data-test="gift-mat-moc"]').click();
    await nextTick();

    expect(mounted.host.querySelector('[data-test="gift-source-label"]').textContent.trim()).toBe("5 góc 3D");
    expect(mounted.host.textContent).toContain("Ngọc Bích");
    expect(mounted.host.textContent).toContain("86/100");
    expect(mounted.host.querySelectorAll('[data-test="gift-svg-fallback"] circle')).toHaveLength(8);
    expect(mounted.host.querySelector('[data-test="gift-svg-fallback"] text').getAttribute("fill")).toBe("#fffaf0");

    // Chuyển về Bạch Kim (nền sáng) -> chữ Hán dùng mực tối #14100c
    mounted.host.querySelector('[data-test="gift-mat-kim"]').click();
    await nextTick();
    expect(mounted.host.querySelector('[data-test="gift-svg-fallback"] text').getAttribute("fill")).toBe("#14100c");

    // Chuyển về 1 ảnh tĩnh -> 1 điểm quỹ đạo
    mounted.host.querySelector('[data-test="gift-mode-single"]').click();
    await nextTick();
    expect(mounted.host.querySelectorAll('[data-test="gift-svg-fallback"] circle')).toHaveLength(4);

    // Nút tải thẻ trên jsdom (không có canvas 2D) -> báo fallback an toàn, 0 throw, 0 fetch
    mounted.host.querySelector('[data-test="gift-download-btn"]').click();
    await nextTick();
    await Promise.resolve();
    await nextTick();
    expect(exported).toHaveLength(0);
    expect(mounted.host.querySelector('[data-test="gift-export-status"]').textContent).toContain("PNG");
    expect(fetchSpy).not.toHaveBeenCalled();

    mounted.unmount();
  });

  it("đóng nút hoặc unmount sẽ xóa trắng bản sao Float32Array nội bộ và không chạm nguồn truyền vào", async () => {
    const sourceMesh = new Float32Array(478 * 3);
    sourceMesh.fill(0.42);
    const fillSpy = vi.spyOn(Float32Array.prototype, "fill");
    let closed = 0;

    const mounted = mountStudio({
      meshPositions: sourceMesh,
      onClose: () => {
        closed += 1;
      },
    });
    await nextTick();

    expect(mounted.host.textContent).toContain("478 điểm cục bộ");

    mounted.host.querySelector('[data-test="gift-close-btn"]').click();
    await nextTick();

    expect(closed).toBe(1);
    expect(mounted.host.querySelector('[data-test="avatar-gift-studio"]')).toBeNull();
    // Bản sao nội bộ đã được gọi fill(0)
    expect(fillSpy).toHaveBeenCalledWith(0);
    // Không tự sửa đổi dữ liệu đang sống bên ngoài
    expect(sourceMesh[0]).toBeCloseTo(0.42, 4);

    mounted.unmount();
  });

  it("nút Đặt làm huy hiệu đại diện lưu cục bộ qua saveLocalAvatarBadge, UserBadge hiện ub-avatar-badge và 0 gọi fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    // Khách chưa đăng nhập -> nhắc đăng nhập, 0 ghi localStorage, 0 gọi fetch
    const guestMounted = mountStudio({ initialElement: "moc" });
    await nextTick();
    guestMounted.host.querySelector('[data-test="gift-save-badge-btn"]').click();
    await nextTick();
    expect(guestMounted.host.querySelector('[data-test="gift-badge-status"]').textContent).toContain("đăng nhập");
    expect(window.localStorage.length).toBe(0);
    expect(fetchSpy).not.toHaveBeenCalled();
    guestMounted.unmount();

    // Đăng nhập hồ sơ người dùng (xóa call fetch từ watcher tải danh sách hồ sơ trước khi test huy hiệu)
    currentUser.value = {
      user_id: 42,
      email: "reader@example.com",
      display_name: "An Nhiên",
      role: "user",
    };
    currentPerson.value = {
      person_key: "self",
      name: "An Nhiên",
      birth_datetime_local: "1995-03-15T08:30:00",
    };
    apiPersons.value = [currentPerson.value];
    apiActivePersonKey.value = "self";
    await nextTick();
    fetchSpy.mockClear();

    const badgeHost = document.createElement("div");
    document.body.appendChild(badgeHost);
    const badgeApp = createApp(UserBadge);
    badgeApp.mount(badgeHost);

    const savedEvents = [];
    const mounted = mountStudio({
      initialElement: "tho",
      onBadgeSaved: (payload) => savedEvents.push(payload),
    });
    await nextTick();

    expect(badgeHost.querySelector('[data-test="ub-avatar-badge"]')).toBeNull();

    mounted.host.querySelector('[data-test="gift-mat-moc"]').click();
    await nextTick();
    mounted.host.querySelector('[data-test="gift-save-badge-btn"]').click();
    await nextTick();

    const storageKey = buildAvatarBadgeStorageKey(42, "self");
    const stored = JSON.parse(window.localStorage.getItem(storageKey));
    expect(stored).toMatchObject({ element: "moc", titleVi: "Ngọc Bích" });
    expect(savedEvents).toHaveLength(1);
    expect(savedEvents[0]).toMatchObject({ element: "moc", titleVi: "Ngọc Bích" });
    expect(mounted.host.querySelector('[data-test="gift-badge-status"]').textContent).toContain("huy hiệu");

    const ubBadge = badgeHost.querySelector('[data-test="ub-avatar-badge"]');
    expect(ubBadge).not.toBeNull();
    expect(ubBadge.dataset.element).toBe("moc");
    expect(ubBadge.getAttribute("aria-label")).toContain("Mộc");
    expect(ubBadge.getAttribute("title")).toContain("Ngọc Bích");
    expect(fetchSpy).not.toHaveBeenCalled();

    mounted.unmount();
    badgeApp.unmount();
    badgeHost.remove();
  });

  it("tuân thủ token 3 nền, WCAG AA, touch target >=44px, reduced motion, 0 màu tím AI và 0 từ cấm", () => {
    const vueSrc = readFileSync(resolve(__dirname, "Avatar3dGiftStudio.vue"), "utf8");
    const utilSrc = readFileSync(resolve(__dirname, "../../utils/nhanTuongAvatar3dGift.js"), "utf8");
    const combined = `${vueSrc}\n${utilSrc}`;

    for (const token of [
      "--read-bg-soft",
      "--read-surface",
      "--read-text",
      "--read-text-soft",
      "--read-han",
      "--read-jade-soft",
      "--read-border",
      "--read-btn-bg",
      "--read-btn-fg",
    ]) {
      expect(vueSrc).toContain(token);
    }

    expect(vueSrc).toContain(":focus-visible");
    expect(vueSrc).toContain("prefers-reduced-motion: reduce");
    expect(vueSrc).toContain("--reading-scale");
    expect(vueSrc).toContain('@pointercancel="onPointerUp"');
    expect(vueSrc).toContain("@pointerdown.stop");
    expect(vueSrc).toContain(':fill="giftSpec.material.hanInk"');
    expect(vueSrc).toMatch(/\.ag-source-btn\s*\{[^}]*min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.ag-mat-btn\s*\{[^}]*min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.ag-btn-primary\s*\{[^}]*min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.ag-btn-secondary\s*\{[^}]*min-height:\s*44px/);
    expect(combined.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(combined).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/);
    expect(combined).not.toMatch(/https?:\/\//);
    expect(combined).not.toMatch(/\bfetch\s*\(/);
  });
});
