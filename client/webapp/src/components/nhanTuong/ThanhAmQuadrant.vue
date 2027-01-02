<script setup>
import { computed, ref, watch } from "vue";

// Bản đồ 2 chiều Thanh (lực phát) × Âm (độ lắng cuối câu) theo Băng Giám — Chương 6 (Thanh Âm).
// Ngưỡng tham chiếu 50 (Thanh, giữa thang) và 60 (Âm, khớp thu_gon_deu trong nhanTuongVoiceMeter.js;
// vùng cần dưỡng hơi trong VoiceMeter bắt đầu từ amScore < 45 hoặc thanhScore < 40).
// Thuần giao diện trong bộ nhớ: không ghi âm, không lưu trữ và không suy đoán vận hạn hay bệnh lý.
const props = defineProps({
  thanhScore: {
    type: Number,
    default: null,
  },
  amScore: {
    type: Number,
    default: null,
  },
  hasLiveMeasure: {
    type: Boolean,
    default: false,
  },
});

const SPLIT_THANH = 50;
const SPLIT_AM = 60;

const PRESETS = [
  { id: "sang-gon", label: "Sáng gọn & lắng", thanh: 76, am: 78 },
  { id: "nhe-lang", label: "Nhẹ tiếng & êm", thanh: 34, am: 76 },
  { id: "hoi-mong", label: "Hơi mỏng · nghỉ", thanh: 30, am: 36 },
  { id: "luc-voi", label: "Rõ tiếng · vội", thanh: 76, am: 36 },
];

const QUADRANTS = {
  "sang-gon": {
    id: "sang-gon",
    title: "Sáng gọn & Có dư âm",
    shortLabel: "Thanh rõ · Âm lắng",
    classic: "Khởi như cưỡi gió, dừng như gảy đàn sắt (Băng Giám, ch. 6).",
    note: "Lực mở tiếng đều và cuối câu thu gọn tự nhiên — nhịp hơi này giúp người nghe thấy rõ ràng, tin cậy mà không cần nói lớn.",
    tip: "Giữ đúng nhịp ngắt nhẹ giữa các ý khi trình bày việc quan trọng.",
    tone: "jade",
  },
  "nhe-lang": {
    id: "nhe-lang",
    title: "Nhẹ tiếng & Lắng sâu",
    shortLabel: "Thanh nhẹ · Âm lắng",
    classic: "Tiếng nhỏ dịu nhưng cuối câu vẫn êm và gọn.",
    note: "Thường gặp khi trò chuyện trong phòng yên tĩnh, lúc nghỉ ngơi hoặc do thói quen nhỏ tiếng — tuyệt đối không gắn thành 'thiếu bản lĩnh'.",
    tip: "Nếu cần thuyết trình, mở thẳng vai và đặt rõ âm đầu mỗi cụm.",
    tone: "han",
  },
  "hoi-mong": {
    id: "hoi-mong",
    title: "Hơi mỏng · Cần dưỡng nhịp",
    shortLabel: "Thanh nhẹ · Âm vội",
    classic: "Tạm hoãn nhận xét thanh âm khi mệt, thiếu ngủ hoặc khàn giọng.",
    note: "Cả lực phát lẫn độ lắng đang dao động nhẹ — phần lớn do tạp âm nền, nói sát micro, thiếu ngủ hoặc cổ họng khô.",
    tip: "Uống nước ấm, thả lỏng hàm và thở nhịp 4–4–6 trước khi thử lại.",
    tone: "vermilion",
  },
  "luc-voi": {
    id: "luc-voi",
    title: "Lực rõ · Cuối câu vội",
    shortLabel: "Thanh rõ · Âm vội",
    classic: "Tiếng ra khỏe nhưng kết câu chưa kịp lắng lại.",
    note: "Hay xuất hiện khi vội vàng, phấn khích hoặc chạy theo áp lực thời gian khiến âm cuối rơi nhanh.",
    tip: "Ngừng nửa nhịp ở dấu chấm, buông nhẹ hơi thở ra trước khi qua câu mới.",
    tone: "han",
  },
};

