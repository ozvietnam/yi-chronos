<script setup>
// Vòng năm: Trái đất đi quanh Mặt trời. Hai mươi bốn tiết khí là hai mươi bốn chặng 15° của Mặt trời.
// Vòng trong là mười hai quẻ ứng mười hai tháng âm lịch (nguyên bản Chu Dịch phạm vi công cộng).
import { computed } from "vue";

import { MAU, cung, diem, docSo, docSoNgay, gocVongNam, kinhDoCuaThangAm, oVong } from "./logic.js";

const props = defineProps({
  matTroi: { type: Object, required: true },
  tiet: { type: Array, required: true }, // [{ten, kinh_do}] đủ 24
  que: { type: Array, required: true }, // [{thang_am, ten, hao}] đủ 12
  thangAm: { type: Number, required: true },
});

const CX = 200;
const CY = 190;
const R_NGOAI = 132;
const R_TRONG = 111;
const R_QUE = 83;

const o = computed(() =>
  props.tiet.map((t) => {
    const a = gocVongNam(t.kinh_do);
    const dangChay = t.kinh_do === props.matTroi.tiet_khi.kinh_do;
    return {
      ten: t.ten,
      d: oVong(a, a + 15, R_NGOAI, R_TRONG, CX, CY),
      dangChay,
      dauThang: t.kinh_do % 30 === 15, // mười hai "tiết" mở đầu tháng can chi
      vach: [diem(a, R_TRONG - (t.kinh_do % 30 === 15 ? 7 : 0), CX, CY), diem(a, R_NGOAI, CX, CY)],
    };
  }),
);

const NHAN = [
  { kinhDo: 90, chu: "Hạ chí", phu: "ngày dài nhất" },
  { kinhDo: 180, chu: "Thu phân", phu: "" },
  { kinhDo: 270, chu: "Đông chí", phu: "ngày ngắn nhất" },
  { kinhDo: 0, chu: "Xuân phân", phu: "" },
  { kinhDo: 45, chu: "Lập hạ", phu: "" },
  { kinhDo: 135, chu: "Lập thu", phu: "" },
  { kinhDo: 225, chu: "Lập đông", phu: "" },
  { kinhDo: 315, chu: "Lập xuân", phu: "" },
];
const nhan = computed(() =>
  NHAN.map((n) => {
    const a = gocVongNam(n.kinhDo);
    const p = diem(a, R_NGOAI + 14, CX, CY);
    const neo = a === 0 || a === 180 ? "middle" : a < 180 ? "start" : "end";
    const dy = a === 0 ? (n.phu ? -18 : -2) : a === 180 ? 14 : 5;
    return { ...n, x: p.x, y: p.y + dy, neo, chinh: n.kinhDo % 90 === 0 };
  }),
);

const matTroiO = computed(() => diem(gocVongNam(props.matTroi.kinh_do), (R_NGOAI + R_TRONG) / 2, CX, CY));
const tia = computed(() =>
  Array.from({ length: 8 }, (_, i) => {
    const a = i * 45;
    return [diem(a, 11, matTroiO.value.x, matTroiO.value.y), diem(a, 15, matTroiO.value.x, matTroiO.value.y)];
  }),
);
const daDi = computed(() => cung(gocVongNam(props.matTroi.tiet_khi.kinh_do), gocVongNam(props.matTroi.kinh_do), R_NGOAI + 3, CX, CY));

const RONG_QUE = 17;
const queO = computed(() =>
  props.que.map((q) => {
    const p = diem(gocVongNam(kinhDoCuaThangAm(q.thang_am)), R_QUE, CX, CY);
    const buoc = 3.1;
    return {
      ...q,
      x: p.x - RONG_QUE / 2,
      y: p.y - (buoc * 6) / 2,
      hienTai: q.thang_am === props.thangAm,
      vach: q.hao.map((duong, i) => ({ y: (5 - i) * buoc, duong: !!duong })),
    };
  }),
);

const moTa = computed(
  () =>
    `Vòng năm. Mặt trời đang ở ${docSo(props.matTroi.kinh_do)} độ, thuộc tiết ${props.matTroi.tiet_khi.ten}. ` +
    `Còn ${docSoNgay(props.matTroi.tiet_ke.con_ngay)} nữa sang tiết ${props.matTroi.tiet_ke.ten}.`,
);
</script>

