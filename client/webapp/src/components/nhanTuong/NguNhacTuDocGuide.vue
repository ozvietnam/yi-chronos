<script setup>
import { computed, ref } from "vue";

// Trích gọn và diễn giải đạo đức từ Nhân Luân Đại Thống Phú · Phần 4
// (Khâm Định Tứ Khố Toàn Thư — Trương Hành Giản & Tiết Diên Niên, tư liệu công cộng).
// Tuyệt đối không phán sang hèn/tuổi thọ từ nét mặt tĩnh; ưu tiên tự quán sát nếp sống & ngôn hành.

const NGU_NHAC = [
  {
    id: "nam",
    short: "N",
    label: "Trán",
    peak: "Nam Nhạc (Hành Sơn)",
    cx: 120,
    cy: 62,
    classic: "Cổ thư ví trán như ngọn núi phía Nam tròn đều, tượng trưng cho tầm nhìn mở và sự điềm tĩnh khi suy xét.",
    practice: "Chú ý xem bạn có thường cau trán vì thiếu ngủ hoặc nhìn màn hình quá lâu; thư giãn vùng trán giúp ánh mắt sáng hơn.",
  },
  {
    id: "dong",
    short: "Đ",
    label: "Quyền trái",
    peak: "Đông Nhạc (Thái Sơn)",
    cx: 68,
    cy: 138,
    classic: "Gò má trái được ví với Thái Sơn vững chãi, đi cặp cân xứng với bên phải chứ không xét một bên rời rạc.",
    practice: "Khi lắng nghe người đối diện, giữ cơ mặt thả lỏng và đầu ngay ngắn giúp nét giao tiếp ấm áp, đáng tin.",
  },
  {
    id: "trung",
    short: "Tr",
    label: "Mũi",
    peak: "Trung Nhạc (Tung Sơn)",
    cx: 120,
    cy: 136,
    classic: "Sống mũi đứng ở trục giữa như Tung Sơn làm điểm cân bằng giữa bốn ngọn núi còn lại.",
    practice: "Không đo tỷ lệ mũi từ ảnh chụp cận (~30 cm vì góc kính làm rộng hơn khoảng ~30%); luôn quan sát trong tổng thể khuôn mặt.",
  },
  {
    id: "tay",
    short: "T",
    label: "Quyền phải",
    peak: "Tây Nhạc (Hoa Sơn)",
    cx: 172,
    cy: 138,
    classic: "Gò má phải được ví với Hoa Sơn, phối hợp cùng Đông Nhạc giữ thế cân đối hai bên.",
    practice: "Nhai đều hai bên và giữ tư thế cổ vai cân đối giúp gương mặt hài hòa hơn qua thời gian dài.",
  },
  {
    id: "bac",
    short: "B",
    label: "Cằm",
    peak: "Bắc Nhạc (Hằng Sơn)",
    cx: 120,
    cy: 212,
    classic: "Cằm ví với Hằng Sơn hướng lên ôm đỡ toàn bộ ngũ quan phía trên, tượng trưng cho sự bền bỉ hậu vận.",
    practice: "Tư thế ngồi thẳng, không cúi gằm hay rụt cằm giữ cho đường cổ và giọng nói thoát vang, rõ chữ hơn.",
  },
];

const TU_DOC = [
  {
    id: "giang",
    short: "Gi",
    label: "Tai",
    river: "Giang (Trường Giang)",
    cx: 38,
    cy: 130,
    classic: "Cổ thư ví đôi tai với sông Giang sâu rộng — nhấn mạnh năng lực thu nhận, lắng nghe chậm rãi.",
    practice: "Lắng nghe trọn câu trước khi đáp lại tạo nên khí chất vững vàng hơn bất kỳ hình dáng vành tai nào.",
  },
  {
    id: "hoai",
    short: "Ho",
    label: "Mắt",
    river: "Hoài (Sông Hoài)",
    cx: 90,
    cy: 108,
    classic: "Đôi mắt ví với sông Hoài trong sáng — Băng Giám và Nhân Luân đều xếp ánh mắt (Thần) trên hình dáng tĩnh.",
    practice: "Cho mắt nghỉ đều mỗi 20 phút làm việc gần và ngủ đủ giấc để ánh nhìn tĩnh tại, không đục mỏi.",
  },
  {
    id: "te",
    short: "Tế",
    label: "Mũi",
    river: "Tế (Sông Tế)",
    cx: 120,
    cy: 142,
    classic: "Mũi ví với sông Tế thông suốt — tượng trưng cho đường hô hấp điều hòa và nhịp sống nhịp nhàng.",
    practice: "Hít thở sâu đều bằng mũi theo nhịp 4–4–6 giúp ổn định sắc diện và làm dịu căng thẳng ngay tức thì.",
  },
  {
    id: "ha",
    short: "Hà",
    label: "Miệng",
    river: "Hà (Hoàng Hà)",
    cx: 120,
    cy: 184,
    classic: "Miệng ví với sông Hà — cửa xuất nạp lời nói, nhắc người đọc giữ lời chừng mực và chân thật.",
    practice: "Nói rõ ràng, tốc độ vừa phải và giảm lời vội vã lúc nóng giận — đó là gốc của 'Khẩu đức' cổ điển.",
  },
];

