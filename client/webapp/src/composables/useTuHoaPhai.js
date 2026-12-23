/**
 * Bảng Tứ Hóa đang chọn theo phái — một chỗ giữ cho lá số và các màn hình vận hạn.
 *
 * Danh sách phái lấy từ API (`tu_hoa_lua_chon` của /api/tu-vi/cast), không chép lại ở đây.
 * Chỉ nhớ trong lần mở trang: mở lại thì về bảng mặc định, để hai máy luôn thấy cùng một lá số.
 */
import { computed, ref } from "vue";

const MAC_DINH = "mac_dinh";

export const phaiTuHoa = ref(MAC_DINH);
export const luaChonTuHoa = ref(null);   // { dang_dung, can, khac_nhau, cac_phai: [{ ma, ten, nguon, tu_hoa }] }

export function nhanLuaChon(luaChon) {
  luaChonTuHoa.value = luaChon || null;
}

/** Tên phái đang chọn; rỗng khi đang ở bảng mặc định (màn hình khỏi hiện nhãn). */
export const tenPhaiDangChon = computed(() => {
  if (phaiTuHoa.value === MAC_DINH) return "";
  const phai = luaChonTuHoa.value?.cac_phai?.find((p) => p.ma === phaiTuHoa.value);
  return phai?.ten || phaiTuHoa.value;
});

/** Thêm phái đang chọn vào lời gọi API; ở bảng mặc định thì giữ nguyên lời gọi cũ. */
export function kemTuHoaPhai(payload) {
  return phaiTuHoa.value === MAC_DINH ? payload : { ...payload, tu_hoa_phai: phaiTuHoa.value };
}
