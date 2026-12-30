<script setup>
import { computed } from "vue";

const props = defineProps({
  modelValue: { type: String, default: "chua_ro" },
});

const emit = defineEmits(["update:modelValue"]);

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
</style>
