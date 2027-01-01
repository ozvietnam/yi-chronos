import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("../stores/userDataStore.js", async (orig) => {
  const actual = await orig();
  const { ref } = await import("vue");
  return {
    ...actual,
    activePerson: ref({
      person_key: "self",
      name: "Người mẫu",
      gender: "nam",
      birth_datetime_local: "1990-03-15T08:00",
    }),
    persons: ref([]),
  };
});

let app, host;
const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

function baseReport() {
  const pillar = { position_vi: "Năm", domain_vi: "Gốc", stem: "Canh", branch: "Ngọ", stem_element: "Kim", branch_element: "Hỏa", hidden_stems: ["Đinh"] };
  return {
    status: "ok",
    meta: { name: "Người mẫu", gender: "nam", birth_iso: "1990-03-15T08:00:00", tuoi: 37, tuoi_tay: 36 },
    section_1_tu_tru: {
      title: "I. Bốn trụ",
      pillars: { year: pillar, month: pillar, day: pillar, hour: pillar },
      nap_am: { name: "Lộ Bàng Thổ", hanh: "Thổ" },
      hanh_count: { Kim: 2 },
      thieu_hanh: [],
      thua_hanh: [],
      con_giap: "Ngựa",
    },
    section_2_day_master: {
      title: "II. Nhật chủ",
      stem_profile: { label: "Canh Kim", image: "Sắt thép", personality: "Rõ ràng." },
      vai: [{ hanh: "Thổ", vai: "bồi trợ" }],
    },
    section_3_dung_than: {
      title: "III. Dụng thần",
      loi: ["Giữ nhịp cân bằng."],
    },
    section_4_dai_van: { title: "IV. Đại vận", vans: [] },
    section_5_ha_lac: { title: "V. Hà Lạc", chang: [] },
    section_6_career: { title: "VI. Việc hợp", candidates: [] },
    section_7_marriage: { title: "VII. Hai người", marriage: null, note: "" },
    section_8_health: { title: "VIII. Sức khỏe", weak_areas: [], health_notes: {} },
    section_9_favorable: {
      title: "IX. Màu & hướng",
      favorable: { colors: "xanh", direction: "Đông", numbers: [3, 8] },
      avoid_colors: [],
      avoid_hanh: [],
    },
    section_10_advice: { title: "X. Gợi ý", key_principles: [] },
  };
}

