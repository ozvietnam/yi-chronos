<script setup>
/** Bài đọc sâu mười phần, hồ sơ nội bộ (decisions/0062), viết ở nền (ADR-0024). Mỗi bảng Tứ Hóa một bài riêng (ADR-0032). */
import { computed, onUnmounted, ref, watch } from "vue";
import BaiDocSau from "../BaiDocSau.vue";
import { useBaiDocSau } from "../../composables/useBaiDocSau.js";
import { phaiTuHoa, tenPhaiDangChon } from "../../composables/useTuHoaPhai.js";
import { isAuthenticated } from "../../stores/authStore.js";
import { khoaNguoi } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, hien: { type: Boolean, default: false } });
const emit = defineEmits(["ve-lai"]);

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

const XU_NOTICE_RE = /(?<![\p{L}])xu(?![\p{L}])(?!\s+hướng)|ví\s+(?:xu|đang\s+có|trung\s+tâm|của\s+bạn|nội\s+bộ)|mở\s+ví|trong\s+ví|từ\s+ví|không\s+đủ\s+xu|chưa\s+trừ\s+xu|không\s+trừ\s+xu|\b\d+\s*xu\b/iu;
const LOCKED_NOTICE = "Mục luận giải sâu này đang tạm khóa ở mặt tiền (chỉ dành cho hồ sơ nội bộ).";

function cleanBaiDocSauNotice(msg) {
  const s = typeof msg === "string" ? msg.trim() : "";
  if (!s) return "";
  return XU_NOTICE_RE.test(s) ? LOCKED_NOTICE : s;
}

const pheMenhSauLuuY = computed(() => cleanBaiDocSauNotice(pheMenhSau.value?.luu_y));
const pheMenhSauError = computed(() => cleanBaiDocSauNotice(pheMenhSau.value?.error));

