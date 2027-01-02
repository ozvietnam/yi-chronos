import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import BatTuDeepCausalCard from "./BatTuDeepCausalCard.vue";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const mountedApps = [];

function mountCard(props) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(BatTuDeepCausalCard, props);
  app.mount(host);
  mountedApps.push({ app, host });
  return { host, app };
}

async function flush(times = 5) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

function makeResponse({ ok = true, status = 200, jsonImpl } = {}) {
  return {
    ok,
    status,
    json: jsonImpl || (async () => ({})),
  };
}

function samplePayload(overrides = {}) {
  const longStep1 =
    "Gốc khí ví như mạch nước ngầm chảy đều dưới lớp đất cát pha đá cuội: bên ngoài trông phẳng lặng nhưng bên trong vẫn giữ sức đẩy bền bỉ qua từng mùa khô nóng, chỉ cần có rãnh dẫn đúng là tự tụ thành dòng rõ ràng không cần gồng ép hay chen lấn ồn ào trong đám đông.";
  const longStep2 =
    "Khi gặp tình huống áp lực cao hoặc lời thúc giục từ nhiều phía, phản xạ quen thuộc là ôm trọn phần việc khó về phía mình để giữ nhịp chung ổn định, thà chậm lại một bước tự kiểm tra từng chi tiết chứ không muốn bàn giao vội khi chưa thật sự yên tâm về nền móng.";
  const longStep3 =
    "Điểm vấp dễ gặp là càng cố giữ chuẩn riêng thì sức lực càng dàn mỏng ở khâu chốt việc. Lúc chuyển sang tách rõ từng phần nhỏ và trao quyền kiểm tra chéo cho người đồng hành tin cậy, nhịp sống và công việc liền nhẹ hẳn, giữ được độ sâu mà không bị kiệt sức cuối năm.";

  return {
    version: "0069-v1",
    hinh_tuong_doi_song:
      "**Cây tùng ven sườn đá** đón gió sớm mạnh nhưng bám rễ sâu qua từng kẽ nứt, càng qua mùa lạnh càng rõ dáng thẳng.",
    mach_nhan_qua: [
      { buoc: 1, nhan: "Gốc khí", noi_dung: longStep1 },
      { buoc: 2, nhan: "Phản xạ hành xử", noi_dung: longStep2 },
      { buoc: 3, nhan: "Điểm vấp & chuyển hóa", noi_dung: longStep3 },
    ],
    diem_roi_2027: {
      reference_year: 2027,
      can_chi_nam: "Đinh Mùi",
      dai_van_label: "Quý Tỵ (2023–2032)",
      tuong_tac:
        "Hỏa Thổ của năm Đinh Mùi khơi ấm mạch cũ trong đại vận Quý Tỵ, khiến những việc ấp ủ lâu ngày lộ rõ phần cần chọn lọc và dứt khoát.",
      huong_chuyen_hoa:
        "Giữ hai trụ chắc thay vì mở rộng dàn trải; ưu tiên hoàn tất bản việc lõi rồi mới mở bước tiếp vào nửa sau năm.",
    },
    trich_dan_goc: [
      {
        book_id: "bat-tu-trich-thien-tuy-nguyen-ban-pd",
        title_vi: "Trích Thiên Tủy (PUBLIC-DOMAIN)",
        ly_do_lien_ket: "Đối chiếu mạch khí gốc và thế nương tựa từ bản PUBLIC_DOMAIN.",
      },
      {
        book_id: "tu-binh-chan-thuyen-binh-chu-pd",
        title_vi: "Tử Bình Chân Thuyên Bình Chú",
        ly_do_lien_ket: "Soi thế điều tiết khi gặp năm Đinh Mùi trong đại vận hiện hành.",
      },
    ],
    ...overrides,
  };
}

afterEach(() => {
  while (mountedApps.length) {
    const entry = mountedApps.pop();
    entry.app.unmount();
    entry.host.remove();
  }
  document.body.innerHTML = "";
  vi.restoreAllMocks();
});

