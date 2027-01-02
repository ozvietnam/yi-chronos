import { beforeEach, describe, expect, it, vi } from "vitest";
import {
  AVATAR_BADGE_EVENT,
  AVATAR_ELEMENT_PALETTE,
  buildAvatarBadgeStorageKey,
  clearLocalAvatarBadge,
  formatAvatarBadgeLabel,
  loadLocalAvatarBadge,
  saveLocalAvatarBadge,
} from "./avatarBadgeLocal.js";

function hexToHslHue(hex) {
  const clean = hex.replace("#", "");
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  if (max === min) return null;
  const d = max - min;
  let h;
  if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) * 60;
  else if (max === g) h = ((b - r) / d + 2) * 60;
  else h = ((r - g) / d + 4) * 60;
  return h;
}

describe("avatarBadgeLocal.js — Huy hiệu Ngũ Hành cục bộ (0 byte ảnh lên máy chủ)", () => {
  beforeEach(() => {
    window.localStorage.clear();
  });

  it("khóa đủ 5 chất liệu Ngũ Hành đúng decisions/0066 và 0 màu tím AI", () => {
    expect(Object.keys(AVATAR_ELEMENT_PALETTE).sort()).toEqual(["hoa", "kim", "moc", "tho", "thuy"]);
    expect(AVATAR_ELEMENT_PALETTE.kim.primary).toBe("#E2E8F0");
    expect(AVATAR_ELEMENT_PALETTE.kim.accent).toBe("#94A3B8");
    expect(AVATAR_ELEMENT_PALETTE.moc.primary).toBe("#059669");
    expect(AVATAR_ELEMENT_PALETTE.moc.accent).toBe("#34D399");
    expect(AVATAR_ELEMENT_PALETTE.thuy.primary).toBe("#0F4C81");
    expect(AVATAR_ELEMENT_PALETTE.thuy.accent).toBe("#38BDF8");
    expect(AVATAR_ELEMENT_PALETTE.hoa.primary).toBe("#B45309");
    expect(AVATAR_ELEMENT_PALETTE.hoa.accent).toBe("#F59E0B");
    expect(AVATAR_ELEMENT_PALETTE.tho.primary).toBe("#A16207");
    expect(AVATAR_ELEMENT_PALETTE.tho.accent).toBe("#EAB308");

    for (const meta of Object.values(AVATAR_ELEMENT_PALETTE)) {
      for (const hex of [meta.primary, meta.accent, meta.border, meta.text]) {
        const hue = hexToHslHue(hex);
        if (hue !== null) {
          // Dải tím/magenta AI khoảng 255°..330°
          expect(hue >= 255 && hue <= 330, `${meta.element} ${hex} hue=${hue}`).toBe(false);
        }
      }
    }
  });

  it("lưu / đọc / xóa tách biệt theo userId + personId và 0 gọi fetch", () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);
    const events = [];
    const onEvt = (e) => events.push(e.detail);
    window.addEventListener(AVATAR_BADGE_EVENT, onEvt);

    try {
      const saved = saveLocalAvatarBadge(10, "self", {
        element: "MOC",
        titleVi: "  Tâm   An ",
        updatedAt: "2027-01-02T03:00:00.000Z",
      });
      expect(saved).toEqual({
        element: "moc",
        titleVi: "Tâm An",
        updatedAt: "2027-01-02T03:00:00.000Z",
      });

      const key1 = buildAvatarBadgeStorageKey(10, "self");
      expect(key1).toBe("yi_avatar_badge_v1:10:self");
      expect(loadLocalAvatarBadge(10, "self")).toEqual(saved);
      expect(loadLocalAvatarBadge(10, "spouse")).toBeNull();
      expect(loadLocalAvatarBadge(20, "self")).toBeNull();

      saveLocalAvatarBadge(10, "spouse", { element: "hoa" });
      expect(loadLocalAvatarBadge(10, "spouse")?.element).toBe("hoa");
      expect(loadLocalAvatarBadge(10, "self")?.element).toBe("moc");

      expect(clearLocalAvatarBadge(10, "self")).toBe(true);
      expect(loadLocalAvatarBadge(10, "self")).toBeNull();
      expect(loadLocalAvatarBadge(10, "spouse")?.element).toBe("hoa");

      expect(events.length).toBe(3);
      expect(events[2]).toMatchObject({ key: key1, badge: null });
      expect(fetchSpy).not.toHaveBeenCalled();
    } finally {
      window.removeEventListener(AVATAR_BADGE_EVENT, onEvt);
      vi.unstubAllGlobals();
    }
  });

  it("chặn chuỗi data:image, base64, sinh trắc, khóa nguy hiểm và element lạ", () => {
    expect(saveLocalAvatarBadge(1, "self", { element: "invalid" })).toBeNull();
    expect(saveLocalAvatarBadge(1, "self", { element: "moc", titleVi: "data:image/png;base64,AAA" })).toBeNull();
    expect(saveLocalAvatarBadge(1, "self", { element: "moc", image: "data:image/jpeg;base64,BBB" })).toBeNull();
    expect(saveLocalAvatarBadge(1, "self", { element: "moc", titleVi: "co landmark" })).toBeNull();
    expect(saveLocalAvatarBadge(1, "self", { element: "moc", embedding: [0.1] })).toBeNull();
    expect(saveLocalAvatarBadge(1, "self", JSON.parse('{"element":"moc","__proto__":{"x":1}}'))).toBeNull();
    expect(saveLocalAvatarBadge("", "self", { element: "kim" })).toBeNull();
    expect(saveLocalAvatarBadge(1, "", { element: "kim" })).toBeNull();
    expect(loadLocalAvatarBadge(1, "self")).toBeNull();

    // Nếu localStorage bị chèn chuỗi bẩn bên ngoài thì khi đọc cũng trả null
    window.localStorage.setItem(
      buildAvatarBadgeStorageKey(1, "self"),
      JSON.stringify({ element: "kim", titleVi: "data:image/png;base64,inject" }),
    );
    expect(loadLocalAvatarBadge(1, "self")).toBeNull();

    expect(formatAvatarBadgeLabel({ element: "thuy", titleVi: "Minh" })).toBe(
      "Avatar Ngũ Hành: Thủy · Lưu Ly Xanh Thẫm (Minh)",
    );
  });
});
