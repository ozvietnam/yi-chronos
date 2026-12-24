// Các vành của từng phái quanh cảnh 3D: xếp chỗ, chọn ô đang tới lượt, dựng hình các vạch quẻ.
// Không gọi three.js, để test chạy được trong Node. Ô và câu sách do máy chủ trả (engine/vu_tru_phai.py).

import { huongKinhDo } from "./canh3d.js";

export const R_VANH_DAU = 6.3;
const KHE = 0.1;

// Bề rộng vành và màu. Màu ở nút bấm trùng màu vành, nhìn là biết vành nào của môn nào.
export const KIEU_VANH = {
  tay: { rong: 0.62, mau: "#8fe9dc" },
  bat_tu: { rong: 0.56, mau: "#f2c14e" },
  tu_vi: { rong: 0.86, mau: "#b79cf2" },
  kinh_dich: { rong: 1.0, mau: "#e3ebf0" },
  mai_hoa: { rong: 0.54, mau: "#f29cb7" },
  ha_lac: { rong: 0.54, mau: "#7fb4ff" },
  ky_mon: { rong: 0.5, mau: "#f0925a" },
  hoang_cuc: { rong: 1.05, mau: "#a5dc74" }
};

const CUNG_TAY = ["Bạch Dương", "Kim Ngưu", "Song Tử", "Cự Giải", "Sư Tử", "Xử Nữ", "Thiên Bình", "Bọ Cạp", "Nhân Mã", "Ma Kết", "Bảo Bình", "Song Ngư"];

/** Khi máy chủ chưa trả dữ liệu thì vẫn còn vành mười hai cung để định hướng. */
export const PHAI_DU_PHONG = [
  { id: "tay", ten: "Chiêm tinh Tây", loai: "do", cach: "", o: CUNG_TAY.map((nhan, i) => ({ tu: i * 30, den: i * 30 + 30, nhan, loi: "" })), dang: -1 }
];

/** Xếp các vành đang bật nối nhau từ trong ra ngoài, theo thứ tự máy chủ trả. */
export function xepVanh(cacPhai, dangBat) {
  let trong = R_VANH_DAU;
  return cacPhai
    .filter((p) => dangBat.has(p.id) && KIEU_VANH[p.id])
    .map((p) => {
      const cho = { phai: p, trong, ngoai: trong + KIEU_VANH[p.id].rong, mau: KIEU_VANH[p.id].mau };
      trong = cho.ngoai + KHE;
      return cho;
    });
}

export function banKinhNgoai(cacVanh) {
  return cacVanh.length ? cacVanh[cacVanh.length - 1].ngoai : R_VANH_DAU;
}

/** Ô đang tới lượt ở lúc sinh: vành đi theo tháng âm lịch thì tìm theo tháng, còn lại theo chỗ Mặt trời đứng. */
export function oLucSinh(phai, kinhDo, thangAm) {
  if (phai.o.some((o) => o.thang_am)) return phai.o.findIndex((o) => o.thang_am === thangAm);
  if (typeof kinhDo !== "number") return -1;
  return phai.o.findIndex((o) => (((kinhDo - o.tu) % 360) + 360) % 360 < o.den - o.tu);
}

/** Khúc vành khăn thành các tam giác, thêm thẳng vào mảng toạ độ. */
export function themKhucVanh(diem, tu, den, trong, ngoai, buoc = 3) {
  const soKhuc = Math.max(1, Math.ceil((den - tu) / buoc));
  for (let i = 0; i < soKhuc; i += 1) {
    const a = tu + ((den - tu) * i) / soKhuc;
    const b = tu + ((den - tu) * (i + 1)) / soKhuc;
    const [p, q, r, s] = [huongKinhDo(a, trong), huongKinhDo(a, ngoai), huongKinhDo(b, ngoai), huongKinhDo(b, trong)];
    diem.push(...p, ...q, ...r, ...p, ...r, ...s);
  }
}

/** Sáu vạch của một quẻ nằm trong ô: hào dưới cùng ở phía tâm, hào âm đứt ở giữa. */
export function themVachQue(diem, o, trong, ngoai) {
  const giua = (o.tu + o.den) / 2;
  const nua = Math.min(((o.den - o.tu) / 2) * 0.76, 6);
  const buoc = (ngoai - trong) / 6;
  o.hao.forEach((hao, i) => {
    const r0 = trong + i * buoc + buoc * 0.2;
    const r1 = r0 + buoc * 0.58;
    if (hao) {
      themKhucVanh(diem, giua - nua, giua + nua, r0, r1);
    } else {
      themKhucVanh(diem, giua - nua, giua - nua * 0.2, r0, r1);
      themKhucVanh(diem, giua + nua * 0.2, giua + nua, r0, r1);
    }
  });
}
