<script setup>
/** LifeOverviewModal — Báo cáo Bát Tự miễn phí: mười mục, in ra giấy hoặc lưu PDF được (ADR-0031). */
import { computed, ref, watch } from "vue";
import { activePerson, persons } from "../stores/userDataStore.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import GioDongHo from "./GioDongHo.vue";
import ONgaySinh from "./ONgaySinh.vue";
import PersonPicker from "./PersonPicker.vue";
import HexagramSvg from "./wiki/diagrams/HexagramSvg.vue";
import { kemMui, muiDangNhap } from "../lib/dongHo.js";

const emit = defineEmits(["close"]);

const gioi = (g) => (["nữ", "nu", "female", "f"].includes(String(g).toLowerCase()) ? "nữ" : "nam");
const form = ref({ sinh: "", gender: "", name: "Bạn", spouse_sinh: "", spouse_name: "Người kia" });
const loiSinh = ref("");

// Có hồ sơ thì điền sẵn; khách chưa có gì vẫn tự nhập được ngay ở đây.
function dienTuHoSo(p) {
  if (!p?.birth_datetime_local) return;
  form.value.sinh = p.birth_datetime_local.slice(0, 16);
  form.value.name = (p.name || "").trim() || "Bạn";
  if (p.gender) form.value.gender = gioi(p.gender);
}
watch(
  () => [activePerson.value?.person_key || activePerson.value?.id, activePerson.value?.name, activePerson.value?.birth_datetime_local],
  () => dienTuHoSo(activePerson.value),
  { immediate: true },
);

const report = ref(null);
const loading = ref(false);
const error = ref("");

async function generate() {
  error.value = "";
  if (!form.value.sinh) { error.value = loiSinh.value || "Bạn nhập ngày sinh trước nhé."; return; }
  if (!form.value.gender) { error.value = "Bạn chọn nam hay nữ nhé. Các chặng mười năm của nam và nữ đi ngược chiều nhau."; return; }
  loading.value = true;
  try {
    const body = {
      birth_iso: `${form.value.sinh}:00`, gender: form.value.gender, name: form.value.name,
    };
    if (form.value.spouse_sinh) {
      body.spouse_birth_iso = `${form.value.spouse_sinh}:00`;
      body.spouse_name = form.value.spouse_name;
    }
    const r = await fetch("/api/yi-wiki/life-overview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui(body, muiDangNhap)),
    });
function asPlainObj(v) {
  return v && typeof v === "object" && !Array.isArray(v) ? v : null;
}

function isValidLifeOverview(d) {
  if (!d || d.status !== "ok") return false;
  const meta = asPlainObj(d.meta);
  const s1 = asPlainObj(d.section_1_tu_tru);
  const pillars = asPlainObj(s1?.pillars);
  const s2 = asPlainObj(d.section_2_day_master);
  const s3 = asPlainObj(d.section_3_dung_than);
  const s4 = asPlainObj(d.section_4_dai_van);
  const s5 = asPlainObj(d.section_5_ha_lac);
  const s6 = asPlainObj(d.section_6_career);
  const s7 = asPlainObj(d.section_7_marriage);
  const s8 = asPlainObj(d.section_8_health);
  const s9 = asPlainObj(d.section_9_favorable);
  const s10 = asPlainObj(d.section_10_advice);
  if (!meta || typeof meta.birth_iso !== "string") return false;
  if (!s1 || !pillars || !["year", "month", "day", "hour"].every((k) => asPlainObj(pillars[k]) && Array.isArray(pillars[k].hidden_stems))) return false;
  if (!asPlainObj(s1.nap_am) || !Array.isArray(s1.thieu_hanh) || !Array.isArray(s1.thua_hanh)) return false;
  if (!s2 || !asPlainObj(s2.stem_profile)) return false;
  if (!s3 || !s4 || !s5 || !s6 || !s7 || !s8 || !s9 || !s10) return false;
  if (s7.marriage != null) {
    const m = asPlainObj(s7.marriage);
    if (!m || !asPlainObj(m.person_b) || !Array.isArray(m.blessings) || !Array.isArray(m.warnings)) return false;
  }
  if (!Array.isArray(s8.weak_areas)) return false;
  if (!asPlainObj(s9.favorable) || !Array.isArray(s9.avoid_colors) || !Array.isArray(s9.avoid_hanh)) return false;
  return true;
}

    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!r.ok || !isValidLifeOverview(d)) {
      const detail = typeof d?.detail === "string" && d.detail.trim() ? d.detail : null;
      const msg = r.ok && typeof d?.message === "string" && d.message.trim() ? d.message : null;
      error.value = detail || msg || (r.ok ? loiDeHieu(500) : loiDeHieu(r.status));
      return;
    }
    report.value = d;
  } catch {
    error.value = loiDeHieu(0);
  } finally {
    loading.value = false;
  }
}

