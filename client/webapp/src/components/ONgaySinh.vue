<script setup>
/**
 * Ô nhập ngày giờ sinh: ngày / tháng / năm theo thứ tự người Việt đọc.
 * Hỗ trợ cả Dương lịch (mặc định, 0 gọi mạng) và Âm lịch (gọi /api/calendar-convert + /api/calendar-leap-month).
 * Luôn phát ra chuỗi Dương lịch v-model = "YYYY-MM-DDTHH:mm" để mọi cổng phía sau nhận chuẩn thống nhất.
 * Sự kiện `ngay` = "YYYY-MM-DD" (Dương lịch) ngay khi ngày hợp lệ dù chưa chọn giờ (cho "Không nhớ giờ sinh?").
 */
import { computed, reactive, ref, watch } from "vue";

const props = defineProps({
  modelValue: { type: String, default: "" },
  birthHourUnknown: { type: Boolean, default: false },
  allowUnknownHour: { type: Boolean, default: false },
});
const emit = defineEmits(["update:modelValue", "loi", "ngay", "update:birthHourUnknown", "hour-unknown"]);

const loaiLich = ref("solar"); // 'solar' | 'lunar'
const khongRoGio = ref(Boolean(props.birthHourUnknown));
const o = reactive({ d: "", m: "", y: "", h: "", p: "0", nhuan: false });
const hai = (x) => String(x).padStart(2, "0");
const NAM_NAY = new Date().getFullYear();

const CANH_GIO = [
  "Tý", "Sửu", "Sửu", "Dần", "Dần", "Mão", "Mão", "Thìn",
  "Thìn", "Tỵ", "Tỵ", "Ngọ", "Ngọ", "Mùi", "Mùi", "Thân",
  "Thân", "Dậu", "Dậu", "Tuất", "Tuất", "Hợi", "Hợi", "Tý",
];

// Trạng thái quy đổi khi chọn Âm lịch
const thangNhuanCuaNam = ref(null);
const duongQuyDoi = ref("");
const loiQuyDoi = ref("");
const dangDoi = ref(false);
let luotNhuan = 0;
let luotDoi = 0;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

function tach(v) {
  const k = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(v || "");
  if (!k) return;
  loaiLich.value = "solar";
  o.nhuan = false;
  Object.assign(o, { y: k[1], m: String(+k[2]), d: String(+k[3]), h: k[4] ? String(+k[4]) : "", p: k[5] ? String(+k[5]) : "0" });
}
tach(props.modelValue);

const namHopLe = computed(() => {
  const y = +o.y;
  return String(o.y).length === 4 && y >= 1900 && y <= NAM_NAY;
});

const ngayDuongHopLe = computed(() => {
  if (loaiLich.value !== "solar") return false;
  const [y, m, d] = [+o.y, +o.m, +o.d];
  if (!y || !m || !d) return false;
  const t = new Date(Date.UTC(y, m - 1, d));
  return t.getUTCMonth() === m - 1 && t.getUTCDate() === d && y >= 1900 && y <= NAM_NAY;
});

const coThangNhuan = computed(() =>
  loaiLich.value === "lunar" && thangNhuanCuaNam.value !== null && +o.m === thangNhuanCuaNam.value
);

async function traThangNhuan() {
  const n = ++luotNhuan;
  thangNhuanCuaNam.value = null;
  if (loaiLich.value !== "lunar" || !namHopLe.value) { o.nhuan = false; return; }
  try {
    const r = await fetch(`/api/calendar-leap-month?year=${encodeURIComponent(o.y)}`);
    if (!r.ok) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (n !== luotNhuan) return;
    const d = asPlainObj(raw);
    thangNhuanCuaNam.value = typeof d?.leap_month === "number" ? d.leap_month : null;
    if (+o.m !== thangNhuanCuaNam.value) o.nhuan = false;
  } catch {
    if (n === luotNhuan) thangNhuanCuaNam.value = null;
  }
}