// TỰ HIỆN bài đã lưu hoặc bài đang viết: chỉ hỏi, KHÔNG sinh mới.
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
  <!-- ── Luận giải SÂU (10 phần theo 10 bước · hồ sơ nội bộ) ── -->
  <section v-show="hien" class="phe-menh-sau-block">
    <header class="pms-head">
      <h4>🌟 Luận giải SÂU · 10 phần</h4>
      <div class="pms-status">
        <span class="pms-badge pms-price">Hồ sơ nội bộ</span>
        <small class="pms-remaining">Đã luận rồi → xem lại miễn phí</small>
      </div>
    </header>

    <p class="pms-intro">
      Đọc lá số theo <b>10 bước trong sách Toàn Thư</b>, dài hơn bản thường nhiều lần.
      Câu sách ở đầu mỗi phần là câu thật, có tên sách và số trang; phần nào không có câu hợp lá thì để trống.
      Bài viết chừng 3 phút, có thể đóng trang, mở lại sẽ thấy · lưu trong <b>hồ sơ nội bộ</b>.
    </p>

    <template v-if="!isAuthenticated">
      <div class="pms-locked-msg">
        <p>🔑 Bạn cần <b>đăng nhập</b> để dùng luận giải sâu (hồ sơ nội bộ).</p>
      </div>
    </template>

    <template v-else>
      <div class="pms-actions">
        <button v-if="(!pheMenhSau || pheMenhSau.error) && !pheMenhSauLoading" class="pms-btn" @click="loadPheMenhSau(false)">
          🌟 Tạo luận giải SÂU (hồ sơ nội bộ)
        </button>
        <button v-if="pheMenhSau && !pheMenhSau.error && !pheMenhSauLoading" class="pms-btn pms-regen" @click="loadPheMenhSau(true)">
          🔄 Viết lại (hồ sơ nội bộ)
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
      <p v-if="pheMenhSau?.luu_y" class="pms-error">⚠ Lần viết lại vừa rồi không thành, dưới đây là bài cũ. {{ pheMenhSauLuuY }}</p>

      <p v-if="pheMenhSau?.error" class="pms-error" role="alert">
        <template v-if="pheMenhSau.insufficientXu">
          {{ LOCKED_NOTICE }}
        </template>
        <template v-else>⚠ {{ pheMenhSauError }}</template>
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
/* ━━━━━━━━ Luận giải sâu (DeepSeek Pro — hồ sơ nội bộ) ━━━━━━━━ */
.phe-menh-sau-block {
  margin: 24px 0;
  padding: 18px 20px;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-bg-soft));
  border: 2px solid var(--read-border-strong);
  border-radius: 10px;
  position: relative;
}
.phe-menh-sau-block::before {
  content: "✨ SÂU";
  position: absolute; top: -12px; right: 16px;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg); padding: 2px 10px;
  border-radius: 12px; font-size: 11px;
  font-weight: 700; letter-spacing: 0.04em;
}
.pms-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.pms-head h4 { margin: 0; color: var(--read-han); font-size: 15px; }
.pms-status { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.pms-badge {
  padding: 3px 10px; border-radius: 12px;
  font-size: 11px; font-weight: 600;
}
.pms-price { background: var(--read-cite-bg); color: var(--read-han); border: 1px solid var(--read-rule); }
.pms-remaining { font-size: 11px; color: var(--read-text-dim); }
.pms-cache-note { font-size: 12px; color: var(--read-green); margin: 6px 0; }
.pms-intro {
  font-size: 12.5px; color: var(--read-text-soft);
  line-height: 1.6; margin: 8px 0;
}
.pms-intro b { color: var(--read-han); }
.pms-locked-msg {
  background: var(--read-overlay-subtle);
  border: 1px dashed var(--read-border-strong);
  border-radius: 6px;
  padding: 14px 16px; margin: 10px 0;
  font-size: 13px; color: var(--read-text-soft);
}
.pms-locked-msg b { color: var(--read-han); }
.pms-actions { display: flex; gap: 8px; margin: 10px 0; }
.pms-btn {
  background: var(--read-btn-grad);
  border: none; color: var(--read-btn-fg);
  padding: 8px 18px; border-radius: 6px;
  font-size: 13px; cursor: pointer; font-weight: 600;
  box-shadow: var(--read-btn-shadow);
  transition: transform 0.15s var(--ease-out-quart);
}
.pms-btn:hover { transform: translateY(-1px); }
.pms-regen { background: var(--read-cite-bg); border: 1px solid var(--read-rule); color: var(--read-han); box-shadow: none; }
.pms-loading { font-size: 13px; color: var(--read-han); font-style: italic; padding: 12px; }
.pms-error { font-size: 12.5px; color: var(--read-vermilion-text); padding: 10px; background: var(--read-vermilion-soft); border-radius: 4px; }
.pms-content { display: flex; flex-direction: column; gap: 10px; margin-top: 12px; }
.pms-section {
  padding: 12px 14px;
  background: var(--read-surface);
  border-left: 3px solid var(--read-rule);
  border-radius: 0 6px 6px 0;
  transition: background 0.18s var(--ease-out-quart);
}
.pms-section.pms-collapsed { padding: 8px 14px; }
.pms-section.pms-collapsed:hover { background: var(--read-overlay-hover); }
.pms-section-header {
  display: flex; align-items: center; justify-content: space-between;
  cursor: pointer; gap: 12px;
}
.pms-section-header h5 { margin: 0; color: var(--read-heading); font-size: 13.5px; font-weight: 600; flex: 1; }
.pms-section-controls { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.pms-section-len { color: var(--read-text-faint); font-size: 10.5px; }
.pms-copy-btn {
  background: transparent; border: 1px solid var(--read-border);
  color: var(--read-han); padding: 1px 6px; border-radius: 3px;
  cursor: pointer; font-size: 11px; transition: background 0.15s var(--ease-out-quart);
}
.pms-copy-btn:hover { background: var(--read-overlay-hover); }
.pms-toggle { color: var(--read-han); font-size: 14px; }
.pms-section-body {
  margin-top: 10px;
  font-size: 13.5px; line-height: 1.75;
  color: var(--read-text);
  font-family: "Charter", "Iowan Old Style", "Times New Roman", Georgia, serif;
}
.pms-section-body p {
  margin: 0 0 10px;
}
.pms-section-body strong { color: var(--read-heading); font-weight: 700; }
.pms-section-body em { color: var(--read-han); }
.pms-paradigm {
  margin: 10px 0 0; padding: 8px 12px;
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-jade);
  font-size: 11.5px; color: var(--read-text-soft);
  line-height: 1.55; font-style: italic;
  border-radius: 0 3px 3px 0;
}
</style>
