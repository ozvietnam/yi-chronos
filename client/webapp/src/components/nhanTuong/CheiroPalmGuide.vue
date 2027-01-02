<script setup>
import { computed } from "vue";

const props = defineProps({
  modelValue: { type: String, default: "chua_ro" },
  tamDao: { type: String, default: "chua_ro" },
  triDao: { type: String, default: "chua_ro" },
  sinhDao: { type: String, default: "chua_ro" },
});

const emit = defineEmits(["update:modelValue"]);

const LINE_LABELS = {
  dai_ro: "Dài, rõ nét",
  trung_binh: "Trung bình",
  ngan: "Ngắn",
  dut_quang: "Đứt quãng",
  phan_nhanh: "Phân nhánh",
};

const PALM_LINES = [
  {
    key: "tamDao",
    name: "Tâm đạo",
    orig: "Line of Heart",
    symbol: "Biểu trưng văn hóa về cách bộc lộ cảm xúc và sự gắn kết trong quan hệ.",
    anatomy: "Nếp gấp ngang phía trên, hình thành theo động tác nắm duỗi bốn ngón tay.",
  },
  {
    key: "triDao",
    name: "Trí đạo",
    orig: "Line of Head",
    symbol: "Biểu trưng văn hóa về nhịp chú ý, lối cân nhắc và cách tiếp cận vấn đề.",
    anatomy: "Nếp gấp chéo giữa lòng tay, xuất hiện từ cử động gập lòng bàn tay tự nhiên.",
  },
  {
    key: "sinhDao",
    name: "Sinh đạo",
    orig: "Line of Life",
    symbol: "Biểu trưng văn hóa về sức sống; tuyệt đối không dùng để đo tuổi thọ hay bệnh tật.",
    anatomy: "Nếp gấp quanh mô cái, do khớp ngón cái đối diện khi cầm nắm đồ vật.",
  },
];

function lineNoteVi(val) {
  return LINE_LABELS[val] || "";
}

function isConcernShape(val) {
  return val === "ngan" || val === "dut_quang";
}

// Bảy dáng bàn tay theo Cheiro (1894/1900, bản quét phạm vi công cộng Internet Archive).
// Được đọc như ngôn ngữ ẩn dụ văn hóa — đối chiếu trực tiếp với phản biện giải phẫu Galton (1892, Ch. I).
const CHEIRO_TYPES = [
  {
    value: "elementary",
    label: "Thực tiễn",
    orig: "Elementary",
    desc: "Lòng tay dày, ngón chắc gọn — ẩn dụ cho nếp làm việc cụ thể, chuộng sự giản dị rõ ràng.",
  },
  {
    value: "square",
    label: "Vuông vức",
    orig: "Square",
    desc: "Lòng và đầu ngón cân vuông — tượng trưng cho tính trật tự, kỷ luật và bền bỉ.",
  },
  {
    value: "spatulate",
    label: "Mái chèo",
    orig: "Spatulate",
    desc: "Đầu ngón loe nhẹ như mái chèo — gợi năng lượng dịch chuyển, thích thử nghiệm thực tế.",
  },
  {
    value: "philosophic",
    label: "Triết lý",
    orig: "Philosophic",
    desc: "Ngón dài, rõ khớp — gắn với thói quen quan sát kỹ, suy ngẫm trước khi quyết định.",
  },
  {
    value: "conic",
    label: "Thon mềm",
    orig: "Conic",
    desc: "Ngón thon dần — gợi nhịp cảm xúc tinh tế, nhạy bén với thẩm mỹ và bầu không khí.",
  },
  {
    value: "psychic",
    label: "Mảnh thanh",
    orig: "Psychic",
    desc: "Bàn tay mảnh, mềm — hình tượng giàu trí tưởng tượng, đề cao chiều sâu tinh thần.",
  },
  {
    value: "mixed",
    label: "Hỗn hợp",
    orig: "Mixed",
    desc: "Pha trộn nhiều nét — nhắc rằng đa số con người linh hoạt, không đóng khung một nhãn duy nhất.",
  },
];

