<script setup>
/**
 * Thẻ bồi đắp Hồ sơ Bạn Tri Kỷ Sống 9 Tầng.
 *
 * - Mỗi lúc chỉ gợi mở đúng 1 tầng còn khuyết kèm 1 dòng lợi lạc đời thường.
 * - Có nút "Lưu & mở ngay" và "Để sau"; giữ thanh tiến độ Độ thấu hiểu Tri Kỷ %.
 * - Hỗ trợ slot `#layer8` để nhúng thẳng thẻ năng lượng / Phòng Tự Soi tại máy.
 * - Chỉ dùng biến màu `--read-*` (đồng bộ giấy / sơn mài / đêm), 0 tím AI, vùng chạm >= 44px.
 */
import { computed, ref, watch } from "vue";
import {
  ACTIVE_DILEMMAS,
  CAREER_INDUSTRIES,
  CAREER_ROLES,
  LAYER8_SCHEMA,
  SOULMATE_RINGS,
  useSoulmateProfile,
} from "../composables/useSoulmateProfile.js";
import { CONCERN_CHIPS } from "../composables/useLifeStageGenderLens.js";
import { LIFE_CONCERN_CARDS } from "../composables/useSoulmateCadence.js";

const RELATION_OPTIONS = Object.freeze([
  Object.freeze({ id: "nguoi_thuong", label: "Người thương" }),
  Object.freeze({ id: "gia_dinh", label: "Gia đình" }),
  Object.freeze({ id: "cong_su", label: "Cộng sự" }),
  Object.freeze({ id: "ban_be", label: "Bạn bè" }),
]);

const SLEEP_QUICK = Object.freeze([
  Object.freeze({ id: "lt6", label: "Dưới 6 giờ", score: 20 }),
  Object.freeze({ id: "h6_7", label: "6–7 giờ", score: 56 }),
  Object.freeze({ id: "gte7", label: "Từ 7 giờ+", score: 88 }),
]);

const ENERGY_QUICK = Object.freeze([
  Object.freeze({ id: "low", label: "Đang mệt", score: 22 }),
  Object.freeze({ id: "mid", label: "Vừa sức", score: 58 }),
  Object.freeze({ id: "high", label: "Tỉnh táo", score: 90 }),
]);

const props = defineProps({
  activePerson: { type: Object, default: null },
  userId: { type: [String, Number], default: "" },
  personId: { type: [String, Number], default: "" },
  isLoggedIn: { type: Boolean, default: false },
  sessionToken: { type: String, default: "" },
  yearlyOpen: { type: Boolean, default: false },
});

const emit = defineEmits(["layer-saved", "numerology-updated", "postponed", "open-mirror"]);

const profile = useSoulmateProfile({
  activePerson: () => props.activePerson,
  userId: () => props.userId,
  personId: () => props.personId,
  isLoggedIn: () => props.isLoggedIn,
});

const {
  layers,
  completedRingIds,
  completedCount,
  completenessPct,
  nextMissingRing,
  effectiveBirthDate,
  saveLayer,
  postponeRing,
  unpostponeRing,
  fetchNumerologySnapshot,
} = profile;

const editingRingId = ref("");
const showSummaryList = ref(false);
const saving = ref(false);
const statusText = ref("");
const statusTone = ref("info");

// Trường nháp gọn cho từng tầng
const draftGender = ref("");
const draftBirthDate = ref("");
const draftBirthHour = ref("");
const draftFullBirthName = ref("");
const draftCurrentName = ref("");
const draftBirthPlace = ref("");
const draftLivingCity = ref("");
const draftRole = ref("");
const draftIndustry = ref("");
const draftDilemma = ref("");
const draftConcern = ref("");
const draftDeadlineHint = ref("");
const draftCalibration = ref("");
const draftCalibrationNote = ref("");
const draftCircleLabel = ref("");
const draftCircleRelation = ref("");
const draftSleepBand = ref("");
const draftEnergyLevel = ref("");
const draftJournalNote = ref("");
const draftLivingSpaceNote = ref("");

const activeRing = computed(() => {
  if (editingRingId.value) {
    return SOULMATE_RINGS.find((r) => r.id === editingRingId.value) || null;
  }
  return nextMissingRing.value;
});

const allDone = computed(() => completedCount.value === SOULMATE_RINGS.length);