const haiQue = computed(() => {
  const h = report.value?.section_5_ha_lac;
  return h ? [{ ...h.tien, nhan: "Nửa đời trước" }, { ...h.hau, nhan: "Nửa đời sau" }] : [];
});
const hieuVach = computed(() => {
  const chang = report.value?.section_5_ha_lac?.chang;
  return Array.isArray(chang) ? chang.find((c) => c && typeof c === "object" && c.dang_di) : undefined;
});
const holisticV6 = computed(() => {
  const raw = report.value?.holistic_summary;
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const headline = typeof raw.headline === "string" ? raw.headline.trim().replace(/\.+$/, "") : "";
  const summaryVi = typeof raw.summary_vi === "string" ? raw.summary_vi.trim().replace(/\.+$/, "") : "";
  const tkdxLabels = Array.isArray(raw.thien_khac_dia_xung)
    ? raw.thien_khac_dia_xung.map((x) => (typeof x?.label === "string" ? x.label.trim() : "")).filter(Boolean)
    : [];
  const thvxLabels = Array.isArray(raw.tham_hop_vong_xung)
    ? raw.tham_hop_vong_xung
        .filter((x) => typeof x?.position === "string" && x.position.trim() && typeof x?.branch === "string" && x.branch.trim())
        .map((x) => `${x.position.trim()} (${x.branch.trim()})`)
    : [];
  if (!headline && !summaryVi && !tkdxLabels.length && !thvxLabels.length) return null;
  return { headline, summaryVi, tkdxLabels, thvxLabels };
});

function printReport() {
  window.print();
}
</script>

