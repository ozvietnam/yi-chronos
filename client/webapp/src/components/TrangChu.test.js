/**
 * Trang đầu (ADR-0031): khách nhập ngày sinh là thấy lá số, không cần tài khoản; giới tính phải tới
 * được máy chủ (trước đây hồ sơ khách không lưu giới tính nên lá nữ bị tính theo nam); số đếm bước
 * không mang ngày sinh theo.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

const CUNG = [
  { cung: "menh", ten: "Mệnh", noi_ve: "tính cách", chi: "hoi", sao: ["Liêm Trinh"], muon_sao: false, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
  { cung: "tai_bach", ten: "Tài Bạch", noi_ve: "tiền bạc", chi: "ti", sao: ["Tử Vi"], muon_sao: true, nhac: "", dong_dang: [], cau: [], khac: [], hien: 3, tu_soi: "?" },
];

describe("TrangChu", () => {
  let app, host, goi, trangThai;
  const cho = async () => { for (let i = 0; i < 8; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };
  const dat = (el, v) => { el.value = v; el.dispatchEvent(new Event(el.tagName === "SELECT" ? "change" : "input")); };
  const o = (nhan) => host.querySelector(`[aria-label="${nhan}"]`);
  const thanGoi = (duong) => goi.filter((g) => g.url.includes(duong)).map((g) => JSON.parse(g.body || "{}"));

  beforeEach(async () => {
    vi.resetModules();
    localStorage.clear(); sessionStorage.clear(); document.body.innerHTML = "";
    goi = []; trangThai = 200;
    Element.prototype.scrollIntoView = vi.fn();
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      goi.push({ url: String(url), body: opt.body });
      const u = String(url);
      if (u.includes("calendar-leap-month")) {
        return { ok: true, status: 200, json: async () => ({ year: 1990, leap_month: null }) };
      }
      if (u.includes("calendar-convert")) {
        return { ok: true, status: 200, json: async () => ({ converted_datetime_local: "1990-10-03T08:00:00+07:00" }) };
      }
      const than = u.includes("from-birth")
        ? (trangThai === 200 ? {
            muoi_hai_cung: CUNG,
            lop_1_chuyen_ve_anh: "## Chuyện\n\nBạn sinh năm **Canh Ngọ**",
            la_so_input: { than_palace: "ti" },
            tom_tat_doi_thuong: {
              nam_am: "Canh Ngọ",
              cuc: "Thổ Ngũ Cục",
              dai_van: { tuoi_mu: 37, khoang_tuoi: "34–43 tuổi", cung: "menh", cung_ten: "Mệnh", chu_de_doi_song: "tính cách", goi_y_van_hanh: "Tập trung nền tảng." },
              bon_the: [{ ma: "cot_cach", tieu_de: "Tính cách & Điểm mạnh cốt lõi", cung_goc: "menh", tom_tat: ["Tự lập và sáng rõ."], tu_soi: "?", nguon: ["Toàn Thư"] }],
              loi_nhac: "Tự soi, không đoán chắc.",
            },
          } : { detail: "x" })
        : { status: "guest" };
      return { ok: !u.includes("from-birth") || trangThai === 200, status: trangThai, json: async () => than };
    }));
    host = document.createElement("div"); document.body.appendChild(host);
    const { default: TrangChu } = await import("./TrangChu.vue");
    app = createApp(TrangChu); app.mount(host); await cho();
  });
  afterEach(() => { app.unmount(); vi.unstubAllGlobals(); });

  async function dien({ gioi = "nữ", d = "14", m = "3", y = "1990", h = "8" } = {}) {
    if (gioi) host.querySelector(`input[value="${gioi}"]`).click();
    dat(o("Ngày sinh"), d); dat(o("Tháng sinh"), m); dat(o("Năm sinh"), y); if (h) dat(o("Giờ sinh"), h);
    await cho();
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
  }

  it("nhập đủ → thấy lá số, đúng ngày giờ và GIỚI TÍNH đã nhập", async () => {
    await dien();
    expect(thanGoi("from-birth")).toHaveLength(1);
    expect(thanGoi("from-birth")[0]).toMatchObject({ birth_datetime_local: "1990-03-14T08:00", gender: "nữ" });
    expect(host.querySelectorAll(".lsl-o")).toHaveLength(2);
    expect(host.textContent).toContain("Canh Ngọ");
    expect(host.textContent).toContain("Tính cách & Điểm mạnh cốt lõi");
    expect(host.textContent).toContain("Đọc thử Phần 1");
  });

  it("chọn Âm lịch → gọi /api/calendar-convert, hiện ngày Dương lịch quy đổi và gửi ngày Dương lịch lên from-birth", async () => {
    host.querySelector('input[value="lunar"]').click(); await cho();
    host.querySelector('input[value="nữ"]').click();
    dat(o("Ngày sinh"), "15"); dat(o("Tháng sinh"), "8"); dat(o("Năm sinh"), "1990"); dat(o("Giờ sinh"), "8");
    await cho();
    expect(host.textContent).toContain("03/10/1990");
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    expect(thanGoi("from-birth")[0]).toMatchObject({ birth_datetime_local: "1990-10-03T08:00", gender: "nữ" });
  });

  it("cung mượn sao thì ô ghi trống, không ghi như có sao", async () => {
    await dien();
    expect(host.querySelectorAll(".lsl-o")[1].textContent).toContain("trống");
    expect(host.querySelectorAll(".lsl-o")[1].querySelector(".lsl-sao").textContent).not.toContain("Tử Vi");
  });

  it.each([
    [{ d: "31", m: "2" }, "không có trên lịch"],
    [{ h: "" }, "chọn giờ sinh"],
    [{ gioi: "" }, "chọn nam hay nữ"],
    [{ y: "90" }, "đủ ngày, tháng, năm"],
  ])("thiếu hoặc sai %j → nói rõ chỗ cần sửa, không gọi máy chủ", async (sai, cau) => {
    await dien(sai);
    expect(host.querySelector("[role=alert]").textContent).toContain(cau);
    expect(thanGoi("from-birth")).toHaveLength(0);
  });

  it("bấm một ô → mở đúng cung ấy để đọc", async () => {
    await dien();
    host.querySelectorAll(".lsl-o")[1].click(); await cho();
    expect(document.getElementById("cung-tai_bach").open).toBe(true);
  });

  it("bấm Xem căn cứ cung này không tự cuộn nhảy mất chỗ, hiện chỉ báo & nút đi tới khi cần", async () => {
    await dien();
    Element.prototype.scrollIntoView.mockClear();
    host.querySelector(".btk-link").click(); await cho();
    expect(document.getElementById("cung-menh").open).toBe(true);
    expect(Element.prototype.scrollIntoView).not.toHaveBeenCalled();
    const cue = host.querySelector(".tc-cung-cue");
    expect(cue?.textContent).toContain("Đã mở sẵn cung Mệnh");
    host.querySelector(".tc-cung-jump").click();
    expect(Element.prototype.scrollIntoView).toHaveBeenCalledTimes(1);
  });

  it("máy chủ hỏng → câu dễ hiểu và nút thử lại, không hiện mã lỗi", async () => {
    trangThai = 500;
    await dien();
    const loi = host.querySelector("[role=alert]").textContent;
    expect(loi).toContain("thử lại"); expect(loi).not.toMatch(/500|HTTP|detail/);
    trangThai = 200;
    [...host.querySelectorAll("button")].find((b) => b.textContent === "Thử lại").click(); await cho();
    expect(host.querySelectorAll(".lsl-o")).toHaveLength(2);
  });

  it("đếm bước: mỗi bước một lần, không mang ngày sinh, giới tính hay tên", async () => {
    await dien();
    const dem = thanGoi("/api/buoc");
    expect(dem.map((x) => x.buoc)).toEqual(["xem_la_so", "thay_la_so"]);
    dem.forEach((x) => {
      expect(Object.keys(x).sort()).toEqual(["buoc", "may", "nguon", "phien"]);
      expect(x.phien).toMatch(/^[0-9a-f]{16}$/);
    });
    const khongPhien = dem.map(({ phien: _p, ...rest }) => rest);
    expect(JSON.stringify(khongPhien)).not.toMatch(/1990|nữ|Bạn/);
  });

  it("chọn giờ ở Tìm lại giờ sinh → ô ngày sinh được điền sẵn, chưa tự xem, chưa tự lưu", async () => {
    const { gioSinhCho } = await import("../lib/gioSinhChon.js");
    gioSinhCho.value = { sinh: "1979-05-03T10:00", gioi: "nam", gio: "Tỵ" }; await cho();
    expect(gioSinhCho.value).toBe(null);
    expect([o("Ngày sinh").value, o("Tháng sinh").value, o("Năm sinh").value, o("Giờ sinh").value]).toEqual(["3", "5", "1979", "10"]);
    expect(host.querySelector('input[value="nam"]').checked).toBe(true);
    expect(host.querySelector("[role=status]").textContent).toContain("giờ Tỵ");
    expect(thanGoi("from-birth")).toHaveLength(0);
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true })); await cho();
    expect(thanGoi("from-birth")[0]).toMatchObject({ birth_datetime_local: "1979-05-03T10:00", gender: "nam" });
  });

  it("giờ tìm lại của người sinh 1970 ở miền Nam: điền giờ trên đồng hồ năm ấy, lá số gửi kèm đồng hồ nơi sinh", async () => {
    const { gioSinhCho } = await import("../lib/gioSinhChon.js");
    gioSinhCho.value = { sinh: "1970-06-15T07:00", gioi: "nam", gio: "Mão", timezone: "Etc/GMT-8", daLui: true }; await cho();
    expect(o("Giờ sinh").value).toBe("7"); expect(host.textContent).toContain("ô trên ghi giờ đồng hồ năm ấy");
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true })); await cho();
    expect(thanGoi("from-birth")[0]).toMatchObject({ birth_datetime_local: "1970-06-15T07:00", timezone: "Etc/GMT-8" });
  });

  it("hồ sơ khách có đủ khoá để các mục khác chọn và đổi người được", async () => {
    await dien();
    const { persons, activePerson, activePersonKey } = await import("../stores/userDataStore.js");
    expect(persons.value[0].person_key).toBeTruthy();
    expect(activePerson.value.person_key).toBe(activePersonKey.value);
    expect(activePerson.value).toMatchObject({ gender: "nữ", relationship: "self" });
  });

  it("nhận ngày sinh + giới tính từ URL sau khi mount → tự điền đủ và bấm Xem lá số chạy ngay", async () => {
    window.history.replaceState({}, "", "/?birth=1988-06-05T23:30&gender=nam");
    const { applyBirthFromUrlOnMount } = await import("../composables/useBirthShare.js");
    applyBirthFromUrlOnMount();
    await cho();
    // Khi URL có cả gender, lá số mở thẳng với đúng ngày giờ và giới tính.
    expect(thanGoi("from-birth")).toHaveLength(1);
    expect(thanGoi("from-birth")[0]).toMatchObject({
      birth_datetime_local: "1988-06-05T23:30",
      gender: "nam",
    });
    // Bấm "Xem ngày sinh khác" thì ô ngày/tháng/năm/giờ và radio Nam đều đã điền sẵn, bấm Xem lá số chạy ngay.
    [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Xem ngày sinh khác")).click();
    await cho();
    expect([o("Ngày sinh").value, o("Tháng sinh").value, o("Năm sinh").value, o("Giờ sinh").value]).toEqual(["5", "6", "1988", "23"]);
    expect(host.querySelector('input[value="nam"]').checked).toBe(true);
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    expect(host.querySelector("[role=alert]")).toBeNull();
    window.history.replaceState({}, "", "/");
  });

  it("nhận ngày sinh từ URL chưa có gender → vẫn điền đủ ngày/tháng/năm/giờ vào ô nhập, không báo thiếu ngày", async () => {
    window.history.replaceState({}, "", "/?birth=1988-06-05T23:30");
    const { applyBirthFromUrlOnMount } = await import("../composables/useBirthShare.js");
    applyBirthFromUrlOnMount();
    await cho();
    expect([o("Ngày sinh").value, o("Tháng sinh").value, o("Năm sinh").value, o("Giờ sinh").value]).toEqual(["5", "6", "1988", "23"]);
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await cho();
    expect(host.querySelector("[role=alert]").textContent).not.toContain("Xin nhập đủ ngày, tháng, năm sinh.");
    expect(host.querySelector("[role=alert]").textContent).toContain("chọn nam hay nữ");
    window.history.replaceState({}, "", "/");
  });

  it("hiện dải Cẩm nang Tết Đinh Mùi 2027 với nút mở Phong Thủy và liên kết PDF an toàn", () => {
    const banner = host.querySelector('[data-test="tet-2027-banner"]');
    expect(banner?.textContent).toContain("06/02/2027");
    expect(banner?.textContent).toContain(".ics");
    const pdf = host.querySelector('[data-test="tet-2027-pdf-link"]');
    expect(pdf?.getAttribute("href")).toBe("/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf");
    expect(pdf?.getAttribute("target")).toBe("_blank");
    expect(pdf?.getAttribute("rel")).toBe("noopener noreferrer");
    const btn = host.querySelector('[data-test="tet-2027-open-phong-thuy"]');
    expect(btn?.textContent).toContain("Xuất Hành & Xông Đất");
    const seen = [];
    const onTab = (e) => seen.push(e.detail);
    window.addEventListener("yi-nav-tab", onTab);
    btn.click();
    window.removeEventListener("yi-nav-tab", onTab);
    expect(seen).toEqual(["phong-thuy"]);
    expect(banner.querySelector(".tc-tet-luu-nguyet")).not.toBeNull();
    expect(goi.filter((g) => g.url.includes("luu-nguyet"))).toHaveLength(0);
    expect(banner.querySelector(".tc-tet-tong-van")).not.toBeNull();
    expect(goi.filter((g) => g.url.includes("tong-van-2027"))).toHaveLength(0);
  });

  it("0059/0062: ẩn ngăn tùy chọn nâng cấp khỏi màn đọc chính; khi mở cũng sạch 19/99 xu & '1 xu = 1.000đ'", async () => {
    await dien();
    const panel = host.querySelector('[data-test="pmk-pricing-panel"]');
    const toggle = host.querySelector('[data-test="pmk-upgrade-toggle"]');
    expect(panel).not.toBeNull();
    expect(panel.style.display).toBe("none");
    expect(toggle?.getAttribute("aria-expanded")).toBe("false");

    const clone = host.cloneNode(true);
    clone.querySelectorAll('[data-test="pmk-pricing-panel"]').forEach((n) => n.remove());
    expect(clone.textContent).not.toMatch(/19 xu|99 xu|1 xu = 1\.000đ/i);

    const pmk = host.querySelector(".pmk");
    expect(pmk?.textContent).not.toMatch(/đại vận/i);

    toggle.click();
    await cho();
    expect(toggle.getAttribute("aria-expanded")).toBe("true");
    expect(panel.style.display).not.toBe("none");
    expect(panel.textContent).toContain("Hồ sơ nội bộ");
    expect(panel.textContent).toContain("Đọc trực tiếp từ cổ thư");
    expect(panel.textContent).not.toMatch(/\bxu\b|19 xu|99 xu|1 xu = 1\.000đ/i);
  });

  it("0059: chỉ có đúng 1 khu Vận năm 2027, chuyển tab Tổng vận / 12 tháng & giữ xuất thẻ ảnh PNG", async () => {
    const cardPng = await import("../utils/tongVan2027CardPng.js");
    const spy = vi
      .spyOn(cardPng, "downloadTongVan2027CardPng")
      .mockResolvedValueOnce({ ok: true, method: "download", filename: "yi-tong-van-2027.png" });
    try {
      await dien();
      expect(host.querySelectorAll('[data-test="tet-2027-banner"]')).toHaveLength(1);
      expect(host.querySelectorAll('[data-test="tong-van-2027"]')).toHaveLength(1);
      expect(host.querySelectorAll('[data-test="luu-nguyet-2027"]')).toHaveLength(1);

      const tabTv = host.querySelector('[data-test="van-2027-tab-tong-van"]');
      const tabLn = host.querySelector('[data-test="van-2027-tab-luu-nguyet"]');
      const panelTv = host.querySelector(".tc-tet-tong-van");
      const panelLn = host.querySelector(".tc-tet-luu-nguyet");
      expect(tabTv?.getAttribute("aria-selected")).toBe("true");
      expect(panelTv.style.display).not.toBe("none");
      expect(panelLn.style.display).toBe("none");

      tabLn.click();
      await cho();
      expect(tabLn.getAttribute("aria-selected")).toBe("true");
      expect(panelLn.style.display).not.toBe("none");
      expect(panelTv.style.display).toBe("none");

      tabLn.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true, cancelable: true }));
      await cho();
      expect(tabTv.getAttribute("aria-selected")).toBe("true");
      expect(panelTv.style.display).not.toBe("none");

      // Kiểm tra luồng xuất thẻ ảnh Tết 1080×1350 vẫn sống trong khu 2027 hợp nhất
      const origFetch = globalThis.fetch;
      vi.stubGlobal("fetch", vi.fn(async (url, opt) => {
        if (String(url).includes("tong-van-2027")) {
          return {
            ok: true,
            status: 200,
            json: async () => ({
              status: "ok",
              target_year: 2027,
              bat_tu: { year_can_chi: "Đinh Mùi", verdict_label_vi: "nhịp năm trung hòa" },
              synthesis: { plain_summary_vi: "Tổng vận năm Đinh Mùi 2027 cân đối." },
            }),
          };
        }
        return origFetch(url, opt);
      }));
      const det = host.querySelector('[data-test="tong-van-2027"]');
      det.open = true;
      det.dispatchEvent(new Event("toggle"));
      await cho();
      const exportBtn = host.querySelector('[data-test="tv27-export-png"]');
      expect(exportBtn).not.toBeNull();
      exportBtn.click();
      await cho();
      expect(spy).toHaveBeenCalledTimes(1);
    } finally {
      spy.mockRestore();
    }
  });

  it("0060: truyền :comfort=effectiveLargeFont xuống MuoiHaiCung (không nhân kép khi đã zoom >= 1.15)", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const sfc = fs.readFileSync(path.join(process.cwd(), "src/components/TrangChu.vue"), "utf8");
    expect(sfc).toContain('<MuoiHaiCung :cung="ketQua.muoi_hai_cung" :comfort="effectiveLargeFont" />');
    expect(sfc).toContain("autoLargeFont.value && readingScale.value < 1.15");
  });

  it("0063: thu TriKyContextCard vào <details> mặc định đóng với nhãn X/9 nét & khử trùng lặp KhayMotCham/InlineStoryBridge", async () => {
    await dien({ y: "1990", m: "5", d: "10", h: "8" });
    const det = host.querySelector('[data-test="tri-ky-details"]');
    expect(det).not.toBeNull();
    expect(det.open).toBe(false);
    expect(host.querySelector('[data-test="tri-ky-summary"]')?.textContent).toContain("🌿 Sổ tay Hồ sơ Tri Kỷ (1/9 nét)");

    // KhayMotCham không nằm liền kề ngay sát InlineStoryBridge (có Phễu/Học thuật chắn giữa)
    const khay = host.querySelector("#khay-mot-cham");
    const bridges = host.querySelector('[data-test="tc-bridges-wrap"]');
    expect(khay).not.toBeNull();
    expect(bridges).not.toBeNull();
    expect(khay.compareDocumentPosition(bridges) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(khay.nextElementSibling?.id).not.toBe("ho-so-tri-ky");
    expect(khay.nextElementSibling?.getAttribute("data-test")).not.toBe("tc-bridges-wrap");
  });

  it("0063: nối career_context (#2203) đã lọc PII, hiện SoulNameMirrorCard bền sau F5 & ReturningFriendBanner", async () => {
    app.unmount();
    const { resetSoulmateStateForTest } = await import("../composables/useSoulmateProfile.js");
    resetSoulmateStateForTest();
    localStorage.setItem(
      "yi_soulmate_layers_v1:guest",
      JSON.stringify({
        full_name: { full_birth_name: "Nguyễn Minh An", current_name: "Minh An" },
        career: { role: "nhan_vien", industry: "cong_nghe_sx" },
        location: { birth_place: "Đà Nẵng", living_city: "Hồ Chí Minh" },
        journal: { note: "Giữ nhịp làm việc đều đặn", updated_at: "2027-01-02T05:00:00.000Z" },
      }),
    );
    // Mount lại như một lượt tải trang mới (F5) sau khi đã lưu lớp hồ sơ
    const { default: TrangChu } = await import("./TrangChu.vue");
    app = createApp(TrangChu);
    app.mount(host);
    await cho();

    await dien({ y: "1995", m: "3", d: "20", h: "8" });
    const reqs = thanGoi("from-birth");
    expect(reqs).toHaveLength(1);
    expect(reqs[0].career_context).toEqual({
      role: "nhan_vien_vp",
      industry: "cong_nghe_san_xuat",
    });

    // ReturningFriendBanner nhớ chuyện cũ gần nhất (journal) & có thể ẩn
    const banner = host.querySelector('[data-test="returning-friend-banner"]');
    expect(banner).not.toBeNull();
    expect(banner.getAttribute("role")).toBe("status");
    expect(banner.textContent).toContain("Giữ nhịp làm việc đều đặn");
    expect(host.querySelector('[data-test="tri-ky-summary"]')?.textContent).toContain("5/9 nét");

    // SoulNameMirrorCard hiển thị bền sau F5 từ localStorage cô lập
    const smm = host.querySelector('[data-test="soul-name-mirror-card"]');
    expect(smm).not.toBeNull();
    expect(smm.textContent).toContain("Nguyễn Minh An");

    // Khi beat_3_dilemma_check đang mở, KhayMotCham ẩn khối feedback trùng lặp
    expect(host.querySelector('[data-test="isb-beat_3_dilemma_check"]')).not.toBeNull();
    expect(host.querySelector('[data-test="kmc-step-feedback"]')).toBeNull();

    // Bấm Mở sổ tay từ ReturningFriendBanner -> mở <details> TriKy
    banner.querySelector('[data-test="rfb-open-btn"]').click();
    await cho();
    expect(host.querySelector('[data-test="tri-ky-details"]')?.open).toBe(true);

    // Bấm Ẩn -> tắt banner lịch sự
    banner.querySelector('[data-test="rfb-dismiss-btn"]').click();
    await cho();
    expect(host.querySelector('[data-test="returning-friend-banner"]')).toBeNull();
  });

  it("0063 P1 #1: phát yi:open-soulmate-profile khi đã có kết quả vẫn mở <details> TriKy", async () => {
    await dien({ y: "1990", m: "5", d: "10", h: "8" });
    const det = host.querySelector('[data-test="tri-ky-details"]');
    expect(det.open).toBe(false);
    window.dispatchEvent(new CustomEvent("yi:open-soulmate-profile"));
    await cho();
    expect(det.open).toBe(true);
  });

  it("0063 P1 #2: sửa tên rồi gặp 429 ở /api/than-so/cast thì xóa snapshot cũ, không gắn nhãn đã đồng bộ cho số cũ", async () => {
    let castCall = 0;
    const origFetch = globalThis.fetch;
    vi.stubGlobal("fetch", vi.fn(async (url, opt = {}) => {
      if (String(url).includes("/api/than-so/cast")) {
        castCall += 1;
        if (castCall === 1) {
          return {
            ok: true,
            status: 200,
            json: async () => ({
              core: {
                life_path: { value: 9 },
                expression: { value: 9 },
                soul_urge: { value: 9 },
                personality: { value: 9 },
              },
              cycles: { personal_year: { target_year: 2027, value: 9 } },
            }),
          };
        }
        return { ok: false, status: 429, json: async () => ({ detail: "rate limit" }) };
      }
      return origFetch(url, opt);
    }));

    await dien({ y: "1990", m: "5", d: "10", h: "8" });
    // Lưu tên lần 1 qua TriKyContextCard -> API 200 (số 9 đồng bộ)
    const det = host.querySelector('[data-test="tri-ky-details"]');
    det.open = true;
    await cho();
    const nameIn = host.querySelector('[data-test="tk-input-full-name"]');
    nameIn.value = "Trần Gia Bảo";
    nameIn.dispatchEvent(new Event("input"));
    await cho();
    host.querySelector('[data-test="tk-save-btn"]').click();
    await cho();

    expect(host.querySelector('[data-test="soul-name-mirror-card"]')?.textContent).toContain("Đã đồng bộ bảng tính");
    expect(host.querySelector('[data-test="smm-tile-expression"] .smm-tile-val')?.textContent?.trim()).toBe("9");

    // Mở lại tầng họ tên, đổi sang tên khác -> API trả 429
    host.querySelector('[data-test="tk-review-btn"]')?.click();
    await cho();
    const editName = host.querySelector('[data-test="tk-summary-item-full_name"]');
    if (editName) {
      editName.click();
      await cho();
    } else {
      // Còn tầng khác chưa hoàn tất -> dùng nút "Mở" trực tiếp không khả dụng, remount không cần, mở summary
      for (let i = 0; i < 8 && !host.querySelector('[data-test="tk-review-btn"]'); i += 1) {
        host.querySelector('[data-test="tk-postpone-btn"]')?.click();
        await cho();
      }
      host.querySelector('[data-test="tk-review-btn"]').click();
      await cho();
      host.querySelector('[data-test="tk-summary-item-full_name"]').click();
      await cho();
    }
    const nameIn2 = host.querySelector('[data-test="tk-input-full-name"]');
    nameIn2.value = "Nguyễn Minh An";
    nameIn2.dispatchEvent(new Event("input"));
    await cho();
    host.querySelector('[data-test="tk-save-btn"]').click();
    await cho();

    const smmAfter = host.querySelector('[data-test="soul-name-mirror-card"]');
    expect(smmAfter?.textContent).toContain("Nguyễn Minh An");
    expect(smmAfter?.textContent).toContain("Tính cố định tại máy");
    expect(smmAfter?.textContent).not.toContain("Đã đồng bộ bảng tính");
    expect(host.querySelector('[data-test="smm-tile-life_path"] .smm-tile-val')?.textContent?.trim()).toBe("7");
  });

  it("nối numerology_context sạch PII xuống from-birth + BonTheKetQua và truyền comfort xuống LuuNguyet2027Card", async () => {
    const origFetch = globalThis.fetch;
    const fbBodies = [];
    vi.stubGlobal("fetch", vi.fn(async (url, opt) => {
      const u = String(url);
      if (u.includes("/api/than-so/cast")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            core: {
              life_path: { value: 7 },
              expression: { value: 9 },
              soul_urge: { value: 11 },
              personality: { value: 4 },
            },
            cycles: { personal_year: { target_year: 2027, value: 5 } },
            full_birth_name: "PII_LEAK",
          }),
        };
      }
      if (u.includes("from-birth")) {
        fbBodies.push(JSON.parse(opt?.body || "{}"));
        return {
          ok: true,
          status: 200,
          json: async () => ({
            muoi_hai_cung: CUNG,
            lop_1_chuyen_ve_anh: "## Chuyện\n\nBạn sinh năm **Canh Tý**",
            la_so_input: { than_palace: "ti" },
            tom_tat_doi_thuong: {
              nam_am: "Canh Tý",
              cuc: "Thổ Ngũ Cục",
              dai_van: { tuoi_mu: 68, khoang_tuoi: "64–73 tuổi", cung: "menh", cung_ten: "Mệnh", chu_de_doi_song: "tính cách", goi_y_van_hanh: "Tập trung nền tảng." },
              bon_the: [{ ma: "cot_cach", tieu_de: "Tính cách & Điểm mạnh cốt lõi", cung_goc: "menh", tom_tat: ["Tự lập và sáng rõ."], tu_soi: "?", nguon: ["Toàn Thư"] }],
              chu_tinh_menh_0063: { label: "Tử Vi", nhip: "dẫn dắt", truc: "dan_dat" },
              loi_nhac: "Tự soi, không đoán chắc.",
            },
          }),
        };
      }
      return origFetch(url, opt);
    }));

    await dien({ y: "1960", m: "5", d: "10", h: "8" });
    expect(host.querySelector('[data-test="luu-nguyet-2027"]')?.classList.contains("ln27-comfort")).toBe(true);

    const det = host.querySelector('[data-test="tri-ky-details"]');
    det.open = true;
    await cho();
    const nameIn = host.querySelector('[data-test="tk-input-full-name"]');
    nameIn.value = "Trần Gia Bảo";
    nameIn.dispatchEvent(new Event("input"));
    await cho();
    host.querySelector('[data-test="tk-save-btn"]').click();
    await cho();

    expect(fbBodies.length).toBeGreaterThanOrEqual(2);
    const lastBody = fbBodies[fbBodies.length - 1];
    expect(lastBody.numerology_context).toEqual({ soul_urge: 11, personality: 4 });
    expect(JSON.stringify(lastBody)).not.toContain("PII_LEAK");
    expect(JSON.stringify(lastBody)).not.toContain("Trần Gia Bảo");
    expect(host.querySelector("[data-menh-numerology]")?.textContent).toContain("Giao thoa Mệnh × Tên");
    // Chặn rò tên khi bấm mở tranh cũng giữ comfort
    const { readFileSync } = await import("node:fs");
    const { resolve } = await import("node:path");
    const sfc = readFileSync(resolve(process.cwd(), "src/components/TrangChu.vue"), "utf8");
    expect(sfc).toContain('<HopTranhSao :tranh="tranhDangXem" :comfort="effectiveLargeFont"');
  });
});
