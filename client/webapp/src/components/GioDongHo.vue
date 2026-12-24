<script setup>
/**
 * Người sinh ở Việt Nam 1943–1975: nói cho khách biết giờ trên giấy và giờ lập lá khác nhau thế nào, và hỏi nơi sinh ở quãng
 * hai nơi để đồng hồ khác nhau (ADR-0040). Sinh ngoài quãng ấy thì không hiện gì.
 * `chiNho`: đang ở ô nhập, mới nhớ câu trả lời chứ chưa ghi vào hồ sơ (nút lưu của ô nhập sẽ ghi).
 */
import { computed, ref, watch } from "vue";
import { coDoiGio, hoiDoiGio, luuMui, muiCua, muiDangNhap, nhoMui } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";

const props = defineProps({ sinh: { type: String, default: "" }, chiNho: { type: Boolean, default: false } });
const du = ref(null);
const loi = ref("");
const dangLuu = ref(false);
const doi = ref(false);
const ten = `gdh-${Math.random().toString(36).slice(2, 8)}`;
const mui = computed(() => (props.chiNho ? muiDangNhap : muiCua)(props.sinh));
let luot = 0;

async function hoi() {
  const n = ++luot;
  loi.value = "";
  if (!coDoiGio(props.sinh)) { du.value = null; return; }
  try {
    const d = await hoiDoiGio(props.sinh, mui.value);
    if (n === luot) du.value = d;
  } catch {
    if (n === luot) { du.value = null; loi.value = "Chưa tra được đồng hồ năm ấy. Lá số vẫn xem được; bạn mở lại trang sau ít phút để xem giờ lập lá."; }
  }
}
watch(() => props.sinh, () => { du.value = null; doi.value = false; });
watch([() => props.sinh, mui], hoi, { immediate: true });

const gio = (s) => `${+s.slice(11, 13)} giờ${s.slice(14, 16) === "00" ? "" : ` ${s.slice(14, 16)}`}`;
const giay = computed(() => props.sinh.replace(" ", "T").slice(0, 16));
const cau = computed(() => {
  const d = du.value;
  if (!d) return "";
  if (d.can_hoi) return "Chưa chọn thì lá số tạm lập theo đúng giờ trên giấy.";
  if (!d.tru) return d.lua_chon.length ? `Đồng hồ nơi ấy theo múi giờ thứ 7 như bây giờ, nên lá số lập đúng theo giờ trên giấy, ${gio(giay.value)}.` : "";
  const ngay = d.lap_la.slice(0, 10) === giay.value.slice(0, 10) ? "" : ` ngày ${+d.lap_la.slice(8, 10)}/${+d.lap_la.slice(5, 7)}/${d.lap_la.slice(0, 4)}`;
  return `Lúc ấy đồng hồ chạy sớm ${d.tru} giờ. Giấy ghi ${gio(giay.value)} thì lá số lập theo ${gio(d.lap_la)}${ngay}.`;
});
const khac = computed(() => {
  const k = du.value?.khac?.[0];
  if (k === undefined) return "";
  return k ? `Quãng này các nguồn ghi khác nhau: có nguồn tính đồng hồ chạy sớm ${k} giờ.` : "Quãng này các nguồn ghi khác nhau: có nguồn cho là đồng hồ không chạy sớm.";
});
const hienChon = computed(() => du.value?.lua_chon?.length && (du.value.can_hoi || doi.value || props.chiNho));

async function chon(m) {
  loi.value = "";
  if (props.chiNho) { nhoMui(props.sinh, m); return; }
  dangLuu.value = true;
  try {
    await luuMui(props.sinh, m);
    doi.value = false;
  } catch {
    loi.value = loiDeHieu(500);
  } finally {
    dangLuu.value = false;
  }
}
</script>

<template>
  <div v-if="loi || (du && (hienChon || cau || khac))" class="gdh">
    <fieldset v-if="hienChon" :disabled="dangLuu">
      <legend>Lúc bạn sinh, hai nơi trong nước để đồng hồ khác nhau một giờ. Nơi sinh thuộc bên nào?</legend>
      <label v-for="c in du.lua_chon" :key="c.timezone"><input type="radio" :name="ten" :value="c.timezone" :checked="mui === c.timezone" @change="chon(c.timezone)" />{{ c.nhan }}</label>
    </fieldset>
    <p v-if="cau" role="status">{{ cau }} <button v-if="du.lua_chon.length && !hienChon" type="button" @click="doi = true">Đổi nơi sinh</button></p>
    <p v-if="khac">{{ khac }}</p>
    <details v-if="du?.ly_do"><summary>Vì sao?</summary><p>{{ du.ly_do }}</p><p>Nguồn: {{ du.nguon.join("; ") }}.</p></details>
    <p v-if="loi" role="alert">{{ loi }}</p>
  </div>
</template>

<style scoped>
.gdh { flex: 1 1 100%; margin-top: 10px; padding: 10px 12px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-cite-bg); color: var(--read-text); font-size: 0.95rem; line-height: 1.6; box-sizing: border-box; }
.gdh p { margin: 4px 0 0; font-size: inherit; line-height: inherit; }
.gdh > p:first-child { margin-top: 0; }
.gdh fieldset { border: 0; margin: 0; padding: 0; min-width: 0; }
.gdh legend { padding: 0; font-weight: 600; }
.gdh label { display: flex; flex-direction: row; align-items: center; gap: 10px; min-height: 44px; margin: 0; cursor: pointer; }
.gdh input { width: auto; padding: 0; min-height: 0; margin: 0; flex: none; accent-color: var(--read-rule); }
.gdh button { padding: 4px 6px; border: 0; background: none; color: var(--read-link); font: inherit; text-decoration: underline; cursor: pointer; }
.gdh summary { cursor: pointer; padding: 6px 0; color: var(--read-text-dim); }
</style>
