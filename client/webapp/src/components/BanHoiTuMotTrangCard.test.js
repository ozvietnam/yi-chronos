import { afterEach, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import BanHoiTuMotTrangCard from "./BanHoiTuMotTrangCard.vue";

let app, host;
afterEach(() => {
  if (app) app.unmount();
  if (host) host.remove();
});

it("hiển thị đúng 3 khối Hội Tụ 1 Trang (đồng thuận, khác biệt, 3 hành động)", async () => {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(BanHoiTuMotTrangCard, {
    data: {
      schools_included: ["Bát Tự", "Tử Vi"],
      diem_dong_thuan: [{ chu_de: "Nhịp nền", noi_dung: "Cùng hướng cần bồi dưỡng." }],
      khac_biet_va_ly_do: [{
        chu_de: "Hành chủ đạo",
        goc_nhin_a: "Bát Tự: Thủy",
        goc_nhin_b: "Tử Vi: Hỏa Cục",
        ly_do: "Khác hệ quy chiếu Can ngày vs cung Mệnh.",
      }],
      hanh_dong_thuc_te: [
        { so: 1, can_cu_phai: "Bát Tự", viec_nen_lam: "Giữ nhịp nghỉ", viec_nen_tranh: "Tránh quá tải" },
        { so: 2, can_cu_phai: "Tử Vi", viec_nen_lam: "Chọn 1-2 mục tiêu", viec_nen_tranh: "Tránh suy diễn đơn lẻ" },
        { so: 3, can_cu_phai: "Thực tế", viec_nen_lam: "Kiểm bằng số liệu", viec_nen_tranh: "Tránh lo ngày kỵ đại trà" },
      ],
      paradigm_guard: "Không tiên tri định mệnh.",
    },
  });
  app.mount(host);
  await nextTick();
  expect(host.querySelectorAll(".ht1-block").length).toBe(3);
  expect(host.textContent).toContain("1. Điểm đồng thuận");
  expect(host.textContent).toContain("2. Chỗ khác biệt & lý do");
  expect(host.textContent).toContain("3. Ba hành động thực tế");
  expect(host.querySelectorAll(".ht1-block-act li").length).toBe(3);
  expect(host.textContent).toContain("Không tiên tri định mệnh.");
});
