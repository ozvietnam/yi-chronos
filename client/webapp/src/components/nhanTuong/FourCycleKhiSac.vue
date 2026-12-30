<script setup>
import { computed, ref } from "vue";

// Trích nguyên văn từ Băng Giám · Chương 7 (Khí Sắc) — nguồn tư liệu công cộng (zh.wikisource.org rev=2604930).
// Dùng như khung nhắc người đọc loại trừ thời điểm, ánh sáng và giấc ngủ trước khi tự quan sát sắc diện.
const CYCLES = [
  {
    id: "day",
    label: "Nhịp ngày",
    titleZh: "一日之氣色",
    quoteZh: "有一日之氣色，早透、晝滿、晚停、暮靜是也。",
    phases: [
      { name: "Sáng", note: "Tỏ rõ (早透)" },
      { name: "Trưa", note: "Sung mãn (晝滿)" },
      { name: "Chiều", note: "Lắng chậm (晚停)" },
      { name: "Tối", note: "Tĩnh tại (暮靜)" },
    ],
    practiceVi: "Trước khi nhận xét sắc mặt qua ảnh, kiểm lại giờ chụp và giấc ngủ đêm qua — mệt mỏi buổi tối không phải nét tướng cố định.",
  },
  {
    id: "month",
    label: "Nhịp tháng",
    titleZh: "一月之氣色",
    quoteZh: "有一月之氣色，朔後森發，望後隱躍是也。",
    phases: [
      { name: "Đầu tháng", note: "Khởi sắc (朔後)" },
      { name: "Cận rằm", note: "Lộ rõ (森發)" },
      { name: "Sau rằm", note: "Thu dịu (望後)" },
      { name: "Cuối tháng", note: "Lắng ẩn (隱躍)" },
    ],
    practiceVi: "Ẩn dụ theo tuần trăng nhắc ta nhìn cả chu kỳ sinh hoạt 30 ngày thay vì đánh giá vội trong một ngày nhiều áp lực.",
  },
  {
    id: "year",
    label: "Nhịp năm",
    titleZh: "一年之氣色",
    quoteZh: "有一年之氣色，春青、夏紅、秋黃、冬白是也。",
    phases: [
      { name: "Xuân", note: "Thanh dịu (春青)" },
      { name: "Hạ", note: "Ấm hồng (夏紅)" },
      { name: "Thu", note: "Dịu vàng (秋黃)" },
      { name: "Đông", note: "Sáng trầm (冬白)" },
    ],
    practiceVi: "Sắc da và tinh thần biến thiên theo mùa và thời tiết — đối chiếu cùng la bàn 24 tiết khí để điều tiết nghỉ ngơi.",
  },
  {
    id: "life",
    label: "Nhịp đời",
    titleZh: "終身之氣色",
    quoteZh: "有終身之氣色，少淡、長明、壯艷、老素是也。",
    phases: [
      { name: "Thiếu thời", note: "Thanh nhạt (少淡)" },
      { name: "Trưởng thành", note: "Sáng rõ (長明)" },
      { name: "Trung niên", note: "Đậm sức (壯艷)" },
      { name: "Tuổi già", note: "Điềm đạm (老素)" },
    ],
    practiceVi: "Mỗi chặng tuổi mang vẻ điềm tĩnh riêng; tuyệt đối không dùng tiêu chuẩn ngoại hình một lứa tuổi để đánh giá người khác.",
  },
];

const activeId = ref("day");
const activeCycle = computed(() => CYCLES.find((c) => c.id === activeId.value) || CYCLES[0]);
</script>

<template>
  <section class="fc-wrap" role="region" aria-label="Bốn chu kỳ động của Khí Sắc theo Băng Giám chương 7">
    <div class="fc-head">
      <strong class="fc-title">Bốn chu kỳ động của Khí Sắc (Băng Giám ch.7)</strong>
      <span class="fc-zh">{{ activeCycle.titleZh }}</span>
    </div>

    <div class="fc-tabs" role="tablist" aria-label="Chọn chu kỳ quan sát Khí Sắc">
      <button
        v-for="c in CYCLES"
        :key="c.id"
        type="button"
        role="tab"
        :aria-selected="activeId === c.id"
        :class="['fc-tab', { 'is-active': activeId === c.id }]"
        @click="activeId = c.id"
      >
        {{ c.label }}
      </button>
    </div>

    <blockquote class="fc-quote">{{ activeCycle.quoteZh }}</blockquote>

    <div class="fc-phases">
      <div v-for="(p, idx) in activeCycle.phases" :key="p.name" class="fc-phase">
        <span class="fc-phase-idx">{{ idx + 1 }}</span>
        <div class="fc-phase-body">
          <strong>{{ p.name }}</strong>
          <span>{{ p.note }}</span>
        </div>
      </div>
    </div>

    <p class="fc-practice">{{ activeCycle.practiceVi }}</p>
  </section>
</template>

<style scoped>
.fc-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.fc-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px;
}
.fc-title {
  font-size: 0.84rem;
  color: var(--read-han, #e8be5a);
}
.fc-zh {
  font-size: 0.78rem;
  color: var(--read-text-dim, #bfa98b);
}
.fc-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.fc-tab {
  padding: 4px 10px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.76rem;
  font-weight: 600;
  cursor: pointer;
}
.fc-tab.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.fc-quote {
  margin: 0;
  padding: 6px 10px;
  border-left: 3px solid var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  border-radius: 4px;
  font-size: 0.8rem;
  line-height: 1.5;
  color: var(--read-heading, #f3e6c8);
}
.fc-phases {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 640px) {
  .fc-phases {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.fc-phase {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  padding: 6px 8px;
  border-radius: 8px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.fc-phase-idx {
  width: 17px;
  height: 17px;
  border-radius: 999px;
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-han, #e8be5a);
  font-size: 0.7rem;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.fc-phase-body {
  display: flex;
  flex-direction: column;
  gap: 1px;
  font-size: 0.73rem;
  color: var(--read-text-dim, #bfa98b);
}
.fc-phase-body strong {
  color: var(--read-text, #f0e6d5);
}
.fc-practice {
  margin: 0;
  font-size: 0.75rem;
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}
</style>