function hydrateDraft(ringId) {
  const existing = layers.value[ringId] || {};
  if (ringId === "identity_birth") {
    draftGender.value = existing.gender || "";
    draftBirthDate.value = existing.birth_date || effectiveBirthDate.value || "";
    draftBirthHour.value = existing.birth_hour || "";
  } else if (ringId === "full_name") {
    draftFullBirthName.value = existing.full_birth_name || "";
    draftCurrentName.value = existing.current_name || "";
  } else if (ringId === "location") {
    draftBirthPlace.value = existing.birth_place || "";
    draftLivingCity.value = existing.living_city || "";
  } else if (ringId === "career") {
    draftRole.value = existing.role || "";
    draftIndustry.value = existing.industry || "";
  } else if (ringId === "dilemma") {
    draftDilemma.value = existing.active_dilemma || "";
    draftConcern.value = existing.concern || "";
    draftDeadlineHint.value = existing.deadline_hint || "";
  } else if (ringId === "calibration") {
    draftCalibration.value = existing.outcome || "";
    draftCalibrationNote.value = existing.note || "";
  } else if (ringId === "circle") {
    draftCircleLabel.value = existing.label || "";
    draftCircleRelation.value = existing.relation || "";
  } else if (ringId === "body_mirror") {
    draftSleepBand.value = existing.sleep_band || "";
    draftEnergyLevel.value = existing.energy_level || "";
  } else if (ringId === "journal") {
    draftJournalNote.value = existing.note || "";
    draftLivingSpaceNote.value = existing.living_space_note || "";
  }
}

watch(
  () => [props.userId, props.personId, props.activePerson?.id],
  () => {
    editingRingId.value = "";
    showSummaryList.value = false;
    statusText.value = "";
    if (activeRing.value?.id) hydrateDraft(activeRing.value.id);
  },
);

watch(
  () => activeRing.value?.id,
  (id) => {
    if (id) hydrateDraft(id);
  },
  { immediate: true },
);

function buildLayer8PayloadFromQuick() {
  const sleep = SLEEP_QUICK.find((s) => s.id === draftSleepBand.value);
  const energy = ENERGY_QUICK.find((e) => e.id === draftEnergyLevel.value);
  let batteryPct = null;
  if (sleep && energy) batteryPct = Math.round(sleep.score * 0.5 + energy.score * 0.5);
  else if (sleep) batteryPct = sleep.score;
  else if (energy) batteryPct = energy.score;

  let status = "chua_ghi";
  if (batteryPct !== null) {
    if (batteryPct < 50 && props.yearlyOpen) status = "hao_pin_lech_nhip";
    else if (batteryPct < 50) status = "can_hoi_suc";
    else if (batteryPct >= 72) status = "nap_day";
    else status = "can_nhac";
  }

  return {
    schema: LAYER8_SCHEMA,
    sleep_band: draftSleepBand.value,
    energy_level: draftEnergyLevel.value,
    mirror_present: Boolean(layers.value.body_mirror?.mirror_present),
    battery_status: status,
    battery_pct: batteryPct,
    updated_at: new Date().toISOString(),
  };
}

function buildPayload(ringId) {
  switch (ringId) {
    case "identity_birth":
      return {
        gender: draftGender.value,
        birth_date: draftBirthDate.value,
        birth_hour: draftBirthHour.value,
      };
    case "full_name":
      return {
        full_birth_name: draftFullBirthName.value,
        current_name: draftCurrentName.value,
      };
    case "location":
      return {
        birth_place: draftBirthPlace.value,
        living_city: draftLivingCity.value,
      };
    case "career":
      return {
        role: draftRole.value,
        industry: draftIndustry.value,
      };
    case "dilemma":
      return {
        active_dilemma: draftDilemma.value,
        concern: draftConcern.value,
        deadline_hint: draftDeadlineHint.value,
      };
    case "calibration":
      return {
        ...(layers.value.calibration || {}),
        outcome: draftCalibration.value,
        note: draftCalibrationNote.value,
      };
    case "circle":
      return {
        label: draftCircleLabel.value,
        relation: draftCircleRelation.value,
      };
    case "body_mirror":
      return buildLayer8PayloadFromQuick();
    case "journal": {
      const payload = {
        note: draftJournalNote.value,
        living_space_note: draftLivingSpaceNote.value,
      };
      if (typeof layers.value.journal?.season_opt_in === "boolean") {
        payload.season_opt_in = layers.value.journal.season_opt_in;
      }
      return payload;
    }
    default:
      return {};
  }
}