describe("BatTuDeepCausalCard (decisions/0069)", () => {
  it("không render khung rỗng khi luanSau null, rỗng hoặc thiếu cả hình tượng lẫn mạch nhân quả", async () => {
    const cases = [
      null,
      undefined,
      {},
      { hinh_tuong_doi_song: "   ", mach_nhan_qua: [] },
      {
        hinh_tuong_doi_song: "",
        mach_nhan_qua: [{ buoc: 1, nhan: "Gốc khí", noi_dung: "   " }],
      },
      {
        diem_roi_2027: {
          reference_year: 2027,
          can_chi_nam: "Đinh Mùi",
          tuong_tac: "Chỉ có năm mà thiếu cả gốc lẫn hình tượng.",
        },
        trich_dan_goc: [
          {
            book_id: "bat-tu-trich-thien-tuy-nguyen-ban-pd",
            title_vi: "Trích Thiên Tủy",
          },
        ],
      },
    ];

    for (const payload of cases) {
      const { host } = mountCard({ luanSau: payload });
      await flush(2);
      expect(host.querySelector('[data-test="btdc-card"]')).toBeNull();
      expect(host.textContent.trim()).toBe("");
    }
  });

  it("render trọn hình tượng sạch Markdown, 3 mắt xích nguyên vẹn, điểm rơi 2027 và ngăn sách đóng mặc định", async () => {
    const data = samplePayload();
    const { host } = mountCard({
      luanSau: data,
      heading: "Ba mắt xích đọc sâu",
    });
    await flush(2);

    const card = host.querySelector('[data-test="btdc-card"]');
    expect(card).not.toBeNull();
    expect(card.textContent).toContain("Ba mắt xích đọc sâu");

    const metaphor = host.querySelector('[data-test="btdc-metaphor"]');
    expect(metaphor).not.toBeNull();
    expect(metaphor.textContent).toContain("Cây tùng ven sườn đá đón gió sớm mạnh");
    expect(metaphor.textContent).not.toContain("**");

    const chain = host.querySelector('[data-test="btdc-chain"]');
    expect(chain).not.toBeNull();
    expect(chain.tagName).toBe("OL");
    const steps = chain.querySelectorAll("li[data-step]");
    expect(steps).toHaveLength(3);
    expect(steps[0].getAttribute("data-step")).toBe("1");
    expect(steps[0].textContent).toContain("Gốc khí");
    expect(steps[0].textContent).toContain(data.mach_nhan_qua[0].noi_dung);
    expect(steps[1].getAttribute("data-step")).toBe("2");
    expect(steps[1].textContent).toContain("Phản xạ hành xử");
    expect(steps[1].textContent).toContain(data.mach_nhan_qua[1].noi_dung);
    expect(steps[2].getAttribute("data-step")).toBe("3");
    expect(steps[2].textContent).toContain("Điểm vấp & chuyển hóa");
    expect(steps[2].textContent).toContain(data.mach_nhan_qua[2].noi_dung);

    const yearDrop = host.querySelector('[data-test="btdc-year-drop"]');
    expect(yearDrop).not.toBeNull();
    expect(yearDrop.textContent).toContain("2027");
    expect(yearDrop.textContent).toContain("Đinh Mùi");
    expect(yearDrop.textContent).toContain("Quý Tỵ (2023–2032)");
    expect(yearDrop.textContent).toContain(data.diem_roi_2027.tuong_tac);
    expect(yearDrop.textContent).toContain(data.diem_roi_2027.huong_chuyen_hoa);

    const sources = host.querySelector('[data-test="btdc-sources"]');
    expect(sources).not.toBeNull();
    expect(sources.tagName).toBe("DETAILS");
    expect(sources.hasAttribute("open")).toBe(false);
    expect(sources.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(sources.textContent).toContain("cổ thư phạm vi công cộng");
    expect(card.textContent).not.toContain("0069-v1");
  });

  it("mở ngăn sách, bấm nút sách gọi đúng BookSourceModal và che sạch PUBLIC-DOMAIN", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({
        jsonImpl: async () => ({
          status: "ok",
          title: "Trích Thiên Tủy",
          author: "Cổ thư PUBLIC-DOMAIN",
          subject_label: "Bát Tự",
          public_domain: true,
          source_license_spdx: "PUBLIC_DOMAIN",
          content_md: "## Luận gốc\n\nKhí thanh thì mạch thuận theo mùa.",
        }),
      }),
    );

    const { host } = mountCard({ luanSau: samplePayload() });
    await flush(2);

    const sources = host.querySelector('[data-test="btdc-sources"]');
    sources.setAttribute("open", "");
    await flush(2);

    const buttons = sources.querySelectorAll(".btdc-source-btn");
    expect(buttons).toHaveLength(2);

    buttons[0].focus();
    buttons[0].click();
    await flush();

    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/library/restored-books/bat-tu-trich-thien-tuy-nguyen-ban-pd/content",
      expect.objectContaining({ method: "GET" }),
    );

    const dialog = document.body.querySelector('[role="dialog"][aria-modal="true"]');
    expect(dialog).not.toBeNull();
    expect(dialog.textContent).toContain("Trích Thiên Tủy");
    expect(dialog.textContent).toContain("Khí thanh thì mạch thuận theo mùa.");
    expect(dialog.textContent).toContain("cổ thư phạm vi công cộng");
    expect(dialog.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    dialog.querySelector(".bsm-close").click();
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(buttons[0]);
  });

  it("gắn nhiều instance cùng lúc không bị trùng id DOM và giữ đúng aria-labelledby", async () => {
    const first = mountCard({ luanSau: samplePayload() });
    const second = mountCard({ luanSau: samplePayload() });
    await flush(2);

    const allIds = [...document.querySelectorAll("[id]")].map((el) => el.id);
    expect(allIds.length).toBeGreaterThanOrEqual(4);
    expect(new Set(allIds).size).toBe(allIds.length);

    for (const entry of [first, second]) {
      const card = entry.host.querySelector('[data-test="btdc-card"]');
      const cardLabelId = card.getAttribute("aria-labelledby");
      expect(cardLabelId).toBeTruthy();
      expect(entry.host.querySelector(`#${cardLabelId}`)).not.toBeNull();

      const yearDrop = entry.host.querySelector('[data-test="btdc-year-drop"]');
      const yearLabelId = yearDrop.getAttribute("aria-labelledby");
      expect(yearLabelId).toBeTruthy();
      expect(entry.host.querySelector(`#${yearLabelId}`)).not.toBeNull();
    }
  });

  it("chặn tuyệt đối book_id rác chứa .., /, khoảng trắng, ký tự hoa hoặc gạch dưới", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const dirtySources = [
      { book_id: "../etc/passwd", title_vi: "Lỗi đường dẫn" },
      { book_id: "bat-tu/secret", title_vi: "Lỗi dấu chéo" },
      { book_id: "bat tu co khoang trang", title_vi: "Lỗi khoảng trắng" },
      { book_id: " bat-tu-dau-cach", title_vi: "Lỗi dấu cách đầu" },
      { book_id: "bat-tu..loi", title_vi: "Lỗi hai chấm" },
      { book_id: "Bat-Tu-Hoa", title_vi: "Lỗi chữ hoa" },
      { book_id: "bat_tu_underscore", title_vi: "Lỗi gạch dưới" },
      { book_id: "", title_vi: "Lỗi rỗng" },
      { book_id: null, title_vi: "Lỗi null" },
      { book_id: "a".repeat(161), title_vi: "Lỗi quá dài" },
    ];

    const onlyDirty = mountCard({
      luanSau: samplePayload({ trich_dan_goc: dirtySources }),
    });
    await flush(2);
    expect(onlyDirty.host.querySelector('[data-test="btdc-sources"]')).toBeNull();
    expect(onlyDirty.host.querySelectorAll(".btdc-source-btn")).toHaveLength(0);
    expect(fetchSpy).not.toHaveBeenCalled();

    const mixed = mountCard({
      luanSau: samplePayload({
        trich_dan_goc: [
          ...dirtySources,
          {
            book_id: "tu-binh-hop-le-01",
            title_vi: "Bản hợp lệ PUBLIC DOMAIN",
            ly_do_lien_ket: "Tham chiếu sạch.",
          },
        ],
      }),
    });
    await flush(2);
    const drawer = mixed.host.querySelector('[data-test="btdc-sources"]');
    expect(drawer).not.toBeNull();
    const btns = drawer.querySelectorAll(".btdc-source-btn");
    expect(btns).toHaveLength(1);
    expect(drawer.textContent).toContain("Bản hợp lệ cổ thư phạm vi công cộng");
    expect(drawer.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("tuân thủ kiểm tra tĩnh CSS, token --read-*, cỡ chữ >= 12px và rào cản bảo mật", () => {
    const vueSrc = fs.readFileSync(
      path.join(__dirname, "BatTuDeepCausalCard.vue"),
      "utf8",
    );
    const mainCss = fs.readFileSync(
      path.join(__dirname, "../styles/main.css"),
      "utf8",
    );

    expect(vueSrc).not.toMatch(/#[0-9a-fA-F]{3,8}\b/);
    expect(vueSrc).not.toMatch(/\brgba?\s*\(/i);
    expect(vueSrc).not.toMatch(/\bhsla?\s*\(/i);
    expect(vueSrc).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);
    expect(vueSrc).not.toContain("!important");
    expect(vueSrc).not.toContain("v-html");
    expect(vueSrc).not.toContain("innerHTML");
    expect(vueSrc).not.toContain("new RegExp(");
    expect(vueSrc).not.toContain("localStorage");
    expect(vueSrc).not.toContain("sessionStorage");
    expect(vueSrc).not.toMatch(/<(?:input|textarea)\b/i);
    expect(vueSrc).not.toMatch(/\bxu\b/i);
    expect(vueSrc).not.toMatch(/mua\s+gói/i);
    expect(vueSrc).not.toMatch(/\bchat\b/i);
    expect(vueSrc).not.toMatch(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/);

    const readTokensUsed = [...new Set(vueSrc.match(/--read-[a-z0-9-]+/g) || [])];
    expect(readTokensUsed.length).toBeGreaterThanOrEqual(8);
    for (const token of readTokensUsed) {
      expect(mainCss, `Thiếu định nghĩa token ${token}`).toContain(`${token}:`);
    }

    const remSizes = [...vueSrc.matchAll(/font-size:\s*([0-9.]+)rem/g)].map((m) =>
      Number(m[1]),
    );
    expect(remSizes.length).toBeGreaterThan(0);
    for (const sz of remSizes) {
      expect(sz, `Cỡ chữ ${sz}rem nhỏ hơn 12px`).toBeGreaterThanOrEqual(0.75);
    }

    const pxSizes = [...vueSrc.matchAll(/font-size:\s*([0-9.]+)px/g)].map((m) =>
      Number(m[1]),
    );
    for (const sz of pxSizes) {
      expect(sz, `Cỡ chữ ${sz}px nhỏ hơn 12px`).toBeGreaterThanOrEqual(12);
    }

    expect(vueSrc).toMatch(/\.btdc-sources-toggle\s*\{[\s\S]*min-height:\s*44px/);
    expect(vueSrc).toMatch(/\.btdc-source-btn\s*\{[\s\S]*min-height:\s*44px/);
    expect(vueSrc).toMatch(
      /@media\s*\(\s*prefers-reduced-motion:\s*reduce\s*\)\s*\{[\s\S]*\.btdc-sources-toggle[\s\S]*\.btdc-source-btn[\s\S]*transition:\s*none/,
    );
  });

  it("đóng modal và xóa activeSource khi đổi props.luanSau (A → B và A → null → B)", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({
        jsonImpl: async () => ({
          status: "ok",
          title: "Trích Thiên Tủy",
          public_domain: true,
          source_license_spdx: "PUBLIC_DOMAIN",
          content_md: "Khí thanh thì mạch thuận.",
        }),
      }),
    );

    const payloadRef = ref(samplePayload());
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({
      render: () => h(BatTuDeepCausalCard, { luanSau: payloadRef.value }),
    });
    app.mount(host);
    mountedApps.push({ app, host });
    await flush(2);

    const openModal = async () => {
      const drawer = host.querySelector('[data-test="btdc-sources"]');
      drawer.setAttribute("open", "");
      await flush(2);
      drawer.querySelector(".btdc-source-btn").click();
      await flush();
      expect(document.body.querySelector('[role="dialog"][aria-modal="true"]')).not.toBeNull();
    };

    // Trường hợp A → B
    await openModal();
    payloadRef.value = samplePayload({
      hinh_tuong_doi_song: "Cây trúc bên bờ suối giữ dáng thẳng giữa gió mùa.",
    });
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(host.querySelector('[data-test="btdc-metaphor"]').textContent).toContain(
      "Cây trúc bên bờ suối",
    );

    // Trường hợp A → null → B: modal không tự mở lại khi gắn lá B
    await openModal();
    payloadRef.value = null;
    await flush();
    expect(host.querySelector('[data-test="btdc-card"]')).toBeNull();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();

    payloadRef.value = samplePayload({
      hinh_tuong_doi_song: "Mặt hồ lặng sau cơn mưa thu.",
    });
    await flush();
    expect(host.querySelector('[data-test="btdc-card"]')).not.toBeNull();
    expect(host.querySelector('[data-test="btdc-metaphor"]').textContent).toContain(
      "Mặt hồ lặng sau cơn mưa thu.",
    );
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
  });

  it("ẩn con số năm khi reference_year thiếu hoặc ngoài 1..9999 (không gán cứng 2027)", async () => {
    const invalidYears = [undefined, null, "", 0, -5, 10000, 2027.5, true, false, "abc"];
    for (const badYear of invalidYears) {
      const { host } = mountCard({
        luanSau: samplePayload({
          diem_roi_2027: {
            reference_year: badYear,
            can_chi_nam: "Đinh Mùi",
            dai_van_label: "Quý Tỵ (2023–2032)",
            tuong_tac: "Xét trực tiếp theo can chi lưu niên.",
            huong_chuyen_hoa: "Giữ nhịp gọn và bền.",
          },
        }),
      });
      await flush(2);
      const yearDrop = host.querySelector('[data-test="btdc-year-drop"]');
      expect(yearDrop).not.toBeNull();
      expect(yearDrop.textContent).not.toContain("2027");
      expect(yearDrop.textContent).toContain("Điểm rơi theo năm");
      expect(yearDrop.textContent).toContain("Lưu niên: Đinh Mùi");
    }

    for (const validYear of [1, 2026, 9999]) {
      const { host } = mountCard({
        luanSau: samplePayload({
          diem_roi_2027: {
            reference_year: validYear,
            can_chi_nam: "Bính Ngọ",
            dai_van_label: "Quý Tỵ (2023–2032)",
            tuong_tac: "Tương tác hợp lệ.",
          },
        }),
      });
      await flush(2);
      const yearDrop = host.querySelector('[data-test="btdc-year-drop"]');
      expect(yearDrop.textContent).toContain(`Điểm rơi ${validYear}`);
      expect(yearDrop.textContent).toContain(`Lưu niên: Bính Ngọ · ${validYear}`);
    }
  });

  it("sanitizeText loại bỏ object/boolean/NaN và không bao giờ in [object Object]", async () => {
    const { host } = mountCard({
      heading: {},
      luanSau: {
        hinh_tuong_doi_song: {},
        mach_nhan_qua: [
          { buoc: 1, nhan: {}, noi_dung: "Mạch nước ngầm giữ nhịp ổn định." },
          { buoc: 2, nhan: "Phản xạ", noi_dung: {} },
          { buoc: 3, nhan: true, noi_dung: Number.NaN },
        ],
        diem_roi_2027: {
          reference_year: 2027,
          can_chi_nam: {},
          dai_van_label: [],
          tuong_tac: {},
          huong_chuyen_hoa: true,
        },
        trich_dan_goc: [
          {
            book_id: "tu-binh-hop-le-01",
            title_vi: {},
            ly_do_lien_ket: {},
          },
        ],
      },
    });
    await flush(2);
    const card = host.querySelector('[data-test="btdc-card"]');
    expect(card).not.toBeNull();
    expect(card.textContent).not.toContain("[object Object]");
    expect(card.textContent).not.toContain("NaN");
    expect(card.textContent).not.toContain("true");
    expect(card.textContent).toContain("Mạch nhân quả ba mắt xích");
    expect(card.textContent).toContain("Gốc khí");
    expect(host.querySelectorAll("li[data-step]")).toHaveLength(1);
    expect(host.querySelector('[data-test="btdc-year-drop"]')).toBeNull();
    expect(host.querySelector('[data-test="btdc-sources"]').textContent).toContain(
      "Cổ thư tham chiếu",
    );
  });

  it("không lặp tiền tố 'Đại vận:' khi dai_van_label đã bắt đầu bằng 'Chưa' hoặc 'Đã qua'", async () => {
    const cases = [
      {
        label: "Chưa vào đại vận chính (khởi vận tuổi 3)",
        expected: "Chưa vào đại vận chính (khởi vận tuổi 3)",
        forbidden: "Đại vận: Chưa",
      },
      {
        label: "Chưa xác định đại vận (chưa truyền tuổi, khởi vận tuổi 3)",
        expected: "Chưa xác định đại vận (chưa truyền tuổi, khởi vận tuổi 3)",
        forbidden: "Đại vận: Chưa",
      },
      {
        label: "Đã qua 8 đại vận lập sẵn (sau tuổi 82)",
        expected: "Đã qua 8 đại vận lập sẵn (sau tuổi 82)",
        forbidden: "Đại vận: Đã qua",
      },
      {
        label: "Quý Tỵ (2023–2032)",
        expected: "Đại vận: Quý Tỵ (2023–2032)",
        forbidden: null,
      },
    ];

    for (const c of cases) {
      const { host } = mountCard({
        luanSau: samplePayload({
          diem_roi_2027: {
            reference_year: 2027,
            can_chi_nam: "Đinh Mùi",
            dai_van_label: c.label,
            tuong_tac: "Đối chiếu chặng hiện tại.",
          },
        }),
      });
      await flush(2);
      const pill = host.querySelector(".btdc-pill-soft");
      expect(pill).not.toBeNull();
      expect(pill.textContent.trim()).toBe(c.expected);
      if (c.forbidden) {
        expect(pill.textContent).not.toContain(c.forbidden);
      }
    }
  });
});
