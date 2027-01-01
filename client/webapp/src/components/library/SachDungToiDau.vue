<script setup>
/** Cuốn sách Tử Vi nào dùng tới đâu (ADR-0029). Số đếm lấy thẳng từ kho qua GET /api/tu-vi/danh-muc-sach, chỉ chủ hệ thống xem. */
import { computed, onMounted, ref } from "vue";

const d = ref(null);
const loi = ref("");
const loc = ref("");
onMounted(async () => {
  try {
    const r = await fetch("/api/tu-vi/danh-muc-sach");
    if (!r.ok) throw new Error(`máy chủ trả mã ${r.status}`);
    const body = await r.json().catch(() => null);
    if (!body || typeof body !== "object" || Array.isArray(body) || !body.tong || typeof body.tong !== "object" || Array.isArray(body.tong) || !Array.isArray(body.sach)) {
      throw new Error("Dữ liệu danh mục sách không hợp lệ.");
    }
    d.value = body;
  } catch (e) {
    loi.value = `Chưa mở được danh mục: ${e?.message || e}`;
  }
});
const cacBuoc = computed(() => {
  const tb = d.value?.tong?.theo_buoc;
  return tb && typeof tb === "object" && !Array.isArray(tb) ? Object.entries(tb).filter(([, n]) => n) : [];
});
const sach = computed(() => (d.value?.sach || []).filter(s => !loc.value || s.buoc_ten === loc.value));
const so = n => (n ?? 0).toLocaleString("vi-VN");
</script>

<template>
  <details class="sdt" open>
    <summary>Sách Tử Vi: cuốn nào dùng tới đâu</summary>
    <p v-if="loi" role="alert">{{ loi }}</p>
    <p v-else-if="!d">Đang đếm trong kho…</p>
    <template v-else>
      <p class="sdt-mo">
        {{ d.tong.bo }} bộ, đã gom {{ d.tong.ban_chep }} bản chép vào bản chính. Trong kho có {{ so(d.tong.cau_trong_kho) }} câu sách khác nhau,
        {{ so(d.tong.cau_vao_bai) }} câu có thể hiện trong bài luận khi lá số đúng thế sao.
      </p>
      <div class="sdt-loc" role="group" aria-label="Lọc theo bước">
        <button type="button" :aria-pressed="!loc" @click="loc = ''">Tất cả {{ d.tong.bo }}</button>
        <button v-for="[ten, n] in cacBuoc" :key="ten" type="button" :aria-pressed="loc === ten" @click="loc = ten">{{ ten }} {{ n }}</button>
      </div>
      <div class="sdt-cuon">
        <table>
          <thead><tr><th scope="col">Sách</th><th scope="col">Bước</th><th scope="col" class="so">Trang</th><th scope="col" class="so">Câu trong kho</th><th scope="col" class="so">Đã duyệt</th><th scope="col" class="so">Vào bài luận</th></tr></thead>
          <tbody>
            <tr v-for="s in sach" :key="s.ma">
              <th scope="row">
                {{ s.ten }}<small v-if="s.tac_gia">{{ s.tac_gia }}</small>
                <small v-if="s.ghi_chu">{{ s.ghi_chu }}</small>
                <small v-if="Array.isArray(s.ban_chep) && s.ban_chep.length">Còn {{ s.ban_chep.length }} bản chép trong thư viện.</small>
                <small v-if="s.trang_hong">{{ s.trang_hong }} trang quét hỏng.</small>
              </th>
              <td class="buoc">{{ s.buoc_ten }}</td>
              <td class="so">{{ s.trang ? so(s.trang) : "" }}</td>
              <td class="so">{{ s.kho ? so(s.kho.cau) : "" }}</td>
              <td class="so">{{ s.kho ? so(s.kho.duyet) : "" }}</td>
              <td class="so">{{ s.vao_bai ? so(s.vao_bai) : "" }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </details>
</template>

<style scoped>
.sdt { margin: 0 0 24px; padding: 16px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-surface); color: var(--read-text); }
.sdt > summary { cursor: pointer; font-weight: 700; color: var(--read-heading); }
.sdt-mo { max-width: 70ch; }
.sdt-loc { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
.sdt-loc button { min-height: 36px; padding: 4px 12px; border: 1px solid var(--read-border); border-radius: 6px; background: transparent; color: var(--read-text); cursor: pointer; }
.sdt-loc button[aria-pressed="true"] { border-color: var(--read-heading); color: var(--read-heading); font-weight: 700; }
.sdt-cuon { overflow-x: auto; }
table { width: 100%; min-width: 640px; border-collapse: collapse; }
th, td { padding: 8px; text-align: left; vertical-align: top; border-top: 1px solid var(--read-rule); font-weight: 400; }
thead th { font-weight: 700; color: var(--read-text-dim); border-top: 0; }
tbody th small { display: block; color: var(--read-text-dim); }
.buoc { white-space: nowrap; }
.so { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
</style>
