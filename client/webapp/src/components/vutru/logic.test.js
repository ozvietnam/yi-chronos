import { describe, expect, it } from "vitest";

import mau from "./mau_luc.json";
import {
  buocMaiHoa, cauMoDau, chiCua, cung, diem, docChenh, docDoDai, docGio, docNgay, docNgayNgan, docSo, docSoNgay,
  duongTrang, gioNgayDai, gioThapPhan, gocVongNam, gocVongNgay, kinhDoCuaThangAm, oVong, phanSang, soVoiLucSinh,
  tenNgayAm, tenThangAm, viTriThienThe,
} from "./logic.js";

const gan = (a, b, sai = 0.01) => Math.abs(a - b) <= sai;

describe("toạ độ trên vòng", () => {
  it("góc 0 ở đỉnh, tăng theo chiều kim đồng hồ", () => {
    const tren = diem(0, 10, 100, 100);
    const phai = diem(90, 10, 100, 100);
    const duoi = diem(180, 10, 100, 100);
    expect([gan(tren.x, 100), gan(tren.y, 90)]).toEqual([true, true]);
    expect([gan(phai.x, 110), gan(phai.y, 100)]).toEqual([true, true]);
    expect([gan(duoi.x, 100), gan(duoi.y, 110)]).toEqual([true, true]);
  });

  it("vòng năm: Hạ chí ở đỉnh, Đông chí ở đáy; vòng ngày: giữa trưa ở đỉnh, nửa đêm ở đáy", () => {
    expect([90, 180, 270, 0, 315].map(gocVongNam)).toEqual([0, 90, 180, 270, 225]);
    expect([12, 18, 0, 6, 23].map(gocVongNgay)).toEqual([0, 90, 180, 270, 165]);
  });

  it("tháng Mười một chứa Đông chí, tháng Hai chứa Xuân phân, tháng Năm chứa Hạ chí", () => {
    expect([11, 2, 5, 8, 12, 1].map(kinhDoCuaThangAm)).toEqual([270, 0, 90, 180, 300, 330]);
  });

  it("cung và ô vòng đi qua nửa vòng thì bật cờ cung lớn", () => {
    expect(cung(0, 90, 10)).toContain(" 0 0 1 ");
    expect(cung(0, 270, 10)).toContain(" 0 1 1 ");
    expect(cung(350, 10, 10)).toContain(" 0 0 1 "); // qua mốc 0 vẫn là cung ngắn 20°
    expect(oVong(0, 30, 20, 10).endsWith("Z")).toBe(true);
  });
});

describe("hình trăng", () => {
  it("phần sáng: non 0, thượng huyền một nửa, tròn 1", () => {
    expect(gan(phanSang(0), 0)).toBe(true);
    expect(gan(phanSang(90), 0.5)).toBe(true);
    expect(gan(phanSang(180), 1)).toBe(true);
    expect(gan(phanSang(270), 0.5)).toBe(true);
  });

  it("đầu tháng sáng bên phải, cuối tháng sáng bên trái", () => {
    // Cờ thứ năm của cung ngoài: 1 là đi vòng bên phải, 0 là đi vòng bên trái.
    const co = (goc) => duongTrang(goc, 10).match(/A 10 10 0 0 (\d)/)[1];
    expect([co(45), co(135), co(225), co(315)]).toEqual(["1", "1", "0", "0"]);
  });

  it("nửa vành thì đường ranh thẳng đứng; non và tròn khác nhau ở phía đường ranh phồng ra", () => {
    const ranh = (goc) => duongTrang(goc, 10).match(/A ([\d.]+) 10 0 0 (\d) \S+ \S+ Z$/);
    expect(Number(ranh(90)[1])).toBeLessThan(0.1);
    expect(Number(ranh(180)[1])).toBe(10);
    expect(ranh(1)[2]).not.toBe(ranh(179)[2]);
    expect(ranh(181)[2]).not.toBe(ranh(359)[2]);
  });
});