function clampScore(v, fallback) {
  if (!Number.isFinite(v)) return fallback;
  return Math.max(0, Math.min(100, Math.round(v)));
}

const localThanh = ref(props.hasLiveMeasure && Number.isFinite(props.thanhScore) ? clampScore(props.thanhScore, 72) : 72);
const localAm = ref(props.hasLiveMeasure && Number.isFinite(props.amScore) ? clampScore(props.amScore, 74) : 74);

watch(
  () => [props.hasLiveMeasure, props.thanhScore, props.amScore],
  ([live, t, a]) => {
    if (live && Number.isFinite(t) && Number.isFinite(a)) {
      localThanh.value = clampScore(t, 72);
      localAm.value = clampScore(a, 74);
    }
  },
);

const activeId = computed(() => {
  if (localThanh.value >= SPLIT_THANH && localAm.value >= SPLIT_AM) return "sang-gon";
  if (localThanh.value < SPLIT_THANH && localAm.value >= SPLIT_AM) return "nhe-lang";
  if (localThanh.value < SPLIT_THANH && localAm.value < SPLIT_AM) return "hoi-mong";
  return "luc-voi";
});

const activeQuadrant = computed(() => QUADRANTS[activeId.value]);

// Minh họa đường sóng liên tục (hòa thanh) hay ngắt nhịp (gắt/mỏng hơi) theo Helmholtz (1895, Phần II)
// và Nhạc Ký — thuần mô phỏng minh họa trên trình duyệt, không thu âm hay lưu dữ liệu.
const wavePath = computed(() => {
  const amp = 4 + (localThanh.value / 100) * 12;
  const smoothness = localAm.value / 100; // 1 = êm liên tục, 0 = gắt xung nhịp
  const ripple = (1 - smoothness) * 0.45;
  const steps = 64;
  const pts = [];
  for (let i = 0; i <= steps; i += 1) {
    const t = i / steps;
    const x = +(8 + t * 304).toFixed(1);
    // Đuôi âm thu gọn dần mượt mà khi điểm Âm cao; vấp nhịp rõ hơn khi điểm Âm thấp.
    const env = Math.sin(Math.PI * t) * (0.55 + 0.45 * smoothness * (1 - 0.35 * t));
    const core = Math.sin(t * Math.PI * 10);
    const beat = Math.sin(t * Math.PI * 26) * ripple;
    const y = +(23 - (core + beat) * amp * env).toFixed(1);
    pts.push(`${i === 0 ? "M" : "L"}${x},${y}`);
  }
  return pts.join(" ");
});

const waveCaption = computed(() => {
  if (localAm.value >= SPLIT_AM) {
    return "Dòng dao động liền mạch, đuôi câu thu êm — tương đồng mô tả hòa thanh (Helmholtz, 1895) và âm hòa (Nhạc Ký).";
  }
  return "Nhịp dao động gắt và hụt nhanh hơn — nhắc nhả chậm nửa nhịp, uống nước ấm và thả lỏng hàm trước câu mới.";
});

// Hệ tọa độ SVG: khung vẽ plot x=[46..306] (rộng 260), y=[18..178] (cao 160).
const PLOT_X = 46;
const PLOT_Y = 18;
const PLOT_W = 260;
const PLOT_H = 160;

const splitX = PLOT_X + (SPLIT_THANH / 100) * PLOT_W;
const splitY = PLOT_Y + ((100 - SPLIT_AM) / 100) * PLOT_H;

const dotX = computed(() => PLOT_X + (localThanh.value / 100) * PLOT_W);
const dotY = computed(() => PLOT_Y + ((100 - localAm.value) / 100) * PLOT_H);

function applyPreset(preset) {
  localThanh.value = preset.thanh;
  localAm.value = preset.am;
}
</script>

