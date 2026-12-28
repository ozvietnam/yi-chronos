import { describe, expect, it } from "vitest";
import {
  BAN_DO_TRANH_SAO,
  CHINH_TINH_LIST,
  DAI_VAN_KIEM_DO,
  KET_TAM_AN,
  VO_CHINH_DIEU,
  bonTranhBinhPhong,
  tranhChuTinhMenh,
} from "./tranhChuTinh.js";

const MUOI_BON_CHINH_TINH = [
  "Tử Vi",
  "Thiên Cơ",
  "Thái Dương",
  "Vũ Khúc",
  "Thiên Đồng",
  "Liêm Trinh",
  "Thiên Phủ",
  "Thái Âm",
  "Tham Lang",
  "Cự Môn",
  "Thiên Tướng",
  "Thiên Lương",
  "Thất Sát",
  "Phá Quân",
];

describe("tranhChuTinh", () => {
  it("ánh xạ đủ 14 Chính Tinh với đường dẫn webp và tiếng Việt có dấu", () => {
    expect(CHINH_TINH_LIST).toHaveLength(14);
    for (const ten of MUOI_BON_CHINH_TINH) {
      const card = BAN_DO_TRANH_SAO[ten];
      expect(card, ten).toBeTruthy();
      expect(card.image).toMatch(/^\/oracle-cards\/tu-vi\/web_ready\/.+\.webp$/);
      expect(card.fullImage).toMatch(/^\/oracle-cards\/tu-vi\/.+\.webp$/);
      expect(card.danhHieu).toMatch(/[^\x00-\x7F]/);
      expect(card.khiSang).toMatch(/[^\x00-\x7F]/);
      expect(card.khiLech).toMatch(/[^\x00-\x7F]/);
    }
  });

  it("trả đúng song tinh đồng cung và Vô Chính Diệu khi cung Mệnh mượn sao", () => {
    const songTinh = tranhChuTinhMenh([
      { cung: "menh", ten: "Mệnh", sao: ["Liêm Trinh", "Tham Lang"], muon_sao: false },
    ]);
    expect(songTinh.slug).toBe("liem-trinh");
    expect(songTinh.phuTinh).toBe("Liêm Trinh · Tham Lang đồng cung");
    expect(songTinh.muonSao).toBe(false);

    const vcd = tranhChuTinhMenh([
      { cung: "menh", ten: "Mệnh", sao: ["Tử Vi"], muon_sao: true },
    ]);
    expect(vcd.slug).toBe(VO_CHINH_DIEU.slug);
    expect(vcd.muonSao).toBe(true);

    const rong = tranhChuTinhMenh([]);
    expect(rong.slug).toBe(KET_TAM_AN.slug);
  });

  it("chọn 4 bức tranh không trùng nhau cho Bình Phong Tứ Bình", () => {
    const bonThe = [
      { ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh" },
      { ma: "viec_tien", tieu_de: "Công việc", cung_goc: "quan_loc" },
      { ma: "tinh_cam", tieu_de: "Tình cảm", cung_goc: "phu_the" },
      { ma: "nam_nay", tieu_de: "Giai đoạn", cung_goc: "quan_loc" },
    ];
    const muoiHai = [
      { cung: "menh", ten: "Mệnh", sao: ["Liêm Trinh", "Tham Lang"], muon_sao: false },
      { cung: "quan_loc", ten: "Quan Lộc", sao: ["Vũ Khúc", "Thất Sát"], muon_sao: false },
      { cung: "phu_the", ten: "Phu Thê", sao: ["Thiên Phủ"], muon_sao: false },
    ];
    const kq = bonTranhBinhPhong(bonThe, muoiHai);
    expect(kq).toHaveLength(4);
    expect(new Set(kq.map((x) => x.slug)).size).toBe(4);
    expect(kq[3].slug).toBe(DAI_VAN_KIEM_DO.slug);
  });

  it("xử lý an toàn khi thiếu cung hoặc các thẻ đều trỏ cùng một cung", () => {
    const bonThe = [
      { ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh" },
      { ma: "viec_tien", tieu_de: "Công việc", cung_goc: "menh" },
      { ma: "tinh_cam", tieu_de: "Tình cảm", cung_goc: "menh" },
      { ma: "nam_nay", tieu_de: "Giai đoạn", cung_goc: "menh" },
    ];
    const muoiHai = [
      { cung: "menh", ten: "Mệnh", sao: ["Tử Vi", "Thiên Phủ"], muon_sao: false },
    ];
    const kq = bonTranhBinhPhong(bonThe, muoiHai);
    expect(kq).toHaveLength(4);
    expect(new Set(kq.map((x) => x.slug)).size).toBe(4);
  });
});
