<script setup>
/** Bảng cho chủ trang: khách đi tới bước nào thì dừng, và lời góp ý (ADR-0031). */
import { computed, onMounted, ref, watch } from "vue";

const props = defineProps({ headers: { type: Object, default: () => ({}) } });
const DANH_GIA = { de_hieu: "Dễ hiểu", tam_duoc: "Tạm được", kho_hieu: "Khó hiểu" };
const soNgay = ref(30), kq = ref(null), loi = ref("");
let taiSeq = 0;
async function tai() {
  const s = ++taiSeq;
  loi.value = "";
  try {
    const r = await fetch(`/api/admin/buoc?so_ngay=${soNgay.value}`, { headers: props.headers, credentials: "include" });
    if (s !== taiSeq) return;
    if (!r.ok) throw new Error();
    const d = await r.json().catch(() => null);
    if (s !== taiSeq) return;
    if (!d || typeof d !== "object" || Array.isArray(d) || !Array.isArray(d.buoc)) {
      kq.value = null;
      loi.value = "Dữ liệu bảng chưa hợp lệ. Bấm tải lại sau ít phút.";
      return;
    }
    kq.value = {
      ...d,
      nguon: Array.isArray(d.nguon) ? d.nguon : [],
      gop_y: Array.isArray(d.gop_y) ? d.gop_y : [],
    };
  } catch { if (s === taiSeq) { kq.value = null; loi.value = "Chưa tải được bảng. Bấm tải lại sau ít phút."; } }
}
onMounted(tai);
watch(soNgay, tai);
const dau = computed(() => kq.value?.buoc?.[0]?.luot || 0);
const phan = (n) => (dau.value ? Math.round((n / dau.value) * 100) : 0);
</script>

<template>
  <section class="bd">
    <h3>Khách đi tới đâu thì dừng</h3>
    <p class="bd-phu">Mỗi lượt ghé tính một lần cho mỗi bước. Không đếm chủ trang. Sổ không giữ tên, ngày sinh hay địa chỉ mạng nào,
      nên một người ghé hai lần là hai lượt.</p>
    <label>Trong <select v-model.number="soNgay"><option :value="7">7 ngày</option><option :value="30">30 ngày</option><option :value="90">90 ngày</option></select></label>
    <button type="button" @click="tai">Tải lại</button>
    <p v-if="loi" role="alert">{{ loi }}</p>
    <template v-if="kq">
      <table>
        <thead><tr><th scope="col">Bước</th><th scope="col">Lượt</th><th scope="col">So với lượt mở trang</th><th scope="col">Trên điện thoại</th></tr></thead>
        <tbody>
          <tr v-for="b in kq.buoc" :key="b.ma">
            <th scope="row">{{ b.ten }}</th><td>{{ b.luot }}</td>
            <td><span class="bd-thanh"><i :style="{ width: `${Math.min(100, phan(b.luot))}%` }"></i></span> {{ phan(b.luot) }}%</td>
            <td>{{ b.dien_thoai }}</td>
          </tr>
        </tbody>
      </table>
      <template v-if="kq.nguon.length">
        <h4>Đến từ link nào</h4>
        <ul><li v-for="n in kq.nguon" :key="n.nguon">{{ n.nguon || "không ghi nguồn" }}: {{ n.luot }} lượt mở trang, {{ n.thay_la_so }} lượt thấy lá số</li></ul>
      </template>
      <h4>Lời góp ý</h4>
      <p v-if="!kq.gop_y.length">Chưa có góp ý nào.</p>
      <ul v-else><li v-for="(g, i) in kq.gop_y" :key="i"><b>{{ DANH_GIA[g.danh_gia] }}</b> · {{ g.ngay }}<template v-if="g.loi"><br />{{ g.loi }}</template></li></ul>
    </template>
  </section>
</template>

<style scoped>
.bd { color: var(--read-text); line-height: 1.6; }
.bd-phu { color: var(--read-text-soft); max-width: 70ch; }
.bd select, .bd button { width: auto; min-height: 40px; margin-right: 10px; padding: 6px 12px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-bg-soft); color: var(--read-text); font: inherit; }
.bd table { width: 100%; border-collapse: collapse; margin: 14px 0; }
.bd th, .bd td { padding: 8px 10px; border-bottom: 1px solid var(--read-border); text-align: left; font-weight: 400; font-variant-numeric: tabular-nums; }
.bd thead th { color: var(--read-text-dim); }
.bd-thanh { display: inline-block; width: 140px; max-width: 30vw; height: 10px; margin-right: 8px; border-radius: 4px; background: var(--read-bg-soft); vertical-align: middle; }
.bd-thanh i { display: block; height: 100%; border-radius: 4px; background: var(--read-han); }
.bd li { margin-bottom: 8px; overflow-wrap: anywhere; }
</style>