describe("độ dài ngày", () => {
  it("Hà Nội: Đông chí ngắn nhất, Hạ chí dài nhất, hai ngày phân bằng mười hai giờ", () => {
    const dong = gioNgayDai(270);
    const ha = gioNgayDai(90);
    expect(dong).toBeGreaterThan(10.5);
    expect(dong).toBeLessThan(11);
    expect(ha).toBeGreaterThan(13);
    expect(ha).toBeLessThan(13.6);
    expect(gan(gioNgayDai(0), 12)).toBe(true);
    for (let k = 0; k < 360; k += 15) expect(gioNgayDai(k)).toBeGreaterThanOrEqual(dong - 1e-9);
  });

  it("xích đạo quanh năm mười hai giờ; gần cực có ngày trắng và đêm trắng", () => {
    expect(gan(gioNgayDai(90, 0), 12)).toBe(true);
    expect(gioNgayDai(90, 80)).toBe(24);
    expect(gioNgayDai(270, 80)).toBe(0);
  });

  it("khớp với số máy chủ đo cho Hà Nội, sai không quá mười phút", () => {
    // Máy chủ tính cả khúc xạ và bề rộng đĩa Mặt trời nên dài hơn phép hình học vài phút.
    const { mat_troi } = mau.nay.luc;
    expect(Math.abs(gioNgayDai(mat_troi.kinh_do, mau.nay.luc.luc.lat) * 3600 - mat_troi.ngay_dai_giay)).toBeLessThan(600);
  });
});

describe("lời đọc số", () => {
  it("giờ và ngày đọc thẳng trên chuỗi, không lệch theo múi giờ của máy người xem", () => {
    expect(docGio("2026-12-23T06:29:50+07:00")).toBe("06:29");
    expect(docGio("1990-05-17T08:30:00+08:00")).toBe("08:30");
    expect(gioThapPhan("2026-12-23T17:30:00+07:00")).toBe(17.5);
    expect(docNgay("2026-12-23T06:29:50+07:00")).toBe("23/12/2026");
    expect(docNgayNgan("2027-01-05T15:00:00+07:00")).toBe("05/01");
    expect([docGio(null), docNgay(""), docNgayNgan(undefined), gioThapPhan(null)]).toEqual(["--", "--", "--", null]);
  });

  it("độ dài và chênh lệch", () => {
    expect(docDoDai(39081)).toBe("10 giờ 51 phút");
    expect(docDoDai(43200)).toBe("12 giờ 00 phút");
    expect(docDoDai(null)).toBe("--");
    expect(docChenh(1)).toBe("dài hơn hôm qua 1 giây");
    expect(docChenh(-75)).toBe("ngắn hơn hôm qua 1 phút 15 giây");
    expect(docChenh(0)).toBe("bằng hôm qua");
    expect(docChenh(null)).toBe("");
  });

  it("số dùng dấu phẩy, số ngày dưới một ngày đổi ra giờ", () => {
    expect(docSo(271.82)).toBe("271,8");
    expect(docSo(99.7, 0)).toBe("100");
    expect(docSo(null)).toBe("--");
    expect(docSoNgay(12.9)).toBe("13 ngày");
    expect(docSoNgay(0.5)).toBe("12 giờ");
    expect(docSoNgay(0.001)).toBe("1 giờ");
  });

  it("ngày và tháng âm gọi theo lối thường", () => {
    expect([1, 10, 11, 15, 30].map(tenNgayAm)).toEqual(["mồng 1", "mồng 10", "11", "rằm", "30"]);
    expect([1, 4, 11, 12].map(tenThangAm)).toEqual(["Giêng", "Tư", "Mười một", "Chạp"]);
  });

  it("vị trí hành tinh và chi của một cặp can chi", () => {
    expect(viTriThienThe({ sign: "capricorn", sign_degree: 1.8 })).toBe("Ma Kết 2°");
    expect(viTriThienThe(null)).toBe("--");
    expect(chiCua("Bính Ngọ")).toBe("Ngọ");
    expect(chiCua("")).toBe("");
  });
});

describe("câu mở đầu", () => {
  it("nói ba điều đang diễn ra, lấy từ dữ liệu máy chủ", () => {
    const cau = cauMoDau(mau.nay.luc);
    expect(cau).toHaveLength(3);
    expect(cau[0]).toBe("Mặt trời đang ở tiết Đông chí, ngày thứ 2.");
    expect(cau[1]).toMatch(/^Trăng tròn, sáng \d+%\.$/);
    expect(cau[2]).toBe(mau.nay.luc.tu_truong.loi);
  });

  it("không có số đo từ trường thì không nói gì về từ trường", () => {
    expect(cauMoDau({ ...mau.nay.luc, tu_truong: null })).toHaveLength(2);
    expect(cauMoDau(null)).toEqual([]);
  });

  it("ngày đầu của một tiết thì nói là vừa tới", () => {
    const luc = structuredClone(mau.nay.luc);
    luc.mat_troi.tiet_khi.da_qua_ngay = 0.3;
    expect(cauMoDau(luc)[0]).toBe("Mặt trời vừa tới tiết Đông chí hôm nay.");
  });
});

