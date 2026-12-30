<script setup>
// Vòng tháng: Mặt trăng đi quanh Trái đất. Mỗi tháng âm lịch là một tuần trăng, mồng Một là ngày trăng non.
import { computed } from "vue";

import { MAU, diem, docSo, duongTrang, tenNgayAm } from "./logic.js";

const props = defineProps({
  matTrang: { type: Object, required: true },
});

const CX = 200;
const CY = 190;
const R = 132;

const ngay = computed(() => {
  const n = props.matTrang.so_ngay_thang;
  return Array.from({ length: n }, (_, i) => {
    const so = i + 1;
    const a = (i / n) * 360;
    const p = diem(a, R, CX, CY);
    const homNay = so === props.matTrang.ngay_am;
    // Ngày đang xem thì vẽ theo góc đo thật; các ngày khác vẽ ước chừng theo thứ tự trong tháng.
    const goc = homNay ? props.matTrang.goc_voi_mat_troi : ((so - 0.5) / n) * 360;
    const r = homNay ? 13 : 8.5;
    return { so, x: p.x, y: p.y, r, homNay, sang: duongTrang(goc, r, p.x, p.y), nhan: diem(a, R + (homNay ? 30 : 23), CX, CY) };
  });
});

// Ngày đang xem đã có vành sáng và dòng chữ giữa hình; trên vòng chỉ ghi hai mốc mồng Một và rằm.
const coNhan = (so) => so === 1 || so === 15;
const trangLon = computed(() => duongTrang(props.matTrang.goc_voi_mat_troi, 56, CX, CY - 6));
const moTa = computed(
  () =>
    `Vòng tháng. Hôm nay ${tenNgayAm(props.matTrang.ngay_am)} âm lịch, ${props.matTrang.ten_pha.toLowerCase()}, ` +
    `sáng ${docSo(props.matTrang.phan_sang * 100, 0)} phần trăm. Tháng này có ${props.matTrang.so_ngay_thang} ngày.`,
);
</script>

<template>
  <svg class="vong" viewBox="0 0 400 388" role="img" :aria-label="moTa">
    <defs>
      <radialGradient id="vt-quang" cx="50%" cy="50%" r="50%">
        <stop offset="55%" :stop-color="MAU.matTrang" stop-opacity="0.22" />
        <stop offset="100%" :stop-color="MAU.matTrang" stop-opacity="0" />
      </radialGradient>
    </defs>

    <circle :cx="CX" :cy="CY" :r="R" class="duong-di" />

    <g v-for="d in ngay" :key="d.so">
      <circle v-if="d.homNay" :cx="d.x" :cy="d.y" :r="d.r + 5" class="vanh-hom-nay" />
      <circle :cx="d.x" :cy="d.y" :r="d.r" class="toi" />
      <path :d="d.sang" :class="['sang', { 'hom-nay': d.homNay }]" />
      <text v-if="coNhan(d.so)" :x="d.nhan.x" :y="d.nhan.y + 4" text-anchor="middle" :class="['so', { 'hom-nay': d.homNay }]">
        {{ d.so === 15 ? "rằm" : "mồng 1" }}
      </text>
    </g>

    <circle :cx="CX" :cy="CY - 6" r="92" fill="url(#vt-quang)" />
    <circle :cx="CX" :cy="CY - 6" r="56" class="toi lon" />
    <path :d="trangLon" class="sang lon" />
    <text :x="CX" :y="CY + 72" text-anchor="middle" class="tam-nho">
      hôm nay {{ tenNgayAm(matTrang.ngay_am) }}, sáng {{ docSo(matTrang.phan_sang * 100, 0) }}%
    </text>
  </svg>
</template>

<style scoped>
.vong {
  width: 100%;
  height: auto;
  display: block;
}
.duong-di {
  fill: none;
  stroke: rgba(185, 205, 240, 0.14);
  stroke-width: 1;
  stroke-dasharray: 2 5;
}
.toi {
  fill: #18222e;
  stroke: rgba(185, 205, 240, 0.22);
  stroke-width: 0.8;
}
.toi.lon {
  fill: #121a24;
  stroke: rgba(185, 205, 240, 0.3);
}
.sang {
  fill: rgba(214, 224, 242, 0.62);
}
.sang.hom-nay,
.sang.lon {
  fill: #eef2fb;
}
.vanh-hom-nay {
  fill: none;
  stroke: #b9cdf0;
  stroke-width: 1.6;
}
.so {
  fill: var(--text-muted);
  font-size: 13px;
}
.so.hom-nay {
  fill: #dbe6fb;
  font-weight: 700;
}
.tam-nho {
  fill: #dbe6fb;
  font-size: 13.5px;
  font-weight: 600;
}
:global(html[data-reading="paper"]) .tam-nho,
:global(html[data-reading="paper"]) .so.hom-nay {
  fill: #263f61;
}
</style>