<template>
  <section class="taq-card" role="region" aria-label="Bản đồ 2 chiều Thanh và Âm theo Băng Giám chương 6">
    <div class="taq-head">
      <h4 class="taq-title">Bản đồ Thanh × Âm (Băng Giám, ch. 6)</h4>
      <span class="taq-badge" :class="`is-${activeQuadrant.tone}`">
        {{ hasLiveMeasure && localThanh === Math.round(thanhScore ?? -1) && localAm === Math.round(amScore ?? -1) ? "Số đo vừa xong · " : "" }}Thanh {{ localThanh }} · Âm {{ localAm }}
      </span>
    </div>

    <div class="taq-presets" role="group" aria-label="Chọn nhanh 4 vùng nhịp giọng">
      <button
        v-for="p in PRESETS"
        :key="p.id"
        type="button"
        class="taq-chip"
        :class="{ 'is-active': activeId === p.id }"
        :aria-pressed="activeId === p.id"
        @click="applyPreset(p)"
      >
        {{ p.label }}
      </button>
    </div>

    <div class="taq-svg-wrap">
      <svg
        viewBox="0 0 326 210"
        class="taq-svg"
        role="img"
        :aria-label="`Vị trí Thanh ${localThanh}, Âm ${localAm}: ${activeQuadrant.title}`"
      >
        <title>Bản đồ 2 chiều Thanh (lực phát) và Âm (độ lắng cuối câu)</title>
        <!-- 4 vùng màu nhạt tôn trọng bảng màu cổ điển -->
        <rect :x="PLOT_X" :y="PLOT_Y" :width="splitX - PLOT_X" :height="splitY - PLOT_Y" class="taq-zone-soft" />
        <rect :x="splitX" :y="PLOT_Y" :width="PLOT_X + PLOT_W - splitX" :height="splitY - PLOT_Y" class="taq-zone-jade" />
        <rect :x="PLOT_X" :y="splitY" :width="splitX - PLOT_X" :height="PLOT_Y + PLOT_H - splitY" class="taq-zone-warn" />
        <rect :x="splitX" :y="splitY" :width="PLOT_X + PLOT_W - splitX" :height="PLOT_Y + PLOT_H - splitY" class="taq-zone-soft" />

        <!-- Khung & đường chia ngưỡng tham chiếu -->
        <rect :x="PLOT_X" :y="PLOT_Y" :width="PLOT_W" :height="PLOT_H" rx="6" class="taq-frame" />
        <line :x1="splitX" :y1="PLOT_Y" :x2="splitX" :y2="PLOT_Y + PLOT_H" class="taq-split" />
        <line :x1="PLOT_X" :y1="splitY" :x2="PLOT_X + PLOT_W" :y2="splitY" class="taq-split" />

        <!-- Nhãn 4 góc -->
        <text :x="PLOT_X + 8" :y="PLOT_Y + 18" class="taq-qlabel" :class="{ 'is-on': activeId === 'nhe-lang' }">Nhẹ &amp; lắng</text>
        <text :x="PLOT_X + PLOT_W - 8" :y="PLOT_Y + 18" text-anchor="end" class="taq-qlabel" :class="{ 'is-on': activeId === 'sang-gon' }">Sáng gọn &amp; lắng</text>
        <text :x="PLOT_X + 8" :y="PLOT_Y + PLOT_H - 10" class="taq-qlabel" :class="{ 'is-on': activeId === 'hoi-mong' }">Hơi mỏng</text>
        <text :x="PLOT_X + PLOT_W - 8" :y="PLOT_Y + PLOT_H - 10" text-anchor="end" class="taq-qlabel" :class="{ 'is-on': activeId === 'luc-voi' }">Rõ · vội</text>

        <!-- Nhãn trục & mốc ngưỡng -->
        <text :x="PLOT_X - 8" :y="PLOT_Y + 8" text-anchor="end" class="taq-axis">100</text>
        <text :x="PLOT_X - 8" :y="splitY + 4" text-anchor="end" class="taq-axis">60</text>
        <text :x="PLOT_X - 8" :y="PLOT_Y + PLOT_H" text-anchor="end" class="taq-axis">0</text>
        <text
          :x="16"
          :y="PLOT_Y + PLOT_H / 2"
          text-anchor="middle"
          class="taq-axis-title"
          :transform="`rotate(-90 16 ${PLOT_Y + PLOT_H / 2})`"
        >
          Âm (độ lắng)
        </text>
        <text :x="PLOT_X" :y="PLOT_Y + PLOT_H + 15" class="taq-axis">0</text>
        <text :x="splitX" :y="PLOT_Y + PLOT_H + 15" text-anchor="middle" class="taq-axis">50</text>
        <text :x="PLOT_X + PLOT_W" :y="PLOT_Y + PLOT_H + 15" text-anchor="end" class="taq-axis">100</text>
        <text :x="PLOT_X + PLOT_W / 2" :y="PLOT_Y + PLOT_H + 30" text-anchor="middle" class="taq-axis-title">
          Thanh (lực mở tiếng) →
        </text>

        <!-- Chấm vị trí hiện tại -->
        <circle :cx="dotX" :cy="dotY" r="11" class="taq-halo" />
        <circle :cx="dotX" :cy="dotY" r="5.5" class="taq-dot" />
      </svg>
    </div>

    <div class="taq-sliders">
      <label class="taq-slider">
        <span>Thanh (lực phát): <strong>{{ localThanh }}</strong></span>
        <input
          v-model.number="localThanh"
          type="range"
          min="0"
          max="100"
          step="1"
          aria-label="Điều chỉnh điểm Thanh từ 0 đến 100"
        />
      </label>
      <label class="taq-slider">
        <span>Âm (độ lắng): <strong>{{ localAm }}</strong></span>
        <input
          v-model.number="localAm"
          type="range"
          min="0"
          max="100"
          step="1"
          aria-label="Điều chỉnh điểm Âm từ 0 đến 100"
        />
      </label>
    </div>

    <div class="taq-wave-box" role="img" :aria-label="`Đường sóng minh họa cho Thanh ${localThanh} và Âm ${localAm}`">
      <div class="taq-wave-head">
        <span>Minh họa độ liền mạch · Helmholtz (1895) × Nhạc Ký</span>
        <span class="taq-wave-tag" :class="localAm >= SPLIT_AM ? 'is-smooth' : 'is-pulse'">
          {{ localAm >= SPLIT_AM ? "Dòng êm" : "Nhịp gắt" }}
        </span>
      </div>
      <svg class="taq-wave-svg" viewBox="0 0 320 46" width="100%" height="46" aria-hidden="true">
        <line x1="8" y1="23" x2="312" y2="23" class="taq-wave-axis" />
        <path :d="wavePath" class="taq-wave-path" :class="localAm >= SPLIT_AM ? 'is-smooth' : 'is-pulse'" />
      </svg>
      <p class="taq-wave-cap">{{ waveCaption }}</p>
    </div>

    <div class="taq-reading" aria-live="polite">
      <p class="taq-reading-head">
        <strong>{{ activeQuadrant.title }}</strong>
        <span class="taq-sub">{{ activeQuadrant.shortLabel }}</span>
      </p>
      <p class="taq-note">{{ activeQuadrant.note }}</p>
      <p class="taq-tip"><strong>Gợi ý thực hành:</strong> {{ activeQuadrant.tip }}</p>
      <p class="taq-classic"><em>“{{ activeQuadrant.classic }}”</em></p>
    </div>

    <p class="taq-foot">
      Gốc cổ điển: <em><a href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf" target="_blank" rel="noopener noreferrer" class="taq-src-link">Băng Giám</a></em> (ch. 6 — Thanh Âm): <em>“Thanh chủ mở, xem ở chỗ phát tiếng; Âm chủ thu, xem ở chỗ dừng câu.”</em> Đối chiếu thêm: <a href="/api/library/restored-books/nhan-tuong-helmholtz-1895-pd/export-pdf" target="_blank" rel="noopener noreferrer" class="taq-src-link">Helmholtz (1895)</a> &amp; <a href="/api/library/restored-books/nhan-tuong-le-ky-nhac-ky-pd/export-pdf" target="_blank" rel="noopener noreferrer" class="taq-src-link">Nhạc Ký</a>. Chỉ dùng để tự quan sát hơi thở và nhịp giao tiếp — không đoán bệnh lý, giàu nghèo hay vận hạn.
    </p>
  </section>
