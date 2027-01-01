import { describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import ThuocTuSoi4NacCard from "./ThuocTuSoi4NacCard.vue";

const SAMPLE_RULER = {
  tieu_de_vi: "Thước tự soi 4 nấc chuyển hóa",
  nut_that_goc_vi: "Dễ cạn sức khi thiếu nghỉ (ham tiến nhanh nên dễ căng đầu).",
  hinh_tuong_de_lien_tuong: {
    thien_nhien_vi: "Mầm cây trong chậu thiếu nắng mai và nước đều.",
    doi_song_2027_vi: "Đèn bàn sạc yếu sáng dần, cần cắm nghỉ đúng giờ mới rõ lại.",
    luc_thuan_vi: "Bền bỉ nuôi ý tưởng tốt nếu được nghỉ ngơi đúng nhịp.",
    luc_qua_tai_vi: "Thức khuya kéo dài khiến đầu óc nhanh hụt hơi.",
    cach_cam_lai_vi: "Ưu tiên giấc ngủ sớm và một buổi đi bộ sáng.",
  },
  diem_tong_trong_so: 70,
  so_nac_da_ghi: 4,
  huong_chuyen_hoa_vi: "can_lang_lai",
  nac_can_cham_nhat: "khi",
  ket_luan_15s_vi: "Ưu tiên chăm nấc sắc mặt & hơi thở hôm nay để gánh nặng tạm thời lắng xuống.",
  nguyen_tac_trong_so_vi: "Thói quen và lòng thành luôn nặng hơn nét mặt hay dáng vẻ bẩm sinh.",
  bon_nac: [
    {
      ma_nac: "hinh",
      ten_doi_thuong: "Dáng vẻ bên ngoài",
      trong_so_pct: 10,
      diem_soi: 3,
      nhan_muc_vi: "Sáng rõ",
      dau_hieu_vi: "Dáng ngồi thẳng, vai mở nên tổng thể đĩnh đạc.",
      chuyen_hoa_vi: "Giữ tư thế thoải mái này thay vì gồng cứng cả ngày.",
    },
    {
      ma_nac: "khi",
      ten_doi_thuong: "Sắc mặt & hơi thở",
      trong_so_pct: 20,
      diem_soi: 1,
      nhan_muc_vi: "Đang mờ tạm",
      dau_hieu_vi: "Sắc mặt dễ mệt tạm thời do thiếu ngủ.",
      chuyen_hoa_vi: "Ngủ bù sớm hơn tối nay 30–60 phút.",
    },
    {
      ma_nac: "than",
      ten_doi_thuong: "Ánh mắt & giọng nói",
      trong_so_pct: 30,
      diem_soi: 2,
      nhan_muc_vi: "Cân bằng",
      dau_hieu_vi: "Ánh mắt khá vững và tập trung.",
      chuyen_hoa_vi: "Kết hợp thêm hơi thở chậm.",
    },
    {
      ma_nac: "tam",
      ten_doi_thuong: "Thói quen & lòng thành",
      trong_so_pct: 40,
      diem_soi: 2,
      nhan_muc_vi: "Cân bằng",
      dau_hieu_vi: "Đã có một thói quen lành mạnh.",
      chuyen_hoa_vi: "Ưu tiên bồi lại năng lượng: đi từng bước gọn.",
    },
  ],
};

describe("ThuocTuSoi4NacCard", () => {
  it("hiển thị đủ 4 nấc trọng số 10/20/30/40, điểm tổng và đánh dấu đúng nấc cần chăm", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ThuocTuSoi4NacCard, { ruler: SAMPLE_RULER });
    app.mount(host);
    await nextTick();

    const items = [...host.querySelectorAll("li.t4n-item")];
    expect(items).toHaveLength(4);
    expect(host.textContent).toContain("70/100");
    expect(host.textContent).toContain("Hình ảnh dễ liên tưởng");
    expect(host.textContent).toContain("Đèn bàn sạc yếu sáng dần");
    expect(host.textContent).toContain("Nên lắng lại");
    expect(host.textContent).toContain("(10%)");
    expect(host.textContent).toContain("(40%)");
    expect(items[1].classList.contains("is-focus")).toBe(true);
    expect(items[0].classList.contains("is-focus")).toBe(false);

    app.unmount();
    host.remove();
  });

  it("không hiện dòng điểm khi chưa nhập dữ liệu và sạch màu tím AI / từ cấm", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(ThuocTuSoi4NacCard, {
      ruler: {
        ...SAMPLE_RULER,
        diem_tong_trong_so: null,
        huong_chuyen_hoa_vi: "chua_du_dau_hieu",
      },
    });
    app.mount(host);
    await nextTick();
    expect(host.querySelector(".t4n-score-row")).toBeNull();
    expect(host.textContent).toContain("Chưa đủ dấu hiệu");
    app.unmount();
    host.remove();

    const src = readFileSync(resolve(__dirname, "ThuocTuSoi4NacCard.vue"), "utf-8");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
      "t_now",
      "t_0",
      "Iron Rule",
      "Zero-Storage",
      "PII",
      "Nhật chủ",
      "Dụng thần",
      "máy chủ",
    ]) {
      expect(src).not.toContain(bad);
    }
  });
});
