// Bốn điều nhận ra khi đặt tám môn lên cùng một vòng trời. Mọi con số tính từ `luc.phai` do máy chủ trả
// (engine/vu_tru_phai.py), không gõ tay: vành nào đổi cách chia thì câu chữ và hình đổi theo.

export const TAM_TIET = [
  { ten: "Đông chí", kinhDo: 270 },
  { ten: "Lập xuân", kinhDo: 315 },
  { ten: "Xuân phân", kinhDo: 0 },
  { ten: "Lập hạ", kinhDo: 45 },
  { ten: "Hạ chí", kinhDo: 90 },
  { ten: "Lập thu", kinhDo: 135 },
  { ten: "Thu phân", kinhDo: 180 },
  { ten: "Lập đông", kinhDo: 225 },
];
const HAI_BON_MOC = Array.from({ length: 24 }, (_, i) => i * 15);
const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const vong = (x) => ((x % 360) + 360) % 360;
const trung = (a, b) => Math.abs(((a - b + 540) % 360) - 180) < 0.01;
const theoId = (phai) => Object.fromEntries((phai || []).map((p) => [p.id, p]));

export const catTai = (p, kinhDo) => p.o.some((o) => trung(vong(o.tu), kinhDo));

/** Điều 1: ở mỗi tiết có những môn nào đặt mốc chia. */
export function mocChung(phai) {
  const dem = HAI_BON_MOC.map((kinhDo) => ({ kinhDo, mon: phai.filter((p) => catTai(p, kinhDo)).map((p) => p.id) }));
  const nhieuNhat = Math.max(...dem.map((d) => d.mon.length));
  return {
    tamTiet: TAM_TIET.map((t) => ({ ...t, mon: dem.find((d) => d.kinhDo === t.kinhDo).mon })),
    nhieuNhat,
    choNhieuNhat: dem.filter((d) => d.mon.length === nhieuNhat).map((d) => TAM_TIET.find((t) => t.kinhDo === d.kinhDo)?.ten || `${d.kinhDo}°`),
    soMon: phai.length,
  };
}

/** Điều 2: ba vành cùng đổi ở Đông chí. Trả các ô đã xếp từ Hạ chí này tới Hạ chí sau (0 tới 360). */
export function baVanhDongChi(phai) {
  const p = theoId(phai);
  const xep = (o) => {
    const dau = vong(o.tu - 90);
    const cuoi = dau + (o.den - o.tu);
    // Ô vắt qua Hạ chí thì cắt làm hai mảnh để không tràn khỏi khung.
    return cuoi > 360.001 ? [{ ...o, dau, cuoi: 360 }, { ...o, dau: 0, cuoi: cuoi - 360 }] : [{ ...o, dau, cuoi }];
  };
  return {
    kinhDich: p.kinh_dich.o.map((o) => ({ ...o, giua: vong((o.tu + o.den) / 2 - 90) })),
    hoangCuc: p.hoang_cuc.o.flatMap(xep),
    kyMon: p.ky_mon.o.flatMap(xep),
  };
}

/** Điều 3: sáu quẻ từ Đông chí tới Hạ chí, chỗ ngồi ở vành mười hai tháng và ở vành 64 quẻ. */
export function haiChoNgoi(phai) {
  const p = theoId(phai);
  const khoa = (o) => o.hao.join("");
  const tuDongChi = (x) => vong(x - 270);
  const que = p.kinh_dich.o
    .filter((o) => o.hao[0] === 1)
    .map((o) => {
      const h = p.hoang_cuc.o.find((x) => khoa(x) === khoa(o));
      const dau = tuDongChi(o.tu + 15) - 15; // ô tháng của Phục mở trước Đông chí nửa tháng nên có số âm
      return { ten: h.nhan, hao: o.hao, thang: [dau, dau + 30], tien: [tuDongChi(h.tu), tuDongChi(h.tu) + (h.den - h.tu)] };
    })
    .sort((a, b) => a.tien[0] - b.tien[0]);
  const buoc = que.slice(1).map((q, i) => q.tien[0] - que[i].tien[0]);
  return { que, buoc };
}

/** Điều 4: trong tháng này, mỗi giờ thì cung Mệnh rơi vào ô nào. Đếm nghịch theo giờ, tính từ ô máy chủ vừa trả. */
export function menhTheoGio(phai, gioChi) {
  const tuVi = theoId(phai).tu_vi;
  const nay = CHI.indexOf(gioChi);
  return tuVi.o.map((o, i) => ({
    tu: o.tu,
    den: o.den,
    chi: CHI[i],
    gio: CHI[(((nay + tuVi.dang - i) % 12) + 12) % 12],
    dang: i === tuVi.dang,
  }));
}

export function doDai(so) {
  return `${String(Math.round(so * 100) / 100).replace(".", ",")}°`;
}
