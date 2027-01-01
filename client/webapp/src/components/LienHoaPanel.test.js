import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { castLienHoa } from "../lib/api";
import { activePerson } from "../stores/userDataStore.js";
import LienHoaPanel from "./LienHoaPanel.vue";

vi.mock("../lib/api", () => ({
  castLienHoa: vi.fn(),
}));

vi.mock("../stores/userDataStore.js", async () => {
  const { ref } = await import("vue");
  return { activePerson: ref(null) };
});

let mounted = [];

afterEach(() => {
  mounted.splice(0).forEach(({ app, host }) => {
    app.unmount();
    host.remove();
  });
  activePerson.value = null;
  vi.clearAllMocks();
});

const SAMPLE_SPREAD = {
  method_id: "lien-hoa-don-phap",
  source_ref: "Liên Hoa Độn Pháp",
  question_text: "Kiểm tra hiển thị tỷ lệ nền",
  gender: "nam",
  input: { number_right_hand: 3, number_left_hand: 5, right_quai_num: 3, left_quai_num: 5, initial_hao: 2 },
  ta_reference_trigram: "Ly",
  ta_reference_element: "Hỏa",
  dot_count: 3,
  khong_thoi_count: 13,
  completed: true,
  note: "Chuỗi hoàn thành mẫu.",
  khong_thoi: [
    {
      index: 1,
      label: "Tiên đề",
      upper_num: 3,
      lower_num: 5,
      hao: 2,
      chanh: { name_vi: "Hỏa Phong Đỉnh", king_wen_index: 50, binary: "101110" },
      ho: { name_vi: "Trạch Thiên Quải", king_wen_index: 43, binary: "011111" },
      bien: { name_vi: "Hỏa Sơn Lữ", king_wen_index: 56, binary: "101100" },
      ta_side: "upper",
      ta_trigram: "Ly",
      su_side: "lower",
      su_trigram: "Tốn",
      chu_su: "TA",
      chu_su_name: "Quẻ Chủ",
      menh_cung: "Đoài",
      menh_cung_side: "upper",
      tagged: [
        { position: "chanh_upper", trigram: "Ly", element: "hỏa", luc_than: "TA", luc_than_name: "Quẻ Chủ" },
        { position: "chanh_lower", trigram: "Tốn", element: "mộc", luc_than: "P", luc_than_name: "Phụ Mẫu" },
        { position: "ho_upper", trigram: "Đoài", element: "kim", luc_than: "T", luc_than_name: "Thê Tài" },
        { position: "ho_lower", trigram: "Càn", element: "kim", luc_than: "T", luc_than_name: "Thê Tài" },
        { position: "bien_upper", trigram: "Ly", element: "hỏa", luc_than: "TA", luc_than_name: "Quẻ Chủ" },
        { position: "bien_lower", trigram: "Cấn", element: "thổ", luc_than: "C", luc_than_name: "Tử Tôn" },
      ],
    },
  ],
  luan_su: {
    composed_summary: "Tóm tắt mẫu để kiểm tra hiển thị.",
    menh_cung_lt: "T",
    menh_cung_lt_name: "Thê Tài",
    chanh_dang_tien_de: "TA/P",
    domain_readings: [
      {
        domain: "marriage",
        domain_vi: "Hôn nhân",
        verdict: "Bất thành / bất thường",
        explanation: "Mô tả mẫu theo cổ pháp.",
        evidence: [],
      },
    ],
  },
  luan_su_deeper: {
    extra_domain_readings: [],
    per_kts_narratives: [],
    composed_synthesis_full: "Tổng kết mẫu.",
  },
};

