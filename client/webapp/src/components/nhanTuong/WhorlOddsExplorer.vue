<script setup>
import { computed, ref } from "vue";

// Tính trực tiếp xác suất nhị thức trên 10 ngón tay từ tỷ lệ chuẩn Galton (1892, N = 5.000 ngón: vân xoáy 26,0%).
// Ghi rõ đây là mốc lý thuyết khi giả sử 10 ngón độc lập; thực tế các ngón trên cùng một người có yếu tố di truyền
// giống nhau nên vẫn có người mang 9 hoặc 10 hoa tay.
const P_WHORL = 0.26;

function comb(n, k) {
  let num = 1;
  let den = 1;
  for (let i = 1; i <= k; i += 1) {
    num *= n - i + 1;
    den *= i;
  }
  return num / den;
}

const BARS = Array.from({ length: 11 }, (_, k) => {
  const pct = comb(10, k) * Math.pow(P_WHORL, k) * Math.pow(1 - P_WHORL, 10 - k) * 100;
  return { k, pct };
});

const MAX_PCT = Math.max(...BARS.map((b) => b.pct));

const selectedK = ref(2);

const activeBar = computed(() => BARS[selectedK.value] || BARS[2]);

function fmtPctVi(pct) {
  if (pct < 0.01) return "< 0,01%";
  return `${pct.toFixed(2).replace(".", ",")}%`;
}

const FOLK_NOTE = {
  0: "Dân gian hay đồn người không hoa tay sống trắc trở — thực tế khoảng 1/20 người theo mốc lý thuyết không có hoa tay nào, hoàn toàn bình thường.",
  1: "Một hoa tay thường được truyền miệng nhiều kiểu trái ngược nhau ở từng vùng — tự thân điều đó cho thấy lời đồn không có cơ sở khoa học.",
  2: "Hai hoa tay là mức phổ biến nhất (khoảng 27,35% theo mốc lý thuyết) — gần 3/10 người rơi đúng vào nhóm này nên ai nghe phán chung chung cũng dễ thấy đúng.",
  3: "Ba hoa tay cũng rất phổ biến (hơn 1/4 dân số lý thuyết); câu nói truyền miệng chỉ mang tính giải trí văn hóa.",
  4: "Từ 2 đến 4 hoa tay gộp lại chiếm tới gần 69% theo mốc lý thuyết — không thể đại diện cho một kiểu tính cách hay vận may riêng lẻ.",
  5: "Năm hoa tay có tỷ lệ lý thuyết khoảng 6,64%, và các ngón trên cùng bàn tay thường có chung di truyền nên ngoài đời còn gặp thường xuyên hơn.",
  6: "Sáu hoa tay bắt đầu ít gặp hơn (~1,95% theo mốc độc lập), phản ánh sự đa dạng tự nhiên của đường vân da ngay từ trong bào thai.",
  7: "Bảy hoa tay hiếm hơn trên mô hình độc lập (~0,39%), nhưng cao hơn ở những gia đình có gen vân xoáy trội.",
  8: "Tám hoa tay là biến thể hình thái tự nhiên hiếm gặp — không chứng minh năng khiếu bẩm sinh hay số phận giàu nghèo.",
  9: "Chín hoa tay cực kỳ hiếm nếu tính độc lập (< 0,01%), nhưng thực tế vẫn có do yếu tố di truyền chung giữa hai bàn tay.",
  10: "Mười hoa tay là biến thể di truyền tự nhiên thú vị — không có nghiên cứu thực chứng nào xác nhận chuyện '10 hoa tay làm quan'.",
};

const activeNote = computed(() => FOLK_NOTE[selectedK.value] || FOLK_NOTE[2]);
</script>

