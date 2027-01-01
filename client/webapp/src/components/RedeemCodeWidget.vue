<script setup>
/**
 * RedeemCodeWidget — user nhập MÃ QUÀ → cộng xu (ví trung tâm → AppChat tự đồng bộ).
 * Gọi /api/wallet/redeem (login). 1 lần/user theo cấu hình mã. Anh chốt 2026-06-23.
 */
import { ref } from "vue";
import { sessionToken } from "../stores/authStore.js";

const emit = defineEmits(["redeemed"]);  // báo cha (WalletModal) refresh số dư sau khi đổi mã
const code = ref("");
const busy = ref(false);
const msg = ref("");
const ok = ref(false);

const REASON = {
  not_found: "Mã không tồn tại.", inactive: "Mã đã tắt.", expired: "Mã hết hạn.",
  exhausted: "Mã đã hết lượt.", already_redeemed: "Bạn đã dùng mã này rồi.",
  empty: "Nhập mã đã.",
};

const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

async function redeem() {
  if (!code.value.trim() || busy.value) return;
  busy.value = true; msg.value = ""; ok.value = false;
  try {
    const h = { "Content-Type": "application/json" };
    if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
    const r = await fetch("/api/wallet/redeem", {
      method: "POST", headers: h, credentials: "include",
      body: JSON.stringify({ code: code.value.trim() }),
    });
    if (r.status === 401) { msg.value = "Cần đăng nhập để nhập mã."; return; }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!r.ok || !d) {
      const detail = typeof d?.detail === "string" && d.detail ? d.detail : "";
      msg.value = detail || "Chưa đổi được mã quà, xin thử lại sau.";
      return;
    }
    if (d.status === "ok") {
      ok.value = true;
      msg.value = `🎉 +${d.xu} xu! Số dư: ${d.balance} xu.`;
      code.value = "";
      emit("redeemed", d);
    } else {
      const reason = typeof d.reason === "string" ? d.reason : "";
      msg.value = Object.hasOwn(REASON, reason) ? REASON[reason] : `Không đổi được mã (${reason || "lỗi"}).`;
    }
  } catch { msg.value = "Chưa kết nối được máy chủ, xin thử lại sau."; }
  finally { busy.value = false; }
}
</script>

<template>
  <div class="redeem-widget">
    <div class="rw-head"><b>Nhập mã quà</b> để cộng xu vào tài khoản</div>
    <div class="rw-row">
      <input v-model="code" placeholder="Nhập mã quà tặng" class="rw-in"
             @keydown.enter.prevent="redeem" />
      <button class="rw-btn" :disabled="busy || !code.trim()" @click="redeem">
        {{ busy ? "…" : "Đổi mã" }}
      </button>
    </div>
    <p v-if="msg" class="rw-msg" :class="{ ok }">{{ msg }}</p>
  </div>
</template>

<style scoped>
.redeem-widget { border: 1px solid var(--read-border); border-radius: 8px;
  padding: 0.85rem 1rem; margin: 0 0 1rem; background: var(--read-bg-soft); }
.rw-head { font-size: 0.9rem; margin-bottom: 0.5rem; color: var(--read-text); }
.rw-row { display: flex; gap: 0.5rem; flex-wrap: wrap; }
.rw-in { flex: 1; min-width: 150px; min-height: 40px; padding: 0.45rem 0.7rem; border-radius: 6px;
  border: 1px solid var(--read-border); background: var(--read-bg);
  color: var(--read-text); font-size: 0.9rem; text-transform: uppercase; }
.rw-btn { min-height: 40px; padding: 0.45rem 1.05rem; border: 1px solid var(--read-rule); border-radius: 6px; font-weight: 600;
  cursor: pointer; background: transparent; color: var(--read-heading); }
.rw-btn:hover:not(:disabled) { background: var(--read-cite-bg); }
.rw-btn:disabled { opacity: 0.55; cursor: wait; }
.rw-msg { margin: 0.5rem 0 0; font-size: 0.875rem; color: var(--accent-red); }
.rw-msg.ok { color: var(--read-note-accent); font-weight: 600; }
</style>