function creaseAttrs(val) {
  switch (val) {
    case "dai_ro":
      return { dash: "", width: 2.8, opacity: 1 };
    case "trung_binh":
      return { dash: "", width: 2.3, opacity: 0.92 };
    case "ngan":
      return { dash: "", width: 2.2, opacity: 0.9 };
    case "dut_quang":
      return { dash: "7 5", width: 2.3, opacity: 0.92 };
    case "phan_nhanh":
      return { dash: "", width: 2.4, opacity: 0.96 };
    default:
      return { dash: "3 4", width: 1.8, opacity: 0.52 };
  }
}

const tamAttr = computed(() => creaseAttrs(props.tamDao));
const triAttr = computed(() => creaseAttrs(props.triDao));
const sinhAttr = computed(() => creaseAttrs(props.sinhDao));

const tamPath = computed(() => {
  if (props.tamDao === "ngan") return "M 134 94 Q 112 96 92 91";
  if (props.tamDao === "trung_binh") return "M 134 94 Q 104 97 74 88";
  return "M 134 94 Q 98 98 58 84";
});

const triPath = computed(() => {
  if (props.triDao === "ngan") return "M 54 102 Q 76 105 95 110";
  if (props.triDao === "trung_binh") return "M 54 102 Q 86 106 114 118";
  return "M 54 102 Q 94 108 131 128";
});

const sinhPath = computed(() => {
  if (props.sinhDao === "ngan") return "M 54 102 Q 72 118 76 138";
  if (props.sinhDao === "trung_binh") return "M 54 102 Q 78 124 80 154";
  return "M 54 102 Q 82 130 78 168";
});

const palmAriaLabel = computed(() => {
  const t = lineNoteVi(props.tamDao) || "chưa rõ";
  const r = lineNoteVi(props.triDao) || "chưa rõ";
  const s = lineNoteVi(props.sinhDao) || "chưa rõ";
  return `Sơ đồ minh họa ba nếp gấp lòng bàn tay: Tâm đạo (${t}), Trí đạo (${r}), Sinh đạo (${s})`;
});

const selectedInfo = computed(
  () => CHEIRO_TYPES.find((t) => t.value === props.modelValue) || null,
);

function pickType(value) {
  emit("update:modelValue", value);
}
</script>

