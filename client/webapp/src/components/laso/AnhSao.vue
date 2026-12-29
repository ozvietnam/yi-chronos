<script setup>
/** Ảnh nhỏ cạnh tên sao trên địa bàn; bấm thì mở ảnh lớn. Sao chưa có ảnh thì không hiện gì. */
defineProps({ the: { type: Object, default: null }, ten: { type: String, required: true } });
defineEmits(["mo"]);
</script>

<template>
  <button v-if="the" type="button" class="star-art-mini" :aria-label="`Mở ảnh ${ten}`" @click.stop="$emit('mo', the)">
    <img :src="the.image" :alt="`Ảnh ${ten}`" loading="lazy" />
  </button>
</template>

<style scoped>
/* ── Stars ── */
.star-art-mini {
  width: 16px;
  height: 22px;
  flex: 0 0 16px;
  padding: 0;
  border: 1px solid var(--read-border-strong);
  border-radius: 3px;
  background: var(--read-bg-soft);
  overflow: hidden;
  cursor: zoom-in;
}
.star-art-mini img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.star-art-mini:hover {
  border-color: var(--read-rule);
  transform: translateY(-1px);
}
</style>
