<script setup>
import { computed, ref, watch } from "vue";

const props = defineProps({
  songLa: {
    type: Object,
    required: true,
  },
  initialConvention: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["select-convention"]);

const answers = ref({});
watch(() => props.songLa, () => {
  answers.value = {};
});
const selectedConvention = ref(props.initialConvention || "");
watch(() => props.initialConvention, (val) => {
  selectedConvention.value = val || "";
});

const questions = computed(() => props.songLa?.cau_hoi_hieu_chuan || []);
const soSanh = computed(() => props.songLa?.so_sanh || {});
const pheC = computed(() => props.songLa?.phe_c_tham_chieu || null);

const tally = computed(() => {
  let diemA = 0;
  let diemB = 0;
  let khongRo = 0;
  for (const q of questions.value) {
    const v = answers.value[q.id];
    if (v === "A") diemA += 1;
    else if (v === "B") diemB += 1;
    else if (v === "khong_ro") khongRo += 1;
  }
  const answered = diemA + diemB + khongRo;
  let khuyenNghi = "chua_du_bang_chung";
  if (answered > 0 && diemA > diemB) khuyenNghi = "sang_ngay_moi";
  else if (answered > 0 && diemB > diemA) khuyenNghi = "giu_ngay_goc";
  return { diemA, diemB, khongRo, answered, khuyenNghi };
});

const khuyenNghiLabel = computed(() => {
  if (tally.value.khuyenNghi === "sang_ngay_moi") return "Nghiêng về Lá A (sang ngày mới)";
  if (tally.value.khuyenNghi === "giu_ngay_goc") return "Nghiêng về Lá B (giữ ngày gốc)";
  return "Chưa đủ bằng chứng phân biệt";
});

function formatStars(arr) {
  return Array.isArray(arr) && arr.length ? arr.join(" · ") : "Vô chính diệu";
}

function chooseConvention(conv) {
  selectedConvention.value = conv;
  emit("select-convention", conv);
}
</script>

<template>
  <section class="sl-card" aria-label="Song Lá Giờ Dạ Tý">
    <header class="sl-header">
      <div>
        <h3 class="sl-title">Song Lá Giờ Dạ Tý (23:00–00:00)</h3>
        <p class="sl-subtitle">
          Khung 23h chia các phần mềm Tử Vi thành 2 quy ước ngày âm. Trùng chính tinh:
          <strong>{{ soSanh.chinh_tinh_trung_nhau ?? "—" }}/{{ soSanh.chinh_tinh_tong ?? 14 }}</strong> sao.
        </p>
      </div>
      <span class="sl-badge">Đối chiếu lịch pháp · Không phán số</span>
    </header>

    <div class="sl-note">
      {{ songLa.epistemic_note || "3 câu đối chiếu dựa trên kinh nghiệm cổ nhân giúp chọn quy ước lịch pháp gần quá khứ hơn, không phải phán định số phận." }}
    </div>

    <div class="sl-pair">
      <article class="sl-pane" :class="{ chosen: selectedConvention === 'sang_ngay_moi' }">
        <div class="sl-pane-head">
          <h4>{{ songLa.la_a?.nhan || "Lá A — Sang ngày mới" }}</h4>
          <span class="sl-chip-a">Mặc định</span>
        </div>
        <p class="sl-meta">
          <strong>{{ songLa.la_a?.ngay_am }}</strong> ·
          <strong>{{ songLa.la_a?.cuc_name }}</strong>
        </p>
        <p class="sl-meta">
          Mệnh: <strong>{{ songLa.la_a?.menh_branch }}</strong> ·
          Thân: <strong>{{ songLa.la_a?.than_branch }}</strong> ·
          Tử Vi: <strong>{{ songLa.la_a?.tu_vi_branch }}</strong>
        </p>
        <dl class="sl-dl">
          <div v-for="row in soSanh.cung_chinh_doi_chieu || []" :key="`a-${row.cung}`" class="sl-dl-row">
            <dt>{{ row.cung }}</dt>
            <dd>{{ formatStars(row.sao_a) }}</dd>
          </div>
        </dl>
        <button type="button" class="sl-btn-choose sl-choose-a" @click="chooseConvention('sang_ngay_moi')">
          {{ selectedConvention === "sang_ngay_moi" ? "Đang chọn Lá A" : "Chọn Lá A (sang ngày mới)" }}
        </button>
      </article>

      <article class="sl-pane" :class="{ chosen: selectedConvention === 'giu_ngay_goc' }">
        <div class="sl-pane-head">
          <h4>{{ songLa.la_b?.nhan || "Lá B — Giữ ngày gốc" }}</h4>
          <span class="sl-chip-b">Dạ Tý giữ ngày</span>
        </div>
        <p class="sl-meta">
          <strong>{{ songLa.la_b?.ngay_am }}</strong> ·
          <strong>{{ songLa.la_b?.cuc_name }}</strong>
        </p>
        <p class="sl-meta">
          Mệnh: <strong>{{ songLa.la_b?.menh_branch }}</strong> ·
          Thân: <strong>{{ songLa.la_b?.than_branch }}</strong> ·
          Tử Vi: <strong>{{ songLa.la_b?.tu_vi_branch }}</strong>
        </p>
        <dl class="sl-dl">
          <div v-for="row in soSanh.cung_chinh_doi_chieu || []" :key="`b-${row.cung}`" class="sl-dl-row">
            <dt>{{ row.cung }}</dt>
            <dd>{{ formatStars(row.sao_b) }}</dd>
          </div>
        </dl>
        <button type="button" class="sl-btn-choose sl-choose-b" @click="chooseConvention('giu_ngay_goc')">
          {{ selectedConvention === "giu_ngay_goc" ? "Đang chọn Lá B" : "Chọn Lá B (giữ ngày gốc)" }}
        </button>
      </article>
    </div>

    <div v-if="pheC && songLa.trong_khung_da_ty !== false" class="sl-phec">
      <strong>Lưu ý biên giờ Hợi (Phe C):</strong>
      Nếu phần mềm cắt ngày/giờ ở <code>00:00</code> hoặc kinh độ cực Tây đưa giờ mặt trời thật về trước 23:00 →
      <strong>{{ pheC.cuc_name }}</strong>, Mệnh <strong>{{ pheC.menh_branch }}</strong>, Tử Vi tại <strong>{{ pheC.tu_vi_branch }}</strong>
      <span v-if="pheC.doi_cuc_so_voi_a"> (đổi cả Cục so với Lá A)</span>.
    </div>

    <div v-if="songLa.khong_can_phan_biet" class="sl-summary">
      <strong>Hai lá trùng khớp 14/14 chính tinh:</strong> Không cần tách câu hỏi hiệu chuẩn.
    </div>

    <section v-else class="sl-cal" aria-label="Ba câu hỏi hiệu chuẩn quá khứ">
      <div class="sl-cal-head">
        <h4>3 câu hỏi hiệu chuẩn sự kiện quá khứ</h4>
        <div class="sl-score" role="status">
          Lá A: <strong>{{ tally.diemA }}/{{ questions.length || 3 }}</strong> ·
          Lá B: <strong>{{ tally.diemB }}/{{ questions.length || 3 }}</strong>
          <span v-if="tally.khongRo"> · Chưa rõ: {{ tally.khongRo }}</span>
        </div>
      </div>

      <article v-for="(q, idx) in questions" :key="q.id" class="sl-q">
        <p class="sl-q-title"><strong>Câu {{ idx + 1 }} — {{ q.truc }}</strong></p>
        <p class="sl-q-body">{{ q.cau_hoi }}</p>
        <div class="sl-hints">
          <p class="sl-hint"><strong>Lá A:</strong> {{ q.goi_y_a }}</p>
          <p class="sl-hint"><strong>Lá B:</strong> {{ q.goi_y_b }}</p>
        </div>
        <div class="sl-opts" role="radiogroup" :aria-label="q.truc">
          <label v-for="opt in q.lua_chon" :key="opt.ma" class="sl-opt">
            <input
              type="radio"
              :name="`song-la-${q.id}`"
              :value="opt.ma"
              v-model="answers[q.id]"
              :class="`sl-radio-${idx + 1}-${opt.ma}`"
            />
            <span>{{ opt.nhan }}</span>
          </label>
        </div>
      </article>

      <div class="sl-summary" v-if="tally.answered > 0">
        <strong>Kết quả đối chiếu tạm thời:</strong> {{ khuyenNghiLabel }}.
        <span class="sl-muted">Chỉ là tham khảo kinh nghiệm cổ nhân — bạn tự chọn lá để lưu.</span>
      </div>
    </section>
  </section>
</template>

<style scoped>
.sl-card {
  background: var(--read-surface);
  color: var(--read-text);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 18px;
}
.sl-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.sl-title { margin: 0 0 4px; font-size: 1.15rem; color: var(--read-heading); }
.sl-subtitle { margin: 0; font-size: 0.88rem; color: var(--read-text-soft); }
.sl-badge {
  background: var(--read-note-bg);
  color: var(--read-green);
  border: 1px solid var(--read-border);
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 0.76rem;
  font-weight: 600;
  white-space: nowrap;
}
.sl-note {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-cite-accent);
  color: var(--read-text-soft);
  padding: 8px 12px;
  font-size: 0.84rem;
  margin-bottom: 12px;
}
.sl-pair {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}
.sl-pane {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.sl-pane.chosen {
  border-color: var(--read-han);
  box-shadow: inset 0 0 0 1px var(--read-border-strong);
}
.sl-pane-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.sl-pane-head h4 { margin: 0; font-size: 0.94rem; color: var(--read-heading); }
.sl-chip-a, .sl-chip-b {
  font-size: 0.72rem;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  white-space: nowrap;
}
.sl-chip-a { background: var(--read-note-bg); color: var(--read-green); }
.sl-chip-b { background: var(--read-cite-bg); color: var(--read-han); }
.sl-meta { margin: 0; font-size: 0.83rem; color: var(--read-text-soft); }
.sl-dl { margin: 4px 0; display: flex; flex-direction: column; gap: 4px; }
.sl-dl-row {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  font-size: 0.82rem;
  border-bottom: 1px dashed var(--read-border);
  padding-bottom: 2px;
}
.sl-dl-row dt { color: var(--read-text-dim); }
.sl-dl-row dd { margin: 0; color: var(--read-text); text-align: right; }
.sl-btn-choose {
  margin-top: auto;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  padding: 7px 12px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.84rem;
}
.sl-phec {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 0.82rem;
  color: var(--read-text-soft);
  margin-bottom: 12px;
}
.sl-cal {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 12px;
}
.sl-cal-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}
.sl-cal-head h4 { margin: 0; color: var(--read-heading); font-size: 0.96rem; }
.sl-score { font-size: 0.84rem; color: var(--read-han); }
.sl-q {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px;
  margin-bottom: 8px;
}
.sl-q-title { margin: 0 0 4px; font-size: 0.86rem; color: var(--read-heading); }
.sl-q-body { margin: 0 0 6px; font-size: 0.84rem; color: var(--read-text); }
.sl-hints { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 6px; margin-bottom: 6px; }
.sl-hint { margin: 0; font-size: 0.8rem; color: var(--read-text-soft); }
.sl-opts { display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.82rem; color: var(--read-text); }
.sl-opt { display: inline-flex; align-items: center; gap: 4px; cursor: pointer; }
.sl-summary {
  margin-top: 8px;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 8px 10px;
  font-size: 0.84rem;
  color: var(--read-text);
}
.sl-muted { color: var(--read-text-dim); font-size: 0.8rem; }
</style>
