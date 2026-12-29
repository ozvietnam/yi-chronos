<script setup>
import { ref, computed } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";

const activeTab = ref("duong_trach");
const form = ref({
  facing_deg: 180,
  birth_year: 1988,
  gender: "nam",
  survey_year: 2026,
  solar_month_index: 1,
  lat_deg: 21.03,
  magnetic_declination_deg: 0.0,
  trung_cung_mode: "classical",
});

const todayIso = (() => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
})();

const tnForm = ref({
  start_date: todayIso,
  days: 14,
  birth_year: 1988,
});

const dtResult = ref(null);
const tnResult = ref(null);
const loading = ref(false);
const error = ref("");

const compassAngleStyle = computed(() => ({
  transform: `rotate(${Number(form.value.facing_deg) || 0}deg)`,
}));

async function runDuongTrach() {
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/phong-thuy/duong-trach", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        facing_deg: Number(form.value.facing_deg),
        birth_year: Number(form.value.birth_year),
        gender: form.value.gender,
        survey_year: Number(form.value.survey_year),
        solar_month_index: Number(form.value.solar_month_index),
        lat_deg: Number(form.value.lat_deg),
        magnetic_declination_deg: Number(form.value.magnetic_declination_deg),
        trung_cung_mode: form.value.trung_cung_mode,
      }),
    });
    if (!r.ok) {
      const body = await r.json().catch(() => ({}));
      throw new Error(loiDeHieu(r.status, body.detail));
    }
    dtResult.value = await r.json();
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}

