<script setup>
import { computed, ref } from "vue";
import { getLifeTimeline } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { lucSinhThat } from "../lib/dongHo.js";
import { layHinhTuongCungHoangDao } from "../lib/cungHoangDaoHinhTuong.js";

const BODY_VI = {
  saturn: "Thổ Tinh",
  jupiter: "Mộc Tinh",
  uranus: "Thiên Vương",
  neptune: "Hải Vương",
  pluto: "Diêm Vương"
};

const BODY_GLYPH = {
  saturn: "♄",
  jupiter: "♃",
  uranus: "♅",
  neptune: "♆",
  pluto: "♇"
};

const BODY_COLOR = {
  saturn: "var(--astro-earth)",
  jupiter: "var(--read-green)",
  uranus: "var(--astro-air)",
  neptune: "var(--astro-water)",
  pluto: "var(--read-vermilion-text)"
};

const ASPECT_VI = {
  return: "hồi quy",
  square: "vuông góc",
  opposition: "đối nghịch"
};

const ASPECT_DESC = {
  return: "Hành tinh quay về chính vị trí lúc bạn sinh ra. Thường cảm nhận như một chu kỳ khép — mở.",
  square: "Hành tinh tạo góc 90° với vị trí sinh — căng thẳng cấu trúc, đòi hỏi điều chỉnh hướng đi.",
  opposition: "Hành tinh đối diện vị trí sinh — căng thẳng đối lập, thường lộ ra điểm cân bằng cần xử lý."
};