async function handleSave() {
  const ring = activeRing.value;
  if (!ring || saving.value) return;
  saving.value = true;
  statusText.value = "";
  const prevEditingRingId = editingRingId.value;
  if (ring.id === "full_name") {
    editingRingId.value = "full_name";
  }

  const payload = buildPayload(ring.id);
  const res = await saveLayer(ring.id, payload, {
    userId: props.userId,
    personId: props.personId !== "" ? props.personId : (props.activePerson?.id ?? ""),
    isLoggedIn: props.isLoggedIn,
    sessionToken: props.sessionToken,
  });

  if (!res.ok) {
    editingRingId.value = prevEditingRingId;
    statusTone.value = "warn";
    if (res.error === "empty_payload") {
      statusText.value = "Bạn hãy chọn hoặc nhập một thông tin nhỏ trước khi lưu.";
    } else if (res.error === "forbidden_media") {
      statusText.value = "Tầng này chỉ nhận nhịp ngủ và năng lượng, không nhận ảnh hay âm thanh.";
    } else {
      statusText.value = "Chưa lưu được lúc này. Bạn thử lại sau một nhịp nhé.";
    }
    saving.value = false;
    return;
  }

  emit("layer-saved", { layer: ring.id, data: res.data, persisted: res.persisted });

  if (ring.id === "full_name") {
    const numRes = await fetchNumerologySnapshot({
      fullBirthName: res.data.full_birth_name,
      currentName: res.data.current_name || "",
      birthDate: effectiveBirthDate.value,
      timeoutMs: 8000,
    });
    emit("numerology-updated", numRes);
    if (numRes.ok) {
      statusTone.value = "ok";
      statusText.value =
        res.persisted === "server"
          ? "Đã lưu họ tên và cập nhật tóm tắt Thần Số Học."
          : res.persisted === "memory"
            ? "Đã lưu tạm trong phiên này và cập nhật tóm tắt Thần Số Học."
            : "Đã lưu tạm trên thiết bị và cập nhật tóm tắt Thần Số Học.";
    } else {
      statusTone.value = numRes.rateLimited ? "warn" : "info";
      statusText.value = numRes.message;
    }
  } else {
    statusTone.value = "ok";
    statusText.value =
      res.persisted === "server"
        ? "Đã lưu vào hồ sơ của bạn."
        : res.persisted === "memory"
          ? "Đã lưu tạm trong phiên này để bạn đọc ngay."
          : "Đã lưu trên thiết bị này để dùng ngay.";
  }

  editingRingId.value = "";
  saving.value = false;
}

async function handleExternalLayer8(layer8Payload) {
  // Giữ slot #layer8 không tự unmount ngay sau lần chạm đầu tiên
  editingRingId.value = "body_mirror";
  const res = await saveLayer("body_mirror", layer8Payload, {
    userId: props.userId,
    personId: props.personId !== "" ? props.personId : (props.activePerson?.id ?? ""),
    isLoggedIn: props.isLoggedIn,
    sessionToken: props.sessionToken,
  });
  if (res.ok) {
    statusTone.value = "ok";
    statusText.value =
      res.persisted === "server"
        ? "Đã lưu nhịp năng lượng hôm nay."
        : res.persisted === "memory"
          ? "Đã lưu tạm nhịp năng lượng trong phiên này."
          : "Đã lưu nhịp năng lượng trên thiết bị này.";
    emit("layer-saved", { layer: "body_mirror", data: res.data, persisted: res.persisted });
  } else {
    statusTone.value = "warn";
    statusText.value = "Tầng này chỉ nhận tóm tắt phi định danh, không nhận ảnh hay âm thanh.";
  }
  return res;
}

function finishLayer8() {
  editingRingId.value = "";
}

function handlePostpone() {
  const ring = activeRing.value;
  if (!ring) return;
  if (editingRingId.value) {
    editingRingId.value = "";
    statusText.value = "";
    return;
  }
  postponeRing(ring.id);
  statusTone.value = "info";
  statusText.value = "Đã tạm để sau. Bạn vẫn đọc bình thường và bổ sung bất cứ lúc nào.";
  emit("postponed", ring.id);
}

function handleReviewToggle() {
  showSummaryList.value = !showSummaryList.value;
}

