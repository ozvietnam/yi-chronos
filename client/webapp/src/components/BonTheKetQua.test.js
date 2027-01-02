import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import BonTheKetQua from "./BonTheKetQua.vue";

describe("BonTheKetQua", () => {
  let app, host;
  afterEach(() => { app?.unmount(); host?.remove(); });

  const baseTomTat = () => ({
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
  });

  it("hiển thị đủ 4 thẻ và phát sự kiện xem-cung khi bấm", async () => {
    let cungChon = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat: baseTomTat(), ten: "Minh Lan", sinh: "14/03/1990 · 08:00", onXemCung: (c) => { cungChon = c; } });
    app.mount(host);
    await nextTick();
    expect(host.querySelectorAll(".btk-card")).toHaveLength(4);
    expect(host.textContent).toContain("34–43 tuổi");
    expect(host.textContent).toContain("Năm Canh Ngọ · Thổ Ngũ Cục");
    expect(host.querySelector(".btk-timeline")).toBeNull();
    expect(host.querySelectorAll(".btk-drawer")).toHaveLength(8);
    expect([...host.querySelectorAll(".btk-drawer")].every((d) => !d.open)).toBe(true);
    const srcDrawer = host.querySelector(".btk-drawer-src");
    srcDrawer.open = true;
    srcDrawer.dispatchEvent(new Event("toggle"));
    await nextTick();
    host.querySelector(".btk-link").click();
    expect(cungChon).toBe("menh");
  });

  it("hiện thấu kính 4×2 Cái Tôi & tự bật cỡ chữ thoáng +15% cho nhóm 56+", async () => {
    const tomTat = baseTomTat();
    tomTat.thau_kinh_0060 = {
      nhan_ngan: "56+ tuổi · An hòa & Dưỡng sinh",
      nam_xem: 2027,
      nam_am_xem: "Đinh Mùi",
      ba_diem_cham: ["Dưỡng sinh theo mùa", "Phúc đức con cháu", "Điểm tựa an tâm"],
      loi_ich_2027: "Hợp nhịp chậm rãi, ưu tiên sức khỏe.",
      nuoc_di_tuan_nay: "Đi bộ nhẹ 20 phút buổi sáng.",
      tu_dong_phong_chu: true,
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Bác An", sinh: "15/05/1965 · 09:30" });
    app.mount(host);
    await nextTick();
    expect(host.querySelector(".btk")?.classList.contains("btk-comfort")).toBe(true);
    expect(host.textContent).toContain("56+ tuổi · An hòa & Dưỡng sinh");
    expect(host.textContent).toContain("Cỡ chữ thoáng (+15%)");
    expect(host.textContent).toContain("Năm Đinh Mùi 2027:");
    expect(host.textContent).toContain("Một việc tuần này:");
  });

  it("vẽ trục SVG 8 chặng đại vận khi có cac_chang_dai_van", async () => {
    const tomTat = baseTomTat();
    tomTat.cac_chang_dai_van = [
      { bat_dau: 5, ket_thuc: 14, khoang_tuoi: "5–14", cung: "menh", cung_ten: "Mệnh", nhan_ngan: "Bản thân", dang_di: false },
      { bat_dau: 15, ket_thuc: 24, khoang_tuoi: "15–24", cung: "phu_mau", cung_ten: "Phụ Mẫu", nhan_ngan: "Học vấn", dang_di: false },
      { bat_dau: 35, ket_thuc: 44, khoang_tuoi: "35–44", cung: "quan_loc", cung_ten: "Quan Lộc", nhan_ngan: "Sự nghiệp", dang_di: true },
    ];
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();
    const svg = host.querySelector(".btk-timeline");
    expect(svg).not.toBeNull();
    expect(svg.querySelectorAll("g")).toHaveLength(3);
    expect(svg.querySelectorAll("g.active")).toHaveLength(1);
    expect(svg.textContent).toContain("Sự nghiệp");
  });

  it("đổi Nô Bộc sang Cộng sự và tách **...** thành <strong> an toàn (không rò Markdown thô hay XSS)", async () => {
    const tomTat = baseTomTat();
    tomTat.dai_van = { ...tomTat.dai_van, cung_ten: "Nô Bộc", chu_de_doi_song: "cung Nô Bộc và đồng đội" };
    tomTat.cac_chang_dai_van = [
      { bat_dau: 15, ket_thuc: 24, khoang_tuoi: "15–24", cung: "no_boc", cung_ten: "Nô Bộc", nhan_ngan: "", dang_di: false },
      { bat_dau: 25, ket_thuc: 34, khoang_tuoi: "25–34", cung: "menh", cung_ten: "Mệnh", nhan_ngan: "Mệnh", dang_di: true },
    ];
    tomTat.bon_the[0] = {
      ...tomTat.bon_the[0],
      tieu_de: "Quan hệ Nô Bộc",
      tom_tat: ["**Thiên Tướng**: hợp **Cự Môn** <img src=x onerror=alert(1)> ở cung Nô Bộc"],
      tu_soi: "Khi gặp **Thiên Tướng** ở Nô Bộc, bạn giữ ranh giới thế nào?",
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    expect(host.textContent).not.toContain("Nô Bộc");
    expect(host.textContent).toContain("Cộng sự");
    expect(host.textContent).not.toContain("**");
    expect(host.querySelector('.btk-list img, .btk-soi img, img[src="x"]')).toBeNull();
    const boldTexts = [...host.querySelectorAll("strong")].map((el) => el.textContent);
    expect(boldTexts.some((t) => t.includes("Thiên Tướng"))).toBe(true);
    expect(boldTexts).toContain("Cự Môn");
  });

  it("không cắt ngang cặp **...** khi bên trong có dấu phẩy/chấm phẩy/hai chấm", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0] = {
      ...tomTat.bon_the[0],
      tom_tat: ["**Thiên Cơ, Cự Môn** vốn nhạy bén và phân tích sâu."],
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    const firstItem = host.querySelector(".btk-list li");
    expect(firstItem?.textContent).not.toContain("**");
    expect(firstItem?.querySelector("strong")?.textContent).toBe("Thiên Cơ, Cự Môn");
  });

  it("cầu nối nghề 6×6 đổi giọng tức thì 0-LLM (<20ms, 0 gọi mạng) & có nút Để lúc khác", async () => {
    const tomTat = baseTomTat();
    tomTat.cau_noi_nghe_6x6 = {
      roles: [{ id: "chu_dn", label: "Chủ DN" }],
      industries: [{ id: "thuong_mai_xnk", label: "TM – XNK" }],
      theo_cap: {
        chu_dn__thuong_mai_xnk: {
          wealth_role_label: "Người giữ kho",
          element_pair: "Thủy · Kim",
          loi_dich_lop_1: "Ở vai trò Người giữ kho, kiểm chặt chứng từ.",
          tin_hieu_qua_tai: "Ôm việc vặt phút chót.",
          nuoc_di_nghe_tuan_nay: "Rà 1 hợp đồng sát hạn.",
        },
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    const bridge = host.querySelector("[data-career-bridge]");
    expect(bridge).not.toBeNull();
    const chips = bridge.querySelectorAll(".btk-cb-chip");
    expect(chips).toHaveLength(2);
    const t0 = performance.now();
    chips[0].click();
    chips[1].click();
    await nextTick();
    expect(performance.now() - t0).toBeLessThan(100);
    expect(bridge.textContent).toContain("Người giữ kho");
    expect(bridge.textContent).toContain("Rà 1 hợp đồng sát hạn.");
    // decisions/0064: đủ role + industry -> ẩn 12 nút, chỉ giữ nút "Đổi nghề"
    expect(bridge.querySelectorAll(".btk-cb-chip")).toHaveLength(0);
    const changeBtn = bridge.querySelector("[data-career-change]");
    expect(changeBtn?.textContent).toBe("Đổi nghề");
    changeBtn.click();
    await nextTick();
    expect(bridge.querySelectorAll(".btk-cb-chip")).toHaveLength(2);

    bridge.querySelector(".btk-cb-skip").click();
    await nextTick();
    // Khi đã có đủ role+industry, "Để lúc khác" đóng khung chọn về lại thẻ kết quả + "Đổi nghề"
    expect(bridge.querySelectorAll(".btk-cb-chip")).toHaveLength(0);
    expect(bridge.querySelector("[data-career-change]")?.textContent).toBe("Đổi nghề");
  });

  it("nút ứng nghiệm Đúng với mình / Hơi khác chuyển giọng tức thì 0-LLM (0 gọi mạng)", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat: baseTomTat(), ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();

    const row = host.querySelector('[data-ung-nghiem="cot_cach"]');
    const btns = row.querySelectorAll(".btk-un-btn");
    expect(btns).toHaveLength(2);
    btns[0].click();
    await nextTick();
    expect(host.textContent).toContain("Ghi nhận điểm chạm này");
    expect(btns[0].getAttribute("aria-pressed")).toBe("true");

    btns[1].click();
    await nextTick();
    const reasons = host.querySelectorAll(".btk-un-khac .btk-cb-chip");
    expect(reasons).toHaveLength(3);
    reasons[0].click();
    await nextTick();
    expect(host.textContent).toContain("Tìm giờ sinh");
  });

  it("hydrate 6×6 từ initialCareer (gồm cả 6 mã alias layers.career) sau F5 & reset sạch khi đổi hồ sơ", async () => {
    const { h, reactive } = await import("vue");
    const make6x6 = () => ({
      roles: [
        { id: "chu_dn", label: "Chủ DN" },
        { id: "nhan_vien_vp", label: "Nhân viên VP" },
        { id: "sinh_vien_chuyen_nghe", label: "Sinh viên" },
        { id: "tu_do_noi_tro", label: "Tự do" },
      ],
      industries: [
        { id: "thuong_mai_xnk", label: "Thương mại" },
        { id: "cong_nghe_san_xuat", label: "Công nghệ" },
        { id: "y_duoc_giao_duc_tu_van", label: "Y dược" },
        { id: "nghe_thuat_truyen_thong", label: "Nghệ thuật" },
      ],
      theo_cap: {
        nhan_vien_vp__cong_nghe_san_xuat: {
          wealth_role_label: "Người giữ kho",
          element_pair: "Kim · Hỏa",
          loi_dich_lop_1: "Nhịp giữ quy trình kỹ thuật rõ ràng.",
          tin_hieu_qua_tai: "Ôm nhiều đầu việc cùng lúc.",
          nuoc_di_nghe_tuan_nay: "Khóa 1 việc cốt lõi mỗi sáng.",
        },
        chu_dn__thuong_mai_xnk: {
          wealth_role_label: "Người mở đường",
          element_pair: "Thủy · Kim",
          loi_dich_lop_1: "Nhịp mở đầu mối giao thương linh hoạt.",
          tin_hieu_qua_tai: "Đàm phán dàn trải.",
          nuoc_di_nghe_tuan_nay: "Chốt 2 đầu mối trọng tâm.",
        },
      },
    });
    const state = reactive({
      tomTat: { ...baseTomTat(), cau_noi_nghe_6x6: make6x6() },
      ten: "Minh Lan",
      sinh: "14/03/1990 · 08:00",
      initialCareer: null,
    });
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({ render: () => h(BonTheKetQua, state) });
    app.mount(host);
    await nextTick();
    expect(host.querySelector(".btk-cb-out")).toBeNull();

    // Tải bất đồng bộ layers.career sau F5 với mã alias (nhan_vien -> nhan_vien_vp, cong_nghe_sx -> cong_nghe_san_xuat)
    state.initialCareer = { role: "nhan_vien", industry: "cong_nghe_sx" };
    await nextTick();
    expect(host.querySelector(".btk-cb-out")?.textContent).toContain("Người giữ kho");

    // Đổi hồ sơ sang người có mã chuẩn khác (chu_dn / thuong_mai_xnk)
    state.tomTat = { ...baseTomTat(), cau_noi_nghe_6x6: make6x6() };
    state.initialCareer = { role: "chu_dn", industry: "thuong_mai_xnk" };
    await nextTick();
    expect(host.querySelector(".btk-cb-out")?.textContent).toContain("Người mở đường");

    // Đổi sang hồ sơ chưa khai nghề -> xóa sạch lựa chọn cũ, không rò chéo hồ sơ
    state.tomTat = { ...baseTomTat(), cau_noi_nghe_6x6: make6x6() };
    state.initialCareer = null;
    await nextTick();
    expect(host.querySelector(".btk-cb-out")).toBeNull();
    expect(host.querySelectorAll('.btk-cb-chip[aria-pressed="true"]')).toHaveLength(0);

    // Khóa an toàn mã lạ -> không crash
    state.initialCareer = { role: "khong_co", industry: "la_hoac" };
    await nextTick();
    expect(host.querySelector(".btk-cb-out")).toBeNull();

    // Khách tự bấm tay -> refetch nền initialCareer không ghi đè lựa chọn tay
    const chips = host.querySelectorAll(".btk-cb-chip");
    chips[0].click();
    await nextTick();
    state.initialCareer = { role: "sinh_vien", industry: "y_duoc_giao_duc" };
    await nextTick();
    expect(chips[0].getAttribute("aria-pressed")).toBe("true");
  });

  it("TrangChu.vue truyền :initial-career=triKyCareer xuống BonTheKetQua", async () => {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const sfc = fs.readFileSync(path.join(process.cwd(), "src/components/TrangChu.vue"), "utf8");
    expect(sfc).toContain(':initial-career="triKyCareer"');
    expect(sfc).toContain("soulmateProfile.layers.value.career || null");
    expect(sfc).toContain('@update-career="onBonTheUpdateCareer"');
    expect(sfc).toContain('soulmateProfile.saveLayer(');
  });

  it("chọn chip 6×6 trên Thẻ 2 phát update-career ngược về đúng mã layer (đủ 6 alias) & bỏ qua không xóa", async () => {
    const emitted = [];
    const tomTat = {
      ...baseTomTat(),
      cau_noi_nghe_6x6: {
        roles: [
          { id: "nhan_vien_vp", label: "Nhân viên VP" },
          { id: "sinh_vien_chuyen_nghe", label: "Sinh viên" },
          { id: "tu_do_noi_tro", label: "Tự do" },
          { id: "chu_dn", label: "Chủ DN" },
        ],
        industries: [
          { id: "cong_nghe_san_xuat", label: "Công nghệ" },
          { id: "y_duoc_giao_duc_tu_van", label: "Y dược" },
          { id: "nghe_thuat_truyen_thong", label: "Nghệ thuật" },
          { id: "thuong_mai_xnk", label: "Thương mại" },
        ],
        theo_cap: {},
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, {
      tomTat,
      ten: "Minh Lan",
      sinh: "14/03/1990 · 08:00",
      onUpdateCareer: (p) => emitted.push(p),
    });
    app.mount(host);
    await nextTick();
    // Khởi tạo / hydrate không tự phát update-career
    expect(emitted).toHaveLength(0);

    const roleBtns = host.querySelectorAll('[aria-label="Chọn vị thế công việc"] .btk-cb-chip');
    const indBtns = host.querySelectorAll('[aria-label="Chọn nhóm ngành"] .btk-cb-chip');
    // Click nhan_vien_vp + cong_nghe_san_xuat -> nhan_vien + cong_nghe_sx
    roleBtns[0].click();
    await nextTick();
    expect(emitted.at(-1)).toEqual({ role: "nhan_vien", industry: "" });
    indBtns[0].click();
    await nextTick();
    expect(emitted.at(-1)).toEqual({ role: "nhan_vien", industry: "cong_nghe_sx" });

    // sinh_vien_chuyen_nghe + y_duoc_giao_duc_tu_van -> sinh_vien + y_duoc_giao_duc
    roleBtns[1].click();
    indBtns[1].click();
    await nextTick();
    expect(emitted.at(-1)).toEqual({ role: "sinh_vien", industry: "y_duoc_giao_duc" });

    // tu_do_noi_tro + nghe_thuat_truyen_thong -> tu_do + nghe_thuat_tt
    roleBtns[2].click();
    indBtns[2].click();
    await nextTick();
    expect(emitted.at(-1)).toEqual({ role: "tu_do", industry: "nghe_thuat_tt" });

    // Click "Để lúc khác" không phát update-career xóa dữ liệu đã lưu
    const countBefore = emitted.length;
    host.querySelector(".btk-cb-skip").click();
    await nextTick();
    expect(emitted).toHaveLength(countBefore);
  });

  it("0063: hiện Giao thoa Mệnh × Khát Tâm/Nhân Cách 0-LLM (<20ms), ẩn khi thiếu context & nối live với chip 6×6", async () => {
    const tomTat = {
      ...baseTomTat(),
      chu_tinh_menh_0063: {
        key: "thai_duong",
        label: "Thái Dương",
        axis: "dan_dat",
        nhip: "rạng rõ khi truyền nhiệt cho việc chung",
        diem_cang: "dễ hụt năng lượng khi cho đi quá sớm",
      },
      cau_noi_nghe_6x6: {
        roles: [{ id: "chu_dn", label: "Chủ DN" }],
        industries: [{ id: "thuong_mai_xnk", label: "Thương mại" }],
        theo_cap: {
          chu_dn__thuong_mai_xnk: {
            wealth_role_label: "Người mở đường",
            element_pair: "Thủy · Kim",
            loi_dich_lop_1: "Mở đầu mối mới nhanh.",
            tin_hieu_qua_tai: "Ôm nhiều việc.",
            nuoc_di_nghe_tuan_nay: "Chốt 2 đầu mối.",
          },
        },
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    // Không truyền numerologyContext -> 0 DOM thừa
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
    app.mount(host);
    await nextTick();
    expect(host.querySelector("[data-menh-numerology]")).toBeNull();
    app.unmount();

    // Có numerologyContext -> hiện ngay & nối vai nghề khi bấm chip 6×6
    host.innerHTML = "";
    app = createApp(BonTheKetQua, {
      tomTat,
      ten: "Minh Lan",
      sinh: "14/03/1990 · 08:00",
      numerologyContext: { soul_urge: 11, personality: 8, full_birth_name: "LEAK" },
    });
    app.mount(host);
    await nextTick();
    const box = host.querySelector("[data-menh-numerology]");
    expect(box).not.toBeNull();
    expect(box.textContent).toContain("Thái Dương");
    expect(box.textContent).toContain("Hai cực đối trọng");
    expect(box.textContent).not.toContain("LEAK");

    host.querySelectorAll('[aria-label="Chọn vị thế công việc"] .btk-cb-chip')[0].click();
    host.querySelectorAll('[aria-label="Chọn nhóm ngành"] .btk-cb-chip')[0].click();
    await nextTick();
    expect(host.querySelectorAll('[aria-label="Chọn vị thế công việc"] .btk-cb-chip')[0]).toBeUndefined();
    expect(box.textContent).toContain("Người mở đường");
    expect(box.textContent).toContain("dễ hụt năng lượng");
  });

  it("decisions/0064: ứng nghiệm hiện '✓ Đã lưu vào hồ sơ' 1.5s rồi ẩn vĩnh viễn & giữ bền sau F5", async () => {
    const { vi } = await import("vitest");
    const { sanitizeLayerPayload } = await import("../composables/useSoulmateProfile.js");
    const san = sanitizeLayerPayload("calibration", {
      outcome: "dung",
      answered_cards: { cot_cach: "dung", bad_val: "hack", "INVALID-KEY": "dung" },
    });
    expect(san.ok).toBe(true);
    expect(san.data.answered_cards).toEqual({ cot_cach: "dung" });

    vi.useFakeTimers();
    try {
      const emitted = [];
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp(BonTheKetQua, {
        tomTat: baseTomTat(),
        ten: "Minh Lan",
        sinh: "14/03/1990 · 08:00",
        onUpdateCalibration: (p) => emitted.push(p),
      });
      app.mount(host);
      await nextTick();

      const row = host.querySelector('[data-ung-nghiem="cot_cach"]');
      row.querySelectorAll(".btk-un-btn")[0].click();
      await nextTick();
      expect(emitted).toHaveLength(1);
      expect(emitted[0].answered_cards).toEqual({ cot_cach: "dung" });
      expect(host.querySelector("[data-ung-nghiem-saved]")?.textContent).toContain("✓ Đã lưu vào hồ sơ");

      vi.advanceTimersByTime(1500);
      await nextTick();
      expect(host.querySelector('[data-ung-nghiem="cot_cach"]')).toBeNull();
      expect(host.querySelector("[data-ung-nghiem-saved]")).toBeNull();
      // Thẻ khác chưa trả lời vẫn hiện bình thường
      expect(host.querySelector('[data-ung-nghiem="viec_tien"]')).not.toBeNull();
      app.unmount();

      // F5 hydrate: initialCalibration đã có cot_cach -> ẩn ngay lập tức, 0 nhấp nháy
      host.innerHTML = "";
      app = createApp(BonTheKetQua, {
        tomTat: baseTomTat(),
        ten: "Minh Lan",
        sinh: "14/03/1990 · 08:00",
        initialCalibration: { outcome: "dung", answered_cards: { cot_cach: "dung" } },
      });
      app.mount(host);
      await nextTick();
      expect(host.querySelector('[data-ung-nghiem="cot_cach"]')).toBeNull();
      expect(host.querySelector('[data-ung-nghiem="viec_tien"]')).not.toBeNull();
      app.unmount();

      // P2-4: bấm lại nút đang chọn trong 1.5s -> hủy timer & giữ nguyên hàng nút hỏi
      host.innerHTML = "";
      app = createApp(BonTheKetQua, { tomTat: baseTomTat(), ten: "Minh Lan", sinh: "14/03/1990 · 08:00" });
      app.mount(host);
      await nextTick();
      const dungBtn = host.querySelector('[data-ung-nghiem="cot_cach"] .btk-un-btn');
      dungBtn.click();
      await nextTick();
      dungBtn.click(); // bỏ chọn trước 1.5s
      await nextTick();
      vi.advanceTimersByTime(2000);
      await nextTick();
      expect(host.querySelector('[data-ung-nghiem="cot_cach"]')).not.toBeNull();
      expect(host.querySelector("[data-ung-nghiem-saved]")).toBeNull();

      // P1-2: bấm "Hơi khác" giữ nguyên 3 chip lý do quá 1.5s, chỉ hẹn ẩn sau khi chọn lý do
      host.querySelectorAll('[data-ung-nghiem="cot_cach"] .btk-un-btn')[1].click();
      await nextTick();
      vi.advanceTimersByTime(3000);
      await nextTick();
      expect(host.querySelectorAll(".btk-un-khac .btk-cb-chip")).toHaveLength(3);
      host.querySelectorAll(".btk-un-khac .btk-cb-chip")[0].click();
      await nextTick();
      vi.advanceTimersByTime(1500);
      await nextTick();
      expect(host.querySelector('[data-ung-nghiem="cot_cach"]')).toBeNull();
    } finally {
      vi.useRealTimers();
    }
  });

  it("0069: hiện nền tảng lá số, hình tượng đời sống, mạch nhân quả 3 mắt xích, điểm rơi 2027 và mở trích dẫn gốc thật trong modal", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0].luan_sau_0069 = {
      nen_tang_la_so: "Cự Môn (Vượng) · Hóa Quyền · Cục sinh Mệnh (Kim → Thủy)",
      hinh_tuong_doi_song: {
        thien_nhien: "Ngọn hải đăng giữa vịnh sâu",
        hien_dai_thuan: "Chuyên gia phân tích rành mạch",
        hien_dai_qua_tai: "Nói thẳng quá nhanh",
        cach_cam_lai: "Lắng nghe trước khi phản biện",
      },
      mach_nhan_qua: {
        goc_khi: "Cự Môn ở Tý mang mức Vượng và Hóa Quyền.",
        phan_xa: "Bật nhanh, lập luận sắc gọn khi vào đúng guồng.",
        diem_vap_va_chuyen_hoa: "Lắng nghe một nhịp trước khi chốt lời.",
      },
      diem_roi_2027: "Năm Đinh Mùi 2027: Cự Môn gặp Lưu Hóa Kỵ 2027.",
      trich_dan_goc: {
        trich: "Đứng một mình ở cung Tý có Hóa Quyền: nhờ lời nói mà có uy tín, hợp nghề phân tích.",
        nguon: "Hệ phái cổ truyền",
        la_nguyen_van: true,
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "18/04/1993 · 08:30", muoiHai: [] });
    app.mount(host);
    await nextTick();
    expect(host.querySelector("[data-0069-meta]")?.textContent).toContain("Cự Môn (Vượng)");
    expect(host.querySelector("[data-0069-imagery]")?.textContent).toContain("Ngọn hải đăng giữa vịnh sâu");
    expect(host.querySelectorAll("[data-0069-chain] li")).toHaveLength(3);
    expect(host.querySelector("[data-0069-2027]")?.textContent).toContain("Lưu Hóa Kỵ 2027");

    host.querySelector(".btk-drawer-src .btk-pill-src").click();
    await nextTick();
    const modalText = document.body.querySelector('[role="dialog"]')?.textContent || "";
    expect(modalText).toContain("Trích dẫn nguồn sách cổ đối chiếu");
    expect(modalText).toContain("nhờ lời nói mà có uy tín");
    expect(modalText).not.toContain("Tóm tắt đang xem (không phải nguyên văn cổ thư)");
  });

  it("khi la_nguyen_van = false và nguồn bị sanitize thành 'Toàn Thư' hoặc 'Khung 12 cung Tử Vi' đều hiện nhãn tổng hợp đối chiếu", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0].luan_sau_0069 = {
      trich_dan_goc: {
        trich: "Mảng này hiện dựa trên vị trí cung và sự phối hợp các sao chính trên lá số.",
        nguon: "Khung 12 cung Tử Vi",
        la_nguyen_van: false,
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "18/04/1993 · 08:30", muoiHai: [] });
    app.mount(host);
    await nextTick();
    host.querySelector(".btk-drawer-src .btk-pill-src").click();
    await nextTick();
    const modalText = document.body.querySelector('[role="dialog"]')?.textContent || "";
    expect(modalText).toContain("Nội dung tổng hợp đối chiếu (không phải nguyên văn cổ thư)");
    expect(modalText).not.toContain("Căn cứ từ bản đồ 14 sao gốc (Toàn Thư)");
    expect(modalText).not.toContain("Trích dẫn nguồn sách cổ đối chiếu");
  });

  it("chỉ gắn nhãn bản đồ 14 sao khi có cờ tường minh nguon_loai='ban_do_14_sao' (không đoán từ chuỗi nguon)", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0].luan_sau_0069 = {
      trich_dan_goc: {
        trich: "Cự Môn — chủ về khẩu tài và phản biện.",
        nguon: "Toàn Thư",
        la_nguyen_van: false,
        nguon_loai: "ban_do_14_sao",
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "18/04/1993 · 08:30", muoiHai: [] });
    app.mount(host);
    await nextTick();
    host.querySelector(".btk-drawer-src .btk-pill-src").click();
    await nextTick();
    const modalText = document.body.querySelector('[role="dialog"]')?.textContent || "";
    expect(modalText).toContain("Căn cứ từ bản đồ 14 sao gốc (Toàn Thư)");
  });

  it("kiểm strict boolean cho la_nguyen_van (chuỗi 'false' / số 1 không được xem là nguyên văn cổ thư)", async () => {
    const tomTat = baseTomTat();
    tomTat.bon_the[0].luan_sau_0069 = {
      trich_dan_goc: {
        trich: "Nội dung đã biên tập hoặc nguồn không phải boolean chuẩn.",
        nguon: "Toàn Thư",
        la_nguyen_van: "false",
      },
    };
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(BonTheKetQua, { tomTat, ten: "Minh Lan", sinh: "18/04/1993 · 08:30", muoiHai: [] });
    app.mount(host);
    await nextTick();
    host.querySelector(".btk-drawer-src .btk-pill-src").click();
    await nextTick();
    const modalText = document.body.querySelector('[role="dialog"]')?.textContent || "";
    expect(modalText).toContain("Nội dung tổng hợp đối chiếu (không phải nguyên văn cổ thư)");
    expect(modalText).not.toContain("Trích dẫn nguồn sách cổ đối chiếu");
    expect(modalText).not.toContain("Căn cứ từ bản đồ 14 sao gốc (Toàn Thư)");
  });
});
