/**
 * Tìm lại giờ sinh (ADR-0033): khách chưa đăng nhập đi trọn ba bước; câu hỏi nào cũng hiện sách và trang;
 * kết quả không tự ghi vào hồ sơ mà chỉ chuyển giờ đã chọn về trang đầu; lỗi máy chủ thành câu dễ hiểu.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

const UV = [
  { ma: "1979-05-03T08:00", gio: "Thìn", ten: "Thìn", khoang: "7 đến 9 giờ", menh: "Sửu", chinh_tinh: ["Vũ Khúc", "Tham Lang"], than_cu: "Tài Bạch" },
  { ma: "1979-05-03T10:00", gio: "Tỵ", ten: "Tỵ", khoang: "9 đến 11 giờ", menh: "Tý", chinh_tinh: [], than_cu: "Phu Thê" },
];
const CAU = [{ ma: "tinh_net", cau: "Bạn gần với kiểu nào hơn?", vi_sao: "Lệch một giờ thì cung Mệnh nhảy sang cung bên cạnh.", tuy_chon: false,
  nguon: [{ sach: "Tử Vi Giảng Minh", tac_gia: "Thiên Phúc Vũ Tiến Phúc", trang: "63", cau: "Giờ Thìn, Mạng ở Sửu, cung Âm, là người rộng rãi" }],
  lua_chon: [{ gia_tri: "can_than", nhan: "Cẩn thận" }, { gia_tri: "phong_khoang", nhan: "Rộng rãi" }, { gia_tri: "khong_ro", nhan: "Khó nói" }] }];
const CHUNG = { nam_co_doi_gio: false, doi_gio: null, ung_vien: UV, cau_hoi: CAU, luu_y: "Đây là phép phối kiểm, không phải phép đo giờ.",
  sach_con_ghi: [{ y: "Lúc lọt lòng…", nguon: { sach: "Toàn Thư", tac_gia: "x", trang: "tr. 395", cau: "子午卯酉面向天" }, vi_sao_khong_cham: "Ít ai còn người kể lại." }] };
const KET = { muc: "nghieng", dau: UV[1].ma, con_lai: [UV[1].ma], so_cau_co_tin: 1, xep_hang: [
  { ma: UV[1].ma, phan: 0.7, ly_do: [{ ma: "tinh_net", hop: true, tra_loi: "Cẩn thận" }] },
  { ma: UV[0].ma, phan: 0.3, ly_do: [{ ma: "tinh_net", hop: false, tra_loi: "Cẩn thận" }] }] };

describe("TimGioSinh", () => {
  let app, host, goi, traVe, daChon;
  const cho = async () => { for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };
  const dat = (el, v) => { el.value = v; el.dispatchEvent(new Event(el.tagName === "SELECT" ? "change" : "input")); };
  const o = (nhan) => host.querySelector(`[aria-label="${nhan}"]`);
  const nut = (chu) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(chu));
  const gui = async () => { host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true })); await cho(); };
  const thanTim = () => goi.filter((g) => g.url.includes("/api/gio-sinh/tim")).map((g) => JSON.parse(g.body));

  async function dung(props = {}) {
    host = document.createElement("div"); document.body.appendChild(host);
    const { default: TimGioSinh } = await import("./TimGioSinh.vue");
    app = createApp({ render: () => h(TimGioSinh, { ...props, onChon: (c) => daChon.push(c) }) }); app.mount(host); await cho();
  }

  beforeEach(() => {
    vi.resetModules();
    document.body.innerHTML = ""; goi = []; daChon = [];
    traVe = (than) => ({ status: 200, than: { ...CHUNG, ket_qua: than.tra_loi ? KET : null } });
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body });
      if (String(url).includes("/api/gio-sinh/luc")) return { ok: true, status: 200, json: async () => ({ luc: [{ ma: "ga_gay", nhan: "Gà gáy", gio: "Sửu" }] }) };
      const r = traVe(JSON.parse(opt.body || "{}"));
      return { ok: r.status === 200, status: r.status, json: async () => r.than };
    }));
  });
  afterEach(() => { app?.unmount(); vi.unstubAllGlobals(); });

  it("đi trọn ba bước: nhập → câu hỏi có sách và trang → kết quả, rồi chuyển giờ đã chọn về trang đầu", async () => {
    await dung({ ngay: "1979-05-03", gioi: "nam" });
    expect([o("Ngày sinh").value, o("Tháng sinh").value, o("Năm sinh").value]).toEqual(["3", "5", "1979"]);   // điền sẵn, khỏi gõ lại
    dat(o("Giờ được nghe nói"), "9"); await gui();
    expect(thanTim()[0]).toEqual({ ngay: "1979-05-03", gioi: "nam", mien: null, biet: { kieu: "gan", gio: "09:00" } });
    expect(host.textContent).toContain("Giờ Thìn"); expect(host.textContent).toContain("không có chính tinh");
    expect(host.textContent).toContain("«Tử Vi Giảng Minh», Thiên Phúc Vũ Tiến Phúc, tr. 63");
    expect(nut("Xem kết quả").disabled).toBe(true);                       // chưa trả lời câu nào thì chưa cho chấm
    host.querySelector('input[value="can_than"]').click(); await cho(); await gui();
    expect(thanTim()[1].tra_loi).toEqual({ tinh_net: "can_than" });
    expect(host.querySelector("[role=status]").textContent).toContain("hơi nghiêng về giờ Tỵ");
    expect(host.textContent).toContain("Hợp 1 trên 1 câu"); expect(host.textContent).toContain("không phải phép đo");
    expect(host.textContent).not.toMatch(/chắc chắn|100%|70%/);
    const { gioSinhCho } = await import("../lib/gioSinhChon.js");
    nut("Dùng giờ Tỵ").click(); await cho();
    expect(gioSinhCho.value).toEqual({ sinh: "1979-05-03T10:00", gioi: "nam", gio: "Tỵ", timezone: undefined, daLui: false });
    expect(daChon).toHaveLength(1);
  });

  it("năm 1943–1975 mới hỏi miền, và gửi miền lên máy chủ", async () => {
    await dung({ ngay: "1990-03-14", gioi: "nữ" });
    expect(host.textContent).not.toContain("Sinh ở miền nào");
    dat(o("Năm sinh"), "1970"); await cho();
    expect(host.textContent).toContain("Sinh ở miền nào");
    host.querySelector('input[value="nam"][name="tgs-mien"]').click(); await cho();
    dat(o("Giờ được nghe nói"), "7"); dat(o("Phút được nghe nói"), "30");
    traVe = () => ({ status: 200, than: { ...CHUNG, nam_co_doi_gio: true, doi_gio: { tru: 1, khac: [], dong_ho: "7:30", gio_lap_la: "6:30", lui_ngay: false,
      ly_do: "Từ đầu năm 1960, miền Nam vặn đồng hồ sớm lên một giờ.", nguon: [{ sach: "Tử Vi Hàm Số", tac_gia: "Nguyễn Phát Lộc", trang: "8–9", hien: "«Tử Vi Hàm Số», Nguyễn Phát Lộc, tr. 8–9" }] }, ket_qua: null } });
    await gui();
    expect(thanTim()[0]).toMatchObject({ ngay: "1970-03-14", mien: "nam", biet: { kieu: "gan", gio: "07:30" } });
    expect(host.textContent).toContain("chạy sớm 1 giờ"); expect(host.textContent).toContain("6:30"); expect(host.textContent).toContain("«Tử Vi Hàm Số», Nguyễn Phát Lộc, tr. 8–9");
  });

  it.each([
    [{}, "đủ ngày, tháng, năm"],
    [{ ngay: "1990-02-31" }, "không có trên lịch"],
    [{ ngay: "1990-03-14" }, "chọn nam hay nữ"],
    [{ ngay: "1990-03-14", gioi: "nữ" }, "chọn giờ ghi trên giấy"],
  ])("thiếu hoặc sai %j → nói rõ chỗ cần sửa, không gọi máy chủ", async (props, cau) => {
    await dung(props); await gui();
    expect(host.querySelector("[role=alert]").textContent).toContain(cau);
    expect(thanTim()).toHaveLength(0);
  });

  it("không biết gì → nói trước là phép của sách chỉ tách được hai giờ liền nhau", async () => {
    await dung({ ngay: "1990-03-14", gioi: "nữ" });
    host.querySelector('input[value="khong"]').click(); await cho();
    expect(host.textContent).toContain("chỉ đủ sức tách hai giờ liền nhau");
    await gui();
    expect(thanTim()[0].biet).toEqual({ kieu: "khong" });
  });

  it("máy chủ hỏng hoặc quá lượt → câu dễ hiểu, không hiện mã lỗi", async () => {
    await dung({ ngay: "1990-03-14", gioi: "nữ" });
    dat(o("Giờ được nghe nói"), "9");
    traVe = () => ({ status: 429, than: { detail: "Rate limit exceeded" } }); await gui();
    expect(host.querySelector("[role=alert]").textContent).toContain("chờ một lát");
    traVe = () => ({ status: 500, than: {} }); await gui();
    expect(host.querySelector("[role=alert]").textContent).not.toMatch(/500|HTTP|detail|Rate/);
  });
});
