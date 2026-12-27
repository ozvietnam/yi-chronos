import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import BonTheKetQua from "./BonTheKetQua.vue";

describe("BonTheKetQua", () => {
  let app, host;
  afterEach(() => { app?.unmount(); host?.remove(); });

  it("hiển thị đủ 4 thẻ và phát sự kiện xem-cung khi bấm", async () => {
    let cungChon = "";
    const tomTat = {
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
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00", onXemCung: (c) => { cungChon = c; } });
    app.mount(host);
    await nextTick();
    expect(host.querySelectorAll(".btk-card")).toHaveLength(4);
    expect(host.textContent).toContain("34–43 tuổi");
    host.querySelector(".btk-link").click();
    expect(cungChon).toBe("menh");
  });
});
