import { describe, expect, it } from "vitest";
import {
  CUC_SAO_THO,
  DO,
  banKinhTrenHinh,
  diemTrenCau,
  huongKinhDo,
  huongNoiTrenTraiDat,
  kinhDoCuaDiem,
  laDatLien,
  matPhangQuyDao,
  mauBeMat,
  mauVanhSaoTho,
  mayTraiDat,
  sangToaDoHinh,
  taoNgauNhien,
  viTriTrenHinh
} from "./canh3d.js";

const nhanCheo = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nhanVoHuong = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const doDai = (a) => Math.hypot(a[0], a[1], a[2]);

// Số NASA/JPL Horizons trả lúc 2026-12-23T16:28Z (nhật tâm, hoàng đạo J2000; đơn vị thiên văn và đơn vị thiên văn mỗi ngày).
const TRAI_DAT = { r: [-0.02533803235316381, 0.9832877489490316, -6.354067661001558e-5], v: [-0.017470804358381, -0.0005087570414371719, 5.245635559829446e-7], kinhDo: 91.4761102321919 };
const SAO_MOC = { r: [-3.948685901030175, 3.584159750633443, 0.07345821496189572], v: [-0.00516433278479193, -0.005239898193420943, 0.0001373116962247925], kinhDo: 137.77047090919717 };

const TEN = ["Mặt Trời", "Sao Thủy", "Sao Kim", "Trái Đất", "Sao Hỏa", "Sao Mộc", "Sao Thổ", "Sao Thiên Vương", "Sao Hải Vương", "Mặt Trăng"];

function mauTrungBinh(ten) {
  const ngau = taoNgauNhien(7);
  const tong = [0, 0, 0];
  const n = 400;
  for (let i = 0; i < n; i += 1) {
    const c = mauBeMat(ten, diemTrenCau(Math.asin(ngau() * 2 - 1) / DO, ngau() * 360 - 180));
    tong[0] += c[0];
    tong[1] += c[1];
    tong[2] += c[2];
  }
  return tong.map((x) => x / n);
}

describe("chỗ đặt thiên thể trên hình", () => {
  it("càng xa Mặt trời thì càng ra ngoài, bốn hành tinh trong không dính nhau", () => {
    const xa = [0.387, 0.723, 1, 1.524, 5.2, 9.58, 19.2, 30.05].map(banKinhTrenHinh);
    for (let i = 1; i < xa.length; i += 1) expect(xa[i] - xa[i - 1]).toBeGreaterThan(0.3);
    expect(xa[7]).toBeLessThan(6.2); // còn chỗ cho vành mười hai cung ở ngoài
  });

  it("đổi toạ độ là phép quay, không lật gương", () => {
    const a = [0.3, -1.2, 0.7];
    const b = [-0.9, 0.4, 0.2];
    const truoc = sangToaDoHinh(...nhanCheo(a, b));
    const sau = nhanCheo(sangToaDoHinh(...a), sangToaDoHinh(...b));
    truoc.forEach((x, i) => expect(sau[i]).toBeCloseTo(x, 12));
  });

  it("giữ nguyên hướng thật của hành tinh, chỉ nén khoảng cách", () => {
    [TRAI_DAT, SAO_MOC].forEach(({ r, kinhDo }) => {
      const [X, Y, Z] = viTriTrenHinh(...r);
      expect(kinhDoCuaDiem(X, Z)).toBeCloseTo(kinhDo, 6);
      expect(Math.hypot(X, Y, Z)).toBeCloseTo(banKinhTrenHinh(doDai(r)), 9);
    });
    expect(viTriTrenHinh(0, 0, 0)).toEqual([0, 0, 0]);
  });

  it("kinh độ đi và về khớp nhau", () => {
    [0, 15, 91.5, 180, 271.77, 359].forEach((kd) => {
      const [X, , Z] = huongKinhDo(kd, 6.3);
      expect(kinhDoCuaDiem(X, Z)).toBeCloseTo(kd, 9);
    });
  });
});

