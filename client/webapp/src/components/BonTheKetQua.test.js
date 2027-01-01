import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import BonTheKetQua from "./BonTheKetQua.vue";

describe("BonTheKetQua", () => {
  let app, host;
  afterEach(() => { app?.unmount(); host?.remove(); });

  const baseTomTat = () => ({
    nam_am: "Canh Ngọ",
    cuc: "Thổ Ngũ Cục",
    dai_van: { tuoi_mu: 37, khoang_tuoi: "34–43 tuổi", cung: "quan_loc", cung_ten: "Quan Lộc", chu_de_doi_song: "công việc" },
    bon_the: [
      { ma: "cot_cach", tieu_de: "Tính cách & Điểm mạnh cốt lõi", cung_goc: "menh", tom_tat: ["Tự chủ"], tu_soi: "Hỏi 1", nguon: ["Toàn Thư"] },
      { ma: "viec_tien", tieu_de: "Công việc & Tiền bạc", cung_goc: "quan_loc", tom_tat: ["Rõ mục tiêu"], tu_soi: "Hỏi 2", nguon: ["Trung Châu"] },
      { ma: "tinh_cam", tieu_de: "Tình cảm & Gia đình", cung_goc: "phu_the", tom_tat: ["Cần lắng nghe"], tu_soi: "Hỏi 3", nguon: ["Tân Biên"] },
      { ma: "nam_nay", tieu_de: "Trọng tâm Giai đoạn hiện tại", cung_goc: "quan_loc", tom_tat: ["Ổn định nghề"], tu_soi: "Hỏi 4", nguon: ["Toàn Thư"] },
    ],
    loi_nhac: "Tự soi, không đoán chắc.",
  });

  it("hiển thị đủ 4 thẻ và phát sự kiện xem-cung khi bấm", async () => {
    let cungChon = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat: baseTomTat(), ten: "Minh Lan", sinh: "14/03/1990 · 08:00", onXemCung: (c) => { cungChon = c; } });
    app.mount(host);
    await nextTick();
    expect(host.querySelectorAll(".btk-card")).toHaveLength(4);
    expect(host.textContent).toContain("34–43 tuổi");
    expect(host.textContent).toContain("Năm Canh Ngọ · Thổ Ngũ Cục");
    expect(host.querySelector(".btk-timeline")).toBeNull();
    host.querySelector(".btk-link").click();
    expect(cungChon).toBe("menh");
  });

  it("vẽ trục SVG 8 chặng đại vận khi có cac_chang_dai_van", async () => {
    const tomTat = baseTomTat();
    tomTat.cac_chang_dai_van = [
      { bat_dau: 5, ket_thuc: 14, khoang_tuoi: "5–14", cung: "menh", cung_ten: "Mệnh", nhan_ngan: "Bản thân", dang_di: false },
      { bat_dau: 15, ket_thuc: 24, khoang_tuoi: "15–24", cung: "phu_mau", cung_ten: "Phụ Mẫu", nhan_ngan: "Học vấn", dang_di: false },
      { bat_dau: 35, ket_thuc: 44, khoang_tuoi: "35–44", cung: "quan_loc", cung_ten: "Quan Lộc", nhan_ngan: "Sự nghiệp", dang_di: true },
    ];
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();
    const svg = host.querySelector(".btk-timeline");
    expect(svg).not.toBeNull();
    expect(svg.querySelectorAll("g")).toHaveLength(3);
    expect(svg.querySelectorAll("g.active")).toHaveLength(1);
    expect(svg.textContent).toContain("Sự nghiệp");
  });

  it("đổi Nô Bộc sang Cộng sự và tách **...** thành <strong> an toàn (không rò Markdown thô hay XSS)", async () => {
    const tomTat = baseTomTat();
    tomTat.dai_van = { ...tomTat.dai_van, cung_ten: "Nô Bộc", chu_de_doi_song: "cung Nô Bộc và đồng đội" };
    tomTat.cac_chang_dai_van = [
      { bat_dau: 15, ket_thuc: 24, khoang_tuoi: "15–24", cung: "no_boc", cung_ten: "Nô Bộc", nhan_ngan: "", dang_di: false },
      { bat_dau: 25, ket_thuc: 34, khoang_tuoi: "25–34", cung: "menh", cung_ten: "Mệnh", nhan_ngan: "Mệnh", dang_di: true },
    ];
    tomTat.bon_the[0] = {
      ...tomTat.bon_the[0],
      tieu_de: "Quan hệ Nô Bộc",
      tom_tat: ["**Thiên Tướng**: hợp **Cự Môn** <img src=x onerror=alert(1)> ở cung Nô Bộc"],
      tu_soi: "Khi gặp **Thiên Tướng** ở Nô Bộc, bạn giữ ranh giới thế nào?",
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    expect(host.textContent).not.toContain("Nô Bộc");
    expect(host.textContent).toContain("Cộng sự");
    expect(host.textContent).not.toContain("**");
    expect(host.querySelector('.btk-list img, .btk-soi img, img[src="x"]')).toBeNull();
    const boldTexts = [...host.querySelectorAll("strong")].map((el) => el.textContent);
    expect(boldTexts.some((t) => t.includes("Thiên Tướng"))).toBe(true);
    expect(boldTexts).toContain("Cự Môn");
  });

  it("không cắt ngang cặp **...** khi bên trong có dấu phẩy/chấm phẩy/hai chấm", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0] = {
      ...tomTat.bon_the[0],
      tom_tat: ["**Thiên Cơ, Cự Môn** vốn nhạy bén và phân tích sâu."],
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    const firstItem = host.querySelector(".btk-list li");
    expect(firstItem?.textContent).not.toContain("**");
    expect(firstItem?.querySelector("strong")?.textContent).toBe("Thiên Cơ, Cự Môn");
  });
});
