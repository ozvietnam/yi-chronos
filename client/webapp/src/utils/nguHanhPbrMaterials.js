/**
 * nguHanhPbrMaterials.js — Bộ vật liệu Three.js PBR (MeshPhysicalMaterial) cho 5 chất liệu
 * Ngũ Hành chuẩn thương hiệu (decisions/0068): Bạch Ngọc (Kim), Phỉ Thúy (Mộc),
 * Lưu Ly (Thủy), Đồng Cổ (Hỏa), Hoàng Ngọc (Thổ).
 *
 * Bảo đảm:
 * - 0 màu tím AI.
 * - 0 tải texture từ mạng ngoài (thuần tham số vật lý PBR cục bộ).
 * - Có hàm giải phóng bộ nhớ vật liệu an toàn `disposeNguHanhMaterials`.
 */
import * as THREE from "three";

export const NGU_HANH_PBR_PRESETS = Object.freeze({
  kim: Object.freeze({
    id: "kim",
    labelVi: "Bạch Ngọc",
    hanChar: "金",
    colorHex: "#d8d4ca",
    accentHex: "#9aa3ad",
    attenuationHex: "#ece8df",
    emissiveHex: "#1c1a16",
    metalness: 0.18,
    roughness: 0.24,
    clearcoat: 0.65,
    clearcoatRoughness: 0.18,
    transmission: 0.12,
    thickness: 0.45,
    ior: 1.54,
    reflectivity: 0.72,
    sheen: 0.25,
    sheenRoughness: 0.4,
    emissiveIntensity: 0.12,
    envMapIntensity: 0.95,
    noteVi: "Chất ngọc trắng mờ dịu, ánh phản xạ thanh khiết như sứ cổ.",
  }),
  moc: Object.freeze({
    id: "moc",
    labelVi: "Phỉ Thúy",
    hanChar: "木",
    colorHex: "#4e7d63",
    accentHex: "#9ecbb3",
    attenuationHex: "#315843",
    emissiveHex: "#0f2017",
    metalness: 0.06,
    roughness: 0.2,
    clearcoat: 0.78,
    clearcoatRoughness: 0.14,
    transmission: 0.28,
    thickness: 0.75,
    ior: 1.66,
    reflectivity: 0.8,
    sheen: 0.2,
    sheenRoughness: 0.35,
    emissiveIntensity: 0.15,
    envMapIntensity: 1.0,
    noteVi: "Sắc ngọc xanh trầm có chiều sâu bán trong nhẹ.",
  }),
  thuy: Object.freeze({
    id: "thuy",
    labelVi: "Lưu Ly",
    hanChar: "水",
    colorHex: "#2c4a5e",
    accentHex: "#6f96aa",
    attenuationHex: "#1c3343",
    emissiveHex: "#0b1822",
    metalness: 0.04,
    roughness: 0.12,
    clearcoat: 0.92,
    clearcoatRoughness: 0.08,
    transmission: 0.42,
    thickness: 0.9,
    ior: 1.52,
    reflectivity: 0.88,
    sheen: 0.1,
    sheenRoughness: 0.3,
    emissiveIntensity: 0.16,
    envMapIntensity: 1.08,
    noteVi: "Mặt men lam sâu trong như thủy tinh lưu ly soi đèn.",
  }),
  hoa: Object.freeze({
    id: "hoa",
    labelVi: "Đồng Cổ",
    hanChar: "火",
    colorHex: "#b84a32",
    accentHex: "#df8d64",
    attenuationHex: "#7c2e1c",
    emissiveHex: "#28100a",
    metalness: 0.78,
    roughness: 0.34,
    clearcoat: 0.32,
    clearcoatRoughness: 0.28,
    transmission: 0,
    thickness: 0,
    ior: 1.5,
    reflectivity: 0.9,
    sheen: 0.15,
    sheenRoughness: 0.5,
    emissiveIntensity: 0.14,
    envMapIntensity: 1.12,
    noteVi: "Ánh đồng đỏ hun ấm, độ nhám mài tay tạo sắc trầm cổ kính.",
  }),
  tho: Object.freeze({
    id: "tho",
    labelVi: "Hoàng Ngọc",
    hanChar: "土",
    colorHex: "#b68635",
    accentHex: "#e8be5a",
    attenuationHex: "#7d581c",
    emissiveHex: "#231908",
    metalness: 0.16,
    roughness: 0.22,
    clearcoat: 0.74,
    clearcoatRoughness: 0.16,
    transmission: 0.22,
    thickness: 0.65,
    ior: 1.62,
    reflectivity: 0.82,
    sheen: 0.22,
    sheenRoughness: 0.38,
    emissiveIntensity: 0.14,
    envMapIntensity: 1.02,
    noteVi: "Màu hổ phách sơn mài vàng ấm, độ bóng mượt đều tay.",
  }),
});

export const NGU_HANH_ELEMENT_ORDER = Object.freeze(["kim", "moc", "thuy", "hoa", "tho"]);