<template>
  <section class="cg-wrap" role="region" aria-label="Đối chiếu 7 dáng bàn tay Cheiro và phản biện khoa học Galton">
    <div class="cg-chips" role="group" aria-label="Chọn nhanh 1 trong 7 dáng tay Cheiro">
      <button
        v-for="item in CHEIRO_TYPES"
        :key="item.value"
        type="button"
        :class="['cg-chip', { 'is-active': modelValue === item.value }]"
        :aria-pressed="modelValue === item.value"
        @click="pickType(item.value)"
      >
        {{ item.label }}
      </button>
    </div>

    <div v-if="selectedInfo" class="cg-detail">
      <strong>{{ selectedInfo.label }}</strong>{{ " " }}<span class="cg-orig">({{ selectedInfo.orig }})</span> — {{ selectedInfo.desc }}
    </div>
    <p v-else class="cg-detail cg-muted">
      Chạm một dáng tay bên trên để chọn nhanh và xem ý nghĩa ẩn dụ theo truyền thống Cheiro (1894/1900).
    </p>

    <div class="cg-diagram-row">
      <svg
        class="cg-palm-svg"
        viewBox="0 0 158 190"
        role="img"
        :aria-label="palmAriaLabel"
      >
        <title>Ba nếp gấp cơ học chính trong lòng bàn tay</title>
        <!-- Đường nét bàn tay phẳng tối giản (không mô phỏng sinh trắc thật) -->
        <path
          class="cg-hand-outline"
          d="M 55 180 L 55 148 Q 34 134 22 111 Q 17 101 26 97 Q 34 94 42 106 L 49 117 L 48 80 L 48 39 Q 48 29 57 29 Q 66 29 66 39 L 66 74 L 70 74 L 70 22 Q 70 12 80 12 Q 90 12 90 22 L 90 71 L 95 71 L 95 27 Q 95 17 105 17 Q 115 17 115 27 L 115 76 L 120 76 L 120 46 Q 120 37 129 37 Q 138 37 138 46 L 138 112 Q 138 148 118 164 L 118 180 Z"
        />
        <!-- Tâm đạo (trên) -->
        <path
          class="cg-crease cg-crease-tam"
          :d="tamPath"
          :stroke-dasharray="tamAttr.dash || undefined"
          :stroke-width="tamAttr.width"
          :stroke-opacity="tamAttr.opacity"
        />
        <path
          v-if="tamDao === 'phan_nhanh'"
          class="cg-crease cg-crease-tam"
          d="M 74 90 Q 65 82 58 76"
          stroke-width="1.8"
          stroke-opacity="0.88"
        />
        <!-- Trí đạo (giữa) -->
        <path
          class="cg-crease cg-crease-tri"
          :d="triPath"
          :stroke-dasharray="triAttr.dash || undefined"
          :stroke-width="triAttr.width"
          :stroke-opacity="triAttr.opacity"
        />
        <path
          v-if="triDao === 'phan_nhanh'"
          class="cg-crease cg-crease-tri"
          d="M 106 114 Q 118 112 130 109"
          stroke-width="1.8"
          stroke-opacity="0.88"
        />
        <!-- Sinh đạo (quanh mô cái) -->
        <path
          class="cg-crease cg-crease-sinh"
          :d="sinhPath"
          :stroke-dasharray="sinhAttr.dash || undefined"
          :stroke-width="sinhAttr.width"
          :stroke-opacity="sinhAttr.opacity"
        />
        <path
          v-if="sinhDao === 'phan_nhanh'"
          class="cg-crease cg-crease-sinh"
          d="M 77 142 Q 87 152 94 162"
          stroke-width="1.8"
          stroke-opacity="0.88"
        />
      </svg>

      <div class="cg-legend" aria-label="Chú giải màu ba nếp gấp bàn tay">
        <div class="cg-legend-item">
          <span class="cg-swatch cg-sw-tam" aria-hidden="true"></span>
          <span><strong>Tâm đạo</strong>: {{ lineNoteVi(tamDao) || "Nếp gấp ngang trên" }}</span>
        </div>
        <div class="cg-legend-item">
          <span class="cg-swatch cg-sw-tri" aria-hidden="true"></span>
          <span><strong>Trí đạo</strong>: {{ lineNoteVi(triDao) || "Nếp gấp chéo giữa" }}</span>
        </div>
        <div class="cg-legend-item">
          <span class="cg-swatch cg-sw-sinh" aria-hidden="true"></span>
          <span><strong>Sinh đạo</strong>: {{ lineNoteVi(sinhDao) || "Nếp gấp quanh mô cái" }}</span>
        </div>
        <p class="cg-legend-note">
          Hình minh họa tự cập nhật theo lựa chọn của bạn — chỉ mô phỏng nếp gập cơ học, không phải bản quét tay thật.
        </p>
      </div>
    </div>

    <div class="cg-lines" aria-label="So sánh 3 đường chỉ tay chính giữa biểu trưng văn hóa và giải phẫu">
      <div
        v-for="line in PALM_LINES"
        :key="line.key"
        :class="['cg-line-card', { 'is-calm-note': isConcernShape(props[line.key]) }]"
      >
        <div class="cg-line-head">
          <strong>{{ line.name }}</strong>{{ " " }}<span class="cg-orig">({{ line.orig }})</span>
          <span v-if="lineNoteVi(props[line.key])" class="cg-line-badge">{{ lineNoteVi(props[line.key]) }}</span>
        </div>
        <p class="cg-line-txt"><strong>Cổ học:</strong> {{ line.symbol }}</p>
        <p class="cg-line-txt"><strong>Giải phẫu:</strong> {{ line.anatomy }}</p>
        <p v-if="isConcernShape(props[line.key])" class="cg-line-calm">
          Nếp gấp ngắn hoặc đứt đoạn là biến thiên cơ học hoàn toàn bình thường — không báo hiệu rủi ro.
        </p>
      </div>
    </div>

    <div class="cg-science-box">
      <p>
        <strong>Đối chiếu giải phẫu (<a href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf" target="_blank" rel="noopener noreferrer" class="cg-src-link">Galton 1892, Chương I</a>):</strong> Đường chỉ tay chỉ là <em>nếp gấp cơ học của da</em>
        (xuất hiện nơi bàn tay gập nhiều nhất), khác hẳn đường vân sinh trắc đầu ngón. Độ dài đường <strong>Sinh đạo</strong>
        tuyệt đối không đo tuổi thọ, bệnh tật hay tai họa.
      </p>
      <p>
        <strong>Lưu ý tự đo (Hönekopp &amp; Watson 2010):</strong> Phép tự đo tỷ số ngón trỏ/áp út tại nhà chỉ đạt độ tin cậy
        khoảng <strong>~46%</strong> — không dùng để đoán tính cách hay năng lực.
      </p>
    </div>
  </section>
</template>

<style scoped>
.cg-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.cg-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.cg-chip {
  min-height: 44px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.cg-chip:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.cg-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.cg-diagram-row {
  display: grid;
  grid-template-columns: 148px minmax(0, 1fr);
  gap: 12px;
  align-items: center;
  padding: 8px 10px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.18));
  background: var(--read-surface, #1c1611);
}
@media (max-width: 520px) {
  .cg-diagram-row {
    grid-template-columns: 1fr;
    justify-items: center;
  }
}
.cg-palm-svg {
  width: 140px;
  height: auto;
  display: block;
}
.cg-hand-outline {
  fill: var(--read-bg-soft, #16110d);
  stroke: var(--read-text-dim, #bfa98b);
  stroke-width: 1.5;
  stroke-linejoin: round;
}
.cg-crease {
  fill: none;
  stroke-linecap: round;
  transition: stroke-opacity 180ms ease, stroke-width 180ms ease;
}
.cg-crease-tam { stroke: var(--read-han, #e8be5a); }
.cg-crease-tri { stroke: var(--read-jade, #6fa388); }
.cg-crease-sinh { stroke: var(--read-vermilion-text, #f27e68); }
@media (prefers-reduced-motion: reduce) {
  .cg-crease { transition: none; }
}
.cg-legend {
  display: flex;
  flex-direction: column;
  gap: 6px;
  width: 100%;
}
.cg-legend-item {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.cg-swatch {
  width: 14px;
  height: 3.5px;
  border-radius: 999px;
  flex-shrink: 0;
}
.cg-sw-tam { background: var(--read-han, #e8be5a); }
.cg-sw-tri { background: var(--read-jade, #6fa388); }
.cg-sw-sinh { background: var(--read-vermilion-text, #f27e68); }
.cg-legend-note {
  margin: 2px 0 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
.cg-detail {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
}
.cg-orig { font-size: calc(0.75rem * var(--reading-scale, 1)); color: var(--read-text-dim, #bfa98b); }
.cg-muted { color: var(--read-text-dim, #bfa98b); }
.cg-science-box {
  padding: 8px 10px;
  border-left: 3px solid var(--read-jade, #6fa388);
  border-radius: 6px;
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.cg-science-box p {
  margin: 0;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}
.cg-lines {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 720px) {
  .cg-lines {
    grid-template-columns: 1fr;
  }
}
.cg-line-card {
  padding: 8px 9px;
  border-radius: 8px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.cg-line-card.is-calm-note {
  border-color: var(--read-jade, #6fa388);
}
.cg-line-head {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 4px;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-heading, #f3e6c8);
}
.cg-line-badge {
  margin-left: auto;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  border-radius: 999px;
  padding: 1px 6px;
}
.cg-line-txt {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
}
.cg-line-calm {
  margin: 2px 0 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.35;
  color: var(--read-jade-soft, #9ecbb3);
}
.cg-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
