<script setup>
/** Thay cho màn hình báo lỗi 401: nói phần này là gì, cần tài khoản, và lối đi nếu chưa muốn đăng ký. */
import { moDangKy, sangMuc } from "../lib/loiDeHieu.js";
defineProps({ ten: { type: String, required: true }, gi: { type: String, default: "" } });
</script>

<template>
  <section class="mdk yi-double-frame yi-corners">
    <h2>{{ ten }}</h2>
    <p v-if="gi">{{ gi }}</p>
    <p>Phần này cần tài khoản để lưu hồ sơ của bạn. Đăng ký miễn phí, chỉ cần email và mật khẩu.</p>
    <div class="mdk-nut">
      <button type="button" class="chinh" @click="moDangKy('signup')">Đăng ký miễn phí</button>
      <button type="button" @click="moDangKy('login')">Tôi đã có tài khoản</button>
      <button type="button" @click="sangMuc('trang-chu')">Xem lá số không cần đăng ký</button>
    </div>
  </section>
</template>

<style scoped>
.mdk {
  max-width: 640px;
  margin: 28px auto;
  padding: 28px 26px;
  border-radius: 8px;
  background: var(--read-surface);
  color: var(--read-text);
  line-height: 1.65;
}
.mdk h2 {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  color: var(--read-heading);
}
.mdk p {
  margin: 0 0 10px;
  font-size: 0.95rem;
  color: var(--read-text-soft);
}
.mdk-nut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 18px;
  margin-top: 20px;
}
.mdk button {
  min-height: 44px;
  padding: 8px 4px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--read-link);
  font: inherit;
  font-size: 0.9375rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 4px;
  cursor: pointer;
  transition: color 160ms var(--ease-out-quart), filter 160ms var(--ease-out-quart);
}
.mdk button:hover {
  color: var(--read-heading);
}
.mdk .chinh {
  padding: 10px 22px;
  background: var(--read-btn-grad);
  border: 1px solid var(--read-btn-bg);
  color: var(--read-btn-fg);
  box-shadow: var(--read-btn-shadow);
  font-weight: 700;
  text-decoration: none;
}
.mdk .chinh:hover {
  filter: brightness(1.06);
  color: var(--read-btn-fg);
}
@media (prefers-reduced-motion: reduce) {
  .mdk button {
    transition: none;
  }
}
</style>