function openRingForEdit(ringId) {
  unpostponeRing(ringId);
  editingRingId.value = ringId;
  showSummaryList.value = false;
  statusText.value = "";
  hydrateDraft(ringId);
}
</script>

<template>
  <section
    class="tk-card"
    data-test="tri-ky-context-card"
    aria-label="Hồ sơ Bạn Tri Kỷ 9 tầng"
  >
    <header class="tk-head">
      <div class="tk-head-row">
        <span class="tk-eyebrow">Bạn Tri Kỷ</span>
        <span class="tk-score" data-test="tk-completeness">
          Độ thấu hiểu Tri Kỷ: <strong>{{ completenessPct }}%</strong>
          <span class="tk-count">({{ completedCount }}/9 tầng)</span>
        </span>
      </div>
      <div
        class="tk-progress-track"
        role="progressbar"
        :aria-valuenow="completenessPct"
        aria-valuemin="0"
        aria-valuemax="100"
        :aria-label="`Độ thấu hiểu Tri Kỷ ${completenessPct} phần trăm`"
        data-test="tk-progressbar"
      >
        <div class="tk-progress-fill" :style="{ width: `${completenessPct}%` }" />
      </div>
    </header>

    <div v-if="activeRing" class="tk-body" :data-ring="activeRing.id">
      <p class="tk-ring-kicker">
        Tầng {{ activeRing.order }}/9 · {{ activeRing.shortTitle }}
      </p>
      <h3 class="tk-prompt" data-test="tk-prompt">{{ activeRing.prompt }}</h3>
      <p class="tk-benefit" data-test="tk-benefit">
        <strong>Mở ra:</strong> {{ activeRing.benefit }}
      </p>

      <!-- Tầng 1: Giới tính & ngày giờ sinh -->
      <div v-if="activeRing.fieldType === 'identity_birth'" class="tk-fields">
        <div class="tk-chips" role="group" aria-label="Chọn giới tính">
          <button
            type="button"
            class="tk-chip"
            :class="{ 'is-active': draftGender === 'nam' }"
            :aria-pressed="draftGender === 'nam'"
            @click="draftGender = draftGender === 'nam' ? '' : 'nam'"
          >Nam</button>
          <button
            type="button"
            class="tk-chip"
            :class="{ 'is-active': draftGender === 'nữ' }"
            :aria-pressed="draftGender === 'nữ'"
            @click="draftGender = draftGender === 'nữ' ? '' : 'nữ'"
          >Nữ</button>
        </div>
        <div class="tk-grid-2">
          <label class="tk-field" for="tk-birth-date">
            <span class="tk-label">Ngày sinh</span>
            <input
              id="tk-birth-date"
              v-model="draftBirthDate"
              type="date"
              class="tk-input"
              data-test="tk-input-birth-date"
            />
          </label>
          <label class="tk-field" for="tk-birth-hour">
            <span class="tk-label">Giờ sinh (tùy chọn)</span>
            <input
              id="tk-birth-hour"
              v-model="draftBirthHour"
              type="time"
              class="tk-input"
            />
          </label>
        </div>
      </div>

      <!-- Tầng 2: Họ tên đầy đủ & Tên thường gọi -->
      <div v-else-if="activeRing.fieldType === 'full_name'" class="tk-fields tk-grid-2">
        <label class="tk-field" for="tk-full-name">
          <span class="tk-label">Họ tên khai sinh</span>
          <input
            id="tk-full-name"
            v-model="draftFullBirthName"
            type="text"
            class="tk-input"
            maxlength="120"
            placeholder="Ví dụ: Nguyễn Minh An"
            data-test="tk-input-full-name"
          />
        </label>
        <label class="tk-field" for="tk-current-name">
          <span class="tk-label">Tên thường gọi (tùy chọn)</span>
          <input
            id="tk-current-name"
            v-model="draftCurrentName"
            type="text"
            class="tk-input"
            maxlength="120"
            placeholder="Tên bạn đang dùng hằng ngày"
            data-test="tk-input-current-name"
          />
        </label>
      </div>

      <!-- Tầng 3: Nơi sinh & nơi đang sống -->
      <div v-else-if="activeRing.fieldType === 'location'" class="tk-fields tk-grid-2">
        <label class="tk-field" for="tk-birth-place">
          <span class="tk-label">Tỉnh / thành nơi sinh</span>
          <input
            id="tk-birth-place"
            v-model="draftBirthPlace"
            type="text"
            class="tk-input"
            maxlength="100"
            placeholder="Ví dụ: Hà Nội"
            data-test="tk-input-birth-place"
          />
        </label>
        <label class="tk-field" for="tk-living-city">
          <span class="tk-label">Nơi đang sinh sống</span>
          <input
            id="tk-living-city"
            v-model="draftLivingCity"
            type="text"
            class="tk-input"
            maxlength="100"
            placeholder="Ví dụ: TP. Hồ Chí Minh"
            data-test="tk-input-living-city"
          />
        </label>
      </div>

      <!-- Tầng 4: 6 vị thế × 6 nhóm ngành Ngũ hành -->
      <div v-else-if="activeRing.fieldType === 'career'" class="tk-fields">
        <div class="tk-group">
          <span class="tk-label">Vị thế công việc</span>
          <div class="tk-chips" role="group" aria-label="Chọn vị thế công việc">
            <button
              v-for="role in CAREER_ROLES"
              :key="role.id"
              type="button"
              class="tk-chip"
              :class="{ 'is-active': draftRole === role.id }"
              :aria-pressed="draftRole === role.id"
              :data-test="`tk-role-${role.id}`"
              @click="draftRole = draftRole === role.id ? '' : role.id"
            >{{ role.label }}</button>
          </div>
        </div>
        <div class="tk-group">
          <span class="tk-label">Nhóm ngành gần nhất</span>
          <div class="tk-chips" role="group" aria-label="Chọn nhóm ngành">
            <button
              v-for="ind in CAREER_INDUSTRIES"
              :key="ind.id"
              type="button"
              class="tk-chip tk-chip-stack"
              :class="{ 'is-active': draftIndustry === ind.id }"
              :aria-pressed="draftIndustry === ind.id"
              :data-test="`tk-industry-${ind.id}`"
              @click="draftIndustry = draftIndustry === ind.id ? '' : ind.id"
            >
              <span>{{ ind.label }}</span>
              <span class="tk-chip-sub">{{ ind.elementHint }}</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Tầng 5: 6 nỗi trăn trở & Mối bận tâm số 1 (Khay một chạm / cầu nối) -->
      <div v-else-if="activeRing.fieldType === 'dilemma'" class="tk-fields">
        <div class="tk-group">
          <span class="tk-label">Điều đang trăn trở</span>
          <div class="tk-chips" role="group" aria-label="Chọn điều đang trăn trở">
            <button
              v-for="item in ACTIVE_DILEMMAS"
              :key="item.id"
              type="button"
              class="tk-chip"
              :class="{ 'is-active': draftDilemma === item.id }"
              :aria-pressed="draftDilemma === item.id"
              :data-test="`tk-dilemma-${item.id}`"
              @click="draftDilemma = draftDilemma === item.id ? '' : item.id"
            >{{ item.label }}</button>
          </div>
        </div>
        <div class="tk-group">
          <span class="tk-label">Mối bận tâm số 1 (tùy chọn)</span>
          <div class="tk-chips" role="group" aria-label="Chọn mối bận tâm số 1">
            <button
              v-for="chip in CONCERN_CHIPS"
              :key="chip.id"
              type="button"
              class="tk-chip"
              :class="{ 'is-active': draftConcern === chip.id }"
              :aria-pressed="draftConcern === chip.id"
              :data-test="`tk-concern-${chip.id}`"
              @click="draftConcern = draftConcern === chip.id ? '' : chip.id"
            >{{ chip.label }}</button>
            <button
              v-for="card in LIFE_CONCERN_CARDS.filter((c) => c.id === draftConcern)"
              :key="card.id"
              type="button"
              class="tk-chip is-active"
              aria-pressed="true"
              :data-test="`tk-concern-${card.id}`"
              @click="draftConcern = ''"
            >{{ card.label }}</button>
          </div>
        </div>
        <label class="tk-field" for="tk-deadline-hint">
          <span class="tk-label">Mốc thời gian dự kiến (tùy chọn)</span>
          <input
            id="tk-deadline-hint"
            v-model="draftDeadlineHint"
            type="text"
            class="tk-input"
            maxlength="60"
            placeholder="Ví dụ: cuối tháng này"
          />
        </label>
      </div>

      <!-- Tầng 6: Hiệu chuẩn ứng nghiệm -->
      <div v-else-if="activeRing.fieldType === 'calibration'" class="tk-fields">
        <div class="tk-chips" role="group" aria-label="Đánh giá mức độ gần với trải nghiệm">
          <button
            type="button"
            class="tk-chip"
            :class="{ 'is-active': draftCalibration === 'dung' }"
            :aria-pressed="draftCalibration === 'dung'"
            data-test="tk-cal-dung"
            @click="draftCalibration = draftCalibration === 'dung' ? '' : 'dung'"
          >Chuẩn với mình</button>
          <button
            type="button"
            class="tk-chip"
            :class="{ 'is-active': draftCalibration === 'chua_khop' }"
            :aria-pressed="draftCalibration === 'chua_khop'"
            data-test="tk-cal-chua-khop"
            @click="draftCalibration = draftCalibration === 'chua_khop' ? '' : 'chua_khop'"
          >Hơi khác thực tế</button>
        </div>
        <label class="tk-field" for="tk-cal-note">
          <span class="tk-label">Điểm bạn muốn ghi chú thêm (tùy chọn)</span>
          <input
            id="tk-cal-note"
            v-model="draftCalibrationNote"
            type="text"
            class="tk-input"
            maxlength="240"
            placeholder="Một chi tiết nhỏ bạn thấy đúng hoặc chưa sát"
          />
        </label>
      </div>

      <!-- Tầng 7: Người thương & cộng sự -->
      <div v-else-if="activeRing.fieldType === 'circle'" class="tk-fields">
        <div class="tk-chips" role="group" aria-label="Chọn mối quan hệ">
          <button
            v-for="rel in RELATION_OPTIONS"
            :key="rel.id"
            type="button"
            class="tk-chip"
            :class="{ 'is-active': draftCircleRelation === rel.id }"
            :aria-pressed="draftCircleRelation === rel.id"
            @click="draftCircleRelation = draftCircleRelation === rel.id ? '' : rel.id"
          >{{ rel.label }}</button>
        </div>
        <label class="tk-field" for="tk-circle-label">
          <span class="tk-label">Tên gọi ngắn (tùy chọn)</span>
          <input
            id="tk-circle-label"
            v-model="draftCircleLabel"
            type="text"
            class="tk-input"
            maxlength="80"
            placeholder="Ví dụ: Anh cộng sự phòng kế hoạch"
          />
        </label>
      </div>

      <!-- Tầng 8: Slot nhúng Tang8BatteryAlertCard + fallback 1 chạm không ảnh -->
      <div v-else-if="activeRing.fieldType === 'body_mirror'" class="tk-fields">
        <slot
          name="layer8"
          :save-layer="handleExternalLayer8"
          :finish-layer="finishLayer8"
          :layer-data="layers.body_mirror || null"
          :yearly-open="yearlyOpen"
          :open-mirror="() => emit('open-mirror')"
        >
          <div class="tk-group">
            <span class="tk-label">Giấc ngủ đêm qua</span>
            <div class="tk-chips" role="group" aria-label="Chọn thời lượng ngủ đêm qua">
              <button
                v-for="s in SLEEP_QUICK"
                :key="s.id"
                type="button"
                class="tk-chip"
                :class="{ 'is-active': draftSleepBand === s.id }"
                :aria-pressed="draftSleepBand === s.id"
                @click="draftSleepBand = draftSleepBand === s.id ? '' : s.id"
              >{{ s.label }}</button>
            </div>
          </div>
          <div class="tk-group">
            <span class="tk-label">Năng lượng lúc này</span>
            <div class="tk-chips" role="group" aria-label="Chọn mức năng lượng hiện tại">
              <button
                v-for="e in ENERGY_QUICK"
                :key="e.id"
                type="button"
                class="tk-chip"
                :class="{ 'is-active': draftEnergyLevel === e.id }"
                :aria-pressed="draftEnergyLevel === e.id"
                @click="draftEnergyLevel = draftEnergyLevel === e.id ? '' : e.id"
              >{{ e.label }}</button>
            </div>
          </div>
          <p class="tk-privacy-note">
            Không gửi ảnh hay âm thanh lên máy chủ — chỉ lưu tóm tắt nhịp ngủ và năng lượng.
          </p>
        </slot>
      </div>

      <!-- Tầng 9: Nhật ký tỉnh thức & không gian sống -->
      <div v-else-if="activeRing.fieldType === 'journal'" class="tk-fields">
        <label class="tk-field" for="tk-journal-note">
          <span class="tk-label">Dòng ghi chú cho lần sau</span>
          <textarea
            id="tk-journal-note"
            v-model="draftJournalNote"
            class="tk-input tk-textarea"
            rows="2"
            maxlength="500"
            placeholder="Điều bạn đang quan sát hoặc muốn nhắc mình giữ vững"
          />
        </label>
        <label class="tk-field" for="tk-living-space">
          <span class="tk-label">Góc làm việc / nhà ở (tùy chọn)</span>
          <input
            id="tk-living-space"
            v-model="draftLivingSpaceNote"
            type="text"
            class="tk-input"
            maxlength="200"
            placeholder="Ví dụ: Bàn hướng cửa sổ sáng, hay ngồi lâu buổi tối"
          />
        </label>
      </div>

      <div class="tk-actions">
        <button
          v-if="!(activeRing.fieldType === 'body_mirror' && $slots.layer8)"
          type="button"
          class="tk-btn tk-btn-primary"
          :disabled="saving"
          data-test="tk-save-btn"
          @click="handleSave"
        >
          {{ saving ? "Đang lưu…" : "Lưu & mở ngay" }}
        </button>
        <button
          v-else
          type="button"
          class="tk-btn tk-btn-primary"
          :disabled="saving"
          data-test="tk-finish-layer8-btn"
          @click="finishLayer8"
        >
          Xong Tầng 8
        </button>
        <button
          type="button"
          class="tk-btn tk-btn-ghost"
          :disabled="saving"
          data-test="tk-postpone-btn"
          @click="handlePostpone"
        >
          {{ editingRingId ? "Đóng" : "Để sau" }}
        </button>
      </div>
    </div>

    <div v-else class="tk-idle" data-test="tk-idle-state">
      <p class="tk-idle-copy">
        {{
          allDone
            ? "Bạn đã hoàn tất cả 9 tầng hiểu biết để mạch đọc luôn liền mạch."
            : "Mình tạm giữ lại các phần còn trống để bạn đọc thoải mái trước."
        }}
      </p>
      <button
        type="button"
        class="tk-btn tk-btn-ghost"
        data-test="tk-review-btn"
        @click="handleReviewToggle"
      >
        {{ showSummaryList ? "Thu gọn danh sách" : "Xem lại / Bổ sung" }}
      </button>
    </div>

    <div v-if="showSummaryList" class="tk-summary-panel" data-test="tk-summary-panel">
      <div class="tk-summary-head">
        <span class="tk-label">9 tầng hồ sơ</span>
        <button
          type="button"
          class="tk-btn tk-btn-ghost"
          data-test="tk-collapse-summary-btn"
          @click="showSummaryList = false"
        >
          Thu gọn danh sách
        </button>
      </div>
      <ul class="tk-summary-list" data-test="tk-summary-list">
        <li v-for="ring in SOULMATE_RINGS" :key="ring.id" class="tk-summary-item">
          <button
            type="button"
            class="tk-summary-btn"
            :data-test="`tk-summary-item-${ring.id}`"
            @click="openRingForEdit(ring.id)"
          >
            <span>{{ ring.order }}. {{ ring.shortTitle }}</span>
            <span class="tk-summary-tag" :class="{ 'is-done': completedRingIds.includes(ring.id) }">
              {{ completedRingIds.includes(ring.id) ? "Đã lưu" : "Bổ sung" }}
            </span>
          </button>
        </li>
      </ul>
    </div>

    <p
      v-if="statusText"
      class="tk-status"
      :class="`is-${statusTone}`"
      role="status"
      aria-live="polite"
      data-test="tk-status"
    >
      {{ statusText }}
    </p>
  </section>
