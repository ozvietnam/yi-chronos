<script setup>
import { ref, computed } from "vue";
import { batTuSucKhoeSau, dongYFull, dongYMonthlyHealth, dongYCauNoiSucKhoe } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import RefBlock from "./RefBlock.vue";
import { muiCua } from "../lib/dongHo.js";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";

const inputBirth = ref("");
const inputGender = ref("nam");
const inputTimezone = computed(() => muiCua(inputBirth.value));   // theo hồ sơ (ADR-0040)
const inputChanThuong = ref("");
const inputAge = ref(null);

useActivePersonBirth(inputBirth, { onReady: analyze, genderRef: inputGender }); // nhập 1 lần → tự vẽ; đổi profile → vẽ lại

const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");

// Đông Y full (mới)
const dongYData = ref(null);
const dongYLoading = ref(false);
const dongYError = ref("");

// Monthly health view (mới)
const monthlyData = ref(null);
const monthlyLoading = ref(false);
const monthlyError = ref("");
const monthlyYear = ref(Math.max(2027, new Date().getFullYear()));

// Cầu nối hai mắt: Tử Vi (CÁI GÌ — tạng/bệnh) × Bát Tự/Đông y (KHI NÀO — thời điểm)
const cauNoiData = ref(null);
const cauNoiLoading = ref(false);
const cauNoiError = ref("");
const cauNoiDualCards = computed(() => {
  const cn = cauNoiData.value;
  if (!cn) return [];
  const tv = cn.hai_mat?.tu_vi_CAI_GI?.available === true
    ? layHinhTuongHanh(cn.hai_mat.tu_vi_CAI_GI.hanh_tang)
    : null;
  const bt = cn.hai_mat?.bat_tu_KHI_NAO?.available === true
    ? layHinhTuongHanh(cn.hai_mat.bat_tu_KHI_NAO.the_trang?.the_element)
    : null;
  if (tv && bt && tv.ten === bt.ten) {
    return [{ key: "same", role: "Hai mắt cùng hành", data: tv }];
  }
  const out = [];
  if (tv) out.push({ key: "tv", role: "Tử Vi · Tạng nền", data: tv });
  if (bt) out.push({ key: "bt", role: "Bát Tự · Thể trạng", data: bt });
  return out;
});

async function analyzeCauNoi() {
  if (!inputBirth.value) { cauNoiError.value = "Cần ngày-giờ sinh."; return; }
  cauNoiLoading.value = true;
  cauNoiError.value = "";
  try {
    cauNoiData.value = await dongYCauNoiSucKhoe({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      year: Number(monthlyYear.value),
    });
  } catch (e) {
    cauNoiError.value = e.message || String(e);
  } finally {
    cauNoiLoading.value = false;
  }
}

async function analyzeMonthly() {
  if (!inputBirth.value) { monthlyError.value = "Cần ngày-giờ sinh."; return; }
  monthlyLoading.value = true;
  monthlyError.value = "";
  try {
    monthlyData.value = await dongYMonthlyHealth({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      year: Number(monthlyYear.value),
    });
  } catch (e) {
    monthlyError.value = e.message || String(e);
  } finally {
    monthlyLoading.value = false;
  }
}

async function analyzeDongY() {
  if (!inputBirth.value) { dongYError.value = "Cần ngày-giờ sinh."; return; }
  dongYLoading.value = true;
  dongYError.value = "";
  try {
    dongYData.value = await dongYFull({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      chanThuong: inputChanThuong.value.trim(),
    });
  } catch (e) {
    dongYError.value = e.message || String(e);
  } finally {
    dongYLoading.value = false;
  }
}

const ELEMENT_COLOR = {
  mộc: "var(--hanh-moc)", hỏa: "var(--hanh-hoa)", thổ: "var(--hanh-tho)",
  kim: "var(--hanh-kim)", thủy: "var(--hanh-thuy)",
};

const presetChanThuong = [
  "Mỏi gân cơ, đang hồi phục sau vận động",
  "Đau lưng kéo dài",
  "Mất ngủ, lo nghĩ nhiều",
  "Tiêu hóa kém, ăn không ngon",
  "Da khô, dị ứng theo mùa",
  "Hay buồn vô cớ, hơi ngắn",
];

