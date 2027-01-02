/**
 * NhanTuongPanel.test.js — Kiểm thử giao diện Viện Nhân Tướng Thực Chứng:
 * - Chế độ mặc định SVG không cần ảnh (0 byte rời thiết bị)
 * - Tab Phòng Tự Soi cục bộ (ADR-0057): xử lý 100% trên trình duyệt khách, 0 lời gọi /phan-tich-anh hay FormData
 * - Cầu nối chuyển thẳng Trang Hội Tụ qua sự kiện open-page("hoi-tu")
 * - Hiển thị biên nhận bảo mật & đối chiếu t_0 (ADR-0042)
 * - Không chứa màu tím AI bị cấm trong tệp component
 */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

const MOCK_REPORT = {
  hierarchy_order: "Hình < Khí < Thần < Tâm",
  channels: {
    face: {
      tam_dinh: { balance_note_vi: "Tạm không diễn giải tỷ lệ Tam Đình do cảnh báo méo góc selfie." },
      image_metrics: { lighting_issues: ["Ngược sáng (nền sáng hơn mặt đáng kể)."] },
      selfie_distortion_warning: {
        detected: true,
        action_vi: "Đang bật cảnh báo méo góc selfie: khuyến nghị đứng cách ~1,5 m.",
      },
      facs_observation: { note_vi: "Biểu cảm cơ mặt chỉ mô tả trạng thái hiện tại." },
    },
    palm: {
      hand_type: { ten: "Bàn tay Triết lý (Philosophic)" },
      ratio_2d4d: {
        available: true,
        ratio: 0.972,
        band_note_vi: "Ngón trỏ ngắn hơn ngón áp út.",
        warnings: ["Tự đo 2D:4D chỉ đạt ~46% độ tin cậy."],
      },
      empirical_disclaimer_vi: "Galton (1892): nếp gấp tay chỉ là dấu co duỗi da.",
    },
    fingerprint: {
      distribution_pct: { arch: 0.0, loop: 50.0, whorl: 50.0 },
      image_classification: { label_vi: "Ảnh chưa đủ chất lượng", reason_vi: "Ảnh quá mờ để đọc vân." },
      empirical_disclaimer_vi: "Không suy diễn tính cách từ vân tay.",
    },
    demeanor: {
      thanh_am: { note_vi: "Phát âm sáng, rõ ràng." },
      tinh_thai: { note_vi: "Chu toàn mà kiện cử." },
    },
  },
  cross_ref_t0_tnow: {
    provided: true,
    bridges: ["Lá số ngày sinh (Bát Tự): Nhật chủ hành Mộc ↔ Cương–Nhu."],
    guard_note_vi: "Lưu ý lá số đặc biệt: phe mình 85.0% (>= 80%).",
  },
  strata12_cards_matched: [
    {
      card_id: "card-nt-galton-alw-01",
      title_vi: "Francis Galton (1892) · Phân loại vân tay",
      active_statement_vi: "Galton (1892): không suy diễn vận mệnh từ vân tay.",
    },
  ],
  zero_storage_receipt: {
    ephemeral_mode: "NO_IMAGE_SENT_CLIENT_ONLY",
    bytes_received: 0,
    bytes_zeroized: true,
    storage_persisted: false,
  },
  ethics_and_limits: ["Không chẩn đoán y khoa hay kỳ thị ngoại hình."],
  practice_suggestions_vi: ["Thực hành ngủ đủ 7–8 giờ."],
};

