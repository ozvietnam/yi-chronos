<script setup>
// Vẽ một quẻ sáu hào từ dữ liệu. `hao` đọc từ dưới lên, 1 là hào dương (vạch liền), 0 là hào âm (vạch đứt).
import { computed } from "vue";

const props = defineProps({
  hao: { type: Array, required: true },
  rong: { type: Number, default: 34 },
  mau: { type: String, default: "currentColor" },
  dong: { type: Number, default: 0 }, // hào động (1 đến 6), 0 là không đánh dấu
  ten: { type: String, default: "" },
});

const cao = computed(() => props.rong * 0.92);
const vach = computed(() => {
  const buoc = cao.value / 6;
  const day = buoc * 0.52;
  return props.hao.map((duong, i) => ({
    y: cao.value - (i + 1) * buoc + (buoc - day) / 2,
    day,
    duong: !!duong,
    dong: props.dong === i + 1,
  }));
});
const moTa = computed(() => {
  const chu = props.hao.map((h) => (h ? "dương" : "âm")).join(", ");
  return `${props.ten ? `Quẻ ${props.ten}: ` : ""}sáu hào từ dưới lên là ${chu}`;
});
</script>

<template>
  <svg class="que-hinh" :width="rong" :height="cao" :viewBox="`0 0 ${rong} ${cao}`" role="img" :aria-label="moTa">
    <g v-for="(v, i) in vach" :key="i" :fill="v.dong ? '#ff9080' : mau">
      <rect v-if="v.duong" x="0" :y="v.y" :width="rong" :height="v.day" :rx="v.day / 3" />
      <template v-else>
        <rect x="0" :y="v.y" :width="rong * 0.42" :height="v.day" :rx="v.day / 3" />
        <rect :x="rong * 0.58" :y="v.y" :width="rong * 0.42" :height="v.day" :rx="v.day / 3" />
      </template>
    </g>
  </svg>
</template>

<style scoped>
.que-hinh {
  display: block;
  flex: none;
}
</style>
