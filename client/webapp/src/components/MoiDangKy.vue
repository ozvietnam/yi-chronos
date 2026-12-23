<script setup>
/** Thay cho màn hình báo lỗi 401: nói phần này là gì, cần tài khoản, và lối đi nếu chưa muốn đăng ký. */
import { moDangKy, sangMuc } from "../lib/loiDeHieu.js";
defineProps({ ten: { type: String, required: true }, gi: { type: String, default: "" } });
</script>

<template>
  <section class="mdk">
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
.mdk { max-width: 640px; margin: 24px auto; padding: 24px; border: 1px solid var(--read-border); border-radius: 12px; background: var(--read-surface); color: var(--read-text); line-height: 1.6; }
.mdk h2 { margin: 0 0 8px; color: var(--read-heading); }
.mdk-nut { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 16px; }
.mdk button { min-height: 46px; padding: 10px 18px; border-radius: 8px; border: 1px solid var(--read-border); background: transparent; color: var(--read-text); font: inherit; cursor: pointer; }
.mdk .chinh { background: var(--accent-gold); border-color: var(--accent-gold); color: var(--bg-app); font-weight: 700; }
</style>
