// Các câu ở mục "Cùng chiêm nghiệm" đều khẳng định điều đo được trên tám vành. Ở đây kiểm từng câu
// với tệp mẫu do máy chủ tính (test máy chủ giữ cho khớp): cách chia đổi thì test đỏ, phải viết lại câu.
import { describe, expect, it } from "vitest";
import { createApp, h, nextTick } from "vue";

import ChiemNghiem from "./ChiemNghiem.vue";
import { TAM_TIET, baVanhDongChi, catTai, haiChoNgoi, menhTheoGio, mocChung } from "./chiemNghiem.js";
import mau from "./mau_luc.json";

const luc = mau.nay.luc;
const { phai } = luc;
const mon = (id) => phai.find((p) => p.id === id);

describe("điều 1: mốc chung", () => {
  const m = mocChung(phai);
  it("tám môn, nhiều nhất năm môn gặp nhau, đúng ở bốn tiết Lập", () => {
    expect(m.soMon).toBe(8);
    expect(m.nhieuNhat).toBe(5);
    expect([...m.choNhieuNhat].sort()).toEqual(["Lập đông", "Lập hạ", "Lập thu", "Lập xuân"].sort());
  });
  it("Đông chí là mốc của Hà Lạc, Kỳ Môn, Chiêm tinh Tây; với Bát Tự và Mai Hoa nó nằm giữa ô", () => {
    for (const id of ["ha_lac", "ky_mon", "tay"]) expect(catTai(mon(id), 270), id).toBe(true);
    for (const id of ["bat_tu", "mai_hoa"]) expect(catTai(mon(id), 270), id).toBe(false);
    const ty = mon("bat_tu").o.find((o) => o.nhan === "Tý");
    expect((ty.tu + ty.den) / 2).toBe(270);
  });
  it("điểm đầu của ba môn ở câu gom", () => {
    expect(mon("ky_mon").o[0]).toMatchObject({ nhan: "Dương độn", tu: 270 });
    expect(mon("tay").o[0].tu).toBe(0);
    expect(mon("bat_tu").o.find((o) => o.nhan === "Dần").tu).toBe(315);
  });
});

describe("điều 2: Đông chí", () => {
  const ba = baVanhDongChi(phai);
  it("Phục nằm đúng Đông chí ở cả hai vành, một vạch dương dưới cùng", () => {
    const kd = ba.kinhDich.find((o) => o.nhan === "Phục");
    const hc = ba.hoangCuc.find((o) => o.nhan === "Phục");
    expect(kd.giua).toBe(180);
    expect(hc.dau).toBe(180);
    expect(kd.hao).toEqual([1, 0, 0, 0, 0, 0]);
    expect(hc.hao).toEqual(kd.hao);
  });
  it("Dương độn mở ở Đông chí; ba dải phủ kín một năm, không tràn khung", () => {
    expect(ba.kyMon.find((o) => o.nhan === "Dương độn").dau).toBe(180);
    for (const dai of [ba.hoangCuc, ba.kyMon]) {
      expect(dai.reduce((t, o) => t + o.cuoi - o.dau, 0)).toBeCloseTo(360);
      expect(dai.every((o) => o.dau >= 0 && o.cuoi <= 360)).toBe(true);
    }
  });
});

describe("điều 3: hai chỗ ngồi", () => {
  const { que, buoc } = haiChoNgoi(phai);
  it("sáu quẻ cùng thứ tự; ở vành tháng cách đều 30°, ở Hoàng Cực mỗi bước bằng nửa bước trước", () => {
    expect(que.map((q) => q.ten)).toEqual(["Phục", "Lâm", "Thái", "Đại Tráng", "Quải", "Càn"]);
    que.slice(1).forEach((q, i) => expect(q.thang[0] - que[i].thang[0]).toBe(30));
    expect(buoc[0]).toBe(90);
    buoc.slice(1).forEach((b, i) => expect(b).toBeCloseTo(buoc[i] / 2));
  });
  it("Thái từ Lập xuân ở vành tháng, từ Lập hạ ở Hoàng Cực", () => {
    const thai = que.find((q) => q.ten === "Thái");
    expect(thai.thang[0]).toBe(45);
    expect(thai.tien[0]).toBe(135);
  });
  it("nửa năm từ Hạ chí cũng rút ngắn như vậy, và sau Càn là Cấu", () => {
    const hc = mon("hoang_cuc").o;
    const cho = mon("kinh_dich").o.filter((o) => !o.hao[0]).map((o) => hc.findIndex((x) => x.hao.join("") === o.hao.join(""))).sort((a, b) => a - b);
    expect(cho.slice(1).map((c, i) => c - cho[i])).toEqual([16, 8, 4, 2, 1]);
    expect(hc[hc.findIndex((o) => o.nhan === "Càn") + 1].nhan).toBe("Cấu");
  });
});

describe("điều 4: cung Mệnh theo giờ", () => {
  const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
  it.each([["nay"], ["sinh"]])("khớp phép của sách ở ảnh chụp %s: từ Dần đếm thuận tới tháng, rồi đếm nghịch tới giờ", (anh) => {
    const l = mau[anh].luc;
    const bang = menhTheoGio(l.phai, l.trai_dat.gio_chi);
    CHI.forEach((gio, g) => {
      const theoSach = (((2 + l.mat_trang.thang_am - 1 - g) % 12) + 12) % 12;
      expect(bang.find((o) => o.gio === gio).chi).toBe(CHI[theoSach]);
    });
    expect(bang.filter((o) => o.dang)).toHaveLength(1);
  });
});

describe("ChiemNghiem.vue", () => {
  async function ve() {
    const el = document.createElement("div");
    const xem = [];
    createApp({ render: () => h(ChiemNghiem, { luc, onXemVanh: (ids) => xem.push(ids) }) }).mount(el);
    await nextTick();
    return { el, xem, chu: () => el.textContent.replace(/\s+/g, " ") };
  }
  it("bốn điều, mỗi điều có hình, phần đo được, phần cách hiểu, câu hỏi", async () => {
    const { el, chu } = await ve();
    const dieu = [...el.querySelectorAll(".dieu")];
    expect(dieu).toHaveLength(4);
    for (const d of dieu) {
      expect(d.querySelector("svg.hinh")).toBeTruthy();
      expect(d.textContent).toContain("Đo được.");
      expect(d.textContent).toContain("Cách hiểu.");
      expect(d.querySelector(".hoi").textContent.trim()).toMatch(/\?$/);
    }
    expect(chu()).toContain("90°, 45°, 22,5°, 11,25°, 5,63°");
    expect(chu()).not.toMatch(/NaN|undefined/);
    expect(el.innerHTML).not.toMatch(/NaN|undefined/);
  });
  it("bấm một tiết thì đổi danh sách môn; bấm nút 3D thì báo đúng các vành có thật", async () => {
    const { el, xem } = await ve();
    [...el.querySelectorAll(".chon-tiet button")].find((b) => b.textContent === "Lập xuân").click();
    await nextTick();
    expect(el.querySelector(".ket b").textContent).toContain("Lập xuân: 5 trên 8");
    expect(el.querySelectorAll(".the-mon")).toHaveLength(5);
    el.querySelectorAll(".xem").forEach((b) => b.click());
    expect(xem).toHaveLength(4);
    expect(xem[0]).toHaveLength(TAM_TIET.length);
    expect(xem.flat().every((id) => mon(id))).toBe(true);
  });
});