async function doiAmSangDuong() {
  const n = ++luotDoi;
  duongQuyDoi.value = "";
  loiQuyDoi.value = "";
  if (loaiLich.value !== "lunar") { dangDoi.value = false; return; }
  if (!o.d || !o.m || !namHopLe.value) { dangDoi.value = false; return; }
  if (+o.d < 1 || +o.d > 30) {
    loiQuyDoi.value = "Ngày âm lịch chỉ từ 1 đến 30.";
    dangDoi.value = false;
    return;
  }
  dangDoi.value = true;
  try {
    const r = await fetch("/api/calendar-convert", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        datetime_local: `${o.y}-${hai(o.m)}-${hai(o.d)}T${hai(o.h === "" ? 0 : o.h)}:${hai(o.p)}:00`,
        source_calendar: "lunar",
        is_leap_month: Boolean(coThangNhuan.value && o.nhuan),
        timezone: "Asia/Ho_Chi_Minh",
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (n !== luotDoi) return;
    const d = asPlainObj(raw);
    if (!r.ok || !d?.converted_datetime_local) {
      loiQuyDoi.value = r.status === 400
        ? "Ngày âm lịch này không có trong tháng. Xin xem lại ngày, tháng."
        : "Chưa đổi được ngày âm sang dương. Xin thử lại.";
      return;
    }
    duongQuyDoi.value = String(d.converted_datetime_local).slice(0, 10);
  } catch {
    if (n === luotDoi) loiQuyDoi.value = "Chưa đổi được ngày âm sang dương. Xin kiểm tra mạng.";
  } finally {
    if (n === luotDoi) dangDoi.value = false;
  }
}

watch([loaiLich, () => o.y], traThangNhuan);
watch(() => o.m, () => { if (+o.m !== thangNhuanCuaNam.value) o.nhuan = false; });
watch([loaiLich, () => o.d, () => o.m, () => o.y, () => o.nhuan], doiAmSangDuong);

const ngayChuan = computed(() => {
  if (loaiLich.value === "solar") return ngayDuongHopLe.value ? `${o.y}-${hai(o.m)}-${hai(o.d)}` : "";
  return duongQuyDoi.value;
});

const hienDuongQuyDoi = computed(() => {
  const k = /^(\d{4})-(\d{2})-(\d{2})$/.exec(duongQuyDoi.value);
  return k ? `${k[3]}/${k[2]}/${k[1]}` : "";
});

const loi = computed(() => {
  if (!o.d || !o.m || String(o.y).length < 4) return "Xin nhập đủ ngày, tháng, năm sinh.";
  if (loaiLich.value === "solar") {
    if (!ngayDuongHopLe.value) return "Ngày này không có trên lịch. Xin xem lại ngày, tháng, năm.";
  } else {
    if (!namHopLe.value) return `Xin nhập năm sinh từ 1900 đến ${NAM_NAY}.`;
    if (dangDoi.value) return "Đang đổi ngày âm lịch sang dương lịch…";
    if (loiQuyDoi.value) return loiQuyDoi.value;
    if (!duongQuyDoi.value) return "Xin kiểm tra lại ngày âm lịch.";
  }
  if (!khongRoGio.value && o.h === "") return "Xin chọn giờ sinh. Lá số Tử Vi cần giờ mới xếp được sao.";
  return "";
});

const giaTri = computed(() => {
  if (loi.value) return "";
  if (khongRoGio.value) return ngayChuan.value; // KHÔNG bịa giờ Ngọ T12:00 — chỉ phát ngày YYYY-MM-DD kèm cờ birth_hour_unknown=true
  return `${ngayChuan.value}T${hai(o.h)}:${hai(o.p)}`;
});

watch(() => props.birthHourUnknown, (val) => {
  khongRoGio.value = Boolean(val);
});

watch(khongRoGio, (val) => {
  emit("update:birthHourUnknown", val);
  emit("hour-unknown", val);
});

watch([giaTri, loi], () => {
  emit("loi", loi.value);
  if (giaTri.value !== props.modelValue) emit("update:modelValue", giaTri.value);
}, { immediate: true });

watch(() => props.modelValue, (v) => {
  if (v && v !== giaTri.value) tach(v);
});

watch(ngayChuan, (n) => emit("ngay", n), { immediate: true });

const phutLe = computed(() => (+o.p % 5 ? [+o.p] : []));   // hồ sơ cũ có thể ghi 8:32
const ngayMax = computed(() => (loaiLich.value === "lunar" ? 30 : 31));
</script>

<template>
  <div class="ons-wrap">
    <div class="ons-lich-row">
      <div class="ons-seg" role="radiogroup" aria-label="Loại lịch ngày sinh">
        <label :class="{ on: loaiLich === 'solar' }">
          <input v-model="loaiLich" type="radio" value="solar" />
          <span>Dương lịch</span>
        </label>
        <label :class="{ on: loaiLich === 'lunar' }">
          <input v-model="loaiLich" type="radio" value="lunar" />
          <span>Âm lịch</span>
        </label>
      </div>
      <label v-if="coThangNhuan" class="ons-nhuan">
        <input v-model="o.nhuan" type="checkbox" />
        <span>Tháng {{ o.m }} nhuận</span>
      </label>
    </div>

    <div class="ons">
      <label>Ngày<select v-model="o.d" aria-label="Ngày sinh"><option value="" disabled>Chọn</option><option v-for="n in ngayMax" :key="n" :value="String(n)">{{ n }}</option></select></label>
      <label>Tháng<select v-model="o.m" aria-label="Tháng sinh"><option value="" disabled>Chọn</option><option v-for="n in 12" :key="n" :value="String(n)">{{ n }}</option></select></label>
      <label>Năm<input v-model.trim="o.y" type="text" inputmode="numeric" maxlength="4" placeholder="1990" aria-label="Năm sinh" /></label>
      <label class="ons-gio" :class="{ 'ons-disabled': khongRoGio }">Giờ<select v-model="o.h" :disabled="khongRoGio" aria-label="Giờ sinh"><option value="" disabled>{{ khongRoGio ? "Không rõ" : "Chọn" }}</option><option v-for="n in 24" :key="n" :value="String(n - 1)">{{ n - 1 }} giờ ({{ CANH_GIO[n - 1] }})</option></select></label>
      <label :class="{ 'ons-disabled': khongRoGio }">Phút<select v-model="o.p" :disabled="khongRoGio" aria-label="Phút sinh"><option v-for="n in [...phutLe, ...Array.from({ length: 12 }, (_, i) => i * 5)]" :key="n" :value="String(n)">{{ hai(n) }}</option></select></label>
    </div>

    <label v-if="allowUnknownHour" class="ons-no-hour">
      <input v-model="khongRoGio" type="checkbox" :aria-checked="khongRoGio" />
      <span>Không rõ giờ sinh (chỉ xem lõi bất biến 12 canh giờ)</span>
    </label>
    <p v-if="allowUnknownHour && khongRoGio" class="ons-info" role="status">
      Đang bật chế độ <b>không rõ giờ sinh</b>: chỉ giữ các yếu tố bất biến qua 12 canh giờ (năm, tháng, ngày); tránh đọc cứng cung phụ thuộc giờ.
    </p>

    <p v-if="loaiLich === 'lunar' && dangDoi" class="ons-info" role="status">Đang đổi ngày âm lịch sang dương lịch…</p>
    <p v-else-if="loaiLich === 'lunar' && hienDuongQuyDoi" class="ons-info ok" role="status">
      Tức ngày <b>{{ hienDuongQuyDoi }}</b> Dương lịch{{ coThangNhuan && o.nhuan ? ` (tháng ${o.m} nhuận)` : "" }}
    </p>
    <p v-else-if="loaiLich === 'lunar' && loiQuyDoi" class="ons-info err">{{ loiQuyDoi }}</p>
  </div>
</template>

<style scoped>
.ons-wrap {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.ons-lich-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 16px;
}
.ons-seg {
  display: inline-grid;
  grid-template-columns: repeat(2, minmax(118px, 1fr));
  padding: 3px;
  gap: 3px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-bg-soft);
}
.ons-seg label {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0 16px;
  border-radius: 4px;
  border: 1px solid transparent;
  font-size: 0.9rem;
  font-weight: 500;
  color: var(--read-text-dim);
  cursor: pointer;
  transition: background-color 180ms var(--ease-out-quart),
              color 180ms var(--ease-out-quart),
              border-color 180ms var(--ease-out-quart);
}
.ons-seg label + label {
  border-left: 1px solid transparent;
}
.ons-seg label.on {
  background: var(--read-surface-elevated);
  border-color: var(--read-rule);
  color: var(--read-heading);
  font-weight: 700;
}
.ons-seg label span,
.ons-nhuan span {
  display: inline;
  font-size: 0.9rem;
  font-weight: inherit;
  text-transform: none;
  letter-spacing: 0;
  color: inherit;
}
.ons-seg input {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  margin: 0;
  pointer-events: none;
}
.ons-seg label:focus-within {
  box-shadow: inset 0 0 0 2px var(--read-rule);
}
.ons-nhuan {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 42px;
  font-size: 0.875rem;
  color: var(--read-heading);
  cursor: pointer;
}
.ons-nhuan input[type="checkbox"] {
  width: 16px;
  height: 16px;
  min-height: 0;
  padding: 0;
  margin: 0;
  accent-color: var(--read-rule);
}
.ons {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}
.ons label.ons-gio {
  grid-column: span 2;
}
.ons label {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-soft);
  min-width: 0;
}
.ons select,
.ons input {
  width: 100%;
  height: 46px;
  min-height: 46px;
  margin: 0;
  padding: 0 12px;
  font-size: 0.98rem;
  font-weight: 500;
  font-family: inherit;
  color: var(--read-heading);
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
  transition: border-color 180ms var(--ease-out-quart), box-shadow 180ms var(--ease-out-quart), background-color 180ms var(--ease-out-quart);
}
.ons select:focus,
.ons input:focus {
  outline: none;
  background: var(--read-surface-elevated);
  border-color: var(--read-rule);
  box-shadow: 0 0 0 2.5px var(--read-cite-bg);
}
.ons-info {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.ons-info.ok {
  color: var(--read-heading);
}
.ons-info.err {
  color: var(--read-red);
}
.ons-disabled {
  opacity: 0.6;
}
.ons-no-hour {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 36px;
  font-size: 0.875rem;
  color: var(--read-text-soft);
  cursor: pointer;
}
.ons-no-hour input[type="checkbox"] {
  width: 16px;
  height: 16px;
  min-height: 0;
  padding: 0;
  margin: 0;
  accent-color: var(--read-rule);
}
@media (min-width: 760px) {
  .ons {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .ons label.ons-gio {
    grid-column: span 2;
  }
}
@media (prefers-reduced-motion: reduce) {
  .ons-seg label,
  .ons select,
  .ons input {
    transition: none;
  }
}
</style>
