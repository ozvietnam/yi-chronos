<script setup>
// Danh sách câu sách khớp với lá số: nguyên văn + số trang + vì sao khớp + bao nhiêu lá cũng có.
// Dữ liệu do engine/bat_tu/so_doi_song.py dựng; thành phần này chỉ trình bày, không tự thêm lời.
defineProps({
  goi: { type: Object, required: true },        // { loi_sach, loi_sach_rong, tom_dem }
  tieuDe: { type: String, default: "Sách ghi về lá này" },
});
const TEN_LOAI = { khen: "Sách khen", dan: "Sách dặn dè chừng", ta: "Sách mô tả" };
function phanTram(x) {
  if (x === null || x === undefined) return "";
  if (x >= 10) return x.toFixed(0) + "%";
  if (x > 0 && x < 1) return x.toFixed(2).replace(".", ",") + "%";
  return x.toFixed(1).replace(".", ",") + "%";
}
</script>

<template>
  <div class="lg-block sg-khoi">
    <h5 class="lg-section-title">📖 {{ tieuDe }}</h5>
    <p v-if="goi.tom_dem" class="sg-dem">{{ goi.tom_dem.narrative }}</p>
    <p v-if="!goi.loi_sach?.length" class="sg-trong">
      Không có câu nào trong sổ khớp với lá này. Sổ chỉ chép những câu máy xét được bằng phép tính, nên
      trống ở đây không có nghĩa là sách không nói gì.
    </p>
    <article v-for="c in goi.loi_sach" :key="c.ma" class="sg-cau" :data-loai="c.loai">
      <header>
        <span class="sg-loai">{{ TEN_LOAI[c.loai] || c.loai }}</span>
        <small v-if="c.trang">tr. {{ c.trang }}</small>
      </header>
      <blockquote>«{{ c.cau }}»</blockquote>
      <p class="sg-vi-sao">{{ c.vi_sao }}</p>
      <p v-if="c.chi_cach_doc_mot" class="sg-mot-cach">Chỉ khớp theo cách đọc thứ nhất của lá ({{ goi.cach_doc_thu_hai.ten }} thì câu này không khớp).</p>
      <p v-if="c.cung_dieu_kien_voi?.length" class="sg-mot-cach" data-test="cung-dieu-kien-note">
        Cùng điều kiện gốc với {{ c.cung_dieu_kien_voi.length }} câu khác trong mục này (không phải dấu hiệu độc lập mới).
      </p>
      <p v-if="c.ty_le !== null && c.ty_le !== undefined" class="sg-ty-le">
        <template v-if="c.chia_nhom">Câu này xếp mọi lá số vào từng nhóm; khoảng {{ phanTram(c.ty_le) }} lá số ở cùng nhóm với lá này.</template>
        <template v-else>Khoảng {{ phanTram(c.ty_le) }} lá số cũng có dấu hiệu này.</template>
      </p>
    </article>
    <details v-if="goi.loi_sach_rong?.length" class="sg-rong">
      <summary>
        {{ goi.loi_sach_rong.length }} câu khớp với hơn một phần ba số lá (ít nói riêng về lá này)
      </summary>
      <article v-for="c in goi.loi_sach_rong" :key="c.ma" class="sg-cau sg-cau-rong" :data-loai="c.loai">
        <header>
          <span class="sg-loai">{{ TEN_LOAI[c.loai] || c.loai }}</span>
          <small><template v-if="c.trang">tr. {{ c.trang }} · </template>{{ phanTram(c.ty_le) }} lá số</small>
        </header>
        <blockquote>«{{ c.cau }}»</blockquote>
        <p class="sg-vi-sao">{{ c.vi_sao }}</p>
        <p v-if="c.chi_cach_doc_mot" class="sg-mot-cach">Chỉ khớp theo cách đọc thứ nhất của lá.</p>
      </article>
    </details>
    <div v-if="goi.cach_doc_thu_hai && (goi.cach_doc_thu_hai.bo.length || goi.cach_doc_thu_hai.them.length)" class="sg-doc-hai">
      <p class="sg-dem">{{ goi.cach_doc_thu_hai.narrative }}</p>
      <article v-for="c in goi.cach_doc_thu_hai.them" :key="'hai-' + c.ma" class="sg-cau sg-cau-hai" :data-loai="c.loai">
        <header>
          <span class="sg-loai">{{ TEN_LOAI[c.loai] || c.loai }} · theo cách đọc thứ hai</span>
          <small v-if="c.trang">tr. {{ c.trang }}</small>
        </header>
        <blockquote>«{{ c.cau }}»</blockquote>
        <p class="sg-vi-sao">{{ c.vi_sao }}</p>
      </article>
    </div>
  </div>
</template>

<style scoped>
.lg-section-title {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: var(--read-heading, inherit);
  font-weight: 700;
  letter-spacing: 0.3px;
}
.sg-dem, .sg-trong { font-size: 12.5px; color: var(--read-text-soft, rgba(230, 238, 245, 0.72)); margin: 0 0 8px; }
.sg-cau {
  border-left: 3px solid var(--read-border, rgba(148, 163, 184, 0.35));
  padding: 6px 10px;
  margin: 8px 0;
  background: var(--read-bg-soft, rgba(148, 163, 184, 0.05));
  border-radius: 0 6px 6px 0;
}
.sg-cau[data-loai="khen"] { border-left-color: rgba(90, 176, 122, 0.7); }
.sg-cau[data-loai="dan"] { border-left-color: rgba(232, 201, 90, 0.8); }
.sg-cau header { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.sg-loai { font-size: 12px; font-weight: 600; color: var(--read-heading, inherit); }
.sg-cau header small { font-size: 12px; color: var(--read-text-dim, rgba(230, 238, 245, 0.55)); }
.sg-cau blockquote {
  margin: 4px 0;
  padding: 0;
  border: 0;
  font-size: 13.5px;
  line-height: 1.55;
  color: var(--read-text, inherit);
}
.sg-vi-sao { margin: 2px 0 0; font-size: 12.5px; color: var(--read-text-soft, rgba(230, 238, 245, 0.72)); }
.sg-ty-le { margin: 2px 0 0; font-size: 12px; color: var(--read-text-dim, rgba(230, 238, 245, 0.55)); }
.sg-rong { margin-top: 10px; }
.sg-mot-cach { margin: 2px 0 0; font-size: 12px; font-style: italic; color: var(--read-text-dim, rgba(230, 238, 245, 0.55)); }
.sg-doc-hai { margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--read-border, rgba(148, 163, 184, 0.35)); }
.sg-cau-hai { border-left-style: dashed; }
.sg-rong summary { cursor: pointer; font-size: 12.5px; color: var(--read-text-soft, rgba(230, 238, 245, 0.72)); }
.sg-cau-rong { opacity: 0.85; }
</style>
