<script setup>
/**
 * QuickTasksPanel — 3 tác vụ nhanh đầu trang.
 *
 * 1. Xem ngày giờ tốt xấu (chọn ngày)
 * 2. Tìm lại giờ sinh theo phép phối kiểm của sách (ADR-0033)
 * 3. Xem 2 người có hợp nhau trong hôn nhân
 */
import { ref, computed, onBeforeUnmount, onMounted, watch } from "vue";
import { lazyPanel } from "../lib/lazyPanel.js";
import PersonPicker from "./PersonPicker.vue";
import { activePerson } from "../stores/userDataStore.js";
import { CalendarCheck, Clock, HeartHandshake, ScrollText } from "lucide-vue-next";
// 2 modal chỉ hiện sau khi bấm → tải riêng, không nằm trong chunk đầu.
const LifeOverviewModal = lazyPanel(() => import("./LifeOverviewModal.vue"));
const TimGioSinh = lazyPanel(() => import("./TimGioSinh.vue"));
const AuspiciousDayPanel = lazyPanel(() => import("./wiki/AuspiciousDayPanel.vue"));
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { kemMui } from "../lib/dongHo.js";

const props = defineProps({
  collapsed: { type: Boolean, default: false },
});

const activeTask = ref(null);  // null | 'auspicious' | 'quiz' | 'marriage' | 'life'
const quizSan = ref({});       // ngày sinh, giới tính đã gõ dở ở trang đầu: khỏi bắt gõ lại

// ─── Marriage Compat ──────────────────────────────────
const mForm = ref({
  birth_a_date: "",
  birth_a_hour: 8,
  name_a: "Anh",
  gender_a: "nam",
  birth_b_date: "1990-06-15",
  birth_b_hour: 14,
  name_b: "Đối phương",
  gender_b: "nữ",
});

// Người A (bản thân) tự điền từ profile; người B giữ để nhập đối phương.
let _lastSyncedA = null;
function _syncBirthA(force) {
  const p = activePerson.value;
  const dt = p?.birth_datetime_local;
  if (!dt) return;
  const d = dt.split("T")[0];
  if (force || !mForm.value.birth_a_date || mForm.value.birth_a_date === _lastSyncedA) {
    mForm.value.birth_a_date = d;
    const hh = parseInt((dt.split("T")[1] || "").slice(0, 2), 10);
    if (!Number.isNaN(hh)) mForm.value.birth_a_hour = hh;
    if (p.name) mForm.value.name_a = p.name;
    if (p.gender) mForm.value.gender_a = p.gender;
    _lastSyncedA = d;
  }
}
onMounted(() => _syncBirthA(false));
watch(() => activePerson.value?.person_key, () => _syncBirthA(true));
const mResult = ref(null);
const mLoading = ref(false);
const mError = ref("");

async function submitMarriage() {
  mLoading.value = true;
  mError.value = "";
  mResult.value = null;
  try {
    const a_iso = `${mForm.value.birth_a_date}T${String(mForm.value.birth_a_hour).padStart(2,'0')}:00:00`;
    const b_iso = `${mForm.value.birth_b_date}T${String(mForm.value.birth_b_hour).padStart(2,'0')}:00:00`;
    // Deep engine (bat_tu/compatibility): nạp âm + 5-hợp Can + cung phối + dụng thần
    // complementarity + spouse-check theo giới tính. Paradigm Iron Rule #4+6 (đọc khí,
    // không phán cứng) — thay engine "con giáp" nông + verdict cứng (#27).
    const r = await fetch("/api/bat-tu/compatibility", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({
        person_a_birth: a_iso,
        person_b_birth: b_iso,
        person_a_gender: mForm.value.gender_a,
        person_b_gender: mForm.value.gender_b,
        relationship_type: "spouse",
      })),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    const compat = d?.compatibility && typeof d.compatibility === "object" && !Array.isArray(d.compatibility) ? d.compatibility : null;
    if (!r.ok || !compat) {
      const msg = r.ok ? (typeof d?.message === "string" && d.message.trim() ? d.message : loiDeHieu(500)) : loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : undefined);
      mError.value = msg;
      return;
    }
    mResult.value = compat;
  } catch (e) {
    mError.value = loiDeHieu(0);
  } finally {
    mLoading.value = false;
  }
}

