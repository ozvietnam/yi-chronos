// Phép tính cho hình 3D hệ Mặt trời: chỗ đặt thiên thể, hướng quay của Trái đất, màu bề mặt.
// Không gọi three.js và không gọi canvas, để test chạy được trong Node.
//
// Thật và không thật trong hình:
//   - THẬT: hướng của từng hành tinh (bảng NASA), mặt phẳng quỹ đạo (tính từ vị trí và vận tốc),
//     hướng trục và góc quay của Trái đất theo giờ, hướng vành Sao Thổ, chỗ Mặt trăng quanh Trái đất.
//   - THU PHÓNG: khoảng cách (thang log) và kích cỡ, cho vừa một khung hình.
//   - VẼ MINH HOẠ: vân bề mặt các hành tinh (sinh bằng nhiễu), trừ đường bờ lục địa của Trái đất
//     là chép thô theo bản đồ.

export const DO = Math.PI / 180;
export const NGHIENG_TRUC = 23.4393 * DO;

// ---- Chỗ đặt -------------------------------------------------------------------------------

/** Khoảng cách thật (đơn vị thiên văn) → bán kính trên hình. Thang log để bốn hành tinh trong không dính nhau. */
export function banKinhTrenHinh(au) {
  return Math.max(0.75, 2.3 + 1.05 * Math.log(Math.max(au, 1e-6)));
}

/**
 * Toạ độ hoàng đạo (x về điểm Xuân phân, z về bắc hoàng đạo) → toạ độ của hình (Y là bắc).
 * Đây là phép quay, không lật gương: nhìn từ phía bắc xuống, hành tinh đi ngược chiều kim đồng hồ như trời thật.
 */
export function sangToaDoHinh(x, y, z) {
  return [x, z, -y];
}

/** Vị trí thật (đơn vị thiên văn, hoàng đạo) → vị trí trên hình: giữ nguyên hướng, chỉ nén khoảng cách. */
export function viTriTrenHinh(x, y, z) {
  const d = Math.hypot(x, y, z);
  if (d < 1e-9) return [0, 0, 0];
  const s = banKinhTrenHinh(d) / d;
  return sangToaDoHinh(x * s, y * s, z * s);
}

/** Điểm trên mặt phẳng hoàng đạo ở kinh độ cho trước (độ). */
export function huongKinhDo(kinhDo, banKinh = 1, cao = 0) {
  const a = kinhDo * DO;
  return [Math.cos(a) * banKinh, cao, -Math.sin(a) * banKinh];
}

/** Kinh độ hoàng đạo (độ, 0–360) của một điểm trên hình. */
export function kinhDoCuaDiem(X, Z) {
  const a = Math.atan2(-Z, X) / DO;
  return ((a % 360) + 360) % 360;
}

/** Hướng trên trời theo kinh độ và vĩ độ hoàng đạo (độ) → vectơ đơn vị trên hình. */
export function huongHoangDao(kinhDo, viDo) {
  const l = kinhDo * DO;
  const b = viDo * DO;
  return sangToaDoHinh(Math.cos(b) * Math.cos(l), Math.cos(b) * Math.sin(l), Math.sin(b));
}

const chuan = (v) => {
  const d = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / d, v[1] / d, v[2] / d];
};
const nhanCheo = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/**
 * Mặt phẳng quỹ đạo tính từ vị trí và vận tốc (đều đã ở toạ độ hình).
 * Trả về u (hướng tới hành tinh), w (hướng nó đang đi), n (pháp tuyến). Vòng tròn r·(cos t·u + sin t·w)
 * đi qua đúng chỗ hành tinh ở t = 0 và t tăng theo chiều nó đi.
 */
export function matPhangQuyDao(viTri, vanToc) {
  const u = chuan(viTri);
  let n = nhanCheo(u, vanToc);
  if (Math.hypot(n[0], n[1], n[2]) < 1e-12) n = [0, 1, 0];
  n = chuan(n);
  const w = chuan(nhanCheo(n, u));
  return { u, w, n };
}

// ---- Trái đất quay ---------------------------------------------------------------------------

export function ngayJulius(luc) {
  return luc.getTime() / 86400000 + 2440587.5;
}

