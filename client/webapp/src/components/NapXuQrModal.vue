<script setup>
/**
 * Hộp nạp xu qua mã QR (Đợt 4) — mặc định chạy bản Demo an toàn (YI_TOPUP_MODE=demo),
 * tự chuyển sang VietQR SePay/payOS thật ngay khi máy chủ gắn biến môi trường.
 */
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { Check, Copy, QrCode, ShieldCheck, X } from "lucide-vue-next";
import { sessionToken } from "../stores/authStore.js";
import { baoViDoi } from "../stores/viXu.js";
import { ghiBuoc } from "../lib/buoc.js";

const props = defineProps({
  /** Số xu còn thiếu (để tự chọn gói nhỏ nhất >= số thiếu). */
  thieuXu: { type: Number, default: 0 },
});
const emit = defineEmits(["close", "done"]);

const config = ref(null);
const selectedXu = ref(20);
const order = ref(null);
const loading = ref(true);
const busy = ref(false);
const errorMsg = ref("");
const copied = ref(false);
const paidOk = ref(false);
const paidBalance = ref(null);
let pollTimer = null;
let doneTimer = null;
let configSeq = 0;
let pollSeq = 0;
let alive = true;

const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

function authHeaders(json = false) {
  const h = json ? { "Content-Type": "application/json" } : {};
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

const formatVnd = (n) => `${Number(n || 0).toLocaleString("vi-VN")}đ`;

const goiDeXuat = computed(() => {
  const ds = config.value?.packages || [];
  if (!props.thieuXu || !ds.length) return ds[0]?.xu || 20;
  return (ds.find((p) => p.xu >= props.thieuXu) || ds[ds.length - 1]).xu;
});

function stopPoll() {
  pollSeq += 1;
  if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; }
}

function stopDoneTimer() {
  if (doneTimer) { clearTimeout(doneTimer); doneTimer = null; }
}

function chonGoiKhac() {
  if (busy.value) return;
  stopPoll();
  stopDoneTimer();
  errorMsg.value = "";
  order.value = null;
}

async function loadConfig() {
  const seq = ++configSeq;
  loading.value = true;
  errorMsg.value = "";
  try {
    const r = await fetch("/api/topup/config", { headers: authHeaders(), credentials: "include" });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== configSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok || !d) {
      config.value = null;
      errorMsg.value = (typeof d?.detail === "string" && d.detail) || "Chưa tải được bảng gói nạp. Xin thử lại.";
      return;
    }
    config.value = { ...d, packages: Array.isArray(d.packages) ? d.packages : [] };
    selectedXu.value = goiDeXuat.value;
    ghiBuoc("mo_nap_qr");
  } catch {
    if (!alive || seq !== configSeq) return;
    config.value = null;
    errorMsg.value = "Chưa tải được bảng gói nạp. Xin thử lại.";
  } finally {
    if (alive && seq === configSeq) loading.value = false;
  }
}