async function analyze() {
  if (!inputBirth.value) {
    errorMsg.value = "Cần ngày-giờ sinh.";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  try {
    data.value = await batTuSucKhoeSau({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      chanThuong: inputChanThuong.value.trim(),
      currentAge: inputAge.value ? Number(inputAge.value) : null,
    });
  } catch (e) {
    errorMsg.value = e.message || String(e);
  } finally {
    loading.value = false;
  }
}

function renderMd(s) {
  if (!s) return "";
  let html = String(s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  html = html.replace(/^# (.+)$/gm, "<h3>$1</h3>");
  html = html.replace(/^## (.+)$/gm, "<h4>$1</h4>");
  html = html.replace(/^### (.+)$/gm, "<h5>$1</h5>");
  html = html.replace(/(?:^|\n)- (.+)/g, "\n<li>$1</li>");
  html = html.replace(/(<li>.*?<\/li>)(\n<li>.*?<\/li>)+/gs, m => "<ul>" + m + "</ul>");
  html = html.replace(/(<li>.*?<\/li>)(?!<\/ul>|<li>)/g, "<ul>$1</ul>");
  html = html.replace(/_([^_\n]+)_/g, "<em>$1</em>");
  html = html.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
  html = html.split(/\n\n+/).map(p => p.trim()).filter(Boolean)
    .map(p => (p.startsWith("<h") || p.startsWith("<ul") ? p : `<p>${p.replace(/\n/g, "<br>")}</p>`))
    .join("\n");
  return html;
}

function renderInline(s) {
  if (!s) return "";
  return String(s)
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
}

const sk = computed(() => data.value?.suc_khoe_sau);
</script>

<template>
  <section class="health-panel">
    <header class="hp-header">
      <h2>🌿 Sức khỏe theo Bát Tự &amp; Đông y</h2>
      <p class="hp-intro">
        Nhìn lại thể trạng theo phép <b>Ngũ hành ứng với tạng phủ</b> (Hoàng Đế Nội Kinh),
        kết hợp ngày sinh Bát Tự và nhịp khí bốn mùa.
      </p>
      <p class="hp-iron-rule">
        <b>Lưu ý:</b> Mục này không đoán ngày khỏi bệnh hay thay lời bác sĩ; chỉ nêu đặc điểm thể trạng và gợi ý giữ gìn sinh hoạt.
      </p>
    </header>

    <div class="hp-form">
      <ActivePersonBar />
      <div class="hp-row">
        <label>Tuổi hiện tại
          <input type="number" v-model="inputAge" placeholder="VD: 37" min="0" max="120" />
        </label>
      </div>

      <label class="hp-ct-label">
        Bạn đang thấy mỏi hay vướng chỗ nào? <small>(không lưu lại trên máy chủ)</small>
      </label>
      <textarea v-model="inputChanThuong" rows="3"
        placeholder="VD: đau lưng kéo dài, khó ngủ, tiêu hóa kém..."></textarea>
      <div class="hp-preset">
        <span>Gợi ý:</span>
        <button v-for="p in presetChanThuong" :key="p" type="button"
          class="hp-preset-btn" @click="inputChanThuong = p">{{ p }}</button>
      </div>

      <div class="hp-btn-group">
        <button class="hp-btn" :disabled="loading" @click="analyze">
          {{ loading ? "Đang xem…" : "Bát Tự & Đông y cơ bản" }}
        </button>
        <button class="hp-btn hp-btn-dy" :disabled="dongYLoading" @click="analyzeDongY">
          {{ dongYLoading ? "Đang xem…" : "Đông y chuyên sâu" }}
        </button>
        <button class="hp-btn hp-btn-month" :disabled="monthlyLoading" @click="analyzeMonthly">
          {{ monthlyLoading ? "Đang xem…" : `Lịch 12 tháng (${monthlyYear})` }}
        </button>
        <input type="number" v-model="monthlyYear" min="2020" max="2100" class="hp-year-input" />
        <button class="hp-btn hp-btn-bridge" :disabled="cauNoiLoading" @click="analyzeCauNoi">
          {{ cauNoiLoading ? "Đang xem…" : "Cầu nối Đông – Tây" }}
        </button>
      </div>
      <p v-if="errorMsg" class="hp-error" role="alert">{{ errorMsg }}</p>
      <p v-if="dongYError" class="hp-error" role="alert">{{ dongYError }}</p>
      <p v-if="monthlyError" class="hp-error" role="alert">{{ monthlyError }}</p>
      <p v-if="cauNoiError" class="hp-error" role="alert">{{ cauNoiError }}</p>
    </div>

    <!-- ── CẦU NỐI HAI MẮT: Tử Vi (CÁI GÌ) × Bát Tự (KHI NÀO) ─────────── -->
    <template v-if="cauNoiData">
      <header class="hp-dy-header">
        <h3>🔗 Cầu Nối Hai Mắt — Tạng gì · Khi nào</h3>
        <p>
          <span class="hp-badge" :class="cauNoiData.dong_thuan_tang.khop_tang ? 'ok' : 'warn'">
            {{ cauNoiData.dong_thuan_tang.khop_tang ? "✓ Hai mắt đồng thuận" : "⚠ Hai mắt lệch" }}
            — độ tin: {{ cauNoiData.dong_thuan_tang.do_tin }}
          </span>
        </p>
      </header>

      <div class="hp-two-eyes">
        <article class="hp-card" style="border-left-color: var(--hanh-thuy);">
          <h3>👁 CÁI GÌ — theo Tử Vi (tham khảo)</h3>
          <template v-if="cauNoiData.hai_mat.tu_vi_CAI_GI.available">
            <p><b>Tạng nền nên chăm sóc:</b> {{ cauNoiData.hai_mat.tu_vi_CAI_GI.tang }}</p>
            <p class="hp-muted">Ưu tiên nghỉ ngơi, ăn ngủ điều độ và thăm khám định kỳ khi cơ thể có dấu hiệu khác thường.</p>
            <p v-if="cauNoiData.hai_mat.tu_vi_CAI_GI.thoi_diem_sao" class="hp-warn-inline">
              ⚑ Lá số nền có điểm cần giữ gìn sức khỏe hơn khi vận tới.
            </p>
            <details class="hp-tier3" data-tier="3">
              <summary>Đối chiếu cổ thư (tham khảo học thuật, không phải chẩn đoán y khoa)</summary>
              <p><b>Cung đối chiếu</b> @{{ cauNoiData.hai_mat.tu_vi_CAI_GI.cung.vi_tri }}
                · sao: {{ (cauNoiData.hai_mat.tu_vi_CAI_GI.cung.sao || []).join(", ") }}</p>
              <ul>
                <li v-for="(b, i) in cauNoiData.hai_mat.tu_vi_CAI_GI.benh_co_nguon" :key="'b' + i">
                  {{ b.noi_dung }} <small class="hp-src">— {{ b.nguon }}</small>
                </li>
              </ul>
              <p v-if="cauNoiData.hai_mat.tu_vi_CAI_GI.thoi_diem_sao?.rule" class="hp-muted">
                {{ cauNoiData.hai_mat.tu_vi_CAI_GI.thoi_diem_sao.rule }}
              </p>
            </details>
          </template>
          <p v-else class="hp-muted">Chưa lập được lá số Tử Vi.</p>
        </article>

        <article class="hp-card" style="border-left-color: var(--hanh-moc);">
          <h3>👁 KHI NÀO — theo Khí (Bát Tự)</h3>
          <template v-if="cauNoiData.hai_mat.bat_tu_KHI_NAO.available">
            <p><b>Thể trạng:</b> {{ cauNoiData.hai_mat.bat_tu_KHI_NAO.the_trang.tang_chu }}
              ({{ cauNoiData.hai_mat.bat_tu_KHI_NAO.the_trang.manh_yeu }})</p>
            <p v-if="cauNoiData.hai_mat.bat_tu_KHI_NAO.khi_nam"><b>Khí năm:</b>
              {{ cauNoiData.hai_mat.bat_tu_KHI_NAO.khi_nam.luc_khi }}
              <small data-test="health-bridge-trungvan">(trung vận {{ cauNoiData.hai_mat.bat_tu_KHI_NAO.khi_nam.trung_van }}<template v-if="cauNoiData.hai_mat.bat_tu_KHI_NAO.khi_nam.trung_van_plain?.plain_role"> · {{ cauNoiData.hai_mat.bat_tu_KHI_NAO.khi_nam.trung_van_plain.plain_role }}</template>)</small></p>
            <p><b>Kỳ cần giữ:</b></p>
            <ul>
              <li v-for="(t, i) in cauNoiData.hai_mat.bat_tu_KHI_NAO.thang_can_giu" :key="'t' + i">{{ t }}</li>
            </ul>
          </template>
          <p v-else class="hp-muted">Mắt Bát Tự chưa mở được.</p>
        </article>
      </div>

      <div v-if="cauNoiDualCards.length" class="hp-dual-imagery" data-test="health-dual-imagery">
        <div v-for="card in cauNoiDualCards" :key="card.key" class="hp-dual-card">
          <p class="hp-dual-kicker">{{ card.role }} · Hành {{ card.data.ten }} ({{ card.data.tang }})</p>
          <div class="hp-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ card.data.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ card.data.doi_song_2027 }}</p>
          </div>
          <p class="hp-dual-lai"><strong>Cách giữ nhịp:</strong> {{ card.data.cam_lai }}</p>
        </div>
      </div>

      <article class="hp-card" style="border-left-color: var(--read-han);">
        <h3>🎯 Ghép lại — tạng gì, vào khi nào</h3>
        <ul>
          <li v-for="(c, i) in cauNoiData.cau_noi" :key="'c' + i" v-html="renderInline(c)"></li>
        </ul>
      </article>

      <p class="hp-iron-rule-footer">{{ cauNoiData.disclaimer }}</p>
    </template>

    <!-- ── Lịch 12 Tháng Sức Khỏe ────────────────────────────────────── -->
    <template v-if="monthlyData">
      <header class="hp-dy-header">
        <h3>📅 Lịch Sức Khỏe 12 Tháng — {{ monthlyData.monthly_view.current_year }}</h3>
        <p>{{ monthlyData.monthly_view.summary.tong_quat }}</p>
      </header>

      <article v-if="monthlyData.monthly_view.summary.loi_khuyen_chien_luoc?.length" class="hp-card" style="border-left-color: var(--read-han);">
        <h3>🎯 Chiến lược cả năm</h3>
        <ul>
          <li v-for="(s, i) in monthlyData.monthly_view.summary.loi_khuyen_chien_luoc" :key="'s'+i">{{ s }}</li>
        </ul>
      </article>

      <article v-if="monthlyData.monthly_view.summary.thang_can_trong.length" class="hp-card" style="border-left-color: var(--read-vermilion);">
        <h3>⚠️ Tháng cẩn trọng</h3>
        <ul>
          <li v-for="(t, i) in monthlyData.monthly_view.summary.thang_can_trong" :key="'r'+i">{{ t }}</li>
        </ul>
      </article>

      <article v-if="monthlyData.monthly_view.summary.thang_tot_nhat.length" class="hp-card" style="border-left-color: var(--read-jade);">
        <h3>✨ Tháng tốt nhất</h3>
        <ul>
          <li v-for="(t, i) in monthlyData.monthly_view.summary.thang_tot_nhat" :key="'g'+i">{{ t }}</li>
        </ul>
      </article>

      <article class="hp-card">
        <h3>🗓 12 Tháng chi tiết</h3>
        <div class="hp-month-grid">
          <div v-for="m in monthlyData.monthly_view.months" :key="m.month_index" class="hp-month-cell"
            :data-level="m.level">
            <div class="hp-month-head">
              <span class="hp-month-lvl">{{ m.level }}</span>
              <strong>T{{ m.month_index }}</strong>
              <small>{{ m.tiet_khi }}</small>
            </div>
            <div class="hp-month-can-chi">{{ m.stem }} {{ m.branch }} <small>({{ m.branch_element }})</small></div>
            <div class="hp-month-meaning">{{ m.level_meaning }}</div>
            <div class="hp-month-tang">🩺 {{ m.tang_dac_biet }}</div>
            <div class="hp-month-ts">🔢 <code>{{ m.tuong_so_goi_y }}</code></div>
            <div v-if="m.cross_chan_thuong" class="hp-month-cross">{{ m.cross_chan_thuong }}</div>
            <details class="hp-month-detail">
              <summary>Chi tiết</summary>
              <div><b>Giờ vượng:</b> {{ m.gio_vuong }}</div>
              <div><b>Nên:</b><ul><li v-for="(h,j) in m.hanh_dong" :key="j">{{ h }}</li></ul></div>
              <div><b>Tránh:</b><ul><li v-for="(t,j) in m.tranh" :key="j">{{ t }}</li></ul></div>
            </details>
          </div>
        </div>
      </article>

      <p class="hp-iron-rule-footer">{{ monthlyData.monthly_view.paradigm_note }}</p>
    </template>

    <!-- ── Đông Y Full (4 module mới) ─────────────────────────────────── -->
    <template v-if="dongYData">
      <header class="hp-dy-header">
        <h3>☯ Đông Y Chuyên Sâu</h3>
        <p>📚 Hệ quy chiếu: Tượng Số Bát Quái cổ truyền &amp; Hoàng Đế Nội Kinh (tham khảo dưỡng sinh, không thay thế khám chữa bệnh)</p>
      </header>

      <!-- 1. Tạng phủ chẩn đoán -->
      <article class="hp-card hp-dy-card" style="border-left-color: var(--hanh-moc);">
        <h3>🩺 Tạng phủ chẩn đoán</h3>
        <div v-if="dongYData.tang_phu_chan_doan.result.primary_que">
          <p><b>Quẻ chính:</b>
            <span class="hp-big-que">{{ dongYData.tang_phu_chan_doan.result.matched_que_list[0].hieu }}</span>
            <b>{{ dongYData.tang_phu_chan_doan.result.primary_que }}</b>
            (số {{ dongYData.tang_phu_chan_doan.result.matched_que_list[0].so_tien_thien }})
            → Tạng <b>{{ dongYData.tang_phu_chan_doan.result.primary_tang }}</b>
            (hành {{ dongYData.tang_phu_chan_doan.result.primary_hanh }})</p>
          <p><b>Tất cả quẻ liên quan:</b></p>
          <ul>
            <li v-for="(m, i) in dongYData.tang_phu_chan_doan.result.matched_que_list" :key="i">
              <span class="hp-big-que">{{ m.hieu }}</span> <b>{{ m.que }}</b>
              ({{ m.so_tien_thien }}, {{ m.hanh }}) → {{ m.tang }} chủ <em>{{ m.co_the }}</em>
            </li>
          </ul>
          <p><b>Biểu hiện khi yếu:</b></p>
          <ul>
            <li v-for="(b, i) in dongYData.tang_phu_chan_doan.result.primary_bieu_hien_yeu" :key="'bh'+i">{{ b }}</li>
          </ul>
          <p><b>Liên đới qua sinh-khắc:</b></p>
          <ul>
            <li v-for="(r, i) in dongYData.tang_phu_chan_doan.result.related_tang_via_sinh_khac" :key="'r'+i">
              <b>{{ r.relation.toUpperCase() }}</b>: {{ r.tang }} (hành {{ r.hanh }}) — {{ r.y_nghia }}
            </li>
          </ul>
        </div>
      </article>

      <!-- 2. Kinh Lạc -->
      <article class="hp-card hp-dy-card" style="border-left-color: var(--hanh-thuy);" v-if="dongYData.kinh_lac.result">
        <h3>🌐 Kinh Lạc — {{ dongYData.kinh_lac.result.kinh_chinh }}</h3>
        <p><b>Giờ vượng:</b> {{ dongYData.kinh_lac.result.gio_duong }}
          — đây là giờ khí huyết chảy mạnh, dưỡng tốt nhất</p>
        <p><b>Cặp biểu-lý:</b> {{ dongYData.kinh_lac.result.kinh_chinh }} ↔ {{ dongYData.kinh_lac.result.cap_doi_bieu_ly }}</p>
        <p><b>Chức năng:</b> {{ dongYData.kinh_lac.result.kinh_info.function }}</p>
        <p><b>Triệu chứng bệnh:</b> {{ dongYData.kinh_lac.result.kinh_info.trieu_chung_benh.join(", ") }}</p>
      </article>

      <!-- 3. Âm dương cân bằng -->
      <article class="hp-card hp-dy-card" style="border-left-color: var(--hanh-tho);">
        <h3>☯ Âm Dương Cân Bằng</h3>
        <div class="hp-ad-grid">
          <div><small>Âm/Dương</small><strong>{{ dongYData.am_duong.result.am_count }} / {{ dongYData.am_duong.result.duong_count }}</strong>
            <em>{{ dongYData.am_duong.result.am_duong_ratio }}</em></div>
          <div><small>Nhiệt/Hàn</small><strong>{{ dongYData.am_duong.result.nhiet_count }} / {{ dongYData.am_duong.result.han_count }}</strong>
            <em>{{ dongYData.am_duong.result.nhiet_han_balance }}</em></div>
        </div>
        <details class="hp-base-rate-drawer" data-tier="3" data-test="am-duong-base-rate-drawer">
          <summary>📊 Xem lưu ý tỷ lệ nền & phương pháp đo</summary>
          <p class="hp-ad-base-rate" data-test="am-duong-base-rate-note">
            <b>Lưu ý tỷ lệ nền (không phải chẩn đoán y khoa):</b> bộ đếm <em>Nhiệt/Hàn</em> hiện chỉ xét 4 Địa Chi
            (<code>8/12</code> chi ấm/nóng gồm Hỏa, Thổ, Mộc vs <code>4/12</code> chi mát/lạnh gồm Thủy, Kim), nên trên
            <code>20.736</code> tổ hợp chi, nhãn <em>“thiên nhiệt (nóng)”</em> chiếm <code>19,75%</code> — gấp
            <code>16,00×</code> nhãn <em>“thiên hàn (lạnh)”</em> (<code>1,23%</code>). Với <em>Âm/Dương</em>, do Can–Chi
            luôn cùng chẵn–lẻ, có <code>62,50%</code> mẫu lá số 4 trụ mang nhãn lệch (chỉ <code>37,50%</code> cân bằng).
          </p>
        </details>
        <p><b>Nguyên âm / Nguyên dương:</b> {{ dongYData.am_duong.result.nguyen_am_vs_nguyen_duong }}</p>
        <div class="hp-ad-cols">
          <div><h5>🍵 Thực phẩm</h5>
            <ul><li v-for="(a,i) in dongYData.am_duong.result.advice_thuc_pham" :key="'tp'+i">{{ a }}</li></ul></div>
          <div><h5>🚶 Vận động</h5>
            <ul><li v-for="(a,i) in dongYData.am_duong.result.advice_van_dong" :key="'vd'+i">{{ a }}</li></ul></div>
          <div><h5>🌙 Giấc ngủ</h5>
            <ul><li v-for="(a,i) in dongYData.am_duong.result.advice_giac_ngu" :key="'gn'+i">{{ a }}</li></ul></div>
        </div>
      </article>

      <!-- 4. Liệu pháp tượng số -->
      <article class="hp-card hp-dy-card" style="border-left-color: var(--hanh-hoa);">
        <h3>🔢 Liệu Pháp Tượng Số (phép cổ độc đáo)</h3>
        <div class="hp-ts-primary">
          <span class="hp-ts-number">{{ dongYData.lieu_phap_tuong_so.result.primary_formula.tuong_so }}</span>
          <div>
            <b>{{ dongYData.lieu_phap_tuong_so.result.primary_formula.y_nghia }}</b>
            <p>{{ dongYData.lieu_phap_tuong_so.result.primary_formula.phan_tich }}</p>
          </div>
        </div>
        <p><b>Chỉ định:</b></p>
        <ul>
          <li v-for="(c, i) in dongYData.lieu_phap_tuong_so.result.primary_formula.chi_dinh" :key="'cd'+i">{{ c }}</li>
        </ul>
        <p class="hp-ts-trich"><em>{{ dongYData.lieu_phap_tuong_so.result.primary_formula.trich_sach }}</em></p>
        <div class="hp-ts-huongdan" v-html="renderMd(dongYData.lieu_phap_tuong_so.result.huong_dan_doc)"></div>
        <div class="hp-ts-warning">{{ dongYData.lieu_phap_tuong_so.result.iron_rule_warning }}</div>

        <div v-if="dongYData.lieu_phap_tuong_so.result.matched_formulas.length > 1">
          <p><b>Công thức khác liên quan:</b></p>
          <ul>
            <li v-for="(f, i) in dongYData.lieu_phap_tuong_so.result.matched_formulas.slice(1)" :key="'f'+i">
              <b>{{ f.tuong_so }}</b>: {{ f.y_nghia }}
            </li>
          </ul>
        </div>
      </article>

      <p class="hp-iron-rule-footer">{{ dongYData.iron_rule_note }}</p>
      <RefBlock kind="cite">{{ dongYData.sources.join(" · ") }}</RefBlock>
    </template>

    <template v-if="sk">
      <!-- Snapshot -->
      <article class="hp-card hp-snapshot" :style="{ borderLeftColor: ELEMENT_COLOR[sk.day_master_element] }">
        <h3>Tạng phủ bẩm sinh</h3>
        <div class="hp-snapshot-grid">
          <div>
            <small>Bản mệnh</small>
            <strong>{{ sk.day_master_element.toUpperCase() }}</strong>
          </div>
          <div>
            <small>Tạng chủ</small>
            <strong>{{ sk.constitution_tang }}</strong>
          </div>
          <div>
            <small>Chủ về (Thể)</small>
            <strong>{{ sk.constitution_the }}</strong>
          </div>
          <div>
            <small>Cường độ</small>
            <strong :data-strength="sk.constitution_strength">{{ sk.constitution_strength.toUpperCase() }}</strong>
          </div>
        </div>
        <p v-if="sk.day_master_plain?.tuong_thien_nhien && sk.day_master_plain?.tuong_doi_song_hien_dai" class="hp-muted" data-test="health-sk-dm-plain">
          <strong>Hình tượng đời thường:</strong> {{ sk.day_master_plain.tuong_thien_nhien }} — {{ sk.day_master_plain.tuong_doi_song_hien_dai }}
        </p>
      </article>

      <!-- Chấn thương analysis -->
      <article class="hp-card hp-chan-thuong" v-if="sk.chan_thuong_input">
        <h3>🩹 Chấn thương đang có</h3>
        <p class="hp-ct-input"><em>"{{ sk.chan_thuong_input }}"</em></p>
        <ul v-if="sk.chan_thuong_analysis.matches.length">
          <li v-for="(m, i) in sk.chan_thuong_analysis.matches" :key="i">
            <strong>{{ m.keyword }}</strong> — <span class="hp-tag" :style="{background: ELEMENT_COLOR[m.element.split(' ')[0]] || 'var(--read-text-dim)'}">hành {{ m.element }}</span>
            <p>{{ m.y_nghia }}</p>
          </li>
        </ul>
        <p v-else class="hp-empty">Chưa khớp từ khóa — xem phân tích tổng thể bên dưới.</p>
      </article>

      <!-- Tạng cần dưỡng -->
      <article class="hp-card hp-weakness">
        <h3>⚠️ Tạng cần dưỡng ({{ sk.weakness_tang_list.length }})</h3>
        <div v-for="(w, i) in sk.weakness_tang_list" :key="i" class="hp-weakness-item"
          :style="{ borderLeftColor: ELEMENT_COLOR[w.element] }">
          <h4>{{ w.tang }} <small>(chủ {{ w.the }})</small></h4>
          <p class="hp-reason">{{ w.reason }}</p>
          <p v-if="w.plain_dual?.when_low" class="hp-muted" data-test="health-sk-weak-plain">
            <strong>Gợi ý đời thường:</strong> {{ w.plain_dual.when_low }}
          </p>
          <ul class="hp-bieu-hien">
            <li v-for="(b, j) in w.bieu_hien" :key="j">{{ b }}</li>
          </ul>
        </div>
      </article>

      <!-- Lời khuyên thực tiễn -->
      <article class="hp-card hp-advice">
        <h3>🍵 Lời khuyên thực tiễn</h3>
        <div class="hp-advice-grid">
          <div class="hp-col hp-duong">
            <h4>✅ Nên ăn</h4>
            <ul>
              <li v-for="(f, i) in sk.dietary_duong" :key="i">{{ f }}</li>
            </ul>
          </div>
          <div class="hp-col hp-tranh">
            <h4>❌ Tránh</h4>
            <ul>
              <li v-for="(f, i) in sk.dietary_tranh" :key="i">{{ f }}</li>
            </ul>
          </div>
          <div class="hp-col hp-vd">
            <h4>🚶 Vận động + giờ</h4>
            <ul>
              <li v-for="(v, i) in sk.lifestyle" :key="i">{{ v }}</li>
            </ul>
          </div>
        </div>
      </article>

      <!-- Đại vận hồi phục -->
      <article class="hp-card hp-dv">
        <h3>🔄 Vận hồi phục</h3>
        <p>{{ sk.dai_van_hoi_phuc }}</p>
      </article>

      <!-- Iron rule -->
      <p class="hp-iron-rule-footer">{{ sk.iron_rule_note }}</p>

      <!-- Full markdown -->
      <details class="hp-md-details">
        <summary>Xem toàn văn ghi chú</summary>
        <div class="hp-md" v-html="renderMd(data.markdown)"></div>
      </details>
    </template>
    <div class="hp-pdf-box" aria-label="Ấn phẩm PDF thực chứng Đông Y và Hoàng Cực">
      <span class="hp-pdf-label">Ấn phẩm nghiên cứu mở (2 chuyên khảo · 4 trang A4):</span>
      <a
        class="hp-pdf-link"
        href="/api/library/restored-books/dong-y-hoang-cuc-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Đông Y · Sức Khỏe · Hoàng Cực Thực Chứng v1.0</a>
    </div>
  </section>
</template>

<style scoped>
.health-panel {
  display: flex; flex-direction: column; gap: 16px; max-width: 980px; margin: 0 auto;
  color: var(--read-text);
}
.hp-header h2 {
  color: var(--hanh-moc); margin: 0 0 8px 0;
  font-size: 24px; font-weight: 600;
}
.hp-intro { font-size: 14px; color: var(--read-text-soft); margin: 0 0 6px 0; }
.hp-iron-rule {
  font-size: 13px; color: var(--read-text-soft);
  background: var(--read-cite-bg);
  padding: 8px 12px; border-left: 3px solid var(--read-han);
  border-radius: 4px; margin: 0;
}
.hp-form {
  background: var(--read-surface); padding: 16px; border-radius: 8px;
  border: 1px solid var(--read-border);
  display: flex; flex-direction: column; gap: 12px;
}
.hp-row { display: flex; gap: 12px; flex-wrap: wrap; }
.hp-row label, .hp-ct-label {
  display: flex; flex-direction: column; gap: 4px;
  font-size: 13px; flex: 1; min-width: 180px;
  color: var(--read-text-soft);
}
.hp-row input, .hp-row select, .hp-form textarea {
  padding: 8px 10px; border: 1px solid var(--read-border);
  background: var(--read-bg-soft); color: var(--read-text); border-radius: 4px;
  font-size: 14px;
}
.hp-form textarea { resize: vertical; font-family: inherit; }
.hp-preset { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; font-size: 12px; color: var(--read-text-dim); }
.hp-preset-btn {
  background: var(--read-note-bg); color: var(--read-jade-soft);
  border: 1px solid color-mix(in srgb, var(--read-jade) 38%, transparent);
  padding: 4px 10px; border-radius: 12px;
  font-size: 12px; cursor: pointer;
  transition: background-color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart);
}
.hp-preset-btn:hover { background: var(--read-overlay-hover); border-color: var(--read-jade); }
.hp-btn {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg); border: none; padding: 11px 20px; border-radius: 6px;
  font-weight: 600; cursor: pointer; font-size: 14.5px;
  align-self: flex-start;
  box-shadow: var(--read-btn-shadow);
  transition: opacity 140ms var(--ease-out-quart);
}
.hp-btn:hover:not(:disabled) { opacity: 0.92; }
.hp-btn:disabled { opacity: 0.5; cursor: wait; }
.hp-error { color: var(--read-vermilion-text); font-size: 13px; }

.hp-card {
  background: var(--read-surface); padding: 16px 18px; border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--hanh-moc);
  color: var(--read-text);
}
.hp-card h3 { color: var(--read-heading); margin: 0 0 12px 0; font-size: 17px; }
.hp-card h4 { color: var(--read-jade-soft); margin: 8px 0; font-size: 15px; }
.hp-snapshot-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px;
}
.hp-snapshot-grid > div {
  background: var(--read-bg-soft); padding: 10px; border-radius: 6px;
  border: 1px solid var(--read-border);
  text-align: center;
}
.hp-snapshot-grid small { display: block; color: var(--read-text-dim); font-size: 11px; }
.hp-snapshot-grid strong { display: block; margin-top: 4px; color: var(--read-heading); font-size: 15px; }
.hp-snapshot-grid strong[data-strength="yếu"] { color: var(--hanh-hoa); }
.hp-snapshot-grid strong[data-strength="vừa"] { color: var(--hanh-tho); }
.hp-snapshot-grid strong[data-strength="mạnh"] { color: var(--hanh-moc); }

.hp-chan-thuong { border-left-color: var(--hanh-hoa); }
.hp-ct-input { font-size: 14px; color: var(--read-han); }
.hp-tag {
  font-size: 11px; padding: 2px 8px; margin: 0 6px; border-radius: 3px;
  background: var(--read-overlay-hover); color: var(--read-bg); font-weight: 600;
}
.hp-empty { font-style: italic; color: var(--read-text-dim); }

.hp-weakness { border-left-color: var(--hanh-tho); }
.hp-weakness-item {
  background: var(--read-bg-soft); padding: 10px 14px; border-radius: 4px;
  border-left: 3px solid var(--hanh-tho); margin-bottom: 10px;
}
.hp-reason { font-size: 13px; color: var(--read-text-soft); margin: 4px 0 8px 0; }
.hp-bieu-hien { padding-left: 18px; }
.hp-bieu-hien li { font-size: 13px; margin: 2px 0; }

.hp-advice-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; }
.hp-col ul { padding-left: 16px; font-size: 13px; }
.hp-col li { margin-bottom: 4px; line-height: 1.5; }
.hp-duong h4 { color: var(--hanh-moc); }
.hp-tranh h4 { color: var(--hanh-hoa); }
.hp-vd h4 { color: var(--hanh-thuy); }