function openTask(task, san = null) {
  if (task === "quiz") {
    const p = activePerson.value;
    quizSan.value = { ngay: san?.ngay || p?.birth_datetime_local?.slice(0, 10) || "", gioi: san?.gioi || p?.gender || "" };
  }
  activeTask.value = task;
}

function closeTask() {
  activeTask.value = null;
}
function onEscapeKey(e) {
  if (e.key === "Escape" && activeTask.value !== null) {
    closeTask();
  }
}
// Bấm "＋ Hồ sơ" trong hộp thì trang đã sang mục khác: đóng hộp để không che mục ấy.
onMounted(() => {
  window.addEventListener("yi-nav-tab", closeTask);
  window.addEventListener("keydown", onEscapeKey);
});
onBeforeUnmount(() => {
  window.removeEventListener("yi-nav-tab", closeTask);
  window.removeEventListener("keydown", onEscapeKey);
});
defineExpose({ openTask });
</script>

<template>
  <div class="quick-tasks">
    <details v-if="collapsed" class="qt-collapsed">
      <summary>Công cụ tra cứu nhanh khác (Xem ngày tốt · Tìm giờ sinh · Hợp tuổi · Báo cáo Bát Tự)</summary>
      <div class="qt-grid qt-grid-in-details">
        <div class="qt-card yi-corners auspicious" role="button" tabindex="0" @click="openTask('auspicious')" @keydown.enter="openTask('auspicious')">
          <div class="qt-icon"><CalendarCheck :size="20" :stroke-width="1.7" /></div>
          <div class="qt-body">
            <h4>Xem ngày giờ tốt xấu</h4>
            <p>Chọn ngày cho việc lớn: chuyển nhà, khai trương, cưới hỏi, khởi công.</p>
            <span class="qt-cta">Bắt đầu →</span>
          </div>
        </div>
        <div class="qt-card yi-corners quiz" role="button" tabindex="0" @click="openTask('quiz')" @keydown.enter="openTask('quiz')">
          <div class="qt-icon"><Clock :size="20" :stroke-width="1.7" /></div>
          <div class="qt-body">
            <h4>Tìm lại giờ sinh</h4>
            <p>Không chắc giờ sinh? Máy lập lá số cho từng giờ còn phân vân, rồi hỏi vài câu sách Tử Vi dùng để phân biệt.</p>
            <span class="qt-cta">Bắt đầu →</span>
          </div>
        </div>
        <div class="qt-card yi-corners marriage" role="button" tabindex="0" @click="openTask('marriage')" @keydown.enter="openTask('marriage')">
          <div class="qt-icon"><HeartHandshake :size="20" :stroke-width="1.7" /></div>
          <div class="qt-body">
            <h4>Hợp tuổi hôn nhân</h4>
            <p>Hai người bù nhau ở đâu, dễ va nhau ở đâu. Cần tài khoản và hồ sơ của cả hai.</p>
            <span class="qt-cta">Bắt đầu →</span>
          </div>
        </div>
        <div class="qt-card yi-corners lifeoverview" role="button" tabindex="0" @click="openTask('life')" @keydown.enter="openTask('life')">
          <div class="qt-icon"><ScrollText :size="20" :stroke-width="1.7" /></div>
          <div class="qt-body">
            <h4>Báo cáo Bát Tự 10 mục</h4>
            <p>Tính cách, công việc, hôn nhân, sức khoẻ theo Bát Tự và Hà Lạc. Miễn phí, <b>in ra giấy hoặc lưu PDF được.</b></p>
            <span class="qt-cta">Lập báo cáo →</span>
          </div>
        </div>
      </div>
    </details>
    <template v-else>
    <div class="qt-header">
      <h3 class="qt-h3">Bạn đang cần việc gì?</h3>
      <p class="qt-hint">Bốn công cụ tra cứu nhanh, đối chiếu thẳng từ nguyên văn sách cổ.</p>
    </div>

    <div class="qt-grid">
      <!-- Card 1: Xem ngày giờ -->
      <div class="qt-card yi-corners auspicious" role="button" tabindex="0" @click="openTask('auspicious')" @keydown.enter="openTask('auspicious')">
        <div class="qt-icon"><CalendarCheck :size="20" :stroke-width="1.7" /></div>
        <div class="qt-body">
          <h4>Xem ngày giờ tốt xấu</h4>
          <p>Chọn ngày cho việc lớn: chuyển nhà, khai trương, cưới hỏi, khởi công.</p>
          <span class="qt-cta">Bắt đầu →</span>
        </div>
      </div>

      <!-- Card 2: Tìm lại giờ sinh -->
      <div class="qt-card yi-corners quiz" role="button" tabindex="0" @click="openTask('quiz')" @keydown.enter="openTask('quiz')">
        <div class="qt-icon"><Clock :size="20" :stroke-width="1.7" /></div>
        <div class="qt-body">
          <h4>Tìm lại giờ sinh</h4>
          <p>Không chắc giờ sinh? Máy lập lá số cho từng giờ còn phân vân, rồi hỏi vài câu sách Tử Vi dùng để phân biệt.</p>
          <span class="qt-cta">Bắt đầu →</span>
        </div>
      </div>

      <!-- Card 3: Hợp tuổi hôn nhân -->
      <div class="qt-card yi-corners marriage" role="button" tabindex="0" @click="openTask('marriage')" @keydown.enter="openTask('marriage')">
        <div class="qt-icon"><HeartHandshake :size="20" :stroke-width="1.7" /></div>
        <div class="qt-body">
          <h4>Hợp tuổi hôn nhân</h4>
          <p>Hai người bù nhau ở đâu, dễ va nhau ở đâu. Cần tài khoản và hồ sơ của cả hai.</p>
          <span class="qt-cta">Bắt đầu →</span>
        </div>
      </div>

      <!-- Card 4: Tổng quan cuộc đời -->
      <div class="qt-card yi-corners lifeoverview" role="button" tabindex="0" @click="openTask('life')" @keydown.enter="openTask('life')">
        <div class="qt-icon"><ScrollText :size="20" :stroke-width="1.7" /></div>
        <div class="qt-body">
          <h4>Báo cáo Bát Tự 10 mục</h4>
          <p>Tính cách, công việc, hôn nhân, sức khoẻ theo Bát Tự và Hà Lạc. Miễn phí, <b>in ra giấy hoặc lưu PDF được.</b></p>
          <span class="qt-cta">Lập báo cáo →</span>
        </div>
      </div>
    </div>
    </template>

    <div v-if="activeTask === 'auspicious'" class="qt-modal" role="dialog" aria-modal="true" @click.self="closeTask">
      <div class="qt-modal-content qt-modal-wide">
        <button class="qt-close" @click="closeTask" aria-label="Đóng">✕</button>
        <AuspiciousDayPanel />
      </div>
    </div>

    <!-- Modal: Life Overview -->
    <LifeOverviewModal v-if="activeTask === 'life'" @close="closeTask" />

    <!-- ─── Hộp: Tìm lại giờ sinh. Chọn xong một giờ thì trang đầu nhận (lib/gioSinhChon.js) và hộp tự đóng. ──── -->
    <div v-if="activeTask === 'quiz'" class="qt-modal" role="dialog" aria-modal="true" @click.self="closeTask">
      <div class="qt-modal-content qt-modal-wide qt-modal-doc">
        <button class="qt-close" aria-label="Đóng" @click="closeTask">✕</button>
        <TimGioSinh :ngay="quizSan.ngay" :gioi="quizSan.gioi" @chon="closeTask" />
      </div>
    </div>

    <!-- ─── Modal: Marriage Compat ────────────────────── -->
    <div v-if="activeTask === 'marriage'" class="qt-modal" role="dialog" aria-modal="true" @click.self="closeTask">
      <div class="qt-modal-content">
        <button type="button" class="qt-close" aria-label="Đóng" @click="closeTask">✕</button>
        <h2>Hợp tuổi hôn nhân</h2>
        <p class="qt-modal-hint">
          So ngày sinh hai người theo hệ quy chiếu Tứ Trụ cổ truyền: chỗ nào bù cho nhau, chỗ nào dễ va nhau.
          Đây là để hiểu nhau hơn, không phải lời phán nên hay không nên cưới.
        </p>

        <div class="m-form">
          <div class="m-person">
            <h4>Người A</h4>
            <input v-model="mForm.name_a" placeholder="Tên / vai trò" />
            <div class="m-row">
              <PersonPicker v-model="mForm.birth_a_date" mode="date" label="Chọn hồ sơ"
                @picked="p => { if (p.name) mForm.name_a = p.name; if (p.gender) mForm.gender_a = p.gender; }" />
              <select v-model.number="mForm.birth_a_hour">
                <option v-for="h in 24" :key="h-1" :value="h-1">{{ String(h-1).padStart(2,'0') }}h</option>
              </select>
            </div>
            <select v-model="mForm.gender_a" class="m-gender">
              <option value="nam">Nam</option>
              <option value="nữ">Nữ</option>
            </select>
          </div>
          <div class="m-person">
            <h4>Người B</h4>
            <input v-model="mForm.name_b" placeholder="Tên / vai trò" />
            <div class="m-row">
              <PersonPicker v-model="mForm.birth_b_date" mode="date" label="Chọn hồ sơ"
                @picked="p => { if (p.name) mForm.name_b = p.name; if (p.gender) mForm.gender_b = p.gender; }" />
              <select v-model.number="mForm.birth_b_hour">
                <option v-for="h in 24" :key="h-1" :value="h-1">{{ String(h-1).padStart(2,'0') }}h</option>
              </select>
            </div>
            <select v-model="mForm.gender_b" class="m-gender">
              <option value="nam">Nam</option>
              <option value="nữ">Nữ</option>
            </select>
          </div>
        </div>
        <button class="btn-primary" @click="submitMarriage" :disabled="mLoading">
          {{ mLoading ? "Đang xem…" : "Xem hợp tuổi" }}
        </button>
        <p v-if="mError" class="err" role="alert">{{ mError }}</p>

        <!-- Result (deep engine — đọc cấu hình khí, không verdict cứng) -->
        <div v-if="mResult" class="m-result">
          <div class="m-overall">
            <span class="m-overall-label">{{ mResult.overall?.label }}</span>
            <p class="m-summary">{{ mResult.overall?.narrative }}</p>
            <p v-if="mResult.overall?.base_rate_note" class="m-base-rate">{{ mResult.overall.base_rate_note }}</p>
            <p v-if="mResult.da_ty_dual_convention?.note_vi" class="m-da-ty-note">{{ mResult.da_ty_dual_convention.note_vi }}</p>
          </div>

          <div class="m-layers">
            <div v-if="mResult.nap_am" class="m-layer">
              <h5>Nạp âm</h5>
              <p>{{ mResult.nap_am.a?.name }} · {{ mResult.nap_am.b?.name }}
                : {{ mResult.nap_am.relation?.narrative || mResult.nap_am.relation?.type }}</p>
              <p v-if="mResult.nap_am.a?.plain_dual?.plain_label && mResult.nap_am.a?.plain_dual?.tuong_doi_song_hien_dai" class="m-base-rate" data-test="compat-napam-plain-a">
                <b>A ({{ mResult.nap_am.a.plain_dual.plain_label }}):</b> {{ String(mResult.nap_am.a.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="mResult.nap_am.b?.plain_dual?.plain_label && mResult.nap_am.b?.plain_dual?.tuong_doi_song_hien_dai" class="m-base-rate" data-test="compat-napam-plain-b">
                <b>B ({{ mResult.nap_am.b.plain_dual.plain_label }}):</b> {{ String(mResult.nap_am.b.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="mResult.nap_am.relation_plain?.plain_label && mResult.nap_am.relation_plain?.modern_analogy" class="m-base-rate" data-test="compat-napam-rel-plain">
                <b>Tương tác đời thường ({{ mResult.nap_am.relation_plain.plain_label }}):</b> {{ String(mResult.nap_am.relation_plain.modern_analogy).replace(/\.+$/, "") }}.
              </p>
            </div>
            <div v-if="mResult.day_master_compat" class="m-layer">
              <h5>Nhật chủ</h5>
              <p>{{ mResult.day_master_compat.narrative || mResult.day_master_compat.type }}</p>
              <p v-if="mResult.day_master_compat.a_plain?.plain_label && mResult.day_master_compat.a_plain?.tuong_doi_song_hien_dai" class="m-base-rate" data-test="compat-dm-plain-a">
                <b>A ({{ mResult.day_master_compat.a_plain.plain_label }}):</b> {{ String(mResult.day_master_compat.a_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="mResult.day_master_compat.b_plain?.plain_label && mResult.day_master_compat.b_plain?.tuong_doi_song_hien_dai" class="m-base-rate" data-test="compat-dm-plain-b">
                <b>B ({{ mResult.day_master_compat.b_plain.plain_label }}):</b> {{ String(mResult.day_master_compat.b_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
              </p>
              <p v-if="mResult.day_master_compat.relation_plain?.plain_label && mResult.day_master_compat.relation_plain?.modern_analogy" class="m-base-rate" data-test="compat-dm-rel-plain">
                <b>Tương tác đời thường ({{ mResult.day_master_compat.relation_plain.plain_label }}):</b> {{ String(mResult.day_master_compat.relation_plain.modern_analogy).replace(/\.+$/, "") }}.
              </p>
            </div>
            <div v-if="mResult.cung_phoi" class="m-layer">
              <h5>Cung phối (chi ngày)</h5>
              <p>{{ mResult.cung_phoi.a_chi }} · {{ mResult.cung_phoi.b_chi }}<span
                v-for="i in (mResult.cung_phoi.interactions || [])" :key="i.type"> · {{ i.type }}</span></p>
            </div>
            <div v-if="mResult.ngu_hanh_dynamics" class="m-layer">
              <h5>Ngũ hành bù trợ</h5>
              <p>{{ mResult.ngu_hanh_dynamics.narrative }}</p>
            </div>
            <div v-if="mResult.spouse_check" class="m-layer m-spouse">
              <h5>Soi Phu/Thê (Tài, Quan theo giới tính)</h5>
              <p>{{ mResult.spouse_check.narrative }}</p>
            </div>
          </div>

          <p v-if="mResult.closing" class="m-closing">{{ mResult.closing }}</p>
          <p v-if="mResult.paradigm_guard" class="m-paradigm">{{ mResult.paradigm_guard }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.quick-tasks {
  margin: 0.75rem 0 1rem;
  padding-top: 0.25rem;
}
.qt-collapsed {
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 10px 14px;
  background: var(--read-surface);
}
.qt-collapsed > summary {
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--read-heading);
  user-select: none;
}
.qt-grid-in-details {
  margin-top: 12px;
}

.qt-header { margin-bottom: 1rem; }
.qt-header h3 {
  margin: 0;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 1.35rem;
  font-weight: 700;
  letter-spacing: -0.015em;
}
.qt-h3 { display: flex; align-items: center; gap: 8px; }
.qt-hint { margin: 4px 0 0; font-size: 0.9rem; color: var(--read-text-dim); }

.qt-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}
@media (max-width: 640px) {
  .qt-grid { grid-template-columns: 1fr; }
}
.qt-card {
  position: relative;
  display: flex;
  align-items: flex-start;
  gap: 14px;
  padding: 20px;
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  border: 1px solid var(--read-border);
  border-radius: 16px;
  box-shadow: var(--read-shadow-card);
  cursor: pointer;
  transition: transform 190ms var(--ease-out-quart),
              border-color 190ms var(--ease-out-quart),
              background-color 190ms var(--ease-out-quart);
}
.qt-card:hover,
.qt-card:focus-visible {
  transform: translateY(-2px);
  border-color: var(--read-border-strong);
  outline: none;
}
.qt-card:active {
  transform: scale(0.99);
}
.qt-icon {
  width: 42px;
  height: 42px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 10px;
  background: linear-gradient(145deg, var(--read-vermilion-soft), var(--read-cite-bg));
  border: 1px solid var(--read-border-strong);
  color: var(--read-han);
  box-shadow: inset 0 1px 0 rgba(255, 246, 220, 0.16);
}
.qt-body { flex: 1; min-width: 0; }
.qt-body h4 {
  margin: 0 0 0.35rem;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 1.125rem;
  font-weight: 700;
  line-height: 1.3;
}
.qt-body p {
  margin: 0 0 0.65rem;
  color: var(--read-text-soft);
  font-size: 0.9rem;
  line-height: 1.55;
}
.qt-cta {
  display: inline-block;
  color: var(--read-han);
  font-size: 0.875rem;
  font-weight: 700;
  transition: transform 180ms var(--ease-out-quart);
}
.qt-card:hover .qt-cta {
  transform: translateX(4px);
}

/* Modal */
.qt-modal {
  position: fixed; inset: 0;
  background: rgba(0, 0, 0, 0.72);
  z-index: 1500;
  display: flex; align-items: center; justify-content: center;
  padding: 1.5rem;
  overflow-y: auto;
}
.qt-modal-content {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 1.35rem 1.5rem;
  max-width: 720px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  position: relative;
  color: var(--read-text);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
}
.qt-modal-doc { background: var(--read-bg); color: var(--read-text); border-color: var(--read-border); }
.qt-modal-doc .qt-close { background: var(--read-bg-soft); color: var(--read-text-dim); min-width: 36px; min-height: 36px; }
.qt-close {
  position: absolute; top: 0.75rem; right: 0.85rem;
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  border: 1px solid var(--read-border);
  min-width: 34px; min-height: 34px;
  padding: 0.25rem 0.55rem;
  border-radius: 6px; cursor: pointer; font-size: 0.875rem;
}
.qt-close:hover { color: var(--read-heading); border-color: var(--read-rule); }
.qt-modal-content h2 {
  margin: 0 0 0.45rem;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 1.35rem;
}
.qt-modal-hint { font-size: 0.875rem; color: var(--read-text-dim); margin: 0 0 0.9rem; line-height: 1.55; }

/* Quiz */
.quiz-q {
  margin-bottom: 0.85rem;
  padding: 0.65rem 0.85rem;
  background: var(--read-bg-soft);
  border-radius: 4px;
  border-left: 2px solid var(--read-rule);
}
.q-label { margin: 0 0 0.4rem; color: var(--read-heading); font-size: 0.9rem; }
.q-label b { color: var(--read-han); }
.q-options { display: flex; flex-direction: column; gap: 0.3rem; }
.q-options label {
  display: flex; align-items: flex-start; gap: 0.4rem;
  padding: 0.3rem 0.4rem;
  font-size: 0.875rem;
  color: var(--read-text);
  cursor: pointer;
  border-radius: 4px;
}
.q-options label:hover { background: var(--read-cite-bg); }
.quiz-actions { margin-top: 0.85rem; display: flex; gap: 0.5rem; }

/* Quiz result */
.qr-headline {
  text-align: center;
  padding: 1rem;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  margin-bottom: 0.85rem;
}
.qr-most { font-size: 1.4rem; font-family: var(--font-display); color: var(--read-heading); font-weight: 700; }
.qr-range { font-size: 0.95rem; color: var(--read-han); margin: 0.2rem 0; font-variant-numeric: tabular-nums; }
.qr-conf { font-size: 0.875rem; color: var(--read-text-dim); }
.qr-trait { font-size: 0.9rem; padding: 0.3rem 0; color: var(--read-text); line-height: 1.6; }
.qr-trait b { color: var(--read-heading); }
.qr-top3 { display: grid; gap: 0.4rem; }
.qr-top-item {
  padding: 0.55rem 0.75rem;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  font-size: 0.875rem;
}
.qr-top-item .qr-chi { color: var(--read-heading); font-weight: 600; }
.qr-top-item .qr-score { color: var(--read-han); font-size: 0.8125rem; font-variant-numeric: tabular-nums; }
.qr-top-item .qr-trait-small { color: var(--read-text-dim); font-size: 0.8125rem; font-style: italic; }

/* Marriage form */
.m-form {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 0.75rem;
  margin-bottom: 0.85rem;
}
.m-person {
  min-width: 0;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  padding: 0.8rem 0.9rem;
  border-radius: 8px;
}
.m-person h4 {
  margin: 0 0 0.45rem;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 0.95rem;
}
.m-person input, .m-person select {
  width: 100%;
  padding: 0.42rem 0.55rem;
  background: var(--read-bg);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 6px;
  margin-bottom: 0.35rem;
  font-size: 0.875rem;
  box-sizing: border-box;
}
.m-row { display: flex; flex-wrap: wrap; gap: 0.35rem; align-items: center; margin-bottom: 0.35rem; }
.m-person .m-row :deep(.pp) { flex: 1 1 180px; min-width: 0; max-width: 100%; }
.m-person .m-row :deep(.pp-sel) { flex: 1 1 0; width: auto; min-width: 0; text-overflow: ellipsis; overflow: hidden; margin: 0; }
.m-person .m-row > select { flex: 0 0 76px; width: 76px; min-width: 76px; margin: 0; }
.m-person .m-row > input { flex: 1 1 0; min-width: 0; margin: 0; }

.btn-primary, .btn-secondary {
  min-height: 44px;
  padding: 0.55rem 1.1rem;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 700;
  font-size: 0.9rem;
}
.btn-primary {
  background: var(--read-btn-bg);
  border: 1px solid var(--read-btn-bg);
  color: var(--read-btn-fg);
}
.btn-primary:hover:not(:disabled) { opacity: 0.92; }
.btn-secondary {
  background: transparent;
  border: 1px solid var(--read-border);
  color: var(--read-text);
}

.err { color: var(--read-vermilion-text); margin: 0.4rem 0 0; font-size: 0.875rem; }

/* Marriage result */
.m-result { margin-top: 1rem; }
.m-overall {
  padding: 0.7rem 0.9rem;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-rule);
  border-radius: 0 6px 6px 0;
  margin-bottom: 0.7rem;
}
.m-overall-label { font-family: var(--font-display); font-weight: 700; color: var(--read-heading); font-size: 1rem; }
.m-gender { margin-top: 0.4rem; width: 100%; }
.m-spouse { border-left: 2px solid var(--read-rule); }
.m-closing { font-size: 0.875rem; color: var(--read-text-dim); line-height: 1.6; margin: 0.7rem 0 0.3rem; font-style: italic; }
.m-paradigm { font-size: 0.8125rem; color: var(--read-text-dim); line-height: 1.5; margin: 0.3rem 0 0; }
.m-summary { font-size: 0.9rem; color: var(--read-text); padding: 0.3rem 0 0.2rem; line-height: 1.6; }
.m-base-rate { font-size: 0.8125rem; color: var(--read-text-dim); margin: 0.25rem 0 0; line-height: 1.5; }
.m-da-ty-note {
  font-size: 0.8125rem;
  color: var(--read-heading);
  margin: 0.35rem 0 0;
  padding: 0.35rem 0.55rem;
  border-radius: 4px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  line-height: 1.5;
}

.m-layers { display: flex; flex-direction: column; gap: 0.5rem; margin: 0.65rem 0; }
.m-layer {
  background: var(--read-bg-soft);
  border-bottom: 1px solid var(--read-border);
  padding: 0.6rem 0.8rem;
  border-radius: 4px;
}
.m-layer h5 { margin: 0 0 0.25rem; color: var(--read-heading); font-size: 0.9rem; font-family: var(--font-display); }
.m-layer p { margin: 0; font-size: 0.875rem; color: var(--read-text); line-height: 1.55; }

.m-bless, .m-warn { padding: 0.55rem 0.8rem; border-radius: 4px; margin: 0.45rem 0; }
.m-bless { background: var(--read-note-bg); border-left: 2px solid var(--read-note-accent); }
.m-warn { background: var(--read-cite-bg); border-left: 2px solid var(--read-vermilion-text); }
.m-bless h5 { color: var(--read-note-accent); margin: 0 0 0.3rem; font-size: 0.875rem; }
.m-warn h5 { color: var(--read-vermilion-text); margin: 0 0 0.3rem; font-size: 0.875rem; }
.m-bless ul, .m-warn ul { margin: 0; padding-left: 1.2rem; font-size: 0.875rem; line-height: 1.6; }

@media (max-width: 640px) {
  .quick-tasks { margin: 1.25rem 0 1rem; padding-top: 1.1rem; }
  .qt-header h3 { font-size: 1.125rem; }
  .qt-card { padding: 0.95rem 0.9rem; }
  .qt-modal { padding: 0.75rem; align-items: flex-end; }
  .qt-modal-content {
    padding: 1.1rem;
    max-height: 92vh;
    border-bottom-left-radius: 0;
    border-bottom-right-radius: 0;
  }
  .m-form { grid-template-columns: minmax(0, 1fr); }
}
</style>