async function runTrachNhat() {
  loading.value = true;
  error.value = "";
  try {
    const qs = new URLSearchParams({
      start_date: tnForm.value.start_date,
      days: String(tnForm.value.days),
    });
    if (tnForm.value.birth_year) qs.set("birth_year", String(tnForm.value.birth_year));
    const r = await fetch(`/api/phong-thuy/trach-nhat?${qs.toString()}`);
    if (!r.ok) {
      const body = await r.json().catch(() => ({}));
      throw new Error(loiDeHieu(r.status, body.detail));
    }
    tnResult.value = await r.json();
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <section class="pt-panel">
    <header class="pt-header">
      <h2>Phong Thủy Dương Trạch &amp; Trạch Nhật</h2>
      <p class="pt-sub">
        Tách bạch rõ <strong>Vật lý kiến trúc đo được (TIER_A)</strong> khỏi hệ quy ước truyền thống
        Bát Trạch, Phi Tinh và <em>Hiệp Kỷ Biện Phương Thư</em> (PUBLIC-DOMAIN, TIER_C).
      </p>
      <div class="pt-tabs" role="tablist">
        <button
          type="button"
          class="pt-tab"
          :class="{ active: activeTab === 'duong_trach' }"
          @click="activeTab = 'duong_trach'"
        >
          Dương Trạch 360°
        </button>
        <button
          type="button"
          class="pt-tab"
          :class="{ active: activeTab === 'trach_nhat' }"
          @click="activeTab = 'trach_nhat'"
        >
          Trạch Nhật Hiệp Kỷ
        </button>
      </div>
    </header>

    <div v-if="error" class="pt-error" role="alert">{{ error }}</div>

    <!-- TAB 1: DƯƠNG TRẠCH -->
    <div v-if="activeTab === 'duong_trach'" class="pt-body">
      <div class="pt-form-grid">
        <label>
          Góc hướng mặt tiền (°)
          <input v-model.number="form.facing_deg" type="number" min="0" max="359.9" step="0.5" />
        </label>
        <label>
          Năm sinh gia chủ
          <input v-model.number="form.birth_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Giới tính
          <select v-model="form.gender">
            <option value="nam">Nam</option>
            <option value="nữ">Nữ</option>
          </select>
        </label>
        <label>
          Vĩ độ nơi ở (°N)
          <select v-model.number="form.lat_deg">
            <option :value="21.03">Hà Nội (21,03°N)</option>
            <option :value="16.05">Đà Nẵng (16,05°N)</option>
            <option :value="10.82">TP.HCM (10,82°N)</option>
          </select>
        </label>
        <label>
          Năm / Tháng tiết khí
          <div class="pt-inline">
            <input v-model.number="form.survey_year" type="number" min="1864" max="2100" />
            <input v-model.number="form.solar_month_index" type="number" min="1" max="12" />
          </div>
        </label>
        <label>
          Quy ước Trung Cung (5)
          <select v-model="form.trung_cung_mode">
            <option value="classical">Cổ điển (5/9 Tây – 4/9 Đông)</option>
            <option value="balanced">Cân bằng (50/50)</option>
          </select>
        </label>
        <label>
          Độ lệch từ thiên văn (°)
          <input v-model.number="form.magnetic_declination_deg" type="number" min="-30" max="30" step="0.1" />
        </label>
      </div>

      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runDuongTrach">
          {{ loading ? "Đang tính..." : "Phân tích Dương Trạch" }}
        </button>
      </div>

      <div v-if="dtResult" class="pt-results">
        <div class="pt-reconcile">{{ dtResult.reconciliation_tier_a_vs_c }}</div>

        <div class="pt-grid-3">
          <article class="pt-card">
            <h3>La bàn 24 Sơn</h3>
            <div class="pt-compass-wrap">
              <svg viewBox="0 0 120 120" class="pt-compass" aria-label="Kim la bàn phương hướng">
                <circle cx="60" cy="60" r="52" fill="#faf6ee" stroke="#b0893e" stroke-width="2" />
                <text x="60" y="18" text-anchor="middle" font-size="9" fill="#8c2d19">Bắc 0°</text>
                <text x="60" y="110" text-anchor="middle" font-size="9" fill="#6b5e52">Nam 180°</text>
                <text x="106" y="63" text-anchor="middle" font-size="9" fill="#6b5e52">Đ</text>
                <text x="14" y="63" text-anchor="middle" font-size="9" fill="#6b5e52">T</text>
                <g :style="compassAngleStyle" style="transform-origin: 60px 60px">
                  <polygon points="60,22 55,60 65,60" fill="#8c2d19" />
                  <polygon points="60,96 55,60 65,60" fill="#b0893e" opacity="0.55" />
                </g>
              </svg>
            </div>
            <p><strong>Sơn {{ dtResult.la_ban.son }} ({{ dtResult.la_ban.han }})</strong> · Cung {{ dtResult.la_ban.quai }} ({{ dtResult.la_ban.phuong_vi }})</p>
            <p class="pt-muted">{{ dtResult.la_ban.boundary_note }}</p>
          </article>

          <article class="pt-card">
            <h3>Vật lý kiến trúc (TIER_A)</h3>
            <p class="pt-score">{{ dtResult.vat_ly_kien_truc.metrics.climate_score }} / 100</p>
            <p><strong>{{ dtResult.vat_ly_kien_truc.metrics.climate_grade }}</strong></p>
            <ul>
              <li>Tải nhiệt nắng chiều: {{ dtResult.vat_ly_kien_truc.metrics.afternoon_heat_risk }}</li>
              <li>Đón gió Đông Nam hè: {{ dtResult.vat_ly_kien_truc.metrics.cool_breeze_score }}</li>
              <li>Tỷ lệ vươn mái gợi ý: {{ dtResult.vat_ly_kien_truc.ideal_summer_overhang_ratio }}</li>
            </ul>
          </article>

          <article class="pt-card">
            <h3>Bát Trạch (TIER_C)</h3>
            <p><strong>{{ dtResult.bat_trach.cung_phi.label }}</strong></p>
            <p>Du niên hướng nhà: <strong>{{ dtResult.bat_trach.du_nien.ten }}</strong></p>
            <p class="pt-muted">{{ dtResult.bat_trach.du_nien.goi_y }}</p>
            <p class="pt-muted">{{ dtResult.bat_trach.base_rate_note }}</p>
          </article>
        </div>

        <article class="pt-card pt-loshu-wrap">
          <h3>Lạc Thư Cửu Cung Phi Tinh — Vận {{ dtResult.phi_tinh.van }} · Năm {{ dtResult.phi_tinh.year }} ({{ dtResult.phi_tinh.year_branch }})</h3>
          <div class="pt-loshu-grid">
            <div v-for="cell in dtResult.phi_tinh.cells" :key="cell.palace" class="pt-loshu-cell">
              <div class="pt-cell-head">{{ cell.quai }} · {{ cell.phuong_vi }}</div>
              <div class="pt-cell-stars">
                <span>Vận {{ cell.van_star }}</span>
                <strong>Năm {{ cell.year_star }}</strong>
                <span>Tháng {{ cell.month_star }}</span>
              </div>
              <div v-if="cell.flags.length" class="pt-cell-flags">{{ cell.flags.join(" · ") }}</div>
            </div>
          </div>
          <p class="pt-muted">{{ dtResult.phi_tinh.epistemic_note }}</p>
        </article>
      </div>
    </div>

    <!-- TAB 2: TRẠCH NHẬT -->
    <div v-else class="pt-body">
      <div class="pt-form-grid">
        <label>
          Ngày bắt đầu
          <input v-model="tnForm.start_date" type="date" />
        </label>
        <label>
          Số ngày quét (1–60)
          <input v-model.number="tnForm.days" type="number" min="1" max="60" />
        </label>
        <label>
          Năm sinh đối chiếu (tuỳ chọn)
          <input v-model.number="tnForm.birth_year" type="number" min="1900" max="2100" />
        </label>
      </div>
      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runTrachNhat">
          {{ loading ? "Đang tính..." : "Xem lịch Trạch Nhật" }}
        </button>
      </div>

      <div v-if="tnResult" class="pt-results">
        <p class="pt-reconcile">
          Tỷ lệ nền dải {{ tnResult.days }} ngày: Hoàng Đạo {{ (tnResult.hoang_dao_rate * 100).toFixed(1) }}% ·
          Có cờ kỵ truyền thống {{ (tnResult.flagged_ky_rate * 100).toFixed(1) }}%.
        </p>
        <div class="pt-table-wrap">
          <table class="pt-table">
            <thead>
              <tr>
                <th>Dương / Âm</th>
                <th>Can Chi ngày</th>
                <th>Trực</th>
                <th>Hoàng / Hắc</th>
                <th>28 Tú</th>
                <th>Ghi chú</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="it in tnResult.items" :key="it.date">
                <td>{{ it.date }}<br /><span class="pt-muted">Âm {{ it.lunar.label }}</span></td>
                <td>{{ it.can_chi.day }}<br /><span class="pt-muted">{{ it.tiet_khi.latest }}</span></td>
                <td>{{ it.truc.ten }}</td>
                <td :class="it.hoang_hac.is_hoang_dao ? 'pt-good' : 'pt-muted'">{{ it.hoang_hac.ten }}</td>
                <td>{{ it.nhi_thap_bat_tu.ten_day_du }}</td>
                <td>
                  <span v-if="it.flags_ky.length">{{ it.flags_ky.join(", ") }}</span>
                  <span v-else>{{ it.summary_label }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="pt-muted">{{ tnResult.epistemic_note }}</p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.pt-panel {
  background: var(--read-bg, #faf6ee);
  color: var(--read-text, #1f1a17);
  border: 1px solid var(--read-border, #d8ccb8);
  border-radius: 12px;
  padding: 16px;
}
.pt-header h2 {
  margin: 0 0 6px;
  color: var(--read-han, #8c2d19);
  font-family: Georgia, serif;
}
.pt-sub, .pt-muted {
  color: var(--read-text-soft, #6b5e52);
  font-size: 0.9rem;
}
.pt-tabs {
  display: flex;
  gap: 8px;
  margin-top: 10px;
}
.pt-tab {
  padding: 6px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border, #d8ccb8);
  background: transparent;
  cursor: pointer;
}
.pt-tab.active {
  background: #8c2d19;
  color: #faf6ee;
  border-color: #8c2d19;
}
.pt-form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px;
  margin: 14px 0;
}
.pt-form-grid label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 0.85rem;
}
.pt-inline { display: flex; gap: 6px; }
.pt-btn-primary {
  background: #8c2d19;
  color: #faf6ee;
  border: none;
  border-radius: 8px;
  padding: 8px 16px;
  cursor: pointer;
}
.pt-error {
  margin-top: 10px;
  padding: 8px 12px;
  background: #fdf2ee;
  color: #8c2d19;
  border: 1px solid #d99b87;
  border-radius: 8px;
}
.pt-reconcile {
  margin: 12px 0;
  padding: 10px 12px;
  border-left: 3px solid #b0893e;
  background: #f3ecdf;
  border-radius: 4px;
}
.pt-grid-3 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}
.pt-card {
  border: 1px solid #d8ccb8;
  border-radius: 10px;
  padding: 12px;
  background: #fffdf8;
}
.pt-compass { width: 112px; height: 112px; display: block; margin: 0 auto 8px; }
.pt-score { font-size: 1.5rem; font-weight: 700; color: #2b6b4f; margin: 4px 0; }
.pt-loshu-wrap { margin-top: 12px; }
.pt-loshu-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.pt-loshu-cell {
  border: 1px solid #d8ccb8;
  border-radius: 8px;
  padding: 8px;
  background: #faf6ee;
}
.pt-cell-head { font-weight: 600; font-size: 0.85rem; }
.pt-cell-stars { display: flex; flex-wrap: wrap; gap: 6px; font-size: 0.8rem; margin-top: 4px; }
.pt-cell-flags { margin-top: 4px; font-size: 0.75rem; color: #8c2d19; }
.pt-table-wrap { overflow-x: auto; }
.pt-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.pt-table th, .pt-table td { border-bottom: 1px solid #e4dac9; padding: 6px 8px; text-align: left; }
.pt-good { color: #2b6b4f; font-weight: 600; }
</style>
