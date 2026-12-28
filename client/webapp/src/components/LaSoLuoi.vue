<script setup>
/** Lá số gọn: 12 cung xếp quanh ô giữa theo đúng vị trí trên lá số giấy. Bấm một ô để đọc cung ấy. */
import { computed } from "vue";

const props = defineProps({ cung: { type: Array, default: () => [] }, than: { type: String, default: "" }, ten: { type: String, default: "" }, sinh: { type: String, default: "" } });
defineEmits(["chon"]);
// Mã chi theo máy chủ (engine/tu_vi/viet_names.py): ty = Tý, ti = Tỵ. Từng ghi ngược, hai cung đổi chỗ ở mọi lá.
const O = { ti: [1, 1], ngo: [1, 2], mui: [1, 3], than: [1, 4], dau: [2, 4], tuat: [3, 4], hoi: [4, 4], ty: [4, 3], suu: [4, 2], dan: [4, 1], mao: [3, 1], thin: [2, 1] };
const CHI = { ti: "Tỵ", ngo: "Ngọ", mui: "Mùi", than: "Thân", dau: "Dậu", tuat: "Tuất", hoi: "Hợi", ty: "Tý", suu: "Sửu", dan: "Dần", mao: "Mão", thin: "Thìn" };
const o = computed(() => props.cung.filter((c) => O[c.chi]).map((c) => ({ ...c, dat: { gridRow: O[c.chi][0], gridColumn: O[c.chi][1] } })));
</script>

<template>
  <div class="lsl" role="group" aria-label="Lá số mười hai cung">
    <button v-for="c in o" :key="c.cung" type="button" class="lsl-o" :class="{ menh: c.cung === 'menh' }" :style="c.dat"
            :aria-label="`Đọc cung ${c.ten}: ${c.sao.join(', ') || 'không có sao chính'}`" @click="$emit('chon', c.cung)">
      <span class="lsl-ten">{{ c.ten }}<em v-if="c.chi === than"> · Thân</em></span>
      <span class="lsl-sao"><span v-for="s in c.muon_sao ? [] : c.sao" :key="s">{{ s }}</span><i v-if="c.muon_sao || !c.sao.length">trống</i></span>
      <span class="lsl-chi">{{ CHI[c.chi] }}</span>
    </button>
    <div class="lsl-giua">
      <b>{{ ten }}</b>
      <span>{{ sinh }}</span>
      <small>Bấm một ô để đọc</small>
    </div>
  </div>
</template>

<style scoped>
.lsl { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); grid-template-rows: repeat(4, minmax(96px, auto)); gap: 6px; }
.lsl-o { display: flex; flex-direction: column; align-items: flex-start; gap: 5px; min-width: 0; padding: 10px 9px; text-align: left; font: inherit; cursor: pointer;
  color: var(--read-text); background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px;
  transition: background-color 160ms var(--ease-out-quart), border-color 160ms var(--ease-out-quart), transform 140ms var(--ease-spring); }
.lsl-o:hover, .lsl-o:focus-visible { border-color: var(--read-rule); background: var(--read-surface-elevated); outline: none; box-shadow: 0 0 0 1px var(--read-rule); }
.lsl-o:active { transform: scale(0.98); }
.lsl-o.menh { border: 1.5px solid var(--read-rule); background: linear-gradient(160deg, var(--read-cite-bg), var(--read-surface-elevated)); box-shadow: inset 3px 0 0 var(--read-vermilion); }
.lsl-ten { font-family: var(--font-display); font-size: 0.9rem; font-weight: 700; color: var(--read-heading); line-height: 1.25; }
.lsl-ten em { font-style: normal; color: var(--read-vermilion-text); }
.lsl-sao { display: flex; flex-direction: column; font-size: 0.875rem; line-height: 1.38; color: var(--read-text-soft); }
.lsl-sao i { font-style: normal; color: var(--read-text-faint); }
.lsl-chi { margin-top: auto; font-size: 0.78rem; font-weight: 600; color: var(--read-han); font-variant-numeric: tabular-nums; }
.lsl-giua { grid-row: 2 / 4; grid-column: 2 / 4; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; padding: 14px; text-align: center;
  border: 1px solid var(--read-border); border-radius: 10px; background: radial-gradient(circle, var(--read-cite-bg), transparent 72%);
  color: var(--read-text-dim); min-width: 0; font-size: 0.875rem; }
.lsl-giua b { font-family: var(--font-display); font-size: 1.35rem; font-weight: 800; color: var(--read-heading); overflow-wrap: anywhere; }
@media (min-width: 760px) { .lsl { grid-template-rows: repeat(4, minmax(112px, auto)); gap: 8px; } .lsl-o { padding: 12px; } .lsl-ten { font-size: 0.96rem; } .lsl-sao { font-size: 0.9375rem; } }
@media (prefers-reduced-motion: reduce) { .lsl-o { transition: none; } .lsl-o:active { transform: none; } }
</style>