.hp-dv { border-left-color: var(--read-han); }
.hp-iron-rule-footer {
  font-size: 13px; color: var(--read-text-soft);
  background: var(--read-cite-bg); padding: 10px 14px; border-radius: 4px;
  border-left: 3px solid var(--read-han);
}
.hp-md-details summary {
  cursor: pointer; font-weight: 600; color: var(--read-han);
  padding: 8px 0;
}
.hp-md {
  margin-top: 8px; padding: 16px; background: var(--read-bg-soft);
  border: 1px solid var(--read-border); color: var(--read-text);
  border-radius: 6px; font-size: 13px; line-height: 1.7;
  max-height: 600px; overflow-y: auto;
}
.hp-md :deep(h1) { font-size: 20px; color: var(--hanh-moc); }
.hp-md :deep(h2) { font-size: 17px; color: var(--read-heading); margin-top: 20px; }
.hp-md :deep(h3) { font-size: 15px; color: var(--read-jade-soft); }
.hp-md :deep(ul) { padding-left: 20px; }

/* ── Đông Y Full ────────────────────────────────────────────────────── */
.hp-btn-group { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.hp-btn-dy {
  background: var(--read-surface-elevated);
  color: var(--read-heading);
  border: 1px solid var(--hanh-hoa);
  box-shadow: none;
}
.hp-dy-header { margin-top: 24px; padding-top: 16px; border-top: 1px solid var(--read-border); }
.hp-dy-header h3 { color: var(--read-han); margin: 0; font-size: 20px; }
.hp-dy-header p { font-size: 13px; color: var(--read-text-dim); margin: 4px 0 0 0; }
.hp-dy-card h3 { color: var(--read-heading); font-size: 16px; }
.hp-dy-card p { font-size: 13px; margin: 6px 0; }
.hp-dy-card ul { padding-left: 18px; font-size: 13px; }
.hp-big-que { font-size: 22px; margin: 0 6px; color: var(--read-han); }
.hp-ad-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 10px;
}
.hp-ad-grid > div {
  background: var(--read-bg-soft); padding: 10px; border-radius: 4px; text-align: center;
  border: 1px solid var(--read-border);
}
.hp-ad-grid small { display: block; color: var(--read-text-dim); font-size: 11px; }
.hp-ad-grid strong { display: block; color: var(--read-heading); font-size: 16px; margin: 4px 0; }
.hp-ad-grid em { font-size: 12px; color: var(--read-text-soft); }
.hp-ad-base-rate {
  margin: 6px 0 10px 0;
  padding: 8px 11px;
  font-size: 12px;
  line-height: 1.5;
  color: var(--read-text-soft);
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-border-strong);
  border-radius: 5px;
}
.hp-ad-base-rate b { color: var(--read-heading); }
.hp-ad-base-rate code {
  padding: 0 3px;
  border-radius: 3px;
  background: var(--read-cite-bg);
  color: var(--read-text);
  font-size: 11.5px;
}
.hp-ad-cols { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.hp-ad-cols h5 { color: var(--read-jade-soft); font-size: 13px; margin: 4px 0; }
.hp-ad-cols ul { font-size: 12px; }
.hp-ts-primary {
  display: flex; gap: 16px; align-items: center;
  background: var(--read-vermilion-soft); padding: 12px; border-radius: 6px; margin: 10px 0;
}
.hp-ts-number {
  font-size: 36px; font-weight: 700; color: var(--read-han); font-family: monospace;
  background: var(--read-cite-bg); padding: 8px 16px; border-radius: 6px;
  border: 1px solid var(--read-border-strong);
}
.hp-ts-primary > div { flex: 1; }
.hp-ts-primary > div b { color: var(--read-heading); }
.hp-ts-primary > div p { font-size: 12px; color: var(--read-text-soft); margin: 4px 0 0 0; }
.hp-ts-trich { font-size: 12px; color: var(--read-text-soft); padding: 6px 10px; border-left: 2px solid var(--hanh-hoa); }
.hp-ts-huongdan {
  background: var(--read-bg-soft); padding: 10px; border-radius: 4px;
  border: 1px solid var(--read-border);
  font-size: 13px; margin: 10px 0; color: var(--read-text);
}
.hp-ts-warning {
  font-size: 12px; padding: 8px 12px;
  background: var(--read-vermilion-soft); color: var(--read-vermilion-text);
  border-left: 3px solid var(--read-vermilion); border-radius: 4px; margin-top: 10px;
}

/* ── Lịch 12 Tháng ──────────────────────────────────────────────────── */
.hp-btn-month {
  background: var(--read-surface-elevated);
  color: var(--read-heading);
  border: 1px solid var(--hanh-thuy);
  box-shadow: none;
}
.hp-year-input {
  min-width: 124px; width: 128px; padding: 8px 10px; border: 1px solid var(--read-border);
  background: var(--read-bg-soft); color: var(--read-text); border-radius: 4px; font-size: 14px;
  box-sizing: border-box;
}
.hp-month-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px; margin-top: 12px;
}
.hp-month-cell {
  background: var(--read-bg-soft); padding: 10px 12px; border-radius: 6px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-text-dim); font-size: 12px;
}
.hp-month-cell[data-level="🟢"] { border-left-color: var(--hanh-moc); background: var(--read-note-bg); }
.hp-month-cell[data-level="🟡"] { border-left-color: var(--hanh-tho); background: var(--read-cite-bg); }
.hp-month-cell[data-level="🟠"] { border-left-color: var(--read-han); background: color-mix(in srgb, var(--read-han) 10%, transparent); }
.hp-month-cell[data-level="🔴"] { border-left-color: var(--hanh-hoa); background: var(--read-vermilion-soft); }
.hp-month-head { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; }
.hp-month-head strong { color: var(--read-heading); font-size: 14px; }
.hp-month-head small { color: var(--read-text-dim); font-size: 11px; }
.hp-month-lvl { font-size: 16px; }
.hp-month-can-chi { color: var(--read-han); font-size: 13px; margin-bottom: 4px; }
.hp-month-meaning { color: var(--read-text); margin-bottom: 4px; font-size: 12px; }
.hp-month-tang { color: var(--read-jade-soft); font-size: 11px; margin-bottom: 2px; }
.hp-month-ts { font-size: 11px; }
.hp-month-ts code { background: var(--read-cite-bg); color: var(--read-heading); padding: 1px 6px; border-radius: 3px; }
.hp-month-cross {
  margin-top: 6px; padding: 6px 8px; background: var(--read-vermilion-soft);
  border-left: 2px solid var(--read-vermilion); font-size: 11px; color: var(--read-vermilion-text);
}
.hp-month-detail { margin-top: 6px; font-size: 11px; }
.hp-month-detail summary { cursor: pointer; color: var(--read-han); }
.hp-month-detail ul { padding-left: 16px; margin: 4px 0; }
.hp-month-detail li { margin: 2px 0; }

