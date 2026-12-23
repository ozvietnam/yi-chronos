import { afterEach, expect, it, vi } from "vitest";
import { createApp } from "vue";
import SachDungToiDau from "./SachDungToiDau.vue";

const s = (ma, them) => ({ ma, ten: ma, tac_gia: "", trang: 10, ban_chep: [], ghi_chu: "", trang_hong: null, kho: null, vao_bai: 0, buoc_ten: "đã đọc thành chữ", ...them });
const DU = {
  sach: [s("A", { kho: { cau: 1200, duyet: 900 }, vao_bai: 300, buoc_ten: "đã vào bài luận", ban_chep: ["A2"] }), s("B")],
  tong: { bo: 2, ban_chep: 1, theo_buoc: { "đã vào bài luận": 1, "đã tách ý": 0, "đã đọc thành chữ": 1 }, cau_trong_kho: 1200, cau_vao_bai: 300 },
};
const nghi = () => new Promise(r => setTimeout(r));
async function ve(traLoi) {
  vi.stubGlobal("fetch", vi.fn(async () => traLoi));
  const el = document.createElement("div");
  createApp(SachDungToiDau).mount(el);
  await nghi();
  return el;
}
afterEach(() => vi.unstubAllGlobals());

it("hiện từng cuốn dùng tới đâu và lọc được theo bước", async () => {
  const el = await ve({ ok: true, json: async () => DU });
  expect(el.querySelectorAll("tbody tr")).toHaveLength(2);
  expect(el.textContent).toContain("1.200");
  expect(el.textContent).toContain("Còn 1 bản chép");
  [...el.querySelectorAll(".sdt-loc button")].find(b => b.textContent.startsWith("đã đọc")).click();
  await nghi();
  expect([...el.querySelectorAll("tbody tr")].map(r => r.querySelector("th").textContent.trim())).toEqual(["B"]);
});

it("máy chủ báo lỗi thì nói ra, không để trang trống", async () => {
  const el = await ve({ ok: false, status: 500 });
  expect(el.querySelector("[role=alert]").textContent).toContain("500");
});