async function flushPromises() {
  for (let i = 0; i < 4; i++) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("LienHoaPanel — ghi chú tỷ lệ nền 192 trạng thái gieo tay (Đợt 195)", () => {
  it("hiển thị minh bạch thiên lệch Hổ quái 6,20× và tỷ lệ nền sau khi gieo quẻ", async () => {
    castLienHoa.mockResolvedValue({ lien_hoa_state: SAMPLE_SPREAD });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LienHoaPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const inputs = host.querySelectorAll('input[type="number"]');
    inputs[0].value = "3";
    inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "5";
    inputs[1].dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();

    const drawer = host.querySelector('[data-test="lien-hoa-base-rate-drawer"]');
    expect(drawer?.tagName).toBe("DETAILS");
    expect(drawer?.getAttribute("data-tier")).toBe("3");
    expect(drawer?.hasAttribute("open")).toBe(false);
    const note = host.querySelector('[data-test="lien-hoa-base-rate-note"]');
    expect(note).not.toBeNull();
    expect(note.textContent).toContain("192 trạng thái gieo tay");
    expect(note.textContent).toContain("Mệnh cung từ Hổ quái");
    expect(note.textContent).toContain("6,20×");
    expect(note.textContent).toContain("64,58%");
    expect(note.textContent).toContain("101/192 (52,60%)");
    expect(note.textContent).toContain("62/192 (32,29%)");
    expect(note.textContent).toContain("28/192 (14,58%)");
    expect(note.textContent).toContain("không phải kết luận định mệnh");

    const { BAT_QUAI_HINH_TUONG, layHinhTuongQuai } = await import("../lib/batQuaiHinhTuong.js");
    expect(Object.keys(BAT_QUAI_HINH_TUONG)).toHaveLength(8);
    for (let i = 1; i <= 8; i += 1) {
      const q = layHinhTuongQuai(i);
      expect(q?.so).toBe(i);
      expect(q.thien_nhien.length).toBeGreaterThan(10);
      expect(q.doi_song_2027.length).toBeGreaterThan(10);
      expect(q.cam_lai.length).toBeGreaterThan(10);
      expect(`${q.nhan} ${q.thien_nhien} ${q.doi_song_2027} ${q.cam_lai}`.toLowerCase()).not.toMatch(/chết chóc|tai họa|đại hung|chắc chắn|đoán vận/);
    }
    expect(layHinhTuongQuai("Đoài".normalize("NFD"))?.ten).toBe("Đoài");
    expect(layHinhTuongQuai("toString")).toBeNull();
    expect(layHinhTuongQuai("__proto__")).toBeNull();
    expect(layHinhTuongQuai(Object.create(null))).toBeNull();
    expect(layHinhTuongQuai("0x3")).toBeNull();
    expect(layHinhTuongQuai([1])).toBeNull();
    expect(layHinhTuongQuai(0)).toBeNull();
    expect(layHinhTuongQuai(9)).toBeNull();
    expect(layHinhTuongQuai(null)).toBeNull();
    expect(layHinhTuongQuai(undefined)).toBeNull();
    expect(Object.isFrozen(BAT_QUAI_HINH_TUONG)).toBe(true);
    const card = host.querySelector('[data-test="lien-hoa-dual-imagery"]');
    expect(card).not.toBeNull();
    expect(card.textContent).toContain("Quẻ Ly");
    expect(card.textContent).toContain("Thiên nhiên:");
    expect(card.textContent).toContain("Đời sống 2027:");
    expect(card.textContent).toContain("Cách giữ nhịp:");
    expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    const pdfLink = host.querySelector('a[href="/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/export-pdf"]');
    expect(pdfLink?.textContent).toContain("Lục Hào · Mai Hoa · Liên Hoa Thực Chứng v1.0");
    expect(pdfLink?.getAttribute("target")).toBe("_blank");
    expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
  });

  it("sao chép tóm tắt quẻ Liên Hoa không kèm câu hỏi riêng tư, có aria-live và xóa khi gieo lại", async () => {
    const origClip = navigator.clipboard;
    const copied = [];
    try {
      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
      });
      castLienHoa.mockResolvedValue({ lien_hoa_state: SAMPLE_SPREAD });
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp({ render: () => h(LienHoaPanel) });
      app.mount(host);
      mounted.push({ app, host });
      await nextTick();

      const inputs = host.querySelectorAll('input[type="number"]');
      inputs[0].value = "3";
      inputs[0].dispatchEvent(new Event("input"));
      inputs[1].value = "5";
      inputs[1].dispatchEvent(new Event("input"));
      const qInput = host.querySelector('input[type="text"]');
      expect(qInput).toBeTruthy();
      qInput.value = "Câu hỏi riêng tư không được lộ";
      qInput.dispatchEvent(new Event("input"));
      await nextTick();

      host.querySelector(".apply-btn").click();
      await flushPromises();

      const copyBtn = host.querySelector('[data-test="lh-copy-btn"]');
      expect(copyBtn).toBeTruthy();
      copyBtn.click();
      await flushPromises();

      expect(copied.length).toBe(1);
      expect(copied[0]).toContain("Quẻ Liên Hoa Độn Pháp:");
      expect(copied[0]).toContain("kinhdich.online");
      expect(copied[0]).not.toContain("Câu hỏi riêng tư không được lộ");
      const status = host.querySelector('[data-test="lh-copy-status"]');
      expect(status?.getAttribute("role")).toBe("status");
      expect(status?.getAttribute("aria-live")).toBe("polite");

      Object.defineProperty(navigator, "clipboard", {
        configurable: true,
        value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
      });
      copyBtn.click();
      await flushPromises();
      expect(host.querySelector('[data-test="lh-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");

      const resetBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Gieo lại"));
      expect(resetBtn).toBeTruthy();
      resetBtn.click();
      await nextTick();
      expect(host.querySelector('[data-test="lh-copy-status"]')).toBeNull();
    } finally {
      Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
    }
  });

  it("gửi hồ sơ Bát Tự đang mở (giữ nguyên Etc/GMT-8) và hiển thị ngăn đối chiếu chéo đóng sẵn, không lộ ngày sinh (Đợt 430)", async () => {
    activePerson.value = {
      person_key: "p-test",
      birth_datetime_local: "1990-07-08 10:30",
      timezone: "Etc/GMT-8",
    };
    castLienHoa.mockResolvedValue({
      lien_hoa_state: SAMPLE_SPREAD,
      bat_tu_cross: {
        method_id: "lien_hoa_bat_tu_cross_v1",
        dai_van_cross: {
          ta_vs_dung_than: {
            summary_vi: "Hỏa sinh Thổ: mạch hỗ trợ thuận chiều.",
            rationale_vi: "Quẻ Chủ (Hỏa) sinh Dụng Thần (Thổ) nên nuôi mạch gốc.",
          },
          current_dai_van: {
            stem: "Ất",
            branch: "Sửu",
            start_age: 34,
            end_age: 43,
            ta_vs_stem: { summary_vi: "Mộc sinh Hỏa: được nguồn ngoài nâng đỡ." },
            ta_vs_branch: { summary_vi: "Hỏa sinh Thổ: mạch hỗ trợ thuận chiều." },
          },
        },
        branch_interactions: {
          count: 1,
          items: [
            {
              natal_position: "year",
              natal_position_vi: "trụ năm",
              natal_branch: "Ngọ",
              cast_position: "ngày gieo",
              cast_branch: "Tý",
              kind: "xung",
            },
          ],
          khong_vong: {
            void_branches: ["Tý", "Sửu"],
            hour_in_void: true,
            note_vi: "Giờ gieo Tý rơi vào Không Vong của ngày (Tý, Sửu).",
          },
          day_pillar_shift_note: "Giờ gieo nằm trong khung giờ Tý (23:00–00:59).",
          caution_vi: "Nhật chủ đang thiên nhẹ và thời điểm gieo có cặp Xung/Hình/Hại với lá gốc — nên giảm tốc.",
        },
        framing_note_vi: "Đối chiếu chéo Liên Hoa × Bát Tự để tham khảo nhịp phối hợp — không dự đoán cứng kết quả.",
      },
    });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LienHoaPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const inputs = host.querySelectorAll('input[type="number"]');
    inputs[0].value = "3";
    inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "5";
    inputs[1].dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();

    expect(castLienHoa).toHaveBeenCalledTimes(1);
    const callArg = castLienHoa.mock.calls[0][0];
    expect(callArg.birthDatetimeLocal).toBe("1990-07-08T10:30");
    expect(callArg.timezone).toBe("Etc/GMT-8");
    expect(callArg.castDatetimeLocal).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/);

    const cross = host.querySelector('[data-test="lien-hoa-bat-tu-cross"]');
    expect(cross?.tagName).toBe("DETAILS");
    expect(cross?.getAttribute("data-tier")).toBe("3");
    expect(cross?.hasAttribute("open")).toBe(false);
    const body = host.querySelector('[data-test="lien-hoa-bat-tu-cross-body"]').textContent;
    expect(body).toContain("Hỏa sinh Thổ");
    expect(body).toContain("Quẻ Chủ (Hỏa) sinh Dụng Thần (Thổ)");
    expect(body).toContain("Không Vong ngày gieo:");
    expect(body).toContain("Ranh giờ Tý:");
    expect(body).toContain("Ất Sửu");
    expect(body).toContain("34–43 tuổi");
    expect(body).toContain("trụ năm (Ngọ) ↔ ngày gieo (Tý): Xung");
    expect(body).toContain("Bản mệnh (can ngày)");
    expect(body).not.toContain("Nhật chủ");
    expect(body).not.toContain("1990-07-08");
    expect(body).not.toMatch(/[\u4e00-\u9fff]/);

    const resetBtn = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Gieo lại"));
    resetBtn.click();
    await nextTick();
    expect(host.querySelector('[data-test="lien-hoa-bat-tu-cross"]')).toBeNull();
  });

  it("không gửi birthDatetimeLocal khi chưa có hồ sơ hoặc định dạng sai (Đợt 430)", async () => {
    activePerson.value = { birth_datetime_local: "chưa rõ", timezone: "Asia/Ho_Chi_Minh" };
    castLienHoa.mockResolvedValue({ lien_hoa_state: SAMPLE_SPREAD });
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({ render: () => h(LienHoaPanel) });
    app.mount(host);
    mounted.push({ app, host });
    await nextTick();

    const inputs = host.querySelectorAll('input[type="number"]');
    inputs[0].value = "3";
    inputs[0].dispatchEvent(new Event("input"));
    inputs[1].value = "5";
    inputs[1].dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector(".apply-btn").click();
    await flushPromises();

    const callArg = castLienHoa.mock.calls[0][0];
    expect(callArg.birthDatetimeLocal).toBeUndefined();
    expect(callArg.timezone).toBeUndefined();
    expect(host.querySelector('[data-test="lien-hoa-bat-tu-cross"]')).toBeNull();
  });
});