</template>

<style scoped>
.tk-card {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px;
  border-radius: 14px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  font-family: var(--font-sans);
  overflow-wrap: break-word;
}

.tk-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tk-head-row {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px 12px;
}

.tk-eyebrow {
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}

.tk-score {
  font-size: calc(13px * var(--reading-scale, 1));
  color: var(--read-text-soft);
  font-variant-numeric: tabular-nums;
}

.tk-count {
  color: var(--read-text-dim);
  margin-left: 4px;
}

.tk-progress-track {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  overflow: hidden;
}

.tk-progress-fill {
  height: 100%;
  border-radius: 999px;
  background: var(--read-accent);
  transition: width 180ms var(--ease-out-quart);
}

.tk-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}

.tk-ring-kicker {
  margin: 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-dim);
}

.tk-prompt {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(18px * var(--reading-scale, 1));
  line-height: 1.32;
  color: var(--read-heading);
}

.tk-benefit {
  margin: 0;
  padding: 8px 12px;
  border-radius: 10px;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  color: var(--read-text-soft);
  font-size: calc(13.5px * var(--reading-scale, 1));
  line-height: 1.45;
}

.tk-benefit strong {
  color: var(--read-note-accent);
}

.tk-fields {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}

.tk-grid-2 {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.tk-group,
.tk-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.tk-label {
  font-size: calc(13px * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-soft);
}

.tk-input {
  box-sizing: border-box;
  width: 100%;
  min-width: 0;
  min-height: 44px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.35;
}

.tk-textarea {
  resize: vertical;
  min-height: 76px;
}

.tk-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
}

