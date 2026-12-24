/**
 * Giờ sinh vừa chọn ở "Tìm lại giờ sinh" (ADR-0033), chờ trang đầu nhận để điền vào ô ngày sinh.
 * Không tự ghi vào hồ sơ: người dùng xem lại rồi tự bấm "Xem lá số".
 */
import { ref } from "vue";
import { sangMuc } from "./loiDeHieu.js";

export const gioSinhCho = ref(null);   // { sinh: "YYYY-MM-DDTHH:mm", gioi: "nam" | "nữ", gio: "Mão", timezone, daLui }: giờ trên đồng hồ năm ấy (ADR-0040)

export function dungGioSinh(chon) {
  gioSinhCho.value = chon;
  sangMuc("trang-chu");
}