/* Cầu nối hai mắt */
.hp-two-eyes { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 640px) {
  .hp-two-eyes { grid-template-columns: 1fr; }
  .hp-row { flex-direction: column; }
  .hp-row label, .hp-ct-label { width: 100%; min-width: 0; }
  .hp-row input, .hp-row select, .hp-form textarea, .hp-year-input {
    width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box;
  }
  .hp-btn-group { flex-direction: column; align-items: stretch; }
  .hp-btn { width: 100%; min-height: 44px; }
}
.hp-badge { display: inline-block; padding: 3px 12px; border-radius: 12px; font-size: 13px; font-weight: 600; }
.hp-badge.ok {
  background: var(--read-note-bg); color: var(--read-jade-soft);
  border: 1px solid color-mix(in srgb, var(--read-jade) 42%, transparent);
}
.hp-badge.warn {
  background: var(--read-cite-bg); color: var(--read-han);
  border: 1px solid var(--read-border-strong);
}
.hp-src { color: var(--read-text-dim); font-style: italic; }
.hp-muted { color: var(--read-text-dim); font-style: italic; }
.hp-warn-inline { color: var(--read-vermilion-text); font-size: 12px; margin-top: 6px; }
.hp-btn-bridge {
  background: var(--read-surface-elevated);
  color: var(--read-heading);
  border: 1px solid var(--read-jade);
  box-shadow: none;
}
.hp-pdf-box {
  margin-top: 12px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.hp-pdf-label { color: var(--read-text-dim); font-size: 0.82rem; }
.hp-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.hp-dual-imagery {
  margin: 10px 0 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
  gap: 10px;
}
.hp-dual-card {
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.hp-dual-card .hp-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.hp-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.hp-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.hp-dual-card .hp-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.hp-base-rate-drawer,
.hp-tier3 { margin: 10px 0; }
.hp-base-rate-drawer > summary,
.hp-tier3 > summary {
  cursor: pointer; font-size: 0.88em; font-weight: 600;
  color: var(--read-text-dim); padding: 4px 0;
}
.hp-base-rate-drawer > summary:focus-visible,
.hp-tier3 > summary:focus-visible { outline: 2px solid var(--read-link); outline-offset: 2px; border-radius: 3px; }
</style>
