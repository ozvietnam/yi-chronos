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
});