describe("mặt phẳng quỹ đạo tính từ số NASA", () => {
  it("Sao Mộc nghiêng 1,3° so với hoàng đạo như sách thiên văn ghi; Trái đất nằm ngay trên hoàng đạo", () => {
    const nghieng = ({ r, v }) => {
      const { n } = matPhangQuyDao(sangToaDoHinh(...r), sangToaDoHinh(...v));
      return Math.acos(n[1]) / DO;
    };
    expect(nghieng(SAO_MOC)).toBeGreaterThan(1.25);
    expect(nghieng(SAO_MOC)).toBeLessThan(1.35);
    expect(nghieng(TRAI_DAT)).toBeLessThan(0.01);
  });

  it("vòng quỹ đạo đi qua chỗ hành tinh và quay theo chiều kinh độ tăng", () => {
    [TRAI_DAT, SAO_MOC].forEach(({ r, v, kinhDo }) => {
      const viTri = viTriTrenHinh(...r);
      const { u, w, n } = matPhangQuyDao(viTri, sangToaDoHinh(...v));
      const banKinh = doDai(viTri);
      u.forEach((x, i) => expect(x * banKinh).toBeCloseTo(viTri[i], 9));
      expect(nhanVoHuong(u, w)).toBeCloseTo(0, 9);
      expect(nhanVoHuong(n, w)).toBeCloseTo(0, 9);
      // nhích một chút theo w thì kinh độ phải tăng
      const sau = [u[0] + w[0] * 0.01, 0, u[2] + w[2] * 0.01];
      expect(kinhDoCuaDiem(sau[0], sau[2])).toBeGreaterThan(kinhDo);
    });
  });

  it("cực bắc Sao Thổ lệch 28° so với bắc hoàng đạo", () => {
    expect(doDai(CUC_SAO_THO)).toBeCloseTo(1, 9);
    expect(Math.acos(CUC_SAO_THO[1]) / DO).toBeCloseTo(28.05, 1);
  });
});

describe("Trái đất quay đúng giờ", () => {
  // Ngày 23/12/2026 Mặt trời ở kinh độ chừng 271,4° nhìn từ Trái đất (số của engine/vu_tru_luc).
  const VE_MAT_TROI = huongKinhDo(271.4);
  const HA_NOI = [21.0278, 105.8342];
  const sang = (gioUtc) => nhanVoHuong(huongNoiTrenTraiDat(...HA_NOI, new Date(gioUtc)), VE_MAT_TROI);

  it("giữa trưa Hà Nội thì Hà Nội quay về phía Mặt trời, nửa đêm thì quay lưng lại", () => {
    // Giữa trưa thật ở Hà Nội hôm ấy rơi vào khoảng 11:56 giờ Việt Nam, tức 04:56 giờ quốc tế.
    const trua = sang("2026-12-23T04:56:00Z");
    // Mặt trời đứng thấp hơn thiên đỉnh 21,03° + 23,43° nên cos chừng 0,714.
    expect(trua).toBeGreaterThan(0.705);
    expect(trua).toBeLessThan(0.72);
    expect(trua).toBeGreaterThan(sang("2026-12-23T03:56:00Z"));
    expect(trua).toBeGreaterThan(sang("2026-12-23T05:56:00Z"));
    expect(sang("2026-12-23T16:56:00Z")).toBeLessThan(-0.99);
  });

  it("lúc Hà Nội giữa trưa thì New York đang là đêm", () => {
    const newYork = nhanVoHuong(huongNoiTrenTraiDat(40.7, -74, new Date("2026-12-23T04:56:00Z")), VE_MAT_TROI);
    expect(newYork).toBeLessThan(-0.5);
  });
});

