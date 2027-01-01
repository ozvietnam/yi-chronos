/**
 * Từ điển tiếng Việt dùng chung cho các màn hình Chiêm Tinh phương Tây (`YICHRONOS-346-CT-01`).
 */
export const BODY_VI = Object.freeze({
  sun: "Mặt Trời",
  moon: "Mặt Trăng",
  mercury: "Sao Thủy",
  venus: "Sao Kim",
  mars: "Sao Hỏa",
  jupiter: "Sao Mộc",
  saturn: "Sao Thổ",
  uranus: "Sao Thiên Vương",
  neptune: "Sao Hải Vương",
  pluto: "Sao Diêm Vương",
  chiron: "Chiron",
  north_node: "La Hầu",
  south_node: "Kế Đô",
  lilith: "Hắc Nguyệt",
});

export const ELEMENT_VI = Object.freeze({
  fire: "Lửa",
  earth: "Đất",
  air: "Khí",
  water: "Nước",
});

export const ELEMENT_VI_HAN = Object.freeze({
  fire: "Hỏa",
  earth: "Thổ",
  air: "Phong",
  water: "Thủy",
});

export const ASPECT_VI = Object.freeze({
  conjunction: "hội tụ",
  opposition: "đối góc",
  trine: "tam hợp",
  square: "vuông góc",
  sextile: "lục hợp",
  quincunx: "bán lục hợp đối",
  semisextile: "bán lục hợp",
  semisquare: "bán vuông góc",
  sesquiquadrate: "ba phần tư đối",
});

export function bodyVi(name) {
  if (typeof name !== "string") return "";
  const raw = name.trim();
  const key = raw.toLowerCase();
  return Object.hasOwn(BODY_VI, key) ? BODY_VI[key] : raw;
}

export function aspectVi(name) {
  if (typeof name !== "string") return "";
  const raw = name.trim();
  const key = raw.toLowerCase();
  return Object.hasOwn(ASPECT_VI, key) ? ASPECT_VI[key] : raw;
}

export function elementVi(el, style = "han") {
  if (typeof el !== "string") return "";
  const raw = el.trim();
  const key = raw.toLowerCase();
  const tbl = style === "plain" ? ELEMENT_VI : ELEMENT_VI_HAN;
  return Object.hasOwn(tbl, key) ? tbl[key] : raw;
}
