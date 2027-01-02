import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { batTuSucKhoeSau, dongYCauNoiSucKhoe, dongYFull } from "../lib/api";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";
import HealthPanel from "./HealthPanel.vue";

vi.mock("../lib/api", () => ({
  batTuSucKhoeSau: vi.fn(),
  dongYFull: vi.fn(),
  dongYMonthlyHealth: vi.fn(),
  dongYCauNoiSucKhoe: vi.fn(),
}));

vi.mock("../stores/useActivePersonBirth.js", () => ({
  useActivePersonBirth: (birthRef) => {
    birthRef.value = "1995-07-15T10:00";
  },
}));

let mounted = [];

afterEach(() => {
  mounted.splice(0).forEach(({ app, host }) => {
    app.unmount();
    host.remove();
  });
  vi.clearAllMocks();
});

const SAMPLE_DONG_Y = {
  tang_phu_chan_doan: {
    result: {
      matched_que_list: [{ hieu: "☰", que: "Càn", so_tien_thien: 1, hanh: "Kim", tang: "Phế", co_the: "da" }],
      primary_que: "Càn",
      primary_tang: "Phế",
      primary_hanh: "Kim",
      primary_bieu_hien_yeu: [],
      related_tang_via_sinh_khac: [],
    },
  },
  kinh_lac: { result: null },
  am_duong: {
    result: {
      am_count: 2,
      duong_count: 6,
      am_duong_ratio: "thiên dương (dương thắng)",
      nhiet_count: 4,
      han_count: 0,
      nhiet_han_balance: "thiên nhiệt (nóng)",
      nguyen_am_vs_nguyen_duong: "Cân đối mẫu",
      advice_thuc_pham: ["Ăn cân đối"],
      advice_van_dong: ["Vận động đều"],
      advice_giac_ngu: ["Ngủ sớm"],
    },
  },
  lieu_phap_tuong_so: {
    result: {
      primary_formula: {
        tuong_so: "820",
        y_nghia: "Mẫu kiểm tra",
        phan_tich: "Phân tích mẫu",
        chi_dinh: [],
        trich_sach: "Nguồn mẫu",
      },
      huong_dan_doc: "Đọc nhẹ nhàng",
      iron_rule_warning: "Không thay thế y học hiện đại.",
      matched_formulas: [],
    },
  },
  iron_rule_note: "Chỉ tham khảo cấu trúc khí.",
  sources: ["Hoàng Đế Nội Kinh"],
};

