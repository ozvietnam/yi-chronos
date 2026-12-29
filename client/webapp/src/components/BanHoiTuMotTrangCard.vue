<script setup>
defineProps({
  data: {
    type: Object,
    required: true,
  },
});
</script>

<template>
  <article class="ht1-card" aria-label="Bản Đồ Hội Tụ 1 Trang">
    <header class="ht1-header">
      <h2>Bản Đồ Hội Tụ 1 Trang</h2>
      <p class="ht1-meta">
        Tổng hợp từ: <strong>{{ (data.schools_included || []).join(" · ") || "Chưa có dữ liệu" }}</strong>
      </p>
    </header>

    <div class="ht1-grid">
      <section class="ht1-block ht1-block-agree">
        <h3>1. Điểm đồng thuận</h3>
        <ul v-if="(data.diem_dong_thuan || []).length">
          <li v-for="(it, idx) in data.diem_dong_thuan" :key="`a-${idx}`">
            <strong>{{ it.chu_de }}:</strong> {{ it.noi_dung }}
          </li>
        </ul>
        <p v-else class="ht1-muted">Chưa đủ hai trường phái cùng hướng để kết luận đồng thuận.</p>
      </section>

      <section class="ht1-block ht1-block-diff">
        <h3>2. Chỗ khác biệt &amp; lý do</h3>
        <ul v-if="(data.khac_biet_va_ly_do || []).length">
          <li v-for="(it, idx) in data.khac_biet_va_ly_do" :key="`d-${idx}`">
            <strong>{{ it.chu_de }}</strong>
            <div class="ht1-pair">{{ it.goc_nhin_a }}</div>
            <div class="ht1-pair">{{ it.goc_nhin_b }}</div>
            <div class="ht1-why">{{ it.ly_do }}</div>
          </li>
        </ul>
        <p v-else class="ht1-muted">Không có xung đột lớn giữa các trường phái đang xét.</p>
      </section>

      <section class="ht1-block ht1-block-act">
        <h3>3. Ba hành động thực tế (nên làm / nên tránh)</h3>
        <ol v-if="(data.hanh_dong_thuc_te || []).length">
          <li v-for="act in data.hanh_dong_thuc_te" :key="`act-${act.so}`">
            <div class="ht1-src">{{ act.can_cu_phai }}</div>
            <div><span class="ht1-do">Nên làm:</span> {{ act.viec_nen_lam }}</div>
            <div><span class="ht1-avoid">Nên tránh:</span> {{ act.viec_nen_tranh }}</div>
          </li>
        </ol>
        <p v-else class="ht1-muted">Chưa có gợi ý hành động cụ thể.</p>
      </section>
    </div>

    <footer class="ht1-guard">{{ data.paradigm_guard }}</footer>
  </article>
</template>

<style scoped>
.ht1-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 16px;
}
.ht1-header h2 {
  margin: 0 0 4px;
  color: var(--read-han, #e8be5a);
  font-family: var(--font-display, Georgia, serif);
}
.ht1-meta, .ht1-muted, .ht1-guard {
  color: var(--read-text-dim, #bfa98b);
  font-size: 0.88rem;
}
.ht1-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 12px;
  margin: 12px 0;
}
.ht1-block {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 12px;
}
.ht1-block h3 {
  margin: 0 0 8px;
  font-size: 0.98rem;
  color: var(--read-heading, #fffaf0);
}
.ht1-block-agree { border-top: 3px solid var(--read-jade-soft, #9ecbb3); }
.ht1-block-diff { border-top: 3px solid var(--read-rule, #d9a944); }
.ht1-block-act { border-top: 3px solid var(--read-han, #e8be5a); }
.ht1-block ul, .ht1-block ol {
  margin: 0;
  padding-left: 18px;
  font-size: 0.9rem;
  line-height: 1.5;
}
.ht1-block li { margin-bottom: 8px; }
.ht1-pair { color: var(--read-text-soft, #e0d2bc); font-size: 0.85rem; }
.ht1-why { color: var(--read-text-dim, #bfa98b); font-size: 0.84rem; margin-top: 2px; }
.ht1-src { font-size: 0.78rem; color: var(--read-han, #e8be5a); }
.ht1-do { color: var(--read-green, #9ecbb3); font-weight: 600; }
.ht1-avoid { color: var(--read-vermilion-text, #f27e68); font-weight: 600; }
.ht1-guard {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  padding-top: 8px;
}
</style>
