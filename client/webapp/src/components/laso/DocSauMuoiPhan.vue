<script setup>
/** Bài đọc sâu mười phần, trả bằng xu, viết ở nền (ADR-0024). Mỗi bảng Tứ Hóa một bài riêng (ADR-0031). */
import { onUnmounted, ref, watch } from "vue";
import BaiDocSau from "../BaiDocSau.vue";
import { useBaiDocSau } from "../../composables/useBaiDocSau.js";
import { phaiTuHoa, tenPhaiDangChon } from "../../composables/useTuHoaPhai.js";
import { isAuthenticated } from "../../stores/authStore.js";
import { khoaNguoi } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, hien: { type: Boolean, default: false } });
const emit = defineEmits(["ve-lai"]);

const PHE_MENH_SAU_XU = 99;       // owner miễn · đã có bản lưu → xem lại miễn phí
const TEN_PHAN = {                // [tên trên màn hình, tên khi sao chép]
  dinh_thoi_khac: ["1️⃣ Định thời khắc", "1. Định thời khắc"],
  khoi_bat_tu: ["2️⃣ Khởi Bát Tự (Tứ Trụ)", "2. Khởi Bát Tự"],
  lap_cach_dung_than: ["3️⃣ Lập cách · Dụng thần", "3. Lập cách · Dụng thần"],
  bai_tinh_than: ["4️⃣ Bài tinh thần (14 chính tinh)", "4. Bài tinh thần"],
  lap_toa_menh: ["5️⃣ Lập tọa Mệnh", "5. Lập tọa Mệnh"],
  dai_van_phan_tich: ["6️⃣ Đại Vận phân tích", "6. Đại Vận phân tích"],
  dai_han_luu_nien: ["7️⃣ Đại Hạn + Lưu Niên", "7. Đại Hạn + Lưu Niên"],
  tu_hoa_dien_giai: ["8️⃣ Tứ Hóa diễn giải sâu", "8. Tứ Hóa diễn giải"],
  hi_ky_canh_bao: ["9️⃣ Hỉ kỵ + Cảnh báo", "9. Hỉ kỵ + Cảnh báo"],
  ket_tam_an: ["🔟 Kết tâm an", "10. Kết tâm an"],
};

const { bai: pheMenhSau, dangViet: pheMenhSauLoading, giay: pheMenhSauGiay, bangKhac: pheMenhSauBangKhac, xem, viet, dung } = useBaiDocSau();
onUnmounted(dung);

// TỰ HIỆN bài đã mua hoặc bài đang viết: chỉ hỏi, KHÔNG sinh mới, KHÔNG trừ xu.
// CEO 2026-07-31: "trước luận giải rồi thì sau không trừ phí, phải tìm được kết quả cũ, tại sao giờ vẫn phải bấm lại?"
watch([() => props.laSo, khoaNguoi, phaiTuHoa], () => xem(isAuthenticated.value ? khoaNguoi() : null), { immediate: true });

function loadPheMenhSau(force = false) {
  return viet(khoaNguoi(), force);
}

// Bài đã mua nằm ở bảng Tứ Hóa khác: chuyển sang bảng ấy, lá số vẽ lại, bài tự hiện.
function xemBaiBangKhac(ma) {
  phaiTuHoa.value = ma;
  emit("ve-lai");
}

const collapsedSections = ref(new Set());
function togglePmsSection(key) {
  const s = new Set(collapsedSections.value);
  if (!s.delete(key)) s.add(key);
  collapsedSections.value = s;
}

async function copyPmsSection(key, content) {
  try {
    await navigator.clipboard.writeText(`## ${TEN_PHAN[key]?.[1] || key}\n\n${content}`);
  } catch (e) {
    console.warn("Copy failed", e);
  }
}
</script>