</template>

<style scoped>
.taq-card {
  padding: 12px 13px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.taq-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.taq-title {
  margin: 0;
  font-size: calc(0.87rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #fffaf0);
}
.taq-badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--read-han, #e8be5a);
  border: 1px solid var(--read-han, #e8be5a);
}
.taq-badge.is-jade {
  color: var(--read-jade, #6fa388);
  border-color: var(--read-jade, #6fa388);
}
.taq-badge.is-vermilion {
  color: var(--read-vermilion-text, #f27e68);
  border-color: var(--read-vermilion-text, #f27e68);
}
.taq-presets {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.taq-chip {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.taq-chip:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.taq-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.1));
  color: var(--read-heading, #fffaf0);
  font-weight: 700;
}
.taq-svg-wrap {
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  padding: 6px 4px 2px;
}
.taq-svg {
  display: block;
  width: 100%;
  max-width: 340px;
  margin: 0 auto;
  height: auto;
}
.taq-zone-soft {
  fill: transparent;
}
.taq-zone-jade {
  fill: rgba(111, 163, 136, 0.14);
}
.taq-zone-warn {
  fill: rgba(184, 50, 31, 0.11);
}
.taq-frame {
  fill: none;
  stroke: var(--read-border-strong, rgba(232, 190, 90, 0.44));
  stroke-width: 1;
}
.taq-split {
  stroke: var(--read-border-strong, rgba(232, 190, 90, 0.44));
  stroke-width: 1;
  stroke-dasharray: 4 3;
}
.taq-qlabel {
  font-size: 10.5px;
  fill: var(--read-text-dim, #bfa98b);
  font-weight: 500;
}
.taq-qlabel.is-on {
  fill: var(--read-heading, #fffaf0);
  font-weight: 700;
}
.taq-axis {
  font-size: 9.5px;
  fill: var(--read-text-dim, #bfa98b);
}
.taq-axis-title {
  font-size: 10px;
  fill: var(--read-text-soft, #e0d2bc);
  font-weight: 600;
}
.taq-halo {
  fill: var(--read-han, #e8be5a);
  fill-opacity: 0.22;
}
.taq-dot {
  fill: var(--read-han, #e8be5a);
  stroke: var(--read-bg-soft, #16110d);
  stroke-width: 2;
}
.taq-sliders {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}
@media (max-width: 460px) {
  .taq-sliders {
    grid-template-columns: 1fr;
  }
}
.taq-slider {
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.taq-slider input[type="range"] {
  width: 100%;
  accent-color: var(--read-han, #e8be5a);
}
.taq-slider input[type="range"]:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
  border-radius: 4px;
}
.taq-reading {
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.taq-reading-head {
  margin: 0;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
  flex-wrap: wrap;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  color: var(--read-heading, #fffaf0);
}
.taq-sub {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
  font-weight: 600;
}
.taq-note,
.taq-tip,
.taq-classic {
  margin: 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.44;
  color: var(--read-text, #f0e6d5);
}
.taq-classic {
  color: var(--read-text-dim, #bfa98b);
}
.taq-wave-box {
  padding: 7px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.taq-wave-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  flex-wrap: wrap;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.taq-wave-tag {
  font-weight: 700;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-jade, #6fa388);
}
.taq-wave-tag.is-pulse {
  color: var(--read-vermilion-text, #f27e68);
}
.taq-wave-svg {
  display: block;
}
.taq-wave-axis {
  stroke: var(--read-border, rgba(232, 190, 90, 0.21));
  stroke-width: 1;
  stroke-dasharray: 3 3;
}
.taq-wave-path {
  fill: none;
  stroke: var(--read-jade, #6fa388);
  stroke-width: 1.9;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.taq-wave-path.is-pulse {
  stroke: var(--read-vermilion-text, #f27e68);
}
.taq-wave-cap {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-text-soft, #e0d2bc);
}
.taq-foot {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
@media (prefers-reduced-motion: reduce) {
  .taq-dot,
  .taq-halo,
  .taq-wave-path {
    transition: none;
  }
}
.taq-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