/** Góc sao Greenwich (radian): kinh tuyến 0° đang hướng về xích kinh nào. */
export function gocSaoGreenwich(luc) {
  const d = ngayJulius(luc) - 2451545.0;
  const gocDo = 280.46061837 + 360.98564736629 * d;
  return (((gocDo % 360) + 360) % 360) * DO;
}

/** Điểm trên mặt cầu theo vĩ độ, kinh độ địa lý (độ). Kinh tuyến 0° ở +X, 90° Đông ở −Z, cực bắc ở +Y. */
export function diemTrenCau(viDo, kinhDo, banKinh = 1) {
  const b = viDo * DO;
  const l = kinhDo * DO;
  return [banKinh * Math.cos(b) * Math.cos(l), banKinh * Math.sin(b), -banKinh * Math.cos(b) * Math.sin(l)];
}

/**
 * Một nơi trên Trái đất đang quay mặt về hướng nào trên hình, vào một thời điểm.
 * Đúng thứ tự mà hình 3D dùng: quay quanh trục (góc sao Greenwich) rồi nghiêng trục 23,44° quanh trục Xuân phân.
 */
export function huongNoiTrenTraiDat(viDo, kinhDo, luc) {
  const [x, y, z] = diemTrenCau(viDo, kinhDo, 1);
  const g = gocSaoGreenwich(luc);
  const x1 = x * Math.cos(g) + z * Math.sin(g);
  const z1 = -x * Math.sin(g) + z * Math.cos(g);
  const t = -NGHIENG_TRUC;
  return [x1, y * Math.cos(t) - z1 * Math.sin(t), y * Math.sin(t) + z1 * Math.cos(t)];
}

/** Cực bắc của Sao Thổ (xích kinh 40,59°, xích vĩ 83,54°) đổi sang hoàng đạo: kinh độ 79,5°, vĩ độ 61,9°. */
export const CUC_SAO_THO = huongHoangDao(79.53, 61.95);

/** Cực bắc ngân hà trong toạ độ hoàng đạo, để rải dải Ngân Hà đúng hướng. */
export const CUC_NGAN_HA = huongHoangDao(180.02, 29.81);

// ---- Số ngẫu nhiên có hạt và nhiễu -----------------------------------------------------------