const inputBirth = ref("");
useActivePersonBirth(inputBirth, { onReady: loadTimeline }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại

function milestoneSignLabel(raw) {
  const card = layHinhTuongCungHoangDao(raw);
  return card ? `${card.ten} (${card.nguyen_to})` : (typeof raw === "string" ? raw : "");
}
const selectedMilestoneCard = computed(() =>
  selectedMilestone.value ? layHinhTuongCungHoangDao(selectedMilestone.value.transit_sign) : null
);
const inputSpan = ref(90);
const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const selectedMilestone = ref(null);
const filterImportance = ref("all");

const SVG_WIDTH = 700;
const SVG_HEIGHT = 248;
const PAD_LEFT = 36;
const PAD_RIGHT = 24;
const PAD_TOP = 56;
const PAD_BOTTOM = 48;

const innerW = SVG_WIDTH - PAD_LEFT - PAD_RIGHT;
const innerH = SVG_HEIGHT - PAD_TOP - PAD_BOTTOM;
const trackY = PAD_TOP + innerH / 2 + 12;

const ageScale = computed(() => {
  const span = data.value?.span_years || inputSpan.value || 90;
  return (age) => PAD_LEFT + (age / span) * innerW;
});

const yearTicks = computed(() => {
  const span = data.value?.span_years || inputSpan.value || 90;
  const ticks = [];
  for (let a = 0; a <= span; a += 10) {
    ticks.push({ age: a, x: ageScale.value(a) });
  }
  return ticks;
});

const filteredMilestones = computed(() => {
  if (!data.value) return [];
  if (filterImportance.value === "all") return data.value.milestones;
  return data.value.milestones.filter((m) => m.importance === filterImportance.value);
});

// Rải lệch tầng Y cho các biểu tượng sát nhau trên trục ngang (tránh chồng khít ♄/♅/♇/♆).
const GLYPH_MIN_DX = 15;
const GLYPH_LANE_STEP = 14;
const GLYPH_BASE_GAP = 16;

const milestoneMarkers = computed(() => {
  const base = filteredMilestones.value
    .map((m) => ({
      ...m,
      x: ageScale.value(m.age_years),
      y: trackY,
      color: BODY_COLOR[m.transit_body] || "var(--read-text-dim)",
      radius: m.importance === "major" ? 8 : m.importance === "medium" ? 5.5 : 3.5,
      glyphLane: 0,
    }))
    .sort((a, b) => a.x - b.x || b.radius - a.radius);
  const laneLastX = [];
  for (const item of base) {
    let lane = laneLastX.findIndex((lx) => item.x - lx >= GLYPH_MIN_DX);
    if (lane === -1) {
      if (laneLastX.length < 4) {
        lane = laneLastX.length;
        laneLastX.push(item.x);
      } else {
        // Khi cụm quá dày (>4 mốc trong 15px), chọn tầng có khoảng cách ngang thoáng nhất.
        lane = 0;
        for (let i = 1; i < laneLastX.length; i++) {
          if (laneLastX[i] < laneLastX[lane]) lane = i;
        }
        laneLastX[lane] = item.x;
      }
    } else {
      laneLastX[lane] = item.x;
    }
    item.glyphLane = lane;
    item.glyphY = trackY - item.radius - GLYPH_BASE_GAP - lane * GLYPH_LANE_STEP;
  }
  return base;
});

const todayMarker = computed(() => {
  if (!data.value) return null;
  const birthMs = new Date(data.value.birth_utc).getTime();
  const todayMs = Date.now();
  const ageNow = (todayMs - birthMs) / (365.25 * 86400 * 1000);
  if (ageNow < 0 || ageNow > data.value.span_years) return null;
  return { age: ageNow, x: ageScale.value(ageNow) };
});

const groupedByDecade = computed(() => {
  const map = new Map();
  for (const m of filteredMilestones.value) {
    const decade = Math.floor(m.age_years / 10) * 10;
    if (!map.has(decade)) map.set(decade, []);
    map.get(decade).push(m);
  }
  return Array.from(map.entries()).sort((a, b) => a[0] - b[0]);
});

async function loadTimeline() {
  if (!inputBirth.value) {
    errorMsg.value = "Cần nhập ngày giờ sinh";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  try {
    const local = await lucSinhThat(inputBirth.value);
    if (Number.isNaN(local.getTime())) {
      throw new Error("Định dạng thời điểm sinh không hợp lệ");
    }
    const isoUtc = local.toISOString();
    data.value = await getLifeTimeline({ birthAt: isoUtc, spanYears: Number(inputSpan.value) });
    selectedMilestone.value = null;
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

function selectMilestone(m) {
  selectedMilestone.value = m;
}

function fmtDate(iso) {
  const d = new Date(iso);
  return new Intl.DateTimeFormat("vi-VN", { year: "numeric", month: "2-digit", day: "2-digit" }).format(d);
}

function fmtAge(age) {
  const years = Math.floor(age);
  const months = Math.round((age - years) * 12);
  if (months === 12) return `${years + 1} tuổi`;
  if (months === 0) return `${years} tuổi`;
  return `${years} tuổi ${months} tháng`;
}
</script>

<template>
  <section class="panel timeline-panel">
    <div class="panel-title">
      <span>Bản đồ mốc lớn cuộc đời</span>
      <small>{{ data?.ephemeris_source || "JPL DE440s" }}</small>
    </div>

    <p class="timeline-note">
      Nhập ngày giờ sinh → xem các mốc thiên văn lớn (Thổ/Mộc/Thiên Vương/Hải Vương/Diêm Vương hồi quy, vuông, đối)
      trên cả đời. Đối chiếu mốc với ký ức để kiểm chứng.
    </p>

    <ActivePersonBar />
    <div class="timeline-form">
      <label>
        <span>Trải dài (năm)</span>
        <input v-model.number="inputSpan" type="number" min="20" max="100" step="10" />
      </label>
      <button class="apply-btn" @click="loadTimeline" :disabled="loading">
        {{ loading ? "Đang tính..." : "Vẽ dòng thời gian" }}
      </button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <div class="timeline-controls">
        <span class="ctrl-label">Hiển thị:</span>
        <button :class="['filter-btn', filterImportance === 'all' && 'active']" @click="filterImportance = 'all'">
          Tất cả ({{ data.milestones.length }})
        </button>
        <button :class="['filter-btn', filterImportance === 'major' && 'active']" @click="filterImportance = 'major'">
          ⭐ Lớn nhất
        </button>
        <button :class="['filter-btn', filterImportance === 'medium' && 'active']" @click="filterImportance = 'medium'">
          Trung bình
        </button>
      </div>

      <div class="legend">
        <span v-for="(label, body) in BODY_VI" :key="body" class="legend-item">
          <span class="dot" :style="{ background: BODY_COLOR[body] }"></span>
          <span>{{ BODY_GLYPH[body] }} {{ label }}</span>
        </span>
      </div>

      <div class="timeline-svg-wrap">
        <svg :viewBox="`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`" class="timeline-svg" role="img"
          aria-label="Timeline mốc cuộc đời">
          <line :x1="PAD_LEFT" :y1="trackY" :x2="SVG_WIDTH - PAD_RIGHT" :y2="trackY" class="axis-line" />

          <g v-for="t in yearTicks" :key="`tick-${t.age}`">
            <line :x1="t.x" :y1="trackY - 4" :x2="t.x" :y2="trackY + 4" class="tick" />
            <text :x="t.x" :y="trackY + 18" text-anchor="middle" class="tick-label">{{ t.age }}</text>
          </g>

          <g v-if="todayMarker">
            <line :x1="todayMarker.x" :y1="PAD_TOP" :x2="todayMarker.x" :y2="SVG_HEIGHT - PAD_BOTTOM"
              class="today-line" />
            <text :x="todayMarker.x" :y="PAD_TOP - 8" text-anchor="middle" class="today-label">
              hôm nay · {{ Math.floor(todayMarker.age) }}t
            </text>
          </g>

          <g v-for="(m, idx) in milestoneMarkers" :key="`m-${idx}`" class="marker"
            :class="{ selected: selectedMilestone === m }" @click="selectMilestone(m)">
            <line :x1="m.x" :y1="trackY - m.radius" :x2="m.x" :y2="m.glyphY + 5"
              :stroke="m.color" stroke-width="0.7" stroke-opacity="0.6" />

            <template v-if="m.aspect_type === 'return'">
              <circle :cx="m.x" :cy="trackY" :r="m.radius" :fill="m.color" stroke="var(--read-surface)" stroke-opacity="0.65" />
            </template>
            <template v-else-if="m.aspect_type === 'opposition'">
              <circle :cx="m.x" :cy="trackY" :r="m.radius" fill="none" :stroke="m.color" stroke-width="2" />
            </template>
            <template v-else>
              <rect :x="m.x - m.radius" :y="trackY - m.radius" :width="m.radius * 2" :height="m.radius * 2"
                :fill="m.color" stroke="var(--read-surface)" stroke-opacity="0.55" />
            </template>

            <text :x="m.x" :y="m.glyphY" text-anchor="middle" class="marker-glyph"
              :fill="m.color">{{ BODY_GLYPH[m.transit_body] }}</text>

            <title>{{ BODY_VI[m.transit_body] }} {{ ASPECT_VI[m.aspect_type] }} · {{ fmtAge(m.age_years) }} · {{ fmtDate(m.date_utc) }}</title>
          </g>
        </svg>
      </div>

      <div v-if="selectedMilestone" class="selected-detail">
        <div class="detail-head">
          <strong :style="{ color: BODY_COLOR[selectedMilestone.transit_body] }">
            {{ BODY_GLYPH[selectedMilestone.transit_body] }} {{ BODY_VI[selectedMilestone.transit_body] }}
            {{ ASPECT_VI[selectedMilestone.aspect_type] }}
          </strong>
          <span class="detail-date">{{ fmtDate(selectedMilestone.date_utc) }} · {{ fmtAge(selectedMilestone.age_years) }}</span>
        </div>
        <p class="detail-desc">{{ ASPECT_DESC[selectedMilestone.aspect_type] }}</p>
        <p class="detail-meta">
          {{ BODY_VI[selectedMilestone.transit_body] }} đang ở
          <b>{{ milestoneSignLabel(selectedMilestone.transit_sign) }} {{ selectedMilestone.transit_degree }}°</b>
          khi sự kiện xảy ra.
        </p>
        <div v-if="selectedMilestoneCard" class="lt-dual-card" data-test="life-timeline-dual-imagery">
          <p class="lt-dual-kicker">Cung quá cảnh · {{ selectedMilestoneCard.ten }} ({{ selectedMilestoneCard.nguyen_to }})</p>
          <div class="lt-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ selectedMilestoneCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ selectedMilestoneCard.doi_song_2027 }}</p>
          </div>
          <p class="lt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ selectedMilestoneCard.cam_lai }}</p>
        </div>
      </div>

      <div class="decade-list">
        <details v-for="[decade, items] in groupedByDecade" :key="decade" :open="decade < 50">
          <summary>
            Tuổi {{ decade }}–{{ decade + 9 }} <span class="count">({{ items.length }})</span>
          </summary>
          <ul>
            <li v-for="m in items" :key="`${m.transit_body}-${m.aspect_type}-${m.date_utc}`"
              :class="{ major: m.importance === 'major' }"
              @click="selectMilestone({ ...m, x: ageScale(m.age_years), y: trackY, color: BODY_COLOR[m.transit_body] })">
              <span class="li-glyph" :style="{ color: BODY_COLOR[m.transit_body] }">
                {{ BODY_GLYPH[m.transit_body] }}
              </span>
              <span class="li-age">{{ fmtAge(m.age_years) }}</span>
              <span class="li-date">{{ fmtDate(m.date_utc) }}</span>
              <span class="li-label">{{ m.label_vi }}</span>
            </li>
          </ul>
        </details>
      </div>
    </template>

    <p v-else class="empty-hint">
      Chưa có dòng thời gian. Nhập ngày giờ sinh và bấm "Vẽ dòng thời gian".
    </p>
  </section>
</template>

<style scoped>
.timeline-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.timeline-note {
  font-size: 0.82rem;
  color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong);
  padding-left: 10px;
  line-height: 1.5;
  margin: 0;
}

.timeline-form {
  display: grid;
  grid-template-columns: 2fr 1fr auto;
  gap: 8px;
  align-items: end;
  background: var(--read-overlay-subtle);
  padding: 10px;
  border-radius: 8px;
}

.timeline-form label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 0.78rem;
  color: var(--read-text-dim);
}

.timeline-form input {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  color: var(--read-heading);
  border-radius: 5px;
  padding: 6px 8px;
  font-size: 0.85rem;
}

.apply-btn {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  color: var(--read-han);
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}

.apply-btn:hover:not(:disabled) {
  background: color-mix(in srgb, var(--read-han) 24%, transparent);
}

.apply-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.timeline-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.ctrl-label {
  font-size: 0.78rem;
  color: var(--read-text-dim);
}

.filter-btn {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  color: var(--read-text-soft);
  padding: 4px 10px;
  border-radius: 5px;
  font-size: 0.78rem;
  cursor: pointer;
}

.filter-btn.active {
  background: var(--read-cite-bg);
  border-color: var(--read-border-strong);
  color: var(--read-han);
}

.legend {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  font-size: 0.75rem;
  color: var(--read-text-dim);
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.dot {
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.timeline-svg-wrap {
  background: var(--read-overlay-subtle);
  border-radius: 8px;
  padding: 6px;
  overflow-x: auto;
}

.timeline-svg {
  width: 100%;
  height: auto;
  min-width: 600px;
}

.axis-line {
  stroke: var(--read-text-faint);
  stroke-width: 1;
}

.tick {
  stroke: var(--read-text-faint);
  stroke-width: 1;
}

.tick-label {
  fill: var(--read-text-dim);
  font-size: 10px;
}

.today-line {
  stroke: var(--read-text-dim);
  stroke-width: 1;
  stroke-dasharray: 3 3;
}

.today-label {
  fill: var(--read-han);
  font-size: 10px;
  font-weight: 600;
}

.marker {
  cursor: pointer;
}

.marker:hover circle,
.marker:hover rect {
  filter: brightness(1.3);
}

.marker.selected circle,
.marker.selected rect {
  filter: drop-shadow(0 0 4px currentColor);
}

.marker-glyph {
  font-size: 11px;
  pointer-events: none;
}

.selected-detail {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
  font-size: 0.92rem;
}

.detail-date {
  font-size: 0.78rem;
  color: var(--read-text-dim);
}

.detail-desc {
  font-size: 0.82rem;
  color: var(--read-text-soft);
  margin: 0;
  line-height: 1.5;
}

.detail-meta {
  font-size: 0.78rem;
  color: var(--read-text-dim);
  margin: 0;
}

.decade-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.decade-list details {
  background: var(--read-overlay-subtle);
  border-radius: 5px;
  overflow: hidden;
}

.decade-list summary {
  padding: 6px 10px;
  font-size: 0.82rem;
  color: var(--read-text-soft);
  cursor: pointer;
  font-weight: 600;
}

.decade-list summary .count {
  font-weight: 400;
  color: var(--read-text-dim);
}

.decade-list ul {
  list-style: none;
  margin: 0;
  padding: 0 10px 8px 10px;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.decade-list li {
  display: grid;
  grid-template-columns: 24px 110px 100px 1fr;
  gap: 6px;
  align-items: center;
  padding: 4px 6px;
  font-size: 0.78rem;
  color: var(--read-text-soft);
  border-radius: 4px;
  cursor: pointer;
}

.decade-list li:hover {
  background: var(--read-overlay-subtle);
}

.decade-list li.major {
  background: var(--read-cite-bg);
}

.li-glyph {
  font-size: 1rem;
  text-align: center;
}

.li-age {
  color: var(--read-text-soft);
  font-weight: 600;
}

.li-date {
  color: var(--read-text-dim);
  font-family: ui-monospace, monospace;
  font-size: 0.72rem;
}

.li-label {
  color: var(--read-text-dim);
}

.empty-hint {
  font-size: 0.85rem;
  color: var(--read-text-dim);
  text-align: center;
  padding: 30px 0;
  margin: 0;
}

@media (max-width: 640px) {
  .timeline-form {
    grid-template-columns: 1fr;
  }
  .timeline-form input,
  .apply-btn {
    width: 100%;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
}
.lt-dual-card {
  margin-top: 8px; padding: 10px 12px; border-radius: 8px;
  border: 1px solid var(--read-border); border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.lt-dual-card .lt-dual-kicker {
  margin: 0 0 5px; font-size: 11px; font-weight: 700;
  letter-spacing: 0.03em; text-transform: uppercase; color: var(--read-heading);
}
.lt-dual-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr));
  gap: 4px 12px;
}
.lt-dual-card p { margin: 0; font-size: 12.5px; line-height: 1.45; color: var(--read-text-soft); }
.lt-dual-card .lt-dual-lai { margin-top: 5px; color: var(--read-text); }
</style>