const NGU_THANH = [
  {
    id: "tho",
    hanh: "Thổ · Cung",
    tone: "Trầm, dày, ấm vang",
    note: "Như tiếng vang chậm rãi từ khoang bụng, tạo cảm giác bình tĩnh và vững tâm khi đối thoại.",
  },
  {
    id: "moc",
    hanh: "Mộc · Giác",
    tone: "Thoáng, cao, đều đặn",
    note: "Tiếng tròn thoát sáng rõ chữ, tránh gắt hay đứt khúc khi trình bày ý dài.",
  },
  {
    id: "hoa",
    hanh: "Hỏa · Chủy",
    tone: "Sáng, linh hoạt, rõ nhịp",
    note: "Cần tiết chế để không trở nên gấp gáp, rát giọng hay lấn át người nghe.",
  },
  {
    id: "kim",
    hanh: "Kim · Thương",
    tone: "Rắn rỏi, giòn, không khàn",
    note: "Giữ độ ấm cổ họng và uống đủ nước để giọng sáng nhưng không khô chói.",
  },
  {
    id: "thuy",
    hanh: "Thủy · Vũ",
    tone: "Trong trẻo, tròn mượt, liền mạch",
    note: "Tránh nói quá nhỏ hoặc hụt hơi cuối câu; luyện thở đều để lời nối nhau nhẹ nhàng.",
  },
];

const BA_TANG_WARNER = [
  {
    id: "thuong",
    label: "Thượng tầng",
    peak: "Thượng đình ↔ Vùng trán trên (Warner, 1885)",
    y: 26,
    h: 66,
    classic: "Cổ học gọi là Thượng đình (trên lông mày). Bác sĩ Francis Warner (London, 1885) tách riêng vùng này bằng mép giấy ngang để quan sát cơ trán khi chú ý, suy nghĩ hoặc nheo mắt vì ánh sáng gắt.",
    practice: "Khi thấy trán nhăn giữa giờ làm việc, hãy kiểm tra độ chói màn hình và thả lỏng chân mày trước khi nghĩ mình đang căng thẳng.",
  },
  {
    id: "trung",
    label: "Trung tầng",
    peak: "Trung đình ↔ Quanh mắt & sống mũi (Warner, 1885)",
    y: 92,
    h: 62,
    classic: "Cổ học gọi là Trung đình (mắt và mũi). Warner lưu ý phải tách rõ nhãn cầu với mí mắt và cung mày: cảm giác 'mắt mệt' hay 'mắt sáng' phần lớn do độ mở mí và ánh sáng xung quanh.",
    practice: "Nghỉ mắt 20 giây mỗi 20 phút nhìn gần; tránh dùng ảnh chụp cận khoảng 30 cm để so tỷ lệ mũi vì góc kính gây méo phối cảnh.",
  },
  {
    id: "ha",
    label: "Hạ tầng",
    peak: "Hạ đình ↔ Má, cánh mũi & miệng (Warner, 1885)",
    y: 154,
    h: 76,
    classic: "Cổ học gọi là Hạ đình (từ dưới hốc mắt xuống cằm). Warner theo dõi chuyển động má, khóe miệng và hơi thở — không dùng độ dài hay dáng cằm để chia giai đoạn giàu nghèo.",
    practice: "Thả lỏng cơ hàm, giữ lưng thẳng và nói chậm cuối câu giúp toàn bộ nửa dưới gương mặt dịu mở tự nhiên.",
  },
];

const mode = ref("nhac");
const activeNhacId = ref("nam");
const activeDocId = ref("hoai");
const activeZoneId = ref("thuong");

const activeNodes = computed(() => {
  if (mode.value === "nhac") return NGU_NHAC;
  if (mode.value === "doc") return TU_DOC;
  if (mode.value === "tang") return BA_TANG_WARNER;
  return [];
});
const activeItem = computed(() => {
  if (mode.value === "nhac") {
    return NGU_NHAC.find((n) => n.id === activeNhacId.value) || NGU_NHAC[0];
  }
  if (mode.value === "doc") {
    return TU_DOC.find((n) => n.id === activeDocId.value) || TU_DOC[0];
  }
  return BA_TANG_WARNER.find((z) => z.id === activeZoneId.value) || BA_TANG_WARNER[0];
});