/** Lấy cấu hình PBR an toàn theo tên hành (lùi về `tho` nếu truyền khóa lạ). */
export function getNguHanhPbrPreset(elementId) {
  const key = typeof elementId === "string" ? elementId.trim().toLowerCase() : "";
  return NGU_HANH_PBR_PRESETS[key] || NGU_HANH_PBR_PRESETS.tho;
}

/**
 * Kiểm tra một mã màu hex không rơi vào dải tím AI (góc sắc HSL 235°–305°, độ bão hòa >= 35%).
 * @param {string} hex
 */
export function isAllowedBrandHex(hex) {
  if (typeof hex !== "string") return false;
  const clean = hex.trim().replace(/^#/, "");
  if (!/^[0-9a-f]{6}$/i.test(clean)) return false;
  const r = parseInt(clean.slice(0, 2), 16) / 255;
  const g = parseInt(clean.slice(2, 4), 16) / 255;
  const b = parseInt(clean.slice(4, 6), 16) / 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const delta = max - min;
  if (delta === 0) return true;
  const l = (max + min) / 2;
  const s = delta / (1 - Math.abs(2 * l - 1));
  let h = 0;
  if (max === r) h = ((g - b) / delta) % 6;
  else if (max === g) h = (b - r) / delta + 2;
  else h = (r - g) / delta + 4;
  h = (h * 60 + 360) % 360;
  return !(h >= 235 && h <= 305 && s >= 0.35);
}

/**
 * Khởi tạo vật liệu Three.js `MeshPhysicalMaterial` (PBR thuần cục bộ, 0 tải ảnh ngoài).
 * @param {string} elementId - "kim" | "moc" | "thuy" | "hoa" | "tho"
 * @param {{ opacity?: number, wireframe?: boolean, lowPower?: boolean }} [options]
 */
export function createNguHanhPhysicalMaterial(elementId, options = {}) {
  const preset = getNguHanhPbrPreset(elementId);
  const lowPower = options?.lowPower === true;
  const opacity =
    typeof options?.opacity === "number" && Number.isFinite(options.opacity)
      ? Math.max(0.1, Math.min(1, options.opacity))
      : 1;

  const mat = new THREE.MeshPhysicalMaterial({
    color: new THREE.Color(preset.colorHex),
    emissive: new THREE.Color(preset.emissiveHex),
    emissiveIntensity: preset.emissiveIntensity,
    metalness: preset.metalness,
    roughness: preset.roughness,
    clearcoat: preset.clearcoat,
    clearcoatRoughness: preset.clearcoatRoughness,
    // Thiết bị yếu giảm chi phí truyền sáng (transmission pass tốn gấp đôi draw call).
    transmission: lowPower ? 0 : preset.transmission,
    thickness: lowPower ? 0 : preset.thickness,
    attenuationColor: new THREE.Color(preset.attenuationHex),
    attenuationDistance: 1.4,
    ior: preset.ior,
    reflectivity: preset.reflectivity,
    sheen: preset.sheen,
    sheenColor: new THREE.Color(preset.accentHex),
    sheenRoughness: preset.sheenRoughness,
    envMapIntensity: preset.envMapIntensity,
    transparent: opacity < 1 || (!lowPower && preset.transmission > 0),
    opacity,
    wireframe: options?.wireframe === true,
  });

  mat.userData = {
    ...(mat.userData || {}),
    nguHanhId: preset.id,
    labelVi: preset.labelVi,
    pbrMode: lowPower ? "physical_lite" : "physical_full",
  };
  return mat;
}

/**
 * Tạo bộ 4 đèn studio ấm chuẩn sơn mài (vòm / chính / phụ / viền) cho tượng đầu PBR.
 * Không tạo tài nguyên GPU ngoài các đối tượng đèn chuẩn của Three.js.
 */
export function createNguHanhStudioLights(elementId = "tho") {
  const preset = getNguHanhPbrPreset(elementId);
  const group = new THREE.Group();
  group.name = `ngu-hanh-lights-${preset.id}`;

  const hemi = new THREE.HemisphereLight(0xf6ecd8, 0x261d15, 0.72);
  const key = new THREE.DirectionalLight(0xfff1d6, 1.55);
  key.position.set(2.2, 2.8, 3.0);

  const fill = new THREE.DirectionalLight(new THREE.Color(preset.accentHex), 0.55);
  fill.position.set(-2.6, 0.6, 1.8);

  const rim = new THREE.DirectionalLight(0xffe7b8, 0.9);
  rim.position.set(0.2, 1.8, -3.2);

  group.add(hemi, key, fill, rim);
  return group;
}

/** Giải phóng sạch mảng vật liệu PBR (an toàn gọi lặp lại / nhận phần tử null). */
export function disposeNguHanhMaterials(materials) {
  const list = Array.isArray(materials) ? materials : [materials];
  let disposed = 0;
  for (const m of list) {
    if (m && typeof m.dispose === "function") {
      m.dispose();
      disposed += 1;
    }
  }
  return disposed;
}
