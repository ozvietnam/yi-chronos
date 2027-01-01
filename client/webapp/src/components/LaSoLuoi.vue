<script setup>
/** Lá số gọn: 12 cung xếp quanh ô giữa theo đúng vị trí trên lá số giấy. Bấm một ô để đọc cung ấy. */
import { computed } from "vue";

const props = defineProps({ cung: { type: Array, default: () => [] }, than: { type: String, default: "" }, ten: { type: String, default: "" }, sinh: { type: String, default: "" } });
defineEmits(["chon"]);
// Mã chi theo máy chủ (engine/tu_vi/viet_names.py): ty = Tý, ti = Tỵ. Từng ghi ngược, hai cung đổi chỗ ở mọi lá.
const O = { ti: [1, 1], ngo: [1, 2], mui: [1, 3], than: [1, 4], dau: [2, 4], tuat: [3, 4], hoi: [4, 4], ty: [4, 3], suu: [4, 2], dan: [4, 1], mao: [3, 1], thin: [2, 1] };
const CHI = { ti: "Tỵ", ngo: "Ngọ", mui: "Mùi", than: "Thân", dau: "Dậu", tuat: "Tuất", hoi: "Hợi", ty: "Tý", suu: "Sửu", dan: "Dần", mao: "Mão", thin: "Thìn" };
const tenCung = (ten) => String(ten ?? "").replaceAll("Nô Bộc", "Cộng sự");
const o = computed(() => props.cung.filter((c) => O[c.chi]).map((c) => ({ ...c, tenHien: tenCung(c.ten), dat: { gridRow: O[c.chi][0], gridColumn: O[c.chi][1] } })));
</script>

<template>
  <div class="lsl" role="group" aria-label="Lá số mười hai cung">
    <button v-for="c in o" :key="c.cung" type="button" class="lsl-o" :class="{ menh: c.cung === 'menh' }" :style="c.dat"
            :aria-label="`Đọc cung ${c.tenHien}: ${c.sao.join(', ') || 'không có sao chính'}`" @click="$emit('chon', c.cung)">
      <span class="lsl-ten">{{ c.tenHien }}<em v-if="c.chi === than"> · Thân</em></span>
      <span class="lsl-sao"><span v-for="s in c.muon_sao ? [] : c.sao" :key="s">{{ s }}</span><i v-if="c.muon_sao || !c.sao.length">trống</i></span>
      <span class="lsl-chi">{{ CHI[c.chi] }}</span>
    </button>
    <div class="lsl-giua">
      <svg class="lsl-giua-bg" viewBox="0 0 240 160" aria-hidden="true" focusable="false" preserveAspectRatio="xMidYMid slice">
        <line x1="0" y1="0" x2="240" y2="160" stroke="currentColor" stroke-width="0.6" />
        <line x1="240" y1="0" x2="0" y2="160" stroke="currentColor" stroke-width="0.6" />
        <circle cx="120" cy="80" r="62" fill="none" stroke="currentColor" stroke-width="0.8" />
        <circle cx="120" cy="80" r="44" fill="none" stroke="currentColor" stroke-width="0.6" stroke-dasharray="3 4" />
      </svg>
      <div class="lsl-giua-nd">
        <b>{{ ten }}</b>
        <span>{{ sinh }}</span>
        <small>Bấm một ô để đọc</small>
      </div>
    </div>
  </div>
</template>