function selectNode(id) {
  if (mode.value === "nhac") activeNhacId.value = id;
  else if (mode.value === "doc") activeDocId.value = id;
  else if (mode.value === "tang") activeZoneId.value = id;
}
function isSelected(id) {
  if (mode.value === "nhac") return activeNhacId.value === id;
  if (mode.value === "doc") return activeDocId.value === id;
  return activeZoneId.value === id;
}
</script>

<template>
  <section class="nn-wrap" role="region" aria-label="Bản đồ Ngũ Nhạc, Tứ Độc và Ngũ Thanh theo Nhân Luân Đại Thống Phú">
    <div class="nn-head">
      <strong class="nn-title">Ngũ Nhạc · Tứ Độc · Ngũ Thanh (<a href="/api/library/restored-books/nhan-tuong-nhan-luan-dai-thong-phu-pd/export-pdf" target="_blank" rel="noopener noreferrer" class="nn-src-link">Nhân Luân Đại Thống Phú</a>)</strong>
      <span class="nn-sub">Phần 4 · Khâm Định Tứ Khố Toàn Thư</span>
    </div>

    <div class="nn-tabs" role="tablist" aria-label="Chọn hệ quy chiếu cổ điển">
      <button
        type="button"
        role="tab"
        :aria-selected="mode === 'nhac'"
        :class="['nn-tab', { 'is-active': mode === 'nhac' }]"
        @click="mode = 'nhac'"
      >Ngũ Nhạc (5 núi)</button>
      <button
        type="button"
        role="tab"
        :aria-selected="mode === 'doc'"
        :class="['nn-tab', { 'is-active': mode === 'doc' }]"
        @click="mode = 'doc'"
      >Tứ Độc (4 sông)</button>
      <button
        type="button"
        role="tab"
        :aria-selected="mode === 'thanh'"
        :class="['nn-tab', { 'is-active': mode === 'thanh' }]"
        @click="mode = 'thanh'"
      >Ngũ Thanh (5 âm)</button>
      <button
        type="button"
        role="tab"
        :aria-selected="mode === 'tang'"
        :class="['nn-tab', { 'is-active': mode === 'tang' }]"
        @click="mode = 'tang'"
      >Ba tầng (1885)</button>
    </div>

    <div v-if="mode !== 'thanh'" class="nn-grid">
      <svg
        viewBox="0 0 240 250"
        class="nn-map"
        role="group"
        :aria-label="
          mode === 'nhac'
            ? 'Sơ đồ 5 vùng Ngũ Nhạc trên gương mặt'
            : mode === 'doc'
              ? 'Sơ đồ 4 vùng Tứ Độc trên gương mặt'
              : 'Sơ đồ 3 tầng ngang đối chiếu Tam Đình và Francis Warner 1885'
        "
      >
        <ellipse cx="120" cy="128" rx="76" ry="102" class="nn-face" />
        <ellipse cx="38" cy="130" rx="10" ry="26" class="nn-ear" />
        <ellipse cx="202" cy="130" rx="10" ry="26" class="nn-ear" />
        <path d="M 74 108 Q 90 98 106 108 Q 90 116 74 108 Z" class="nn-feature" />
        <path d="M 134 108 Q 150 98 166 108 Q 150 116 134 108 Z" class="nn-feature" />
        <path d="M 120 108 L 116 150 Q 120 156 124 150" class="nn-feature-line" />
        <path d="M 96 184 Q 120 176 144 184 Q 120 192 96 184 Z" class="nn-feature" />

        <template v-if="mode === 'tang'">
          <g
            v-for="z in BA_TANG_WARNER"
            :key="z.id"
            class="nn-node nn-zone-group"
            role="button"
            tabindex="0"
            :aria-pressed="isSelected(z.id)"
            :aria-label="z.peak"
            @click="selectNode(z.id)"
            @keydown.enter.prevent="selectNode(z.id)"
            @keydown.space.prevent="selectNode(z.id)"
          >
            <rect
              x="24"
              :y="z.y"
              width="192"
              :height="z.h"
              rx="4"
              :class="['nn-zone-band', { 'is-selected': isSelected(z.id) }]"
            />
            <text
              x="28"
              :y="z.y + 11"
              :class="['nn-zone-txt', { 'is-selected': isSelected(z.id) }]"
            >{{ z.label }}</text>
          </g>
        </template>
        <template v-else>
          <g
            v-for="node in activeNodes"
            :key="node.id"
            class="nn-node"
            role="button"
            tabindex="0"
            :aria-label="node.label + ': ' + (mode === 'nhac' ? node.peak : node.river)"
            @click="selectNode(node.id)"
            @keydown.enter.prevent="selectNode(node.id)"
            @keydown.space.prevent="selectNode(node.id)"
          >
            <circle
              :cx="node.cx"
              :cy="node.cy"
              :r="isSelected(node.id) ? 14 : 10"
              :class="['nn-dot', { 'is-selected': isSelected(node.id) }]"
            />
            <text
              :x="node.cx"
              :y="node.cy + 3.5"
              text-anchor="middle"
              :class="['nn-dot-txt', { 'is-selected': isSelected(node.id) }]"
            >{{ node.short }}</text>
          </g>
        </template>
      </svg>

      <div class="nn-detail">
        <div class="nn-pills">
          <button
            v-for="node in activeNodes"
            :key="node.id"
            type="button"
            :class="['nn-pill', { 'is-active': isSelected(node.id) }]"
            @click="selectNode(node.id)"
          >{{ node.label }}</button>
        </div>
        <strong class="nn-detail-title">{{ mode === "doc" ? activeItem.river : activeItem.peak }}</strong>
        <p class="nn-detail-text">{{ activeItem.classic }}</p>
        <p class="nn-detail-practice"><strong>Gợi ý tự quán sát:</strong> {{ activeItem.practice }}</p>
      </div>
    </div>

    <div v-else class="nn-thanh-grid">
      <article v-for="t in NGU_THANH" :key="t.id" class="nn-thanh-card">
        <strong>{{ t.hanh }}</strong>
        <span class="nn-thanh-tone">{{ t.tone }}</span>
        <p>{{ t.note }}</p>
      </article>
    </div>

    <p class="nn-note">
      Cách đọc hiện đại: Ngũ Nhạc, Tứ Độc và Ngũ Thanh là ngôn ngữ ẩn dụ về sự cân đối tổng thể —
      không dùng để đánh giá đẹp xấu, giàu nghèo hay tuổi thọ bẩm sinh.
    </p>
  </section>
