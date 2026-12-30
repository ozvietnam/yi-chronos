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
        <strong>Đối chiếu giải phẫu (Galton 1892, Chương I):</strong> Đường chỉ tay chỉ là <em>nếp gấp cơ học của da</em>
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
  padding: 5px 9px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}
.cg-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.cg-detail {
  margin: 0;
  font-size: 0.8rem;
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
}
.cg-orig { font-size: 0.75rem; color: var(--read-text-dim, #bfa98b); }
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
  font-size: 0.76rem;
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
  font-size: 0.78rem;
  color: var(--read-heading, #f3e6c8);
}
.cg-line-badge {
  margin-left: auto;
  font-size: 0.68rem;
  color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  border-radius: 999px;
  padding: 1px 6px;
}
.cg-line-txt {
  margin: 0;
  font-size: 0.73rem;
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
}
.cg-line-calm {
  margin: 2px 0 0;
  font-size: 0.72rem;
  line-height: 1.35;
  color: var(--read-jade-soft, #9ecbb3);
}
</style>
