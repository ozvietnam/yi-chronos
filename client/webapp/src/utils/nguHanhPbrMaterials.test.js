import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import * as THREE from "three";
import {
  NGU_HANH_ELEMENT_ORDER,
  NGU_HANH_PBR_PRESETS,
  createNguHanhPhysicalMaterial,
  createNguHanhStudioLights,
  disposeNguHanhMaterials,
  getNguHanhPbrPreset,
  isAllowedBrandHex,
} from "./nguHanhPbrMaterials.js";

describe("nguHanhPbrMaterials (decisions/0068 PBR)", () => {
  it("đủ 5 chất liệu Ngũ Hành (Bạch Ngọc/Phỉ Thúy/Lưu Ly/Đồng Cổ/Hoàng Ngọc), 0 màu tím AI", () => {
    expect(NGU_HANH_ELEMENT_ORDER).toEqual(["kim", "moc", "thuy", "hoa", "tho"]);
    expect(NGU_HANH_PBR_PRESETS.kim.labelVi).toBe("Bạch Ngọc");
    expect(NGU_HANH_PBR_PRESETS.moc.labelVi).toBe("Phỉ Thúy");
    expect(NGU_HANH_PBR_PRESETS.thuy.labelVi).toBe("Lưu Ly");
    expect(NGU_HANH_PBR_PRESETS.hoa.labelVi).toBe("Đồng Cổ");
    expect(NGU_HANH_PBR_PRESETS.tho.labelVi).toBe("Hoàng Ngọc");

    for (const id of NGU_HANH_ELEMENT_ORDER) {
      const p = getNguHanhPbrPreset(id);
      expect(isAllowedBrandHex(p.colorHex)).toBe(true);
      expect(isAllowedBrandHex(p.accentHex)).toBe(true);
      expect(isAllowedBrandHex(p.attenuationHex)).toBe(true);
      expect(isAllowedBrandHex(p.emissiveHex)).toBe(true);
      expect(p.roughness).toBeGreaterThan(0);
      expect(p.roughness).toBeLessThanOrEqual(1);
      expect(p.ior).toBeGreaterThanOrEqual(1.3);
    }

    expect(isAllowedBrandHex("#6366f1")).toBe(false);
    expect(getNguHanhPbrPreset("khong_ton_tai").id).toBe("tho");
  });

  it("tạo đúng THREE.MeshPhysicalMaterial cho 5 hành, hỗ trợ lowPower tắt transmission và dispose sạch", () => {
    const mats = NGU_HANH_ELEMENT_ORDER.map((id) => createNguHanhPhysicalMaterial(id));
    for (const mat of mats) {
      expect(mat).toBeInstanceOf(THREE.MeshPhysicalMaterial);
      expect(mat.userData.pbrMode).toBe("physical_full");
      expect(mat.clearcoat).toBeGreaterThan(0);
    }
    expect(mats[3].metalness).toBeGreaterThan(0.7); // Đồng Cổ giàu tính kim loại
    expect(mats[2].transmission).toBeGreaterThan(0.3); // Lưu Ly trong suốt hơn

    const liteJade = createNguHanhPhysicalMaterial("moc", { lowPower: true, opacity: 0.85 });
    expect(liteJade.userData.pbrMode).toBe("physical_lite");
    expect(liteJade.transmission).toBe(0);
    expect(liteJade.opacity).toBe(0.85);
    expect(liteJade.transparent).toBe(true);

    expect(disposeNguHanhMaterials([...mats, liteJade, null])).toBe(6);
  });

  it("dựng bộ đèn studio 4 nguồn không gọi mạng ngoài và sạch từ cấm", () => {
    const rig = createNguHanhStudioLights("thuy");
    expect(rig).toBeInstanceOf(THREE.Group);
    expect(rig.children).toHaveLength(4);
    expect(rig.children[0]).toBeInstanceOf(THREE.HemisphereLight);
    expect(rig.children[1]).toBeInstanceOf(THREE.DirectionalLight);

    const src = readFileSync(resolve(__dirname, "nguHanhPbrMaterials.js"), "utf8");
    expect(src).not.toMatch(/fetch\s*\(|https?:\/\/|localStorage|sessionStorage/i);
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/);
  });
});