<template>
  <section class="woe-card" role="region" aria-label="Phân bố lý thuyết số hoa tay trên 10 ngón tay">
    <div class="woe-head">
      <h4 class="woe-title">Có mấy hoa tay là hiếm? Giải mã lời đồn bằng Galton (1892)</h4>
      <span class="woe-badge">{{ selectedK }} hoa tay · {{ fmtPctVi(activeBar.pct) }}</span>
    </div>

    <div class="woe-chart" role="group" aria-label="Chọn số hoa tay từ 0 đến 10 để xem tỷ lệ lý thuyết">
      <button
        v-for="b in BARS"
        :key="b.k"
        type="button"
        class="woe-col"
        :class="{ 'is-active': selectedK === b.k }"
        :aria-pressed="selectedK === b.k"
        :aria-label="`${b.k} hoa tay: ${fmtPctVi(b.pct)}`"
        @click="selectedK = b.k"
      >
        <span class="woe-bar-wrap" aria-hidden="true">
          <span
            class="woe-bar"
            :style="{ height: `${Math.max(4, (b.pct / MAX_PCT) * 100).toFixed(1)}%` }"
          />
        </span>
        <span class="woe-k">{{ b.k }}</span>
      </button>
    </div>

    <label class="woe-slider-row">
      <span class="woe-slider-lbl">
        Trượt chọn nhanh trên điện thoại: <strong>{{ selectedK }} hoa tay</strong>
      </span>
      <input
        v-model.number="selectedK"
        type="range"
        min="0"
        max="10"
        step="1"
        aria-label="Thanh trượt chọn số hoa tay từ 0 đến 10"
      />
    </label>

    <div class="woe-kpis">
      <div class="woe-kpi">
        <span class="woe-kpi-lbl">Mức phổ biến nhất (mốc lý thuyết)</span>
        <strong class="woe-kpi-val">2–3 hoa tay (52,98%)</strong>
      </div>
      <div class="woe-kpi">
        <span class="woe-kpi-lbl">Số hoa tay trung bình / 10 ngón</span>
        <strong class="woe-kpi-val is-jade">2,60 ngón</strong>
      </div>
    </div>

    <p class="woe-note" aria-live="polite">{{ activeNote }}</p>
    <p class="woe-foot">
      Tính từ tỷ lệ vân xoáy 26,0% trong khảo sát 5.000 ngón tay của <a href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf" target="_blank" rel="noopener noreferrer" class="woe-src-link">Francis Galton (<em>Finger Prints</em>, 1892)</a> — giả định 10 ngón độc lập làm mốc tham chiếu (thực tế các ngón cùng một người có tương quan di truyền nên tỷ lệ 9–10 hoa tay ngoài đời cao hơn). Galton kết luận: <em>“Không tìm thấy dấu hiệu tính khí, nhân cách hay năng lực trong hoa tay.”</em>
    </p>
  </section>
</template>

<style scoped>
.woe-card {
  padding: 12px 13px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.woe-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.woe-title {
  margin: 0;
  font-size: calc(0.87rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #f3e6c8);
}
.woe-badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-han, #e8be5a);
  border: 1px solid var(--read-han, #e8be5a);
  font-variant-numeric: tabular-nums;
}
.woe-chart {
  display: grid;
  grid-template-columns: repeat(11, minmax(0, 1fr));
  gap: 4px;
  align-items: end;
  padding: 8px 4px 4px;
  border-radius: 10px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.16));
}
.woe-col {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  min-height: 88px;
  padding: 5px 0 4px;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: var(--read-text-dim, #bfa98b);
  cursor: pointer;
}
.woe-slider-row {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.woe-slider-lbl {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.woe-slider-row input[type="range"] {
  width: 100%;
  min-height: 44px;
  accent-color: var(--read-han, #e8be5a);
}
.woe-slider-row input[type="range"]:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
  border-radius: 4px;
}
.woe-col:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 1px;
}
.woe-col.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  font-weight: 700;
}
.woe-bar-wrap {
  width: 100%;
  height: 76px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}
.woe-bar {
  width: 72%;
  max-width: 18px;
  border-radius: 4px 4px 2px 2px;
  background: var(--read-jade, #6fa388);
  transition: height 140ms ease;
}
.woe-col.is-active .woe-bar {
  background: var(--read-han, #e8be5a);
}
.woe-k {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
}
.woe-kpis {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 440px) {
  .woe-kpis {
    grid-template-columns: 1fr;
  }
}
.woe-kpi {
  padding: 6px 8px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.16));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.woe-kpi-lbl {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.woe-kpi-val {
  font-size: calc(0.9rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
  color: var(--read-heading, #f3e6c8);
}
.woe-kpi-val.is-jade {
  color: var(--read-jade, #6fa388);
}
.woe-note {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.44;
  color: var(--read-text, #f0e6d5);
}
.woe-foot {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
@media (prefers-reduced-motion: reduce) {
  .woe-bar {
    transition: none;
  }
}
.woe-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