async function flushPromises() {
  for (let i = 0; i < 4; i++) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("HealthPanel — ghi chú tỷ lệ nền Âm Dương Cân Bằng (Đợt 199)", () => {
  it("hiển thị minh bạch thiên lệch Nhiệt/Hàn 16,00× và chẵn–lẻ Âm/Dương 62,50%", async () => {
    dongYFull.mockResolvedValue(SAMPLE_DONG_Y);
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-dy").click();
    await flushPromises();

    const drawer = host.querySelector('[data-test="am-duong-base-rate-drawer"]');
    expect(drawer?.tagName).toBe("DETAILS");
    expect(drawer?.getAttribute("data-tier")).toBe("3");
    expect(drawer?.hasAttribute("open")).toBe(false);
    const note = host.querySelector('[data-test="am-duong-base-rate-note"]');
    expect(note).not.toBeNull();
    expect(note.textContent).toContain("không phải chẩn đoán y khoa");
    expect(note.textContent).toContain("20.736");
    expect(note.textContent).toContain("19,75%");
    expect(note.textContent).toContain("16,00×");
    expect(note.textContent).toContain("1,23%");
    expect(note.textContent).toContain("62,50%");
    expect(note.textContent).toContain("37,50%");
    const pdfLink = host.querySelector('a[href="/api/library/restored-books/dong-y-hoang-cuc-thuc-chung-tong-hop/export-pdf"]');
    expect(pdfLink?.textContent).toContain("Đông Y · Sức Khỏe · Hoàng Cực Thực Chứng v1.0");
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
  });
});

describe("nguHanhHinhTuong & HealthPanel (0054)", () => {
  it("hỗ trợ đủ 5 hành và cả hai cách đặt dấu Thuỷ/Thủy, Hoả/Hỏa; từ chối prototype keys", () => {
    expect(layHinhTuongHanh("Thuỷ")?.ten).toBe("Thủy");
    expect(layHinhTuongHanh("Hoả")?.ten).toBe("Hỏa");
    expect(layHinhTuongHanh("Hỏa")?.ten).toBe("Hỏa");
    expect(layHinhTuongHanh("Mộc")?.ten).toBe("Mộc");
    expect(layHinhTuongHanh("Kim")?.ten).toBe("Kim");
    expect(layHinhTuongHanh("Thổ")?.ten).toBe("Thổ");
    expect(layHinhTuongHanh("toString")).toBeNull();
    expect(layHinhTuongHanh("__proto__")).toBeNull();
  });

  it("gộp 1 thẻ khi Tử Vi và Bát Tự cùng hành", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: true, do_tin: "cao" },
      hai_mat: {
        tu_vi_CAI_GI: { available: true, hanh_tang: "Thủy", cung: { vi_tri: "Tý", sao: [] }, tang: "thận", benh_co_nguon: [] },
        bat_tu_KHI_NAO: { available: true, the_trang: { the_element: "Thuỷ", tang_chu: "thận", manh_yeu: "nhược" }, thang_can_giu: [] },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge").click();
    await flushPromises();
    const cards = host.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Hai mắt cùng hành · Hành Thủy");
    expect(cards[0].textContent).toContain("Thiên nhiên:");
    expect(cards[0].textContent).toContain("Đời sống 2027:");
    expect(cards[0].textContent).toContain("Cách giữ nhịp:");
  });

  it("tách 2 thẻ khi hai mắt chỉ hai hành khác nhau", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: false, do_tin: "một mắt" },
      hai_mat: {
        tu_vi_CAI_GI: { available: true, hanh_tang: "Mộc", cung: { vi_tri: "Dần", sao: [] }, tang: "gan", benh_co_nguon: [] },
        bat_tu_KHI_NAO: { available: true, the_trang: { the_element: "Hoả", tang_chu: "tim", manh_yeu: "vượng" }, thang_can_giu: [] },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge").click();
    await flushPromises();
    const cards = host.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(2);
    expect(cards[0].textContent).toContain("Hành Mộc");
    expect(cards[1].textContent).toContain("Hành Hỏa");
  });

  it("ẩn thẻ hình tượng khi mắt chưa sẵn sàng (available: false)", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: false, do_tin: "chưa đủ dữ liệu" },
      hai_mat: {
        tu_vi_CAI_GI: { available: false, hanh_tang: "Mộc" },
        bat_tu_KHI_NAO: { available: false, the_trang: { the_element: "Hoả" } },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge").click();
    await flushPromises();
    expect(host.querySelector('[data-test="health-dual-imagery"]')).toBeNull();
  });

  it("chỉ hiện 1 thẻ của mắt sẵn sàng khi mắt còn lại available: false", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: false, do_tin: "một mắt" },
      hai_mat: {
        tu_vi_CAI_GI: { available: true, hanh_tang: "Kim", cung: { vi_tri: "Dậu", sao: [] }, tang: "phổi", benh_co_nguon: [] },
        bat_tu_KHI_NAO: { available: false, the_trang: { the_element: "Hoả" } },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge").click();
    await flushPromises();
    const cards = host.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Tử Vi · Tạng nền · Hành Kim");
  });

  it("chỉ hiện 1 thẻ Bát Tự khi mắt Tử Vi available: false", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: false, do_tin: "một mắt" },
      hai_mat: {
        tu_vi_CAI_GI: { available: false, hanh_tang: "Kim" },
        bat_tu_KHI_NAO: { available: true, the_trang: { the_element: "Hoả" } },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge").click();
    await flushPromises();
    const cards = host.querySelectorAll('[data-test="health-dual-imagery"] .hp-dual-card');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain("Bát Tự · Thể trạng · Hành Hỏa");
  });

  it("không hiển thị ký tự Hán ngũ hành trên tiêu đề Tạng phủ bẩm sinh & Tạng cần dưỡng (351-SK-02)", async () => {
    batTuSucKhoeSau.mockResolvedValue({
      suc_khoe_sau: {
        day_master_element: "thủy",
        constitution_tang: "Thận",
        constitution_the: "xương tủy",
        constitution_strength: "vượng",
        chan_thuong_input: "",
        weakness_tang_list: [
          { element: "kim", tang: "Phế", the: "da lông", reason: "Mẫu", bieu_hien: ["Khô da"] },
        ],
        dietary_duong: ["Uống đủ nước"],
        dietary_tranh: ["Đồ lạnh"],
        lifestyle: ["Ngủ trước 23h"],
        dai_van_hoi_phuc: "Ổn định.",
        iron_rule_note: "Chỉ tham khảo.",
      },
      markdown: "",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn")?.click();
    await flushPromises();
    const h3 = host.querySelector(".hp-snapshot h3")?.textContent || "";
    const h4 = host.querySelector(".hp-weakness-item h4")?.textContent || "";
    expect(h3).toBe("Tạng phủ bẩm sinh");
    expect(h4).toContain("Phế");
    expect(/[\u4e00-\u9fff]/.test(h3 + h4)).toBe(false);
    expect(host.querySelector('[data-test="health-sk-dm-plain"]')).toBeNull();
    expect(host.querySelector('[data-test="health-sk-weak-plain"]')).toBeNull();
  });

  it("hiện Cặp Hình Tượng Kép 2027 ở Sức khỏe sâu & vai trung vận Cầu nối khi API trả về (Đợt 385)", async () => {
    batTuSucKhoeSau.mockResolvedValue({
      suc_khoe_sau: {
        day_master_element: "thủy",
        day_master_plain: {
          tuong_thien_nhien: "Dòng sông mềm chảy vòng qua nhiều địa hình",
          tuong_doi_song_hien_dai: "Mạng lưới luân chuyển thông tin và phản hồi linh hoạt",
        },
        constitution_tang: "Thận",
        constitution_the: "xương tủy",
        constitution_strength: "yếu",
        chan_thuong_input: "",
        weakness_tang_list: [
          {
            element: "kim",
            tang: "Phế",
            the: "da lông",
            reason: "Mẫu",
            bieu_hien: ["Khô da"],
            plain_dual: { when_low: "Dễ thiếu ranh kết thúc, nên chốt danh sách ưu tiên gọn." },
          },
        ],
        dietary_duong: ["Uống đủ nước"],
        dietary_tranh: ["Đồ lạnh"],
        lifestyle: ["Ngủ trước 23h"],
        dai_van_hoi_phuc: "Ổn định.",
        iron_rule_note: "Nội dung chỉ tham khảo lối sống, không thay thế chẩn đoán hay điều trị y khoa.",
      },
      markdown: "",
    });
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      dong_thuan_tang: { khop_tang: true, do_tin: "cao" },
      hai_mat: {
        tu_vi_CAI_GI: { available: false },
        bat_tu_KHI_NAO: {
          available: true,
          the_trang: { tang_chu: "Thận", manh_yeu: "nhược", the_element: "Thủy" },
          khi_nam: {
            luc_khi: "Thiếu Âm",
            trung_van: "Thủy",
            trung_van_plain: { plain_role: "Kết nối và thích nghi" },
          },
          thang_can_giu: ["Tháng 11"],
        },
      },
      cau_noi: [],
      disclaimer: "Dưỡng phòng.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn")?.click();
    await flushPromises();
    const dmPlain = host.querySelector('[data-test="health-sk-dm-plain"]')?.textContent || "";
    const weakPlain = host.querySelector('[data-test="health-sk-weak-plain"]')?.textContent || "";
    expect(dmPlain).toContain("Dòng sông mềm chảy vòng qua nhiều địa hình");
    expect(dmPlain).toContain("Mạng lưới luân chuyển thông tin và phản hồi linh hoạt");
    expect(weakPlain).toContain("Dễ thiếu ranh kết thúc, nên chốt danh sách ưu tiên gọn.");
    expect(/[\u4e00-\u9fff]/.test(dmPlain + weakPlain)).toBe(false);

    host.querySelector(".hp-btn-bridge")?.click();
    await flushPromises();
    const tvText = host.querySelector('[data-test="health-bridge-trungvan"]')?.textContent || "";
    expect(tvText).toContain("trung vận Thủy · Kết nối và thích nghi");
  });

  it("gập trích dẫn cổ thư Cầu nối vào <details class='hp-tier3' data-tier='3'> đóng sẵn (PR #1912 follow-up)", async () => {
    dongYCauNoiSucKhoe.mockResolvedValue({
      status: "ok",
      hai_mat: {
        tu_vi_CAI_GI: {
          available: true,
          cung: { vi_tri: "Mùi", sao: ["Thái Âm"] },
          hanh_tang: "Thổ",
          tang: "tỳ-vị",
          benh_co_nguon: [{ noi_dung: "Lời cổ thư mẫu.", nguon: "Tư liệu cổ truyền" }],
          thoi_diem_sao: { rule: "THIÊN THƯƠNG (Cộng sự) hội sát." },
        },
        bat_tu_KHI_NAO: { available: false },
      },
      dong_thuan_tang: { khop_tang: false, do_tin: "một mắt" },
      cau_noi: [],
      disclaimer: "Không phải chẩn đoán y khoa.",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn-bridge")?.click();
    await flushPromises();

    const drawer = host.querySelector("details.hp-tier3[data-tier='3']");
    expect(drawer).not.toBeNull();
    expect(drawer.hasAttribute("open")).toBe(false);
    expect(drawer.textContent).toContain("Lời cổ thư mẫu.");
    expect(drawer.textContent).toContain("THIÊN THƯƠNG (Cộng sự) hội sát.");

    const warnInline = host.querySelector(".hp-warn-inline")?.textContent || "";
    expect(warnInline).toContain("Lá số nền có điểm cần giữ gìn sức khỏe hơn khi vận tới.");
    expect(warnInline).not.toContain("Nhịp năm này");
  });

  it("tách rõ từ khóa chấn thương và nhãn hành trong .hp-chan-thuong (Ca 400 Wave 54)", async () => {
    batTuSucKhoeSau.mockResolvedValue({
      suc_khoe_sau: {
        day_master_element: "thủy",
        constitution_tang: "Thận",
        constitution_the: "xương tủy",
        constitution_strength: "yếu",
        chan_thuong_input: "đau lưng và đầu gối",
        chan_thuong_analysis: {
          input: "đau lưng và đầu gối",
          matches: [
            { keyword: "lưng", element: "thủy", y_nghia: "Thận chủ lưng." },
            { keyword: "đầu gối", element: "mộc + thủy", y_nghia: "Gân và xương khớp." },
          ],
        },
        weakness_tang_list: [],
        dietary_duong: [],
        dietary_tranh: [],
        lifestyle: [],
        dai_van_hoi_phuc: "Ổn định.",
        iron_rule_note: "Chỉ tham khảo.",
      },
      markdown: "",
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(HealthPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    host.querySelector(".hp-btn")?.click();
    await flushPromises();
    const items = [...host.querySelectorAll(".hp-chan-thuong li")];
    expect(items).toHaveLength(2);
    expect(items[0].textContent).toContain("lưng — hành thủy");
    expect(items[0].textContent).not.toContain("lưng thủy");
    expect(items[0].querySelector(".hp-tag")?.textContent?.trim()).toBe("hành thủy");
    expect(items[1].textContent).toContain("đầu gối — hành mộc + thủy");
    expect(items[1].querySelector(".hp-tag")?.textContent?.trim()).toBe("hành mộc + thủy");
  });

  it("Ca 410: không còn rule font-size < 12px (px/rem) trong <style> của HealthPanel.vue", () => {
    const vuePath = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "HealthPanel.vue");
    const src = fs.readFileSync(vuePath, "utf8");
    const styleMatch = src.match(/<style[^>]*>([\s\S]*?)<\/style>/i);
    expect(styleMatch).not.toBeNull();
    const style = styleMatch[1];
    const decls = [...style.matchAll(/font-size\s*:\s*([^;}\n]+)/gi)];
    expect(decls.length).toBeGreaterThan(0);
    const sub12 = [];
    for (const m of decls) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem)$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem)\s*\*\s*var\([^)]+\)\s*\)$/i);
      const mm = plain || scaled;
      if (!mm) continue;
      const px = mm[2].toLowerCase() === "px" ? Number(mm[1]) : Number(mm[1]) * 16;
      if (px < 12) sub12.push(raw);
    }
    expect(sub12).toEqual([]);
  });
});