<template>
  <div class="lo-modal" @click.self="emit('close')">
    <div class="lo-content">
      <!-- Form input -->
      <div v-if="!report" class="lo-form">
        <button type="button" class="lo-close" aria-label="Đóng" @click="emit('close')">✕</button>
        <h2>Báo cáo Bát Tự</h2>
        <p class="lo-hint">
          Mười mục ngắn về con người, công việc, sức khoẻ và các chặng đời, theo hai môn Bát Tự và Hà Lạc.
          Miễn phí, in ra giấy hoặc lưu thành tệp PDF được.
        </p>

        <h4>Người xem</h4>
        <div class="form-row">
          <label>Tên: <input v-model="form.name" /></label>
          <label>Giới tính:
            <select v-model="form.gender">
              <option value="" disabled>Chọn</option>
              <option value="nam">Nam</option>
              <option value="nữ">Nữ</option>
            </select>
          </label>
        </div>
        <div class="form-row">
          <ONgaySinh v-model="form.sinh" @loi="(l) => (loiSinh = l)" />
        </div>
        <GioDongHo :sinh="form.sinh" chi-nho />
        <div v-if="persons.length > 1" class="form-row">
          <label>Hoặc chọn một người đã lưu:
            <PersonPicker :model-value="form.sinh" @picked="dienTuHoSo" />
          </label>
        </div>

        <details v-if="persons.length > 1" class="spouse-section">
          <summary>+ Thêm vợ hoặc chồng, nếu muốn xem hai người với nhau</summary>
          <div class="form-row">
            <label>Chọn từ hồ sơ đã lưu:
              <PersonPicker v-model="form.spouse_sinh" @picked="(p) => { if (p.name) form.spouse_name = p.name; }" />
            </label>
          </div>
        </details>

        <button class="btn-primary" @click="generate" :disabled="loading">
          {{ loading ? "Đang lập…" : "Lập báo cáo" }}
        </button>
        <p v-if="error" class="err" role="alert">{{ error }}</p>
      </div>

      <!-- Report -->
      <div v-else class="lo-report">
        <div class="lo-toolbar no-print">
          <button class="btn-secondary" @click="report = null">Xem người khác</button>
          <button class="btn-primary" @click="printReport">In / lưu PDF</button>
          <button class="btn-secondary" @click="emit('close')">Đóng</button>
        </div>

        <article class="lo-paper">
          <!-- COVER -->
          <header class="lo-cover">
            <div class="lo-watermark">🪷</div>
            <h1>BÁO CÁO BÁT TỰ</h1>
            <h2>{{ report.meta.name }}</h2>
            <p class="lo-subtitle">
              Sinh: {{ report.meta.birth_iso.slice(0,10) }} ·
              Giờ: {{ report.meta.birth_iso.slice(11,16) }} ·
              {{ report.meta.gender === 'nam' ? 'Nam' : 'Nữ' }}<template v-if="report.meta.tuoi"> · {{ report.meta.tuoi }} tuổi ta ({{ report.meta.tuoi_tay }} tuổi dương)</template>
            </p>
            <p class="lo-school">Theo hai môn Bát Tự và Hà Lạc</p>
            <p v-if="report.meta.source_ref" class="lo-source">Nguồn: {{ report.meta.source_ref }}</p>
            <p class="lo-disclaimer">
              Bát Tự đọc tám chữ của năm, tháng, ngày, giờ sinh. Hà Lạc đổi tám chữ ấy thành hai quẻ Kinh Dịch.
              Đọc để soi lại mình, không phải lời đoán, cũng không thay bác sĩ hay người tư vấn.
            </p>
          </header>

          <!-- SECTION 1: Tứ Trụ -->
          <section class="lo-section">
            <h2>{{ report.section_1_tu_tru.title }}</h2>
            <div class="four-pillars">
              <div v-for="key in ['year','month','day','hour']" :key="key"
                   class="pillar-col" :class="{ master: key === 'day' }">
                <div class="p-pos">{{ report.section_1_tu_tru.pillars[key].position_vi }}</div>
                <div class="p-domain">{{ report.section_1_tu_tru.pillars[key].domain_vi }}</div>
                <div class="p-stem">{{ report.section_1_tu_tru.pillars[key].stem }}</div>
                <div class="p-branch">{{ report.section_1_tu_tru.pillars[key].branch }}</div>
                <div class="p-el">
                  {{ report.section_1_tu_tru.pillars[key].stem_element }} ·
                  {{ report.section_1_tu_tru.pillars[key].branch_element }}
                </div>
                <div class="p-hidden">
                  Ẩn trong chi: {{ report.section_1_tu_tru.pillars[key].hidden_stems.join(', ') }}
                </div>
              </div>
            </div>

            <h3>Nạp âm</h3>
            <p><b>{{ report.section_1_tu_tru.nap_am.name }}</b> ({{ report.section_1_tu_tru.nap_am.hanh }}). Đây là tên hành của năm sinh theo vòng sáu mươi năm.</p>
            <p v-if="report.section_1_tu_tru.nap_am.plain_dual?.plain_label && report.section_1_tu_tru.nap_am.plain_dual?.tuong_doi_song_hien_dai" class="lo-source" data-test="lifeoverview-napam-plain">
              <b>Đời thường 2027 ({{ report.section_1_tu_tru.nap_am.plain_dual.plain_label }}):</b> {{ String(report.section_1_tu_tru.nap_am.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ report.section_1_tu_tru.nap_am.plain_dual.dieu_tiet ? ` ${report.section_1_tu_tru.nap_am.plain_dual.dieu_tiet}` : "" }}
            </p>

            <h3>Năm hành trong tám chữ</h3>
            <div class="hanh-bars">
              <div v-for="(c, h) in report.section_1_tu_tru.hanh_count" :key="h" class="hanh-bar">
                <span class="hb-name">{{ h }}</span>
                <span class="hb-bar" :style="{ width: (c*40) + 'px' }"></span>
                <span class="hb-count">{{ c }}</span>
              </div>
            </div>
            <p v-if="report.section_1_tu_tru.thieu_hanh.length">
              <b>Hành ít hoặc không có:</b>
              <span v-for="h in report.section_1_tu_tru.thieu_hanh" :key="h" class="hanh-pill">{{ h }}</span>
            </p>
            <p v-if="report.section_1_tu_tru.thua_hanh.length">
              <b>Hành có nhiều:</b>
              <span v-for="h in report.section_1_tu_tru.thua_hanh" :key="h" class="hanh-pill bad">{{ h }}</span>
            </p>
            <p><b>Con giáp năm sinh:</b> {{ report.section_1_tu_tru.con_giap }}</p>
            <p v-if="holisticV6" class="lo-source" data-test="lifeoverview-holistic-v6">
              <b>Tổng quan tổ hợp 4 trụ (chống Đoạn kiến):</b>
              <template v-if="holisticV6.headline"> {{ holisticV6.headline }}.</template>
              <template v-if="holisticV6.summaryVi"> {{ holisticV6.summaryVi }}.</template>
              <template v-if="holisticV6.tkdxLabels.length"> <span data-test="lifeoverview-holistic-tkdx">Ngược cả can chi: {{ holisticV6.tkdxLabels.join(", ") }}.</span></template>
              <template v-if="holisticV6.thvxLabels.length"> <span data-test="lifeoverview-holistic-thvx">Hợp dịu xung: {{ holisticV6.thvxLabels.join(", ") }}.</span></template>
            </p>
          </section>

          <!-- SECTION 2: Nhật chủ -->
          <section class="lo-section">
            <h2>{{ report.section_2_day_master.title }}</h2>
            <div class="day-master-box">
              <div class="dm-label">{{ report.section_2_day_master.stem_profile.label }}</div>
              <div class="dm-image">{{ report.section_2_day_master.stem_profile.image }}</div>
              <p class="dm-personality">{{ report.section_2_day_master.stem_profile.personality }}</p>
            </div>
            <p v-if="report.section_2_day_master.plain_dual?.plain_label && report.section_2_day_master.plain_dual?.tuong_doi_song_hien_dai" class="lo-source" data-test="lifeoverview-dm-plain">
              <b>Nhật Chủ đời thường ({{ report.section_2_day_master.plain_dual.plain_label }}):</b> {{ String(report.section_2_day_master.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ report.section_2_day_master.plain_dual.dieu_tiet ? ` ${report.section_2_day_master.plain_dual.dieu_tiet}` : "" }}
            </p>
            <p v-if="report.section_2_day_master.seasonal_bridge?.bat_tu_imagery?.title_vi" class="lo-source" data-test="lifeoverview-bridge">
              <b>Khí hậu mùa sinh (10×12):</b> {{ report.section_2_day_master.seasonal_bridge.bat_tu_imagery.title_vi }}.{{ report.section_2_day_master.seasonal_bridge.chu_dich?.full_name_vi ? ` Chu Dịch: ${report.section_2_day_master.seasonal_bridge.chu_dich.full_name_vi}.` : "" }}{{ report.section_2_day_master.seasonal_bridge.dong_y_nhip_song?.medical_guard_vi ? ` ${report.section_2_day_master.seasonal_bridge.dong_y_nhip_song.medical_guard_vi}` : "" }}
            </p>

            <h3>Năm hành đối với bạn</h3>
            <ul class="vai-list">
              <li v-for="v in report.section_2_day_master.vai" :key="v.hanh"><b>{{ v.hanh }}</b>: {{ v.vai }}.</li>
            </ul>
          </section>

          <!-- SECTION 3: Dụng thần -->
          <section class="lo-section">
            <h2>{{ report.section_3_dung_than.title }}</h2>
            <p v-for="c in report.section_3_dung_than.loi" :key="c">{{ c }}</p>
            <p v-if="report.section_3_dung_than.plain_dual?.plain_label && report.section_3_dung_than.plain_dual?.tuong_doi_song_hien_dai" class="lo-source" data-test="lifeoverview-dungthan-plain">
              <b>{{ report.section_3_dung_than.plain_dual.plain_label }}:</b> {{ String(report.section_3_dung_than.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ report.section_3_dung_than.plain_dual.dieu_tiet ? ` ${report.section_3_dung_than.plain_dual.dieu_tiet}` : "" }}
            </p>
            <p v-if="report.section_3_dung_than.source_ref" class="lo-source">Nguồn: {{ report.section_3_dung_than.source_ref }}</p>
          </section>

          <!-- SECTION 4: Đại Vận -->
          <section class="lo-section">
            <h2>{{ report.section_4_dai_van.title }}</h2>
            <p>Bát Tự chia đời người thành từng chặng mười năm, mỗi chặng mang một cặp chữ. Sách gọi là đại vận.
              <template v-if="report.section_4_dai_van.tuoi"> (Tính theo <b>{{ report.section_4_dai_van.tuoi }} tuổi ta</b>, tương đương {{ report.section_4_dai_van.tuoi_tay }} tuổi dương.)</template>
            </p>
            <p v-if="report.section_4_dai_van.source_ref" class="lo-source">Nguồn: {{ report.section_4_dai_van.source_ref }}</p>
            <ul class="chang-list">
              <li v-for="v in report.section_4_dai_van.vans" :key="v.tu" :class="{ dang: v.dang_di }">
                <b>{{ v.tu }} đến {{ v.den }} tuổi</b> · {{ v.can_chi }}<em v-if="v.dang_di"> · chặng bạn đang đi</em>
                <span>{{ v.loi }}</span>
                <span v-if="v.stem_plain?.plain_label || v.nap_am_plain?.plain_label" class="lo-source" data-test="lifeoverview-daivan-plain">
                  {{ [v.stem_plain?.plain_label, v.nap_am_plain?.plain_label].filter(Boolean).join(" · ") }}{{ (v.nap_am_plain?.tuong_doi_song_hien_dai || v.stem_plain?.tuong_doi_song_hien_dai) ? ` — ${String(v.nap_am_plain?.tuong_doi_song_hien_dai || v.stem_plain?.tuong_doi_song_hien_dai).replace(/\.+$/, "")}.` : "" }}
                </span>
              </li>
            </ul>
          </section>

          <!-- SECTION 5: Hà Lạc -->
          <section class="lo-section">
            <h2>{{ report.section_5_ha_lac.title }}</h2>
            <div class="hai-que">
              <figure v-for="q in haiQue" :key="q.nhan">
                <HexagramSvg :upper="q.tren" :lower="q.duoi" :moving-line="q.hao_chu" :size="120" :show-label="false" />
                <figcaption><b>{{ q.ten }}</b><br>{{ q.nhan }}, {{ q.tu }} đến {{ q.den }} tuổi<br>vạch chủ: vạch {{ q.hao_chu }}</figcaption>
              </figure>
            </div>
            <p>Vạch đếm từ dưới lên. Mỗi vạch là một chặng, vạch liền chín năm, vạch đứt sáu năm. Đời bắt đầu từ vạch chủ rồi đi lên.
              <template v-if="hieuVach">Bạn đang ở vạch {{ hieuVach.hao }} của quẻ {{ hieuVach.que }}, từ {{ hieuVach.tu }} đến {{ hieuVach.den }} tuổi.</template>
            </p>
            <p v-if="report.section_5_ha_lac.source_ref" class="lo-source">Nguồn: {{ report.section_5_ha_lac.source_ref }}</p>
          </section>

          <!-- SECTION 6: Sự nghiệp -->
          <section class="lo-section">
            <h2>{{ report.section_6_career.title }}</h2>
            <p>Người đời nay hay xếp nghề theo năm hành. Dưới đây là nghề thuộc hành nên dựa vào ({{ report.section_6_career.dung_hanh }}) và hành của ngày sinh bạn, xem cho biết thôi.</p>
            <div class="career-grid">
              <div v-for="c in report.section_6_career.candidates" :key="c" class="career-pill">{{ c }}</div>
            </div>
          </section>

          <!-- SECTION 7: Hôn nhân -->
          <section class="lo-section">
            <h2>{{ report.section_7_marriage.title }}</h2>
            <p v-if="!report.section_7_marriage.marriage" class="note">
              {{ report.section_7_marriage.note }}
            </p>
            <div v-else>
              <p><b>Người kia:</b> {{ report.section_7_marriage.marriage.person_b.name }} —
                Năm {{ report.section_7_marriage.marriage.person_b.year }} —
                Nạp âm {{ report.section_7_marriage.marriage.person_b.nap_am }}</p>
              <p v-if="report.section_7_marriage.marriage.person_b?.nap_am_plain?.plain_label && report.section_7_marriage.marriage.person_b?.nap_am_plain?.tuong_doi_song_hien_dai" class="lo-source" data-test="lifeoverview-marriage-napam-plain">
                <b>Nạp âm người kia ({{ report.section_7_marriage.marriage.person_b.nap_am_plain.plain_label }}):</b> {{ String(report.section_7_marriage.marriage.person_b.nap_am_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="report.section_7_marriage.marriage.nap_am_relation_plain?.plain_label && report.section_7_marriage.marriage.nap_am_relation_plain?.modern_analogy" class="lo-source" data-test="lifeoverview-marriage-rel-plain">
                <b>Nhịp tương tác Nạp âm ({{ report.section_7_marriage.marriage.nap_am_relation_plain.plain_label }}):</b> {{ String(report.section_7_marriage.marriage.nap_am_relation_plain.modern_analogy).replace(/\.+$/, "") }}.
              </p>
              <p v-if="report.section_7_marriage.marriage.person_b?.day_plain?.plain_label && report.section_7_marriage.marriage.person_b?.day_plain?.tuong_doi_song_hien_dai" class="lo-source" data-test="lifeoverview-marriage-day-plain">
                <b>Nhật chủ người kia ({{ report.section_7_marriage.marriage.person_b.day_plain.plain_label }}):</b> {{ String(report.section_7_marriage.marriage.person_b.day_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="report.section_7_marriage.marriage.nhat_chu_relation_plain?.plain_label && report.section_7_marriage.marriage.nhat_chu_relation_plain?.modern_analogy" class="lo-source" data-test="lifeoverview-marriage-dm-rel-plain">
                <b>Nhịp tương tác Nhật chủ ({{ report.section_7_marriage.marriage.nhat_chu_relation_plain.plain_label }}):</b> {{ String(report.section_7_marriage.marriage.nhat_chu_relation_plain.modern_analogy).replace(/\.+$/, "") }}.
              </p>
              <p><b>Tổng điểm:</b> {{ report.section_7_marriage.marriage.total_score }}</p>
              <p><b>Đánh giá:</b> {{ report.section_7_marriage.marriage.grade }}</p>
              <p>{{ report.section_7_marriage.marriage.summary }}</p>
              <h4 v-if="report.section_7_marriage.marriage.blessings.length">Chỗ hợp nhau</h4>
              <ul><li v-for="b in report.section_7_marriage.marriage.blessings" :key="b">{{ b }}</li></ul>
              <h4 v-if="report.section_7_marriage.marriage.warnings.length">Chỗ nên để ý</h4>
              <ul><li v-for="w in report.section_7_marriage.marriage.warnings" :key="w">{{ w }}</li></ul>
            </div>
          </section>

          <!-- SECTION 8: Sức khoẻ -->
          <section class="lo-section">
            <h2>{{ report.section_8_health.title }}</h2>
            <p v-if="report.section_8_health.weak_areas.length">
              Tám chữ của bạn ít hành {{ report.section_8_health.weak_areas.join(', ') }}. Mỗi hành ứng với vài bộ phận trong người, nên giữ gìn thêm chỗ ấy.
            </p>
            <ul class="health-list">
              <li v-for="(note, h) in report.section_8_health.health_notes" :key="h">
                <b>{{ h }}:</b> {{ note }}
              </li>
            </ul>
            <p class="lo-source" data-test="lifeoverview-health-guard">Lưu ý: Mục này chỉ tham khảo theo lối đọc ngũ hành xưa, không thay thế tư vấn, chẩn đoán hay điều trị y khoa.</p>
          </section>

          <!-- SECTION 9: Phương hướng + may mắn -->
          <section class="lo-section">
            <h2>{{ report.section_9_favorable.title }}</h2>
            <div class="fav-grid">
              <div class="fav-cell good">
                <h4>Hợp với bạn</h4>
                <p><b>Màu:</b> {{ report.section_9_favorable.favorable.colors }}</p>
                <p><b>Hướng:</b> {{ report.section_9_favorable.favorable.direction }}</p>
                <p><b>Số:</b> {{ report.section_9_favorable.favorable.numbers?.join(', ') }}</p>
              </div>
              <div class="fav-cell bad" v-if="report.section_9_favorable.avoid_colors.length">
                <h4>Bớt dùng</h4>
                <p><b>Màu:</b> {{ report.section_9_favorable.avoid_colors.join(', ') }}</p>
                <p><b>Vì hành này đã nhiều:</b> {{ report.section_9_favorable.avoid_hanh.join(', ') }}</p>
              </div>
            </div>
          </section>

          <!-- SECTION 10: Lời Thầy -->
          <section class="lo-section advice">
            <h2>{{ report.section_10_advice.title }}</h2>
            <ol class="advice-list">
              <li v-for="(p, i) in report.section_10_advice.key_principles" :key="i">{{ p }}</li>
            </ol>
          </section>

          <footer class="lo-footer no-print">
            <p>Lập tại kinhdich.online</p>
          </footer>
        </article>
      </div>
    </div>
  </div>
</template>

<style scoped>
.lo-modal {
  position: fixed; inset: 0;
  background: var(--read-surface);
  z-index: 2000;
  display: flex; align-items: flex-start; justify-content: center;
  padding: 2rem 1rem;
  overflow-y: auto;
}
.lo-content {
  background: var(--read-bg);
  border-radius: 8px;
  width: 100%;
  max-width: 800px;
  position: relative;
  color: var(--read-text);
}

/* Form (initial) */
.lo-form {
  padding: 1.5rem 1.75rem;
}
.lo-close {
  position: absolute; top: 0.7rem; right: 1rem;
  background: var(--read-cite-bg);
  color: var(--read-link);
  border: none; padding: 0.3rem 0.7rem;
  border-radius: 4px; cursor: pointer;
}
.lo-form h2 { margin: 0 0 0.4rem; color: var(--read-heading); }
.lo-form h4 { color: var(--read-han); margin: 0.85rem 0 0.3rem; font-size: calc(15px * var(--reading-scale)); }
.lo-hint { color: var(--read-text-dim); font-size: calc(14px * var(--reading-scale)); line-height: 1.6; margin: 0 0 0.85rem; }
.form-row { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.5rem; }
.form-row label { flex: 1; display: flex; flex-direction: column; font-size: 0.8rem; color: var(--read-text-dim); }
.form-row input, .form-row select {
  margin-top: 0.18rem;
  padding: 0.38rem 0.55rem;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 3px;
  font-size: 0.85rem;
}
.spouse-section { margin: 0.5rem 0 0.85rem; padding: 0.4rem 0; }
.spouse-section summary { cursor: pointer; color: var(--read-link); font-size: 0.85rem; padding: 0.3rem 0; }
.btn-primary, .btn-secondary {
  padding: 0.55rem 1rem;
  border: none; border-radius: 4px; cursor: pointer;
  font-weight: 600; font-size: 0.88rem;
  margin: 0.5rem 0.4rem 0 0;
}
.btn-primary { background: var(--read-btn-bg); color: var(--read-btn-fg); }
.btn-secondary { background: var(--read-cite-bg); color: var(--read-link); }
.err { color: var(--read-vermilion-text); margin: 0.4rem 0 0; }

/* Toolbar */
.lo-toolbar {
  display: flex;
  gap: 0.4rem;
  padding: 0.85rem 1rem;
  background: var(--read-bg-soft);
  position: sticky; top: 0; z-index: 10;
  border-radius: 8px 8px 0 0;
}

/* Report (A4 simulation) */
.lo-report { padding: 0; max-height: 90vh; overflow-y: auto; }
.lo-paper {
  background: var(--read-bg);
  color: var(--read-text);
  padding: 2rem 2.5rem;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: calc(16px * var(--reading-scale));
  line-height: 1.7;
}

/* Cover */
.lo-cover {
  text-align: center;
  padding: 4rem 1rem 5rem;
  border-bottom: 2px dashed var(--read-border);
  position: relative;
  page-break-after: always;
}
.lo-watermark {
  font-size: 6rem;
  color: var(--read-cite-bg);
  position: absolute;
  top: 30%;
  left: 50%;
  transform: translate(-50%, -50%);
}
.lo-cover h1 {
  font-size: 26pt;
  letter-spacing: 0.05em;
  color: var(--read-heading);
  margin: 0 0 0.5rem;
}
.lo-cover h2 { color: var(--read-han); font-size: 20pt; margin: 0 0 1rem; }
.lo-subtitle { color: var(--read-text-dim); font-size: 11pt; }
.lo-school { color: var(--read-han); font-style: italic; margin: 2rem 0; }
.lo-disclaimer { font-size: 9pt; color: var(--read-text-faint); margin-top: 3rem; }

.lo-section {
  margin: 1.5rem 0;
  page-break-inside: avoid;
}
.lo-section h2 {
  color: var(--read-heading);
  border-bottom: 1px solid var(--read-border);
  padding-bottom: 0.3rem;
  font-size: 14pt;
  margin: 2rem 0 0.85rem;
}
.lo-section h3 { color: var(--read-han); font-size: 12pt; margin: 0.85rem 0 0.3rem; }
.lo-section h4 { color: var(--read-heading); font-size: 11pt; margin: 0.6rem 0 0.25rem; }
.lo-section p { margin: 0.4rem 0; }
.lo-section b { color: var(--read-heading); }

/* 4 pillars */
.four-pillars {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.5rem;
  margin: 0.6rem 0;
}
.pillar-col {
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 0.5rem 0.4rem;
  text-align: center;
  background: var(--read-surface);
  font-size: 9pt;
}
.pillar-col.master {
  background: var(--read-cite-bg);
  border: 2px solid var(--read-rule);
}
.p-pos { font-size: 8pt; color: var(--read-text-dim); }
.p-domain { font-size: 7pt; color: var(--read-text-faint); margin-bottom: 0.2rem; line-height: 1.3; }
.p-stem { font-size: 15pt; font-weight: 700; color: var(--read-han); }
.p-branch { font-size: 13pt; color: var(--read-han); margin-top: -0.2rem; }
.p-el { font-size: 8pt; color: var(--read-text-dim); }
.p-hidden { font-size: 7pt; color: var(--read-text-faint); margin-top: 0.3rem; }

.hanh-bars { padding: 0.4rem 0; }
.hanh-bar { display: flex; align-items: center; gap: 0.4rem; padding: 0.15rem 0; }
.hb-name { width: 50px; font-weight: 600; color: var(--read-heading); }
.hb-bar { height: 12px; background: var(--read-rule); border-radius: 2px; }
.hb-count { font-size: 9pt; color: var(--read-text-dim); }

.hanh-pill {
  display: inline-block;
  padding: 0.1rem 0.4rem;
  margin: 0 0.15rem;
  background: var(--read-cite-bg);
  color: var(--read-han);
  border-radius: 3px;
  font-size: 9pt;
}
.hanh-pill.bad { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }

/* Day master */
.day-master-box {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-cite-accent);
  padding: 0.7rem 1rem;
  border-radius: 4px;
  margin: 0.6rem 0;
}
.dm-label { font-size: 14pt; font-weight: 700; color: var(--read-heading); }
.dm-image { color: var(--read-han); font-style: italic; margin: 0.2rem 0 0.4rem; }
.dm-personality { line-height: 1.7; }


/* Đại Vận */


/* Career */
.career-grid {
  display: flex; flex-wrap: wrap; gap: 0.3rem;
  margin: 0.3rem 0;
}
.career-pill {
  background: var(--read-cite-bg);
  padding: 0.25rem 0.6rem;
  border-radius: 3px;
  font-size: 9pt;
}

/* Health */
.health-list { padding-left: 1.4rem; }
.health-list li { padding: 0.2rem 0; }

/* Favorable */
.fav-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.5rem;
}
.fav-cell { padding: 0.5rem 0.7rem; border-radius: 4px; }
.fav-cell.good { background: var(--read-note-bg); border-left: 2px solid var(--read-jade); }
.fav-cell.bad { background: var(--read-vermilion-soft); border-left: 2px solid var(--read-vermilion); }
.fav-cell h4 { margin: 0 0 0.3rem; }

/* Advice */
.advice-list { padding-left: 1.3rem; }
.advice-list li {
  padding: 0.3rem 0;
  line-height: 1.65;
}
.lo-source { font-size: 0.82rem; color: var(--read-text-dim); font-style: italic; margin-top: 0.25rem; }
.lo-footer { text-align: center; font-size: 8pt; color: var(--read-text-faint); padding: 1rem; }

.note { color: var(--read-text-faint); font-style: italic; }

/* PRINT MODE — A4 */
@media print {
  .lo-modal {
    position: static;
    background: white;
    padding: 0;
    overflow: visible;
  }
  .lo-content {
    background: white;
    max-width: none;
    box-shadow: none;
  }
  .lo-paper {
    padding: 1.5cm 2cm;
    font-size: 10.5pt;
  }
  .no-print { display: none !important; }
  .lo-section { page-break-inside: avoid; }
  .lo-cover { page-break-after: always; }
  body { background: white !important; }
}
.vai-list, .chang-list { list-style: none; padding: 0; margin: 0.5rem 0; }
.vai-list li { padding: 0.25rem 0; }
.chang-list li { padding: 0.5rem 0.75rem; border-left: 3px solid var(--read-border); margin: 0.4rem 0; }
.chang-list li.dang { border-left-color: var(--read-rule); background: var(--read-cite-bg); }
.chang-list li span { display: block; color: var(--read-text-dim); }
.hai-que { display: flex; flex-wrap: wrap; gap: 1.5rem; justify-content: center; margin: 1rem 0; }
.hai-que figure { margin: 0; text-align: center; }
.hai-que svg { display: block; margin: 0 auto 0.5rem; }
.hanh-pill { margin-left: 0.35rem; }
.lo-toolbar button { white-space: nowrap; margin-top: 0; }
@media screen and (max-width: 720px) {
  .lo-modal { padding: 0.75rem 0.5rem; }
  .lo-paper { padding: 1rem; }
  .lo-cover { padding: 1.5rem 0.25rem; }
  .lo-cover h1 { font-size: 1.6rem; }
  .lo-toolbar { padding: 0.6rem; }
  .lo-toolbar button { padding: 0.5rem 0.7rem; margin-right: 0; }
  .lo-disclaimer { margin-top: 1rem; font-size: 0.85rem; }
  .four-pillars { grid-template-columns: 1fr 1fr; }
  .pillar-col .p-pos, .pillar-col .p-domain, .pillar-col .p-el, .pillar-col .p-hidden, .p-domain { font-size: 0.85rem; }
}
</style>
