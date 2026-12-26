<script setup>
// Lời sách về các cung của đại vận, của lưu niên; máy chủ đã lọc theo lá (ADR-0046).
defineProps({ block: { type: Object, required: true } })
</script>

<template>
  <div v-if="block.cung_van_rules?.length || block.cung_van_nang?.length" class="lv">
    <template v-if="block.cung_van_rules?.length">
      <b class="lv-dau">Sách nói về các cung của vận này</b>
      <p class="lv-dan">Các cung ở đây đếm từ chỗ vận đang đứng, không phải cung gốc trên lá số. «Gặp» là sao đứng trong cung hoặc chiếu tới.</p>
      <div v-for="r in block.cung_van_rules" :key="r.ma + r.vi_tri" class="lv-cau">
        <p><b>{{ r.cung }}:</b> {{ r.rule }}</p>
        <small>Vì {{ r.vi_sao }}. 📖 {{ r.nguon }}<template v-if="r.hay_gap"> · Câu này gặp ở {{ r.hay_gap }}, ít nói riêng về bạn</template><template v-if="r.phep_xet"> · Cách máy xét: {{ r.phep_xet }}</template></small>
      </div>
    </template>
    <details v-if="block.cung_van_nang?.length" class="lv-nang">
      <summary>{{ block.cung_van_nang.length }} lời sách nói nặng về vận này, để riêng</summary>
      <p class="lv-dan">Lời sách về một thế sao, không phải điều sẽ xảy ra.</p>
      <div v-for="r in block.cung_van_nang" :key="r.ma + r.vi_tri" class="lv-cau">
        <p><b>{{ r.cung }}:</b> {{ r.rule }}</p>
        <small>Vì {{ r.vi_sao }}. 📖 {{ r.nguon }}</small>
      </div>
    </details>
  </div>
</template>

<style scoped>
.lv { margin: 0.8rem 0; padding: 0.5rem 0.75rem; border-left: 3px solid var(--read-rule, rgba(232,201,90,0.5)); border-radius: 6px; color: var(--read-text-dim, #cbd5e1); }
.lv-dau { font-size: calc(0.9rem * var(--reading-scale, 1)); color: var(--read-text, #e2e8f0); }
.lv-dan { margin: 2px 0 0; font-size: calc(0.78rem * var(--reading-scale, 1)); color: var(--read-text-muted, #94a3b8); }
.lv-cau { margin-top: 0.5rem; }
.lv-cau p { margin: 0; font-size: calc(0.88rem * var(--reading-scale, 1)); line-height: 1.6; }
.lv-cau small { display: block; font-size: calc(0.75rem * var(--reading-scale, 1)); line-height: 1.5; color: var(--read-text-muted, #94a3b8); }
.lv-nang { margin-top: 0.6rem; font-size: calc(0.82rem * var(--reading-scale, 1)); }
.lv-nang summary { cursor: pointer; }
</style>
