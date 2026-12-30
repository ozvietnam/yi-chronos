<script setup>
/** Ô góp ý ngắn dưới lá số. Không cần đăng nhập, không kèm tên hay ngày sinh. */
import { ref } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";

const props = defineProps({ oDau: { type: String, default: "" } });
const MUC = [["de_hieu", "Dễ hiểu"], ["tam_duoc", "Tạm được"], ["kho_hieu", "Khó hiểu"]];
const chon = ref(""), loi = ref(""), xong = ref(false), ban = ref(false), hong = ref("");
async function gui() {
  if (ban.value) return;
  ban.value = true; hong.value = "";
  try {
    const r = await fetch("/api/gop-y", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ danh_gia: chon.value, loi: loi.value.slice(0, 1000), o_dau: props.oDau }) });
    if (!r.ok) throw Object.assign(new Error(), { s: r.status, d: (await r.json().catch(() => ({}))).detail });
    xong.value = true;
  } catch (e) { hong.value = loiDeHieu(e.s, e.d); } finally { ban.value = false; }
}
</script>

<template>
  <section class="gy">
    <p v-if="xong" class="gy-xong">Cảm ơn bạn. Lời góp ý đã tới người làm trang.</p>
    <template v-else>
      <div class="gy-bar">
        <h3>Phần vừa đọc có dễ hiểu không?</h3>
        <div class="gy-muc" role="group" aria-label="Mức dễ hiểu">
          <button v-for="[m, t] in MUC" :key="m" type="button" :aria-pressed="chon === m" :class="{ on: chon === m }" @click="chon = m">{{ t }}</button>
        </div>
      </div>
      <template v-if="chon">
        <label>Chỗ nào làm bạn vướng, hay muốn có thêm gì? (không bắt buộc)
          <textarea v-model="loi" rows="2" maxlength="1000"></textarea>
        </label>
        <p class="gy-phu">Góp ý gửi đi không kèm tên hay ngày sinh. Xin đừng ghi chuyện riêng tư vào đây.</p>
        <button type="button" class="gy-gui" :disabled="ban" @click="gui">{{ ban ? "Đang gửi…" : "Gửi góp ý" }}</button>
        <p v-if="hong" role="alert" class="gy-hong">{{ hong }}</p>
      </template>
    </template>
  </section>
</template>

<style scoped>
.gy { padding: 12px 0 4px; border-top: 1px solid var(--read-border); background: transparent; color: var(--read-text); }
.gy-bar { display: flex; align-items: center; justify-content: space-between; gap: 10px 14px; flex-wrap: wrap; }
.gy h3 { margin: 0; font-family: var(--font-display); font-size: 0.94rem; color: var(--read-text-soft); font-weight: 600; }
.gy-muc { display: inline-flex; flex-wrap: nowrap; border: 1px solid var(--read-border); border-radius: 8px; overflow: hidden; }
.gy-muc button { min-height: 36px; padding: 6px 14px; border: 0; border-right: 1px solid var(--read-border); border-radius: 0; background: transparent; color: var(--read-text); font: inherit; font-size: 0.85rem; cursor: pointer; }
.gy-muc button:last-child { border-right: 0; }
.gy-muc button.on { background: var(--read-cite-bg); color: var(--read-heading); font-weight: 700; }
.gy .gy-gui { margin-top: 8px; min-height: 44px; padding: 8px 18px; border-radius: 8px; border: 1px solid var(--accent-gold); background: var(--accent-gold); color: var(--bg-app); font: inherit; font-weight: 700; cursor: pointer; }
.gy label { display: block; margin-top: 12px; font-size: 0.9rem; color: var(--read-text-dim); }
.gy textarea { display: block; width: 100%; margin-top: 6px; padding: 10px; font: inherit; font-size: 16px; color: var(--read-text); background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; box-sizing: border-box; }
.gy-phu { font-size: 0.875rem; color: var(--read-text-dim); }
.gy-hong { color: var(--accent-red); }
.gy-xong { margin: 0; color: var(--read-note-accent); }
</style>