<style scoped>
.lsl {
  position: relative;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  grid-template-rows: repeat(4, minmax(100px, auto));
  gap: 1px;
  padding: 0;
  background: var(--read-border-strong);
  border: 1.5px solid var(--read-border-strong);
  border-radius: 2px;
  outline: 1px solid var(--read-border-strong);
  outline-offset: 4px;
  margin: 5px;
  box-shadow: var(--read-shadow-card);
}
.lsl-o {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 5px;
  min-width: 0;
  padding: 11px 10px;
  text-align: left;
  font: inherit;
  cursor: pointer;
  color: var(--read-text);
  background: var(--read-surface);
  border: 0;
  border-radius: 0;
  transition: background-color 160ms var(--ease-out-quart), box-shadow 160ms var(--ease-out-quart);
}
.lsl-o:hover,
.lsl-o:focus-visible {
  background: var(--read-surface-elevated);
  outline: none;
  box-shadow: inset 0 0 0 1.5px var(--read-rule);
  z-index: 1;
}
.lsl-o.menh {
  background: linear-gradient(160deg, var(--read-vermilion-soft) 0%, var(--read-cite-bg) 42%, var(--read-surface-elevated) 100%);
  box-shadow: inset 3px 0 0 var(--read-vermilion);
}
.lsl-o.menh::after {
  content: "命";
  position: absolute;
  top: 7px;
  right: 8px;
  display: inline-grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border: 1px solid var(--read-vermilion);
  border-radius: 2px;
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-family: var(--font-display);
  font-size: 0.72rem;
  font-weight: 800;
  line-height: 1;
  pointer-events: none;
}
.lsl-o.menh:hover,
.lsl-o.menh:focus-visible {
  box-shadow: inset 3px 0 0 var(--read-vermilion), inset 0 0 0 1.5px var(--read-vermilion);
}
.lsl-o.menh .lsl-ten {
  padding-right: 20px;
}
.lsl-ten {
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--read-heading);
  line-height: 1.25;
  overflow-wrap: normal;
  word-break: normal;
  hyphens: none;
}
.lsl-ten em {
  font-style: normal;
  color: var(--read-vermilion-text);
  white-space: nowrap;
}
.lsl-sao {
  display: flex;
  flex-direction: column;
  font-size: 0.875rem;
  line-height: 1.38;
  color: var(--read-text-soft);
  overflow-wrap: normal;
  word-break: normal;
  hyphens: none;
}
.lsl-sao i {
  font-style: normal;
  color: var(--read-text-faint);
}
.lsl-chi {
  margin-top: auto;
  font-family: var(--font-display);
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-han);
  font-variant-numeric: tabular-nums;
  overflow-wrap: normal;
  word-break: normal;
  hyphens: none;
}
.lsl-giua {
  position: relative;
  grid-row: 2 / 4;
  grid-column: 2 / 4;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  text-align: center;
  overflow: hidden;
  border: 0;
  border-radius: 0;
  background: radial-gradient(circle, var(--read-cite-bg) 0%, var(--read-bg-soft) 72%);
  color: var(--read-text-dim);
  min-width: 0;
  font-size: 0.875rem;
}
.lsl-giua-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  color: var(--read-han);
  opacity: 0.2;
  pointer-events: none;
}
.lsl-giua-nd {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}
.lsl-giua b {
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  letter-spacing: -0.01em;
  color: var(--read-heading);
  overflow-wrap: break-word;
  word-break: normal;
  hyphens: none;
}
.lsl-giua small {
  font-family: var(--font-display);
  font-style: italic;
  color: var(--read-text-dim);
}
@media (max-width: 480px) {
  .lsl {
    margin: 4px 0;
    outline-offset: 2px;
    grid-template-rows: repeat(4, minmax(84px, auto));
  }
  .lsl-o {
    padding: 7px 5px;
    gap: 3px;
  }
  .lsl-o.menh::after {
    top: 4px;
    right: 4px;
    width: 15px;
    height: 15px;
    font-size: 0.58rem;
  }
  .lsl-o.menh .lsl-ten {
    padding-right: 16px;
  }
  .lsl-ten {
    font-size: 0.7rem;
    line-height: 1.2;
  }
  .lsl-sao {
    font-size: 0.68rem;
    line-height: 1.28;
  }
  .lsl-chi {
    font-size: 0.66rem;
  }
  .lsl-giua {
    padding: 8px 6px;
    font-size: 0.72rem;
  }
  .lsl-giua b {
    font-size: 1.05rem;
  }
}
@media (min-width: 760px) {
  .lsl {
    grid-template-rows: repeat(4, minmax(114px, auto));
  }
  .lsl-o {
    padding: 13px 12px;
  }
  .lsl-ten {
    font-size: 0.96rem;
  }
  .lsl-sao {
    font-size: 0.9375rem;
  }
}
@media (prefers-reduced-motion: reduce) {
  .lsl-o {
    transition: none;
  }
}
</style>