export function taoNgauNhien(hat) {
  let a = hat >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function bam(ix, iy, iz, hat) {
  let h = Math.imul(ix, 374761393) ^ Math.imul(iy, 668265263) ^ Math.imul(iz, 1274126177) ^ Math.imul(hat + 1, 362437);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

export function nhieu(x, y, z, hat = 0) {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fy = y - iy;
  const fz = z - iz;
  const ux = fx * fx * (3 - 2 * fx);
  const uy = fy * fy * (3 - 2 * fy);
  const uz = fz * fz * (3 - 2 * fz);
  const g000 = bam(ix, iy, iz, hat);
  const g010 = bam(ix, iy + 1, iz, hat);
  const g001 = bam(ix, iy, iz + 1, hat);
  const g011 = bam(ix, iy + 1, iz + 1, hat);
  const a00 = g000 + (bam(ix + 1, iy, iz, hat) - g000) * ux;
  const a10 = g010 + (bam(ix + 1, iy + 1, iz, hat) - g010) * ux;
  const a01 = g001 + (bam(ix + 1, iy, iz + 1, hat) - g001) * ux;
  const a11 = g011 + (bam(ix + 1, iy + 1, iz + 1, hat) - g011) * ux;
  const b0 = a00 + (a10 - a00) * uy;
  const b1 = a01 + (a11 - a01) * uy;
  return b0 + (b1 - b0) * uz;
}

/** Nhiễu nhiều tầng, kết quả 0–1. */
export function nhieuTang(x, y, z, hat = 0, tang = 4) {
  let tong = 0;
  let bien = 0.5;
  let tanSo = 1;
  let tongBien = 0;
  for (let i = 0; i < tang; i += 1) {
    tong += bien * nhieu(x * tanSo, y * tanSo, z * tanSo, hat + i * 17);
    tongBien += bien;
    bien *= 0.5;
    tanSo *= 2.03;
  }
  return tong / tongBien;
}

// ---- Màu --------------------------------------------------------------------------------------

const mau = (hex) => [(hex >> 16) & 255, (hex >> 8) & 255, hex & 255];
const kep = (t) => (t < 0 ? 0 : t > 1 ? 1 : t);
const tron = (a, b, t) => {
  const k = kep(t);
  return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
};
/** Bậc thang mượt; đưa a > b thì ra bậc thang ngược. */
const muot = (a, b, x) => {
  const t = kep((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
/** Dải màu nhiều mốc, t từ 0 tới 1. */
function daiMau(cacMau, t) {
  const k = kep(t) * (cacMau.length - 1);
  const i = Math.min(Math.floor(k), cacMau.length - 2);
  return tron(cacMau[i], cacMau[i + 1], k - i);
}

// ---- Lục địa (chép thô theo bản đồ; mỗi điểm là [kinh độ, vĩ độ]) -----------------------------

const LUC_DIA = [
  // Bắc Mỹ và Trung Mỹ
  [[-168, 66], [-156, 71], [-125, 70], [-95, 70], [-80, 73], [-75, 62], [-64, 60], [-56, 52], [-66, 45], [-70, 42],
    [-76, 35], [-81, 31], [-80, 25], [-83, 29], [-90, 29], [-97, 26], [-97, 20], [-90, 21], [-87, 16], [-83, 10],
    [-79, 9], [-85, 13], [-92, 15], [-105, 20], [-110, 24], [-114, 30], [-117, 33], [-123, 38], [-124, 47],
    [-131, 55], [-141, 60], [-152, 58], [-165, 55], [-162, 60]],
  // Nam Mỹ
  [[-79, 9], [-72, 12], [-62, 10], [-52, 5], [-50, 0], [-35, -6], [-39, -14], [-41, -22], [-48, -27], [-54, -34],
    [-58, -38], [-65, -42], [-68, -52], [-72, -53], [-74, -45], [-71, -30], [-70, -18], [-76, -14], [-81, -5],
    [-80, 2], [-77, 7]],
  // Châu Phi
  [[-17, 15], [-16, 22], [-10, 29], [-6, 35], [10, 37], [11, 33], [20, 32], [32, 31], [35, 24], [38, 18], [43, 12],
    [51, 12], [49, 5], [42, -2], [39, -8], [40, -15], [35, -24], [32, -29], [26, -34], [19, -34], [15, -27],
    [12, -17], [13, -8], [9, -1], [9, 4], [4, 6], [-4, 5], [-8, 4], [-13, 8]],
  // Á – Âu
  [[-9, 37], [-9, 43], [-1, 44], [-4, 48], [2, 51], [8, 54], [8, 57], [5, 59], [6, 62], [14, 68], [26, 71], [40, 67],
    [44, 66], [60, 69], [68, 69], [73, 73], [88, 75], [105, 78], [113, 74], [130, 71], [142, 73], [160, 70],
    [170, 69], [180, 68], [180, 65], [172, 61], [163, 58], [160, 53], [156, 51], [155, 57], [143, 59], [135, 54],
    [141, 52], [140, 47], [131, 42], [127, 39], [129, 35], [126, 34], [125, 39], [121, 40], [118, 38], [122, 37],
    [119, 34], [122, 30], [118, 24], [110, 21], [108, 21], [106, 19], [108, 16], [109, 12], [106, 9], [104, 10],
    [100, 13], [99, 8], [103, 2], [101, 3], [98, 8], [98, 16], [94, 16], [91, 22], [87, 21], [80, 15], [80, 10],
    [77, 8], [73, 16], [72, 21], [67, 24], [61, 25], [57, 26], [51, 28], [48, 30], [51, 25], [56, 24], [59, 22],
    [55, 17], [45, 13], [43, 13], [39, 21], [35, 28], [34, 31], [36, 36], [30, 36], [26, 38], [28, 41], [23, 40],
    [22, 37], [19, 41], [13, 45], [12, 44], [18, 40], [16, 38], [12, 42], [8, 44], [3, 43], [0, 39], [-2, 37],
    [-6, 36]],
  // Châu Úc
  [[114, -22], [114, -34], [118, -35], [124, -33], [131, -32], [136, -35], [140, -38], [147, -39], [150, -37],
    [153, -28], [146, -19], [142, -11], [141, -17], [136, -12], [130, -12], [125, -14], [122, -18]],
  // Các đảo lớn
  [[44, -25], [47, -25], [50, -16], [49, -12], [44, -16]],
  [[130, 31], [131, 34], [136, 35], [140, 36], [141, 41], [142, 45], [145, 44], [141, 39], [140, 35], [136, 33]],
  [[-5, 50], [1, 51], [0, 54], [-2, 56], [-3, 58], [-6, 58], [-5, 54], [-3, 53], [-5, 52]],
  [[109, 1], [113, -3], [116, -4], [118, 1], [117, 6], [113, 3]],
  [[95, 5], [98, 4], [103, -1], [106, -6], [102, -4], [98, 1]],
  [[131, -1], [138, -2], [145, -5], [150, -10], [143, -9], [138, -8], [133, -4]],
  [[173, -35], [178, -38], [175, -41], [172, -41], [174, -37]],
  [[172, -41], [174, -42], [170, -46], [167, -46], [170, -43]],
  [[-24, 65], [-18, 66], [-14, 65], [-18, 63], [-22, 64]],
  [[120, 18], [122, 18], [124, 13], [126, 7], [122, 7], [120, 13]],
  [[106, -6], [111, -7], [114, -8], [108, -8]],
  [[120, 23], [122, 25], [121, 22]]
];
const GREENLAND = [[-45, 60], [-52, 65], [-55, 70], [-68, 77], [-60, 82], [-30, 83], [-20, 78], [-22, 70], [-35, 66]];
// Vùng khô lớn: [kinh độ tây, kinh độ đông, vĩ độ nam, vĩ độ bắc]
const VUNG_KHO = [[-16, 58, 14, 33], [52, 110, 36, 48], [118, 144, -31, -19], [13, 25, -30, -18], [-117, -102, 24, 38]];

const khung = (da) => {
  let x0 = 999;
  let x1 = -999;
  let y0 = 999;
  let y1 = -999;
  da.forEach(([x, y]) => {
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  });
  return { da, x0, x1, y0, y1 };
};
const CAC_KHUNG = LUC_DIA.map(khung);
const KHUNG_GREENLAND = khung(GREENLAND);

function trongDaGiac({ da, x0, x1, y0, y1 }, x, y) {
  if (x < x0 || x > x1 || y < y0 || y > y1) return false;
  let trong = false;
  for (let i = 0, j = da.length - 1; i < da.length; j = i, i += 1) {
    const [xi, yi] = da[i];
    const [xj, yj] = da[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) trong = !trong;
  }
  return trong;
}

/** Điểm (vĩ độ, kinh độ, tính bằng độ) có nằm trên đất liền không. Nam Cực tính riêng trong hàm tô màu. */
export function laDatLien(viDo, kinhDo) {
  if (trongDaGiac(KHUNG_GREENLAND, kinhDo, viDo)) return true;
  for (let i = 0; i < CAC_KHUNG.length; i += 1) if (trongDaGiac(CAC_KHUNG[i], kinhDo, viDo)) return true;
  return false;
}

const BANG = mau(0xeef3f6);

function mauTraiDat(p, viDo, kinhDo) {
  const n = nhieuTang(p[0] * 4, p[1] * 4, p[2] * 4, 11, 4);
  const chiTiet = nhieuTang(p[0] * 13, p[1] * 13, p[2] * 13, 29, 3);
  if (viDo < -69 + (n - 0.5) * 8) return tron(BANG, mau(0xcfdbe6), chiTiet * 0.5);
  if (trongDaGiac(KHUNG_GREENLAND, kinhDo, viDo)) return tron(BANG, mau(0xd5e0e8), chiTiet * 0.5);
  if (!laDatLien(viDo, kinhDo)) {
    if (viDo > 79 + (n - 0.5) * 8) return tron(BANG, mau(0xc4d6e4), chiTiet);
    const nuoc = tron(mau(0x082a5c), mau(0x1763a6), n * 0.75 + (1 - Math.abs(viDo) / 90) * 0.25);
    return tron(nuoc, mau(0x2a86bd), muot(0.72, 0.95, chiTiet) * 0.35);
  }
  const cao = Math.abs(viDo);
  let dat;
  if (cao < 22) dat = tron(mau(0x2c6a33), mau(0x4c8a3c), chiTiet);
  else if (cao < 48) dat = tron(mau(0x4d8440), mau(0x86a05a), chiTiet);
  else if (cao < 64) dat = tron(mau(0x38644a), mau(0x5d7f55), chiTiet);
  else dat = tron(mau(0x8d977c), BANG, muot(64, 74, cao + (n - 0.5) * 6));
  let kho = 0;
  for (let i = 0; i < VUNG_KHO.length; i += 1) {
    const [tay, dong, nam, bac] = VUNG_KHO[i];
    const trongNgang = Math.min(muot(tay - 4, tay + 4, kinhDo), 1 - muot(dong - 4, dong + 4, kinhDo));
    const trongDoc = Math.min(muot(nam - 3, nam + 3, viDo), 1 - muot(bac - 3, bac + 3, viDo));
    kho = Math.max(kho, Math.min(trongNgang, trongDoc));
  }
  if (kho > 0) dat = tron(dat, tron(mau(0xc7a566), mau(0xdcc089), chiTiet), kho * (0.75 + n * 0.25));
  return dat;
}

/** Độ dày của mây trên Trái đất tại một điểm, 0–1. */
export function mayTraiDat(p) {
  const lech = nhieuTang(p[0] * 2.1, p[1] * 2.1, p[2] * 2.1, 53, 3) - 0.5;
  const m = nhieuTang(p[0] * 3.4 + lech * 1.6, p[1] * 5.2, p[2] * 3.4 - lech * 1.6, 71, 5);
  return muot(0.5, 0.74, m) * 0.92;
}

function vanNgang(p, cacMau, { doXoan, tanSo, hat, doVan }) {
  const xoan = (nhieuTang(p[0] * 3, p[1] * 9, p[2] * 3, hat, 4) - 0.5) * doXoan;
  const v = (p[1] + xoan) * 0.5 + 0.5;
  let b = Math.sin(v * tanSo) * 0.5 + Math.sin(v * tanSo * 0.45 + 1.3) * 0.35 + Math.sin(v * tanSo * 1.9 + 0.4) * 0.15;
  b = b * 0.5 + 0.5;
  const soi = nhieuTang(p[0] * 2.2, p[1] * 34, p[2] * 2.2, hat + 5, 3) - 0.5;
  return daiMau(cacMau, b + soi * doVan);
}

/** Vệt hình bầu dục trên mặt cầu (Vết Đỏ Lớn, vết tối): trả về 0–1. */
function vet(lat, lon, lat0, lon0, rongNgang, rongDoc) {
  let dl = lon - lon0;
  if (dl > Math.PI) dl -= 2 * Math.PI;
  if (dl < -Math.PI) dl += 2 * Math.PI;
  const d = Math.hypot(dl / rongNgang, (lat - lat0) / rongDoc);
  return d >= 1 ? 0 : (1 - d) ** 0.7;
}

/**
 * Màu bề mặt của một thiên thể tại điểm p (vectơ đơn vị, +Y là cực bắc). Trả về [đỏ, lục, lam] 0–255.
 */
export function mauBeMat(ten, p) {
  const lat = Math.asin(Math.max(-1, Math.min(1, p[1])));
  const lon = Math.atan2(-p[2], p[0]);
  switch (ten) {
    case "Mặt Trời": {
      const hat = nhieuTang(p[0] * 10, p[1] * 10, p[2] * 10, 3, 4);
      const vung = nhieuTang(p[0] * 2.4, p[1] * 2.4, p[2] * 2.4, 91, 3);
      const nen = daiMau([mau(0xf07a0c), mau(0xffb02e), mau(0xffe38a), mau(0xfff6cf)], hat * 1.15 - 0.05);
      return tron(nen, mau(0xb6470a), muot(0.3, 0.2, vung) * 0.55);
    }
    case "Sao Thủy": {
      const n = nhieuTang(p[0] * 3, p[1] * 3, p[2] * 3, 5, 4);
      const ho = nhieu(p[0] * 21, p[1] * 21, p[2] * 21, 8);
      let c = tron(mau(0x8a8279), mau(0xcfc6b9), n * 0.75 + nhieuTang(p[0] * 12, p[1] * 12, p[2] * 12, 6, 3) * 0.3);
      c = tron(c, mau(0xd8d0c4), muot(0.78, 0.92, ho) * 0.6);
      return tron(c, mau(0x5a544e), muot(0.22, 0.08, ho) * 0.55);
    }
    case "Sao Kim":
      return vanNgang(p, [mau(0xd8b98a), mau(0xeeddb6), mau(0xfbf3df), mau(0xf1e2c0)], { doXoan: 0.42, tanSo: 13, hat: 21, doVan: 0.25 });
    case "Sao Hỏa": {
      const n = nhieuTang(p[0] * 2.6, p[1] * 2.6, p[2] * 2.6, 31, 4);
      const chiTiet = nhieuTang(p[0] * 9, p[1] * 9, p[2] * 9, 33, 3);
      let c = tron(mau(0xa94a25), mau(0xdd9058), chiTiet);
      c = tron(c, mau(0x5e2c1c), muot(0.47, 0.33, n) * 0.8);
      const cuc = Math.abs(lat) / DO + (n - 0.5) * 9;
      return tron(c, mau(0xf3ece4), muot(74, 80, cuc));
    }
    case "Sao Mộc": {
      const c = vanNgang(p, [mau(0x7d4f33), mau(0xb98557), mau(0xdcbd94), mau(0xf3e7d2), mau(0xcaa174)], { doXoan: 0.1, tanSo: 36, hat: 41, doVan: 0.3 });
      return tron(c, mau(0xb84a2f), vet(lat, lon, -22 * DO, 1.1, 0.3, 0.115) * 0.9);
    }
    case "Sao Thổ":
      return vanNgang(p, [mau(0x9c7d4c), mau(0xc4a66e), mau(0xe3cf98), mau(0xefdfb2), mau(0xcfb67c)], { doXoan: 0.05, tanSo: 24, hat: 47, doVan: 0.18 });
    case "Sao Thiên Vương": {
      const v = Math.sin(p[1] * 9 + 0.6) * 0.5 + 0.5;
      const n = nhieuTang(p[0] * 2, p[1] * 14, p[2] * 2, 55, 3);
      return tron(mau(0x79c9d1), mau(0xb4ecec), v * 0.5 + n * 0.35);
    }
    case "Sao Hải Vương": {
      const c = vanNgang(p, [mau(0x1f3fa6), mau(0x2f5fd3), mau(0x5a8cf0), mau(0x3a68d8)], { doXoan: 0.08, tanSo: 15, hat: 61, doVan: 0.3 });
      return tron(c, mau(0x152a78), vet(lat, lon, -20 * DO, -0.7, 0.26, 0.11) * 0.75);
    }
    case "Mặt Trăng": {
      const n = nhieuTang(p[0] * 2.2, p[1] * 2.2, p[2] * 2.2, 67, 4);
      const ho = nhieu(p[0] * 17, p[1] * 17, p[2] * 17, 69);
      let c = tron(mau(0xb9b8b3), mau(0xdedcd5), nhieuTang(p[0] * 8, p[1] * 8, p[2] * 8, 68, 3));
      c = tron(c, mau(0x6b6d73), muot(0.5, 0.38, n) * 0.85);
      return tron(c, mau(0xf0eee8), muot(0.8, 0.93, ho) * 0.5);
    }
    case "Trái Đất":
      return mauTraiDat(p, lat / DO, lon / DO);
    default:
      return [128, 128, 128];
  }
}

/**
 * Vành Sao Thổ theo bán kính, t = 0 ở mép trong, 1 ở mép ngoài. Trả về [đỏ, lục, lam, độ đặc 0–1].
 * Ba vành C, B, A và khe Cassini đặt đúng tỉ lệ bán kính thật (74.500 – 136.800 km).
 */
export const VANH_SAO_THO = { trong: 1.236, ngoai: 2.27 }; // tính theo bán kính Sao Thổ

export function mauVanhSaoTho(t) {
  const soi = nhieu(t * 90, 0.5, 0.5, 77) * 0.35 + nhieu(t * 260, 0.5, 0.5, 78) * 0.2;
  let dac;
  if (t < 0.28) dac = 0.22 + soi * 0.25; // vành C, mờ
  else if (t < 0.69) dac = 0.78 + soi * 0.4; // vành B, sáng nhất
  else if (t < 0.765) dac = 0.05; // khe Cassini
  else dac = 0.55 + soi * 0.35; // vành A
  dac *= muot(0, 0.03, t) * (1 - muot(0.97, 1, t));
  const c = tron(mau(0xa08a62), mau(0xefe0b8), 0.35 + soi * 1.1);
  return [c[0], c[1], c[2], kep(dac)];
}