</template>

<style scoped>
.nn-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.nn-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px;
}
.nn-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.nn-sub {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.nn-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.nn-tab {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.nn-tab.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.nn-grid {
  display: grid;
  grid-template-columns: 168px minmax(0, 1fr);
  gap: 10px;
  align-items: start;
}
@media (max-width: 560px) {
  .nn-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .nn-map {
    max-width: 180px;
    margin: 0 auto;
  }
}
.nn-map {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 8px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.nn-face,
.nn-ear {
  fill: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  stroke: var(--read-border, rgba(232, 190, 90, 0.35));
  stroke-width: 1.4;
}
.nn-feature,
.nn-feature-line {
  fill: none;
  stroke: var(--read-text-dim, #bfa98b);
  stroke-width: 1.3;
}
.nn-node {
  cursor: pointer;
  outline: none;
}
.nn-node:focus-visible .nn-dot {
  stroke: var(--read-heading, #f3e6c8);
  stroke-width: 3;
}
.nn-dot {
  fill: var(--read-surface, #1c1611);
  stroke: var(--read-han, #e8be5a);
  stroke-width: 1.8;
}
.nn-dot.is-selected {
  fill: var(--read-han, #e8be5a);
  stroke: var(--read-heading, #f3e6c8);
  stroke-width: 2;
}
.nn-dot-txt {
  font-size: 9.5px;
  font-weight: 700;
  fill: var(--read-heading, #f3e6c8);
  pointer-events: none;
}
.nn-dot-txt.is-selected {
  fill: var(--read-bg-soft, #16110d);
}
.nn-detail {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.nn-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.nn-pill {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.nn-pill.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  font-weight: 600;
}
.nn-detail-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-heading, #f3e6c8);
}
.nn-detail-text,
.nn-detail-practice {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft, #e0d2bc);
}
.nn-detail-practice strong {
  color: var(--read-han, #e8be5a);
}
.nn-thanh-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 6px;
}
.nn-thanh-card {
  padding: 7px 9px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.nn-thanh-card strong {
  font-size: calc(0.8rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.nn-thanh-tone {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-heading, #f3e6c8);
}
.nn-thanh-card p {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-dim, #bfa98b);
}
.nn-zone-band {
  fill: transparent;
  stroke: var(--read-border-strong, rgba(232, 190, 90, 0.44));
  stroke-width: 1;
  stroke-dasharray: 4 3;
}
.nn-zone-band.is-selected {
  fill: rgba(111, 163, 136, 0.16);
  stroke: var(--read-han, #e8be5a);
  stroke-width: 1.6;
  stroke-dasharray: none;
}
.nn-zone-txt {
  font-size: 9px;
  font-weight: 600;
  fill: var(--read-text-dim, #bfa98b);
}
.nn-zone-txt.is-selected {
  fill: var(--read-heading, #fffaf0);
}
.nn-node:focus-visible,
.nn-pill:focus-visible,
.nn-tab:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.nn-note {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-dim, #bfa98b);
}
@media (prefers-reduced-motion: reduce) {
  .nn-dot,
  .nn-zone-band {
    transition: none;
  }
}
.nn-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