describe("NhanTuongPanel", () => {
  let app, host, calls;
  const flush = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };
  const btn = (label) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(label));

  async function mountPanel(props = {}) {
    host = document.createElement("div");
    document.body.appendChild(host);
    const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
    app = createApp({ render: () => h(NhanTuongPanel, props) });
    app.mount(host);
    await flush();
  }

  beforeEach(() => {
    vi.resetModules();
    document.body.innerHTML = "";
    calls = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url, opts = {}) => {
        if (String(url).includes("/api/nhan-tuong")) {
          calls.push({ url: String(url), opts });
        }
        return { ok: true, status: 200, json: async () => MOCK_REPORT };
      }),
    );
  });

  afterEach(() => {
    app?.unmount();
    vi.unstubAllGlobals();
  });

  it("chạy trọn chế độ SVG không cần ảnh và hiển thị cam kết bảo mật tiếng Việt sạch", async () => {
    await mountPanel({
      initialT0Profile: { source_school: "bat_tu", nhat_chu_hanh: "mộc", self_party_pct: 85 },
    });
    expect(host.textContent).toContain("Không lưu ảnh cá nhân");
    expect(host.textContent).toContain("Hình < Khí < Thần < Tâm");

    btn("(c) Dấu vân tay").click();
    await flush();
    const r1 = host.querySelector('[aria-label="Vân tay Phải · Cái"]');
    r1.value = "whorl";
    r1.dispatchEvent(new Event("change"));
    await flush();

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();

    expect(calls).toHaveLength(1);
    expect(calls[0].url).toBe("/api/nhan-tuong/phan-tich");
    const sent = JSON.parse(calls[0].opts.body);
    expect(sent.fingerprint.fingers).toEqual({ R1: "whorl" });
    expect(sent.t0_profile.self_party_pct).toBe(85);
    expect(host.querySelector("[role=status]").textContent).toContain("Đã xóa sạch dữ liệu ảnh tạm");
    expect(host.textContent).toContain("Lưu ý lá số đặc biệt");
    expect(host.textContent).toContain("Francis Galton (1892) · Phân loại vân tay");
    expect(host.textContent).not.toContain("card-nt-galton-alw-01");
    expect(host.textContent).not.toContain("bytes_zeroized=");
    expect(host.textContent).not.toContain("Zero-Storage");
    expect(host.textContent).toContain("Galton (1892): không suy diễn vận mệnh từ vân tay.");
    expect(host.textContent).toContain("Ngược sáng");
    expect(host.textContent).toContain("~46%");
    expect(host.textContent).toContain("Ảnh quá mờ để đọc vân.");
    expect(host.textContent).toContain("Không chẩn đoán y khoa");
  });

  it("xóa trống các ô nhập số gửi null sạch thay vì 0 hoặc chuỗi rỗng gây lỗi 422", async () => {
    await mountPanel();
    const td = host.querySelector('[aria-label="Tỷ lệ Thượng Đình"]');
    td.value = "";
    td.dispatchEvent(new Event("input"));
    const sleep = host.querySelector('[aria-label="Giờ ngủ đêm qua"]');
    sleep.value = "";
    sleep.dispatchEvent(new Event("input"));
    const stress = host.querySelector('[aria-label="Mức căng thẳng"]');
    stress.value = "";
    stress.dispatchEvent(new Event("input"));
    await flush();

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    const sent = JSON.parse(calls[0].opts.body);
    expect(sent.face.thuong_dinh_ratio).toBeNull();
    expect(sent.demeanor.gio_ngu_dem_qua).toBeNull();
    expect(sent.demeanor.muc_cang_thang_1_5).toBeNull();
  });

  it("tab Phòng Tự Soi cục bộ chạy 100% trên trình duyệt, không gọi /phan-tich-anh hay FormData và phát open-page('hoi-tu')", async () => {
    const openedPages = [];
    host = document.createElement("div");
    document.body.appendChild(host);
    const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
    app = createApp({
      render: () => h(NhanTuongPanel, { onOpenPage: (tab) => openedPages.push(tab) }),
    });
    app.mount(host);
    await flush();

    const localTab = btn("Phòng Tự Soi cục bộ");
    expect(localTab).toBeTruthy();
    localTab.click();
    await flush();

    expect(host.querySelector(".lsm-shell")).not.toBeNull();
    expect(host.querySelector("form.nt-form")).toBeNull();

    // Bấm xuất luận giải 3 tầng 2027 cục bộ rồi mở Trang Hội Tụ
    const genBtn = btn("Xuất luận giải 3 tầng 2027");
    expect(genBtn).toBeTruthy();
    genBtn.click();
    await flush();

    const hoiTuBtn = btn("Mở đối chiếu trên Trang Hội Tụ");
    expect(hoiTuBtn).toBeTruthy();
    hoiTuBtn.click();
    await flush();

    expect(openedPages).toEqual(["hoi-tu"]);
    // Đảm bảo 0 lời gọi fetch tới /phan-tich-anh hay mang FormData/Blob/File/data:image/
    for (const c of calls) {
      expect(c.url).not.toContain("/phan-tich-anh");
      expect(c.opts?.body instanceof FormData).toBe(false);
      expect(c.opts?.body instanceof Blob).toBe(false);
      expect(c.opts?.body instanceof File).toBe(false);
      if (typeof c.opts?.body === "string") {
        expect(c.opts.body).not.toContain("data:image/");
      }
    }
    expect(calls.length).toBe(0);
    sessionStorage.clear();
  });

  it("hiện thông báo lỗi thân thiện khi API trả lỗi", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({ ok: false, status: 400, json: async () => ({ detail: "Ảnh không hợp lệ." }) })),
    );
    await mountPanel();
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    expect(host.querySelector("[role=alert]").textContent).toContain("Ảnh không hợp lệ.");
  });

  it("mã nguồn component không chứa màu tím AI, không chứa /phan-tich-anh hay FormData và dùng đúng --read-text", () => {
    const raw = readFileSync(resolve(process.cwd(), "src/components/NhanTuongPanel.vue"), "utf-8");
    const src = raw.toLowerCase();
    for (const bad of ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"]) {
      expect(src).not.toContain(bad);
    }
    expect(src).not.toContain("--read-ink");
    expect(src).toContain("--read-text");
    expect(raw).not.toContain("/phan-tich-anh");
    expect(raw).not.toContain("new FormData");
    expect(raw).not.toContain("image_ram");
    const appSrc = readFileSync(resolve(process.cwd(), "src/App.vue"), "utf-8");
    expect(appSrc).toContain('<NhanTuongPanel @open-page="onOpenPage" />');
  });

  it("thước căn 4 vạch Tam Đình cảm ứng tự tính lại 3 tỷ lệ mặt", async () => {
    await mountPanel();
    const hairline = host.querySelector('[aria-label="Vạch chân tóc"]');
    const brow = host.querySelector('[aria-label="Vạch ấn đường"]');
    const nose = host.querySelector('[aria-label="Vạch chân mũi"]');
    const chin = host.querySelector('[aria-label="Vạch đỉnh cằm"]');

    hairline.value = "10"; hairline.dispatchEvent(new Event("input"));
    brow.value = "30"; brow.dispatchEvent(new Event("input"));
    nose.value = "60"; nose.dispatchEvent(new Event("input"));
    chin.value = "90"; chin.dispatchEvent(new Event("input"));
    await flush();

    // (30-10)=20, (60-30)=30, (90-60)=30 trên tổng 80 -> 0.25, 0.38, 0.38
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    const sent = JSON.parse(calls[0].opts.body);
    expect(sent.face.thuong_dinh_ratio).toBeCloseTo(0.25, 2);
    expect(sent.face.trung_dinh_ratio).toBeCloseTo(0.38, 1);
    expect(sent.face.ha_dinh_ratio).toBeCloseTo(0.38, 1);
  });

  it("chế độ chọn trực quan hiển thị đủ >= 3 sơ đồ SVG tương tác thật cho mặt, bàn tay và vân tay", async () => {
    await mountPanel();
    const svgs = host.querySelectorAll("svg.nt-guide-svg");
    expect(svgs.length).toBeGreaterThanOrEqual(5); // 1 mặt + 1 bàn tay + 3 mẫu vân tay
    // Đảm bảo có nút chọn nhanh mẫu vân tay bằng 1 chạm
    btn("(c) Dấu vân tay").click();
    await flush();
    const applyWhorl = [...host.querySelectorAll("button")].find((b) => b.textContent.includes("Áp Vân Xoáy"));
    expect(applyWhorl).toBeTruthy();
    applyWhorl.click();
    await flush();
    expect(host.querySelector('[aria-label="Vân tay Phải · Cái"]').value).toBe("whorl");
  });

  it("chuyển qua lại giữa Phòng Tự Soi cục bộ và Sơ đồ minh họa mà không gọi /phan-tich-anh", async () => {
    await mountPanel();
    btn("Phòng Tự Soi cục bộ").click();
    await flush();
    expect(host.querySelector(".lsm-shell")).not.toBeNull();
    expect(host.querySelector("form.nt-form")).toBeNull();
    btn("Chọn trực quan trên sơ đồ minh họa").click();
    await flush();
    expect(host.querySelector(".lsm-shell")).toBeNull();
    expect(host.querySelector("form.nt-form")).not.toBeNull();
    expect(calls.length).toBe(0);
  });

  it("kết quả giấu mã kỹ thuật vào ngăn details đóng sẵn và hiển thị Bản đọc 4 tầng", async () => {
    const richReport = {
      ...MOCK_REPORT,
      portrait_synthesis: {
        headline_vi: "Trọng tâm hiện tại: giữ nhịp nghỉ và quan sát thần thái trước hình tướng",
        four_layers: [
          { layer: "Tâm", subtitle_vi: "Nếp sống & kỷ luật", summary_vi: "Hành vi nhất quán là nền tảng." },
          { layer: "Thần", subtitle_vi: "Ánh mắt & sự định tĩnh", summary_vi: "Tinh thần đang ở mức ổn định." },
          { layer: "Khí", subtitle_vi: "Khí sắc & thanh âm", summary_vi: "Ưu tiên ngủ đủ để sắc mặt tươi." },
          { layer: "Hình", subtitle_vi: "Cấu trúc tham chiếu", summary_vi: "Chỉ dùng làm khung đối chiếu." },
        ],
        featured_classics: [
          { title_vi: "Băng Giám · Thần & Cốt", insight_vi: "Đặt độ sáng tinh thần trước hình dáng bề ngoài." },
        ],
        seven_day_plan: [
          { slot: "Sáng", action_vi: "Ngồi thẳng lưng 3 phút hít thở chậm." },
          { slot: "Trong ngày", action_vi: "Giữ nhịp nói rõ chữ, không vội." },
          { slot: "Tối", action_vi: "Rời màn hình trước ngủ 30 phút." },
        ],
      },
    };
    vi.stubGlobal("fetch", vi.fn(async (url, opts = {}) => {
      calls.push({ url: String(url), opts });
      return { ok: true, status: 200, json: async () => richReport };
    }));
    await mountPanel();
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();

    expect(host.textContent).toContain("Trọng tâm hiện tại: giữ nhịp nghỉ");
    expect(host.textContent).toContain("Băng Giám · Thần & Cốt");
    expect(host.textContent).toContain("Rời màn hình trước ngủ 30 phút.");
    const techDetails = host.querySelector("details.nt-tech-audit");
    expect(techDetails).not.toBeNull();
    expect(techDetails.hasAttribute("open")).toBe(false);
    expect(techDetails.textContent).toContain("Cam kết bảo mật:");
    expect(techDetails.textContent).toContain("Đã xóa sạch dữ liệu ảnh tạm");
    expect(techDetails.textContent).toContain("Francis Galton (1892) · Phân loại vân tay");
    for (const forbidden of [
      "card-nt-",
      "card-nhan-tuong-",
      "bytes_zeroized=",
      "storage_persisted=",
      "t_now",
      "Iron Rule",
      "Zero-Storage",
    ]) {
      expect(host.textContent).not.toContain(forbidden);
    }

    // 4 thẻ chi tiết kênh cũng được thu gọn mặc định cho gọn mắt
    const channelDetails = host.querySelector("details.nt-channel-details");
    expect(channelDetails).not.toBeNull();
    expect(channelDetails.hasAttribute("open")).toBe(false);

    // Chuyển sang tab Phòng Tự Soi cục bộ sẽ ẩn kết quả SVG cũ
    btn("Phòng Tự Soi cục bộ").click();
    await flush();
    expect(host.querySelector(".lsm-shell")).not.toBeNull();
    expect(host.querySelector("article.nt-result")).toBeNull();
  });

  it("hiển thị Khai Xuân Dưỡng Thần, fallback cam kết bảo mật khi không có biên nhận ảnh, và nút đo giọng 5 giây", async () => {
    const customReport = {
      ...MOCK_REPORT,
      zero_storage_receipt: {
        ephemeral_mode: "NO_IMAGE_SENT_CLIENT_ONLY",
        bytes_received: 0,
        bytes_zeroized: false,
        storage_persisted: false,
      },
      portrait_synthesis: {
        headline_vi: "Nội lực ổn định",
        new_year_focus_vi: "Khai Xuân Dưỡng Thần (Băng Giám ch.1): giữ độ định tĩnh của ánh mắt.",
        four_layers: [],
        featured_classics: [],
        seven_day_plan: [],
      },
    };
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => customReport })));
    await mountPanel();
    expect(host.textContent).toContain("Đo nhịp giọng 5 giây (không lưu ghi âm)");

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    expect(host.textContent).toContain("Khai Xuân Dưỡng Thần (Băng Giám ch.1)");
    expect(host.querySelector(".nt-receipt").textContent).toContain("Chế độ xử lý tạm thời trên bộ nhớ");
  });

  it("chạy ngay phân tích khi bấm hồ sơ mẫu 1 chạm và bật/tắt 5 đỉnh Ngũ Nhạc trên SVG", async () => {
    const fetchMock = vi.fn(async () => ({ ok: true, status: 200, json: async () => MOCK_REPORT }));
    vi.stubGlobal("fetch", fetchMock);
    await mountPanel();

    // Đủ 5 nhãn Ngũ Nhạc trên SVG mặc định
    expect(host.querySelector(".svg-ngu-nhac")?.textContent).toContain("Nam Nhạc");
    expect(host.querySelector(".svg-ngu-nhac")?.textContent).toContain("Bắc Nhạc");

    // Bật tắt công tắc Ngũ Nhạc
    const toggle = host.querySelector('input[aria-label="Hiện 5 điểm Ngũ Nhạc"]');
    toggle.checked = false;
    toggle.dispatchEvent(new Event("change"));
    await flush();
    expect(host.querySelector(".svg-ngu-nhac")).toBeNull();

    // Bấm 1 chạm mẫu "Thiếu ngủ · Selfie 30 cm" gửi ngay JSON không ảnh
    const chips = [...host.querySelectorAll(".nt-demo-chip")];
    expect(chips.length).toBe(4);
    const selfieBtn = chips.find((b) => b.textContent.includes("Selfie 30 cm"));
    selfieBtn.click();
    await flush();
    await flush();
    const analyzeCalls = fetchMock.mock.calls.filter(([, o]) => o?.method === "POST");
    expect(analyzeCalls.length).toBe(1);
    const [, opts] = analyzeCalls[0];
    const sent = JSON.parse(opts.body);
    expect(sent.face.camera_distance_cm).toBe(30);
    expect(sent.face.thieu_ngu).toBe(true);
    expect(sent.face.mode).toBe("svg");

    // Đủ 240 liên kết tải PDF công cộng trong phần tài liệu, có bộ lọc Đông/Tây & ô tìm kiếm
    const pdfLinks = [...host.querySelectorAll(".nt-pdf-quicklinks a")];
    expect(pdfLinks.length).toBe(240);
    for (const a of pdfLinks) {
      expect(a.querySelector(".nt-pdf-title")?.textContent.trim().length).toBeGreaterThan(5);
      expect(a.querySelector(".nt-pdf-sub")?.textContent.trim().length).toBeGreaterThan(10);
      expect(a.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|PUBLIC-DOMAIN/);
    }
    const filterChips = [...host.querySelectorAll("button.nt-pdf-chip")];
    expect(filterChips.length).toBe(3);
    filterChips[1].click();
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(120);
    filterChips[2].click();
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(120);
    const searchInput = host.querySelector("input.nt-pdf-search");
    searchInput.value = "Wundt";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(1);
    filterChips[0].click();
    searchInput.value = "tuan tu";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBeGreaterThanOrEqual(1);
    expect(host.querySelector(".nt-pdf-quicklinks")?.textContent).toContain("Tuân Tử");
    searchInput.value = "dai hoc";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(2);
    expect(host.querySelector(".nt-pdf-quicklinks")?.textContent).toContain("Đại Học");
    searchInput.value = "khong-ton-tai-xyz";
    searchInput.dispatchEvent(new Event("input"));
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(0);
    expect(host.textContent).toContain("Chưa có ấn phẩm nào khớp từ khóa");
    searchInput.value = "";
    searchInput.dispatchEvent(new Event("input"));
    filterChips[0].click();
    await nextTick();
    expect(host.querySelectorAll(".nt-pdf-quicklinks a").length).toBe(240);

    // Thẻ giải thích khoa học Đợt 6 gọn trong details, sạch mã máy
    const proof = host.querySelector(".nt-science-proof");
    expect(proof).not.toBeNull();
    expect(proof.textContent).toContain("+29,7%");
    expect(proof.textContent).toContain("khi có thông tin cự ly hoặc góc máy đi kèm");
    expect(proof.textContent).toContain("10/10");
    expect(proof.textContent).toContain("16/16");
    expect(proof.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-/);
  });

  it("hiển thị nhịp tiết khí Khí Sắc hiện hành trong Lộ trình tự rèn 7 ngày", async () => {
    const mockWithTk = {
      ...MOCK_REPORT,
      portrait_synthesis: {
        ...MOCK_REPORT.portrait_synthesis,
        headline_vi: "Nội lực vững vàng: giữ nhịp nghỉ đều mùa đông.",
        active_tiet_khi_khi_sac: {
          term_vi: "Đông Chí",
          season: "Đông",
          dominant_element: "Thủy",
          summary_vi: "Tiết Đông Chí (Đông, hành Thủy): sắc diện thuận mùa theo cổ thư là hắc tàng sinh sáng mới. Lắng tâm tĩnh tại.",
        },
      },
    };
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => mockWithTk })));
    await mountPanel();
    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();
    const line = host.querySelector(".nt-tiet-khi-line");
    expect(line).not.toBeNull();
    expect(line.textContent).toContain("Tiết Đông Chí");
    expect(line.textContent).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-/);

    // Kiểm nút sao chép bản đọc 4 tầng sạch mã máy và khôi phục clipboard sau test
    const prevDesc = Object.getOwnPropertyDescriptor(navigator, "clipboard");
    const writeText = vi.fn(async () => {});
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText } });
    try {
      host.querySelector(".nt-copy-reading-btn").click();
      await flush();
      expect(writeText).toHaveBeenCalledTimes(1);
      const copied = writeText.mock.calls[0][0];
      expect(copied).toContain("Bản đọc Nhân Tướng 4 tầng");
      expect(copied).toContain("Tiết Đông Chí");
      expect(copied).not.toContain("Đo nhịp giọng tức thời");
      expect(copied).not.toMatch(/t_now|Iron Rule|Zero-Storage|PII|ADR-|card-nt-/);
    } finally {
      if (prevDesc) Object.defineProperty(navigator, "clipboard", prevDesc);
      else delete navigator.clipboard;
    }
  });

  it("chỉ tải lười /meta khi mở La bàn 24 tiết khí và lưu cache cho lần mở sau", async () => {
    const terms24 = Array.from({ length: 24 }, (_, i) => ({
      index: i + 1,
      term_vi: i === 21 ? "Đông Chí" : `Tiết ${i + 1}`,
      term_zh: i === 21 ? "冬至" : `節${i + 1}`,
      solar_longitude_deg: (315 + i * 15) % 360,
      season: "Đông",
      dominant_element: "Thủy",
      bat_tu_month_branch: "Tý",
      classical_tint_vi: "Hắc tàng nhuận dịu",
      seasonal_habit_vi: `Gợi ý nghỉ ngơi tiết ${i + 1}.`,
      caution_vi: "Chỉ là khung tham chiếu thích nghi theo mùa.",
    }));
    const fetchMock = vi.fn(async (url) => {
      if (String(url).endsWith("/meta")) {
        return { ok: true, status: 200, json: async () => ({ tiet_khi_24: terms24 }) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          ...MOCK_REPORT,
          portrait_synthesis: {
            ...MOCK_REPORT.portrait_synthesis,
            headline_vi: "Bản đọc thử",
            active_tiet_khi_khi_sac: { term_vi: "Đông Chí" },
          },
        }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);
    await mountPanel();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).endsWith("/meta")).length).toBe(0);

    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).endsWith("/meta")).length).toBe(0);

    const drawer = host.querySelector(".nt-tiet-khi-drawer");
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).endsWith("/meta")).length).toBe(1);
    expect(drawer.textContent).toContain("Đông Chí");
    expect(drawer.textContent).toContain("Gợi ý nghỉ ngơi tiết 22.");

    // Đóng rồi mở lại không gọi lặp /meta
    drawer.open = false;
    drawer.dispatchEvent(new Event("toggle"));
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).endsWith("/meta")).length).toBe(1);
  });

  it("hiện thông báo lỗi tiếng Việt dịu dàng khi /meta lỗi", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).endsWith("/meta")) {
        return { ok: false, status: 500, json: async () => ({}) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          ...MOCK_REPORT,
          portrait_synthesis: {
            ...MOCK_REPORT.portrait_synthesis,
            headline_vi: "Bản đọc thử",
            active_tiet_khi_khi_sac: { term_vi: "Đông Chí" },
          },
        }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);
    await mountPanel();
    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();

    const drawer = host.querySelector(".nt-tiet-khi-drawer");
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    await flush();
    expect(drawer.textContent).toContain("Chưa tải được dữ liệu 24 tiết khí lúc này.");
  });

  it("nhúng biểu đồ phân bố chuẩn Galton 1892 theo từng ngón tay trong ngăn thu gọn", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => MOCK_REPORT })));
    await mountPanel();
    const drawer = host.querySelector(".nt-galton-drawer");
    expect(drawer).not.toBeNull();
    expect(drawer.open).toBe(false);
    expect(drawer.textContent).toContain("Galton 1892");
    expect(drawer.textContent).toContain("17%");
    expect(drawer.textContent).toContain("86%");

    // Ngăn đối chiếu 7 dáng tay Cheiro trong tab Chỉ tay đóng sẵn và cập nhật đồng bộ hand_type
    const cheiroDrawer = host.querySelector(".nt-cheiro-drawer");
    expect(cheiroDrawer).not.toBeNull();
    expect(cheiroDrawer.open).toBe(false);
    expect(cheiroDrawer.querySelectorAll("button.cg-chip").length).toBe(7);
    expect(cheiroDrawer.textContent).toContain("tuyệt đối không đo tuổi thọ");
  });

  it("chỉ tải lười /sach-12-tang?scope=all&limit=36 khi mở ngăn tra cứu 36 chuyên khảo cổ tịch", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/sach-12-tang")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            monographs: [
              {
                slug: "nhan-tuong-bg-c1-than-cot",
                title_vi: "Băng Giám ch.1 (Thần Cốt)",
                title_zh: "冰鑑・神骨章第一",
                source_quote_zh: "一身精神，具乎兩目",
                summary_vi: "Ánh mắt là điểm tựa đầu tiên.",
                primary_source_url: "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
              },
            ],
          }),
        };
      }
      return { ok: true, status: 200, json: async () => MOCK_REPORT };
    });
    vi.stubGlobal("fetch", fetchMock);
    await mountPanel();
    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).includes("/sach-12-tang")).length).toBe(0);

    const drawer = host.querySelector(".nt-monograph-drawer");
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).includes("/sach-12-tang?scope=all&limit=36")).length).toBe(1);
    expect(drawer.textContent).toContain("Băng Giám ch.1 (Thần Cốt)");
    expect(drawer.textContent).toContain("一身精神，具乎兩目");

    // Đóng rồi mở lại không gọi lặp
    drawer.open = false;
    drawer.dispatchEvent(new Event("toggle"));
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    expect(fetchMock.mock.calls.filter(([u]) => String(u).includes("/sach-12-tang")).length).toBe(1);
  });

  it("hiện thông báo lỗi tiếng Việt dịu dàng khi /sach-12-tang lỗi", async () => {
    const fetchMock = vi.fn(async (url) => {
      if (String(url).includes("/sach-12-tang")) {
        return { ok: false, status: 500, json: async () => ({}) };
      }
      return { ok: true, status: 200, json: async () => MOCK_REPORT };
    });
    vi.stubGlobal("fetch", fetchMock);
    await mountPanel();
    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();

    const drawer = host.querySelector(".nt-monograph-drawer");
    drawer.open = true;
    drawer.dispatchEvent(new Event("toggle"));
    await flush();
    await flush();
    expect(drawer.textContent).toContain("Chưa tải được danh mục 36 chuyên khảo cổ tịch lúc này.");
  });

  it("tích hợp 4 chu kỳ động Khí Sắc, câu đố 4 hiểu lầm và nút tải lịch 7 ngày (.ics)", async () => {
    const mockWithPlan = {
      ...MOCK_REPORT,
      portrait_synthesis: {
        ...MOCK_REPORT.portrait_synthesis,
        headline_vi: "Bản đọc đủ tích hợp",
        seven_day_plan: [
          { slot: "Sáng", action_vi: "Ngồi thẳng lưng 3 phút." },
          { slot: "Trong ngày", action_vi: "Nói rõ chữ, chậm vừa." },
          { slot: "Tối", action_vi: "Ngủ đủ 7–8 giờ." },
        ],
      },
    };
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => mockWithPlan })));
    await mountPanel();
    host.querySelector(".nt-demo-chip").click();
    await flush();
    await flush();

    // Nút tải lịch 7 ngày (.ics) — bấm thử với mock URL.createObjectURL / revokeObjectURL
    const icsBtn = host.querySelector(".nt-download-ics-btn");
    expect(icsBtn).not.toBeNull();
    expect(icsBtn.textContent).toContain(".ics");
    const prevCreate = URL.createObjectURL;
    const prevRevoke = URL.revokeObjectURL;
    const prevClick = HTMLAnchorElement.prototype.click;
    const createSpy = vi.fn(() => "blob:yi-nt-test-url");
    const revokeSpy = vi.fn();
    let clickedDownload = "";
    URL.createObjectURL = createSpy;
    URL.revokeObjectURL = revokeSpy;
    HTMLAnchorElement.prototype.click = function mockClick() {
      clickedDownload = this.download || "";
    };
    vi.useFakeTimers();
    try {
      icsBtn.click();
      await nextTick();
      expect(createSpy).toHaveBeenCalledTimes(1);
      expect(createSpy.mock.calls[0][0]).toBeInstanceOf(Blob);
      expect(createSpy.mock.calls[0][0].type).toBe("text/calendar;charset=utf-8");
      expect(clickedDownload).toBe("yi-nhan-tuong-7-ngay.ics");
      expect(host.textContent).toContain("Đã tải lịch tự rèn 7 ngày (.ics)");
      vi.advanceTimersByTime(1000);
      expect(revokeSpy).toHaveBeenCalledWith("blob:yi-nt-test-url");
    } finally {
      vi.useRealTimers();
      URL.createObjectURL = prevCreate;
      URL.revokeObjectURL = prevRevoke;
      HTMLAnchorElement.prototype.click = prevClick;
    }

    // 4 chu kỳ động Băng Giám ch.7 nằm gọn trong ngăn tiết khí
    const tkDrawer = host.querySelector(".nt-tiet-khi-drawer");
    expect(tkDrawer.textContent).toContain("Bốn chu kỳ động của Khí Sắc");
    expect(tkDrawer.textContent).toContain("早透、晝滿、晚停、暮靜");

    // Ngăn 132 câu tự kiểm mặc định đóng, đủ 132 câu
    const quizDrawer = host.querySelector(".nt-quiz-drawer");
    expect(quizDrawer).not.toBeNull();
    expect(quizDrawer.open).toBe(false);
    expect(quizDrawer.querySelectorAll(".mq-item").length).toBe(132);

    // Đánh dấu tự rèn 7 ngày ngay trong bộ nhớ tạm (không lưu đĩa)
    const habitSteps = [...host.querySelectorAll("button.nt-plan-step")];
    expect(habitSteps.length).toBeGreaterThanOrEqual(1);
    expect(habitSteps[0].getAttribute("aria-pressed")).toBe("false");
    expect(host.querySelector(".nt-plan-progress-txt").textContent).toContain(`0/${habitSteps.length}`);
    for (const btn of habitSteps) {
      btn.click();
    }
    await nextTick();
    expect(habitSteps[0].getAttribute("aria-pressed")).toBe("true");
    expect(host.querySelector(".nt-plan-progress-txt").textContent).toContain(
      `Hoàn tất ${habitSteps.length}/${habitSteps.length}`,
    );
    habitSteps[0].click();
    await nextTick();
    expect(habitSteps[0].getAttribute("aria-pressed")).toBe("false");
    expect(host.querySelector(".nt-plan-progress-txt").textContent).toContain(
      `${habitSteps.length - 1}/${habitSteps.length}`,
    );
  });

  it("gắn ngăn SelfieDistanceLens mặc định đóng và giữ nhãn nút chính gọn 4 tầng", async () => {
    await mountPanel();
    const drawer = host.querySelector(".nt-selfie-drawer");
    expect(drawer).not.toBeNull();
    expect(drawer.open).toBe(false);
    expect(drawer.textContent).toContain("Vì sao ảnh chụp gần làm lệch tỷ lệ mũi?");
    const fingerDrawer = host.querySelector(".nt-finger-ratio-drawer");
    expect(fingerDrawer).not.toBeNull();
    expect(fingerDrawer.open).toBe(false);
    expect(fingerDrawer.textContent).toContain("84,15%");
    const whorlDrawer = host.querySelector(".nt-whorl-odds-drawer");
    expect(whorlDrawer).not.toBeNull();
    expect(whorlDrawer.open).toBe(false);
    expect(whorlDrawer.textContent).toContain("27,35%");
    const thanhAmDrawer = host.querySelector(".nt-thanh-am-drawer");
    expect(thanhAmDrawer).not.toBeNull();
    expect(thanhAmDrawer.open).toBe(false);
    expect(thanhAmDrawer.textContent).toContain("Bản đồ Thanh × Âm");
    const submitBtn = host.querySelector('button[type="submit"].nt-btn-primary');
    expect(submitBtn.textContent.trim()).toBe("Phân tích theo thứ tự: Hình → Khí → Thần → Tâm");
  });

  it("hiện ThuocTuSoi4NacCard kèm Hình ảnh dễ liên tưởng ngay cả khi chưa đính kèm lá số (provided: false)", async () => {
    const mockWithRuler = {
      ...MOCK_REPORT,
      cross_ref_t0_tnow: {
        provided: false,
        bridges: [],
        guard_note_vi: null,
        doi_chieu_doi_thuong_15s: {
          tieu_de_15s: "Hôm nay bạn đang làm trong hay làm đục hạt giống lúc sinh?",
          trang_thai_lam_trong_hay_duc: "dang_lam_trong",
          nhan_trang_thai_vi: "Đang làm sáng rõ",
          hat_giong_luc_sinh_vi: "Lúc mới sinh, bạn có nét ổn định.",
          hom_nay_3_dau_hieu: { khi_sac: "Tươi tỉnh." },
          mot_cau_doi_chieu_15s: "Nhịp hôm nay đang nâng đỡ nét riêng của bạn.",
          mot_viec_hom_nay_vi: "Giữ nhịp ngủ đều tối nay.",
        },
        thuoc_chuyen_hoa_4_nac: {
          tieu_de_vi: "Thước tự soi 4 nấc chuyển hóa",
          ket_luan_15s_vi: "Đang đủ nhịp rõ ràng.",
          huong_chuyen_hoa_vi: "lam_trong",
          diem_tong_trong_so: 75,
          nac_can_cham_nhat: "hinh",
          hinh_tuong_de_lien_tuong: {
            thien_nhien_vi: "Cây tre gặp gió biết cúi mềm.",
            doi_song_2027_vi: "Hệ thống điện thông minh tự hạ tải.",
            cach_cam_lai_vi: "Ngủ đủ trước rồi mới giải quyết việc khó.",
          },
          bon_nac: [
            {
              ma_nac: "hinh",
              ten_doi_thuong: "Vẻ ngoài & Tư thế",
              trong_so_pct: 10,
              diem_soi: 2,
              nhan_muc_vi: "Ổn định",
              dau_hieu_vi: "Vai hơi mỏi cuối ngày.",
              chuyen_hoa_vi: "Thả lỏng vai 2 phút.",
            },
          ],
        },
      },
    };
    const origFetch = globalThis.fetch;
    globalThis.fetch = async (url) => {
      calls.push(String(url));
      if (String(url).includes("/phan-tich")) {
        return { ok: true, status: 200, json: async () => mockWithRuler };
      }
      return { ok: true, status: 200, json: async () => ({}) };
    };
    try {
      await mountPanel();
      host.querySelector('button[type="submit"].nt-btn-primary').click();
      await flush();
      const card = host.querySelector(".t4n-card");
      expect(card).not.toBeNull();
      expect(card.textContent).toContain("Hình ảnh dễ liên tưởng");
      expect(card.textContent).toContain("Cây tre gặp gió biết cúi mềm.");
      expect(card.textContent).toContain("Hệ thống điện thông minh tự hạ tải.");
      const eb = host.querySelector(".eb15-card");
      expect(eb).not.toBeNull();
      expect(eb.textContent).toContain("Đang làm sáng rõ");
      expect(eb.textContent).toContain("Giữ nhịp ngủ đều tối nay.");
    } finally {
      globalThis.fetch = origFetch;
    }
  });

  it("khóa hồi quy Ca 396: nút .nt-btn-primary dưới 440px cho phép xuống dòng, không nowrap gây tràn", () => {
    const vueSrc = readFileSync(resolve(__dirname, "NhanTuongPanel.vue"), "utf8");
    const m = vueSrc.match(/@media\s*\(max-width:\s*440px\)\s*\{([^}]*\.nt-btn-primary\s*\{[^}]*\})/);
    expect(m).not.toBeNull();
    const block = m[1];
    expect(block).toMatch(/white-space:\s*normal/);
    expect(block).not.toMatch(/white-space:\s*nowrap/);
    expect(block).toMatch(/line-height:\s*1\.3/);
    expect(block).toMatch(/text-align:\s*center/);
    expect(block).toMatch(/min-height:\s*44px/);
  });

  it("gắn liên kết mở sách gốc PDF cho điển tịch chọn lọc và thẻ đối chiếu trong báo cáo", async () => {
    const origFetch = globalThis.fetch;
    globalThis.fetch = async (url) => {
      const s = String(url);
      if (s.includes("/api/nhan-tuong/meta")) {
        return { ok: true, json: async () => ({ cheiro_hand_types: {}, facs_catalog: {}, tiet_khi_24: [] }) };
      }
      if (s.includes("/api/nhan-tuong/phan-tich")) {
        return {
          ok: true,
          json: async () => ({
            hierarchy_order: "Hình < Khí < Thần < Tâm",
            channels: {
              face: { tam_dinh: { source: "chua_nhap" }, facs_observation: { note_vi: "" }, selfie_distortion_warning: { action_vi: "" } },
              palm: { hand_type: { ten: "Vuông" }, ratio_2d4d: { available: false }, principal_lines: {}, empirical_disclaimer_vi: "" },
              fingerprint: { distribution_pct: { arch: 0, loop: 0, whorl: 0 }, empirical_disclaimer_vi: "" },
              demeanor: { derived_flags: {}, thanh_am: { note_vi: "" }, tinh_thai: { note_vi: "" }, practice_prompt_vi: "" },
            },
            portrait_synthesis: {
              headline_vi: "Giữ nhịp sống đều.",
              four_layers: [],
              featured_classics: [
                { title_vi: "Băng Giám · Chương 6: Thanh âm", insight_vi: "Nghe hơi thở." },
                { title_vi: "Francis Galton (1892) · Phân loại vân tay", insight_vi: "5.000 ngón." },
                { title_vi: "Nhân Luân Đại Thống Phú · Bàn tay", insight_vi: "Hành vi thực." },
              ],
              seven_day_plan: [],
            },
            strata12_cards_matched: [
              { card_id: "card-nt-bg-c1-than-cot-01", title_vi: "Băng Giám · Chương 1", active_statement_vi: "Thần cốt." },
              { card_id: "card-nt-mayi-thap-quan-01", title_vi: "Ma Y Thần Tướng", active_statement_vi: "Thập quan." },
              { card_id: "card-nt-cheiro-chi-tay-01", title_vi: "Cheiro · Bàn tay", active_statement_vi: "Biểu trưng." },
              { card_id: "card-nt-nldt-tay-am-01", title_vi: "Nhân Luân", active_statement_vi: "Tay âm." },
            ],
            ethics_and_limits: [],
            practice_suggestions_vi: [],
            cross_ref_t0_tnow: { bridges: [] },
            zero_storage_receipt: { bytes_zeroized: true, storage_persisted: false },
          }),
        };
      }
      return { ok: true, json: async () => ({}) };
    };
    try {
      const { createApp, nextTick } = await import("vue");
      const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(NhanTuongPanel);
      app.mount(host);
      await nextTick();
      const submitBtn = host.querySelector("button.nt-btn-primary");
      submitBtn.click();
      await new Promise((r) => setTimeout(r, 20));
      await nextTick();

      const classicLinks = [...host.querySelectorAll(".nt-classic-item a.nt-report-pdf-link")];
      expect(classicLinks.map((a) => a.getAttribute("href"))).toEqual([
        "/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf",
        "/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf",
        "/api/library/restored-books/nhan-tuong-nhan-luan-dai-thong-phu-pd/export-pdf",
      ]);
      const cardLinks = [...host.querySelectorAll(".nt-card-list a.nt-report-pdf-link")];
      expect(cardLinks.map((a) => a.getAttribute("href"))).toEqual([
        "/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf",
        "/api/library/restored-books/nhan-tuong-ma-y-toan-bien-thai-thanh/export-pdf",
        "/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf",
        "/api/library/restored-books/nhan-tuong-nhan-luan-dai-thong-phu-pd/export-pdf",
      ]);
      for (const a of [...classicLinks, ...cardLinks]) {
        expect(a.getAttribute("target")).toBe("_blank");
        expect(a.getAttribute("rel")).toBe("noopener noreferrer");
      }
      app.unmount();
      host.remove();
    } finally {
      globalThis.fetch = origFetch;
    }
  });

  it("nối mượt Thiệp Hỏi Thăm 24 Tiết Khí với Bình pin Tầng 8 đầu trang và mở Phòng Tự Soi tại chỗ (0062)", async () => {
    const origFetch = globalThis.fetch;
    globalThis.fetch = async (url) => {
      if (String(url).includes("/api/nhan-tuong/meta")) {
        return { ok: true, json: async () => ({ cheiro_hand_types: {}, facs_catalog: {}, tiet_khi_24: [] }) };
      }
      return { ok: true, json: async () => ({}) };
    };
    try {
      const { createApp, nextTick } = await import("vue");
      const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(NhanTuongPanel);
      app.mount(host);
      await nextTick();

      const greeting = host.querySelector('[data-test="tiet-khi-greeting-card"]');
      expect(greeting).not.toBeNull();
      expect(greeting.textContent).toContain("Chào tiết");

      const drawer = host.querySelector("details.nt-tang8-drawer");
      expect(drawer).not.toBeNull();
      expect(drawer.hasAttribute("open")).toBe(false);

      const t8Chips = [...drawer.querySelectorAll("button.t8-chip")];
      expect(t8Chips).toHaveLength(6);
      t8Chips[0].click(); // Dưới 6 giờ
      await nextTick();
      t8Chips[3].click(); // Đang mệt
      await nextTick();

      expect(greeting.textContent).toContain("Cần nghỉ");
      expect(greeting.textContent).not.toContain("Vận năm đang mở");

      greeting.querySelector("button.tkg-cta").click();
      await nextTick();
      expect(host.querySelector(".nt-shell")?.classList.contains("is-local-mode")).toBe(true);

      app.unmount();
      host.remove();
    } finally {
      globalThis.fetch = origFetch;
    }
  });

  it("đồng bộ 2 chiều bình pin Tầng 8 & vai trò nghề với useSoulmateProfile (TrangChu ↔ Nhân Tướng, 0 gọi mạng)", async () => {
    const { resetSoulmateStateForTest, useSoulmateProfile } = await import("../composables/useSoulmateProfile.js");
    resetSoulmateStateForTest();
    window.localStorage.clear();
    const sharedProfile = useSoulmateProfile({ userId: "", personId: "", isLoggedIn: false });
    await sharedProfile.saveLayer("body_mirror", {
      schema: "nt-layer8-v1",
      sleep_band: "lt6",
      energy_level: "low",
      mirror_present: false,
      battery_status: "can_hoi_suc",
      battery_pct: 21,
    });
    await sharedProfile.saveLayer("career", { role: "quan_ly", industry: "thuong_mai_xnk" });

    const origFetch = globalThis.fetch;
    const fetchUrls = [];
    globalThis.fetch = vi.fn(async (url) => {
      fetchUrls.push(String(url));
      return { ok: true, json: async () => ({ active_tiet_khi: { term_vi: "Đông Chí" }, tiet_khi_24: [] }) };
    });

    try {
      const { createApp, nextTick } = await import("vue");
      const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(NhanTuongPanel);
      app.mount(host);
      await nextTick();

      const greeting = host.querySelector('[data-test="tiet-khi-greeting-card"]');
      const drawer = host.querySelector("details.nt-tang8-drawer");
      expect(greeting).not.toBeNull();
      expect(greeting.textContent).toContain("Pin thần khí 21%");
      expect(greeting.textContent).toContain("Cần nghỉ");
      expect(greeting.textContent).toContain("buổi họp dài");
      expect(drawer.querySelector("summary").textContent).toContain("Pin 21% (Cần nghỉ)");

      // Đổi sang giấc ngủ 7–8h & năng lượng sáng rõ -> tự lưu lại vào sharedProfile (giữ nguyên industry!)
      const t8Chips = [...drawer.querySelectorAll("button.t8-chip")];
      t8Chips[2].click(); // >=7h
      await nextTick();
      t8Chips[5].click(); // Tốt / Sáng rõ
      await nextTick();
      await Promise.resolve();
      expect(sharedProfile.layers.value.body_mirror.battery_pct).toBeGreaterThanOrEqual(72);
      expect(sharedProfile.layers.value.body_mirror.battery_status).toBe("nap_day");
      expect(drawer.querySelector("summary").textContent).toContain("Đang đầy");
      expect(sharedProfile.layers.value.career.industry).toBe("thuong_mai_xnk");

      // Kiểm đồng bộ nút A+ (--reading-scale) cho người đọc 56+ (decisions/0060)
      for (const rel of ["./NhanTuongPanel.vue", "./nhanTuong/TietKhiGreetingCard.vue", "./nhanTuong/Tang8BatteryAlertCard.vue"]) {
        const s = readFileSync(resolve(__dirname, rel), "utf8");
        expect(s, rel).toContain("var(--reading-scale, 1)");
      }

      // Đổi vai trò nghề trong Thiệp Tiết Khí -> không làm mất industry đã lưu
      const roleChips = [...greeting.querySelectorAll("button.tkg-chip")];
      roleChips[5].click(); // chu_dn (sau 5 chip ngũ hành)
      await nextTick();
      await Promise.resolve();
      expect(sharedProfile.layers.value.career).toEqual({
        role: "chu_dn",
        industry: "thuong_mai_xnk",
      });

      // 0 gọi PATCH khi đang là khách vãng lai
      expect(fetchUrls.filter((u) => u.includes("/layer"))).toEqual([]);

      app.unmount();
      host.remove();
    } finally {
      resetSoulmateStateForTest();
      window.localStorage.clear();
      globalThis.fetch = origFetch;
    }
  });

  it("gắn Dưỡng sinh 24 Tiết khí & Dấu ấn Khe Tỉnh Thức Tầng 9 vào layers.journal.awakening và giữ nguyên note/living_space_note (0063)", async () => {
    const { resetSoulmateStateForTest, useSoulmateProfile } = await import("../composables/useSoulmateProfile.js");
    resetSoulmateStateForTest();
    window.localStorage.clear();
    const sharedProfile = useSoulmateProfile({ userId: "", personId: "", isLoggedIn: false });
    await sharedProfile.saveLayer("journal", {
      note: "Giữ bình tĩnh trước buổi họp.",
      living_space_note: "Bàn hướng cửa sổ sáng.",
    });

    const origFetch = globalThis.fetch;
    const fetchUrls = [];
    globalThis.fetch = vi.fn(async (url) => {
      fetchUrls.push(String(url));
      return { ok: true, json: async () => ({ active_tiet_khi: { term_vi: "Đông Chí" }, tiet_khi_24: [] }) };
    });

    try {
      const { createApp, nextTick } = await import("vue");
      const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(NhanTuongPanel);
      app.mount(host);
      await nextTick();

      const drawer = host.querySelector("details.nt-awakening-drawer");
      expect(drawer).not.toBeNull();
      expect(drawer.hasAttribute("open")).toBe(false);
      const chips = [...drawer.querySelectorAll("button.ktt-chip")];
      expect(chips).toHaveLength(3);
      chips[0].click(); // Bình tâm
      await nextTick();
      await Promise.resolve();

      expect(sharedProfile.layers.value.journal.note).toBe("Giữ bình tĩnh trước buổi họp.");
      expect(sharedProfile.layers.value.journal.living_space_note).toBe("Bàn hướng cửa sổ sáng.");
      expect(sharedProfile.layers.value.journal.awakening.schema).toBe("nt-awakening-v1");
      expect(sharedProfile.layers.value.journal.awakening.khe_id).toBe("mung_1_binh_tam");
      expect(drawer.querySelector("summary").textContent).toContain("Bình tâm");

      // Thu gọn gọn 1 nút duy nhất (bỏ khung đôi thừa trên mobile 390x844) khi bấm Lưu & ẩn
      const kheHideBtn = drawer.querySelector('[data-test="khe-done-hide-btn"]');
      expect(kheHideBtn).not.toBeNull();
      kheHideBtn.click();
      await nextTick();
      expect(drawer.classList.contains("is-hidden-pill")).toBe(true);
      expect(drawer.hasAttribute("open")).toBe(true);
      const reopenPill = drawer.querySelector('[data-test="khe-reopen-pill"]');
      expect(reopenPill).not.toBeNull();
      reopenPill.click();
      await nextTick();
      expect(drawer.classList.contains("is-hidden-pill")).toBe(false);
      expect(drawer.hasAttribute("open")).toBe(true);
      expect(drawer.open).toBe(true);
      expect(drawer.querySelector('[data-test="khe-tinh-thuc-card"]')).not.toBeNull();

      // Bấm lại -> gỡ dấu ấn nhưng vẫn giữ nguyên note/living_space_note
      chips[0].click();
      await nextTick();
      await Promise.resolve();
      expect(sharedProfile.layers.value.journal.awakening).toBeUndefined();
      expect(sharedProfile.layers.value.journal.note).toBe("Giữ bình tĩnh trước buổi họp.");

      // 0 gọi PATCH khi là khách vãng lai
      expect(fetchUrls.filter((u) => u.includes("/layer"))).toEqual([]);

      app.unmount();
      host.remove();
    } finally {
      resetSoulmateStateForTest();
      window.localStorage.clear();
      globalThis.fetch = origFetch;
    }
  });

  it("giữ nguyên open=true ngay sau 1 chạm Mở lại ở Tầng 8/9, nạp sẵn trạng thái ẩn từ localStorage và đóng sạch khi đổi hồ sơ", async () => {
    const { resetSoulmateStateForTest } = await import("../composables/useSoulmateProfile.js");
    const { currentUser } = await import("../stores/authStore.js");
    const { apiActivePersonKey, apiPersons } = await import("../stores/userDataStore.js");
    const prevUser = currentUser.value;
    const prevPersons = apiPersons.value;
    const prevKey = apiActivePersonKey.value;
    resetSoulmateStateForTest();
    window.localStorage.clear();

    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async () => ({
      ok: true,
      json: async () => ({ active_tiet_khi: { term_vi: "Đông Chí" }, tiet_khi_24: [] }),
    }));

    try {
      // 1) Tầng 8: chọn đủ ngủ + năng lượng -> Lưu & ẩn -> Mở chỉnh lại 1 chạm bung ngay thẻ
      const { createApp, nextTick } = await import("vue");
      const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
      const host1 = document.createElement("div");
      document.body.appendChild(host1);
      const app1 = createApp(NhanTuongPanel);
      app1.mount(host1);
      await nextTick();

      const t8Drawer = host1.querySelector("details.nt-tang8-drawer:not(.nt-awakening-drawer)");
      expect(t8Drawer).not.toBeNull();
      expect(t8Drawer.open).toBe(false);
      t8Drawer.open = true;
      t8Drawer.dispatchEvent(new Event("toggle"));
      await nextTick();

      const t8Chips = [...t8Drawer.querySelectorAll("button.t8-chip")];
      t8Chips[0].click();
      await nextTick();
      t8Chips[3].click();
      await nextTick();

      const t8HideBtn = t8Drawer.querySelector('[data-test="tang8-done-hide-btn"]');
      expect(t8HideBtn).not.toBeNull();
      t8HideBtn.click();
      await nextTick();
      expect(t8Drawer.classList.contains("is-hidden-pill")).toBe(true);
      expect(t8Drawer.hasAttribute("open")).toBe(true);
      expect(t8Drawer.open).toBe(true);

      const t8ReopenPill = t8Drawer.querySelector('[data-test="tang8-reopen-pill"]');
      expect(t8ReopenPill).not.toBeNull();
      t8ReopenPill.click();
      await nextTick();
      expect(t8Drawer.classList.contains("is-hidden-pill")).toBe(false);
      expect(t8Drawer.hasAttribute("open")).toBe(true);
      expect(t8Drawer.open).toBe(true);
      expect(t8Drawer.querySelector('[data-test="tang8-battery-card"]')).not.toBeNull();

      // Đóng thủ công qua sự kiện toggle vẫn đồng bộ đóng bình thường
      t8Drawer.open = false;
      t8Drawer.dispatchEvent(new Event("toggle"));
      await nextTick();
      expect(t8Drawer.hasAttribute("open")).toBe(false);
      expect(t8Drawer.open).toBe(false);

      app1.unmount();
      host1.remove();

      // 2) Mount mới có sẵn cờ ẩn trong localStorage -> vào thẳng .is-hidden-pill + open=true
      window.localStorage.setItem("yi_tang8_hidden_v1:guest_self", "1");
      window.localStorage.setItem("yi_awakening_hidden_v1:guest_self", "1");
      const host2 = document.createElement("div");
      document.body.appendChild(host2);
      const app2 = createApp(NhanTuongPanel);
      app2.mount(host2);
      await nextTick();

      const d8 = host2.querySelector("details.nt-tang8-drawer:not(.nt-awakening-drawer)");
      const d9 = host2.querySelector("details.nt-awakening-drawer");
      expect(d8.classList.contains("is-hidden-pill")).toBe(true);
      expect(d8.hasAttribute("open")).toBe(true);
      expect(d8.open).toBe(true);
      expect(d9.classList.contains("is-hidden-pill")).toBe(true);
      expect(d9.hasAttribute("open")).toBe(true);
      expect(d9.open).toBe(true);

      d8.querySelector('[data-test="tang8-reopen-pill"]').click();
      d9.querySelector('[data-test="khe-reopen-pill"]').click();
      await nextTick();
      expect(d8.classList.contains("is-hidden-pill")).toBe(false);
      expect(d8.hasAttribute("open")).toBe(true);
      expect(d8.open).toBe(true);
      expect(d8.querySelector('[data-test="tang8-battery-card"]')).not.toBeNull();
      expect(d9.classList.contains("is-hidden-pill")).toBe(false);
      expect(d9.hasAttribute("open")).toBe(true);
      expect(d9.open).toBe(true);
      expect(d9.querySelector('[data-test="khe-tinh-thuc-card"]')).not.toBeNull();

      app2.unmount();
      host2.remove();

      // 3) Đổi storageScope từ hồ sơ đã ẩn sang hồ sơ chưa ẩn -> đóng sạch details, không bị mở nhầm
      window.localStorage.clear();
      window.localStorage.setItem("yi_tang8_hidden_v1:u_7--p1", "1");
      window.localStorage.setItem("yi_awakening_hidden_v1:u_7--p1", "1");
      apiPersons.value = [
        { id: 1, person_key: "p1", name: "Hồ sơ A" },
        { id: 2, person_key: "p2", name: "Hồ sơ B" },
      ];
      apiActivePersonKey.value = "p1";
      currentUser.value = { user_id: 7 };

      const host3 = document.createElement("div");
      document.body.appendChild(host3);
      const app3 = createApp(NhanTuongPanel);
      app3.mount(host3);
      await nextTick();

      const s8 = host3.querySelector("details.nt-tang8-drawer:not(.nt-awakening-drawer)");
      const s9 = host3.querySelector("details.nt-awakening-drawer");
      expect(s8.classList.contains("is-hidden-pill")).toBe(true);
      expect(s8.open).toBe(true);
      expect(s9.classList.contains("is-hidden-pill")).toBe(true);
      expect(s9.open).toBe(true);

      // Giả lập sự kiện toggle bất đồng bộ khi trình duyệt tự bật open lúc ẩn
      s8.dispatchEvent(new Event("toggle"));
      s9.dispatchEvent(new Event("toggle"));
      await nextTick();

      apiActivePersonKey.value = "p2";
      await nextTick();
      await Promise.resolve();
      await nextTick();

      expect(s8.classList.contains("is-hidden-pill")).toBe(false);
      expect(s8.hasAttribute("open")).toBe(false);
      expect(s8.open).toBe(false);
      expect(s9.classList.contains("is-hidden-pill")).toBe(false);
      expect(s9.hasAttribute("open")).toBe(false);
      expect(s9.open).toBe(false);

      // Trường hợp đang mở thẻ (sau khi bấm Mở lại) ở hồ sơ p1 rồi chuyển sang p2 cũng đóng sạch
      apiActivePersonKey.value = "p1";
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(s8.classList.contains("is-hidden-pill")).toBe(true);
      s8.querySelector('[data-test="tang8-reopen-pill"]').click();
      await nextTick();
      expect(s8.open).toBe(true);
      expect(s8.classList.contains("is-hidden-pill")).toBe(false);
      apiActivePersonKey.value = "p2";
      await nextTick();
      await Promise.resolve();
      await nextTick();
      expect(s8.hasAttribute("open")).toBe(false);
      expect(s8.open).toBe(false);

      // Đồng bộ CSS nút pill giữa Tầng 8 và Tầng 9
      const t8Src = readFileSync(resolve(__dirname, "./nhanTuong/Tang8BatteryAlertCard.vue"), "utf8");
      expect(t8Src).toMatch(/\.t8-reopen-pill\s*\{[^}]*align-self:\s*flex-start/);
      expect(t8Src).toMatch(/\.t8-hide-btn,\s*\.t8-reopen-pill\s*\{[^}]*min-height:\s*44px/);

      app3.unmount();
      host3.remove();
    } finally {
      currentUser.value = prevUser;
      apiPersons.value = prevPersons;
      apiActivePersonKey.value = prevKey;
      resetSoulmateStateForTest();
      window.localStorage.clear();
      globalThis.fetch = origFetch;
    }
  });

  it("bấm nút Chọn 1 Ảnh trên banner không lỗi nextTick, chuyển sang Phòng Tự Soi và chỉ còn đúng 1 nút tải ảnh 3D (regression P1 live)", async () => {
    const { createApp, nextTick } = await import("vue");
    const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
    const origFetch = globalThis.fetch;
    globalThis.fetch = vi.fn(async () => ({
      ok: true,
      json: async () => ({ active_tiet_khi: { term_vi: "Đông Chí" }, tiet_khi_24: [] }),
    }));
    const clickSpy = vi.spyOn(HTMLInputElement.prototype, "click").mockImplementation(() => {});

    try {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(NhanTuongPanel);
      app.mount(host);
      await nextTick();

      const heroBtn = host.querySelector('[data-test="nt-hero-single-img-btn"]');
      expect(heroBtn).not.toBeNull();
      heroBtn.click();
      await nextTick();
      await Promise.resolve();
      await nextTick();

      // Banner trùng bị ẩn khi đã ở trong Phòng Tự Soi
      expect(host.querySelector('[data-test="nt-hero-3d"]')).toBeNull();
      // Chỉ còn đúng 1 nút Chọn 1 Ảnh Dựng Đầu 3D trong vùng Quét gương mặt
      const singleBtns = [...host.querySelectorAll("button")].filter((b) =>
        b.textContent.includes("Chọn 1 Ảnh Dựng Đầu 3D"),
      );
      expect(singleBtns).toHaveLength(1);
      expect(singleBtns[0].getAttribute("data-test")).toBe("face-id-single-img-btn");
      // Đã kích hoạt input file cục bộ qua watcher singleImageTrigger sau nextTick()
      expect(clickSpy).toHaveBeenCalledTimes(1);

      app.unmount();
      host.remove();
    } finally {
      clickSpy.mockRestore();
      globalThis.fetch = origFetch;
    }
  });
});
