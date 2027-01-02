/**
 * Chọn bảng Tứ Hóa theo phái: ở bảng mặc định lời gọi API không đổi; đổi phái thì gửi mã phái và báo vẽ lại.
 */
import { afterEach, describe, expect, it } from "vitest";
import { createApp, h, nextTick } from "vue";

import TuHoaPhaiChon from "./TuHoaPhaiChon.vue";
import { kemTuHoaPhai, nhanLuaChon, phaiTuHoa, tenPhaiDangChon } from "../composables/useTuHoaPhai.js";

const LUA_CHON = {
  dang_dung: "mac_dinh",
  can: "Canh",
  khac_nhau: true,
  cac_phai: [
    { ma: "mac_dinh", ten: "Số đông sách (mặc định)", nguon: "sách A",
      tu_hoa: { "Lộc": "Thái Dương", "Quyền": "Vũ Khúc", "Khoa": "Thái Âm", "Kỵ": "Thiên Đồng" } },
    { ma: "trung_chau", ten: "Trung Châu", nguon: "sách B",
      tu_hoa: { "Lộc": "Thái Dương", "Quyền": "Vũ Khúc", "Khoa": "Thiên Phủ", "Kỵ": "Thiên Đồng" } },
  ],
};

let go = () => {};
function mo(props = {}) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp({ render: () => h(TuHoaPhaiChon, props) });
  app.mount(host);
  go = () => { app.unmount(); host.remove(); };
  return host;
}

afterEach(() => {
  go();
  go = () => {};
  phaiTuHoa.value = "mac_dinh";
  nhanLuaChon(null);
});

describe("TuHoaPhaiChon", () => {
  it("chưa có dữ liệu thì không hiện gì", () => {
    expect(mo().querySelector("select")).toBeNull();
  });

  it("ở bảng mặc định, lời gọi API giữ nguyên và không hiện nhãn phái", () => {
    nhanLuaChon(LUA_CHON);
    const goi = { gender: "nam" };
    expect(kemTuHoaPhai(goi)).toBe(goi);
    expect(tenPhaiDangChon.value).toBe("");
  });

  it("đổi phái: gửi mã phái, hiện tên và nguồn, báo vẽ lại đúng một lần", async () => {
    nhanLuaChon(LUA_CHON);
    let lan = 0;
    const host = mo({ onDoi: () => { lan += 1; } });
    const select = host.querySelector("select");
    expect([...select.options].map((o) => o.textContent)).toEqual([
      "Số đông sách (mặc định): Thái Âm hóa Khoa, Thiên Đồng hóa Kỵ",
      "Trung Châu: Thiên Phủ hóa Khoa, Thiên Đồng hóa Kỵ",
    ]);

    select.value = "trung_chau";
    select.dispatchEvent(new Event("change"));
    await nextTick();

    expect(lan).toBe(1);
    expect(kemTuHoaPhai({ gender: "nam" })).toEqual({ gender: "nam", tu_hoa_phai: "trung_chau" });
    expect(tenPhaiDangChon.value).toBe("Trung Châu");
    expect(host.textContent).toContain("Nguồn: sách B.");
    expect(host.textContent).toContain("bài đọc sâu (hồ sơ nội bộ)");
    expect(host.textContent).toContain("chọn bảng khác sẽ mở một bản đọc riêng.");
    expect(host.textContent).not.toMatch(/(?<![\p{L}])xu(?![\p{L}])/iu);
  });

  it("can mà các phái chép như nhau thì nói rõ lá số không đổi", () => {
    nhanLuaChon({ ...LUA_CHON, can: "Giáp", khac_nhau: false });
    const host = mo();
    expect(host.textContent).toContain("Can Giáp: các phái chép như nhau, lá số không đổi.");
    expect(host.querySelector("option").textContent).toBe("Số đông sách (mặc định)");
  });
});
