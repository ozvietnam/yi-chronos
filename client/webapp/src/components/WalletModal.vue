<script setup>
/**
 * WalletModal — VÍ XU CỦA TÔI (user tự quản): số dư · lượt free hôm nay · điểm danh
 * nhận xu · nhập mã quà (RedeemCodeWidget) · lịch sử cộng/trừ.
 * Gọi GET /api/wallet + /api/wallet/transactions + POST /api/wallet/claim-daily
 * (login, session). Trước đây chỉ AdminPanel có UI xu (quản người khác) — user thường
 * không có chỗ xem ví mình (Anh phát hiện gap 2026-07-02).
 */
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { sessionToken } from "../stores/authStore.js";
import { deepCostXu } from "../utils/walletCost.js";
import NapXuQrModal from "./NapXuQrModal.vue";
import RedeemCodeWidget from "./RedeemCodeWidget.vue";

const emit = defineEmits(["close"]);

const wallet = ref(null);      // {balance, xu_cost: {quick, council, deep}, free_quick_remaining, free_quick_per_day, daily_bonus_xu}
const deepCost = computed(() => deepCostXu(wallet.value?.xu_cost));
const tx = ref([]);
const loading = ref(true);
const claimBusy = ref(false);
const claimMsg = ref("");
const claimOk = ref(false);
const showTopup = ref(false);
let loadSeq = 0;

const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