<template>
  <!-- ── Luận giải SÂU (10 phần theo 10 bước · trả bằng XU) ── -->
  <section v-show="hien" class="phe-menh-sau-block">
    <header class="pms-head">
      <h4>🌟 Luận giải SÂU · 10 phần</h4>
      <div class="pms-status">
        <span class="pms-badge pms-price">{{ PHE_MENH_SAU_XU }} xu</span>
        <small class="pms-remaining">Đã luận rồi → xem lại miễn phí</small>
      </div>
    </header>

    <p class="pms-intro">
      Đọc lá số theo <b>10 bước trong sách Toàn Thư</b>, dài hơn bản thường nhiều lần.
      Câu sách ở đầu mỗi phần là câu thật, có tên sách và số trang; phần nào không có câu hợp lá thì để trống.
      Bài viết chừng 3 phút, có thể đóng trang, mở lại sẽ thấy · <b>{{ PHE_MENH_SAU_XU }} xu</b> mỗi lần viết mới, viết xong mới trừ.
    </p>

    <template v-if="!isAuthenticated">
      <div class="pms-locked-msg">
        <p>🔑 Anh cần <b>đăng nhập</b> để dùng luận giải sâu (trừ xu từ ví).</p>
      </div>
    </template>

    <template v-else>
      <div class="pms-actions">
        <button v-if="(!pheMenhSau || pheMenhSau.error) && !pheMenhSauLoading" class="pms-btn" @click="loadPheMenhSau(false)">
          🌟 Tạo luận giải SÂU ({{ PHE_MENH_SAU_XU }} xu)
        </button>
        <button v-if="pheMenhSau && !pheMenhSau.error && !pheMenhSauLoading" class="pms-btn pms-regen" @click="loadPheMenhSau(true)">
          🔄 Viết lại (-{{ PHE_MENH_SAU_XU }} xu)
        </button>
      </div>

      <p v-if="pheMenhSauLoading" class="pms-loading">
        ⏳ Đang viết bài{{ pheMenhSauGiay >= 60 ? `, được ${Math.floor(pheMenhSauGiay / 60)} phút` : "" }}. Thường mất chừng 3 phút, có khi lâu hơn.
        Có thể đóng trang; mở lại lá số này sẽ thấy bài.
      </p>

      <p v-for="b in pheMenhSauBangKhac" :key="b.ma" class="pms-cache-note">
        Lá này đã có bài viết theo bảng Tứ Hóa «{{ b.ten }}».
        <button class="pms-btn pms-regen" @click="xemBaiBangKhac(b.ma)">Xem bài ấy (miễn phí)</button>
      </p>
      <p v-if="tenPhaiDangChon && !pheMenhSauLoading && !pheMenhSau?.phe_menh_sau" class="pms-cache-note">
        Bài sẽ viết theo bảng Tứ Hóa «{{ tenPhaiDangChon }}» đang chọn ở lá số.
      </p>
      <p v-if="pheMenhSau?.tu_hoa_bang" class="pms-cache-note">Bài này viết theo bảng Tứ Hóa «{{ pheMenhSau.tu_hoa_bang }}».</p>
      <p v-if="pheMenhSau?.from_cache" class="pms-cache-note">
        ✅ Bản đã lưu — xem lại miễn phí
      </p>
      <p v-if="pheMenhSau?.luu_y" class="pms-error">⚠ Lần viết lại vừa rồi không thành, dưới đây là bài cũ. {{ pheMenhSau.luu_y }}</p>

      <p v-if="pheMenhSau?.error" class="pms-error">
        <template v-if="pheMenhSau.insufficientXu">
          💰 Không đủ xu — cần {{ pheMenhSau.need }} xu, ví đang có {{ pheMenhSau.have }} xu.
        </template>
        <template v-else>⚠ {{ pheMenhSau.error }}</template>
      </p>

      <div v-if="pheMenhSau?.phe_menh_sau && !pheMenhSau.error" class="pms-content">
        <article v-for="(content, key) in pheMenhSau.phe_menh_sau" :key="key"
                 v-show="!key.startsWith('_')"
                 class="pms-section" :class="{ 'pms-collapsed': collapsedSections.has(key) }">
          <header class="pms-section-header" @click="togglePmsSection(key)">
            <h5>{{ TEN_PHAN[key]?.[0] || key }}</h5>
            <div class="pms-section-controls">
              <small class="pms-section-len">{{ (content?.length || 0).toLocaleString() }} ký tự</small>
              <button class="pms-copy-btn" @click.stop="copyPmsSection(key, content)" :title="'Copy section'">📋</button>
              <span class="pms-toggle">{{ collapsedSections.has(key) ? '▸' : '▾' }}</span>
            </div>
          </header>
          <div v-if="!collapsedSections.has(key)" class="pms-section-body"><BaiDocSau :text="content" /></div>
        </article>
        <p class="pms-paradigm">💡 {{ pheMenhSau.paradigm_note }}</p>
      </div>
    </template>
  </section>
</template>