describe("phép Mai Hoa viết ra từng dòng", () => {
  it("cộng lại bằng tay ra đúng quẻ máy chủ đã tính", () => {
    const phep = mau.nay.luc.mai_hoa.phep_tinh;
    const [tren, duoi, hao] = buocMaiHoa(phep);
    expect(tren.tinh).toBe("năm Ngọ 7 + tháng 11 + ngày 15 = 33");
    expect(tren.ket).toBe(`chia 8 dư ${phep.upper_num}`);
    expect(tren.ra).toBe(phep.upper_trigram);
    expect(duoi.tinh).toBe("33 + giờ Hợi 12 = 45");
    expect(duoi.ket).toBe(`chia 8 dư ${phep.lower_num}`);
    expect(duoi.ra).toBe(phep.lower_trigram);
    expect(hao.ket).toBe(`chia 6 dư ${phep.moving_line}`);
  });

  it("chia hết thì lấy chính số chia (8 là Khôn, 6 là hào trên cùng)", () => {
    const buoc = buocMaiHoa({ year_branch_idx: 1, lunar_month: 1, lunar_day: 6, hour_branch_idx: 4, upper_trigram: "Khôn", lower_trigram: "Chấn" });
    expect(buoc[0].ket).toBe("chia 8 dư 8");
    expect(buoc[2].ket).toBe("chia 6 dư 6");
    expect(buocMaiHoa(null)).toEqual([]);
  });
});

describe("lúc sinh đặt cạnh lúc này", () => {
  const kq = soVoiLucSinh(mau.sinh.luc, mau.nay.luc, mau.sinh.sky, mau.nay.sky);

  it("tuổi mụ đếm theo năm âm lịch, năm sinh đã là một tuổi", () => {
    expect(kq.tuoiMu).toBe(37);
    expect(Math.floor(kq.tuoiNam)).toBe(36);
  });

  it("sinh nhật theo Mặt trời: 17/5 cách 23/12 chừng 145 ngày", () => {
    expect(kq.conNgaySinhNhat).toBeGreaterThan(140);
    expect(kq.conNgaySinhNhat).toBeLessThan(150);
  });

  it("Sao Mộc đã đi ba vòng, Sao Thổ một vòng", () => {
    const [moc, tho] = kq.hanhTinh;
    expect([moc.ten, moc.soVong, tho.ten, tho.soVong]).toEqual(["jupiter", 3, "saturn", 1]);
    expect(moc.lucSinh).toBe("Cự Giải 10°");
    expect(tho.lucSinh).toBe("Ma Kết 25°");
    for (const h of kq.hanhTinh) {
      expect(h.phanVong).toBeGreaterThanOrEqual(0);
      expect(h.phanVong).toBeLessThan(1);
    }
  });

  it("năm Ngọ gặp năm Ngọ thì nhắc năm tuổi; không trùng gì thì không bịa ra điều trùng", () => {
    expect(kq.trung).toEqual(["Năm nay cùng chi Ngọ với năm sinh của bạn, dân gian gọi là năm tuổi."]);
    const khac = structuredClone(mau.sinh.luc);
    khac.mat_trang.nam_am_can_chi = "Tân Mùi";
    khac.mat_trang.nam_am = 1991;
    expect(soVoiLucSinh(khac, mau.nay.luc, mau.sinh.sky, mau.nay.sky).trung).toEqual([]);
  });

  it("em bé vừa sinh năm nay không bị gọi là đang năm tuổi", () => {
    const kq0 = soVoiLucSinh(mau.nay.luc, mau.nay.luc, mau.nay.sky, mau.nay.sky);
    expect(kq0.trung.some((c) => c.includes("năm tuổi"))).toBe(false);
    expect(kq0.tuoiMu).toBe(1);
  });

  it("thiếu một trong hai bức ảnh, hoặc ngày sinh ở tương lai, thì không so", () => {
    expect(soVoiLucSinh(null, mau.nay.luc)).toBeNull();
    expect(soVoiLucSinh(mau.nay.luc, mau.sinh.luc)).toBeNull();
  });
});