function authHeaders(json = false) {
  const h = json ? { "Content-Type": "application/json" } : {};
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

async function fetchPlainObj(url) {
  const r = await fetch(url, { headers: authHeaders(), credentials: "include" });
  if (!r.ok) return null;
  let raw = null;
  try { raw = await r.json(); } catch { raw = null; }
  return asPlainObj(raw);
}

async function load() {
  const seq = ++loadSeq;
  loading.value = true;
  try {
    const [w, t] = await Promise.all([
      fetchPlainObj("/api/wallet").catch(() => null),
      fetchPlainObj("/api/wallet/transactions?limit=40").catch(() => null),
    ]);
    if (seq !== loadSeq) return;
    wallet.value = w;
    tx.value = Array.isArray(t?.transactions) ? t.transactions : [];
  } catch (e) { /* giữ im — hiện trạng thái rỗng */ }
  finally { if (seq === loadSeq) loading.value = false; }
}

async function claimDaily() {
  if (claimBusy.value) return;
  claimBusy.value = true; claimMsg.value = ""; claimOk.value = false;
  try {
    const r = await fetch("/api/wallet/claim-daily", {
      method: "POST", headers: authHeaders(true), credentials: "include", body: "{}",
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!r.ok || !d) {
      claimMsg.value = (typeof d?.detail === "string" && d.detail) || "Chưa nhận được xu điểm danh, xin thử lại sau.";
      return;
    }
    if (d.ok || d.status === "ok" || d.claimed) {
      claimOk.value = true;
      claimMsg.value = d.xu ? `🎉 +${d.xu} xu điểm danh!` : "Đã nhận thưởng hôm nay.";
    } else {
      claimMsg.value = d.reason === "already_claimed" || d.already_claimed
        ? "Hôm nay bạn đã điểm danh rồi — mai quay lại nhé." : (d.reason || "Chưa nhận được, thử lại sau.");
    }
    await load();  // refresh số dư + lịch sử
  } catch { claimMsg.value = "Chưa kết nối được máy chủ, xin thử lại sau."; }
  finally { claimBusy.value = false; }
}

// nhãn thân thiện cho reason ledger (khớp _CAT_SQL của xu_wallet)
function reasonLabel(reason) {
  if (!reason) return "Giao dịch";
  if (reason.startsWith("cross_paradigm")) return "Gieo Duyên";
  if (reason.startsWith("refund")) return "Hoàn xu";
  if (reason.startsWith("admin:")) return "Điều chỉnh hệ thống";
  if (/daily|bonus|welcome|login/i.test(reason)) return "Điểm danh / thưởng";
  const M = { hermes_quick: "Hỏi nhanh trợ lý", hermes_council: "Hỏi chuyên gia đa môn",
    tu_vi_phe_menh_sau: "Đọc sâu lá số", promo: "Mã quà", topup: "Nạp xu", topup_demo: "Nạp thử" };
  return M[reason] || reason;
}
function fmtDay(ts, day) {
  if (day) return day;
  try { return new Date((ts || 0) * 1000).toLocaleDateString("vi-VN"); } catch { return ""; }
}

function onEsc(e) {
  if (e.key === "Escape") emit("close");
}

onMounted(() => {
  window.dispatchEvent(new CustomEvent("yi:popover-open", { detail: "wallet-modal" }));
  document.addEventListener("keydown", onEsc);
  load();
});
onBeforeUnmount(() => {
  document.removeEventListener("keydown", onEsc);
});
</script>

<template>
  <div class="wm-overlay" @click.self="emit('close')">
    <div class="wm-card" role="dialog" aria-label="Ví xu của tôi">
      <div class="wm-head">
        <h3>Ví xu của tôi</h3>
        <button class="wm-x" @click="emit('close')" aria-label="Đóng">✕</button>
      </div>

      <div v-if="loading" class="wm-loading">Đang tải ví…</div>

      <template v-else-if="wallet">
        <!-- Số dư -->
        <div class="wm-balance">
          <div class="wm-bal-num">{{ wallet.balance ?? 0 }}</div>
          <div class="wm-bal-lbl">xu đang có</div>
        </div>

        <!-- Free hôm nay -->
        <div class="wm-free" v-if="wallet.free_quick_per_day">
          Lượt hỏi nhanh miễn phí còn lại hôm nay: <b>{{ wallet.free_quick_remaining ?? 0 }}/{{ wallet.free_quick_per_day }}</b>
          <span v-if="deepCost !== null" class="wm-hint"> · bài đọc sâu cả lá số: {{ deepCost }} xu</span>
        </div>

        <!-- Nút nạp xu QR (Demo / SePay / payOS) -->
        <button v-if="wallet.topup_enabled !== false" class="wm-topup" type="button" @click="showTopup = true">
          Nạp thêm xu (Quét mã QR){{ wallet.topup_mode === 'demo' ? ' · Dùng thử' : '' }}
        </button>

        <!-- Điểm danh — chỉ hiện khi CÒN nhận được (tài khoản cũ hết cửa sổ welcome → ẩn) -->
        <template v-if="wallet.daily_bonus_available">
          <button class="wm-claim" :disabled="claimBusy" @click="claimDaily">
            {{ claimBusy ? "…" : `Điểm danh nhận ${wallet.daily_bonus_xu || ''} xu` }}
          </button>
          <p v-if="wallet.daily_bonus_days_left" class="wm-claim-note">
            Còn {{ wallet.daily_bonus_days_left }} ngày được tặng xu chào mừng.
          </p>
        </template>
        <p v-else-if="wallet.daily_bonus_claimed_today" class="wm-claim-note">
          ✓ Hôm nay bạn đã nhận xu. Mai quay lại nhận tiếp nhé.
        </p>
        <p v-if="claimMsg" class="wm-claim-msg" :class="{ ok: claimOk }">{{ claimMsg }}</p>

        <!-- Nhập mã quà (tái dùng widget sẵn) -->
        <RedeemCodeWidget @redeemed="load" />

        <!-- Lịch sử -->
        <div class="wm-tx-head">Lịch sử gần đây</div>
        <div v-if="!tx.length" class="wm-tx-empty">Chưa có giao dịch nào.</div>
        <ul v-else class="wm-tx">
          <li v-for="(t, i) in tx" :key="i" class="wm-tx-row">
            <span class="wm-tx-reason">{{ reasonLabel(t.reason) }}</span>
            <span class="wm-tx-day">{{ fmtDay(t.ts, t.day) }}</span>
            <span class="wm-tx-delta" :class="t.delta >= 0 ? 'plus' : 'minus'">
              {{ t.delta >= 0 ? "+" : "" }}{{ t.delta }}
            </span>
          </li>
        </ul>
      </template>

      <div v-else class="wm-loading">Cần đăng nhập để xem ví.</div>
    </div>
    <NapXuQrModal v-if="showTopup" @close="showTopup = false" @done="showTopup = false; load()" />
  </div>
</template>

<style scoped>
.wm-overlay { position: fixed; inset: 0; z-index: 1600; display: flex;
  align-items: flex-start; justify-content: center; padding: 6vh 1rem 2rem;
  background: rgba(0, 0, 0, 0.68); overflow-y: auto; }
.wm-card { width: 100%; max-width: 440px; border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface); color: var(--read-text);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.48); padding: 1.25rem 1.35rem 1.4rem; }
.wm-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.85rem; }
.wm-head h3 { margin: 0; font-family: var(--font-display); font-size: 1.25rem; color: var(--read-heading); }
.wm-x { background: none; border: 1px solid var(--read-border); color: var(--read-text-dim); font-size: 1rem;
  cursor: pointer; padding: 4px 10px; border-radius: 6px; min-width: 34px; min-height: 34px; }
