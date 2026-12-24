<script setup>
// "Vì sao lá này đọc như vậy": đi từ cách lập lá tới cách đọc (ADR-0042).
// Dữ liệu do engine/bat_tu/nguyen_ly.py dựng cho từng lá; thành phần này chỉ trình bày, không tự thêm lời.
defineProps({ goi: { type: Object, required: true } });   // { mo, buoc: [...], ve_so_do }
const phanTram = ([tot, tong]) => Math.round((100 * tot) / tong);
const PHE = [["minh", "Vận phe mình"], ["kia", "Vận phe kia"]];
const TEN_BAC = { sach: "Sách nói thẳng", do: "Máy đo trên lời sách", suy: "Ghép từ lời sách", gia_dinh: "Tiền đề, chưa chứng minh" };
</script>

<template>
  <section class="nl-khoi" data-test="nguyen-ly">
    <p class="nl-mo">{{ goi.mo }}</p>
    <details v-for="(b, i) in goi.buoc" :key="b.ma" class="nl-buoc" :data-ma="b.ma" :data-bac="b.bac" :open="i === 0">
      <summary><strong>{{ b.tieu_de }}</strong><small class="nl-bac">{{ TEN_BAC[b.bac] }}</small></summary>
      <p v-if="b.mo">{{ b.mo }}</p>
      <ul v-if="b.loi.length > 2"><li v-for="(l, k) in b.loi" :key="k">{{ l }}</li></ul>
      <template v-else><p v-for="(l, k) in b.loi" :key="k">{{ l }}</p></template>
      <ul v-if="b.muc" class="nl-muc">
        <li v-for="m in b.muc" :key="m.than">
          <span>{{ m.quan_he }} · {{ m.than }}</span><b>{{ m.hanh }}</b><span>{{ m.phan_tram }}%</span>
        </li>
      </ul>
      <figure v-if="b.hinh" class="nl-hinh" data-test="nguyen-ly-hinh">
        <figcaption>
          Bao nhiêu phần trăm lời bình khen vận ấy, xếp theo phe mình nhiều hay ít
          <span class="nl-chu-giai"><span v-for="[ma, ten] in PHE" :key="ma"><i :data-phe="ma"></i>{{ ten }}</span></span>
        </figcaption>
        <div v-for="h in b.hinh" :key="h.khoang" class="nl-khoang" :data-la-nay="h.la_nay || null">
          <span class="nl-ten-khoang">{{ h.khoang }}<small v-if="h.la_nay">lá này</small></span>
          <div class="nl-hai-thanh">
            <div v-for="[ma, ten] in PHE" :key="ma" class="nl-thanh" :title="`${ten}, phe mình ${h.khoang}: khen ${h[ma][0]} trên ${h[ma][1]} lời`">
              <span class="nl-ranh"><i :data-phe="ma" :style="{ width: phanTram(h[ma]) + '%' }"></i></span>
              <span class="nl-so">{{ phanTram(h[ma]) }}% <small>({{ h[ma][0] }}/{{ h[ma][1] }})</small></span>
            </div>
          </div>
        </div>
      </figure>
      <p v-if="b.khac_dung_than" class="nl-khac" data-test="nguyen-ly-khac">{{ b.khac_dung_than }}</p>
      <p v-if="b.ket">{{ b.ket }}</p>
      <blockquote v-for="t in b.trich" :key="t.nghia">
        <span v-if="t.han" lang="zh-Hant" class="nl-han">{{ t.han }}</span>
        <span>{{ t.nghia }}</span>
        <cite>{{ t.nguon }}</cite>
      </blockquote>
      <p v-if="b.bac === 'do'" class="nl-do">{{ goi.ve_so_do }}</p>
    </details>
  </section>
</template>

<style scoped>
.nl-khoi { display: grid; gap: 8px; margin-bottom: 14px; }
.nl-mo, .nl-do { margin: 0; color: var(--read-text-dim); font-size: calc(0.86rem * var(--reading-scale, 1)); line-height: 1.6; }
.nl-buoc { border: 1px solid var(--read-border); border-radius: 8px; padding: 10px 12px; }
.nl-buoc summary { cursor: pointer; color: var(--read-text); }
.nl-bac { margin-left: 8px; color: var(--read-text-dim); }
.nl-buoc p, .nl-buoc li { color: var(--read-text); font-size: calc(0.93rem * var(--reading-scale, 1)); line-height: 1.65; }
.nl-buoc p { margin: 8px 0 0; }
.nl-han { color: var(--read-han); font-size: 1.05em; }
.nl-buoc .nl-do { color: var(--read-text-dim); font-size: calc(0.84rem * var(--reading-scale, 1)); }
.nl-buoc ul { margin: 8px 0 0; padding-left: 18px; }
.nl-buoc .nl-muc { list-style: none; padding: 0; display: grid; gap: 4px; }
.nl-muc li { display: grid; grid-template-columns: 1fr 4rem 3rem; gap: 8px; }
.nl-muc li span:last-child { text-align: right; }
.nl-hinh { margin: 12px 0 0; display: grid; gap: 8px; }
.nl-hinh figcaption { color: var(--read-text-dim); font-size: calc(0.86rem * var(--reading-scale, 1)); line-height: 1.5; }
.nl-chu-giai { display: flex; gap: 16px; margin-top: 4px; }
.nl-chu-giai i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; }
.nl-hinh i[data-phe="minh"] { background: #338ced; }
.nl-hinh i[data-phe="kia"] { background: #e76624; }
.nl-khoang { display: grid; grid-template-columns: 5.2rem 1fr; gap: 10px; align-items: center; padding: 4px 6px; border-radius: 6px; }
.nl-khoang[data-la-nay] { background: var(--read-note-bg); }
.nl-ten-khoang { color: var(--read-text); font-size: 0.86rem; display: grid; }
.nl-hinh small { color: var(--read-text-dim); }
.nl-hai-thanh { display: grid; gap: 2px; }
.nl-thanh { display: grid; grid-template-columns: 1fr 6.6rem; gap: 8px; align-items: center; }
.nl-ranh i { display: block; height: 10px; border-radius: 0 4px 4px 0; }
.nl-so { color: var(--read-text); font-size: 0.82rem; font-variant-numeric: tabular-nums; }
.nl-khac { border-left: 3px solid var(--read-note-accent); padding-left: 10px; }
.nl-buoc blockquote { margin: 10px 0 0; padding-left: 10px; border-left: 2px solid var(--read-border); display: grid; gap: 2px;
  color: var(--read-text); font-size: calc(0.9rem * var(--reading-scale, 1)); line-height: 1.6; }
.nl-buoc cite { color: var(--read-text-dim); font-size: 0.86em; }
</style>
