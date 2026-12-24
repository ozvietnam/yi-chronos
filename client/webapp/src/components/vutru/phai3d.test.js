import { describe, expect, it } from "vitest";
import mau from "./mau_luc.json";
import { huongKinhDo } from "./canh3d.js";
import { KIEU_VANH, PHAI_DU_PHONG, R_VANH_DAU, banKinhNgoai, oLucSinh, themVachQue, xepVanh } from "./phai3d.js";

const PHAI = mau.nay.luc.phai;
const phai = (id) => PHAI.find((p) => p.id === id);

describe("các vành của từng phái", () => {
  it("phái nào máy chủ trả cũng có màu riêng và bề rộng", () => {
    expect(PHAI.length).toBeGreaterThanOrEqual(8);
    PHAI.forEach((p) => expect(KIEU_VANH[p.id], p.id).toBeTruthy());
    expect(new Set(PHAI.map((p) => KIEU_VANH[p.id].mau)).size).toBe(PHAI.length);
  });

  it("bật tắt vành nào thì các vành còn lại dồn sát vào, không chồng lên nhau", () => {
    const tat = xepVanh(PHAI, new Set());
    expect(tat).toEqual([]);
    expect(banKinhNgoai(tat)).toBe(R_VANH_DAU);
    const het = xepVanh(PHAI, new Set(PHAI.map((p) => p.id)));
    expect(het).toHaveLength(PHAI.length);
    het.forEach((v, i) => expect(v.trong).toBeGreaterThanOrEqual(i ? het[i - 1].ngoai : R_VANH_DAU));
    const mot = xepVanh(PHAI, new Set(["ky_mon"]));
    expect(mot.map((v) => v.phai.id)).toEqual(["ky_mon"]);
    expect(mot[0].trong).toBe(R_VANH_DAU);
  });

  it("phép chọn ô theo Mặt trời ở trình duyệt trùng với ô máy chủ chọn", () => {
    const { luc } = mau.nay;
    PHAI.filter((p) => p.id !== "tu_vi").forEach((p) => {
      expect(oLucSinh(p, luc.mat_troi.kinh_do, luc.mat_trang.thang_am), p.id).toBe(p.dang);
    });
  });

  it("ô vắt qua 360° vẫn tìm ra, thiếu số thì không chọn bừa", () => {
    const xuan = phai("mai_hoa").o.findIndex((o) => o.nhan === "Chấn · Tốn");
    expect(oLucSinh(phai("mai_hoa"), 359.9)).toBe(xuan);
    expect(oLucSinh(phai("mai_hoa"), 3)).toBe(xuan);
    expect(oLucSinh(phai("bat_tu"), undefined)).toBe(-1);
  });

  it("vạch quẻ: hào liền một khúc, hào đứt hai khúc, hào dưới cùng ở phía tâm", () => {
    const lien = [];
    const dut = [];
    themVachQue(lien, { tu: 0, den: 30, hao: [1, 1, 1, 1, 1, 1] }, 7, 8);
    themVachQue(dut, { tu: 0, den: 30, hao: [0, 1, 1, 1, 1, 1] }, 7, 8);
    const banKinh = (d, i) => Math.hypot(d[i * 3], d[i * 3 + 2]);
    expect(banKinh(lien, 0)).toBeLessThan(banKinh(lien, lien.length / 3 - 1));
    // Chính giữa ô: hào dưới cùng của quẻ có hào âm thì trống, của quẻ thuần dương thì kín.
    const [gx, , gz] = huongKinhDo(15, 7.08);
    const phu = (d) => {
      for (let i = 0; i < d.length; i += 9) {
        const t = [0, 3, 6].map((k) => [d[i + k], d[i + k + 2]]);
        const dau = t.map(([x, z], k) => {
          const [u, v] = t[(k + 1) % 3];
          return (u - x) * (gz - z) - (v - z) * (gx - x);
        });
        if (dau.every((x) => x >= -1e-9) || dau.every((x) => x <= 1e-9)) return true;
      }
      return false;
    };
    expect(phu(lien)).toBe(true);
    expect(phu(dut)).toBe(false);
  });

  it("chưa có dữ liệu máy chủ thì vẫn có vành định hướng", () => {
    expect(xepVanh(PHAI_DU_PHONG, new Set(["tay"]))[0].phai.o).toHaveLength(12);
  });
});
