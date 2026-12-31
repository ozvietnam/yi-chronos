/**
 * Danh sách câu sách khớp với lá số (trang Tứ Trụ: hôn nhân, sự nghiệp, tài vận, sức khỏe).
 * Mỗi câu phải hiện nguyên văn, số trang, vì sao khớp và bao nhiêu lá cũng có dấu hiệu ấy; câu khớp với
 * hơn một phần ba số lá nằm trong mục gập; không có câu nào thì nói rõ là sổ chưa xét hết, không để trống.
 */
import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import LoiSachList from "./LoiSachList.vue";

const CAU = (ma, loai, tyLe, them = {}) => ({
  ma, loai, cau: `Câu sách ${ma}.`, trang: 469, vi_sao: `Vì sao ${ma}.`, ty_le: tyLe, chia_nhom: false, rong: tyLe > 35, ...them,
});

describe("LoiSachList", () => {
  let app, host;
  const dung = async (goi) => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LoiSachList, { goi, tieuDe: "Câu của chương «Hôn nhân» khớp với lá này" });
    app.mount(host);
    await nextTick();
  };
  afterEach(() => { app?.unmount(); host?.remove(); });

  it("hiện nguyên văn, số trang, vì sao khớp và tỉ lệ lá", async () => {
    await dung({
      loi_sach: [CAU("a", "dan", 6.1), CAU("b", "khen", 14.4)],
      loi_sach_rong: [],
      tom_dem: { narrative: "Lá này khớp 1 câu sách khen, 1 câu sách dặn dè chừng." },
    });
    const chu = host.textContent;
    expect(chu).toContain("«Câu sách a.»");
    expect(chu).toContain("tr. 469");
    expect(chu).toContain("Vì sao a.");
    expect(chu).toContain("Khoảng 6,1% lá số cũng có dấu hiệu này.");
    expect(chu).toContain("Khoảng 14% lá số cũng có dấu hiệu này.");
    expect(chu).toContain("Sách dặn dè chừng");
    expect(chu).toContain("Sách khen");
    expect(chu).toContain("Lá này khớp 1 câu sách khen");
    expect(host.querySelectorAll("article.sg-cau").length).toBe(2);
    expect(host.querySelector("details")).toBeNull();
  });

  it("câu chia nhóm nói rõ bao nhiêu lá cùng nhóm; câu rộng nằm trong mục gập", async () => {
    await dung({
      loi_sach: [CAU("nhom", "ta", 47.1, { chia_nhom: true, rong: false })],
      loi_sach_rong: [CAU("rong", "dan", 51.8)],
      tom_dem: null,
    });
    const chinh = host.querySelector(".sg-khoi > article.sg-cau");
    expect(chinh.textContent).toContain("«Câu sách nhom.»");
    expect(chinh.textContent).toContain("khoảng 47% lá số ở cùng nhóm với lá này");
    expect(chinh.textContent).not.toContain("cũng có dấu hiệu này");
    const gap = host.querySelector("details.sg-rong");
    expect(gap.querySelector("summary").textContent).toContain("1 câu khớp với hơn một phần ba số lá");
    expect(gap.textContent).toContain("«Câu sách rong.»");
    expect(gap.textContent).toContain("52% lá số");
  });

  it("không câu nào khớp thì nói rõ, không để trống", async () => {
    await dung({ loi_sach: [], loi_sach_rong: [], tom_dem: { narrative: "Lá này khớp 0 câu." } });
    expect(host.textContent).toContain("Không có câu nào trong sổ khớp với lá này");
    expect(host.querySelectorAll("article.sg-cau").length).toBe(0);
  });

  it("giữ 2 chữ số thập phân khi dưới 1% và gắn nhãn cùng điều kiện gốc khi trùng", async () => {
    await dung({
      loi_sach: [
        CAU("hiem", "khen", 0.31),
        CAU("sieu_hiem", "ta", 0.05, { cung_dieu_kien_voi: ["b", "c"] }),
        CAU("don", "ta", 8.9, { cung_dieu_kien_voi: [] }),
      ],
      loi_sach_rong: [],
      tom_dem: { narrative: "Lá này khớp 3 câu (3 câu trên tương ứng 2 điều kiện gốc khác nhau)." },
    });
    expect(host.textContent).toContain("Khoảng 0,31% lá số cũng có dấu hiệu này.");
    expect(host.textContent).toContain("Khoảng 0,05% lá số cũng có dấu hiệu này.");
    expect(host.textContent).toContain("Khoảng 8,9% lá số cũng có dấu hiệu này.");
    const notes = host.querySelectorAll('[data-test="cung-dieu-kien-note"]');
    expect(notes.length).toBe(1);
    expect(notes[0].textContent).toContain("Cùng điều kiện gốc với 2 câu khác trong mục này");
  });
});