<style scoped>
/* ━━━━━━━━ Luận giải sâu (DeepSeek Pro — trả bằng XU) ━━━━━━━━ */
.phe-menh-sau-block {
  margin: 24px 0;
  padding: 18px 20px;
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.08), rgba(20, 30, 45, 0.5));
  border: 2px solid rgba(245, 158, 11, 0.4);
  border-radius: 10px;
  position: relative;
}
.phe-menh-sau-block::before {
  content: "✨ SÂU";
  position: absolute; top: -12px; right: 16px;
  background: linear-gradient(135deg, #f59e0b, #fbbf24);
  color: #1a1a1a; padding: 2px 10px;
  border-radius: 12px; font-size: 11px;
  font-weight: 700; letter-spacing: 0.04em;
}
.pms-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.pms-head h4 { margin: 0; color: #fbbf24; font-size: 15px; }
.pms-status { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.pms-badge {
  padding: 3px 10px; border-radius: 12px;
  font-size: 11px; font-weight: 600;
}
.pms-price { background: rgba(245, 158, 11, 0.18); color: #fbbf24; border: 1px solid #f59e0b; }
.pms-remaining { font-size: 11px; color: rgba(230, 238, 245, 0.7); }
.pms-cache-note { font-size: 12px; color: #88d39e; margin: 6px 0; }
.pms-intro {
  font-size: 12.5px; color: rgba(230, 238, 245, 0.85);
  line-height: 1.6; margin: 8px 0;
}
.pms-intro b { color: #fbbf24; }
.pms-locked-msg {
  background: rgba(148, 163, 184, 0.08);
  border: 1px dashed rgba(148, 163, 184, 0.4);
  border-radius: 6px;
  padding: 14px 16px; margin: 10px 0;
  font-size: 13px; color: rgba(230, 238, 245, 0.8);
}
.pms-locked-msg b { color: #fbbf24; }
.pms-actions { display: flex; gap: 8px; margin: 10px 0; }
.pms-btn {
  background: linear-gradient(135deg, #d97706, #f59e0b);
  border: none; color: white;
  padding: 8px 18px; border-radius: 6px;
  font-size: 13px; cursor: pointer; font-weight: 600;
  box-shadow: 0 2px 8px rgba(245, 158, 11, 0.3);
  transition: transform 0.15s;
}
.pms-btn:hover { transform: translateY(-1px); }
.pms-regen { background: rgba(245, 158, 11, 0.2); border: 1px solid #f59e0b; color: #fbbf24; box-shadow: none; }
.pms-loading { font-size: 13px; color: #fbbf24; font-style: italic; padding: 12px; }
.pms-error { font-size: 12.5px; color: #f5b08c; padding: 10px; background: rgba(214, 90, 74, 0.08); border-radius: 4px; }
.pms-content { display: flex; flex-direction: column; gap: 10px; margin-top: 12px; }
.pms-section {
  padding: 12px 14px;
  background: rgba(0, 0, 0, 0.22);
  border-left: 3px solid #fbbf24;
  border-radius: 0 6px 6px 0;
  transition: background 0.18s;
}
.pms-section.pms-collapsed { padding: 8px 14px; }
.pms-section.pms-collapsed:hover { background: rgba(0, 0, 0, 0.32); }
.pms-section-header {
  display: flex; align-items: center; justify-content: space-between;
  cursor: pointer; gap: 12px;
}
.pms-section-header h5 { margin: 0; color: #fcd34d; font-size: 13.5px; font-weight: 600; flex: 1; }
.pms-section-controls { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.pms-section-len { color: rgba(230, 238, 245, 0.45); font-size: 10.5px; }
.pms-copy-btn {
  background: transparent; border: 1px solid rgba(252, 211, 77, 0.3);
  color: #fbbf24; padding: 1px 6px; border-radius: 3px;
  cursor: pointer; font-size: 11px; transition: background 0.15s;
}
.pms-copy-btn:hover { background: rgba(252, 211, 77, 0.15); }
.pms-toggle { color: #fbbf24; font-size: 14px; }
.pms-section-body {
  margin-top: 10px;
  font-size: 13.5px; line-height: 1.75;
  color: var(--text-secondary, rgba(230, 238, 245, 0.92));
  font-family: "Charter", "Iowan Old Style", "Times New Roman", Georgia, serif;
}
.pms-section-body p {
  margin: 0 0 10px;
}
.pms-section-body strong { color: #fde68a; font-weight: 700; }
.pms-section-body em { color: rgba(252, 211, 77, 0.85); }
.pms-paradigm {
  margin: 10px 0 0; padding: 8px 12px;
  background: rgba(91, 229, 211, 0.06);
  border-left: 2px solid #5be5d3;
  font-size: 11.5px; color: rgba(230, 238, 245, 0.78);
  line-height: 1.55; font-style: italic;
  border-radius: 0 3px 3px 0;
}
</style>
