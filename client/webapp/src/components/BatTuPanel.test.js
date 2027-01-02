/**
 * Trang Tứ Trụ, năm mục đời sống (lưu niên, hôn nhân, sự nghiệp, tài vận, sức khỏe), dựng bằng DỮ LIỆU THẬT
 * của máy cho một lá mẫu (`__fixtures__/batTuMau.json`, do scripts/xuat_mau_giao_dien_bat_tu.py xuất; test
 * Python đòi tệp ấy khớp với máy). `vite build` không bắt được tên chưa khai báo trong khuôn; test này bắt:
 * không cảnh báo của Vue, không chữ "undefined", và mỗi mục có đủ câu sách kèm số trang.
 */
import fs from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import MAU from "./__fixtures__/batTuMau.json";
import {
  STORAGE_PREFIX,
  resetSoulmateStateForTest,
} from "../composables/useSoulmateProfile.js";

const PANEL_SOURCE = fs.readFileSync(path.resolve(__dirname, "BatTuPanel.vue"), "utf8");

vi.mock("../stores/userDataStore.js", async (goc) => {
  const that = await goc();
  const { ref } = await import("vue");
  return {
    ...that,
    activePerson: ref({ person_key: "self", relationship: "self", display_name: "Lá mẫu", birth_datetime_local: "1990-03-15T08:20", gender: "nữ" }),
    saveCasting: vi.fn(),
  };
});

const DUONG = {
  "/api/bat-tu/cast": () => ({ bat_tu_state: MAU.bat_tu_state }),
  "/api/ha-lac/cast": () => ({ ha_lac_state: MAU.ha_lac_state }),
  "/api/ha-lac/luan-giai": () => ({ luan_giai: MAU.ha_lac_luan }),
  "/api/bat-tu/luu-nien": () => ({ luu_nien: MAU.luu_nien }),
  "/api/bat-tu/hon-nhan": () => ({ hon_nhan: MAU.hon_nhan }),
  "/api/bat-tu/su-nghiep": () => ({ su_nghiep: MAU.su_nghiep }),
  "/api/bat-tu/tai-van": () => ({ tai_van: MAU.tai_van }),
  "/api/bat-tu/suc-khoe": () => ({ suc_khoe: MAU.suc_khoe }),
  "/api/bat-tu/luc-than": () => ({ luc_than: MAU.luc_than }),
  "/api/bat-tu/luan-giai": () => ({ luan_giai: MAU.luan_giai }),
  "/api/bat-tu/khong-gio-sinh": () => ({
    n_hours_scanned: 12,
    naive_noon_warning: "Không tự động gán giờ mặc định 12:00 Ngọ.",
    invariant_pillars: {
      year: { values: ["Canh Ngọ"], lap_xuan_transition_in_day: false },
      month: { values: ["Kỷ Mão"], exact_jie_transition_in_day: false },
      day: { values: ["Ất Dậu"] },
    },
    dung_than_distribution: { modal_element: "Thủy", modal_share: 0.58, entropy_bits: 1.42 },
    vuong_nhuoc_distribution: { modal_tag: "nhược", modal_share: 0.67, entropy_bits: 0.92 },
    ha_lac_distribution: { tien_thien_quai: { modal_value: "Thủy Hỏa Ký Tế", n_unique: 5, entropy_bits: 2.1 } },
    hourly_details: [{ chi_gio: "Tý", hour_pillar: "Bính Tý", strength_tag: "nhược", dung_than_element: "Thủy", tien_thien_quai: "Thủy Hỏa Ký Tế" }],
  }),
};