.wm-x:hover { color: var(--read-heading); border-color: var(--read-rule); }
.wm-loading { text-align: center; color: var(--read-text-dim); padding: 1.4rem 0; font-size: 0.9rem; }

.wm-balance { text-align: center; padding: 1rem 0.8rem; border-radius: 8px; margin-bottom: 0.85rem;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border); }
.wm-bal-num { font-family: var(--font-display); font-size: 2.3rem; font-weight: 700; color: var(--read-heading); line-height: 1.1; font-variant-numeric: tabular-nums; }
.wm-bal-lbl { font-size: 0.875rem; color: var(--read-text-dim); margin-top: 2px; }
.wm-free { font-size: 0.875rem; color: var(--read-text-soft); margin-bottom: 0.8rem; text-align: center; font-variant-numeric: tabular-nums; }
.wm-hint { color: var(--read-text-dim); }

.wm-topup { width: 100%; min-height: 44px; padding: 0.6rem; border: 1px solid var(--read-rule); border-radius: 8px; font-weight: 700;
  font-size: 0.9375rem; cursor: pointer; margin-bottom: 0.55rem;
  background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); }
.wm-claim { width: 100%; min-height: 44px; padding: 0.6rem; border: 1px solid var(--read-rule); border-radius: 8px; font-weight: 600;
  font-size: 0.9375rem; cursor: pointer; margin-bottom: 0.45rem;
  background: transparent; color: var(--read-heading); }
.wm-claim:hover:not(:disabled) { background: var(--read-cite-bg); }
.wm-claim:disabled { opacity: 0.6; cursor: wait; }
.wm-claim-msg { margin: 0 0 0.7rem; font-size: 0.875rem; text-align: center; color: var(--read-text-soft); }
.wm-claim-msg.ok { color: var(--read-note-accent); font-weight: 600; }
.wm-claim-note { margin: 0 0 0.7rem; font-size: 0.84rem; text-align: center; color: var(--read-text-dim); }

.wm-tx-head { font-family: var(--font-display); font-size: 0.95rem;
  color: var(--read-heading); margin: 0.75rem 0 0.45rem; font-weight: 700; }
.wm-tx-empty { font-size: 0.875rem; color: var(--read-text-dim); }
.wm-tx { list-style: none; margin: 0; padding: 0; max-height: 240px; overflow-y: auto; }
.wm-tx-row { display: grid; grid-template-columns: 1fr auto auto; gap: 8px; align-items: center;
  padding: 0.5rem 0.2rem; border-bottom: 1px solid var(--read-border); font-size: 0.875rem; }
.wm-tx-reason { color: var(--read-text); }
.wm-tx-day { color: var(--read-text-dim); font-size: 0.8125rem; font-variant-numeric: tabular-nums; }
.wm-tx-delta { font-weight: 700; font-variant-numeric: tabular-nums; min-width: 44px; text-align: right; }
.wm-tx-delta.plus { color: var(--read-green); }
.wm-tx-delta.minus { color: var(--read-red); }
</style>
