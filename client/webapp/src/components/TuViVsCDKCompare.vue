<script setup>
/**
 * TuViVsCDKCompare — So sánh chéo Bắc Phái (TVĐS 14 chính tinh) vs Chiếu Đởm Kinh (18 Phi Tinh).
 *
 * Hai paradigm song hành cho cùng 1 lá số. Show side-by-side để user thấy:
 * - Cùng birth → 2 cách an sao, 2 mệnh khác nhau
 * - Cùng vòng đại vận tuổi → cung khác, sao khác → vận khí khác
 * - Đối chiếu chéo = đa trường phái độc lập (Iron Rule #3)
 */
import { ref, computed, onMounted, watch } from "vue";
import { activePerson } from "../stores/userDataStore.js";
import { resolvePersonTimezone } from "../lib/dongHo.js";

const tuviChart = ref(null);     // TVĐS chính thống
const cdkChart = ref(null);      // Chiếu Đởm Kinh
const cdkEval = ref(null);       // 6 cách cục matcher
const loading = ref(false);
const error = ref("");

const BRANCH_INFO = {
  "Tý": { conGiap: "Chuột", phuongVi: "Bắc", nguHanh: "Thủy", amDuong: "Dương" },
  "Sửu": { conGiap: "Trâu", phuongVi: "Bắc-Đông Bắc", nguHanh: "Thổ", amDuong: "Âm" },
  "Dần": { conGiap: "Hổ", phuongVi: "Đông-Đông Bắc", nguHanh: "Mộc", amDuong: "Dương" },
  "Mão": { conGiap: "Mèo/Thỏ", phuongVi: "Đông", nguHanh: "Mộc", amDuong: "Âm" },
  "Thìn": { conGiap: "Rồng", phuongVi: "Đông-Đông Nam", nguHanh: "Thổ", amDuong: "Dương" },
  "Tỵ": { conGiap: "Rắn", phuongVi: "Nam-Đông Nam", nguHanh: "Hỏa", amDuong: "Âm" },
  "Ngọ": { conGiap: "Ngựa", phuongVi: "Nam", nguHanh: "Hỏa", amDuong: "Dương" },
  "Mùi": { conGiap: "Dê", phuongVi: "Nam-Tây Nam", nguHanh: "Thổ", amDuong: "Âm" },
  "Thân": { conGiap: "Khỉ", phuongVi: "Tây-Tây Nam", nguHanh: "Kim", amDuong: "Dương" },
  "Dậu": { conGiap: "Gà", phuongVi: "Tây", nguHanh: "Kim", amDuong: "Âm" },
  "Tuất": { conGiap: "Chó", phuongVi: "Tây-Tây Bắc", nguHanh: "Thổ", amDuong: "Dương" },
  "Hợi": { conGiap: "Lợn", phuongVi: "Bắc-Tây Bắc", nguHanh: "Thủy", amDuong: "Âm" },
};

