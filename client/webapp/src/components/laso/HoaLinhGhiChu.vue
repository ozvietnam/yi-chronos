<script setup>
/** Một dòng dưới lá số: hai sao Hỏa Tinh, Linh Tinh an theo sách nào, sách khác đặt ở đâu (ADR-0025). */
import { computed } from "vue";

const props = defineProps({ cacLoi: { type: Array, default: () => [] } });
const dung = computed(() => props.cacLoi.find((l) => l.dang_dung));
const khac = computed(() => props.cacLoi.filter((l) => !l.dang_dung));
const trung = (l) => l.hoa === dung.value.hoa && l.linh === dung.value.linh;
</script>

<template>
  <details v-if="dung" class="hl">
    <summary>Hỏa Tinh, Linh Tinh: lá này an theo {{ dung.ten }}, sách khác có chỗ đặt khác</summary>
    <p>{{ dung.ten }}: Hỏa ở {{ dung.hoa }}, Linh ở {{ dung.linh }}. Cách an: {{ dung.phep }}. Nguồn: {{ dung.nguon }}.</p>
    <p v-for="l in khac" :key="l.ten">
      {{ l.ten }}: <template v-if="trung(l)">cũng ở hai cung ấy</template><template v-else>Hỏa ở {{ l.hoa }}, Linh ở {{ l.linh }}</template>.
      Cách an: {{ l.phep }}. Nguồn: {{ l.nguon }}.
    </p>
  </details>
</template>

<style scoped>
.hl {
  margin: 14px 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.6;
  color: var(--read-text-dim);
}
.hl summary { cursor: pointer; }
.hl p { margin: 4px 0 0; }
</style>