describe("bề mặt vẽ minh hoạ", () => {
  it("đường bờ thô vẫn đặt đúng đất và biển ở những chỗ dễ kiểm", () => {
    const dat = { "Hà Nội": [21.03, 105.83], Paris: [48.8, 2.3], Cairo: [30, 31], Denver: [39.7, -105], "São Paulo": [-23.5, -46.6], "Alice Springs": [-23.7, 133.9], "Giữa Greenland": [72, -40] };
    const bien = { "Giữa Thái Bình Dương": [0, -150], "Giữa Đại Tây Dương": [30, -40], "Ấn Độ Dương": [-20, 80], "Biển Đông": [14, 114], "Vịnh Bengal": [12, 88] };
    Object.entries(dat).forEach(([ten, [vd, kd]]) => expect(laDatLien(vd, kd), ten).toBe(true));
    Object.entries(bien).forEach(([ten, [vd, kd]]) => expect(laDatLien(vd, kd), ten).toBe(false));
  });

  it("Trái đất: biển xanh lam, rừng xanh lục, sa mạc vàng, cực trắng", () => {
    const tai = (vd, kd) => mauBeMat("Trái Đất", diemTrenCau(vd, kd));
    const bien = tai(0, -150);
    expect(bien[2]).toBeGreaterThan(bien[0] + 40);
    const rung = tai(-5, -62); // Amazon
    expect(rung[1]).toBeGreaterThan(rung[0]);
    expect(rung[1]).toBeGreaterThan(rung[2]);
    const saMac = tai(23, 10); // Sahara
    expect(saMac[0]).toBeGreaterThan(saMac[2] + 40);
    const namCuc = tai(-85, 0);
    expect(Math.min(...namCuc)).toBeGreaterThan(190);
  });

  it("mỗi thiên thể một màu riêng, màu nào cũng hợp lệ và lần nào vẽ cũng ra như nhau", () => {
    const tb = Object.fromEntries(TEN.map((ten) => [ten, mauTrungBinh(ten)]));
    TEN.forEach((ten) => {
      tb[ten].forEach((x) => {
        expect(Number.isFinite(x)).toBe(true);
        expect(x).toBeGreaterThanOrEqual(0);
        expect(x).toBeLessThanOrEqual(255);
      });
      expect(mauTrungBinh(ten)).toEqual(tb[ten]);
    });
    for (let i = 0; i < TEN.length; i += 1) {
      for (let j = i + 1; j < TEN.length; j += 1) {
        const lech = Math.hypot(...tb[TEN[i]].map((x, k) => x - tb[TEN[j]][k]));
        expect(lech, `${TEN[i]} và ${TEN[j]}`).toBeGreaterThan(12);
      }
    }
    // Vài nét ai cũng biết
    expect(tb["Sao Hỏa"][0]).toBeGreaterThan(tb["Sao Hỏa"][2] + 60);
    expect(tb["Sao Hải Vương"][2]).toBeGreaterThan(tb["Sao Hải Vương"][0] + 80);
    expect(tb["Mặt Trời"][0]).toBeGreaterThan(220);
  });

  it("không có đường nối ở kinh tuyến 180°", () => {
    TEN.forEach((ten) => {
      [-60, -22, 0, 35, 70].forEach((vd) => {
        const a = mauBeMat(ten, diemTrenCau(vd, 179.999));
        const b = mauBeMat(ten, diemTrenCau(vd, -179.999));
        a.forEach((x, k) => expect(Math.abs(x - b[k]), ten).toBeLessThan(3));
      });
    });
  });

  it("mây chỉ che một phần Trái đất", () => {
    const ngau = taoNgauNhien(3);
    let che = 0;
    const n = 600;
    for (let i = 0; i < n; i += 1) {
      const m = mayTraiDat(diemTrenCau(Math.asin(ngau() * 2 - 1) / DO, ngau() * 360 - 180));
      expect(m).toBeGreaterThanOrEqual(0);
      expect(m).toBeLessThanOrEqual(1);
      if (m > 0.3) che += 1;
    }
    expect(che / n).toBeGreaterThan(0.1);
    expect(che / n).toBeLessThan(0.6);
  });

  it("vành Sao Thổ có khe Cassini và hai mép tan dần", () => {
    expect(mauVanhSaoTho(0.73)[3]).toBeLessThan(0.1);
    expect(mauVanhSaoTho(0.5)[3]).toBeGreaterThan(0.6);
    expect(mauVanhSaoTho(0.15)[3]).toBeLessThan(mauVanhSaoTho(0.5)[3]);
    expect(mauVanhSaoTho(0)[3]).toBe(0);
    expect(mauVanhSaoTho(1)[3]).toBe(0);
  });

  it("số ngẫu nhiên có hạt: cùng hạt thì cùng dãy", () => {
    const a = taoNgauNhien(42);
    const b = taoNgauNhien(42);
    for (let i = 0; i < 50; i += 1) {
      const x = a();
      expect(x).toBe(b());
      expect(x).toBeGreaterThanOrEqual(0);
      expect(x).toBeLessThan(1);
    }
  });
});