.tk-chip {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  max-width: 100%;
  padding: 10px 14px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(13.5px * var(--reading-scale, 1));
  font-weight: 500;
  line-height: 1.25;
  text-align: left;
  cursor: pointer;
  transition: background-color 160ms var(--ease-out-quart),
    border-color 160ms var(--ease-out-quart),
    color 160ms var(--ease-out-quart);
}

.tk-chip-stack {
  display: inline-flex;
  flex-direction: column;
  gap: 2px;
}

.tk-chip-sub {
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 400;
  color: var(--read-text-dim);
}

.tk-chip.is-active {
  background: var(--read-btn-bg);
  border-color: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 600;
}

.tk-chip.is-active .tk-chip-sub {
  color: var(--read-btn-fg);
}

.tk-chip:hover {
  background: var(--read-overlay-hover);
  border-color: var(--read-accent);
}

.tk-chip.is-active:hover {
  background: var(--read-btn-bg);
}

.tk-privacy-note {
  margin: 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-text-dim);
  line-height: 1.4;
}

.tk-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding-top: 2px;
}

.tk-btn {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  padding: 10px 18px;
  border-radius: 999px;
  font-family: var(--font-sans);
  font-size: calc(14px * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.2;
  cursor: pointer;
  transition: background-color 160ms var(--ease-out-quart),
    border-color 160ms var(--ease-out-quart),
    color 160ms var(--ease-out-quart);
}

.tk-btn-primary {
  border: 1px solid var(--read-btn-bg);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
}

.tk-btn-ghost {
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
}

.tk-btn-ghost:hover:not(:disabled) {
  background: var(--read-overlay-hover);
  border-color: var(--read-accent);
}

.tk-btn:disabled {
  opacity: 0.65;
  cursor: wait;
}

.tk-chip:focus-visible,
.tk-btn:focus-visible,
.tk-input:focus-visible,
.tk-summary-btn:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}

