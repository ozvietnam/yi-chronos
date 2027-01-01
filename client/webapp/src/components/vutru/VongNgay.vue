<script setup>
// Vòng ngày: Trái đất tự quay. Một vòng chia làm mười hai giờ địa chi, mỗi giờ hai tiếng đồng hồ.
// Giữa trưa ở đỉnh, nửa đêm ở đáy, cùng lối xếp với vòng năm (Hạ chí trên, Đông chí dưới).
import { computed } from "vue";

import { MAU, cung, diem, docGio, gioThapPhan, gocVongNgay, oVong } from "./logic.js";

const props = defineProps({
  traiDat: { type: Object, required: true },
  matTroi: { type: Object, required: true },
  gio: { type: Number, required: true }, // giờ đồng hồ lúc đang xem, dạng thập phân (22.5 là 22 giờ 30)
});

const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
const CX = 200;
const CY = 190;
const R_NGOAI = 134;
const R_TRONG = 100;
const R_SANG = 90;

const o = computed(() =>
  CHI.map((ten, i) => {
    const a = gocVongNgay(i * 2 - 1);
    const giua = diem(a + 15, (R_NGOAI + R_TRONG) / 2, CX, CY);
    return { ten, d: oVong(a, a + 30, R_NGOAI, R_TRONG, CX, CY), x: giua.x, y: giua.y, hienTai: ten === props.traiDat.gio_chi };
  }),
);
// Vẽ ô hiện tại sau cùng để cả 2 cạnh xuyên tâm xanh ngọc không bị ô kế tiếp (i+1) đè mất (P3 #1722).
const oSapXep = computed(() => [...o.value].sort((a, b) => Number(a.hienTai) - Number(b.hienTai)));

const MOC_GIO = [
  { gio: 12, chu: "12 giờ trưa" },
  { gio: 18, chu: "18 giờ" },
  { gio: 0, chu: "nửa đêm" },
  { gio: 6, chu: "6 giờ" },
];
const mocGio = computed(() =>
  MOC_GIO.map((m) => {
    const a = gocVongNgay(m.gio);
    const p = diem(a, R_NGOAI + 14, CX, CY);
    return { ...m, x: p.x, y: p.y + (a === 0 ? -2 : a === 180 ? 13 : 5), neo: a === 0 || a === 180 ? "middle" : a < 180 ? "start" : "end" };
  }),
);

const moc = computed(() => gioThapPhan(props.matTroi.moc));
const lan = computed(() => gioThapPhan(props.matTroi.lan));
const banNgay = computed(() => (moc.value == null || lan.value == null ? "" : cung(gocVongNgay(moc.value), gocVongNgay(lan.value), R_SANG, CX, CY)));
const banDem = computed(() => (moc.value == null || lan.value == null ? "" : cung(gocVongNgay(lan.value), gocVongNgay(moc.value), R_SANG, CX, CY)));
const diemMoc = computed(() => (moc.value == null ? null : diem(gocVongNgay(moc.value), R_SANG, CX, CY)));
const diemLan = computed(() => (lan.value == null ? null : diem(gocVongNgay(lan.value), R_SANG, CX, CY)));

const dangSang = computed(() => moc.value != null && lan.value != null && props.gio >= moc.value && props.gio < lan.value);
const kim = computed(() => diem(gocVongNgay(props.gio), R_SANG, CX, CY));

const hai = (n) => String(n).padStart(2, "0");
const khoangGio = computed(() => `${hai(props.traiDat.tu_gio)}:00 đến ${hai(props.traiDat.den_gio)}:00`);
const moTa = computed(
  () =>
    `Vòng ngày. Đang là giờ ${props.traiDat.gio_chi}, từ ${khoangGio.value}. ` +
    `Mặt trời mọc lúc ${docGio(props.matTroi.moc)}, lặn lúc ${docGio(props.matTroi.lan)}.`,
);
</script>

<template>
  <svg class="vong" viewBox="-10 0 420 392" role="img" :aria-label="moTa">
    <path v-for="x in oSapXep" :key="x.ten" :d="x.d" :class="['o', { 'hien-tai': x.hienTai }]" />
    <text v-for="x in o" :key="`t-${x.ten}`" :x="x.x" :y="x.y + 4.5" text-anchor="middle" :class="['chi', { 'hien-tai': x.hienTai }]">{{ x.ten }}</text>

    <text v-for="m in mocGio" :key="m.gio" :x="m.x" :y="m.y" :text-anchor="m.neo" class="moc-gio">{{ m.chu }}</text>

    <path v-if="banDem" :d="banDem" class="dem" />
    <path v-if="banNgay" :d="banNgay" class="ngay" />
    <circle v-if="diemMoc" :cx="diemMoc.x" :cy="diemMoc.y" r="3.6" class="moc-lan" />
    <circle v-if="diemLan" :cx="diemLan.x" :cy="diemLan.y" r="3.6" class="moc-lan" />

    <line :x1="CX" :y1="CY" :x2="kim.x" :y2="kim.y" class="kim" />
    <circle :cx="kim.x" :cy="kim.y" r="7" :fill="dangSang ? MAU.matTroi : MAU.matTrang" class="dau-kim" />

    <text :x="CX" :y="CY - 17" text-anchor="middle" class="tam-nho">giờ</text>
    <text :x="CX" :y="CY + 10" text-anchor="middle" class="tam-lon">{{ traiDat.gio_chi }}</text>
    <text :x="CX" :y="CY + 32" text-anchor="middle" class="tam-nho">{{ khoangGio }}</text>

    <g v-if="banNgay" class="chu-giai">
      <line :x1="CX - 118" :y1="378" :x2="CX - 96" :y2="378" />
      <text :x="CX - 88" :y="382">ban ngày: mọc {{ docGio(matTroi.moc) }}, lặn {{ docGio(matTroi.lan) }}</text>
    </g>
  </svg>
</template>

<style scoped>
.vong {
  width: 100%;
  height: auto;
  display: block;
}
.o {
  fill: var(--read-overlay-subtle);
  stroke: var(--read-border);
  stroke-width: 1.5;
}
.o.hien-tai {
  fill: color-mix(in srgb, var(--read-jade) 24%, transparent);
  stroke: var(--read-jade);
}
.chi {
  fill: var(--read-text-soft);
  font-size: 13.5px;
}
.chi.hien-tai {
  fill: var(--read-heading);
  font-weight: 700;
  font-size: 15px;
}
.moc-gio {
  fill: var(--read-text-dim);
  font-size: 12.5px;
}
.dem {
  fill: none;
  stroke: var(--read-text-dim);
  stroke-opacity: 0.65;
  stroke-width: 5;
}
.ngay {
  fill: none;
  stroke: var(--read-han);
  stroke-width: 5;
  stroke-linecap: round;
}
.moc-lan {
  fill: var(--read-han);
  stroke: var(--read-bg);
  stroke-width: 1.5;
}
.chu-giai line {
  stroke: var(--read-han);
  stroke-width: 5;
  stroke-linecap: round;
}
.chu-giai text {
  fill: var(--read-text-soft);
  font-size: 12.5px;
}
.kim {
  stroke: var(--read-jade);
  stroke-width: 1.4;
  stroke-dasharray: 2 4;
}
.dau-kim {
  stroke: var(--read-heading);
  stroke-width: 2;
}
.tam-lon {
  fill: var(--read-heading);
  font-size: 26px;
  font-weight: 700;
}
.tam-nho {
  fill: var(--read-text-soft);
  font-size: 13.5px;
}
</style>