describe("BatTuPanel: năm mục đời sống", () => {
  let app, host, canhBao, goi;
  const cho = async () => { for (let i = 0; i < 10; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };
  const bam = async (lop) => { host.querySelector(lop).click(); await cho(); };
  const chuSau = (tieuDe) => {
    const h = [...host.querySelectorAll("h4.section-h")].find((x) => x.textContent.includes(tieuDe));
    expect(h, `không thấy mục ${tieuDe}`).toBeTruthy();
    let chu = h.textContent;
    for (let n = h.nextElementSibling; n && n.tagName !== "H4" && !n.querySelector?.(".apply-btn"); n = n.nextElementSibling) chu += `\n${n.textContent}`;
    return chu.replace(/[ \t]+/g, " ").replace(/\n\s*\n+/g, "\n");
  };

  beforeEach(async () => {
    localStorage.clear(); sessionStorage.clear(); resetSoulmateStateForTest(); document.body.innerHTML = "";
    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    canhBao = []; goi = [];
    Element.prototype.scrollIntoView = vi.fn();
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      goi.push({ url: String(url), body: opt.body });
      return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
               json: async () => (duong ? DUONG[duong]() : {}), text: async () => JSON.stringify(duong ? DUONG[duong]() : {}) };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BatTuPanel);
    app.config.warnHandler = (msg) => canhBao.push(msg);
    app.config.errorHandler = (err) => canhBao.push(String(err));
    app.mount(host);
    await cho();
  });
  afterEach(() => { app?.unmount(); host?.remove(); resetSoulmateStateForTest(); localStorage.clear(); vi.unstubAllGlobals(); });

  it("mục «Vì sao» đứng ngay sau bốn trụ, có câu nguyên văn, bậc của từng bước và số đo", () => {
    const chu = chuSau("Vì sao lá này đọc như vậy");
    const buoc = MAU.bat_tu_state.nguyen_ly.buoc;
    for (const b of buoc) {
      expect(chu).toContain(b.tieu_de);
      for (const l of b.loi) expect(chu).toContain(l);
      for (const t of b.trich) expect(chu).toContain(t.nguon);
    }
    expect(chu).toContain("Máy đo trên lời sách");
    const hang = [...host.querySelectorAll("[data-test=nguyen-ly-hinh] .nl-khoang")];
    expect(hang).toHaveLength(5);
    expect(hang.filter((h) => h.hasAttribute("data-la-nay"))).toHaveLength(1);
    expect(hang[4].textContent).toContain("(13/17)");
    expect(chu).toContain("Tiền đề, chưa chứng minh");
    const mo = [...host.querySelectorAll("[data-test=nguyen-ly] details")].map((d) => d.hasAttribute("open"));
    expect(mo).toEqual([true, false, false, false, false, false]);
    expect(canhBao).toEqual([]);
  });

  it("lập lá bằng ngày sinh và giới tính của người đang xem", () => {
    const than = JSON.parse(goi.find((g) => g.url.endsWith("/api/bat-tu/cast")).body);
    expect(than.birth_datetime_local).toBe("1990-03-15T08:20");
    expect(than.gender).toBe("nữ");
  });

  it("gửi reference_year nguyên hợp lệ (1..9999) lên /api/bat-tu/luan-giai và giữ tương thích ngược khi bỏ trống/sai kiểu", async () => {
    const lgReq = goi.find((g) => g.url.endsWith("/api/bat-tu/luan-giai"));
    expect(lgReq).toBeTruthy();
    const lgBody = JSON.parse(lgReq.body);
    expect(Number.isInteger(lgBody.reference_year)).toBe(true);
    expect(lgBody.reference_year).toBeGreaterThanOrEqual(1);
    expect(lgBody.reference_year).toBeLessThanOrEqual(9999);
    expect(lgBody.reference_year).toBe(new Date().getFullYear());

    const { batTuLuanGiai } = await import("../lib/api.js");
    const sent = [];
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      sent.push({ url: String(url), body: JSON.parse(opt.body || "{}") });
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({ luan_giai: MAU.luan_giai }),
        text: async () => JSON.stringify({ luan_giai: MAU.luan_giai }),
      };
    }));
    try {
      await batTuLuanGiai({ birthDatetimeLocal: "1990-03-15T08:20", gender: "nữ" });
      await batTuLuanGiai({ birthDatetimeLocal: "1990-03-15T08:20", gender: "nữ", referenceYear: 2028 });
      for (const badYear of [0, -1, 10000, 2028.5, "2028", null, true]) {
        await batTuLuanGiai({ birthDatetimeLocal: "1990-03-15T08:20", gender: "nữ", referenceYear: badYear });
      }
      expect(Object.hasOwn(sent[0].body, "reference_year")).toBe(false);
      expect(sent[1].body.reference_year).toBe(2028);
      for (let i = 2; i < sent.length; i += 1) {
        expect(Object.hasOwn(sent[i].body, "reference_year")).toBe(false);
      }
    } finally {
      globalThis.fetch = prevFetch;
    }
  });

  it("năm mục dựng được từ dữ liệu thật: có câu sách, số trang, không chữ rỗng", async () => {
    for (const lop of [".ln-trigger-btn", ".hn-trigger-btn", ".sn-trigger-btn", ".tv-trigger-btn", ".sk-trigger-btn"]) await bam(lop);
    const muc = {
      luuNien: chuSau("Lưu niên"), honNhan: chuSau("Hôn nhân:"), suNghiep: chuSau("Sự nghiệp:"),
      taiVan: chuSau("Tài vận:"), sucKhoe: chuSau("Sức khỏe:"),
    };
    if (process.env.IN_TRANG) console.log(Object.entries(muc).map(([k, v]) => `═════ ${k}\n${v}`).join("\n"));
    for (const [ten, chu] of Object.entries(muc)) {
      for (const xau of ["undefined", "NaN", "[object Object]", "null", "{{"]) expect(chu, `${ten} có chữ ${xau}`).not.toContain(xau);
      expect(chu, ten).toMatch(/tr\. \d+/);
      expect(chu.length, ten).toBeGreaterThan(400);
    }
    // Câu sách của từng mục có mặt nguyên văn, kèm lý do khớp
    for (const [ten, du] of [["honNhan", MAU.hon_nhan], ["suNghiep", MAU.su_nghiep], ["taiVan", MAU.tai_van], ["sucKhoe", MAU.suc_khoe]]) {
      for (const c of [...du.loi_sach, ...du.loi_sach_rong]) {
        expect(muc[ten], `${ten} thiếu câu ${c.ma}`).toContain(`«${c.cau}»`);
        expect(muc[ten]).toContain(c.vi_sao);
      }
      expect(muc[ten]).toContain(du.paradigm_guard);
    }
    for (const h of MAU.luu_nien.nam_han) expect(muc.luuNien).toContain(`«${h.cau}»`);
    expect(muc.luuNien).toContain(MAU.luu_nien.overall_verdict.nhan);
    expect(muc.luuNien).toContain(MAU.luu_nien.nam_han_ghi_chu);
    expect(muc.sucKhoe).toContain(MAU.suc_khoe.tang_phu_warnings[0].narrative);
    expect(muc.suNghiep).toContain(MAU.su_nghiep.nghe_theo_hanh[0].narrative);
    // Không còn điểm số, nhãn phán, chữ tiếng Anh của bản cũ
    const tatCa = Object.values(muc).join("\n");
    for (const cu of ["điểm cấu hình", "Main star", "Star vợ", "polarity", "Recommend", "Career style", "Đánh giá cấu trúc", "THỬ THÁCH", "Dietary"]) {
      expect(tatCa, cu).not.toContain(cu);
    }
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("lá ở khoảng giữa: trang báo nên đọc hai cách và bày dụng thần của cách đọc thứ hai, kèm số đo 40 ví dụ", () => {
    const dg = MAU.bat_tu_state.ngu_hanh.day_master_assessment;
    const hai = MAU.bat_tu_state.dung_than.cach_doc_thu_hai;
    expect(dg.khoang_giua, "lá mẫu phải nằm ở khoảng giữa thì bài kiểm này mới có nghĩa").toBe(true);
    const bao = host.querySelector('[data-test="vuong-suy-hai-cach"]').textContent.replace(/\s+/g, " ");
    expect(bao).toContain("Lá này nên đọc hai cách.");
    expect(bao).toContain(dg.loi_doc_hai);
    expect(bao).toMatch(/tr\. 397–431/);
    const soDo = host.querySelector('[data-test="doi-chieu-vi-du"]').textContent.replace(/\s+/g, " ");
    expect(soDo).toContain(dg.doi_chieu_vi_du);
    expect(soDo).toContain(dg.doi_chieu_nha_khac);
    expect(soDo).toMatch(/máy trùng \d+ lá/);
    const khoi = host.querySelector('[data-test="dung-than-doc-hai"]').textContent.replace(/\s+/g, " ");
    expect(khoi).toContain(hai.vi_sao);
    expect(khoi).toContain(`Dụng thần: ${hai.dung_than_element}`);
    expect(khoi).toContain(`hỉ thần: ${hai.hy_than_element}`);
    expect(khoi).toContain(`kỵ thần: ${hai.ky_than_element}`);
    expect(khoi).toContain(hai.dung_than_reason);
    expect(khoi).toContain(hai.trung_dung_than ? "cùng ra một hành dụng thần" : "hai hành dụng thần khác nhau");
    expect(host.querySelector('[data-test="vuong-suy-doi-hanh"]')).toBeNull();
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("các mục đời sống xét lại theo cách đọc thứ hai: câu chỉ khớp một cách, nghề theo hành, lời xét năm", async () => {
    const hn = MAU.tai_van.cach_doc_thu_hai;
    expect(hn && hn.bo.length, "lá mẫu phải có câu tài vận chỉ khớp theo cách đọc thứ nhất").toBeGreaterThan(0);
    for (const lop of [".ln-trigger-btn", ".sn-trigger-btn", ".tv-trigger-btn"]) await bam(lop);
    const chu = host.textContent.replace(/\s+/g, " ");
    expect(chu).toContain(hn.narrative);
    expect(chu).toContain("Chỉ khớp theo cách đọc thứ nhất của lá");
    const sn = MAU.su_nghiep.nghe_cach_doc_thu_hai;
    const khoiNghe = host.querySelector('[data-test="su-nghiep-doc-hai"]').textContent.replace(/\s+/g, " ");
    expect(khoiNghe).toContain(`Theo cách đọc thứ hai (${sn.ten})`);
    expect(khoiNghe).toContain(sn.trung_dung_than ? "nghề và phương không đổi" : `dụng thần là hành ${sn.by_dung_than.element}`);
    if (!sn.trung_dung_than) expect(khoiNghe).toContain(sn.by_dung_than.narrative);
    // Mục Công danh (chương 20) đứng trong phần Sự nghiệp, có phép đếm riêng.
    expect(chu).toContain("Câu của chương «Công danh»");
    expect(chu).toContain(MAU.su_nghiep.cong_danh.tom_dem.narrative);
    // Bảng điều hầu đứng ngay dưới dụng thần, nói rõ trùng hay khác hai cách đọc; khác cả hai thì Sự nghiệp tra thêm nghề.
    const dh = MAU.bat_tu_state.dung_than.dieu_hau;
    expect(host.querySelector('[data-test="dieu-hau"]').textContent.replace(/\s+/g, " ")).toContain(dh.loi_o_la);
    expect(chu).toContain(dh.loi_doi_chieu);
    const ndh = MAU.su_nghiep.nghe_theo_dieu_hau;
    expect(!!host.querySelector('[data-test="su-nghiep-dieu-hau"]')).toBe(!!ndh);
    // Dòng «đếm cả hai đầu» (tr. 120) chỉ hiện khi ra số tuổi khác cách đếm trọn giờ.
    expect(host.querySelector('[data-test="khoi-van-hai-dau"]')?.textContent || null)
      .toBe(MAU.bat_tu_state.dai_van.khoi_van_dem_hai_dau.narrative);
    if (ndh) expect(chu).toContain(ndh.narrative);
    const ln = MAU.luu_nien.nam_cach_doc_thu_hai;
    const khoiNam = host.querySelector('[data-test="luu-nien-doc-hai"]').textContent.replace(/\s+/g, " ");
    expect(khoiNam).toContain(ln.narrative);
    expect(chu).not.toMatch(/undefined|\[object Object\]/);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("bài luận: có cách đọc thứ hai của dụng thần và mục Tính cách với lời tác giả dặn", async () => {
    expect(host.querySelector(".lg-h")).not.toBeNull();
    expect(host.querySelector(".lg-trigger-btn")).toBeNull();
    const chu = host.textContent.replace(/\s+/g, " ");
    const tc = MAU.luan_giai.tinh_cach;
    expect(tc.loi_sach.length + tc.loi_sach_rong.length, "lá mẫu phải khớp ít nhất một câu tính cách").toBeGreaterThan(0);
    expect(chu).toContain("Câu của chương «Tính cách» khớp với lá này");
    for (const c of tc.loi_sach) {
      expect(chu).toContain(c.cau);
      expect(chu).toContain(`tr. ${c.trang}`);
    }
    expect(chu).toContain(tc.loi_dan.cau);
    expect(chu).toContain(tc.chua_chep);
    const mt = MAU.luan_giai.muoi_than_tru;
    expect(mt.loi_sach.length + mt.loi_sach_rong.length, "lá mẫu phải khớp ít nhất một câu mười thần theo trụ").toBeGreaterThan(0);
    expect(chu).toContain("Mười thần ở từng trụ của lá này");
    for (const c of mt.loi_sach) expect(chu).toContain(c.cau);
    expect(chu).toContain(mt.cach_xet);
    expect(chu).toContain(mt.chua_chep);
    expect(chu).toContain("Cách đọc thứ hai.");
    expect(chu).not.toMatch(/undefined|\[object Object\]/);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("lá số có nạp âm, thai nguyên, cung mệnh kèm cách lấy và trang sách", () => {
    const chu = host.textContent.replace(/\s+/g, " ");
    const lc = MAU.bat_tu_state.lay_cung;
    expect(chu).toContain("Nạp âm, thai nguyên, cung mệnh");
    expect(chu).toContain(lc.menh_nam.ten);
    expect(chu).toContain(`«${lc.menh_nam.loi_sach}» (tr. ${lc.menh_nam.trang})`);
    for (const n of Object.values(lc.nap_am)) expect(chu).toContain(`${n.can} ${n.chi}: ${n.ten}`);
    for (const k of ["thai_nguyen", "cung_menh"]) {
      expect(chu).toContain(`${lc[k].can} ${lc[k].chi} (${lc[k].ten})`);
      expect(chu).toContain(`«${lc[k].cach_lay}» (tr. ${lc[k].trang})`);
      for (const c of lc[k].loi_sach) {
        expect(chu).toContain(`«${c.cau}» (tr. ${c.trang})`);
        expect(chu).toContain(c.vi_sao);
      }
    }
    expect(chu).toContain(`«${lc.cung_menh.loi_cung.cau}» (tr. ${lc.cung_menh.loi_cung.trang})`);
    expect(chu).toContain(lc.quy_uoc);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("trang không in mã máy ra cho khách; nhãn bốn trụ và dòng khởi vận có nguồn sách", () => {
    const chu = host.textContent.replace(/\s+/g, " ");
    // Chữ kiểu tiet_khi_3day_rule là tên biến của máy, từng hiện ngay cạnh tuổi khởi vận.
    expect(chu.match(/[a-z0-9]+(?:_[a-z0-9]+)+/g) || []).toEqual([]);
    const st = MAU.bat_tu_state;
    expect(chu).toContain(`«${st.nguon_bon_tru.cau}»`);
    expect(chu).toContain(`(tr. ${st.nguon_bon_tru.trang})`);
    expect(chu).toContain(`«${st.nguon_bon_tru.cau_phep_co}» (tr. ${st.nguon_bon_tru.trang_phep_co})`);
    for (const p of Object.values(st.tu_tru.pillars)) expect(p.domain_vi).not.toMatch(/\d/);
    const kv = st.dai_van.khoi_van_chinh_xac;
    expect(chu).toContain(`tính kỹ: ${kv.tuoi} tuổi ${kv.thang} tháng ${kv.ngay} ngày`);
    expect(chu).toContain(`cách tiết ${st.dai_van.reference_tiet_khi_name}`);
  });

  it("dụng thần có lực hay không: kê đủ các điều trên lá, kèm lời sách", () => {
    const suc = MAU.bat_tu_state.dung_than.suc;
    const khoi = host.querySelector('[data-test="suc-dung-than"]').textContent.replace(/\s+/g, " ");
    expect(suc.ke.length).toBeGreaterThan(2);
    for (const k of suc.ke) expect(khoi).toContain(k);
    for (const c of suc.loi_sach) expect(khoi).toContain(`«${c.cau}» (tr. ${c.trang})`);
  });

  it("chỗ sách khác nói khác đứng cạnh kết quả của sách làm chuẩn, có câu và trang của cả hai", () => {
    const chu = host.textContent.replace(/\s+/g, " ");
    const ds = MAU.bat_tu_state.di_biet_sach;
    // Lá mẫu: nữ, năm Canh Ngọ, ngày Kỷ, có Mão và Thìn → dính cả năm chỗ.
    expect(ds.map((d) => d.ma)).toEqual(["thien_at_can_canh", "truong_sinh_can_am", "hinh_hai", "sao_cha", "sao_chong_la_nu"]);
    for (const d of MAU.bat_tu_state.dong_dang_sach) {
      expect(chu).toContain(d.y);
      for (const c of [...d.cac_cau, ...d.noi_khac]) expect(chu).toContain(`${c.sach}: «${c.cau}» (tr. ${c.trang})`);
    }
    for (const d of ds) {
      expect(chu).toContain(d.tieu_de);
      if (d.loi_tac_gia) expect(chu).toContain(`«${d.loi_tac_gia.cau}» (tr. ${d.loi_tac_gia.trang})`);
      for (const k of ["sach_chuan", "sach_khac"]) {
        expect(chu).toContain(`${d[k].sach}: «${d[k].cau}» (tr. ${d[k].trang})`);
        expect(chu).toContain(d[k].ket_qua);
      }
      if (d.ghi_chu) expect(chu).toContain(d.ghi_chu);
    }
  });

  it("mục Lục thân: sao của từng người thân và câu sách bốn chương, kèm trang", async () => {
    await bam(".lt-trigger-btn");
    const chu = chuSau("Lục thân:");
    // Cách xếp bốn cung của phần Nhập môn (cha mẹ ở trụ năm) đứng cạnh cách của phần chính.
    expect(host.querySelector('[data-test="bon-cung-nhap-mon"]').textContent.replace(/\s+/g, " ").trim())
      .toBe(MAU.luc_than.loi_bon_cung_nhap_mon.narrative);
    const lt = MAU.luc_than;
    if (process.env.IN_TRANG) console.log(chu);
    for (const xau of ["undefined", "NaN", "[object Object]", "null", "{{"]) expect(chu, xau).not.toContain(xau);
    expect(chu).toContain(lt.paradigm_guard);
    expect(chu).toContain(`«${lt.loi_bon_cung.cau}» (tr. ${lt.loi_bon_cung.trang})`);
    for (const r of lt.relations) expect(chu).toContain(`«${r.loi_sach}», tr. ${r.trang}`);
    let soCau = 0;
    for (const muc of [lt.cha_me, lt.to_nghiep, lt.anh_em, lt.con_cai]) {
      expect(chu).toContain(muc.tom_dem.narrative);
      for (const c of [...muc.loi_sach, ...muc.loi_sach_rong]) {
        soCau += 1;
        expect(chu, c.ma).toContain(`«${c.cau}»`);
        expect(chu).toContain(c.vi_sao);
      }
    }
    expect(soCau, "lá mẫu phải khớp ít nhất một câu lục thân").toBeGreaterThan(0);
    expect(chu).toContain(`«${lt.loi_mo_to_nghiep.cau}» (tr. ${lt.loi_mo_to_nghiep.trang})`);
    expect(chu).toContain(lt.chua_doi_chieu);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("khối Hà Lạc: phép lập theo sách, câu sách kèm trang, không chữ nội bộ", async () => {
    await bam(".hl-trigger-btn");
    const chu = host.textContent.replace(/\s+/g, " ");
    const hl = MAU.ha_lac_state;
    if (process.env.IN_TRANG) console.log(chu.slice(chu.indexOf("⭐ Hà Lạc"), chu.indexOf("⭐ Hà Lạc") + 3600) + "\n…\n" + chu.slice(chu.indexOf("🪷 Hà Lạc: hai quẻ"), chu.indexOf("🪷 Hà Lạc: hai quẻ") + 2200));
    // Số liệu của máy lên đúng trang
    expect(chu).toContain(`Trị số Dương (cộng các số lẻ) ${hl.number_pools.tien_raw}, rút thành mã số ${hl.number_pools.tien_reduced}`);
    expect(chu).toContain(hl.nguyen);
    expect(chu).toContain(hl.tien_thien_quai.name_vi);
    expect(chu).toContain(hl.hau_thien_quai.name_vi);
    expect(chu).toContain(`Mười hai đại vận, cộng ${hl.lifespan_span.total_years} năm`);
    for (const c of hl.decade_trajectory) expect(chu).toContain(`${c.age_start}-${c.age_end}`);
    // Câu sách chỉ đi với tín hiệu lá có, kèm trang và tỉ lệ
    const hc = hl.hoa_cong_nguyen_khi;
    for (const k of ["hoa_cong", "thien_nguyen_khi", "dia_nguyen_khi"]) {
      expect(chu).toContain(hc[k].narrative);
      if (hc[k].loi_sach) expect(chu).toContain(`«${hc[k].loi_sach}» (tr. ${hc[k].trang})`);
    }
    expect(chu).toContain("Quẻ Hỗ là quẻ nằm sẵn trong lòng quẻ Tiên Thiên và Hậu Thiên");
    expect(chu).toContain(MAU.ha_lac_luan.bo_huong_stage.replace(/\*\*/g, ""));
    const vn = MAU.ha_lac_luan.trajectory_luan.van_nam;
    expect(vn.cac_nam.length === 6 || vn.cac_nam.length === 9).toBe(true);
    expect(chu).toContain(`«${vn.loi_van_nam.cau}» (tr. ${vn.loi_van_nam.trang})`);
    for (const n of vn.cac_nam) expect(chu).toContain(`${n.tuoi}${n.nam}${n.que}hào ${n.hao_chu}`);
    for (const t of vn.van_thang) expect(chu).toContain(`tháng ${t.thang[0]} và ${t.thang[1]}: ${t.que}`);
    expect(chu).toContain(vn.ghi_chu);
    expect(host.querySelectorAll(".vn-nam-nay").length).toBe(1);
    // Ba mục đã gỡ và chữ nội bộ không còn
    for (const cu of ["Mệnh Hợp Cách", "tiêu chuẩn", "THỜI Quẻ", "Luận giải sâu", "Iron Rule", "paradigm", "em học", "vòng 1-9",
                      "Học Năng 1974", "Kabala", "moat", "yang", "yin", "undefined", "NaN", "[object Object]", "{{", "rationale:",
                      "bat_tu_ha_lac_v1", "Ghi chú thuật toán", "dự phòng"]) {
      expect(chu, cu).not.toContain(cu);
    }
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hộp thoại Không rõ giờ sinh gửi đúng ngày YYYY-MM-DD (không bịa T12:00) và hiện Lõi bất biến + entropy", async () => {
    await bam('[data-test="btn-khong-ro-gio"]');
    await bam('[data-test="btn-quet-12-canh"]');
    const req = goi.find((g) => g.url.endsWith("/api/bat-tu/khong-gio-sinh"));
    expect(req).toBeTruthy();
    const payload = JSON.parse(req.body);
    expect(payload.birth_date).toBe("1990-03-15");
    expect(payload.timezone).toBe("Asia/Ho_Chi_Minh");
    const box = host.querySelector('[data-test="nh-result"]');
    expect(box).not.toBeNull();
    expect(box.textContent).toContain("Ất Dậu");
    expect(box.textContent).toContain("1.42 bit");
    expect(box.textContent).toContain("12:00 Ngọ");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("bỏ tick Không rõ giờ sinh trước khi chọn giờ không xóa mất ngày đã nhập", async () => {
    await bam('[data-test="btn-khong-ro-gio"]');
    const cb = host.querySelector(".bt-no-hour-modal .ons-no-hour input[type='checkbox']");
    expect(cb).not.toBeNull();
    cb.checked = false;
    cb.dispatchEvent(new Event("change"));
    await cho();
    expect(host.querySelector(".bt-no-hour-modal .nh-note-sm")?.textContent).toContain("vẫn quét trọn 12 canh giờ");
    await bam('[data-test="btn-quet-12-canh"]');
    const req = goi.filter((g) => g.url.endsWith("/api/bat-tu/khong-gio-sinh")).at(-1);
    expect(req).toBeTruthy();
    expect(JSON.parse(req.body).birth_date).toBe("1990-03-15");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện liên kết tải nhanh 2 ấn phẩm PDF phạm vi công cộng Bát Tự và Trạch Nhật Tết 2027", () => {
    const links = [...host.querySelectorAll(".bt-pdf-quicklinks a")].map((a) => ({
      href: a.getAttribute("href"),
      target: a.getAttribute("target"),
      rel: a.getAttribute("rel"),
    }));
    expect(links).toEqual([
      {
        href: "/api/library/restored-books/bat-tu-thuc-chung-tong-hop/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
      {
        href: "/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf",
        target: "_blank",
        rel: "noopener noreferrer",
      },
    ]);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("chỉ hiện đối chiếu song song giờ Dạ Tý khi API trả da_ty_dual_convention", async () => {
    expect(host.querySelector('[data-test="da-ty-dual-convention"]')).toBeNull();
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/cast")) {
        const body = {
          bat_tu_state: {
            ...MAU.bat_tu_state,
            da_ty_dual_convention: {
              early_zi: { day_pillar: "Bính Tuất", day_master: "Bính", dung_than_element: "Thủy", strength_label: "Vượng" },
              late_zi: { day_pillar: "Ất Dậu", day_master: "Ất", dung_than_element: "Hỏa", strength_label: "Nhược" },
              dung_than_changed: true,
              note_vi: "Giờ sinh 23:00–23:59 (giờ Dạ Tý): nên đọc song song cả hai cách.",
            },
          },
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                 json: async () => body, text: async () => JSON.stringify(body) };
      }
      const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
               json: async () => payload, text: async () => JSON.stringify(payload) };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const host2 = document.createElement("div");
    document.body.appendChild(host2);
    const app2 = createApp(BatTuPanel);
    app2.config.warnHandler = (msg) => canhBao.push(msg);
    app2.config.errorHandler = (err) => canhBao.push(String(err));
    app2.mount(host2);
    await cho();
    const box = host2.querySelector('[data-test="da-ty-dual-convention"]');
    expect(box).not.toBeNull();
    expect(box.textContent).toContain("23:00–23:59");
    expect(box.textContent).toContain("Bính Tuất");
    expect(box.textContent).toContain("Ất Dậu");
    expect(box.textContent).toContain("Thủy");
    expect(box.textContent).toContain("Hỏa");
    app2.unmount();
    host2.remove();
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("chỉ hiện cảnh báo giao thời Lập Xuân – Tết khi tháng 12 âm đã qua tiết Lập xuân", async () => {
    expect(host.querySelector('[data-test="lap-xuan-truoc-tet-note"]')).toBeNull();
    const mountWith = async (birthIso, lunar, termName, yearGz) => {
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/api/bat-tu/cast")) {
          const body = {
            bat_tu_state: {
              ...MAU.bat_tu_state,
              birth_datetime_local: birthIso,
              tu_tru: {
                ...MAU.bat_tu_state.tu_tru,
                lunar: { ...MAU.bat_tu_state.tu_tru.lunar, ...lunar },
                solar_term: { ...(MAU.bat_tu_state.tu_tru.solar_term || {}), name_vi: termName },
                ganzhi_raw: { ...MAU.bat_tu_state.tu_tru.ganzhi_raw, year: yearGz },
              },
            },
          };
          return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                   json: async () => body, text: async () => JSON.stringify(body) };
        }
        const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
        const payload = duong ? DUONG[duong]() : {};
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                 json: async () => payload, text: async () => JSON.stringify(payload) };
      }));
      const { default: BatTuPanel } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanel);
      a.config.warnHandler = (msg) => canhBao.push(msg);
      a.config.errorHandler = (err) => canhBao.push(String(err));
      a.mount(h);
      await cho();
      const node = h.querySelector('[data-test="lap-xuan-truoc-tet-note"]');
      const txt = node?.textContent || null;
      const doiGioTxt = h.querySelector('[data-test="battu-doi-gio-note"]')?.textContent || null;
      const solarTxt = h.querySelector('[data-test="battu-solar-note"]')?.textContent || null;
      a.unmount();
      h.remove();
      return { txt, doiGioTxt, solarTxt };
    };
    const hit = await mountWith("2027-02-04T09:00:00", { year: 2026, month: 12, day: 28 }, "Lập xuân", "Đinh Mùi");
    expect(hit.txt).toContain("Lập Xuân – Tết Nguyên Đán");
    expect(hit.txt).toContain("28/12 âm lịch năm 2026");
    expect(hit.txt).toContain("Đinh Mùi");
    expect(hit.doiGioTxt).toBeNull();
    expect(hit.solarTxt).toContain("−23 đến +34 phút");
    expect(hit.solarTxt).toContain("19,61%");
    const hit1965 = await mountWith("1965-06-15T10:00:00", { year: 1965, month: 5, day: 16 }, "Mang chủng", "Ất Tỵ");
    expect(hit1965.doiGioTxt).toContain("1943–1975");
    expect(hit1965.doiGioTxt).toContain("79,90%");
    expect(hit1965.doiGioTxt).toContain("30,82%");
    expect((await mountWith("2027-02-04T08:00:00", { year: 2026, month: 12, day: 28 }, "Đại hàn", "Bính Ngọ")).txt).toBeNull();
    expect((await mountWith("2027-02-06T00:10:00", { year: 2027, month: 1, day: 1 }, "Lập xuân", "Đinh Mùi")).txt).toBeNull();
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện lưu ý động Hỏa–Thổ / Âm can cho Vòng Trường Sinh và thực chứng tuổi khởi vận", async () => {
    const mountWithStem = async (stem) => {
      vi.resetModules();
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/api/bat-tu/cast")) {
          const body = {
            bat_tu_state: {
              ...MAU.bat_tu_state,
              truong_sinh: {
                ...MAU.bat_tu_state.truong_sinh,
                day_master_stem: stem,
                truong_sinh_start_branch: stem === "Kỷ" ? "Dậu" : (stem === "Ất" ? "Ngọ" : "Hợi"),
              },
            },
          };
          return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                   json: async () => body, text: async () => JSON.stringify(body) };
        }
        const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
        const payload = duong ? DUONG[duong]() : {};
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                 json: async () => payload, text: async () => JSON.stringify(payload) };
      }));
      const { default: BatTuPanel } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanel);
      a.config.warnHandler = (msg) => canhBao.push(msg);
      a.config.errorHandler = (err) => canhBao.push(String(err));
      a.mount(h);
      await cho();
      const out = {
        tho: h.querySelector('[data-test="truong-sinh-tho-note"]')?.textContent || null,
        am: h.querySelector('[data-test="truong-sinh-am-note"]')?.textContent || null,
        mc: h.querySelector('[data-test="khoi-van-mcnemar-note"]')?.textContent || null,
      };
      a.unmount();
      h.remove();
      return out;
    };
    const ky = await mountWithStem("Kỷ");
    expect(ky.tho).toContain("Hỏa–Thổ đồng cung");
    expect(ky.tho).toContain("12/12");
    expect(ky.am).toBeNull();
    expect(ky.mc).toContain("37/55");
    expect(ky.mc).toContain("48/55");
    expect(ky.mc).toContain("0,019");
    expect(ky.mc).toContain("31,28%");
    const at = await mountWithStem("Ất");
    expect(at.tho).toBeNull();
    expect(at.am).toContain("0,00%–1,20%");
    expect(at.am).toContain("46,65%");
    const giap = await mountWithStem("Giáp");
    expect(giap.tho).toBeNull();
    expect(giap.am).toBeNull();
    expect(giap.mc).toContain("11 tuổi");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện tỷ lệ nền Khuyết Ngũ Hành (518.400 lá) dưới bảng Ngũ hành theo số độ", () => {
    const note = host.querySelector('[data-test="ngu-hanh-base-rate-note"]')?.textContent || "";
    expect(note).toContain("518.400");
    expect(note).toContain("69,43%");
    expect(note).toContain("30,57%");
    expect(note).toContain("20,37%");
    expect(note).toContain("19,75%");
    expect(note).toContain("19,14%");
    expect(note).toContain("7,72%");
    expect(note).toContain("18,71%");
    expect(note).toContain("81,29%");
    expect(note).toContain("73,05%");
    expect(note).toContain("đã đủ cả 5 hành");
    expect(note).toContain("0,44%");
    expect(note).toContain("42,13%");
    const xhNote = host.querySelector('[data-test="xung-hop-base-rate-note"]')?.textContent || "";
    expect(xhNote).toContain("40,34%");
    expect(xhNote).toContain("22,97%");
    expect(xhNote).toContain("64,35%");
    expect(xhNote).toContain("46,29%");
    expect(xhNote).toContain("12,50%");
    expect(xhNote).toContain("4,86%");
    expect(xhNote).toContain("29,14 điểm %");
    expect(xhNote).toContain("386 lời bình");
    expect(xhNote).toContain("353 dòng");
    expect(xhNote).toContain("283 dòng");
    expect(xhNote).toContain("269 dòng");
    const ttNote = host.querySelector('[data-test="thai-tue-2027-base-rate-note"]')?.textContent || "";
    expect(ttNote).toContain("Đinh Mùi 2027");
    expect(ttNote).toContain("33,33%");
    expect(ttNote).toContain("80,25%");
    expect(ttNote).toContain("51,77%");
    expect(ttNote).toContain("12,63%");
    expect(ttNote).toContain("6,29%");
    expect(ttNote).toContain("353");
    expect(ttNote).toContain("269");
    expect(ttNote).not.toContain("386 lời bình");
    expect(ttNote).not.toContain("dân số");
    expect(ttNote).toContain("chưa thấy lệch có ý nghĩa thống kê");
    const tcNote = host.querySelector('[data-test="thong-can-than-sat-base-rate-note"]')?.textContent || "";
    expect(tcNote).toContain("31,64%");
    expect(tcNote).toContain("68,36%");
    expect(tcNote).toContain("35,81%");
    expect(tcNote).toContain("22,97%");
    expect(tcNote).toContain("20,00%");
    expect(tcNote).toContain("40,00%");
    expect(tcNote).toContain("36/36");
    expect(tcNote).toContain("0/36");
    expect(tcNote).toContain("văn hóa");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện lưu ý đối chiếu Điều hầu trung thực (tách TVH/CTBG, đủ mức nền & câu rào văn bản cổ)", async () => {
    const baseNote = host.querySelector('[data-test="dieu-hau-base-rate-note"]')?.textContent || "";
    expect(baseNote).toContain("518.400");
    expect(baseNote).toContain("120 ô bảng điều hầu cổ truyền");
    expect(baseNote).toContain("55,45%");
    expect(baseNote).toContain("98,02%");
    expect(baseNote).toContain("436.320");
    expect(baseNote).toContain("+0,62 điểm %");
    expect(baseNote).toContain("+0,67 điểm %");
    expect(baseNote).toContain("chưa phải bằng chứng nhân quả đời thực");
    expect(baseNote).toContain("15/40 (37,50%)");
    expect(baseNote).toContain("5/29");
    expect(baseNote).toContain("17,24%");
    expect(baseNote).not.toContain("tỷ số chênh 0,97");
    expect(baseNote).not.toContain("p = 0,91");
    expect(baseNote).not.toContain("Lưu ý lá cực vượng");
    expect(baseNote).not.toContain("Lưu ý mùa Hạ");
    expect(baseNote).not.toContain("Lưu ý mùa Đông");

    const mountWith = async (pheMinh, thang) => {
      const cloned = structuredClone(MAU.bat_tu_state);
      cloned.ngu_hanh.day_master_assessment.ty_le_phe_minh = pheMinh;
      cloned.dung_than.dieu_hau.thang = thang;
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
        const payload = String(url).endsWith("/api/bat-tu/cast")
          ? { bat_tu_state: cloned }
          : (duong ? DUONG[duong]() : {});
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                 json: async () => payload, text: async () => JSON.stringify(payload) };
      }));
      const { default: BatTuPanel } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanel);
      a.config.warnHandler = (msg) => canhBao.push(msg);
      a.config.errorHandler = (err) => canhBao.push(String(err));
      a.mount(h);
      await cho();
      const txt = h.querySelector('[data-test="dieu-hau-base-rate-note"]')?.textContent || "";
      a.unmount();
      h.remove();
      return txt;
    };

    const extremeSummer = await mountWith(80.0, 4);
    expect(extremeSummer).toContain("Lưu ý lá cực vượng");
    expect(extremeSummer).toContain("80,0%");
    expect(extremeSummer).toContain("60,00%");
    expect(extremeSummer).toContain("69,41%");
    expect(extremeSummer).toContain("Lưu ý mùa Hạ");
    expect(extremeSummer).toContain("+14,12 điểm %");
    expect(extremeSummer).toContain("8,33% ngẫu nhiên");

    const winter = await mountWith(50.3, 10);
    expect(winter).not.toContain("Lưu ý lá cực vượng");
    expect(winter).toContain("Lưu ý mùa Đông");
    expect(winter).toContain("+6,42 điểm %");
    expect(winter).toContain("8,33% ngẫu nhiên");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện lưu ý thực chứng Cách đặc biệt (4,83%) và chỗ sách để ngỏ (46,97%) đúng điều kiện", async () => {
    const mountWith = async (patch) => {
      const cloned = structuredClone(MAU.bat_tu_state);
      Object.assign(cloned, patch(cloned));
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
        const payload = String(url).endsWith("/api/bat-tu/cast")
          ? { bat_tu_state: cloned }
          : (duong ? DUONG[duong]() : {});
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }),
                 json: async () => payload, text: async () => JSON.stringify(payload) };
      }));
      const { default: BatTuPanel } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanel);
      a.config.warnHandler = (msg) => canhBao.push(msg);
      a.config.errorHandler = (err) => canhBao.push(String(err));
      a.mount(h);
      await cho();
      const res = {
        sp: h.querySelector('[data-test="special-pattern-base-rate-note"]')?.textContent || "",
        oc: h.querySelector('[data-test="cach-cuc-open-choice-note"]')?.textContent || "",
      };
      a.unmount();
      h.remove();
      return res;
    };

    const clean = await mountWith((c) => ({
      extreme_pattern: null,
      cach_cuc: { ...c.cach_cuc, thau: true, cung_lo: [] },
    }));
    expect(clean.sp).toBe("");
    expect(clean.oc).toBe("");

    const special = await mountWith((c) => ({
      extreme_pattern: {
        name: "Cách tòng tài",
        essence: "Thử nghiệm cách đặc biệt.",
        ten_khac: [],
        nguon: "Thiệu Vĩ Hoa, tr. 373",
        dieu_kien: [],
        notes: "",
      },
      cach_cuc: { ...c.cach_cuc, thau: false, cung_lo: [] },
    }));
    expect(special.sp).toContain("7,87%");
    expect(special.sp).toContain("1,73%");
    expect(special.sp).toContain("2.296 / 47.490");
    expect(special.sp).toContain("4,83%");
    expect(special.oc).toContain("46,97%");
    expect(special.oc).toContain("40,83%");
    expect(special.oc).toContain("6,14%");

    const cungLo = await mountWith((c) => ({
      extreme_pattern: null,
      cach_cuc: { ...c.cach_cuc, thau: true, cung_lo: [{ can: "Ất", cach: "Thiên Tài" }] },
    }));
    expect(cungLo.sp).toBe("");
    expect(cungLo.oc).toContain("46,97%");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("sao chép Tứ Trụ không kèm ngày/giờ sinh cá nhân, tên hay mã hồ sơ và có aria-live", async () => {
    const origClip = navigator.clipboard;
    const copied = [];
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });

      const btn = host.querySelector('[data-test="btn-copy-tu-tru"]');
      expect(btn).not.toBeNull();
      btn.click();
      await cho();

      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Năm: Canh Ngọ · Tháng: Kỷ Mão · Ngày: Kỷ Mão · Giờ: Mậu Thìn");
      expect(copied[0]).toContain("Nhật Chủ: Kỷ (thổ âm)");
      expect(copied[0]).toContain("Thất Sát cách");
      if (MAU.ha_lac_state?.tien_thien_quai?.name_vi) {
        expect(copied[0]).toContain(`Tiên Thiên ${MAU.ha_lac_state.tien_thien_quai.name_vi}`);
      }
      expect(copied[0]).toContain("kinhdich.online");
      expect(copied[0]).not.toMatch(/1990-03-15|1990|08:20|Lá mẫu|person_key|Asia\/Ho_Chi_Minh|\bself\b/i);

      const status = host.querySelector('[data-test="copy-tu-tru-status"]');
      expect(status?.getAttribute("role")).toBe("status");
      expect(status?.getAttribute("aria-live")).toBe("polite");
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    }
  });

  it("không lộ tên sách/tác giả hiện đại và không in '(tr. )' rỗng khi API đã bỏ các khóa trang*", async () => {
    const cleanServerText = (s) => s
      .replace(/Thiệu\s+Vĩ\s+Hoa|Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|NXB\s+Văn\s+h[óaà]|Trần\s+Viên|Tám\s+chữ\s+Hà\s+Lạc|Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ|Học\s+Năng/gi, "hệ quy chiếu cổ truyền")
      .replace(/\(?\btr\.?\s*\d{1,4}(?:\s*[-–]\s*\d{1,4})?\)?/gi, "");
    const stripTrang = (v) => {
      if (typeof v === "string") return cleanServerText(v);
      if (Array.isArray(v)) return v.map(stripTrang);
      if (v && typeof v === "object") {
        const out = {};
        for (const [k, val] of Object.entries(v)) {
          if (k === "trang" || k.startsWith("trang_")) continue;
          out[k] = stripTrang(val);
        }
        return out;
      }
      return v;
    };
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const payload = duong ? stripTrang(DUONG[duong]()) : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      for (const label of ["Bài luận tổng hợp", "Lưu niên:", "Hôn nhân:", "Sự nghiệp:", "Tài vận:", "Sức khỏe:", "Lục thân:", "Hà Lạc:"]) {
        const btn = [...h.querySelectorAll("button")].find((b) => b.textContent.includes(label));
        btn?.click();
      }
      await cho();
      await cho();
      const text = h.textContent;
      expect(text).not.toMatch(/Thiệu\s+Vĩ\s+Hoa|Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|NXB\s+Văn\s+h|Trần\s+Viên|Tám\s+chữ\s+Hà\s+Lạc|Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ/i);
      expect(text).not.toMatch(/\(tr\.\s*\)|·\s*tr\.\s*(?:$|\s|,|\.|<)|Tr\.\s*,/i);
      expect(text).not.toMatch(/\btr\.\s+·|\btr\.\s*$/i);
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện thẻ Tầng 1 đời thường (ADR-0052) với phổ 5 trục tổng đúng 100%, nhãn dễ hiểu đứng trước và ngăn kéo Tầng 3", () => {
    const card = host.querySelector('[data-test="battu-plain-vi-card"]');
    expect(card).not.toBeNull();
    expect(card.textContent).toContain("Đọc nhanh · lời đời thường");
    expect(card.textContent).toContain("Nền khí chất chính: Kỷ");
    expect(card.textContent).toContain("Hành giúp cân bằng");
    expect(card.textContent).toContain("Hành hỗ trợ thêm");
    expect(card.textContent).toContain("Hành dễ quá tải");

    const pcts = [...host.querySelectorAll('[data-test="battu-plain-spectrum"] .bt-axis-pct')]
      .map((el) => Number.parseInt(el.textContent.replace("%", ""), 10));
    expect(pcts).toHaveLength(5);
    expect(pcts.reduce((s, n) => s + n, 0)).toBe(100);

    // Nhãn đời thường đứng trước thuật ngữ Hán–Việt trên thẻ trụ
    const firstPillarPlain = host.querySelector(".pillar-thapthan .tt-plain");
    expect(firstPillarPlain?.textContent?.trim()).toBeTruthy();

    // Ngăn kéo Tầng 3 mặc định đóng, chứa danh mục Hán–Việt thực tế trên lá
    const drawer = host.querySelector('[data-test="battu-classical-drawer"]');
    expect(drawer).not.toBeNull();
    expect(drawer.hasAttribute("open")).toBe(false);
    expect(drawer.textContent).toContain("Tầng 3 · Đối chiếu thuật ngữ Hán–Việt");
    expect(drawer.querySelectorAll(".bt-glossary-btn").length).toBeGreaterThan(0);

    // Thẻ Cách cục có cặp hình tượng kép (Thiên nhiên + Đời sống 2027)
    const dualCard = host.querySelector('[data-test="battu-cachcuc-dual"]');
    expect(dualCard).not.toBeNull();
    expect(dualCard.textContent).toContain("Thiên nhiên:");
    expect(dualCard.textContent).toContain("Đời sống 2027:");

    // Tiêu đề Dụng thần đảo sang đời thường
    expect(host.textContent).toContain("Hành giúp cân bằng");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("hiện khối hình tượng theo mùa, đối chiếu đời sống 2027 và Giờ Mặt Trời thật khi /api/bat-tu/holistic có dữ liệu", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            gio_mat_troi_that: { summary_vi: "Giờ Mặt Trời thật giữ nguyên khung giờ Thìn." },
            combo_checks: {
              summary_vi: "Tổ hợp có cặp trụ liền kề kéo ngược nhau — nên giữ nhịp nghỉ rõ.",
              luc_hop: [{ label: "Mão–Tuất", element_vi: "Hỏa" }],
              ngu_hop_can: [{ label: "Giáp–Kỷ", element_vi: "Thổ" }],
              tu_hinh: [{ branch: "Dậu", count: 2 }],
              tam_hinh: [{ label: "Dần–Tỵ–Thân", kind: "tam_hinh" }],
              luc_hai: [{ label: "Dần–Tỵ", adjacent: true }],
              luc_pha: [{ label: "Tý–Dậu", adjacent: false }],
              thien_can_xung: [{ label: "Giáp–Canh", adjacent: true }],
            },
            hinh_tuong_mua: {
              title_vi: "Sông lớn ra biển vào giữa hè nắng gắt cần mạch ngầm nửa đêm tiếp sức để dòng không cạn",
              scene_vi: "Giữa hè nắng đỉnh, cần khoảng nghỉ sâu để nạp lại nội lực.",
              tuong_doi_song_hien_dai: "Trạm thủy điện cao áp nắng đứng",
              co_che_can_bang_vi: "Bơm hồi lưu nghỉ sâu giúp hồ chứa không tụt mực.",
            },
            truong_sinh_plain: {
              year: { phase_classical: "Lâm Quan", plain_label: "Đủ lực gánh việc", tuong_thien_nhien: "Cây trưởng thành", tuong_doi_song_hien_dai: "Dây chuyền chuẩn", meaning_vi: "Chủ động thực thi." },
              month: { phase_classical: "Bệnh", plain_label: "Cần bảo dưỡng nhịp", tuong_thien_nhien: "Đoạn sông chậm", tuong_doi_song_hien_dai: "Đèn báo bảo trì", meaning_vi: "Tên cổ chỉ năng lượng chùng; không phải chẩn đoán y khoa." },
              day: { phase_classical: "Bệnh", plain_label: "Cần bảo dưỡng nhịp", tuong_thien_nhien: "Đoạn sông chậm", tuong_doi_song_hien_dai: "Đèn báo bảo trì", meaning_vi: "Tên cổ chỉ năng lượng chùng; không phải chẩn đoán y khoa." },
              hour: { phase_classical: "Suy", plain_label: "Hạ nhịp sau đỉnh", tuong_thien_nhien: "Nắng xế dịu", tuong_doi_song_hien_dai: "Giảm tải sau chiến dịch", meaning_vi: "Nhịp chậm lại để giữ bền." },
            },
            than_sat_plain: {
              thien_at: {
                ma: "thien_at",
                ten_classical: "Thiên Ất Quý Nhân",
                plain_label: "Điểm tựa trợ lực",
                tuong_thien_nhien: "Bãi cỏ phẳng giúp dòng lũ tản êm",
                tuong_doi_song_hien_dai: "Người hướng dẫn xuất hiện đúng lúc cần gỡ rối",
                dieu_tiet: "Chủ động nhờ góp ý sớm thay vì ôm việc một mình.",
              },
            },
            nap_am_plain: {
              canonical_name: "Lộ Bàng Thổ",
              plain_label: "Nền dẫn kết nối đời thường",
              tuong_thien_nhien: "Dải đất phẳng men theo con đường liên thôn",
              tuong_doi_song_hien_dai: "Hạ tầng dịch vụ thiết yếu phục vụ đi lại hằng ngày",
              dieu_tiet: "Chăm bảo trì định kỳ để bề mặt không chai cứng.",
              epistemic_note: "Hệ Trích Thiên Tủy không dùng nạp âm để đoán vận.",
            },
            tiet_khi_plain: {
              name_vi: "Kinh trập",
              tuong_thien_nhien: "Tiếng sấm đầu mùa đánh thức mầm sống dậy khắp đồng xanh",
              tuong_doi_song_hien_dai: "Tín hiệu bắt đầu hành động thật trên bản kế hoạch đã phác",
              nhip_sinh_hoat: "Vận động vươn vai buổi sáng đều đặn.",
            },
            chi_gio_plain: {
              branch: "Thìn",
              clock_range: "07:00–08:59",
              tuong_thien_nhien: "Nắng sớm lên rõ xua tan lớp sương mỏng mặt đất",
              tuong_doi_song_hien_dai: "Phiên làm việc đầu ngày sáng suốt, dễ nạp việc nền",
              nhip_dieu_tiet: "Ăn sáng đủ chất và chốt ngay một mục tiêu trọng tâm.",
            },
            day_master_plain: {
              canonical_name: "Nhâm",
              plain_label: "Dòng chảy rộng mở",
              tuong_thien_nhien: "Sông lớn chảy xa nối nhiều nhánh nước",
              tuong_doi_song_hien_dai: "Hệ thống kết nối linh hoạt đa luồng",
              dieu_tiet: "Đặt bờ đê ưu tiên để năng lượng không tỏa loãng.",
            },
            day_element_plain: {
              element: "thủy",
              label_vi: "Thủy",
              plain_role: "kết nối & thích ứng",
              when_excess: "Dễ lan man nhiều hướng.",
              when_low: "Khó xoay chuyển khi đổi nhịp.",
            },
            pillars_thap_than_plain: {
              year: {
                canonical_name: "Thương Quan",
                tuong_thien_nhien: "Dòng thác rẽ lối mới",
                tuong_doi_song_hien_dai: "Phòng thử nghiệm ý tưởng",
              },
            },
            dung_than_plain: {
              dung: {
                element: "mộc",
                label_vi: "Mộc",
                role: {
                  plain_label: "Hành giữ nhịp cân bằng chính",
                  tuong_thien_nhien: "Cánh gió mát giữa trưa oi",
                  tuong_doi_song_hien_dai: "Nút chỉnh nhiệt trung tâm",
                  dieu_tiet: "Ưu tiên thói quen nuôi dưỡng phần còn thiếu.",
                },
              },
              ky: {
                element: "kim",
                label_vi: "Kim",
                role: {
                  plain_label: "Hành đang dư nên tiết chế",
                  tuong_thien_nhien: "Nước mưa tràn thêm vào đập đầy",
                  tuong_doi_song_hien_dai: "Thói quen làm quá tải một khâu đang kẹt",
                  dieu_tiet: "Tín hiệu cân lại, không phải xui xẻo cố định.",
                },
              },
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const box = h.querySelector('[data-test="battu-holistic-imagery"]');
      expect(box).not.toBeNull();
      expect(box.textContent).toContain("mạch ngầm nửa đêm");
      expect(box.textContent).toContain("Trạm thủy điện cao áp nắng đứng");
      expect(box.textContent).toContain("Giờ Mặt Trời thật giữ nguyên khung giờ Thìn.");
      expect(box.textContent).toContain("Tổ hợp 4 trụ:");
      const dmBox = h.querySelector('[data-test="battu-daymaster-plain"]');
      expect(dmBox).not.toBeNull();
      expect(dmBox.textContent).toContain("Nhật Chủ (Nhâm · Dòng chảy rộng mở)");
      expect(dmBox.textContent).toContain("Hệ thống kết nối linh hoạt đa luồng");
      expect(dmBox.textContent).toContain("Hành Thủy (kết nối & thích ứng)");

      // Chip hòa giải & tự lặp chi (holistic_verifier v3, Đợt 305)
      const chips = [...h.querySelectorAll('[data-test="battu-combo-chips"] .bt-combo-chip')].map((el) => el.textContent.trim());
      expect(chips).toEqual([
        "Chi hòa giải: Mão–Tuất (Hỏa)",
        "Can kết nối: Giáp–Kỷ (Thổ)",
        "Tự lặp chi: Dậu (×2)",
        "Kéo căng bộ: Dần–Tỵ–Thân",
        "Vênh nhịp nhẹ: Dần–Tỵ",
        "Đứt nhịp nhỏ: Tý–Dậu",
        "Can ngược hướng: Giáp–Canh",
      ]);
      const ttPlain = [...h.querySelectorAll('[data-test="battu-pillar-tt-plain"]')].map((el) => el.textContent.trim());
      expect(ttPlain).toEqual(["Dòng thác rẽ lối mới · Phòng thử nghiệm ý tưởng"]);
      const dtList = h.querySelector('[data-test="battu-dungthan-plain"]');
      expect(dtList).not.toBeNull();
      expect(dtList.textContent).toContain("Hành giữ nhịp cân bằng chính (Mộc)");
      expect(dtList.textContent).toContain("không phải xui xẻo cố định");

      // Nhãn đời thường Vòng Trường Sinh + chú thích trấn an không trùng lặp cho "Bệnh"
      const tsLabels = [...h.querySelectorAll('[data-test="battu-truongsinh-plain"]')].map((el) => el.textContent.trim());
      expect(tsLabels).toEqual(["Đủ lực gánh việc", "Cần bảo dưỡng nhịp", "Cần bảo dưỡng nhịp", "Hạ nhịp sau đỉnh"]);
      const calmNote = h.querySelector('[data-test="battu-truongsinh-calm-note"]');
      expect(calmNote).not.toBeNull();
      expect(calmNote.textContent.match(/Bệnh/g)).toHaveLength(1);
      expect(calmNote.textContent).toContain("không phải chẩn đoán y khoa");

      // Cặp hình tượng kép Thần Sát (thien_at)
      const tsStar = h.querySelector('[data-test="battu-thansat-plain"]');
      expect(tsStar).not.toBeNull();
      expect(tsStar.textContent).toContain("Điểm tựa trợ lực");
      expect(tsStar.textContent).toContain("Người hướng dẫn xuất hiện đúng lúc cần gỡ rối");

      // Tiết khí sinh, Nhịp giờ sinh 24h & Nạp Âm (Đợt 301)
      const tk = h.querySelector('[data-test="battu-tietkhi-plain"]');
      expect(tk).not.toBeNull();
      expect(tk.textContent).toContain("Kinh trập");
      expect(tk.textContent).toContain("không thay thế y khoa");
      const cg = h.querySelector('[data-test="battu-chigio-plain"]');
      expect(cg).not.toBeNull();
      expect(cg.textContent).toContain("07:00–08:59");
      expect(cg.textContent).toContain("không thay thế y khoa");
      const na = h.querySelector('[data-test="battu-napam-plain"]');
      expect(na).not.toBeNull();
      expect(na.textContent).toContain("Lộ Bàng Thổ");
      expect(na.textContent).toContain("Trích Thiên Tủy");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("ẩn êm khối hình tượng khi /api/bat-tu/holistic lỗi 500 và dọn sạch khi bấm reset", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).endsWith("/api/bat-tu/holistic")) {
        return {
          ok: false,
          status: 500,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ detail: "boom" }),
          text: async () => JSON.stringify({ detail: "boom" }),
        };
      }
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      expect(h.querySelector('[data-test="battu-plain-vi-card"]')).not.toBeNull();
      expect(h.querySelector('[data-test="battu-holistic-imagery"]')).toBeNull();
      // Kiểm tra race reset(): bấm Luận lại xóa sạch thẻ
      const resetBtn = [...h.querySelectorAll("button")].find((b) => b.textContent.includes("Luận lại"));
      resetBtn?.click();
      await cho();
      expect(h.querySelector('[data-test="battu-plain-vi-card"]')).toBeNull();
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("không để % thập phân ở Tầng 1 và gập lý luận cổ thư/điều hầu vào ngăn kéo Tầng 3 đóng sẵn", () => {
    const plainCard = host.querySelector('[data-test="battu-plain-vi-card"]');
    expect(plainCard).not.toBeNull();
    expect(plainCard.textContent).not.toMatch(/\d+[.,]\d+%/);

    const trio = host.querySelector(".dt-trio");
    expect(trio).not.toBeNull();
    expect(trio.querySelector(".dt-hanviet")).toBeNull();
    expect(trio.textContent).not.toMatch(/Dụng thần|Hỉ thần|Kỵ thần/);

    const tier3 = host.querySelector('[data-test="battu-dung-than-tier3"]');
    expect(tier3).not.toBeNull();
    expect(tier3.tagName).toBe("DETAILS");
    expect(tier3.hasAttribute("open")).toBe(false);
    expect(tier3.querySelector('[data-test="dieu-hau-base-rate-note"]')).not.toBeNull();
    expect(tier3.querySelector('[data-test="suc-dung-than"]')).not.toBeNull();
    expect(tier3.querySelector('[data-test="dung-than-doc-hai"]')).not.toBeNull();
  });

  it("gửi đúng birth_province/birth_longitude từ hồ sơ vào castBatTu + batTuHolistic và chép kèm hình tượng không PII", async () => {
    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const origClip = navigator.clipboard;
    const copied = [];
    const sentBodies = [];
    activePerson.value = {
      ...origPerson,
      birth_place: "Điện Biên",
      birth_longitude: Number.NaN,
    };
    const prevFetch = globalThis.fetch;
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/cast") || u.endsWith("/api/bat-tu/holistic")) {
        sentBodies.push({ u, body: JSON.parse(opt.body || "{}") });
      }
      if (u.endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            gio_mat_troi_that: { summary_vi: "Giờ Mặt Trời thật tại Điện Biên." },
            hinh_tuong_mua: {
              title_vi: "Đất ẩm vườn nhà vào giữa xuân tươi rộ cần tia nắng đều",
              tuong_doi_song_hien_dai: "Bếp trung tâm chuẩn bị thực đơn",
              co_che_can_bang_vi: "Cắt gọn đầu việc trùng lặp để ca làm luôn mượt.",
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const castReq = sentBodies.find((x) => x.u.endsWith("/api/bat-tu/cast"));
      const holReq = sentBodies.find((x) => x.u.endsWith("/api/bat-tu/holistic"));
      expect(castReq?.body?.birth_province).toBe("Điện Biên");
      expect(castReq?.body).not.toHaveProperty("birth_longitude");
      expect(holReq?.body?.birth_province).toBe("Điện Biên");
      expect(holReq?.body).not.toHaveProperty("birth_longitude");

      h.querySelector('[data-test="btn-copy-tu-tru"]').click();
      await cho();
      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Hình tượng theo mùa: Đất ẩm vườn nhà");
      expect(copied[0]).toContain("Đối chiếu đời sống 2027: Bếp trung tâm chuẩn bị thực đơn");
      expect(copied[0]).not.toMatch(/1990-03-15|1990|08:20|Điện Biên|Lá mẫu/);
    } finally {
      activePerson.value = origPerson;
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("chặn birth_longitude toàn khoảng trắng và không mượn tỉnh hồ sơ khi đổi tay sang ngày sinh khác", async () => {
    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const sentBodies = [];
    activePerson.value = {
      ...origPerson,
      birth_province: "Điện Biên",
      birth_longitude: "   ",
    };
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/cast") || u.endsWith("/api/bat-tu/holistic")) {
        sentBodies.push({ u, body: JSON.parse(opt.body || "{}") });
      }
      const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const firstCast = sentBodies.find((x) => x.u.endsWith("/api/bat-tu/cast"));
      expect(firstCast?.body?.birth_province).toBe("Điện Biên");
      expect(firstCast?.body).not.toHaveProperty("birth_longitude");

      sentBodies.length = 0;
      activePerson.value = {
        person_key: "other",
        relationship: "other",
        display_name: "Người thứ hai",
        birth_datetime_local: "1995-07-04T10:15",
        gender: "nam",
      };
      await cho();
      const secondCast = sentBodies.find((x) => x.u.endsWith("/api/bat-tu/cast"));
      expect(secondCast?.body?.birth_datetime_local).toBe("1995-07-04T10:15");
      expect(secondCast?.body).not.toHaveProperty("birth_province");
      expect(secondCast?.body).not.toHaveProperty("birth_longitude");
    } finally {
      activePerson.value = origPerson;
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện dải Chu Dịch (12 Quẻ Tiêu Tức) + Nhịp sinh hoạt Đông Y kèm câu rào y khoa và khớp dấu cách/T", async () => {
    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const sentBodies = [];
    activePerson.value = {
      ...origPerson,
      birth_datetime_local: "1990-03-15 08:20",
      birth_province: "Đà Nẵng",
    };
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/holistic")) {
        sentBodies.push(JSON.parse(opt.body || "{}"));
        const holPayload = {
          holistic: {
            cau_noi_ba_mon: {
              chu_dich: {
                symbol: "䷫",
                full_name_vi: "Thiên Phong Cấu",
                lesson_vi: "Một nét dịu vừa nhen dưới nắng đỉnh.",
              },
              dong_y_nhip_song: {
                routine_vi: "Chợp mắt trưa ngắn, uống đủ nước ấm mát đều.",
                medical_guard_vi: "Không thay thế chẩn đoán hay điều trị y khoa.",
              },
            },
            tiet_khi_plain: {
              name_vi: "Kinh trập",
              tuong_doi_song_hien_dai: "Tín hiệu bắt đầu hành động thật trên bản kế hoạch đã phác",
            },
            chi_gio_plain: {
              branch: "Thìn",
              clock_range: "07:00–08:59",
              nhip_dieu_tiet: "Ăn sáng đủ chất và chốt ngay một mục tiêu trọng tâm.",
            },
            nap_am_plain: {
              canonical_name: "Lộ Bàng Thổ",
              plain_label: "Nền dẫn kết nối đời thường",
            },
            day_master_plain: {
              canonical_name: "Nhâm",
              plain_label: "Dòng chảy rộng mở",
            },
            dung_than_plain: {
              dung: {
                label_vi: "Mộc",
                role: { plain_label: "Hành giữ nhịp cân bằng chính" },
              },
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
      const payload = duong ? DUONG[duong]() : {};
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => payload,
        text: async () => JSON.stringify(payload),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      expect(sentBodies[0]?.birth_province).toBe("Đà Nẵng");
      const bridge = h.querySelector('[data-test="battu-three-bridge"]');
      expect(bridge).not.toBeNull();
      expect(bridge.textContent).toContain("䷫ Thiên Phong Cấu");
      expect(bridge.textContent).toContain("Không thay thế chẩn đoán hay điều trị y khoa.");

      const origClip = navigator.clipboard;
      const copied = [];
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      try {
        h.querySelector('[data-test="btn-copy-tu-tru"]').click();
        await cho();
        expect(copied.length).toBe(1);
        expect(copied[0]).toContain("Chu Dịch (quẻ tháng): ䷫ Thiên Phong Cấu");
        expect(copied[0]).toContain("Nhịp sinh hoạt theo mùa: Chợp mắt trưa ngắn, uống đủ nước ấm mát đều. (không thay thế y khoa)");
        expect(copied[0]).toContain("Hình tượng Cách cục: Phản ứng nhanh dưới áp lực cao");
        expect(copied[0]).toContain("Tiết khí sinh (Kinh trập): Tín hiệu bắt đầu hành động thật");
        expect(copied[0]).toContain("Nhịp giờ sinh (Thìn · 07:00–08:59): Ăn sáng đủ chất");
        expect(copied[0]).toContain("Nạp Âm năm (tham khảo): Lộ Bàng Thổ — Nền dẫn kết nối đời thường");
        expect(copied[0]).toContain("Nhật Chủ (đời thường): Nhâm — Dòng chảy rộng mở");
        expect(copied[0]).toContain("Hành cân bằng chính: Mộc (Hành giữ nhịp cân bằng chính)");
        expect(copied[0]).not.toMatch(/1990-03-15|1990|08:20|Đà Nẵng|Lá mẫu/);
      } finally {
        Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
      }
    } finally {
      activePerson.value = origPerson;
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện thẻ Cặp Hình Tượng Kép cho cách đặc biệt (battu-special-dual) khi có extreme_pattern", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            special_pattern_plain: {
              canonical_name: "Cách khúc trực (mộc độc vượng)",
              plain_label: "Thế vươn lên liền mạch",
              tuong_thien_nhien: "Cả rừng cây xanh nối tán đón ánh nắng sớm",
              tuong_doi_song_hien_dai: "Đội ngũ cùng mở rộng sản phẩm theo một hướng duy nhất",
              dieu_tiet: "Giữ đường mở để sáng tạo thoát ra.",
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (u.endsWith("/api/bat-tu/cast")) {
        const cloned = JSON.parse(JSON.stringify(base));
        const target = cloned.bat_tu_state || cloned;
        target.extreme_pattern = {
          name: "Cách khúc trực (mộc độc vượng)",
          essence: "Cả lá dồn về một hành mộc.",
          nguon: "Sách cổ",
          dieu_kien: [],
          notes: "Đối chiếu song song.",
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => cloned,
          text: async () => JSON.stringify(cloned),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const card = h.querySelector('[data-test="battu-special-dual"]');
      expect(card).not.toBeNull();
      expect(card.textContent).toContain("Thế vươn lên liền mạch");
      expect(card.textContent).toContain("Cả rừng cây xanh nối tán đón ánh nắng sớm");
      expect(card.textContent).toContain("Đội ngũ cùng mở rộng sản phẩm theo một hướng duy nhất");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện Cặp Hình Tượng Kép Tuế–Vận & rào Tuế vận tịnh lâm khi luu-nien có dữ liệu", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/luu-nien")) {
        const cloned = JSON.parse(JSON.stringify(base));
        cloned.luu_nien.vs_dai_van.tue_van_plain = {
          code: "dong",
          plain_label: "Cùng nhịp bồi dày thế mạnh",
          tuong_thien_nhien: "Cơn mưa đúng mùa tiếp thêm nước cho dòng chảy",
          tuong_doi_song_hien_dai: "Thêm nguồn lực cùng chiều để tập trung sâu",
          dieu_tiet: "Theo dõi độ cân bằng để tránh dồn một phía.",
        };
        cloned.luu_nien.vs_dai_van.tinh_lam_plain = {
          code: "tue_van_tinh_lam",
          plain_label: "Năm lẻ trùng khít chặng 10 năm",
          tuong_doi_song_hien_dai: "Chủ đề lặp kép cả dài hạn lẫn trong năm",
          dieu_tiet: "Chỉ nhấn mạnh độ tập trung gấp đôi — không phải điềm dữ cố định.",
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => cloned,
          text: async () => JSON.stringify(cloned),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const lnBtn = h.querySelector(".ln-trigger-btn");
      expect(lnBtn).not.toBeNull();
      lnBtn.click();
      await cho();
      const tv = h.querySelector('[data-test="battu-tuevan-plain"]');
      const tl = h.querySelector('[data-test="battu-tinhlam-plain"]');
      expect(tv).not.toBeNull();
      expect(tv.textContent).toContain("Cùng nhịp bồi dày thế mạnh");
      expect(tv.textContent).toContain("Thêm nguồn lực cùng chiều để tập trung sâu");
      expect(tl).not.toBeNull();
      expect(tl.textContent).toContain("không phải điềm dữ cố định");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("tự ẩn êm battu-tuevan-plain và battu-tinhlam-plain khi luu-nien chưa trả khóa mới", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/luu-nien")) {
        const cloned = JSON.parse(JSON.stringify(base));
        delete cloned.luu_nien.vs_dai_van.tue_van_plain;
        delete cloned.luu_nien.vs_dai_van.tinh_lam_plain;
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => cloned,
          text: async () => JSON.stringify(cloned),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const lnBtn = h.querySelector(".ln-trigger-btn");
      expect(lnBtn).not.toBeNull();
      lnBtn.click();
      await cho();
      expect(h.querySelector(".ln-vs-dv")).not.toBeNull();
      expect(h.querySelector('[data-test="battu-tuevan-plain"]')).toBeNull();
      expect(h.querySelector('[data-test="battu-tinhlam-plain"]')).toBeNull();
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện Cặp Hình Tượng Kép Lục Thân & Bốn cung trung lập giới khi API có plain_dual", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/luc-than")) {
        const cloned = JSON.parse(JSON.stringify(base));
        cloned.luc_than.pillar_overview[0].plain_dual = {
          plain_label: "Gốc rễ & nền văn hóa đầu đời",
          tuong_doi_song_hien_dai: "Môi trường gia đình mở rộng và thói quen gốc",
        };
        cloned.luc_than.relations[0].plain_dual = {
          classical_name: "Cha",
          plain_label: "Điểm tựa định hướng & nguồn lực",
          tuong_thien_nhien: "Dãy núi xa chắn gió",
          tuong_doi_song_hien_dai: "Người dẫn đường thực tế",
          dieu_tiet: "Tự chọn nhịp đi riêng.",
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => cloned,
          text: async () => JSON.stringify(cloned),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const ltBtn = h.querySelector(".lt-trigger-btn");
      expect(ltBtn).not.toBeNull();
      ltBtn.click();
      await cho();
      const bc = h.querySelector('[data-test="battu-boncung-plain"]');
      const lt = h.querySelector('[data-test="battu-lucthan-plain"]');
      expect(bc).not.toBeNull();
      expect(bc.textContent).toContain("Gốc rễ & nền văn hóa đầu đời");
      expect(lt).not.toBeNull();
      expect(lt.textContent).toContain("Điểm tựa định hướng & nguồn lực (Cha)");
      expect(lt.textContent).toContain("Người dẫn đường thực tế");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện Cặp Hình Tượng Kép phương pháp Dụng Thần & tự ẩn khi thiếu plain_label", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            ...(base.holistic || {}),
            dung_than_method_plain: {
              primary: {
                code: "phu_uc",
                classical_name: "Phù Ức",
                plain_label: "Bồi chỗ nhẹ, bớt chỗ tràn",
                tuong_thien_nhien: "Bồi thêm bờ đất ở đoạn thấp",
                tuong_doi_song_hien_dai: "Cân lại tải việc hợp lý.",
                dieu_tiet: "Khung cân bằng nền.",
              },
              climate: {
                code: "dieu_hau",
                plain_label: "",
                tuong_thien_nhien: "Thiếu nhãn",
                tuong_doi_song_hien_dai: "Phải tự ẩn.",
              },
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const box = h.querySelector('[data-test="battu-dungthan-method-plain"]');
      expect(box).not.toBeNull();
      expect(box.textContent).toContain("Phép cân bằng chính — Bồi chỗ nhẹ, bớt chỗ tràn (Phù Ức):");
      expect(box.textContent).toContain("Đời sống 2027: Cân lại tải việc hợp lý. Khung cân bằng nền.");
      expect(box.textContent).not.toContain("..");
      expect(box.textContent).not.toContain("Thiếu nhãn");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("không ném lỗi khi tuong_doi_song_hien_dai nhận kiểu không phải chuỗi (đóng P3 #1643)", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            ...(base.holistic || {}),
            dung_than_method_plain: {
              primary: {
                code: "phu_uc",
                plain_label: "Nhãn số thử",
                tuong_thien_nhien: "Dòng chảy",
                tuong_doi_song_hien_dai: 2027,
              },
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const box = h.querySelector('[data-test="battu-dungthan-method-plain"]');
      expect(box).not.toBeNull();
      expect(box.textContent).toContain("Đời sống 2027: 2027.");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện cầu nối Thông Quan (bridge) và nhãn đời thường Đại Vận khi API trả khóa mới", async () => {
    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const duong = Object.keys(DUONG).find((d) => String(url).endsWith(d));
      const base = duong ? DUONG[duong]() : {};
      if (String(url).endsWith("/api/bat-tu/holistic")) {
        const holPayload = {
          holistic: {
            ...(base.holistic || {}),
            dung_than_method_plain: {
              bridge: {
                code: "thong_quan",
                classical_name: "Thông Quan",
                plain_label: "Mở cầu nối giữa hai lực đối đầu",
                tuong_thien_nhien: "Đặt guồng nước nối hai dòng chảy",
                tuong_doi_song_hien_dai: "Người điều phối trung gian.",
                dieu_tiet: "Phối hợp từng bước.",
              },
            },
          },
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => holPayload,
          text: async () => JSON.stringify(holPayload),
        };
      }
      if (String(url).endsWith("/api/bat-tu/cast")) {
        const cloned = JSON.parse(JSON.stringify(base));
        if (cloned?.bat_tu_state?.dai_van?.cycles?.[0]) {
          cloned.bat_tu_state.dai_van.cycles[0].stem_plain = { plain_label: "Đà khởi đầu" };
          cloned.bat_tu_state.dai_van.cycles[0].nap_am_plain = { plain_label: "Đất ven đường" };
        }
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => cloned,
          text: async () => JSON.stringify(cloned),
        };
      }
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => base,
        text: async () => JSON.stringify(base),
      };
    }));
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const box = h.querySelector('[data-test="battu-dungthan-method-plain"]');
      expect(box?.textContent).toContain("Cầu nối khi có xung — Mở cầu nối giữa hai lực đối đầu (Thông Quan):");
      const dvPlain = h.querySelector('[data-test="battu-daivan-plain"]');
      expect(dvPlain?.textContent).toContain("Đà khởi đầu · Đất ven đường");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện Cặp Hình Tượng Kép Sức khỏe, Sự nghiệp, Tài vận & canh giờ không rõ giờ sinh khi API trả khóa mới", async () => {
    const prevFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/bat-tu/su-nghiep")) {
        const sn = structuredClone(MAU.su_nghiep);
        if (sn.nghe_theo_hanh?.[0]) {
          sn.nghe_theo_hanh[0].plain_dual = { plain_role: "Giữ nền bền", tuong_doi_song_hien_dai: "Hạ tầng ổn định." };
        }
        const payload = { su_nghiep: sn };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.includes("/api/bat-tu/tai-van")) {
        const tv = structuredClone(MAU.tai_van);
        tv.tai_map.hanh_tai_plain = { plain_role: "Rà soát chuẩn", tuong_doi_song_hien_dai: "Kiểm định chất lượng." };
        const payload = { tai_van: tv };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.includes("/api/bat-tu/suc-khoe")) {
        const sk = structuredClone(MAU.suc_khoe);
        sk.constitution.plain_dual = { plain_role: "Kết nối linh hoạt", tuong_doi_song_hien_dai: "Luân chuyển thông tin." };
        sk.tang_phu_warnings = [
          {
            element: "hỏa",
            name: "Hành hỏa: nhiều nhất",
            narrative: "Ghi chú.",
            plain_dual: { plain_role: "Truyền nhiệt", tuong_doi_song_hien_dai: "Gài nhịp hạ nhiệt." },
          },
        ];
        const payload = { suc_khoe: sk };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.includes("/api/bat-tu/khong-gio-sinh")) {
        const nh = DUONG["/api/bat-tu/khong-gio-sinh"]();
        nh.hourly_details[0].chi_gio_plain = { clock_range: "23:00–00:59", tuong_doi_song_hien_dai: "Ngủ sâu hồi phục." };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => nh, text: async () => JSON.stringify(nh) };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      for (const sel of [".sn-trigger-btn", ".tv-trigger-btn", ".sk-trigger-btn"]) {
        const btn = h.querySelector(sel);
        expect(btn, `thiếu nút ${sel}`).not.toBeNull();
        btn.click();
        await cho();
      }
      expect(h.querySelector('[data-test="battu-sunghiep-plain"]')?.textContent).toContain("Giữ nền bền");
      expect(h.querySelector('[data-test="battu-taivan-plain"]')?.textContent).toContain("Rà soát chuẩn");
      expect(h.querySelector('[data-test="battu-suckhoe-plain"]')?.textContent).toContain("Truyền nhiệt");
      expect(h.querySelector('[data-test="battu-suckhoe-const-plain"]')?.textContent).toContain("Kết nối linh hoạt");
      const openNh = h.querySelector('[data-test="btn-khong-ro-gio"]');
      expect(openNh).not.toBeNull();
      openNh.click();
      await cho();
      const scanBtn = h.querySelector('[data-test="btn-quet-12-canh"]');
      expect(scanBtn).not.toBeNull();
      scanBtn.click();
      await cho();
      expect(h.querySelector('[data-test="battu-nh-plain"]')?.textContent).toContain("23:00–00:59");
      for (const sel of [
        '[data-test="battu-sunghiep-plain"]',
        '[data-test="battu-taivan-plain"]',
        '[data-test="battu-suckhoe-plain"]',
        '[data-test="battu-suckhoe-const-plain"]',
        '[data-test="battu-nh-plain"]',
      ]) {
        expect(h.querySelector(sel)?.textContent).not.toContain("..");
      }
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện Cặp Hình Tượng Kép Hôn nhân (cung phối, sao phối, thần sát) & rào y khoa bảng 12 canh giờ", async () => {
    const prevFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/bat-tu/hon-nhan")) {
        const hn = structuredClone(MAU.hon_nhan);
        hn.cung_phoi.branch_element_plain = { plain_role: "Giữ nền bền", tuong_doi_song_hien_dai: "Hạ tầng ổn định." };
        hn.partner_star.partner_element_plain = { plain_role: "Rà soát chuẩn", tuong_doi_song_hien_dai: "Kiểm định rõ." };
        hn.special_stars = {
          "Cô Thần": {
            polarity: "cẩn trọng",
            pillar_vi: "năm",
            description: "Ghi chú.",
            nguon: "Sách cổ",
            plain_dual: { plain_label: "Tự chủ không gian riêng", tuong_doi_song_hien_dai: "Làm việc độc lập sâu.", dieu_tiet: "Chủ động kết nối." },
          },
        };
        const payload = { hon_nhan: hn };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.includes("/api/bat-tu/khong-gio-sinh")) {
        const nh = DUONG["/api/bat-tu/khong-gio-sinh"]();
        nh.invariant_pillars = nh.invariant_pillars || {};
        nh.invariant_pillars.year_nap_am_hanh_plain = [{ label_vi: "Thổ", plain_role: "Giữ nền và tích lũy" }];
        nh.invariant_pillars.day_nap_am_hanh_plain = [{ label_vi: "Thủy", plain_role: "Kết nối và thích nghi" }];
        nh.hourly_details[0].chi_gio_plain = {
          clock_range: "23:00–00:59",
          tuong_doi_song_hien_dai: "Ngủ sâu hồi phục.",
          medical_disclaimer_vi: "Không thay thế chẩn đoán hay điều trị y khoa.",
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => nh, text: async () => JSON.stringify(nh) };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const hnBtn = h.querySelector(".hn-trigger-btn");
      expect(hnBtn).not.toBeNull();
      hnBtn.click();
      await cho();
      expect(h.querySelector('[data-test="battu-honnhan-cung-plain"]')?.textContent).toContain("Giữ nền bền");
      expect(h.querySelector('[data-test="battu-honnhan-star-plain"]')?.textContent).toContain("Rà soát chuẩn");
      expect(h.querySelector('[data-test="battu-honnhan-special-plain"]')?.textContent).toContain("Tự chủ không gian riêng");
      h.querySelector('[data-test="btn-khong-ro-gio"]').click();
      await cho();
      h.querySelector('[data-test="btn-quet-12-canh"]').click();
      await cho();
      expect(h.querySelector('[data-test="battu-nh-medical-guard"]')?.textContent?.toLowerCase()).toContain("không thay thế chẩn đoán");
      expect(h.querySelector('[data-test="battu-nh-year-plain"]')?.textContent).toContain("Thổ: Giữ nền và tích lũy");
      expect(h.querySelector('[data-test="battu-nh-day-plain"]')?.textContent).toContain("Thủy: Kết nối và thích nghi");
      for (const sel of [
        '[data-test="battu-honnhan-cung-plain"]',
        '[data-test="battu-honnhan-star-plain"]',
        '[data-test="battu-honnhan-special-plain"]',
      ]) {
        expect(h.querySelector(sel)?.textContent).not.toContain("..");
      }
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện chip Thiên Khắc Địa Xung & Tham Hợp Vong Xung từ holistic_verifier v6", async () => {
    const prevFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opts) => {
      if (String(url).includes("/api/bat-tu/holistic")) {
        const payload = {
          holistic: {
            combo_checks: {
              summary_vi: "Tổ hợp có lực kéo ngược và lực hợp làm đệm.",
              thien_khac_dia_xung: [{ label: "Giáp Tý–Canh Ngọ" }],
              tham_hop_vong_xung: [{ position: "Năm", branch: "Tý" }],
            },
          },
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const chips = h.querySelector('[data-test="battu-combo-chips"]')?.textContent || "";
      expect(chips).toContain("Ngược cả can chi: Giáp Tý–Canh Ngọ");
      expect(chips).toContain("Hợp dịu xung: Năm (Tý)");
      const copyBtn = h.querySelector('[data-test="btn-copy-tu-tru"]');
      expect(copyBtn).not.toBeNull();
      const origClip = Object.getOwnPropertyDescriptor(navigator, "clipboard");
      const writeText = vi.fn(async () => {});
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
      try {
        copyBtn.click();
        await cho();
        expect(writeText).toHaveBeenCalledTimes(1);
        const copied = String(writeText.mock.calls[0][0] || "");
        expect(copied).toContain("Ngược cả can chi: Giáp Tý–Canh Ngọ");
        expect(copied).toContain("Hợp dịu xung: Năm (Tý)");
        expect(copied).not.toContain("1990-03-15");
      } finally {
        if (origClip) {
          Object.defineProperty(navigator, "clipboard", origClip);
        } else {
          delete navigator.clipboard;
        }
      }
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiện khối Định lý gốc đang vận hành từ holistic_verifier (Đợt 416) và ẩn khi rỗng", async () => {
    const prevFetch = globalThis.fetch;
    const sampleDls = [
      {
        id: "bat_tu_dieu_hau",
        mon: "Bát Tự",
        ten: "Nhiệt ẩm cân bằng mới phát huy bền",
        ly_do_khop: "Nhịp năng lượng tương đối cân bằng.",
        tom_tat_doi_thuong: "Chỉnh đúng độ dễ chịu trước rồi mới tăng tốc.",
        tuong_thien_nhien: "Hạt giống nảy đều khi đất đủ ấm",
        tuong_hien_dai_thuan: "Máy chủ đặt trong phòng điều hòa",
        tuong_hien_dai_qua_tai: "Điện thoại dùng liên tục dưới nắng gắt",
        khe_tinh_thuc: "Kiểm tra nhanh giấc ngủ hôm nay.",
      },
    ];
    let mode = "full";
    globalThis.fetch = vi.fn(async (url, opts) => {
      if (String(url).includes("/api/bat-tu/holistic")) {
        const payload = {
          holistic: {
            dinh_ly_van_hanh: mode === "full" ? sampleDls : [],
          },
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    let a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const box = h.querySelector('[data-test="battu-dinh-ly-goc"]');
      expect(box).not.toBeNull();
      expect(box.hasAttribute("open")).toBe(false);
      expect(box.textContent).toContain("Quy luật nền đang vận hành trên lá này (1)");
      expect(box.textContent).toContain("Nhiệt ẩm cân bằng mới phát huy bền");
      expect(box.textContent).toContain("Máy chủ đặt trong phòng điều hòa");
      expect(box.textContent).not.toMatch(/[\u4e00-\u9fff]/);
      a.unmount();

      mode = "empty";
      a = createApp(BatTuPanel);
      a.mount(h);
      await cho();
      expect(h.querySelector('[data-test="battu-dinh-ly-goc"]')).toBeNull();
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hiển thị ngăn kéo Lời hào Kinh Dịch (mặc định đóng, 0 chữ Hán) trên từng đại vận Hà Lạc và che nguồn hiện đại (Đợt 427)", async () => {
    const prevFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opts) => {
      if (String(url).includes("/api/ha-lac/cast")) {
        const res = await prevFetch(url, opts);
        const data = await res.json();
        const cloned = structuredClone(data);
        if (cloned?.ha_lac_state?.decade_trajectory?.[0]) {
          cloned.ha_lac_state.decade_trajectory[0].loi_hao = {
            quai: "Khôn",
            hao: 1,
            loi_kinh: "Lý sương, kiên băng chí.",
            loi_kinh_nay: null,
            source: "Xuân Cang — Bát Tự Hà Lạc và Quỹ Đạo Đời Người, p.76",
          };
        }
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => cloned, text: async () => JSON.stringify(cloned) };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const boxes = h.querySelectorAll('[data-test="halac-loi-hao"]');
      expect(boxes.length).toBeGreaterThan(1);
      const first = boxes[0];
      expect(first.hasAttribute("open")).toBe(false);
      expect(first.textContent).toContain("Lời hào Kinh Dịch");
      expect(first.textContent).toContain("Nghĩa dễ hiểu:");
      expect(first.textContent).toContain("Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)");
      expect(first.textContent).not.toMatch(/Xuân\s*Cang|Nguyễn\s*Hiến\s*Lê|Bát\s*Tự\s*Hà\s*Lạc/i);
      expect(first.textContent).not.toMatch(/[\u4e00-\u9fff]/);
      expect(boxes[1].textContent).toContain("Ngô Tất Tố");
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("khử trùng comboChips, làm phẳng ngoặc lồng nhau, thêm chú thích lớp đầu & ẩn SP_*/urn:yi:*", async () => {
    const prevFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async (url, opts) => {
      const s = String(url);
      if (s.includes("/api/bat-tu/holistic")) {
        const payload = {
          holistic: {
            combo_checks: {
              summary_vi: "Tổ hợp có cặp lục hợp.",
              luc_hop: [
                { label: "Dậu–Thìn", element_vi: "Kim (sắc gọn, quy củ)" },
                { label: "Dậu–Thìn", element_vi: "Kim (sắc gọn, quy củ)" },
              ],
            },
            dung_than_method_plain: {
              primary: {
                code: "phu_uc",
                classical_name: "Phù Ức",
                plain_label: "Bồi chỗ nhẹ, bớt chỗ tràn",
                tuong_thien_nhien: "Bồi bờ",
                tuong_doi_song_hien_dai: "Cân lại tải việc.",
              },
            },
          },
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.includes("/api/wiki-12-tang/adr0002/polyphonic")) {
        const payload = {
          items: [
            {
              base_rate: {
                base_rate_pct: 37.92,
                band: "pho_bien_nen",
                label_vi: "Phổ biến nền",
                range_label: "> 35%",
                wilson95_low_pct: 34.45,
                wilson95_high_pct: 41.52,
                hit_count: 273,
                sample_size: 720,
                sample_space_id: "SP_BAT_TU_STRATIFIED_720",
              },
              has_divergence: false,
              da_thanh_truong_phai: [
                {
                  claim_id: "p1",
                  school: "bat_tu",
                  school_label_vi: "Bát Tự",
                  statement_vi: "Tham chiếu từ urn:yi:wikisource:tam-menh-thong-hoi:p2:11365-11375.",
                  source_quote_zh: "夫運者，人生之傳舍。",
                  source_urn: "urn:yi:wikisource:tam-menh-thong-hoi:p2:11365-11375",
                  diverges: false,
                },
              ],
            },
          ],
        };
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => JSON.stringify(payload) };
      }
      if (s.endsWith("/api/bat-tu/cast")) {
        const cloned = structuredClone(MAU.bat_tu_state);
        cloned.tu_tru.pillars.year.stem_thap_than = "Thực Thần";
        cloned.tu_tru.pillars.month.stem_thap_than = "Chính Ấn";
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ bat_tu_state: cloned }),
          text: async () => JSON.stringify({ bat_tu_state: cloned }),
        };
      }
      return prevFetch(url, opts);
    });
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const chips = [...h.querySelectorAll('[data-test="battu-combo-chips"] .bt-combo-chip')].map((el) => el.textContent.trim());
      expect(chips).toEqual(["Chi hòa giải: Dậu–Thìn (Kim · sắc gọn, quy củ)"]);

      const glossary = h.querySelector('[data-test="battu-first-layer-glossary"]')?.textContent || "";
      expect(glossary).toContain("Thực Thần (nét biểu đạt, tạo giá trị)");
      expect(glossary).toContain("Chính Ấn (nền học hỏi, nâng đỡ)");
      expect(glossary).toContain("Kiếp Tài (năng lượng cạnh tranh, chia sẻ)");
      expect(glossary).toContain("Thất Sát (áp lực rèn bản lĩnh)");
      expect(glossary).toContain("Phù Ức (bù chỗ mỏng, bớt chỗ dư)");
      expect(glossary).toContain("Điều Hầu (cân bằng nóng–lạnh theo mùa)");

      const dieuHau = h.querySelector('[data-test="dieu-hau"]')?.textContent || "";
      expect(dieuHau).toContain("điều hầu (cân bằng nóng–lạnh theo mùa)");

      const text = h.textContent || "";
      expect(text).not.toContain("SP_BAT_TU_STRATIFIED_720");
      expect(text).not.toMatch(/urn:yi:/i);
      expect(text).toContain("720 lá số mẫu phân tầng");
      expect(text).toContain("Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)");
      expect(text).toContain("Vận hạn giống như trạm dừng chân trên hành trình đời người.");
      expect(text.match(/[a-z0-9]+(?:_[a-z0-9]+)+/g) || []).toEqual([]);
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("đặt Cái Tôi & nước đi 2027 (kèm TongVan2027Card) lên trước và cất học thuật vào 2 ngăn đóng mặc định (ADR-0060)", () => {
    const caiToi = host.querySelector('[data-test="battu-cai-toi-2027"]');
    const plainCard = host.querySelector('[data-test="battu-plain-vi-card"]');
    const drawer1 = host.querySelector('[data-test="battu-academic-drawer-1"]');
    const drawer2 = host.querySelector('[data-test="battu-academic-drawer-2"]');
    const tv27 = caiToi?.querySelector('[data-test="tong-van-2027"]');

    expect(caiToi).not.toBeNull();
    expect(tv27).not.toBeNull();
    expect(plainCard).not.toBeNull();
    expect(drawer1?.tagName).toBe("DETAILS");
    expect(drawer2?.tagName).toBe("DETAILS");
    expect(drawer1.hasAttribute("open")).toBe(false);
    expect(drawer2.hasAttribute("open")).toBe(false);
    expect(caiToi.compareDocumentPosition(plainCard) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(plainCard.compareDocumentPosition(drawer1) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(drawer1.compareDocumentPosition(drawer2) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(drawer1.querySelector(".pillar-grid")).not.toBeNull();
    expect(drawer2.querySelector(".truongsinh-grid")).not.toBeNull();
    expect(drawer2.querySelector(".dai-van-list")).not.toBeNull();
  });

  it("gắn TamSuSauTheCard (6 thẻ tâm sự 0-LLM) ở mặt tiền trước 2 ngăn học thuật, truyền đúng ngày sinh/giới tính/múi giờ, 0 ô chat và 0 nhãn xu (decisions/0062)", async () => {
    const caiToi = host.querySelector('[data-test="battu-cai-toi-2027"]');
    const tv27 = caiToi?.querySelector('[data-test="tong-van-2027"]');
    const kmc = caiToi?.querySelector("section.kmc-tray");
    const tsCard = caiToi?.querySelector('[data-test="tam-su-6-the"]');
    const drawer1 = host.querySelector('[data-test="battu-academic-drawer-1"]');
    const drawer2 = host.querySelector('[data-test="battu-academic-drawer-2"]');

    expect(tv27).not.toBeNull();
    expect(kmc).not.toBeNull();
    expect(tsCard).not.toBeNull();
    expect(tv27.compareDocumentPosition(kmc) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(kmc.compareDocumentPosition(tsCard) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(tsCard.compareDocumentPosition(drawer1) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(tsCard.compareDocumentPosition(drawer2) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(drawer1.hasAttribute("open")).toBe(false);
    expect(drawer2.hasAttribute("open")).toBe(false);

    const cards = [...tsCard.querySelectorAll("[data-card-id]")];
    expect(cards).toHaveLength(6);
    expect(tsCard.textContent).toContain("Mở rộng làm ăn");
    expect(tsCard.textContent).toContain("Đổi việc");
    expect(tsCard.textContent).toContain("Giữ an toàn tiền");
    expect(tsCard.textContent).toContain("Gỡ khúc mắc tình cảm");
    expect(tsCard.textContent).toContain("Hướng đi con cái");
    expect(tsCard.textContent).toContain("Hồi phục năng lượng");
    expect(tsCard.querySelector("input, textarea")).toBeNull();
    expect(tsCard.textContent.toLowerCase()).not.toMatch(/\bxu\b|bảng giá|thanh toán/);

    const prevFetch = globalThis.fetch;
    const tamSuPayloads = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the")) {
        tamSuPayloads.push(JSON.parse(opt.body || "{}"));
        const body = {
          card: { id: "mo_rong_lam_an", title: "Mở rộng làm ăn" },
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          tom_tat_10s: "Tuần này nên đi từng bước chắc tay trước khi mở rộng quy mô.",
          hanh_dong_tuan_nay: ["Thử nghiệm nhỏ gọn trước khi ký kết dài hạn."],
          sources: [{ book_id: "bat-tu-trich-thien-tuy-nguyen-ban-pd", title_vi: "Trích Thiên Tủy Nguyên Bản" }],
          zero_llm: true,
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));

    try {
      cards[0].click();
      await cho();
      expect(tamSuPayloads).toHaveLength(1);
      expect(tamSuPayloads[0]).toMatchObject({
        card_id: "mo_rong_lam_an",
        birth_datetime_local: "1990-03-15T08:20",
        gender: "nữ",
        timezone: "Asia/Ho_Chi_Minh",
      });
      expect(tsCard.querySelector('[data-test="ts6-result-panel"]')?.textContent).toContain("từng bước chắc tay");
      expect(localStorage.length).toBe(1);
      expect(localStorage.key(0)).toBe(`${STORAGE_PREFIX}guest`);
      const storedRaw = localStorage.getItem(`${STORAGE_PREFIX}guest`) || "";
      expect(JSON.parse(storedRaw)).toEqual({ dilemma: { concern: "mo_rong_lam_an" } });
      expect(storedRaw).not.toMatch(/Lá mẫu|1990-03-15|1990|08:20|nữ|female|gender|name/i);
      expect(sessionStorage.length).toBe(0);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      globalThis.fetch = prevFetch;
      resetSoulmateStateForTest();
      localStorage.clear();
    }
  });

  it("TruyXuat3LopDrawer trong BatTuPanel mở được nguồn sách PD thật, không lộ mã nội bộ (ADR-0059)", async () => {
    const prevFetch = globalThis.fetch;
    const calls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      calls.push(s);
      if (s.includes("/api/library/restored-books/bat-tu-trich-thien-tuy-nguyen-ban-pd/content")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({
            status: "ok",
            title: "Trích Thiên Tủy — Bản Nguyên Văn & Cổ Chú Kinh Điển",
            public_domain: true,
            source_license_spdx: "PUBLIC-DOMAIN",
            content_md: "## Nguyên văn\nĐọc đồng dạng khí thế bốn trụ.",
          }),
          text: async () => "",
        };
      }
      return prevFetch(url, opt);
    }));
    const h = document.createElement("div");
    document.body.appendChild(h);
    const { default: BatTuPanel } = await import("./BatTuPanel.vue");
    const a = createApp(BatTuPanel);
    a.mount(h);
    try {
      await cho();
      const drawer = h.querySelector('[data-test="battu-trace-drawer"]');
      expect(drawer).not.toBeNull();
      const tier3 = drawer.querySelector('details[data-tier="3"]');
      expect(tier3).not.toBeNull();
      expect(tier3.hasAttribute("open")).toBe(false);
      tier3.open = true;
      tier3.dispatchEvent(new Event("toggle"));
      await cho();

      expect(tier3.textContent).toContain("Trích Thiên Tủy");
      expect(tier3.textContent).toContain("Uyên Hải Tử Bình");
      expect(tier3.textContent).toContain("Tam Mệnh Thông Hội");
      expect(tier3.textContent).toContain("Cùng Thông Bảo Giám");
      expect(tier3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

      tier3.querySelector(".tx3l-open-btn").click();
      await cho();
      expect(
        calls.some((u) => u.includes("/api/library/restored-books/bat-tu-trich-thien-tuy-nguyen-ban-pd/content")),
      ).toBe(true);
      expect(document.body.textContent).toContain("Đọc đồng dạng khí thế bốn trụ.");
      expect(document.body.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("KhayMotCham đổi concern sắp ưu tiên lại thẻ đọc và truyền xuống TongVan2027Card", async () => {
    const chip = host.querySelector('[data-test="kmc-concern-suc_khoe"]');
    expect(chip).not.toBeNull();
    chip.click();
    await cho();

    const firstCard = host.querySelector('[data-test="battu-priority-cards"] .bt-priority-card');
    expect(firstCard?.dataset.concern).toBe("suc_khoe");
    expect(firstCard?.dataset.priority).toBe("top");

    const chipDecision = host.querySelector('[data-test="kmc-concern-quyet_dinh"]');
    chipDecision.click();
    await cho();
    const firstAfter = host.querySelector('[data-test="battu-priority-cards"] .bt-priority-card');
    expect(firstAfter?.dataset.concern).toBe("quyet_dinh");
    expect(firstAfter?.dataset.priority).toBe("top");
  });

  it("nhóm 56+ tự áp fontScale 1.15 và KHÔNG ghi đè cỡ chữ tay nếu người dùng đã chỉnh", async () => {
    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    try {
      activePerson.value = {
        ...origPerson,
        person_key: "senior",
        birth_datetime_local: "1965-03-15T08:20",
        gender: "nam",
      };
      localStorage.removeItem("yi.reading.prefs.v1");
      vi.resetModules();
      const { default: BatTuPanelSenior } = await import("./BatTuPanel.vue");
      const { activePerson: freshActive } = await import("../stores/userDataStore.js");
      freshActive.value = activePerson.value;
      const h1 = document.createElement("div");
      document.body.appendChild(h1);
      const a1 = createApp(BatTuPanelSenior);
      a1.mount(h1);
      await cho();
      const sec1 = h1.querySelector("section.bt-panel");
      expect(sec1.dataset.fontScale).toBe("1.15");
      expect(sec1.style.getPropertyValue("--reading-scale")).toBe("1.15");
      expect(h1.querySelector('[data-test="battu-font-scale-note"]')).not.toBeNull();
      a1.unmount();
      h1.remove();

      localStorage.setItem("yi.reading.prefs.v1", JSON.stringify({ theme: "sepia", scale: 1.3 }));
      vi.resetModules();
      const { default: BatTuPanelManual } = await import("./BatTuPanel.vue");
      const { activePerson: freshActive2 } = await import("../stores/userDataStore.js");
      freshActive2.value = activePerson.value;
      const h2 = document.createElement("div");
      document.body.appendChild(h2);
      const a2 = createApp(BatTuPanelManual);
      a2.mount(h2);
      await cho();
      const sec2 = h2.querySelector("section.bt-panel");
      expect(sec2.dataset.fontScale).toBeUndefined();
      expect(sec2.style.getPropertyValue("--reading-scale")).toBe("");
      expect(h2.querySelector('[data-test="battu-font-scale-note"]')).toBeNull();
      a2.unmount();
      h2.remove();
    } finally {
      localStorage.removeItem("yi.reading.prefs.v1");
      activePerson.value = origPerson;
    }
  });

  it("lọc cứng giới tính 0% rò trích dẫn chéo giới cho cả hồ sơ nam và nữ", async () => {
    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const prevFetch = globalThis.fetch;
    const mountWithGender = async (gender) => {
      activePerson.value = { ...origPerson, person_key: `g-${gender}`, gender };
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        const u = String(url);
        if (u.endsWith("/api/bat-tu/cast")) {
          const cloned = structuredClone(MAU.bat_tu_state);
          cloned.di_biet_sach.push({
            ma: "cross_male_only",
            tieu_de: "Đối chiếu nam mệnh",
            sach_chuan: { sach: "Sách A", cau: "Nam mệnh khắc vợ cần cân nhắc.", trang: 10, ket_qua: "Ghi chú." },
            sach_khac: { sach: "Sách B", cau: "Nữ mệnh khắc chồng cần cân nhắc.", trang: 11, ket_qua: "Ghi chú." },
          });
          return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => ({ bat_tu_state: cloned }), text: async () => "" };
        }
        if (u.endsWith("/api/bat-tu/hon-nhan")) {
          const cloned = structuredClone(MAU.hon_nhan);
          cloned.loi_sach.push(
            { ma: "m1", cau: "Nam mệnh gặp sao này dễ khắc vợ.", vi_sao: "Đối chiếu.", trang: 21 },
            { ma: "f1", cau: "Nữ mệnh gặp sao này dễ tái giá.", vi_sao: "Đối chiếu.", trang: 22 },
          );
          return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => ({ hon_nhan: cloned }), text: async () => "" };
        }
        const duong = Object.keys(DUONG).find((d) => u.endsWith(d));
        const payload = duong ? DUONG[duong]() : {};
        return { ok: true, status: 200, headers: new Headers({ "content-type": "application/json" }), json: async () => payload, text: async () => "" };
      }));
      const { default: BatTuPanel } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanel);
      a.mount(h);
      await cho();
      h.querySelector(".hn-trigger-btn")?.click();
      await cho();
      const txt = h.textContent.toLowerCase();
      a.unmount();
      h.remove();
      return txt;
    };

    try {
      const namTxt = await mountWithGender("nam");
      for (const bad of ["nữ mệnh", "phái nữ", "khắc chồng", "tái giá", "đàn bà"]) {
        expect(namTxt, `rò "${bad}" sang hồ sơ nam`).not.toContain(bad);
      }
      const nuTxt = await mountWithGender("nữ");
      for (const bad of ["nam mệnh", "phái nam", "khắc vợ", "đàn ông"]) {
        expect(nuTxt, `rò "${bad}" sang hồ sơ nữ`).not.toContain(bad);
      }
    } finally {
      activePerson.value = origPerson;
      globalThis.fetch = prevFetch;
    }
  });

  it("gắn ngăn Tầng 7 gọn đóng mặc định ngay dưới TamSuSauTheCard: khách chưa có người đồng hành hiện lời mời ấm áp, 0 gọi mạng thừa, 0 ô chat/xu/PII (decisions/0063)", async () => {
    const caiToi = host.querySelector('[data-test="battu-cai-toi-2027"]');
    const tsCard = caiToi?.querySelector('[data-test="tam-su-6-the"]');
    const tang7Details = caiToi?.querySelector('[data-test="battu-tang7-details"]');
    const traceDrawer = caiToi?.querySelector('[data-test="battu-trace-drawer"]');
    const drawer1 = host.querySelector('[data-test="battu-academic-drawer-1"]');

    expect(tang7Details).not.toBeNull();
    expect(tang7Details.tagName).toBe("DETAILS");
    expect(tang7Details.classList.contains("bt-tang7-details")).toBe(true);
    expect(tang7Details.hasAttribute("open")).toBe(false);
    expect(tang7Details.querySelector('[data-test="bu-khuyet-tang-7"]')).toBeNull();
    expect(tang7Details.querySelector("summary")?.textContent).toContain("Người thương, Con cái & Cộng sự (Tầng 7)");
    expect(tsCard.compareDocumentPosition(tang7Details) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    if (traceDrawer) {
      expect(tang7Details.compareDocumentPosition(traceDrawer) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    }
    expect(tang7Details.compareDocumentPosition(drawer1) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    tang7Details.open = true;
    tang7Details.dispatchEvent(new Event("toggle"));
    await cho();

    const card = tang7Details.querySelector('[data-test="bu-khuyet-tang-7"]');
    expect(card).not.toBeNull();
    expect(card.querySelector('[data-test="bkt7-empty"]')).not.toBeNull();
    expect(card.textContent).toContain("Mời bạn thêm một người thương hoặc cộng sự");
    expect(goi.some((g) => g.url.includes("/api/cross-paradigm/bu-khuyet-tang-7"))).toBe(false);
    expect(card.querySelector("input, textarea")).toBeNull();
    expect(card.textContent.toLowerCase()).not.toMatch(/\bxu\b|bảng giá|thanh toán/);
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("khi đã đăng nhập và có user_persons hợp lệ, BuKhuyetTang7Card nhận đúng selfProfile/timezone/companions đã chuẩn hóa Zero-PII (decisions/0063)", async () => {
    const prevFetch = globalThis.fetch;
    const tang7Payloads = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7Payloads.push(JSON.parse(opt.body || "{}"));
        const body = {
          method_id: "bu_khuyet_tang_7_v1",
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          self_year_cross: {
            reference_year: 2027,
            reference_year_can_chi: "Đinh Mùi",
            personal_year: 1,
            personal_year_element: "thủy",
            luu_nien_verdict: "thuận",
            dung_than_element: "hỏa",
            summary_10s: "Nhịp 2027 thuận mở hướng mới khi giữ nền chắc chắn.",
          },
          items: [
            {
              relation: "spouse",
              relation_label_vi: "Bạn đời / Người thương",
              slot_index: 1,
              slot_label: "Người thương #1",
              ba_dong_bu_tru: ["Bù đắp ngũ hành nhẹ nhàng.", "Thần số đồng điệu ở nhịp trò chuyện.", "Năm nay cùng giữ nhịp chậm rãi."],
              harmony_score: { harmony_label: "Hòa hợp tốt", harmony_pct: 76, listen_points_count: 1 },
            },
          ],
          sources: [],
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));

    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { apiPersons } = await import("../stores/userDataStore.js");
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: "u_tang7_test" };
      apiPersons.value = [
        { person_key: "self", name: "Tên riêng tự thân", relationship: "self", gender: "nữ", birth_datetime_local: "1990-03-15T08:20", timezone: "Asia/Ho_Chi_Minh" },
        { person_key: "spouse_1", name: "Tên riêng người thương", relationship: "spouse", gender: "nam", birth_datetime_local: "1988-09-20T10:15", timezone: "Asia/Ho_Chi_Minh" },
        { person_key: "child_a", name: "Tên riêng con", relationship: "child", gender: "nữ", birth_datetime_local: "2018-04-02", timezone: "Asia/Ho_Chi_Minh" },
        { person_key: "parent_1", name: "Tên riêng cha", relationship: "parent", gender: "nam", birth_datetime_local: "1962-01-05" },
        { person_key: "colleague_no_birth", name: "Đồng nghiệp thiếu ngày", relationship: "colleague", gender: "nam", birth_datetime_local: "" },
        { person_key: "colleague_1", name: "Tên riêng cộng sự", relationship: "colleague", gender: "male", birth_datetime_local: "1991-11-11T09:00", timezone: "Asia/Ho_Chi_Minh" },
      ];
      a.mount(h);
      await cho();
      await cho();

      const tang7Details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(tang7Details).not.toBeNull();
      expect(tang7Details.hasAttribute("open")).toBe(false);
      expect(tang7Details.querySelector('[data-test="bu-khuyet-tang-7"]')).toBeNull();
      expect(tang7Payloads).toHaveLength(0);

      tang7Details.open = true;
      tang7Details.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();

      expect(tang7Payloads).toHaveLength(1);
      expect(tang7Payloads[0]).toEqual({
        self_profile: {
          birth_datetime_local: "1990-03-15T08:20",
          gender: "nữ",
          timezone: "Asia/Ho_Chi_Minh",
        },
        companions: [
          { relation: "spouse", birth_datetime_local: "1988-09-20T10:15", timezone: "Asia/Ho_Chi_Minh", gender: "nam" },
          { relation: "child", birth_datetime_local: "2018-04-02", timezone: "Asia/Ho_Chi_Minh", gender: "nữ" },
          { relation: "partner", birth_datetime_local: "1991-11-11T09:00", timezone: "Asia/Ho_Chi_Minh", gender: "nam" },
        ],
        timezone: "Asia/Ho_Chi_Minh",
      });
      const serialized = JSON.stringify(tang7Payloads[0]);
      expect(serialized).not.toContain("Tên riêng");

      const card = tang7Details.querySelector('[data-test="bu-khuyet-tang-7"]');
      expect(card.querySelector('[data-test="bkt7-year-cross"]')?.textContent).toContain("Giao thoa Năm Cá Nhân × Lưu Niên");
      expect(card.querySelector('[data-test="bkt7-item-0"]')?.textContent).toContain("Người thương #1");
      expect(card.querySelector("input, textarea")).toBeNull();
      expect(card.textContent.toLowerCase()).not.toMatch(/\bxu\b|bảng giá|thanh toán/);
      expect(localStorage.length).toBe(0);
      expect(sessionStorage.length).toBe(0);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      apiPersons.value = [];
      currentUser.value = null;
      await cho();
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("decisions/0064: chọn concern trên KhayMotCham lưu phi định danh { dilemma: { concern } }, bảo toàn active_dilemma/deadline_hint và không bịa mã cho quyet_dinh", async () => {
    const chip = host.querySelector('[data-test="kmc-concern-suc_khoe"]');
    expect(chip).not.toBeNull();
    chip.click();
    await cho();

    const storedRaw = localStorage.getItem(`${STORAGE_PREFIX}guest`) || "";
    expect(JSON.parse(storedRaw)).toEqual({ dilemma: { concern: "hoi_phuc_nang_luong" } });
    expect(storedRaw).not.toMatch(/Lá mẫu|1990-03-15|1990|08:20|nữ|female|gender|name/i);
    const badge = host.querySelector('[data-test="battu-saved-focus-badge"]');
    expect(badge?.textContent).toContain("✓ Đã ghi nhớ trọng tâm");
    expect(badge?.textContent).toContain("Hồi phục năng lượng");
    expect(badge?.textContent).not.toContain("hoi_phuc_nang_luong");

    // Bảo toàn active_dilemma và deadline_hint đã có trong vòng dilemma khi người dùng đổi chip trên khay đang mở
    const {
      useSoulmateProfile: useFreshSoulmateProfile,
      resetSoulmateStateForTest: resetFreshSoulmate,
    } = await import("../composables/useSoulmateProfile.js");
    const profile = useFreshSoulmateProfile({ isLoggedIn: false });
    await profile.saveLayer("dilemma", {
      concern: "hoi_phuc_nang_luong",
      active_dilemma: "ky_hop_dong",
      deadline_hint: "Q2 2027",
    });
    host.querySelector('[data-test="kmc-concern-tien_bac"]').click();
    await cho();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`) || "{}")).toEqual({
      dilemma: {
        concern: "giu_an_toan_tien",
        active_dilemma: "ky_hop_dong",
        deadline_hint: "Q2 2027",
      },
    });

    // Chip quyet_dinh lưu thẳng concern = "quyet_dinh" (đã có trong CONCERN_ID_SET từ #2249), không tự bịa active_dilemma
    resetFreshSoulmate();
    localStorage.clear();
    host.querySelector('[data-test="kmc-concern-quyet_dinh"]').click();
    await cho();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`) || "{}")).toEqual({
      dilemma: { concern: "quyet_dinh" },
    });
    expect(host.querySelector('[data-test="battu-priority-cards"] .bt-priority-card')?.dataset.concern).toBe("quyet_dinh");
    expect(canhBao, canhBao.join("\n")).toEqual([]);
  });

  it("decisions/0064 (#2249 sync): đọc thẳng 5 mã concern gốc từ panel khác, khóa requireServer khi đăng nhập & giữ note ứng nghiệm", async () => {
    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    localStorage.setItem(
      `${STORAGE_PREFIX}guest`,
      JSON.stringify({ dilemma: { concern: "tinh_cam" } }),
    );
    const { default: BatTuPanelCross } = await import("./BatTuPanel.vue");
    const hCross = document.createElement("div");
    document.body.appendChild(hCross);
    const aCross = createApp(BatTuPanelCross);
    try {
      aCross.mount(hCross);
      await cho();
      const firstCard = hCross.querySelector('[data-test="battu-priority-cards"] .bt-priority-card');
      expect(firstCard?.dataset.concern).toBe("tinh_cam");
      expect(firstCard?.dataset.priority).toBe("top");
      const badge = hCross.querySelector('[data-test="battu-saved-focus-badge"]');
      expect(badge?.textContent).toContain("✓ Đã ghi nhớ trọng tâm");
      expect(badge?.textContent).toContain("Tình cảm");
      expect(hCross.querySelector("section.kmc-tray")).toBeNull();
    } finally {
      aCross.unmount();
      hCross.remove();
    }

    // Khi đã đăng nhập với person.id số và PATCH trả 404/lỗi mạng: requireServer=true, TUYỆT ĐỐI không fallback ghi localStorage
    const prevFetch = globalThis.fetch;
    const layerCalls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/42/layer")) {
        layerCalls.push({ method: opt.method, body: opt.body });
        return {
          ok: false,
          status: 404,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ detail: "Not found" }),
          text: async () => JSON.stringify({ detail: "Not found" }),
        };
      }
      return prevFetch(url, opt);
    }));
    resetFreshSoulmate();
    localStorage.clear();
    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { activePerson } = await import("../stores/userDataStore.js");
    const origUser = currentUser.value;
    const origPerson = activePerson.value;
    const { default: BatTuPanelAuth } = await import("./BatTuPanel.vue");
    const hAuth = document.createElement("div");
    document.body.appendChild(hAuth);
    const aAuth = createApp(BatTuPanelAuth);
    try {
      currentUser.value = { user_id: 99 };
      activePerson.value = {
        ...origPerson,
        id: 42,
        person_key: "p42",
        layers_json: { calibration: { outcome: "dung", note: "Ghi chú cũ cần giữ" } },
      };
      aAuth.mount(hAuth);
      await cho();
      hAuth.querySelector('[data-test="kmc-concern-quyet_dinh"]').click();
      await cho();
      await cho();
      expect(layerCalls.length).toBeGreaterThanOrEqual(1);
      expect(JSON.parse(layerCalls[0].body)).toEqual({
        layer: "dilemma",
        data: { concern: "quyet_dinh" },
      });
      // useSoulmateProfile.saveLayer với requireServer=true tuyệt đối không fallback ghi khóa yi.soulmate.* vào localStorage
      const soulmateKeys = Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX));
      expect(soulmateKeys).toEqual([]);
    } finally {
      currentUser.value = origUser;
      activePerson.value = origPerson;
      aAuth.unmount();
      hAuth.remove();
      globalThis.fetch = prevFetch;
    }

    // Bảo toàn calibration.note khi người dùng bấm phản hồi ứng nghiệm thật trên KhayMotCham (kết quả 200)
    const calLayerCalls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/cross-paradigm/trang-hoi-tu/ung-nghiem")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ status: "ok" }),
          text: async () => JSON.stringify({ status: "ok" }),
        };
      }
      if (s.includes("/api/auth/my/persons/42/layer")) {
        calLayerCalls.push(JSON.parse(opt.body || "{}"));
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ status: "ok", layers: {} }),
          text: async () => JSON.stringify({ status: "ok", layers: {} }),
        };
      }
      return prevFetch(url, opt);
    }));
    resetFreshSoulmate();
    localStorage.clear();
    vi.resetModules();
    const { resetSoulmateStateForTest: resetCal } = await import("../composables/useSoulmateProfile.js");
    const { currentUser: calUser } = await import("../stores/authStore.js");
    const { activePerson: calPerson } = await import("../stores/userDataStore.js");
    resetCal();
    const { default: BatTuPanelCal } = await import("./BatTuPanel.vue");
    const hCal = document.createElement("div");
    document.body.appendChild(hCal);
    const aCal = createApp(BatTuPanelCal);
    try {
      calUser.value = { user_id: 99 };
      calPerson.value = {
        ...origPerson,
        id: 42,
        person_key: "p42",
        layers_json: { calibration: { note: "Ghi chú riêng cần giữ" } },
      };
      aCal.mount(hCal);
      await cho();
      const fbBtn = hCal.querySelector('[data-test="kmc-fb-dung"]');
      expect(fbBtn).not.toBeNull();
      fbBtn.click();
      await cho();
      await cho();
      expect(calLayerCalls).toContainEqual({
        layer: "calibration",
        data: { outcome: "dung" },
      });
    } finally {
      calUser.value = origUser;
      calPerson.value = origPerson;
      aCal.unmount();
      hCal.remove();
      resetCal();
      localStorage.clear();
      globalThis.fetch = prevFetch;
    }
  });

  it("decisions/0064: remount (F5) ưu tiên thẳng priorityCards & TongVan2027Card theo concern đã lưu, hiện 'Đã ghi nhớ trọng tâm' và ẩn KhayMotCham", async () => {
    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    localStorage.setItem(
      `${STORAGE_PREFIX}guest`,
      JSON.stringify({ dilemma: { concern: "giu_an_toan_tien" } }),
    );
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      a.mount(h);
      await cho();

      const firstCard = h.querySelector('[data-test="battu-priority-cards"] .bt-priority-card');
      expect(firstCard?.dataset.concern).toBe("tien_bac");
      expect(firstCard?.dataset.priority).toBe("top");

      const badge = h.querySelector('[data-test="battu-saved-focus-badge"]');
      expect(badge?.textContent).toContain("✓ Đã ghi nhớ trọng tâm");
      expect(badge?.textContent).toContain("Giữ an toàn tiền");
      expect(badge?.textContent).not.toContain("giu_an_toan_tien");
      expect(h.querySelector("section.kmc-tray")).toBeNull();

      const tvDetails = h.querySelector('[data-test="tong-van-2027"] details');
      if (tvDetails) {
        tvDetails.open = true;
        tvDetails.dispatchEvent(new Event("toggle"));
        await cho();
      }
      expect(h.querySelector('[data-test="tv27-focus-bar"]')?.textContent).toContain("Tiền bạc");
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      a.unmount();
      h.remove();
    }
  });

  it("decisions/0064: đã có phản hồi ứng nghiệm thì ẩn khối hỏi lại ứng nghiệm trên KhayMotCham", async () => {
    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    localStorage.setItem(
      `${STORAGE_PREFIX}guest`,
      JSON.stringify({ calibration: { outcome: "dung" } }),
    );
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    try {
      a.mount(h);
      await cho();
      expect(h.querySelector("section.kmc-tray")).not.toBeNull();
      expect(h.querySelector('[data-test="kmc-step-concern"]')).not.toBeNull();
      expect(h.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();
    } finally {
      a.unmount();
      h.remove();
    }
  });

  it("decisions/0064: nhãn ngăn Tầng 7 hiển thị 'Đã kết nối X hồ sơ' khi có companions và vẫn 0 POST khi đóng", async () => {
    const prevFetch = globalThis.fetch;
    let tang7PostCount = 0;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7PostCount += 1;
      }
      return prevFetch(url, opt);
    }));

    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { apiPersons } = await import("../stores/userDataStore.js");
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: "u_tang7_count_test" };
      apiPersons.value = [
        { person_key: "self", relationship: "self", gender: "nữ", birth_datetime_local: "1990-03-15T08:20" },
        { person_key: "spouse_1", relationship: "spouse", gender: "nam", birth_datetime_local: "1988-09-20T10:15" },
        { person_key: "child_1", relationship: "child", gender: "nữ", birth_datetime_local: "2018-04-02" },
        { person_key: "parent_1", relationship: "parent", gender: "nam", birth_datetime_local: "1962-01-05" },
        { person_key: "colleague_no_date", relationship: "colleague", gender: "nam", birth_datetime_local: "" },
      ];
      a.mount(h);
      await cho();
      await cho();

      const tang7Details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(tang7Details).not.toBeNull();
      expect(tang7Details.hasAttribute("open")).toBe(false);
      expect(tang7Details.querySelector("summary")?.textContent?.trim()).toBe(
        "Người thương, Con cái & Cộng sự (Đã kết nối 2 hồ sơ · Tầng 7)",
      );
      expect(tang7Details.querySelector('[data-test="bu-khuyet-tang-7"]')).toBeNull();
      expect(tang7PostCount).toBe(0);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      apiPersons.value = [];
      currentUser.value = null;
      await cho();
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("decisions/0064: khách chọn tỉnh sinh trên KhayMotCham lưu location.birth_place bảo toàn living_city và giữ hasSavedProvince sau F5", async () => {
    const {
      resetSoulmateStateForTest: resetFreshSoulmate,
      useSoulmateProfile: useFreshSoulmateProfile,
    } = await import("../composables/useSoulmateProfile.js");

    // 1. Khách chưa có living_city -> lưu { location: { birth_place: "Huế" } }
    const selectFresh = host.querySelector('[data-test="kmc-province-select"]');
    expect(selectFresh).not.toBeNull();
    selectFresh.value = "Thừa Thiên Huế";
    selectFresh.dispatchEvent(new Event("change"));
    await cho();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`) || "{}")).toEqual({
      location: { birth_place: "Thừa Thiên Huế" },
    });

    // 2. Khách đã có living_city -> đổi birth_place vẫn bảo toàn living_city
    const profile = useFreshSoulmateProfile({ isLoggedIn: false });
    await profile.saveLayer("location", { living_city: "Hồ Chí Minh" });
    selectFresh.value = "Đà Nẵng";
    selectFresh.dispatchEvent(new Event("change"));
    await cho();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`) || "{}")).toEqual({
      location: { living_city: "Hồ Chí Minh", birth_place: "Đà Nẵng" },
    });

    // 3. Xóa lựa chọn rỗng không được ghi đè mất location.birth_place cũ
    selectFresh.value = "";
    selectFresh.dispatchEvent(new Event("change"));
    await cho();
    expect(JSON.parse(localStorage.getItem(`${STORAGE_PREFIX}guest`) || "{}")).toEqual({
      location: { living_city: "Hồ Chí Minh", birth_place: "Đà Nẵng" },
    });

    // 4. Remount (F5) với calibration + location đã lưu (selectedBirthProvince reset về "")
    //    -> KhayMotCham đọc lại Đà Nẵng, và khi vừa chọn concern (khayConcernTouchedInSession=true)
    //    -> hasSavedProvince=true làm ẩn hẳn khay vì đủ cả 3 mục.
    resetFreshSoulmate();
    localStorage.removeItem("yi.mot-cham.v1:self");
    localStorage.setItem(
      `${STORAGE_PREFIX}guest`,
      JSON.stringify({
        location: { living_city: "Hồ Chí Minh", birth_place: "Đà Nẵng" },
        calibration: { outcome: "dung" },
      }),
    );
    const { default: BatTuPanelF5 } = await import("./BatTuPanel.vue");
    const hF5 = document.createElement("div");
    document.body.appendChild(hF5);
    const aF5 = createApp(BatTuPanelF5);
    aF5.config.warnHandler = (msg) => canhBao.push(msg);
    aF5.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      aF5.mount(hF5);
      await cho();
      const selectF5 = hF5.querySelector('[data-test="kmc-province-select"]');
      expect(selectF5).not.toBeNull();
      expect(selectF5.value).toBe("Đà Nẵng");
      expect(hF5.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();

      hF5.querySelector('[data-test="kmc-concern-suc_khoe"]').click();
      await cho();
      expect(hF5.querySelector("section.kmc-tray")).toBeNull();
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      aF5.unmount();
      hF5.remove();
    }

    // 5. Remount (F5) đủ cả 3 mục dilemma + location + calibration -> ẩn ngay từ đầu
    resetFreshSoulmate();
    localStorage.setItem(
      `${STORAGE_PREFIX}guest`,
      JSON.stringify({
        dilemma: { concern: "giu_an_toan_tien" },
        location: { living_city: "Hồ Chí Minh", birth_place: "Đà Nẵng" },
        calibration: { outcome: "dung" },
      }),
    );
    const { default: BatTuPanelAll3 } = await import("./BatTuPanel.vue");
    const hAll3 = document.createElement("div");
    document.body.appendChild(hAll3);
    const aAll3 = createApp(BatTuPanelAll3);
    try {
      aAll3.mount(hAll3);
      await cho();
      expect(hAll3.querySelector("section.kmc-tray")).toBeNull();
    } finally {
      aAll3.unmount();
      hAll3.remove();
    }
  });

  it("decisions/0064: đã đăng nhập (id: 42) + PATCH /layer trả 404 thì 0 khóa STORAGE_PREFIX và 0 khóa yi.mot-cham.v1: trong localStorage", async () => {
    const prevFetch = globalThis.fetch;
    const layerCalls = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.includes("/api/auth/my/persons/42/layer")) {
        layerCalls.push(JSON.parse(opt.body || "{}"));
        return {
          ok: false,
          status: 404,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ detail: "Not found" }),
          text: async () => JSON.stringify({ detail: "Not found" }),
        };
      }
      return prevFetch(url, opt);
    }));

    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    localStorage.clear();
    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { activePerson } = await import("../stores/userDataStore.js");
    const origUser = currentUser.value;
    const origPerson = activePerson.value;
    const { default: BatTuPanelAuth } = await import("./BatTuPanel.vue");
    const hAuth = document.createElement("div");
    document.body.appendChild(hAuth);
    const aAuth = createApp(BatTuPanelAuth);
    aAuth.config.warnHandler = (msg) => canhBao.push(msg);
    aAuth.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: 99 };
      activePerson.value = {
        ...origPerson,
        id: 42,
        person_key: "p42",
        layers_json: { location: { living_city: "Hồ Chí Minh" } },
      };
      aAuth.mount(hAuth);
      await cho();

      hAuth.querySelector('[data-test="kmc-concern-quyet_dinh"]').click();
      await cho();
      const select = hAuth.querySelector('[data-test="kmc-province-select"]');
      select.value = "Đà Nẵng";
      select.dispatchEvent(new Event("change"));
      await cho();

      expect(layerCalls).toContainEqual({
        layer: "dilemma",
        data: { concern: "quyet_dinh" },
      });
      expect(layerCalls).toContainEqual({
        layer: "location",
        data: { living_city: "Hồ Chí Minh", birth_place: "Đà Nẵng" },
      });
      expect(Object.keys(localStorage).filter((k) => k.startsWith(STORAGE_PREFIX))).toEqual([]);
      expect(Object.keys(localStorage).filter((k) => k.startsWith("yi.mot-cham.v1:"))).toEqual([]);
      expect(hAuth.querySelector('[data-test="battu-khay-save-notice"]')?.textContent?.trim()).toBe(
        "Chưa lưu được lựa chọn vào hồ sơ lúc này, bạn thử lại sau nhé.",
      );
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      currentUser.value = origUser;
      activePerson.value = origPerson;
      aAuth.unmount();
      hAuth.remove();
      localStorage.clear();
      globalThis.fetch = prevFetch;
    }
  });

  it("hồi quy #2241 (P1): mở ngăn Tầng 7 rồi bấm '✕ Luận lại' hoặc đổi activePerson thì đóng lại, 0 mount & 0 POST", async () => {
    const prevFetch = globalThis.fetch;
    let tang7PostCount = 0;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7PostCount += 1;
        const body = {
          method_id: "bu_khuyet_tang_7_v1",
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          self_year_cross: null,
          items: [],
          sources: [],
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));

    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { activePerson, apiPersons } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: "u_tang7_reset_test" };
      apiPersons.value = [
        { person_key: "self", relationship: "self", gender: "nữ", birth_datetime_local: "1990-03-15T08:20" },
        { person_key: "spouse_1", relationship: "spouse", gender: "nam", birth_datetime_local: "1988-09-20T10:15" },
      ];
      a.mount(h);
      await cho();
      await cho();

      // 1. Mở ngăn Tầng 7 -> mount 1 card, gọi POST lần 1
      let details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(details).not.toBeNull();
      expect(details.hasAttribute("open")).toBe(false);
      details.open = true;
      details.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(details.querySelector('[data-test="bu-khuyet-tang-7"]')).not.toBeNull();
      expect(tang7PostCount).toBe(1);

      // 2. Bấm '✕ Luận lại' (reset()) -> sau khi luận lại, ngăn Tầng 7 phải đóng, 0 mount & 0 POST mới
      const resetBtn = [...h.querySelectorAll("button.secondary-btn")].find((b) => b.textContent.includes("Luận lại"));
      expect(resetBtn).toBeTruthy();
      resetBtn.click();
      await cho();
      expect(h.querySelector('[data-test="battu-tang7-details"]')).toBeNull();

      h.querySelector("button.apply-btn").click();
      await cho();
      await cho();
      details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(details).not.toBeNull();
      expect(details.hasAttribute("open")).toBe(false);
      expect(details.querySelector('[data-test="bu-khuyet-tang-7"]')).toBeNull();
      expect(tang7PostCount).toBe(1);

      // 3. Mở lại ngăn Tầng 7 (POST lần 2), rồi đổi activePerson -> ngăn mới phải đóng, 0 mount & 0 POST mới
      details.open = true;
      details.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(tang7PostCount).toBe(2);

      activePerson.value = {
        person_key: "other_person",
        relationship: "self",
        display_name: "Người khác",
        birth_datetime_local: "1992-07-10T09:00",
        gender: "nam",
      };
      await cho();
      await cho();
      details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(details).not.toBeNull();
      expect(details.hasAttribute("open")).toBe(false);
      expect(details.querySelector('[data-test="bu-khuyet-tang-7"]')).toBeNull();
      expect(tang7PostCount).toBe(2);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      activePerson.value = origPerson;
      apiPersons.value = [];
      currentUser.value = null;
      await cho();
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hồi quy #2241 (P2): siết TANG7_DATE_RE chặn rác sau ngày/ngày sai và tái dùng resolvePersonTimezone cho 1943–1975", async () => {
    const prevFetch = globalThis.fetch;
    const tang7Payloads = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7Payloads.push(JSON.parse(opt.body || "{}"));
        const body = {
          method_id: "bu_khuyet_tang_7_v1",
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          self_year_cross: null,
          items: [],
          sources: [],
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));

    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { apiPersons } = await import("../stores/userDataStore.js");
    const { nhoMui } = await import("../lib/dongHo.js");
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      nhoMui("1970-06-15T08:30", "Etc/GMT-8");
      currentUser.value = { user_id: "u_tang7_date_tz_test" };
      apiPersons.value = [
        { person_key: "self", relationship: "self", gender: "nữ", birth_datetime_local: "1990-03-15T08:20" },
        { person_key: "bad_trailing", relationship: "child", gender: "nữ", birth_datetime_local: "2018-04-02abc" },
        { person_key: "bad_calendar", relationship: "child", gender: "nam", birth_datetime_local: "2018-02-31" },
        { person_key: "bad_hour", relationship: "partner", gender: "nam", birth_datetime_local: "1991-11-11T25:00" },
        { person_key: "bad_dt_tail", relationship: "partner", gender: "nam", birth_datetime_local: "1991-11-11T09:00xyz" },
        { person_key: "ok_space_offset", relationship: "spouse", gender: "nam", birth_datetime_local: "1988-09-20 10:15:30+07:00", timezone: "   " },
        { person_key: "ok_1970", relationship: "partner", gender: "nam", birth_datetime_local: "1970-06-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
        { person_key: "ok_foreign", relationship: "child", gender: "nữ", birth_datetime_local: "2018-04-02", timezone: "Asia/Tokyo" },
      ];
      a.mount(h);
      await cho();
      await cho();

      const details = h.querySelector('[data-test="battu-tang7-details"]');
      expect(details.querySelector("summary")?.textContent?.trim()).toBe(
        "Người thương, Con cái & Cộng sự (Đã kết nối 3 hồ sơ · Tầng 7)",
      );
      details.open = true;
      details.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();

      expect(tang7Payloads).toHaveLength(1);
      expect(tang7Payloads[0].companions).toEqual([
        { relation: "spouse", birth_datetime_local: "1988-09-20 10:15:30+07:00", timezone: "Asia/Ho_Chi_Minh", gender: "nam" },
        { relation: "partner", birth_datetime_local: "1970-06-15T08:30", timezone: "Etc/GMT-8", gender: "nam" },
        { relation: "child", birth_datetime_local: "2018-04-02", timezone: "Asia/Tokyo", gender: "nữ" },
      ]);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      nhoMui("1970-06-15T08:30", undefined);
      apiPersons.value = [];
      currentUser.value = null;
      await cho();
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hồi quy #2255 (P2): kiểm { ok: false, status } từ saveLayer trên cả dilemma/location/calibration và báo lỗi nhẹ tiếng Việt", async () => {
    const prevFetch = globalThis.fetch;
    let nextLayerStatus = 401;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/cross-paradigm/trang-hoi-tu/ung-nghiem")) {
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => ({ status: "ok" }),
          text: async () => JSON.stringify({ status: "ok" }),
        };
      }
      if (s.includes("/api/auth/my/persons/42/layer")) {
        const st = nextLayerStatus;
        return {
          ok: st >= 200 && st < 300,
          status: st,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => (st >= 200 && st < 300 ? { status: "ok", layers: {} } : { detail: "err" }),
          text: async () => "{}",
        };
      }
      return prevFetch(url, opt);
    }));

    const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
    resetFreshSoulmate();
    localStorage.clear();
    vi.resetModules();
    const { resetSoulmateStateForTest: resetMod } = await import("../composables/useSoulmateProfile.js");
    const { currentUser } = await import("../stores/authStore.js");
    const { activePerson } = await import("../stores/userDataStore.js");
    resetMod();
    const origUser = currentUser.value;
    const origPerson = activePerson.value;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: 99 };
      activePerson.value = { ...origPerson, id: 42, person_key: "p42", layers_json: {} };
      a.mount(h);
      await cho();

      // 1. dilemma -> 401
      nextLayerStatus = 401;
      h.querySelector('[data-test="kmc-concern-suc_khoe"]').click();
      await cho();
      const notice401 = h.querySelector('[data-test="battu-khay-save-notice"]');
      expect(notice401?.getAttribute("role")).toBe("status");
      expect(notice401?.getAttribute("aria-live")).toBe("polite");
      expect(notice401?.textContent?.trim()).toBe("Bạn cần đăng nhập lại để lưu lựa chọn vào hồ sơ.");

      // 2. location -> 500
      nextLayerStatus = 500;
      const select = h.querySelector('[data-test="kmc-province-select"]');
      select.value = "Đà Nẵng";
      select.dispatchEvent(new Event("change"));
      await cho();
      expect(h.querySelector('[data-test="battu-khay-save-notice"]')?.textContent?.trim()).toBe(
        "Chưa lưu được lựa chọn vào hồ sơ lúc này, bạn thử lại sau nhé.",
      );

      // 3. calibration -> 500
      nextLayerStatus = 500;
      h.querySelector('[data-test="kmc-fb-dung"]').click();
      await cho();
      await cho();
      expect(h.querySelector('[data-test="battu-khay-save-notice"]')?.textContent?.trim()).toBe(
        "Chưa lưu được lựa chọn vào hồ sơ lúc này, bạn thử lại sau nhé.",
      );

      // 4. Lưu lại thành công -> ẩn thông báo lỗi
      nextLayerStatus = 200;
      h.querySelector('[data-test="kmc-concern-tien_bac"]').click();
      await cho();
      expect(h.querySelector('[data-test="battu-khay-save-notice"]')).toBeNull();
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      currentUser.value = origUser;
      activePerson.value = origPerson;
      a.unmount();
      h.remove();
      resetMod();
      localStorage.clear();
      globalThis.fetch = prevFetch;
    }
  });

  it("tự nạp nền luan_sau_0069 và đưa đúng 1 BatTuDeepCausalCard lên mặt tiền trước TamSuSauTheCard & 2 ngăn học thuật (decisions/0069)", async () => {
    const caiToi = host.querySelector('[data-test="battu-cai-toi-2027"]');
    const slot = caiToi?.querySelector('[data-test="battu-deep-causal-slot"]');
    const tsCard = caiToi?.querySelector('[data-test="tam-su-6-the"]');
    const drawer1 = host.querySelector('[data-test="battu-academic-drawer-1"]');
    const drawer2 = host.querySelector('[data-test="battu-academic-drawer-2"]');
    const allCards = host.querySelectorAll('[data-test="btdc-card"]');

    expect(slot).not.toBeNull();
    expect(allCards).toHaveLength(1);
    const card = slot.querySelector('[data-test="btdc-card"]');
    expect(card).toBe(allCards[0]);
    expect(slot.compareDocumentPosition(tsCard) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(slot.compareDocumentPosition(drawer1) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(slot.compareDocumentPosition(drawer2) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();

    const luanSau = MAU.luan_giai.luan_sau_0069;
    expect(card.textContent).toContain(luanSau.hinh_tuong_doi_song);
    expect(card.querySelectorAll("li[data-step]")).toHaveLength(luanSau.mach_nhan_qua.length);
    for (const step of luanSau.mach_nhan_qua) {
      expect(card.textContent).toContain(step.noi_dung);
    }
    expect(card.textContent).toContain(String(luanSau.diem_roi_2027.reference_year));
    expect(card.textContent).toContain(luanSau.diem_roi_2027.can_chi_nam);
    expect(card.textContent).toContain(luanSau.diem_roi_2027.dai_van_label);
    expect(card.textContent).not.toContain("Đại vận: Chưa");
    expect(card.querySelector('[data-test="btdc-sources"]')?.hasAttribute("open")).toBe(false);
    expect(card.textContent).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);
    expect(card.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(card.textContent).not.toMatch(/undefined|NaN|\[object Object\]|0069-v1/);
    expect(card.textContent).not.toMatch(/(?<![\p{L}\p{N}])(?:xu|chat)(?![\p{L}\p{N}])|bảng giá|thanh toán/iu);
    expect(canhBao, canhBao.join("\n")).toEqual([]);

    const prevFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/bat-tu/luan-giai")) {
        const body = { luan_giai: { ...MAU.luan_giai, luan_sau_0069: null } };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      a.mount(h);
      await cho();
      expect(h.querySelector(".lg-h")).not.toBeNull();
      expect(h.querySelector('[data-test="battu-deep-causal-slot"]')).toBeNull();
      expect(h.querySelector('[data-test="btdc-card"]')).toBeNull();
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("ẩn slot rỗng khi luan_sau_0069 chỉ có chuỗi trống/chữ Hán hoặc mảng bước rỗng (decisions/0069)", async () => {
    const prevFetch = globalThis.fetch;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const emptyVariants = [
      { hinh_tuong_doi_song: "   ", mach_nhan_qua: [{ buoc: 1, nhan: "Gốc khí", noi_dung: "   " }] },
      { hinh_tuong_doi_song: "漢 ** ()", mach_nhan_qua: [] },
      [],
      "chuỗi không hợp lệ",
    ];
    try {
      for (const bad of emptyVariants) {
        vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
          if (String(url).endsWith("/api/bat-tu/luan-giai")) {
            const body = { luan_giai: { ...MAU.luan_giai, luan_sau_0069: bad } };
            return {
              ok: true,
              status: 200,
              headers: new Headers({ "content-type": "application/json" }),
              json: async () => body,
              text: async () => JSON.stringify(body),
            };
          }
          return prevFetch(url, opt);
        }));
        const h = document.createElement("div");
        document.body.appendChild(h);
        const a = createApp(BatTuPanelFresh);
        a.config.warnHandler = (msg) => canhBao.push(msg);
        a.config.errorHandler = (err) => canhBao.push(String(err));
        try {
          a.mount(h);
          await cho();
          expect(h.querySelector(".lg-h")).not.toBeNull();
          expect(h.querySelector('[data-test="battu-deep-causal-slot"]')).toBeNull();
          expect(h.querySelector('[data-test="btdc-card"]')).toBeNull();
          expect(canhBao, canhBao.join("\n")).toEqual([]);
        } finally {
          a.unmount();
          h.remove();
        }
      }
    } finally {
      globalThis.fetch = prevFetch;
    }
  });

  it("tự nạp nền lỗi 500 ở chế độ silent không báo đỏ, không dựng khung rỗng và giữ nút .lg-trigger-btn để thử lại (decisions/0069)", async () => {
    const prevFetch = globalThis.fetch;
    let shouldFail = true;
    let lgCalls = 0;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/bat-tu/luan-giai")) {
        lgCalls += 1;
        if (shouldFail) {
          const errBody = { detail: "Tạm bận máy chủ" };
          return {
            ok: false,
            status: 500,
            headers: new Headers({ "content-type": "application/json" }),
            json: async () => errBody,
            text: async () => JSON.stringify(errBody),
          };
        }
        const okBody = { luan_giai: MAU.luan_giai };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => okBody,
          text: async () => JSON.stringify(okBody),
        };
      }
      return prevFetch(url, opt);
    }));
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      a.mount(h);
      await cho();
      expect(lgCalls).toBe(1);
      expect(h.querySelector('[data-test="battu-deep-causal-slot"]')).toBeNull();
      expect(h.querySelector('[data-test="btdc-card"]')).toBeNull();
      expect(h.querySelector(".luan-giai-trigger .status-message.error")).toBeNull();
      const btn = h.querySelector(".lg-trigger-btn");
      expect(btn).not.toBeNull();
      expect(btn.disabled).toBe(false);

      // Thử lại thủ công khi máy chủ hồi phục
      shouldFail = false;
      btn.click();
      await cho();
      expect(lgCalls).toBe(2);
      expect(h.querySelectorAll('[data-test="btdc-card"]')).toHaveLength(1);
      expect(h.querySelector('[data-test="battu-deep-causal-slot"]')).not.toBeNull();
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("luanGiaiSeq chặn ghi đè khi đổi activePerson hoặc bấm Luận lại trong lúc request đang bay (decisions/0069)", async () => {
    app?.unmount();
    host?.remove();
    app = null;
    host = null;

    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const prevFetch = globalThis.fetch;
    const pendingResolvers = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/bat-tu/luan-giai")) {
        return await new Promise((resolve) => {
          pendingResolvers.push({
            body: JSON.parse(opt.body || "{}"),
            signal: opt.signal,
            resolve: (payload, ok = true, status = 200) => {
              resolve({
                ok,
                status,
                headers: new Headers({ "content-type": "application/json" }),
                json: async () => payload,
                text: async () => JSON.stringify(payload),
              });
            },
          });
        });
      }
      return prevFetch(url, opt);
    }));
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      a.mount(h);
      await cho();
      expect(pendingResolvers).toHaveLength(1);
      expect(pendingResolvers[0].body.birth_datetime_local).toBe("1990-03-15T08:20");
      expect(pendingResolvers[0].signal).toBeTruthy();
      expect(pendingResolvers[0].signal.aborted).toBe(false);

      // 1. Đổi activePerson khi request #1 đang bay -> AbortController hủy request cũ và response cũ không ghi đè
      activePerson.value = {
        ...origPerson,
        person_key: "other-0069",
        birth_datetime_local: "1992-07-10T09:15",
        gender: "nam",
      };
      await cho();
      expect(pendingResolvers[0].signal.aborted).toBe(true);
      expect(pendingResolvers).toHaveLength(2);
      expect(pendingResolvers[1].body.birth_datetime_local).toBe("1992-07-10T09:15");
      expect(pendingResolvers[1].signal.aborted).toBe(false);

      // Resolve request mới trước với luan_sau khác
      const newMetaphor = "Dòng suối mùa thu của hồ sơ mới giữ nhịp ổn định.";
      pendingResolvers[1].resolve({
        luan_giai: {
          ...MAU.luan_giai,
          luan_sau_0069: { ...MAU.luan_giai.luan_sau_0069, hinh_tuong_doi_song: newMetaphor },
        },
      });
      await cho();
      expect(h.querySelector('[data-test="btdc-metaphor"]')?.textContent).toContain(newMetaphor);

      // Resolve request cũ (người 1) sau -> bị chặn bởi luanGiaiSeq!
      pendingResolvers[0].resolve({
        luan_giai: {
          ...MAU.luan_giai,
          luan_sau_0069: {
            ...MAU.luan_giai.luan_sau_0069,
            hinh_tuong_doi_song: "DỮ LIỆU CŨ KHÔNG ĐƯỢC GHI ĐÈ",
          },
        },
      });
      await cho();
      expect(h.querySelector('[data-test="btdc-metaphor"]')?.textContent).toContain(newMetaphor);
      expect(h.textContent).not.toContain("DỮ LIỆU CŨ KHÔNG ĐƯỢC GHI ĐÈ");

      // 2. Bấm Luận lại (reset()) trong lúc request #3 đang bay -> AbortController hủy request và response cũ không tái dựng thẻ
      const resetBtn = [...h.querySelectorAll("button")].find((b) => b.textContent.includes("Luận lại"));
      resetBtn?.click();
      await cho();
      const castBtn = [...h.querySelectorAll("button")].find((b) => b.textContent.includes("Luận Bát Tự + Hà Lạc"));
      expect(castBtn).toBeTruthy();
      castBtn.click();
      await cho();
      expect(pendingResolvers).toHaveLength(3);
      expect(pendingResolvers[2].signal.aborted).toBe(false);

      const resetBtn2 = [...h.querySelectorAll("button")].find((b) => b.textContent.includes("Luận lại"));
      resetBtn2?.click();
      await cho();
      expect(pendingResolvers[2].signal.aborted).toBe(true);
      pendingResolvers[2].resolve({
        luan_giai: {
          ...MAU.luan_giai,
          luan_sau_0069: {
            ...MAU.luan_giai.luan_sau_0069,
            hinh_tuong_doi_song: "SAU RESET KHÔNG ĐƯỢC HIỆN LẠI",
          },
        },
      });
      await cho();
      expect(h.querySelector('[data-test="battu-deep-causal-slot"]')).toBeNull();
      expect(h.querySelector('[data-test="btdc-card"]')).toBeNull();
      expect(h.textContent).not.toContain("SAU RESET KHÔNG ĐƯỢC HIỆN LẠI");
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      activePerson.value = origPerson;
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("hasCausalText chấp nhận number hữu hạn (2027) và loại NaN/Infinity (decisions/0069)", async () => {
    const prevFetch = globalThis.fetch;
    const mountWithMetaphor = async (val) => {
      vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
        if (String(url).endsWith("/api/bat-tu/luan-giai")) {
          const payload = {
            luan_giai: {
              ...MAU.luan_giai,
              luan_sau_0069: {
                hinh_tuong_doi_song: val,
                mach_nhan_qua: [],
              },
            },
          };
          return {
            ok: true,
            status: 200,
            headers: new Headers({ "content-type": "application/json" }),
            json: async () => payload,
            text: async () => JSON.stringify(payload),
          };
        }
        return prevFetch(url, opt);
      }));
      const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
      const h = document.createElement("div");
      document.body.appendChild(h);
      const a = createApp(BatTuPanelFresh);
      a.config.warnHandler = (msg) => canhBao.push(msg);
      a.config.errorHandler = (err) => canhBao.push(String(err));
      try {
        a.mount(h);
        await cho();
        return {
          hasSlot: Boolean(h.querySelector('[data-test="battu-deep-causal-slot"]')),
          metaphorText: h.querySelector('[data-test="btdc-metaphor"]')?.textContent || "",
        };
      } finally {
        a.unmount();
        h.remove();
      }
    };
    try {
      const okNum = await mountWithMetaphor(2027);
      expect(okNum.hasSlot).toBe(true);
      expect(okNum.metaphorText).toContain("2027");
      const badNaN = await mountWithMetaphor(Number.NaN);
      expect(badNaN.hasSlot).toBe(false);
      const badInf = await mountWithMetaphor(Number.POSITIVE_INFINITY);
      expect(badInf.hasSlot).toBe(false);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      globalThis.fetch = prevFetch;
    }
  });

  it("nút Tải Báo Mệnh PDF (Ca 409): ẩn khi chưa có lá số, tải đúng payload phi định danh, revokeObjectURL, xử lý 422/500 và chặn race khi đổi hồ sơ", async () => {
    const prevFetch = globalThis.fetch;
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    const origCreateElement = document.createElement.bind(document);
    const pdfCalls = [];
    let pdfResponder = null;
    const createObjectURL = vi.fn(() => "blob:mock-bao-menh");
    const revokeObjectURL = vi.fn();
    URL.createObjectURL = createObjectURL;
    URL.revokeObjectURL = revokeObjectURL;

    const downloadedAnchors = [];
    const createElementSpy = vi.spyOn(document, "createElement").mockImplementation((tag, opts) => {
      const el = origCreateElement(tag, opts);
      if (String(tag).toLowerCase() === "a") {
        vi.spyOn(el, "click").mockImplementation(() => {
          downloadedAnchors.push({ href: el.href, download: el.download, rel: el.rel, inDom: el.isConnected });
        });
      }
      return el;
    });

    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/bat-tu/bao-menh-pdf")) {
        const entry = {
          url: String(url),
          body: JSON.parse(opt.body || "{}"),
          signal: opt.signal,
        };
        pdfCalls.push(entry);
        return pdfResponder(entry);
      }
      return prevFetch(url, opt);
    }));

    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
      const flush = async () => {
        for (let i = 0; i < 8; i += 1) {
          await Promise.resolve();
          await nextTick();
        }
      };

      // 1. Khi mới mount, lá số đã có sẵn -> nút hiện; bấm reset() -> nút ẩn hoàn toàn
      a.mount(h);
      await flush();
      let btn = h.querySelector('[data-test="battu-bao-menh-pdf-btn"]');
      expect(btn).not.toBeNull();
      expect(btn.textContent).toContain("Tải Báo Mệnh PDF");

      const resetBtn = [...h.querySelectorAll("button.secondary-btn")].find((b) => b.textContent.includes("Luận lại"));
      resetBtn?.click();
      await flush();
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-btn"]')).toBeNull();

      // Lập lại lá số -> nút hiện trở lại
      h.querySelector("button.apply-btn").click();
      await flush();
      btn = h.querySelector('[data-test="battu-bao-menh-pdf-btn"]');
      expect(btn).not.toBeNull();

      // 2. Tải thành công: kiểm disabled khi đang tải, đúng payload (không có birth_province/birth_longitude), filename phi định danh & revokeObjectURL
      let resolveSuccess;
      pdfResponder = () => new Promise((resolve) => {
        resolveSuccess = () => resolve({
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/pdf" }),
          blob: async () => new Blob(["%PDF-1.4 mock"], { type: "application/pdf" }),
        });
      });

      btn.click();
      await flush();
      expect(btn.disabled).toBe(true);
      expect(pdfCalls).toHaveLength(1);
      expect(pdfCalls[0].body).toEqual({
        birth_datetime_local: "1990-03-15T08:20",
        timezone: "Asia/Ho_Chi_Minh",
        gender: "nữ",
      });
      expect(pdfCalls[0].body).not.toHaveProperty("birth_province");
      expect(pdfCalls[0].body).not.toHaveProperty("birth_longitude");

      resolveSuccess();
      await flush();
      expect(btn.disabled).toBe(false);
      expect(createObjectURL).toHaveBeenCalledTimes(1);
      expect(downloadedAnchors).toHaveLength(1);
      expect(downloadedAnchors[0].download).toBe("bao-menh-bat-tu.pdf");
      expect(downloadedAnchors[0].download).not.toMatch(/1990|03|15|08|20|Lá mẫu/i);
      expect(downloadedAnchors[0].href).toBe("blob:mock-bao-menh");
      expect(downloadedAnchors[0].inDom).toBe(true);
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-error"]')).toBeNull();

      // Chạy hẹn giờ thu hồi object URL -> revokeObjectURL được gọi đúng URL
      vi.advanceTimersByTime(1000);
      expect(revokeObjectURL).toHaveBeenCalledWith("blob:mock-bao-menh");

      // 3. Lỗi 422 -> hiện câu tiếng Việt sạch, không gọi createObjectURL, nút hết disabled
      pdfResponder = async () => ({
        ok: false,
        status: 422,
        headers: new Headers({ "content-type": "application/json" }),
        text: async () => '{"detail":"Ngày giờ sinh hoặc tham số không hợp lệ."}',
      });
      btn.click();
      await flush();
      expect(btn.disabled).toBe(false);
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-error"]')?.textContent?.trim()).toBe(
        "Ngày giờ sinh hoặc tham số không hợp lệ.",
      );
      expect(createObjectURL).toHaveBeenCalledTimes(1);

      // 4. Lỗi 500 -> hiện thông báo thân thiện, không lộ traceback
      pdfResponder = async () => ({
        ok: false,
        status: 500,
        headers: new Headers({ "content-type": "application/json" }),
        text: async () => '{"detail":"Traceback secret"}',
      });
      btn.click();
      await flush();
      expect(btn.disabled).toBe(false);
      const err500 = h.querySelector('[data-test="battu-bao-menh-pdf-error"]')?.textContent?.trim() || "";
      expect(err500).toContain("Máy chủ đang bận");
      expect(err500).not.toMatch(/Traceback|secret|HTTP 500/i);
      expect(createObjectURL).toHaveBeenCalledTimes(1);

      // 5. Đổi activePerson trong lúc request PDF đang bay -> abort + reset lỗi + chặn blob cũ kích hoạt tải
      let resolveStale;
      pdfResponder = () => new Promise((resolve) => {
        resolveStale = () => resolve({
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/pdf" }),
          blob: async () => new Blob(["%PDF-1.4 stale"], { type: "application/pdf" }),
        });
      });
      btn.click();
      await flush();
      expect(pdfCalls).toHaveLength(4);
      expect(pdfCalls[3].signal.aborted).toBe(false);

      activePerson.value = {
        person_key: "person_pdf_2",
        relationship: "self",
        display_name: "Người hai",
        birth_datetime_local: "1992-07-10T09:15",
        gender: "nam",
      };
      await flush();
      expect(pdfCalls[3].signal.aborted).toBe(true);
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-error"]')).toBeNull();
      const newBtn = h.querySelector('[data-test="battu-bao-menh-pdf-btn"]');
      expect(newBtn?.disabled).toBe(false);

      resolveStale();
      await flush();
      expect(createObjectURL).toHaveBeenCalledTimes(1);
      expect(downloadedAnchors).toHaveLength(1);
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      vi.useRealTimers();
      createElementSpy.mockRestore();
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
      activePerson.value = origPerson;
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("chú thích trung thực nơi sinh cho Báo Mệnh PDF + hủy tải khi reset()/unmount() (Ca 409 V2)", async () => {
    const prevFetch = globalThis.fetch;
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    const createObjectURL = vi.fn(() => "blob:mock-v2");
    const revokeObjectURL = vi.fn();
    URL.createObjectURL = createObjectURL;
    URL.revokeObjectURL = revokeObjectURL;

    const pdfCalls = [];
    const pendingResolvers = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).endsWith("/api/bat-tu/bao-menh-pdf")) {
        return new Promise((resolve) => {
          pdfCalls.push({ signal: opt.signal });
          pendingResolvers.push(() => resolve({
            ok: true,
            status: 200,
            headers: new Headers({ "content-type": "application/pdf" }),
            blob: async () => new Blob(["%PDF-1.4 stale-v2"], { type: "application/pdf" }),
          }));
        });
      }
      return prevFetch(url, opt);
    }));

    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    let unmounted = false;
    try {
      const flush = async () => {
        for (let i = 0; i < 8; i += 1) {
          await Promise.resolve();
          await nextTick();
        }
      };

      // 1. Không có nơi sinh -> ẩn chú thích nơi sinh
      activePerson.value = {
        person_key: "pdf_loc_none",
        relationship: "self",
        display_name: "Không nơi sinh",
        birth_datetime_local: "1990-03-15T08:20",
        gender: "nữ",
      };
      a.mount(h);
      await flush();
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-btn"]')).not.toBeNull();
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-location-note"]')).toBeNull();

      // 2. Có birth_province = "Điện Biên" -> hiện đúng chú thích trung thực
      activePerson.value = {
        person_key: "pdf_loc_db",
        relationship: "self",
        display_name: "Có nơi sinh",
        birth_datetime_local: "1990-03-15T08:20",
        gender: "nữ",
        birth_province: "Điện Biên",
      };
      await flush();
      const note = h.querySelector('[data-test="battu-bao-menh-pdf-location-note"]');
      expect(note).not.toBeNull();
      expect(note.textContent?.trim()).toBe(
        "Lưu ý: Báo Mệnh PDF đã áp giờ mặt trời thật cho Tứ Trụ theo nơi sinh (riêng phần Hà Lạc trong PDF hiện tính theo giờ đồng hồ múi giờ đã chọn).",
      );
      expect(note.textContent).not.toContain("chưa hiệu chỉnh");

      // 3. Đang tải PDF rồi bấm reset() -> abort + ẩn nút + ẩn chú thích + chặn stale blob
      h.querySelector('[data-test="battu-bao-menh-pdf-btn"]').click();
      await flush();
      expect(pdfCalls).toHaveLength(1);
      expect(pdfCalls[0].signal.aborted).toBe(false);

      const resetBtn = [...h.querySelectorAll("button.secondary-btn")].find((b) => b.textContent.includes("Luận lại"));
      resetBtn?.click();
      await flush();
      expect(pdfCalls[0].signal.aborted).toBe(true);
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-btn"]')).toBeNull();
      expect(h.querySelector('[data-test="battu-bao-menh-pdf-location-note"]')).toBeNull();
      pendingResolvers[0]();
      await flush();
      expect(createObjectURL).not.toHaveBeenCalled();

      // 4. Lập lại lá số, bấm tải PDF rồi unmount() khi đang bay -> abort + chặn stale blob
      h.querySelector("button.apply-btn").click();
      await flush();
      h.querySelector('[data-test="battu-bao-menh-pdf-btn"]').click();
      await flush();
      expect(pdfCalls).toHaveLength(2);
      expect(pdfCalls[1].signal.aborted).toBe(false);

      a.unmount();
      unmounted = true;
      expect(pdfCalls[1].signal.aborted).toBe(true);
      pendingResolvers[1]();
      await flush();
      expect(createObjectURL).not.toHaveBeenCalled();
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
      activePerson.value = origPerson;
      if (!unmounted) a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("nối birth_province/birth_longitude từ activePerson lên /api/bat-tu/luan-giai & /api/bat-tu/bao-menh-pdf, dọn timer thu hồi URL khi unmount và tôn trọng prefers-reduced-motion (Bee 57)", async () => {
    const prevFetch = globalThis.fetch;
    const origCreateObjectURL = URL.createObjectURL;
    const origRevokeObjectURL = URL.revokeObjectURL;
    const origCreateElement = document.createElement.bind(document);
    const createObjectURL = vi.fn(() => "blob:mock-solar-pdf");
    const revokeObjectURL = vi.fn();
    URL.createObjectURL = createObjectURL;
    URL.revokeObjectURL = revokeObjectURL;

    const createElementSpy = vi.spyOn(document, "createElement").mockImplementation((tag, opts) => {
      const el = origCreateElement(tag, opts);
      if (String(tag).toLowerCase() === "a") {
        vi.spyOn(el, "click").mockImplementation(() => {});
      }
      return el;
    });

    const luanGiaiBodies = [];
    const pdfBodies = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const u = String(url);
      if (u.endsWith("/api/bat-tu/luan-giai")) {
        luanGiaiBodies.push(JSON.parse(opt.body || "{}"));
      }
      if (u.endsWith("/api/bat-tu/bao-menh-pdf")) {
        pdfBodies.push(JSON.parse(opt.body || "{}"));
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/pdf" }),
          blob: async () => new Blob(["%PDF-1.4 solar"], { type: "application/pdf" }),
        };
      }
      return prevFetch(url, opt);
    }));

    const { activePerson } = await import("../stores/userDataStore.js");
    const origPerson = activePerson.value;
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    let unmounted = false;
    try {
      vi.useFakeTimers({ toFake: ["setTimeout", "clearTimeout"] });
      const flush = async () => {
        for (let i = 0; i < 10; i += 1) {
          await Promise.resolve();
          await nextTick();
        }
      };

      activePerson.value = {
        person_key: "pdf_solar_db",
        relationship: "self",
        display_name: "Lá mẫu nơi sinh",
        birth_datetime_local: "1990-03-15T08:20",
        gender: "nữ",
        birth_province: "Điện Biên",
        birth_longitude: 103.02,
      };
      a.mount(h);
      await flush();

      expect(luanGiaiBodies.length).toBeGreaterThanOrEqual(1);
      expect(luanGiaiBodies.at(-1)).toMatchObject({
        birth_datetime_local: "1990-03-15T08:20",
        timezone: "Asia/Ho_Chi_Minh",
        gender: "nữ",
        birth_province: "Điện Biên",
        birth_longitude: 103.02,
      });

      const note = h.querySelector('[data-test="battu-bao-menh-pdf-location-note"]');
      expect(note).not.toBeNull();
      expect(note.textContent?.trim()).toBe(
        "Lưu ý: Báo Mệnh PDF đã áp giờ mặt trời thật cho Tứ Trụ theo nơi sinh (riêng phần Hà Lạc trong PDF hiện tính theo giờ đồng hồ múi giờ đã chọn).",
      );
      expect(note.textContent).not.toContain("chưa hiệu chỉnh");

      const pdfBtn = h.querySelector('[data-test="battu-bao-menh-pdf-btn"]');
      expect(pdfBtn).not.toBeNull();
      pdfBtn.click();
      await flush();

      expect(pdfBodies).toEqual([
        {
          birth_datetime_local: "1990-03-15T08:20",
          timezone: "Asia/Ho_Chi_Minh",
          gender: "nữ",
          birth_province: "Điện Biên",
          birth_longitude: 103.02,
        },
      ]);
      expect(createObjectURL).toHaveBeenCalledTimes(1);
      expect(revokeObjectURL).not.toHaveBeenCalled();

      // Unmount trước khi hết 1000ms -> hủy timer cũ & thu hồi object URL ngay đúng 1 lần
      a.unmount();
      unmounted = true;
      expect(revokeObjectURL).toHaveBeenCalledTimes(1);
      expect(revokeObjectURL).toHaveBeenCalledWith("blob:mock-solar-pdf");
      vi.advanceTimersByTime(2000);
      expect(revokeObjectURL).toHaveBeenCalledTimes(1);

      expect(PANEL_SOURCE).toMatch(
        /@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)\s*\{[^}]*\.bt-bao-menh-pdf-btn\b/s,
      );
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      vi.useRealTimers();
      createElementSpy.mockRestore();
      URL.createObjectURL = origCreateObjectURL;
      URL.revokeObjectURL = origRevokeObjectURL;
      activePerson.value = origPerson;
      if (!unmounted) a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("nối birth_province/birth_longitude (kể cả 0°) từ activePerson & apiPersons sang TamSuSauTheCard + BuKhuyetTang7Card, chặn stale khi đổi tỉnh/ngày sinh (Bee 59)", async () => {
    const prevFetch = globalThis.fetch;
    const tamSuPayloads = [];
    const tang7Payloads = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      const s = String(url);
      if (s.endsWith("/api/cross-paradigm/tam-su-6-the")) {
        tamSuPayloads.push(JSON.parse(opt.body || "{}"));
        const body = {
          card: { id: "mo_rong_lam_an", title: "Mở rộng làm ăn" },
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          tom_tat_10s: "Nhịp tuần này êm.",
          hanh_dong_tuan_nay: ["Bước chắc tay."],
          sources: [],
          zero_llm: true,
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      if (s.endsWith("/api/cross-paradigm/bu-khuyet-tang-7")) {
        tang7Payloads.push(JSON.parse(opt.body || "{}"));
        const body = {
          method_id: "bu_khuyet_tang_7_v1",
          reference_year: 2027,
          reference_year_can_chi: "Đinh Mùi",
          self_year_cross: null,
          items: [],
          sources: [],
        };
        return {
          ok: true,
          status: 200,
          headers: new Headers({ "content-type": "application/json" }),
          json: async () => body,
          text: async () => JSON.stringify(body),
        };
      }
      return prevFetch(url, opt);
    }));

    vi.resetModules();
    const { currentUser } = await import("../stores/authStore.js");
    const { activePerson, apiPersons } = await import("../stores/userDataStore.js");
    const { default: BatTuPanelFresh } = await import("./BatTuPanel.vue");
    const origPerson = activePerson.value;
    const h = document.createElement("div");
    document.body.appendChild(h);
    const a = createApp(BatTuPanelFresh);
    a.config.warnHandler = (msg) => canhBao.push(msg);
    a.config.errorHandler = (err) => canhBao.push(String(err));
    try {
      currentUser.value = { user_id: "u_bee59_solar" };
      apiPersons.value = [
        {
          person_key: "self_db",
          relationship: "self",
          gender: "nữ",
          birth_datetime_local: "1990-03-15T08:20",
          timezone: "Asia/Ho_Chi_Minh",
          birth_province: "Điện Biên",
          birth_longitude: 103.02,
        },
        {
          person_key: "spouse_zero",
          relationship: "spouse",
          gender: "nam",
          birth_datetime_local: "1988-09-20T10:15",
          timezone: "Asia/Ho_Chi_Minh",
          birth_province: "London",
          birth_longitude: 0,
        },
        {
          person_key: "partner_bad",
          relationship: "partner",
          gender: "nam",
          birth_datetime_local: "1991-11-11T09:00",
          timezone: "Asia/Ho_Chi_Minh",
          birth_longitude: "   ",
        },
        {
          person_key: "child_oob",
          relationship: "child",
          gender: "nữ",
          birth_datetime_local: "2018-04-02",
          timezone: "Asia/Ho_Chi_Minh",
          birth_longitude: 999,
        },
      ];
      activePerson.value = apiPersons.value[0];
      a.mount(h);
      await cho();
      await cho();

      // 1. BuKhuyetTang7Card nhận đúng Điện Biên + 103.02 và companion 0° (chặn rác)
      const details = h.querySelector('[data-test="battu-tang7-details"]');
      details.open = true;
      details.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(tang7Payloads.at(-1).self_profile).toEqual({
        birth_datetime_local: "1990-03-15T08:20",
        gender: "nữ",
        timezone: "Asia/Ho_Chi_Minh",
        birth_province: "Điện Biên",
        birth_longitude: 103.02,
      });
      expect(tang7Payloads.at(-1).companions).toEqual([
        {
          relation: "spouse",
          birth_datetime_local: "1988-09-20T10:15",
          timezone: "Asia/Ho_Chi_Minh",
          gender: "nam",
          birth_province: "London",
          birth_longitude: 0,
        },
        {
          relation: "partner",
          birth_datetime_local: "1991-11-11T09:00",
          timezone: "Asia/Ho_Chi_Minh",
          gender: "nam",
        },
        {
          relation: "child",
          birth_datetime_local: "2018-04-02",
          timezone: "Asia/Ho_Chi_Minh",
          gender: "nữ",
        },
      ]);

      // 1b. TamSuSauTheCard nhận đúng Điện Biên + 103.02 trước khi đổi tỉnh trên KhayMotCham
      //     (dùng instance fresh của cùng BatTuPanelFresh sau khi reset store của module)
      const { resetSoulmateStateForTest: resetFreshSoulmate } = await import("../composables/useSoulmateProfile.js");
      h.querySelector('[data-card-id="mo_rong_lam_an"]').click();
      await cho();
      expect(tamSuPayloads.at(-1)).toMatchObject({
        card_id: "mo_rong_lam_an",
        birth_province: "Điện Biên",
        birth_longitude: 103.02,
      });

      // 2. Xóa dilemma của module fresh để KhayMotCham hiện lại, đổi tỉnh sang Đà Nẵng (cùng ngày sinh)
      //    -> KHÔNG gắn nhầm kinh độ 103.02 của Điện Biên
      resetFreshSoulmate();
      localStorage.clear();
      activePerson.value = {
        ...apiPersons.value[0],
        person_key: "self_db_override",
        layers_json: {},
      };
      await cho();
      await cho();
      const sel = h.querySelector('[data-test="kmc-province-select"]');
      expect(sel).not.toBeNull();
      sel.value = "Đà Nẵng";
      sel.dispatchEvent(new Event("change"));
      await cho();
      const detailsOverride = h.querySelector('[data-test="battu-tang7-details"]');
      detailsOverride.open = true;
      detailsOverride.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(tang7Payloads.at(-1).self_profile.birth_province).toBe("Đà Nẵng");
      expect(tang7Payloads.at(-1).self_profile).not.toHaveProperty("birth_longitude");
      h.querySelector('[data-card-id="mo_rong_lam_an"]').click();
      await cho();
      expect(tamSuPayloads.at(-1).birth_province).toBe("Đà Nẵng");
      expect(tamSuPayloads.at(-1)).not.toHaveProperty("birth_longitude");

      // 3. Chuyển sang hồ sơ khác (khác ngày sinh, không tỉnh/kinh độ) sau khi đã chọn Đà Nẵng ở KhayMotCham
      //    -> KHÔNG rò selectedBirthProvince hay birth_longitude của hồ sơ cũ
      activePerson.value = {
        person_key: "self_other_birth",
        relationship: "self",
        gender: "nam",
        birth_datetime_local: "1995-07-04T10:15",
        timezone: "Asia/Ho_Chi_Minh",
      };
      await cho();
      await cho();
      expect(tamSuPayloads.at(-1).birth_datetime_local).toBe("1995-07-04T10:15");
      expect(tamSuPayloads.at(-1)).not.toHaveProperty("birth_province");
      expect(tamSuPayloads.at(-1)).not.toHaveProperty("birth_longitude");
      const detailsOther = h.querySelector('[data-test="battu-tang7-details"]');
      detailsOther.open = true;
      detailsOther.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(tang7Payloads.at(-1).self_profile.birth_datetime_local).toBe("1995-07-04T10:15");
      expect(tang7Payloads.at(-1).self_profile).not.toHaveProperty("birth_province");
      expect(tang7Payloads.at(-1).self_profile).not.toHaveProperty("birth_longitude");

      // 4. activePerson có birth_longitude = 0 → truyền đúng số 0 vào cả TamSuSauTheCard và tang7SelfProfile
      activePerson.value = {
        person_key: "self_zero",
        relationship: "self",
        gender: "nam",
        birth_datetime_local: "1992-05-10T06:00",
        timezone: "Asia/Ho_Chi_Minh",
        birth_longitude: 0,
      };
      await cho();
      await cho();
      expect(tamSuPayloads.at(-1).birth_longitude).toBe(0);
      expect(tamSuPayloads.at(-1)).not.toHaveProperty("birth_province");
      const details2 = h.querySelector('[data-test="battu-tang7-details"]');
      details2.open = true;
      details2.dispatchEvent(new Event("toggle"));
      await cho();
      await cho();
      expect(tang7Payloads.at(-1).self_profile).toEqual({
        birth_datetime_local: "1992-05-10T06:00",
        gender: "nam",
        timezone: "Asia/Ho_Chi_Minh",
        birth_longitude: 0,
      });
      expect(canhBao, canhBao.join("\n")).toEqual([]);
    } finally {
      activePerson.value = origPerson;
      apiPersons.value = [];
      currentUser.value = null;
      resetSoulmateStateForTest();
      localStorage.clear();
      await cho();
      a.unmount();
      h.remove();
      globalThis.fetch = prevFetch;
    }
  });

  it("tuân thủ chuẩn CSS/bảo mật: 0 hex/rgb/hsl, 0 tím AI, 0 v-html, chỉ dùng book_id PD đã kiểm chứng", () => {
    expect(PANEL_SOURCE).not.toMatch(/#[0-9a-fA-F]{3,8}\b/);
    expect(PANEL_SOURCE).not.toMatch(/rgba?\(|hsla?\(/i);
    expect(PANEL_SOURCE).not.toMatch(/\bv-html\b/i);
    expect(PANEL_SOURCE).not.toMatch(/bat-tu-ha-lac-va-quy-dao-doi-nguoi/i);
    expect(PANEL_SOURCE).not.toMatch(/purple|violet|indigo/i);
    expect(PANEL_SOURCE).toContain("var(--read-");
  });

  it("Ca 410: 0 rule CSS font-size dưới 12px / 0.75rem trong BatTuPanel.vue và LoiSachList.vue", () => {
    const findSub12 = (src) => {
      const styleIdx = src.indexOf("<style");
      const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
      const hits = [];
      for (const m of style.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
        const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
        const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em)$/i);
        const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em)\s*\*\s*var\([^)]+\)\s*\)$/i);
        const mm = plain || scaled;
        if (!mm) continue;
        const px = mm[2].toLowerCase() === "px" ? Number(mm[1]) : Number(mm[1]) * 16;
        if (px < 12) hits.push(raw);
      }
      return hits;
    };
    const loiSachSource = fs.readFileSync(path.resolve(__dirname, "LoiSachList.vue"), "utf8");
    expect(findSub12(PANEL_SOURCE)).toEqual([]);
    expect(findSub12(loiSachSource)).toEqual([]);
    expect(PANEL_SOURCE).toMatch(/\bsmall\s*\{\s*font-size\s*:\s*12px\s*;/);
    expect(loiSachSource).toMatch(/\.lg-section-title\s*\{[^}]*font-size\s*:\s*13px\s*;/s);
  });
});