.tk-idle {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.tk-idle-copy {
  margin: 0;
  color: var(--read-text-soft);
  font-size: calc(14px * var(--reading-scale, 1));
  line-height: 1.45;
}

.tk-summary-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--read-border);
}

.tk-summary-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.tk-summary-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 8px;
}

.tk-summary-btn {
  box-sizing: border-box;
  width: 100%;
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: calc(13px * var(--reading-scale, 1));
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  cursor: pointer;
}

.tk-summary-btn:hover {
  border-color: var(--read-accent);
  background: var(--read-overlay-hover);
}

.tk-summary-tag {
  font-size: calc(12px * var(--reading-scale, 1));
  color: var(--read-han);
  white-space: nowrap;
}

.tk-summary-tag.is-done {
  color: var(--read-note-accent);
}

.tk-status {
  margin: 0;
  padding: 8px 12px;
  border-radius: 10px;
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.45;
  background: var(--read-overlay-subtle);
  color: var(--read-text-soft);
}

.tk-status.is-ok {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.tk-status.is-info {
  background: var(--read-cite-bg);
  color: var(--read-han);
}

.tk-status.is-warn {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}

@media (max-width: 520px) {
  .tk-card {
    padding: 14px 12px;
  }

  .tk-grid-2 {
    grid-template-columns: 1fr;
  }

  .tk-actions .tk-btn {
    flex: 1 1 120px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .tk-progress-fill,
  .tk-chip,
  .tk-btn {
    transition: none;
  }
}
</style>
