<script setup>
/** Nền mệnh: Cục (ngũ hành nền) và cung Thân đóng, chỉ hiện điều có nguồn. */
defineProps({ thanCu: { type: Object, default: null }, cucLuan: { type: Object, default: null } });
</script>

<template>
  <!-- ── Thân cư (đóng cung nào → trọng tâm & hậu vận — GROUNDED, có nguồn) ── -->
  <section v-if="(thanCu?.available || cucLuan?.available)" class="than-cu-block">
    <header class="tcb-head">
      <h4>🪞 Nền mệnh — Cục · Thân cư<span v-if="thanCu?.than_cung"> {{ thanCu.than_cung }}</span></h4>
      <small v-if="thanCu?.menh_than_dong_cung" class="tcb-dong">⊙ Mệnh – Thân đồng cung</small>
    </header>

    <!-- Cục = ngũ hành nền của Mệnh -->
    <p v-if="cucLuan?.available" class="tcb-cuc">
      <b>Cục nền:</b> {{ cucLuan.cuc_name }} — hành <b>{{ cucLuan.element }}</b>: {{ cucLuan.nature }}
      <span class="tcb-srcinline" :title="'nguồn: ' + cucLuan.source">ⓘ</span>
    </p>

    <!-- Thân cư -->
    <template v-if="thanCu?.available">
      <p class="tcb-intro">
        Thân an tại cung <b>{{ thanCu.than_cung }}</b> ({{ thanCu.than_branch }}) —
        <i>"Thân đóng ở đâu thì trọng tâm cuộc đời, đặc biệt hậu vận, dồn về đó."</i>
      </p>
      <ul v-if="thanCu.y_nghia?.length" class="tcb-list">
        <li v-for="(y, i) in thanCu.y_nghia" :key="i" class="tcb-item">
          <p class="tcb-text">{{ y.text }}</p>
          <span class="tcb-src">— nguồn: {{ y.source }}</span>
        </li>
      </ul>
      <p v-else class="tcb-empty">
        Thư viện chưa có nguồn đã duyệt cho vị trí này — sẽ bổ sung khi đọc thêm sách. (Không suy diễn.)
      </p>
    </template>

    <!-- Trục Mệnh → Thân (tiên/hậu thiên) -->
    <p v-if="thanCu?.menh_than_axis" class="tcb-axis">
      <b>Mệnh → Thân:</b> {{ thanCu.menh_than_axis.text }}
      <span class="tcb-src">— nguồn: {{ thanCu.menh_than_axis.source }}</span>
    </p>
  </section>
</template>

<style scoped>
/* Thân cư — trọng tâm & hậu vận (grounded, có nguồn) */
.than-cu-block {
  margin: 18px 0;
  padding: 16px 18px;
  background: linear-gradient(180deg, var(--read-cite-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.tcb-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.tcb-head h4 { margin: 0; color: var(--read-han); font-size: 14px; }
.tcb-dong { font-size: 11.5px; color: var(--read-green); font-weight: 600; }
.tcb-intro { margin: 0 0 12px; font-size: 13px; color: var(--read-text-soft); line-height: 1.55; }
.tcb-cuc { margin: 0 0 12px; padding: 8px 10px; font-size: 13px; line-height: 1.5;
  color: var(--read-text); background: var(--read-cite-bg);
  border-radius: 6px; border-left: 2px solid var(--read-rule); }
.tcb-cuc b { color: var(--read-han); }
.tcb-srcinline { cursor: help; color: var(--read-text-faint); font-size: 11px; margin-left: 4px; }
.tcb-axis { margin: 12px 0 0; padding-top: 10px; font-size: 12.5px; line-height: 1.55;
  color: var(--read-text-soft); border-top: 1px dashed var(--read-border); }
.tcb-axis b { color: var(--read-jade-soft); }
.tcb-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 12px; }
.tcb-item { padding-left: 12px; border-left: 2px solid var(--read-rule); }
.tcb-text { margin: 0 0 4px; font-size: 13.5px; line-height: 1.6; color: var(--read-text); }
.tcb-src { font-size: 11px; color: var(--read-text-dim); font-style: italic; }
.tcb-empty { margin: 0; font-size: 12.5px; color: var(--read-text-dim); font-style: italic; }
</style>