beforeEach(() => {
  document.body.innerHTML = "";
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

it("hiện các khối Cặp Hình Tượng Kép, Đại Vận, Hôn nhân & liên thông 3 môn khi API trả đủ khóa mới", async () => {
  const rep = baseReport();
  rep.section_1_tu_tru.nap_am.plain_dual = {
    plain_label: "Đất ven đường bền bỉ",
    tuong_doi_song_hien_dai: "Hạ tầng linh hoạt.",
    dieu_tiet: "Giữ nền ổn định.",
  };
  rep.section_2_day_master.plain_dual = {
    plain_label: "Cầu nối sắc gọn",
    tuong_doi_song_hien_dai: "Chốt chuẩn rõ ràng.",
    dieu_tiet: "Mềm giọng góp ý.",
  };
  rep.section_2_day_master.seasonal_bridge = {
    bat_tu_imagery: { title_vi: "Cây lớn giữa xuân ấm cần nắng nhẹ" },
    chu_dich: { full_name_vi: "Lôi Thiên Đại Tráng" },
    dong_y_nhip_song: { medical_guard_vi: "Không thay thế chẩn đoán y khoa." },
  };
  rep.section_3_dung_than.plain_dual = {
    plain_label: "Hành giữ nhịp cân bằng chính",
    tuong_doi_song_hien_dai: "Nút chỉnh nhiệt dễ chịu.",
    dieu_tiet: "Ưu tiên môi trường nuôi dưỡng.",
  };
  rep.section_4_dai_van.vans = [
    {
      tu: 10,
      den: 19,
      can_chi: "Giáp Tý",
      dang_di: true,
      loi: "Chặng mở đầu.",
      stem_plain: { plain_label: "Đà khởi đầu" },
      nap_am_plain: { plain_label: "Nội lực ẩn sâu", tuong_doi_song_hien_dai: "Quỹ dự phòng giữ kín." },
    },
  ];
  rep.holistic_summary = {
    verifier_revision: 6,
    headline: "Bức tranh tổng thể: Mạch khí tương đối thông · nét nổi bật: Phân tích & Điều phối.",
    summary_vi: "Tổ hợp có cả lực kéo ngược lẫn cặp hòa giải đi kèm.",
    thien_khac_dia_xung: [{ positions: "Trụ năm–Trụ ngày", label: "Giáp Tý–Canh Ngọ" }],
    tham_hop_vong_xung: [{ position: "Trụ tháng", branch: "Sửu" }],
  };
  rep.section_7_marriage.marriage = {
    person_b: {
      name: "B",
      year: "Canh Ngọ",
      nap_am: "Lộ Bàng Thổ",
      nap_am_plain: { plain_label: "Đất ven đường bền", tuong_doi_song_hien_dai: "Hạ tầng linh hoạt." },
      day_plain: { plain_label: "Cầu nối sắc gọn", tuong_doi_song_hien_dai: "Chuẩn mực rõ ràng." },
    },
    nap_am_relation_plain: { plain_label: "Chắt lọc chuẩn mực", modern_analogy: "Kho ổn định giúp kiểm định chuẩn." },
    nhat_chu_relation_plain: { plain_label: "Hơi ấm làm mềm", modern_analogy: "Truyền đạt ấm áp." },
    total_score: 12,
    grade: "Khí tương hợp rõ",
    summary: "Tốt.",
    blessings: [],
    warnings: [],
  };
  vi.stubGlobal("fetch", vi.fn(async () => ({
    ok: true,
    status: 200,
    json: async () => rep,
  })));
  const { default: LifeOverviewModal } = await import("./LifeOverviewModal.vue");
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(LifeOverviewModal);
  app.mount(host);
  await flush();
  host.querySelector(".btn-primary").click();
  await flush();

  expect(host.querySelector('[data-test="lifeoverview-napam-plain"]')?.textContent).toContain("Đất ven đường bền bỉ");
  expect(host.querySelector('[data-test="lifeoverview-holistic-v6"]')?.textContent).toContain("Tổng quan tổ hợp 4 trụ");
  expect(host.querySelector('[data-test="lifeoverview-holistic-tkdx"]')?.textContent).toContain("Ngược cả can chi: Giáp Tý–Canh Ngọ.");
  expect(host.querySelector('[data-test="lifeoverview-holistic-thvx"]')?.textContent).toContain("Hợp dịu xung: Trụ tháng (Sửu).");
  expect(host.querySelector('[data-test="lifeoverview-dm-plain"]')?.textContent).toContain("Cầu nối sắc gọn");
  expect(host.querySelector('[data-test="lifeoverview-bridge"]')?.textContent).toContain("Lôi Thiên Đại Tráng");
  expect(host.querySelector('[data-test="lifeoverview-dungthan-plain"]')?.textContent).toContain("Hành giữ nhịp cân bằng chính");
  expect(host.querySelector('[data-test="lifeoverview-daivan-plain"]')?.textContent).toContain("Đà khởi đầu · Nội lực ẩn sâu — Quỹ dự phòng giữ kín.");
  expect(host.querySelector('[data-test="lifeoverview-marriage-napam-plain"]')?.textContent).toContain("Đất ven đường bền");
  expect(host.querySelector('[data-test="lifeoverview-marriage-rel-plain"]')?.textContent).toContain("Chắt lọc chuẩn mực");
  expect(host.querySelector('[data-test="lifeoverview-marriage-day-plain"]')?.textContent).toContain("Cầu nối sắc gọn");
  expect(host.querySelector('[data-test="lifeoverview-marriage-dm-rel-plain"]')?.textContent).toContain("Hơi ấm làm mềm");
  expect(host.querySelector('[data-test="lifeoverview-health-guard"]')?.textContent).toContain("không thay thế tư vấn, chẩn đoán hay điều trị y khoa");
  expect(host.textContent).not.toContain("..");
});

it("tự ẩn êm các khối plain_dual khi API chưa trả khóa mới", async () => {
  const rep = baseReport();
  rep.section_7_marriage.marriage = {
    person_b: { name: "B", year: "Canh Ngọ", nap_am: "Lộ Bàng Thổ" },
    total_score: 12,
    grade: "Cân bằng",
    summary: "Tốt.",
    blessings: [],
    warnings: [],
  };
  vi.stubGlobal("fetch", vi.fn(async () => ({
    ok: true,
    status: 200,
    json: async () => rep,
  })));
  const { default: LifeOverviewModal } = await import("./LifeOverviewModal.vue");
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(LifeOverviewModal);
  app.mount(host);
  await flush();
  host.querySelector(".btn-primary").click();
  await flush();

  for (const key of [
    "lifeoverview-napam-plain",
    "lifeoverview-holistic-v6",
    "lifeoverview-holistic-tkdx",
    "lifeoverview-holistic-thvx",
    "lifeoverview-dm-plain",
    "lifeoverview-bridge",
    "lifeoverview-dungthan-plain",
    "lifeoverview-daivan-plain",
    "lifeoverview-marriage-napam-plain",
    "lifeoverview-marriage-rel-plain",
    "lifeoverview-marriage-day-plain",
    "lifeoverview-marriage-dm-rel-plain",
  ]) {
    expect(host.querySelector(`[data-test="${key}"]`)).toBeNull();
  }
  expect(host.querySelector('[data-test="lifeoverview-health-guard"]')).not.toBeNull();
});