let loadSeq = 0;
async function parseJsonOk(resp) {
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  const d = await resp.json().catch(() => null);
  if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu đối chiếu không hợp lệ.");
  return d;
}
async function loadCharts() {
  const seq = ++loadSeq;
  const person = activePerson.value;
  tuviChart.value = null;
  cdkChart.value = null;
  cdkEval.value = null;
  error.value = "";
  if (!person?.birth_datetime_local && !person?.person_key) {
    error.value = "Chưa có thông tin sinh thần.";
    loading.value = false;
    return;
  }
  loading.value = true;
  try {
    const genderText = String(person?.gender || 'nam').toLowerCase();
    const gender = genderText.includes('nữ') || genderText.includes('nu') ? 'nữ' : 'nam';
    // Resolve birth_datetime_local if person uses key (lookup from activePerson which has it cached)
    const birth = person.birth_datetime_local;
    const timezone = resolvePersonTimezone(person, birth);
    // CDK cast + eval: ưu tiên kèm birth_datetime_local + timezone để khách không bị 401 và ăn ngay muiCua phiên
    const cdkPayload = birth
      ? {
          birth_datetime_local: birth,
          gender,
          timezone,
          name: person.name || 'Người',
          ...(person.person_key ? { person_key: person.person_key } : {}),
        }
      : { person_key: person.person_key };
    const cdkOpts = { method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'include', body: JSON.stringify(cdkPayload) };
    const tuviReq = birth
      ? fetch('/api/tu-vi/cast', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          credentials: 'include',
          body: JSON.stringify({ birth_datetime_local: birth, timezone, gender }),
        }).then(parseJsonOk)
      : Promise.resolve({});
    const [tuviResp, cdkResp, evalResp] = await Promise.all([
      tuviReq,
      fetch('/api/tu-vi/q4/chieu-dom-kinh/cast', cdkOpts).then(parseJsonOk),
      fetch('/api/tu-vi/q4/cdk/eval-cach-cuc', cdkOpts).then(parseJsonOk),
    ]);
    // TVĐS response = {la_so: {...}} (no status field). CDK = {status: "ok", ...}
    if (seq !== loadSeq) return;
    if (tuviResp.la_so) tuviChart.value = tuviResp.la_so;
    if (cdkResp.status === 'ok') cdkChart.value = cdkResp;
    if (evalResp.status === 'ok') cdkEval.value = evalResp;
    if (!birth) {
      error.value = "Hồ sơ thiếu ngày giờ sinh đầy đủ nên chưa thể lập lá số TVĐS để so sánh chéo.";
    } else if (!tuviResp.la_so) {
      error.value = tuviResp.reason || tuviResp.message || "Chưa lập được lá số TVĐS để so sánh.";
    } else if (cdkResp.status !== 'ok') {
      error.value = cdkResp.reason || cdkResp.message || "Chưa lập được lá số Chiếu Đởm Kinh để so sánh.";
    }
  } catch (e) {
    if (seq !== loadSeq) return;
    error.value = String(e?.message || e);
  } finally {
    if (seq === loadSeq) loading.value = false;
  }
}

watch(
  [activePerson, () => resolvePersonTimezone(activePerson.value, activePerson.value?.birth_datetime_local)],
  loadCharts,
);
onMounted(loadCharts);

const tuviMenh = computed(() => {
  const c = tuviChart.value;
  if (!c) return null;
  const stars = { ...(c.chinh_tinh || {}), ...(c.phu_tinh || {}), ...(c.sat_tinh || {}) };
  const menhStars = Object.entries(stars)
    .filter(([_, idx]) => ['Tý','Sửu','Dần','Mão','Thìn','Tỵ','Ngọ','Mùi','Thân','Dậu','Tuất','Hợi'][idx] === c.menh_branch)
    .map(([star]) => star);
  return {
    branch: c.menh_branch,
    stars: menhStars,
    menhChu: c.menh_chu,
    thanChu: c.than_chu,
    cuc: c.cuc_name,
    daiVanCount: (c.dai_van || []).length,
    tuHoa: c.tu_hoa,
  };
});

const cdkMenh = computed(() => {
  const c = cdkChart.value;
  if (!c) return null;
  const menhStars = Object.entries(c.stars || {})
    .filter(([_, b]) => b === c.menh_branch)
    .map(([star]) => star);
  return {
    branch: c.menh_branch,
    stars: menhStars,
    daiHanCount: (c.dai_han_cycles || []).length,
  };
});

