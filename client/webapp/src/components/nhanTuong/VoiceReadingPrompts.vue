<script setup>
import { computed, ref } from "vue";

// Năm câu đọc gợi ý dài khoảng 5 giây để người dùng thoải mái khi bấm đo nhịp giọng.
// Thuần giao diện tạm trong bộ nhớ: không ghi âm, không lưu trữ, không gửi máy chủ.
const PROMPTS = [
  {
    id: "intro",
    label: "Giới thiệu ngắn",
    text: "Hôm nay tâm tôi bình tĩnh, hơi thở đều và giọng nói rõ ràng.",
    tip: "Đọc tự nhiên như đang trò chuyện ở khoảng cách 20–30 cm.",
    pace: "Hít nhẹ 1 giây · Đọc chậm đều · Thu hơi êm cuối câu",
  },
  {
    id: "wish",
    label: "Lời chúc đầu năm",
    text: "Chúc một năm thân khỏe, trí sáng, gia đạo thuận hòa và công việc vững vàng.",
    tip: "Giữ nhịp đều từ đầu đến cuối câu, không cần cố lên giọng.",
    pace: "Mở vai thả lỏng · Nối nhịp khoan thai · Dứt chữ gọn",
  },
  {
    id: "classic",
    label: "Nguyệt Ba tĩnh tâm",
    text: "Bảy tấc gương mặt không bằng một tấc tấm lòng; giữ tâm an thì phong thái sáng.",
    tip: "Gợi ý theo lời kết trong Nguyệt Ba Đỗng Trung Ký.",
    pace: "Ngắt nhẹ sau dấu chấm phẩy · Giữ giọng trầm ấm",
  },
  {
    id: "nhac-ky",
    label: "Nhạc Ký hòa thanh",
    text: "Lòng kính trọng thì tiếng ngay ngắn rõ ràng; lòng yêu thương thì lời êm ái dịu dàng.",
    tip: "Gợi ý theo Lễ Ký · Nhạc Ký — sáu sắc thái giọng đều biến đổi theo cảm xúc nhất thời.",
    pace: "Thở sâu trước khi đọc · Tránh ép cao độ cổ họng",
  },
  {
    id: "duc-sung-phu",
    label: "Trang Tử nước tĩnh",
    text: "Không ai soi mình trên dòng nước chảy; giữ lòng phẳng lặng thì nét mặt tự nhiên sáng rõ.",
    tip: "Gợi ý theo Trang Tử · Đức Sung Phù (hình hài lùi sau sự điềm tĩnh nội tâm).",
    pace: "Hạ nhịp 1 nhịp trước chữ cuối · Cảm nhận hơi thở đều",
  },
];

const selectedId = ref("intro");
const activePrompt = computed(
  () => PROMPTS.find((item) => item.id === selectedId.value) || PROMPTS[0],
);
</script>

<template>
  <div class="vrp-box" role="region" aria-label="Gợi ý câu đọc 5 giây khi đo giọng">
    <div class="vrp-head">
      <span class="vrp-title">Chưa biết đọc gì trong 5 giây?</span>
      <div class="vrp-chips" role="group" aria-label="Chọn câu đọc mẫu">
        <button
          v-for="item in PROMPTS"
          :key="item.id"
          type="button"
          class="vrp-chip"
          :class="{ 'is-active': selectedId === item.id }"
          :aria-pressed="selectedId === item.id"
          @click="selectedId = item.id"
        >
          {{ item.label }}
        </button>
      </div>
    </div>
    <p class="vrp-quote">“{{ activePrompt.text }}”</p>
    <p class="vrp-pace">
      <span class="vrp-pace-dot" aria-hidden="true" />
      {{ activePrompt.pace }}
    </p>
    <p class="vrp-tip">{{ activePrompt.tip }}</p>
  </div>
</template>

<style scoped>
.vrp-box {
  margin-bottom: 10px;
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px dashed var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.vrp-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.vrp-title {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-heading, #f3e6c8);
}
.vrp-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.vrp-chip {
  min-height: 44px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.73rem;
  cursor: pointer;
}
.vrp-chip:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.vrp-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  font-weight: 600;
}
.vrp-quote {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
  font-style: italic;
}
.vrp-pace {
  margin: 0;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--read-jade, #6fa388);
}
.vrp-pace-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--read-jade, #6fa388);
  flex-shrink: 0;
}
.vrp-tip {
  margin: 0;
  font-size: 0.72rem;
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
</style>