async function taoDon() {
  if (busy.value) return;
  busy.value = true;
  errorMsg.value = "";
  paidOk.value = false;
  stopPoll();
  stopDoneTimer();
  try {
    const r = await fetch("/api/topup/orders", {
      method: "POST",
      headers: authHeaders(true),
      credentials: "include",
      body: JSON.stringify({ xu_amount: selectedXu.value }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive) return;
    const d = asPlainObj(raw);
    if (!r.ok || !d || typeof d.order_code !== "string" || !d.order_code.trim()) {
      errorMsg.value = (typeof d?.detail === "string" && d.detail) || "Chưa tạo được mã QR nạp xu. Xin thử lại.";
      return;
    }
    order.value = d;
    if (!d.is_demo) pollOrder(d.order_code);
  } catch {
    if (alive) errorMsg.value = "Mạng bị gián đoạn. Xin thử lại.";
  } finally {
    if (alive) busy.value = false;
  }
}

async function xacNhanDemo() {
  if (!order.value || busy.value) return;
  const activeOrder = order.value;
  busy.value = true;
  errorMsg.value = "";
  try {
    const r = await fetch(`/api/topup/orders/${encodeURIComponent(activeOrder.order_code)}/demo-confirm`, {
      method: "POST",
      headers: authHeaders(true),
      credentials: "include",
      body: "{}",
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || order.value?.order_code !== activeOrder.order_code) return;
    const d = asPlainObj(raw);
    if (!r.ok || !d || (!d.ok && d.status !== "paid")) {
      errorMsg.value = (typeof d?.detail === "string" && d.detail) || "Chưa xác nhận được đơn dùng thử.";
      return;
    }
    paidOk.value = true;
    paidBalance.value = d.balance ?? null;
    baoViDoi();
    ghiBuoc("nap_thanh_cong");
    stopDoneTimer();
    doneTimer = setTimeout(() => {
      if (alive && order.value?.order_code === activeOrder.order_code) {
        emit("done", { xu_amount: activeOrder.xu_amount, balance: d.balance });
      }
    }, 650);
  } catch {
    if (alive && order.value?.order_code === activeOrder.order_code) {
      errorMsg.value = "Chưa kết nối được máy chủ. Xin thử lại.";
    }
  } finally {
    if (alive) busy.value = false;
  }
}

async function pollOrder(code) {
  stopPoll();
  if (!alive || !code) return;
  const seq = pollSeq;
  try {
    const r = await fetch(`/api/topup/orders/${encodeURIComponent(code)}`, {
      headers: authHeaders(),
      credentials: "include",
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== pollSeq || order.value?.order_code !== code) return;
    if (r.status === 401 || r.status === 403 || r.status === 404) {
      errorMsg.value = "Không còn theo dõi được đơn nạp này. Xin tạo mã mới.";
      return;
    }
    const d = asPlainObj(raw);
    if (r.ok && d?.status === "paid") {
      paidOk.value = true;
      paidBalance.value = d.balance ?? null;
      baoViDoi();
      ghiBuoc("nap_thanh_cong");
      stopDoneTimer();
      doneTimer = setTimeout(() => {
        if (alive) emit("done", { xu_amount: d.xu_amount, balance: d.balance });
      }, 650);
      return;
    }
  } catch { /* thử lại sau */ }
  if (!alive || seq !== pollSeq || order.value?.order_code !== code) return;
  pollTimer = setTimeout(() => pollOrder(code), 3000);
}

async function copyNoiDung() {
  try {
    await navigator.clipboard.writeText(order.value?.transfer_content || "");
    copied.value = true;
    setTimeout(() => { copied.value = false; }, 1600);
  } catch { /* noop */ }
}

onMounted(loadConfig);
onBeforeUnmount(() => {
  alive = false;
  stopPoll();
  stopDoneTimer();
});
</script>

<template>
  <div class="nqr-overlay" @click.self="emit('close')">
    <div class="nqr-card" role="dialog" aria-label="Nạp xu qua mã QR">
      <header class="nqr-head">
        <div class="nqr-title">
          <QrCode :size="20" />
          <h3>{{ config?.is_demo ? "Nạp xu nhanh (bản dùng thử)" : "Nạp xu nhanh" }}</h3>
        </div>
        <button type="button" class="nqr-x" aria-label="Đóng" @click="emit('close')">
          <X :size="18" />
        </button>
      </header>

      <div v-if="loading" class="nqr-state">Đang chuẩn bị gói nạp…</div>
      <div v-else-if="!config && errorMsg" class="nqr-state">
        <p class="nqr-err" role="alert">{{ errorMsg }}</p>
        <button type="button" class="nqr-btn-ghost" @click="loadConfig">Thử lại</button>
      </div>
      <div v-else-if="config && !config.enabled" class="nqr-state">
        Cổng nạp xu hiện đang tạm đóng. Bạn quay lại sau nhé.
      </div>

      <template v-else-if="paidOk">
        <div class="nqr-paid" role="status">
          <div class="nqr-paid-icon"><Check :size="28" /></div>
          <h4>Đã cộng +{{ order?.xu_amount }} xu vào ví</h4>
          <p v-if="paidBalance !== null">Số dư hiện tại: <b>{{ paidBalance }} xu</b>. Đang mở tiếp nội dung cho bạn…</p>
        </div>
      </template>

      <template v-else-if="!order">
        <p v-if="thieuXu > 0" class="nqr-sub">
          Bạn đang thiếu <b>{{ thieuXu }} xu</b>. Chọn gói phù hợp (1 xu = 1.000đ):
        </p>
        <p v-else class="nqr-sub">Chọn gói xu muốn nạp (1 xu = 1.000đ):</p>

        <div class="nqr-pkgs">
          <button
            v-for="pkg in config?.packages || []"
            :key="pkg.xu"
            type="button"
            class="nqr-pkg"
            :class="{ on: selectedXu === pkg.xu }"
            @click="selectedXu = pkg.xu"
          >
            <span class="nqr-pkg-xu">{{ pkg.xu }} xu</span>
            <span class="nqr-pkg-vnd">{{ formatVnd(pkg.vnd) }}</span>
            <small>{{ pkg.ghi_chu }}</small>
          </button>
        </div>

        <p v-if="config?.is_demo" class="nqr-demo-note">
          <ShieldCheck :size="16" class="nqr-demo-ic" />
          <span>
            Đang chạy chế độ <b>dùng thử</b>: bạn tạo mã minh họa và bấm xác nhận thử để xem trọn quy trình (không trừ tiền thật).
            Khách dùng thử miễn phí 1 lần gói 20 xu.
          </span>
        </p>

        <p v-if="errorMsg" class="nqr-err" role="alert">{{ errorMsg }}</p>

        <button type="button" class="nqr-btn-primary" :disabled="busy || !(config?.packages || []).length" @click="taoDon">
          {{ busy ? "Đang tạo mã…" : `Tạo mã QR (${formatVnd((config?.packages || []).find((p) => p.xu === selectedXu)?.vnd || selectedXu * 1000)})` }}
        </button>
      </template>

      <template v-else>
        <div class="nqr-order">
          <div v-if="order.qr_url" class="nqr-qr-box">
            <img :src="order.qr_url" :alt="`Mã VietQR thanh toán ${order.amount_vnd} đồng`" />
          </div>
          <div v-else class="nqr-qr-demo" aria-label="Mã minh họa bản dùng thử">
            <QrCode :size="88" stroke-width="1.3" />
            <span>MÃ MINH HỌA · {{ formatVnd(order.amount_vnd) }}</span>
          </div>

          <dl class="nqr-info">
            <div><dt>Số tiền</dt><dd class="nqr-num">{{ formatVnd(order.amount_vnd) }} ({{ order.xu_amount }} xu)</dd></div>
            <div><dt>Ngân hàng</dt><dd>{{ order.bank_code || "Chế độ thử" }}</dd></div>
            <div><dt>Chủ tài khoản</dt><dd>{{ order.account_name || "Chế độ thử" }}</dd></div>
            <div>
              <dt>Nội dung chuyển khoản</dt>
              <dd class="nqr-copy-row">
                <code>{{ order.transfer_content }}</code>
                <button type="button" class="nqr-copy-btn" @click="copyNoiDung">
                  <Copy :size="14" /> {{ copied ? "Đã chép" : "Chép" }}
                </button>
              </dd>
            </div>
          </dl>

          <p v-if="errorMsg" class="nqr-err" role="alert">{{ errorMsg }}</p>

          <button v-if="order.is_demo" type="button" class="nqr-btn-primary" :disabled="busy" @click="xacNhanDemo">
            {{ busy ? "Đang cộng xu…" : "Xác nhận thử đã chuyển khoản" }}
          </button>
          <p v-else class="nqr-wait" role="status">
            Đang chờ ngân hàng xác nhận tự động (thường 5–15 giây sau khi quét)…
          </p>
          <button type="button" class="nqr-btn-ghost" :disabled="busy" @click="chonGoiKhac">Chọn gói khác</button>
        </div>
      </template>
    </div>
  </div>
</template>

<style scoped>
.nqr-overlay {
  position: fixed; inset: 0; z-index: 1700;
  display: flex; align-items: flex-start; justify-content: center;
  padding: 6vh 14px 24px; background: rgba(14, 11, 9, 0.68); backdrop-filter: blur(2px); overflow-y: auto;
}
.nqr-card {
  width: 100%; max-width: 460px; border-radius: 10px;
  border: 1.5px solid var(--read-border-strong); background: var(--read-surface); color: var(--read-text);
  box-shadow: var(--read-shadow-card); padding: 20px 20px 22px;
  display: flex; flex-direction: column; gap: 12px;
}
.nqr-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding-bottom: 8px; border-bottom: 1px solid var(--read-border); }
.nqr-title { display: flex; align-items: center; gap: 8px; color: var(--read-heading); }
.nqr-title h3 { margin: 0; font-family: var(--font-display); font-size: 1.15rem; font-weight: 700; }
.nqr-x {
  display: inline-flex; align-items: center; justify-content: center;
  min-width: 40px; min-height: 40px; border: 0; border-radius: 6px;
  background: transparent; color: var(--read-text-dim); cursor: pointer;
  transition: background-color 180ms var(--ease-out-quart), color 180ms var(--ease-out-quart);
}
.nqr-x:hover { background: var(--read-overlay-hover); color: var(--read-heading); }
.nqr-state, .nqr-sub, .nqr-wait { margin: 0; font-size: 0.96rem; color: var(--read-text-dim); line-height: 1.55; }
.nqr-pkgs { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
.nqr-pkg {
  display: flex; flex-direction: column; align-items: flex-start; gap: 3px;
  min-height: 86px; padding: 12px; text-align: left; border-radius: 6px;
  border: 1px solid var(--read-border); background: var(--read-bg-soft); color: var(--read-text);
  font: inherit; cursor: pointer;
  transition: border-color 180ms var(--ease-out-quart), background-color 180ms var(--ease-out-quart);
}
.nqr-pkg:hover { border-color: var(--read-border-strong); }
.nqr-pkg.on { border-color: var(--read-rule); background: var(--read-cite-bg); box-shadow: inset 0 0 0 1px var(--read-rule); }
.nqr-pkg-xu { font-family: var(--font-display); font-size: 1.125rem; font-weight: 700; color: var(--read-heading); font-variant-numeric: tabular-nums; }
.nqr-pkg-vnd { font-size: 0.98rem; font-weight: 600; color: var(--read-han); font-variant-numeric: tabular-nums; }
.nqr-pkg small { font-size: 0.85rem; color: var(--read-text-dim); line-height: 1.35; }
.nqr-demo-note {
  display: flex; align-items: flex-start; gap: 8px; margin: 0; padding: 10px 12px;
  border-left: 2.5px solid var(--read-rule); background: var(--read-overlay-subtle); border-radius: 0 4px 4px 0;
  font-size: 0.875rem; color: var(--read-text-soft); line-height: 1.5;
}
.nqr-demo-ic { flex: none; margin-top: 2px; color: var(--read-han); }
.nqr-order { display: flex; flex-direction: column; gap: 12px; }
.nqr-qr-box { display: flex; justify-content: center; padding: 12px; background: #fff; border: 1px solid var(--read-border-strong); border-radius: 6px; }
.nqr-qr-box img { width: 220px; height: auto; max-width: 100%; display: block; }
.nqr-qr-demo {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
  padding: 20px; border-radius: 6px; border: 1px dashed var(--read-rule);
  background: var(--read-bg-soft); color: var(--read-heading); font-weight: 700; font-variant-numeric: tabular-nums;
}
.nqr-info { margin: 0; display: flex; flex-direction: column; gap: 6px; font-size: 0.875rem; }
.nqr-info div { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding-bottom: 6px; border-bottom: 1px solid var(--read-border); }
.nqr-info dt { color: var(--read-text-dim); }
.nqr-info dd { margin: 0; text-align: right; color: var(--read-text); font-weight: 600; }
.nqr-num { font-variant-numeric: tabular-nums; color: var(--read-heading); }
.nqr-copy-row { display: inline-flex; align-items: center; gap: 6px; }
.nqr-copy-row code { padding: 2px 6px; border-radius: 4px; background: var(--read-bg-soft); color: var(--read-heading); font-size: 0.875rem; }
.nqr-copy-btn {
  display: inline-flex; align-items: center; gap: 4px; min-height: 36px; padding: 4px 10px;
  border: 1px solid var(--read-border-strong); border-radius: 5px; background: transparent; color: var(--read-link); cursor: pointer; font-size: 0.875rem;
  transition: border-color 160ms var(--ease-out-quart), background-color 160ms var(--ease-out-quart);
}
.nqr-copy-btn:hover { border-color: var(--read-rule); background: var(--read-overlay-hover); }
.nqr-btn-primary {
  width: 100%; min-height: 46px; padding: 10px 16px; border: 1px solid var(--read-btn-bg); border-radius: 6px;
  background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); font: inherit; font-weight: 700; cursor: pointer;
  transition: filter 160ms var(--ease-out-quart);
}
.nqr-btn-primary:hover:not(:disabled) { filter: brightness(1.06); }
.nqr-btn-primary:disabled { opacity: 0.6; cursor: wait; }
.nqr-btn-ghost {
  width: 100%; min-height: 42px; padding: 8px 14px; border: 1px solid var(--read-border-strong);
  border-radius: 6px; background: transparent; color: var(--read-heading); font: inherit; cursor: pointer;
  transition: border-color 180ms var(--ease-out-quart), background-color 180ms var(--ease-out-quart);
}
.nqr-btn-ghost:hover { border-color: var(--read-rule); background: var(--read-overlay-hover); }
.nqr-err { margin: 0; color: var(--read-red); font-size: 0.875rem; }
.nqr-paid { text-align: center; padding: 16px 8px; }
.nqr-paid-icon {
  width: 52px; height: 52px; border-radius: 999px; margin: 0 auto 10px;
  display: flex; align-items: center; justify-content: center;
  background: var(--read-note-bg); color: var(--read-green); border: 1px solid var(--read-note-accent);
}
.nqr-paid h4 { margin: 0 0 6px; font-family: var(--font-display); font-size: 1.15rem; color: var(--read-heading); }
.nqr-paid p { margin: 0; font-size: 0.96rem; color: var(--read-text-soft); }
@media (prefers-reduced-motion: reduce) {
  .nqr-x, .nqr-pkg, .nqr-copy-btn, .nqr-btn-primary, .nqr-btn-ghost { transition: none; }
}
</style>
