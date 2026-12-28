<script setup>
/**
 * Một phần của bài đọc sâu (ADR-0021). Câu sách do máy chủ chọn và in, dạng hai dòng:
 *   📜 «lời sách» (chữ Hán)
 *   — tên sách, trang · câu này nói về gì
 * hiện trong khung trích; phần còn lại là lời giải. Bài cũ không có dạng ấy thì hiện như văn thường,
 * để thơ máy viết ngày trước không bị đóng khung thành lời sách.
 */
import { computed } from "vue";

const props = defineProps({ text: { type: String, default: "" } });
const CAU = /^📜 «([\s\S]+)»(?: \(([^)]*)\))?\n— (.+)$/;
const khoi = computed(() => (props.text || "").split(/\n{2,}/).map((x) => x.trim()).filter(Boolean).map((x) => {
  const m = CAU.exec(x);
  // Lời giải: chỉ nhận chữ đậm **…** của máy viết; tách thành mẩu chữ, không dùng v-html.
  return m ? { cau: m[1], han: m[2] || "", nguon: m[3] } : { van: x.split("**").map((t, i) => ({ t, dam: i % 2 === 1 })) };
}));
</script>

<template>
  <div class="bds">
    <template v-for="(k, i) in khoi" :key="i">
      <blockquote v-if="k.cau" class="bds-cau">
        <span>«{{ k.cau }}»</span>
        <span v-if="k.han" class="bds-han" lang="zh">{{ k.han }}</span>
        <cite>{{ k.nguon }}</cite>
      </blockquote>
      <p v-else><template v-for="(m, j) in k.van" :key="j"><strong v-if="m.dam">{{ m.t }}</strong><template v-else>{{ m.t }}</template></template></p>
    </template>
  </div>
</template>

<style scoped>
.bds { line-height: var(--reading-line-height, 1.82); font-size: calc(1rem * var(--reading-scale, 1)); color: var(--read-text); }
.bds p { margin: 0 0 .8rem; white-space: pre-wrap; }
.bds p:last-child { margin-bottom: 0; }
.bds-cau { margin: 0 0 .95rem; padding: .65rem 1rem; border-left: 2px solid var(--read-rule);
  background: var(--read-cite-bg); border-radius: 0 6px 6px 0; font-family: var(--font-display); }
.bds-cau > span { display: block; color: var(--read-heading); }
.bds-han { color: var(--read-han); opacity: .9; font-size: .92em; margin-top: .2rem; }
.bds-cau cite { display: block; margin-top: .35rem; font-family: var(--font-sans); font-style: normal; font-size: .84em; color: var(--read-text-dim); }
</style>