<template>
  <svg class="vong" viewBox="-22 0 444 388" role="img" :aria-label="moTa">
    <defs>
      <radialGradient id="vn-quang" cx="50%" cy="50%" r="50%">
        <stop offset="0%" :stop-color="MAU.matTroi" stop-opacity="0.9" />
        <stop offset="100%" :stop-color="MAU.matTroi" stop-opacity="0" />
      </radialGradient>
    </defs>

    <path v-for="x in o" :key="x.ten" :d="x.d" class="o" :class="{ 'dang-chay': x.dangChay }" />
    <line
      v-for="x in o" :key="`v-${x.ten}`"
      :x1="x.vach[0].x" :y1="x.vach[0].y" :x2="x.vach[1].x" :y2="x.vach[1].y"
      class="vach" :class="{ 'dau-thang': x.dauThang }"
    />
    <path :d="daDi" class="da-di" />

    <g v-for="n in nhan" :key="n.chu" :class="['nhan', { chinh: n.chinh }]">
      <text :x="n.x" :y="n.y" :text-anchor="n.neo">{{ n.chu }}</text>
      <text v-if="n.phu" :x="n.x" :y="n.y + 15" :text-anchor="n.neo" class="phu">{{ n.phu }}</text>
    </g>

    <g v-for="q in queO" :key="q.thang_am" :transform="`translate(${q.x.toFixed(1)} ${q.y.toFixed(1)})`" :class="['que', { 'hien-tai': q.hienTai }]">
      <template v-for="(v, i) in q.vach" :key="i">
        <rect v-if="v.duong" x="0" :y="v.y" :width="RONG_QUE" height="1.9" rx="0.6" />
        <template v-else>
          <rect x="0" :y="v.y" :width="RONG_QUE * 0.42" height="1.9" rx="0.6" />
          <rect :x="RONG_QUE * 0.58" :y="v.y" :width="RONG_QUE * 0.42" height="1.9" rx="0.6" />
        </template>
      </template>
    </g>

    <circle :cx="matTroiO.x" :cy="matTroiO.y" r="22" fill="url(#vn-quang)" />
    <line v-for="(t, i) in tia" :key="i" :x1="t[0].x" :y1="t[0].y" :x2="t[1].x" :y2="t[1].y" class="tia" />
    <circle :cx="matTroiO.x" :cy="matTroiO.y" r="7.5" :fill="MAU.matTroi" />

    <text :x="CX" :y="CY - 17" text-anchor="middle" class="tam-nho">tiết</text>
    <text :x="CX" :y="CY + 10" text-anchor="middle" class="tam-lon">{{ matTroi.tiet_khi.ten }}</text>
    <text :x="CX" :y="CY + 32" text-anchor="middle" class="tam-nho">Mặt trời ở {{ docSo(matTroi.kinh_do) }}°</text>
  </svg>
</template>

<style scoped>
.vong {
  width: 100%;
  height: auto;
  display: block;
}
.o {
  fill: rgba(255, 255, 255, 0.035);
  stroke: none;
}
.o.dang-chay {
  fill: rgba(232, 201, 90, 0.32);
}
.vach {
  stroke: rgba(255, 255, 255, 0.16);
  stroke-width: 1;
}
.vach.dau-thang {
  stroke: rgba(232, 201, 90, 0.55);
  stroke-width: 1.4;
}
.da-di {
  fill: none;
  stroke: #e8c95a;
  stroke-width: 2.5;
  stroke-linecap: round;
}
.nhan text {
  fill: var(--text-muted);
  font-size: 13px;
}
.nhan.chinh text {
  fill: var(--text-secondary);
  font-size: 15px;
  font-weight: 600;
}
.nhan.chinh .phu {
  fill: var(--text-muted);
  font-size: 12.5px;
  font-weight: 400;
}
.que rect {
  fill: rgba(230, 238, 245, 0.34);
}
.que.hien-tai rect {
  fill: #e8c95a;
}
.tia {
  stroke: #e8c95a;
  stroke-width: 1.4;
  stroke-linecap: round;
}
.tam-lon {
  fill: var(--accent-gold-soft);
  font-size: 26px;
  font-weight: 700;
}
.tam-nho {
  fill: var(--text-secondary);
  font-size: 13.5px;
}
</style>
