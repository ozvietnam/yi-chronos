<script setup>
/**
 * Ô nhập ngày giờ sinh: ngày / tháng / năm theo thứ tự người Việt đọc.
 * Không dùng ô ngày có sẵn của trình duyệt vì máy đặt tiếng Anh hiện "mm/dd/yyyy" — dễ nhập nhầm
 * ngày với tháng, mà nhầm là ra lá số của người khác.
 * v-model = "YYYY-MM-DDTHH:mm", hoặc "" khi chưa đủ / ngày không có thật (xem `loi`).
 * Sự kiện `ngay` = "YYYY-MM-DD" ngay khi ngày đã hợp lệ dù chưa chọn giờ (cho "Không nhớ giờ sinh?").
 */
import { computed, reactive, watch } from "vue";

const props = defineProps({ modelValue: { type: String, default: "" } });
const emit = defineEmits(["update:modelValue", "loi", "ngay"]);
const o = reactive({ d: "", m: "", y: "", h: "", p: "0" });
const hai = (x) => String(x).padStart(2, "0");
const NAM_NAY = new Date().getFullYear();

function tach(v) {
  const k = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(v || "");
  if (!k) return;
  Object.assign(o, { y: k[1], m: String(+k[2]), d: String(+k[3]), h: k[4] ? String(+k[4]) : "", p: k[5] ? String(+k[5]) : "0" });
}
tach(props.modelValue);

const ngayCoThat = computed(() => {
  const [y, m, d] = [+o.y, +o.m, +o.d];
  if (!y || !m || !d) return false;
  const t = new Date(Date.UTC(y, m - 1, d));
  return t.getUTCMonth() === m - 1 && t.getUTCDate() === d && y >= 1900 && y <= NAM_NAY;
});
const loi = computed(() => {
  if (!o.d || !o.m || String(o.y).length < 4) return "Xin nhập đủ ngày, tháng, năm sinh.";
  if (!ngayCoThat.value) return "Ngày này không có trên lịch. Xin xem lại ngày, tháng, năm.";
  if (o.h === "") return "Xin chọn giờ sinh. Lá số Tử Vi cần giờ mới xếp được sao.";
  return "";
});
const giaTri = computed(() => (loi.value ? "" : `${o.y}-${hai(o.m)}-${hai(o.d)}T${hai(o.h)}:${hai(o.p)}`));
watch([giaTri, loi], () => { emit("loi", loi.value); if (giaTri.value !== props.modelValue) emit("update:modelValue", giaTri.value); }, { immediate: true });
watch(() => props.modelValue, (v) => { if (v && v !== giaTri.value) tach(v); });
watch(() => (ngayCoThat.value ? `${o.y}-${hai(o.m)}-${hai(o.d)}` : ""), (n) => emit("ngay", n), { immediate: true });
const phutLe = computed(() => (+o.p % 5 ? [+o.p] : []));   // hồ sơ cũ có thể ghi 8:32
</script>

<template>
  <div class="ons">
    <label>Ngày<select v-model="o.d" aria-label="Ngày sinh"><option value="" disabled>–</option><option v-for="n in 31" :key="n" :value="String(n)">{{ n }}</option></select></label>
    <label>Tháng<select v-model="o.m" aria-label="Tháng sinh"><option value="" disabled>–</option><option v-for="n in 12" :key="n" :value="String(n)">{{ n }}</option></select></label>
    <label>Năm<input v-model.trim="o.y" type="text" inputmode="numeric" maxlength="4" placeholder="1990" aria-label="Năm sinh" /></label>
    <label>Giờ<select v-model="o.h" aria-label="Giờ sinh"><option value="" disabled>–</option><option v-for="n in 24" :key="n" :value="String(n - 1)">{{ n - 1 }} giờ</option></select></label>
    <label>Phút<select v-model="o.p" aria-label="Phút sinh"><option v-for="n in [...phutLe, ...Array.from({ length: 12 }, (_, i) => i * 5)]" :key="n" :value="String(n)">{{ hai(n) }}</option></select></label>
  </div>
</template>

<style scoped>
.ons { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
.ons label { display: flex; flex-direction: column; gap: 4px; font-size: 0.9rem; color: var(--read-text-dim); min-width: 0; }
.ons select, .ons input { width: 100%; min-height: 46px; margin: 0; padding: 8px 10px; font-size: 16px; font-family: inherit;
  color: var(--read-text); background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; }
@media (min-width: 760px) { .ons { grid-template-columns: repeat(5, 1fr); } }
</style>
