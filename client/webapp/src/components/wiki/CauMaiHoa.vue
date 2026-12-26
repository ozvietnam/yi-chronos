<script setup>
// Vài câu của sách Mai Hoa: bản dịch lời nay, chạm vào số trang thì thấy chữ Hán. Máy chủ đã lọc theo quẻ, đây chỉ trình bày.
defineProps({ cau: { type: Array, default: () => [] } });
const phanTram = (x) => (x >= 10 ? x.toFixed(0) : String(x).replace(".", ",")) + "%";
</script>

<template>
  <ul v-if="cau.length" class="cmh">
    <li v-for="c in cau" :key="c.ma">
      {{ c.nghia }}
      <details>
        <summary>tr. {{ c.trang }}</summary>
        <span class="han">{{ c.han }}</span>
        <small v-if="c.ti_le"> Câu này gặp ở chừng {{ phanTram(c.ti_le) }} số quẻ.</small>
      </details>
    </li>
  </ul>
</template>

<style scoped>
.cmh { margin: 0.4em 0 0.8em; padding-left: 1.15em; }
.cmh li { margin: 0.45em 0; }
.cmh details { display: inline; font-size: 0.88em; color: var(--read-text-dim); }
.cmh details[open] { display: block; padding: 0.3em 0 0.2em; }
.cmh summary { display: inline; cursor: pointer; list-style: none; padding: 0.35em 0.2em; text-decoration: underline dotted; text-underline-offset: 3px; }
.cmh summary::-webkit-details-marker { display: none; }
</style>