const compareRows = computed(() => {
  if (!tuviMenh.value || !cdkMenh.value) return [];
  const rows = [
    {
      label: "Hệ quy chiếu",
      tuvi: "Bắc Phái — Trần Đoàn chính tổ",
      cdk: "Phái khác — quy ước âm-dương đảo chiều",
      note: "Hai trường phái độc lập, đối chiếu chéo không ép chung",
    },
    {
      label: "Số sao chính",
      tuvi: "14 chính tinh + Tứ Hóa + phụ-sát tinh",
      cdk: "18 Phi Tinh (KHÁC 14 chính tinh)",
      note: "Một số tên trùng nhau (Tử Vi, Văn Xương) nhưng khác hệ quy chiếu",
    },
    {
      label: "Cung Mệnh",
      tuvi: `${tuviMenh.value.branch} (${BRANCH_INFO[tuviMenh.value.branch]?.conGiap || '?'})`,
      cdk: `${cdkMenh.value.branch} (${BRANCH_INFO[cdkMenh.value.branch]?.conGiap || '?'})`,
      note: tuviMenh.value.branch === cdkMenh.value.branch
        ? "✓ Cùng địa chi — khác hệ quy chiếu nhưng kết quả trùng"
        : "⚠ KHÁC địa chi — khác hệ quy chiếu nên cho ra kết quả khác",
    },
    {
      label: "Sao thủ Mệnh",
      tuvi: tuviMenh.value.stars.join(', ') || '(vô chính tinh)',
      cdk: cdkMenh.value.stars.join(', ') || '(vô)',
      note: "Sao TVĐS = từ 14 chính tinh + tứ hóa | Sao CDK = từ 18 Phi Tinh",
    },
    {
      label: "Mệnh chủ (linh hồn cốt lõi)",
      tuvi: tuviMenh.value.menhChu || '(không xác định)',
      cdk: "(CDK không dùng khái niệm Mệnh chủ riêng)",
      note: "Mệnh chủ TVĐS = sao chủ cung Mệnh theo bảng Phú Thái Vi Q.2",
    },
    {
      label: "Thân chủ (hành động ra đời)",
      tuvi: tuviMenh.value.thanChu || '(không xác định)',
      cdk: "(CDK không tách Thân chủ)",
      note: "Thân chủ TVĐS = sao chủ cung Thân (đại diện biểu hiện)",
    },
    {
      label: "Cục",
      tuvi: tuviMenh.value.cuc || '?',
      cdk: "(không dùng cục riêng — chỉ dùng 12 địa chi gốc)",
      note: "Cục TVĐS quyết định tuổi khởi đại vận",
    },
    {
      label: "Tứ Hóa năm sinh",
      tuvi: Object.entries(tuviMenh.value.tuHoa || {}).map(([k, v]) => `${k}→${v}`).join(' · '),
      cdk: "(CDK không dùng Tứ Hóa)",
      note: "Tứ Hóa = 4 sao biến (Lộc/Quyền/Khoa/Kỵ) năm sinh — chỉ TVĐS",
    },
    {
      label: "Số vòng Đại Vận",
      tuvi: `${tuviMenh.value.daiVanCount} vòng × 10 năm = ${tuviMenh.value.daiVanCount * 10} năm`,
      cdk: `${cdkMenh.value.daiHanCount} vòng × 10 năm = ${cdkMenh.value.daiHanCount * 10} năm`,
      note: "TVĐS = 12 cung chức năng (Mệnh/Tài/Quan/...). CDK = 8 vòng đi qua chi",
    },
    {
      label: "6 Cách cục đặc thù CDK",
      tuvi: "(Các cách cục riêng trong Quyển 1 Toàn Thư)",
      cdk: cdkEval.value
        ? `${cdkEval.value.matched_count}/6 trúng${cdkEval.value.matched_count > 0 ? ': ' + cdkEval.value.matched.map(c => c.name_vi).join(', ') : ''}`
        : '?',
      note: "Cách cục Chiếu Đởm Kinh = 6 mẫu lá số đặc biệt trong Quyển 4 (như Thân nịch giang hồ, Phú môn…)",
    },
  ];
  return rows;
});
</script>

<template>
  <section class="cmp-panel">
    <header class="cmp-head">
      <h2>⚖️ So sánh chéo: TVĐS Bắc Phái vs Chiếu Đởm Kinh</h2>
      <p class="cmp-sub">
        Hai hệ quy chiếu song hành cho cùng một lá số. Cùng ngày giờ sinh → 2 cách an sao, 2 cách đặt Mệnh khác nhau.
        Nguyên tắc: <b>đa trường phái độc lập, không ép vào 1</b>.
      </p>
    </header>

    <p v-if="loading" class="cmp-loading">Đang tải dữ liệu 2 hệ quy chiếu…</p>
    <p v-if="error" class="cmp-error" role="alert">⚠ {{ error }}</p>

    <div v-if="compareRows.length" class="cmp-table">
      <div class="cmp-row cmp-header">
        <div class="cmp-col cmp-col-label">Đặc điểm</div>
        <div class="cmp-col cmp-col-tuvi">
          <strong>🌌 TVĐS chính thống (Bắc phái)</strong>
          <small>14 chính tinh · Trần Đoàn</small>
        </div>
        <div class="cmp-col cmp-col-cdk">
          <strong>📜 Chiếu Đởm Kinh (phái khác)</strong>
          <small>18 Phi Tinh · quy ước âm-dương đảo chiều</small>
        </div>
      </div>
      <article v-for="(row, i) in compareRows" :key="i" class="cmp-row">
        <div class="cmp-col cmp-col-label">{{ row.label }}</div>
        <div class="cmp-col cmp-col-tuvi">{{ row.tuvi }}</div>
        <div class="cmp-col cmp-col-cdk">{{ row.cdk }}</div>
        <div class="cmp-row-note">💡 {{ row.note }}</div>
      </article>
    </div>

    <footer class="cmp-foot">
      <p>
        <b>Nguyên tắc đa trường phái:</b> Mỗi trường phái có cách an sao, cách luận giải riêng.
        Tử Vi Đẩu Số phù hợp xem cung chức năng (sự nghiệp/hôn nhân/tài lộc). Chiếu Đởm Kinh phù hợp xem
        nét khuynh hướng bổ trợ và thần sát đặc thù. Đọc cả 2 để đối chiếu chéo nhiều góc nhìn.
      </p>
    </footer>
  </section>
