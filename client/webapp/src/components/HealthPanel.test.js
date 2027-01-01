import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { dongYFull } from "../lib/api";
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