</template>

<style scoped>
.cmp-panel {
  padding: 18px;
  background: var(--read-surface);
  border: 1px solid var(--read-border-strong);
  border-radius: 10px;
  margin: 16px 0;
}
.cmp-head h2 {
  margin: 0 0 8px;
  color: var(--read-han);
  font-size: 17px;
}
.cmp-sub {
  margin: 0 0 14px;
  color: var(--read-text-soft);
  font-size: 12.5px;
  line-height: 1.55;
}
.cmp-sub b { color: var(--read-jade-soft); }
.cmp-loading, .cmp-error {
  padding: 10px;
  color: var(--read-text-dim);
  font-size: 13px;
}
.cmp-error { color: var(--read-vermilion-text); }

.cmp-table {
  display: flex;
  flex-direction: column;
  gap: 1px;
  background: var(--read-border);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  overflow: hidden;
}
.cmp-row {
  display: grid;
  grid-template-columns: 0.7fr 1.3fr 1.3fr;
  gap: 1px;
  background: var(--read-border);
}
.cmp-row.cmp-header {
  background: var(--read-cite-bg);
}
.cmp-row.cmp-header .cmp-col {
  padding: 10px 12px;
  font-size: 12.5px;
  background: var(--read-cite-bg);
}
.cmp-row.cmp-header .cmp-col-label {
  font-weight: 700;
  color: var(--read-heading);
}
.cmp-row.cmp-header .cmp-col-tuvi {
  border-left: 3px solid var(--read-rule);
}
.cmp-row.cmp-header .cmp-col-cdk {
  border-left: 3px solid var(--read-jade);
}
.cmp-row.cmp-header .cmp-col strong {
  display: block;
  color: var(--read-heading);
  font-size: 13px;
}
.cmp-row.cmp-header .cmp-col small {
  display: block;
  color: var(--read-text-dim);
  font-size: 11px;
  margin-top: 2px;
}
.cmp-col {
  padding: 10px 12px;
  background: var(--read-surface-elevated);
  font-size: 13px;
  color: var(--read-text);
  line-height: 1.5;
}
.cmp-col-label {
  font-weight: 700;
  color: var(--read-han);
  background: var(--read-bg-soft);
  font-size: 12.5px;
}
.cmp-col-tuvi {
  border-left: 3px solid var(--read-border-strong);
}
.cmp-col-cdk {
  border-left: 3px solid var(--read-jade);
}
.cmp-row-note {
  grid-column: 1 / -1;
  padding: 6px 14px 9px 16px;
  background: var(--read-bg-soft);
  color: var(--read-jade-soft);
  font-size: 11.5px;
  font-style: italic;
}
.cmp-foot {
  margin-top: 12px;
  padding: 12px 14px;
  background: var(--read-note-bg);
  border-left: 3px solid var(--read-jade);
  border-radius: 0 6px 6px 0;
  color: var(--read-text-soft);
  font-size: 12.5px;
  line-height: 1.55;
}
.cmp-foot b { color: var(--read-jade-soft); }

@media (max-width: 720px) {
  .cmp-row {
    grid-template-columns: 1fr;
  }
  .cmp-col-tuvi, .cmp-col-cdk {
    border-left: none;
    border-top: 2px solid var(--read-border-strong);
  }
  .cmp-col-cdk {
    border-top-color: var(--read-jade);
  }
}
</style>
