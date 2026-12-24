<script setup>
/**
 * CungPhuTheBacPhaiPanel — Luận cung Phu Thê theo BẮC PHÁI Trung Châu (Vương Đình Chi).
 *
 * Source: Trung Châu Tử Vi Đẩu Số 2, section 5.3 (Vương Đình Chi)
 * Engine: engine/tu_vi/chiem_phu_the.py
 * API: POST /api/tu-vi/cung-phu-the/bac-phai
 *
 * Feature flagship cho chủ đề "bạn trẻ + hôn nhân + gia đình".
 * Public access — không cần VIP (paradigm lookup từ seed JSON).
 */
import { ref, computed } from "vue";
import LaSoFullChart from "./LaSoFullChart.vue";
import { kemMui } from "../lib/dongHo.js";

const PHU_THE_ART_BASE = "/oracle-cards/tu-vi-bac-phai/phu-the-trung-chau";
const PHU_THE_ART = {
  tuThamHoaLoc: {
    src: `${PHU_THE_ART_BASE}/82-phu-the-tu-tham-hoa-loc-trung-chau.webp`,
    alt: "Tử Vi Tham Lang Hóa Lộc tại cung Phu Thê theo Trung Châu",
  },
  taHuuPhucDuc: {
    src: `${PHU_THE_ART_BASE}/83-phu-the-ta-huu-phuc-duc-hoi-chieu.webp`,
    alt: "Tả Hữu Phúc Đức hội chiếu cung Phu Thê",
  },
  quanLocDoiCung: {
    src: `${PHU_THE_ART_BASE}/84-phu-the-quan-loc-doi-cung.webp`,
    alt: "Trục đối cung Phu Thê và Quan Lộc",
  },
  vuKhucMenhChu: {
    src: `${PHU_THE_ART_BASE}/85-phu-the-vu-khuc-menh-chu-can-bang.webp`,
    alt: "Mệnh chủ Vũ Khúc cân bằng trong quan hệ Phu Thê",
  },
};

// PER-USER props — App.vue truyền activePerson từ store
// (guest dùng local store, authenticated dùng API user_persons).
// KHÔNG có hardcode founder fallback.
const props = defineProps({
  personKey: { type: String, default: "" },
  birthDatetimeLocal: { type: String, default: "" },
  gender: { type: String, default: "" },
  name: { type: String, default: "" },
});

// Phải có ít nhất birth_datetime_local + gender để cast lá số
const canFetch = computed(
  () => Boolean(props.birthDatetimeLocal && props.gender)
);

const loading = ref(false);
const error = ref("");
const result = ref(null);

const cungPhuThe = computed(() => result.value?.data?.cung_phu_the || null);
const chinhTinh = computed(() => result.value?.data?.chinh_tinh || []);
const phuTinh = computed(() => result.value?.data?.phu_tinh || []);
const satTinh = computed(() => result.value?.data?.sat_tinh || []);
const lucSat = computed(() => result.value?.data?.luc_sat_trong_cung || []);
const hoaKi = computed(() => result.value?.data?.hoa_ki_trong_cung || []);
const toHopDoi = computed(() => result.value?.data?.to_hop_doi || null);
const canhBao = computed(() => result.value?.data?.canh_bao || []);
const banChatSao = computed(() => result.value?.data?.luan_giai?.ban_chat_sao || []);
const viTriParadigm = computed(() => result.value?.data?.luan_giai?.vi_tri_paradigm || {});
const toHopSummary = computed(() => result.value?.data?.luan_giai?.to_hop_summary || null);
const thayToSu = computed(() => result.value?.thay_to_su || []);

// Cross-reference panel: Mệnh + Phúc Đức + Đại Vận hiện tại + Thái Dương/Thái Âm
const crossRef = computed(() => result.value?.cross_reference || null);
// Đặc điểm BẠN ĐỜI (vợ/chồng) — mới 2026-06-08, bundle bump 2026-06-09
const partnerTraits = computed(() => result.value?.partner_traits || null);
const nguUanFocus = computed(() => result.value?.ngu_uan_focus || null);
const nguUanMenh = computed(() => nguUanFocus.value?.menh || null);
const nguUanPhuThe = computed(() => nguUanFocus.value?.phu_the || null);

// Full lá số 12 ô — đối chiếu với anlasotuvi.com
const laSoFull = computed(() => result.value?.la_so || null);

// Engine v2 — 6 quy luật mới (Tứ Hóa, đào hoa phạm chủ, Tả-Hữu hội, đối cung, Mệnh chủ)
const v2 = computed(() => result.value?.quy_luat || null);
const v2Bias = computed(() => v2.value?.tu_tham_bias || null);
const v2Rules = computed(() => v2.value?.quy_luat_v2 || null);

// Engine v3 — cross-bind Phúc Đức + Mệnh
const v3Rules = computed(() => result.value?.quy_luat?.quy_luat_v3 || null);
const v3CrossBind = computed(() => result.value?.quy_luat?.cross_bind_phuc_duc || null);

// Engine v4 — Phase 2-5 (13 quy luật cross-bind 12 cung) + meta panorama
const v4Rules = computed(() => result.value?.quy_luat?.quy_luat_v4 || null);
const v4Panorama = computed(() => result.value?.quy_luat?.panorama_hon_nhan || null);
const v4DetectedRules = computed(() => {
  const rules = v4Rules.value || {};
  return Object.entries(rules)
    .filter(([_, r]) => r?.detected)
    .map(([key, r]) => ({ key, paradigm: r.paradigm }));
});

const isTuThamPhuThe = computed(() => {
  const stars = new Set(chinhTinh.value || []);
  return stars.has("Tử Vi") && stars.has("Tham Lang");
});
const showTuThamHero = computed(() => Boolean(isTuThamPhuThe.value || v2Bias.value?.is_tu_tham));
const showTaHuuArt = computed(() => Boolean(
  v2Rules.value?.["4_ta_huu_doi_hoi_chieu"]?.detected ||
  v3Rules.value?.["15_ta_huu_phuc_duc"]?.detected
));
const showQuanLocArt = computed(() => Boolean(v2Rules.value?.["5_doi_cung_vo_chinh_dieu"]?.paradigm));
const showVuKhucArt = computed(() => v2Rules.value?.["6_menh_chu_anh_huong"]?.menh_chu === "Vũ Khúc");

async function fetchLuanGiai() {
  loading.value = true;
  error.value = "";
  try {
    const body = {
      person_key: props.personKey,
      birth_datetime_local: props.birthDatetimeLocal,
      gender: props.gender,
      name: props.name || "Người dùng",
    };
    const r = await fetch("/api/tu-vi/cung-phu-the/bac-phai", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui(body)),
    });
    const data = await r.json();
    if (data.status === "ok") {
      result.value = data;
    } else {
      error.value = data.message || "Lỗi không xác định";
    }
  } catch (e) {
    error.value = String(e);
  } finally {
    loading.value = false;
  }
}

function fmtFieldName(k) {
  return k.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function isCurrentDv(dv) {
  const cur = crossRef.value?.dai_van_hien_tai?.current_dai_van;
  return cur && cur.start_age === dv.start_age && cur.end_age === dv.end_age;
}

// Parse paradigm string thành { headline, body, citations }
// Headline = ngắn gọn (~120 chars), Body = giải thích chi tiết, Citations = trích nguồn sách
function parseParadigm(text) {
  if (!text || typeof text !== "string") return { headline: "", body: "", citations: [] };
  const raw = text.trim();
  // Extract citations dạng (sách Trung Châu Q2 p<số> §<số>...) hoặc (Q2 §...)
  const citationRegex = /\((?:sách\s+)?(?:Trung Châu\s+)?Q\d[^)]*?p\d+[^)]*?\)|\((?:sách\s+)?Trung Châu[^)]*?§[\d.]+[^)]*?\)|\(p\d+[^)]*?\)|\(founder confirm[^)]*?\)/gi;
  const citations = [];
  let cleaned = raw.replace(citationRegex, (m) => {
    citations.push(m.replace(/^\(|\)$/g, "").trim());
    return "⟦CITE⟧";
  });
  // Tách phần "Refined" / "Paradigm:" / "Bổ sung Q" thành body
  // Mọi thứ trước "⟦CITE⟧" đầu tiên hoặc trước câu thứ 2 = headline
  cleaned = cleaned.replace(/⟦CITE⟧/g, "").trim();
  // Split câu đầu tiên (chấm hoặc → hoặc ; phân cách)
  const firstSep = cleaned.search(/(?<=[\w'"])(?:\.\s+(?:[A-ZĐÊÂÔƠÚÝÍ]|\*\*)|;\s+)/);
  let headline = cleaned;
  let body = "";
  if (firstSep > 0 && firstSep < 200) {
    headline = cleaned.slice(0, firstSep + 1).trim();
    body = cleaned.slice(firstSep + 1).trim();
  } else if (cleaned.length > 180) {
    // Fallback: cắt tại 160 chars + giữ ranh giới từ
    const cutAt = cleaned.lastIndexOf(" ", 180);
    headline = cleaned.slice(0, cutAt > 80 ? cutAt : 180).trim() + "…";
    body = cleaned.slice(cutAt > 80 ? cutAt : 180).trim();
  }
  return { headline, body, citations, raw };
}

// Lấy icon đầu paradigm (emoji)
function paradigmIcon(text, kind) {
  if (!text) return kind === "cat" ? "✓" : "⚠";
  const match = text.match(/^([\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}✅⚠✓⭐🌓🕉💫⚖🚶👫💼🌸🎭🏥🌏🧠📜💬💰🕯👤🎂])/u);
  return match ? match[1] : (kind === "cat" ? "✓" : "⚠");
}

function ruleColor(rule) {
  if (!rule || !rule.detected) return "muted";
  if (rule.is_cat === true) return "success";
  if (rule.is_cat === false) return "warning";
  return "warning";
}

function starLine(reading) {
  const stars = reading?.chinh_tinh || [];
  const hoa = reading?.hoa_attachments || [];
  const hoaText = hoa.length
    ? " · " + hoa.map((h) => `${h.star} Hóa ${h.hoa}`).join(", ")
    : "";
  return stars.length ? `${stars.join(" + ")}${hoaText}` : "Vô Chính Diệu";
}

function mieuHamLine(reading) {
  const entries = Object.entries(reading?.mieu_ham || {});
  return entries.map(([s, lv]) => `${s}: ${lv}`).join(" · ");
}
</script>

<template>
  <div class="phu-the-panel">
    <header class="panel-header">
      <h2>💑 Cung Phu Thê — Bắc Phái</h2>
      <div class="school-tag">Trung Châu · Vương Đình Chi</div>
    </header>

    <div v-if="!canFetch" class="no-chart-hint">
      <p>🪐 Chưa có lá số. Vui lòng:</p>
      <ul>
        <li>👉 Mở tab <strong>"Hồ sơ"</strong> để nhập ngày-giờ sinh của Anh/Chị,</li>
        <li>Hoặc dùng URL share: <code>?birth=YYYY-MM-DD-HH-{nam|nu}</code></li>
      </ul>
      <p class="hint-note">
        <em>Tính năng dùng lá số CỦA RIÊNG bạn — KHÔNG dùng lá số của người khác.</em>
      </p>
    </div>

    <button
      v-else-if="!result && !loading"
      class="btn-primary"
      @click="fetchLuanGiai"
    >
      🔮 Luận cung Phu Thê của <strong>{{ name || "bạn" }}</strong>
    </button>

    <div v-if="loading" class="loading">
      Đang xem lá số của bạn...
    </div>
    <div v-if="error" class="error">
      ⚠ {{ error }}
    </div>

    <div v-if="result" class="result">
      <!-- ─── FULL LÁ SỐ 12 Ô (đối chiếu với sách / website Tử Vi khác) -->
      <details v-if="laSoFull" class="card la-so-full-card">
        <summary>
          <span class="badge badge-chart">🗺 LÁ SỐ ĐẦY ĐỦ — 12 ô</span>
          <span class="match-count">Xem để đối chiếu với sách / website khác</span>
        </summary>
        <LaSoFullChart :la-so="laSoFull" highlight-palace="Phu Thê" />
      </details>

      <figure v-if="showTuThamHero" class="phu-the-art phu-the-hero-art">
        <img :src="PHU_THE_ART.tuThamHoaLoc.src" :alt="PHU_THE_ART.tuThamHoaLoc.alt" loading="lazy" decoding="async" />
        <figcaption>
          <strong>Tử-Tham Hóa Lộc tại Phu Thê</strong>
          <span>Quan hệ có sức hút, tài nguyên và chí tiến thủ; Trung Châu không đọc đơn giản thành đào hoa xấu.</span>
        </figcaption>
      </figure>

      <!-- Ngũ Uẩn focus — đọc đúng trục lá số: Mệnh × Phu Thê -->
      <section v-if="nguUanMenh?.ngu_uan || nguUanPhuThe?.ngu_uan" class="card ngu-uan-focus-card">
        <div class="ngu-uan-focus-head">
          <div>
            <h3>☸ Ngũ Uẩn cá nhân — Mệnh × Phu Thê</h3>
            <p>{{ nguUanFocus?.note }}</p>
          </div>
          <span>{{ nguUanFocus?.school }}</span>
        </div>

        <div class="ngu-uan-focus-grid">
          <article v-if="nguUanMenh?.ngu_uan" class="ngu-uan-focus-panel menh">
            <div class="focus-kicker">Mệnh {{ nguUanMenh.branch }}</div>
            <h4>{{ starLine(nguUanMenh) }}</h4>
            <p class="focus-main">{{ nguUanMenh.main_reading }}</p>
            <p v-if="mieuHamLine(nguUanMenh)" class="focus-level">{{ mieuHamLine(nguUanMenh) }}</p>
            <div v-if="nguUanMenh.ngu_uan.thuan || nguUanMenh.ngu_uan.lech" class="focus-two-sides">
              <p v-if="nguUanMenh.ngu_uan.thuan">▲ {{ nguUanMenh.ngu_uan.thuan }}</p>
              <p v-if="nguUanMenh.ngu_uan.lech">▽ {{ nguUanMenh.ngu_uan.lech }}</p>
            </div>
            <details class="focus-details">
              <summary>Sắc · Thọ · Tưởng · Hành · Thức</summary>
              <dl>
                <template v-for="u in nguUanMenh.ngu_uan.ngu_uan" :key="'menh-' + u.key">
                  <dt>{{ u.label }}</dt>
                  <dd>{{ u.text }}</dd>
                </template>
              </dl>
            </details>
          </article>

          <article v-if="nguUanPhuThe?.ngu_uan" class="ngu-uan-focus-panel phu-the">
            <div class="focus-kicker">Phu Thê {{ nguUanPhuThe.branch }}</div>
            <h4>{{ starLine(nguUanPhuThe) }}</h4>
            <p class="focus-main">{{ nguUanPhuThe.main_reading }}</p>
            <p v-if="mieuHamLine(nguUanPhuThe)" class="focus-level">{{ mieuHamLine(nguUanPhuThe) }}</p>
            <div v-if="(nguUanPhuThe.ngu_uan.hoa_notes || []).length" class="focus-hoa-notes">
              <p v-for="(hn, i) in nguUanPhuThe.ngu_uan.hoa_notes" :key="'hn-focus-' + i">✺ {{ hn }}</p>
            </div>
            <div v-if="nguUanPhuThe.ngu_uan.thuan || nguUanPhuThe.ngu_uan.lech" class="focus-two-sides">
              <p v-if="nguUanPhuThe.ngu_uan.thuan">▲ {{ nguUanPhuThe.ngu_uan.thuan }}</p>
              <p v-if="nguUanPhuThe.ngu_uan.lech">▽ {{ nguUanPhuThe.ngu_uan.lech }}</p>
            </div>
            <details class="focus-details">
              <summary>Sắc · Thọ · Tưởng · Hành · Thức</summary>
              <dl>
                <template v-for="u in nguUanPhuThe.ngu_uan.ngu_uan" :key="'phu-' + u.key">
                  <dt>{{ u.label }}</dt>
                  <dd>{{ u.text }}</dd>
                </template>
              </dl>
            </details>
          </article>
        </div>
      </section>

      <!-- Cung position + stars -->
      <div class="card cung-card">
        <div class="cung-pos">
          <span class="label">Cung Phu Thê tại</span>
          <span class="branch">{{ cungPhuThe?.branch }}</span>
        </div>
        <div v-if="chinhTinh.length" class="stars-list">
          <div class="star-row">
            <span class="star-label">⭐ Chính tinh:</span>
            <span v-for="s in chinhTinh" :key="s" class="star-chip primary">{{ s }}</span>
          </div>
          <div v-if="phuTinh.length" class="star-row">
            <span class="star-label">☆ Phụ tinh:</span>
            <span v-for="s in phuTinh" :key="s" class="star-chip">{{ s }}</span>
          </div>
          <div v-if="satTinh.length" class="star-row">
            <span class="star-label">⚠ Sát tinh:</span>
            <span v-for="s in satTinh" :key="s" class="star-chip warning">{{ s }}</span>
          </div>
        </div>
        <div v-else class="vo-chinh">Vô chính diệu — mượn sao đối cung</div>
      </div>

      <!-- Tổ hợp đôi summary -->
      <div v-if="toHopSummary" class="card to-hop-card">
        <h3>🔗 Tổ hợp đôi</h3>
        <p class="to-hop-note">{{ toHopSummary.noi_dung }}</p>
      </div>

      <!-- Engine v2: 6 quy luật mới -->
      <div v-if="v2Rules" class="card v2-card">
        <h3>🔬 Phân tích 6 quy luật (Engine v2)</h3>

        <div v-if="v2Bias" class="bias-conclusion">
          <div class="bias-headline">{{ v2Bias.ket_luan }}</div>
          <ul class="bias-reasons">
            <li v-for="(ly, i) in v2Bias.ly_do" :key="i">{{ ly }}</li>
          </ul>
        </div>

        <details class="v2-details">
          <summary>Xem chi tiết 6 quy luật</summary>
          <div class="rule-grid">
            <div class="rule">
              <strong>1. Tứ Hóa tại chính tinh:</strong>
              <span v-if="Object.keys(v2Rules['1_tu_hoa_at_chinh_tinh'] || {}).length">
                <span v-for="(star, key) in v2Rules['1_tu_hoa_at_chinh_tinh']" :key="key" class="hoa-chip">
                  {{ star }} Hóa {{ key }}
                </span>
              </span>
              <span v-else class="muted">không</span>
            </div>
            <div class="rule">
              <strong>2. Đào hoa phạm chủ:</strong>
              <span :class="v2Rules['2_dao_hoa_pham_chu'].detected ? 'warning' : 'success'">
                {{ v2Rules['2_dao_hoa_pham_chu'].paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>3. Xương-Khúc:</strong>
              <span>{{ v2Rules['3_xuong_khuc_anh_huong'].note }}</span>
            </div>
            <div class="rule">
              <strong>4. Tả-Hữu hội chiếu tam phương:</strong>
              <span :class="v2Rules['4_ta_huu_doi_hoi_chieu'].detected ? 'success' : 'muted'">
                {{ v2Rules['4_ta_huu_doi_hoi_chieu'].note }}
              </span>
            </div>
            <div class="rule">
              <strong>5. Đối cung (Quan Lộc):</strong>
              <figure v-if="showQuanLocArt" class="phu-the-art phu-the-rule-art">
                <img :src="PHU_THE_ART.quanLocDoiCung.src" :alt="PHU_THE_ART.quanLocDoiCung.alt" loading="lazy" decoding="async" />
                <figcaption>Phu Thê và Quan Lộc chia sẻ trục ảnh hưởng; hôn nhân không tách khỏi đường sự nghiệp.</figcaption>
              </figure>
              <span>{{ v2Rules['5_doi_cung_vo_chinh_dieu'].paradigm }}</span>
            </div>
            <div class="rule">
              <strong>6. Mệnh chủ ({{ v2Rules['6_menh_chu_anh_huong'].menh_chu }}):</strong>
              <figure v-if="showVuKhucArt" class="phu-the-art phu-the-rule-art">
                <img :src="PHU_THE_ART.vuKhucMenhChu.src" :alt="PHU_THE_ART.vuKhucMenhChu.alt" loading="lazy" decoding="async" />
                <figcaption>Mệnh chủ Vũ Khúc cần cân bằng kỷ luật, tài chính và quyền quyết định bằng lắng nghe.</figcaption>
              </figure>
              <span>{{ v2Rules['6_menh_chu_anh_huong'].paradigm }}</span>
            </div>
            <div v-if="v2Rules['7_thai_duong_thai_am_mieu_ham']" class="rule">
              <strong>7. {{ v2Rules['7_thai_duong_thai_am_mieu_ham'].key_star }} (xem kèm):</strong>
              <span :class="v2Rules['7_thai_duong_thai_am_mieu_ham'].verdict === 'cát' ? 'success' : (v2Rules['7_thai_duong_thai_am_mieu_ham'].verdict === 'hung' ? 'warning' : '')">
                {{ v2Rules['7_thai_duong_thai_am_mieu_ham'].paradigm }}
              </span>
            </div>
          </div>
        </details>
      </div>

      <!-- Đại Vận Phu Thê chain -->
      <div v-if="v2Rules?.['8_dai_van_phu_the_chain']?.length" class="card dai-van-card">
        <h3>📅 8 Đại Vận — Cung Phu Thê</h3>
        <table class="dai-van-table">
          <thead>
            <tr><th>Tuổi</th><th>Mệnh ĐV</th><th>Phu Thê ĐV</th><th>Chính tinh</th><th>Cảnh báo</th></tr>
          </thead>
          <tbody>
            <tr v-for="dv in v2Rules['8_dai_van_phu_the_chain'].slice(0, 8)" :key="dv.start_age">
              <td>{{ dv.start_age }}–{{ dv.end_age }}</td>
              <td>{{ dv.menh_branch }}</td>
              <td><strong>{{ dv.phu_the_branch }}</strong></td>
              <td>{{ dv.phu_the_chinh_tinh.join(", ") || "—" }}</td>
              <td>
                <span v-if="dv.canh_bao?.length" class="warning">{{ dv.canh_bao[0] }}</span>
                <span v-else class="muted">—</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Đặc điểm BẠN ĐỜI (vợ/chồng) qua sao chính diệu Phu Thê -->
      <div v-if="partnerTraits && partnerTraits.traits?.length" class="card partner-traits-card">
        <h3>💑 Đặc điểm {{ partnerTraits.role === 'vợ' ? 'Vợ' : 'Chồng' }} của bạn ({{ partnerTraits.tinh_he }} tại cung {{ partnerTraits.phu_the_branch }})</h3>
        <p class="hint-note">
          <em>{{ partnerTraits.note }}</em>
        </p>
        <ul class="partner-traits-list">
          <li v-for="(t, i) in partnerTraits.traits" :key="'pt-'+i" :class="'trait-cat-' + t.category">
            <span class="trait-cat-badge">{{ t.category.replace('_', ' ') }}</span>
            <span class="trait-text">{{ t.trait }}</span>
            <span v-if="t.warning" class="trait-warning">⚠ {{ t.warning }}</span>
            <span class="trait-source">📚 {{ t.source }}</span>
          </li>
        </ul>
        <p class="hint-note partner-summary">{{ partnerTraits.summary }}</p>
      </div>

      <!-- Engine v4: Panorama Toàn cảnh Hôn nhân (meta — đếm động) -->
      <div v-if="v4Panorama" class="card panorama-card">
        <h3>🌍 Toàn Cảnh Hôn Nhân ({{ v4Panorama.total_rules_evaluated || 47 }} quy luật Bắc Phái)</h3>
        <div class="panorama-score">
          <div class="score-item cat">
            <span class="num">{{ v4Panorama.score_cat }}</span>
            <span class="lbl">Điểm cát ✅</span>
          </div>
          <div class="score-item hung">
            <span class="num">{{ v4Panorama.score_hung }}</span>
            <span class="lbl">Cảnh báo ⚠</span>
          </div>
          <div class="score-item overall" :class="v4Panorama.overall.replace(/\s+/g, '-').toLowerCase()">
            <span class="num-text">{{ v4Panorama.overall }}</span>
            <span class="lbl">Kết luận</span>
          </div>
        </div>
        <p class="hint-note">{{ v4Panorama.summary }}</p>

        <details v-if="v4DetectedRules.length" class="v4-details">
          <summary>🔍 Xem {{ v4DetectedRules.length }} quy luật Phase 2-5 đã kích hoạt</summary>
          <ul class="v4-rules-list">
            <li v-for="r in v4DetectedRules" :key="r.key">
              <strong>{{ r.key }}:</strong> {{ r.paradigm }}
            </li>
          </ul>
        </details>
      </div>

      <!-- Engine v3: Cross-bind Phúc Đức + Mệnh -->
      <div v-if="v3CrossBind" class="card cross-bind-card">
        <h3>🔗 Cross-bind Phúc Đức × Mệnh × Phu Thê</h3>
        <figure v-if="showTaHuuArt" class="phu-the-art phu-the-inline-art">
          <img :src="PHU_THE_ART.taHuuPhucDuc.src" :alt="PHU_THE_ART.taHuuPhucDuc.alt" loading="lazy" decoding="async" />
          <figcaption>
            <strong>Tả-Hữu / Phúc Đức hội chiếu</strong>
            <span>Nền phúc và sao trợ lực làm quan hệ bớt đơn độc, tăng khả năng nâng đỡ lẫn nhau.</span>
          </figcaption>
        </figure>
        <p class="hint-note">
          <em>Sách Trung Châu: "Phải xem KÈM cung Phúc Đức + Mệnh — đạo lý hôn nhân + cảnh báo tinh thần cross-bind."</em>
        </p>
        <!-- Sao trong Phúc Đức + Mệnh -->
        <div class="v3-stars-row">
          <div v-if="v3CrossBind.phuc_duc_chinh_tinh?.length" class="v3-palace-stars">
            <strong>Phúc Đức:</strong>
            <span v-for="s in v3CrossBind.phuc_duc_chinh_tinh" :key="'pdc-'+s" class="star-chip primary">{{ s }}</span>
            <span v-for="s in (v3CrossBind.phuc_duc_phu_tinh || [])" :key="'pdp-'+s" class="star-chip">{{ s }}</span>
            <span v-for="s in (v3CrossBind.phuc_duc_sat_tinh || [])" :key="'pds-'+s" class="star-chip warning">{{ s }}</span>
          </div>
          <div v-if="v3CrossBind.menh_chinh_tinh?.length" class="v3-palace-stars">
            <strong>Mệnh:</strong>
            <span v-for="s in v3CrossBind.menh_chinh_tinh" :key="'mc-'+s" class="star-chip primary">{{ s }}</span>
            <span v-for="s in (v3CrossBind.menh_phu_tinh || [])" :key="'mp-'+s" class="star-chip">{{ s }}</span>
            <span v-for="s in (v3CrossBind.menh_sat_tinh || [])" :key="'ms-'+s" class="star-chip warning">{{ s }}</span>
          </div>
        </div>

        <div v-if="v3CrossBind.summary" class="v3-summary">
          📊 {{ v3CrossBind.summary }}
        </div>

        <!-- Cảnh báo + Điểm cát — giao diện mới: card đẹp, headline rõ, citation collapse -->
        <div v-if="v3CrossBind.diem_cat_cross?.length || v3CrossBind.canh_bao_cross?.length" class="paradigm-results">
          <div v-if="v3CrossBind.diem_cat_cross?.length" class="paradigm-section section-cat">
            <h4 class="paradigm-heading">
              <span class="paradigm-count">{{ v3CrossBind.diem_cat_cross.length }}</span>
              <span class="paradigm-label">✨ Điểm cát — thuận lợi</span>
            </h4>
            <ul class="paradigm-cards">
              <li v-for="(c, i) in v3CrossBind.diem_cat_cross" :key="'cat-'+i" class="paradigm-card cat">
                <div class="card-head">
                  <span class="card-icon">{{ paradigmIcon(c, 'cat') }}</span>
                  <span class="card-headline">{{ parseParadigm(c).headline }}</span>
                </div>
                <details v-if="parseParadigm(c).body || parseParadigm(c).citations.length" class="card-detail">
                  <summary>Xem giải thích & trích dẫn</summary>
                  <p v-if="parseParadigm(c).body" class="detail-body">{{ parseParadigm(c).body }}</p>
                  <div v-if="parseParadigm(c).citations.length" class="detail-cites">
                    <span v-for="(cit, j) in parseParadigm(c).citations" :key="j" class="citation-chip">📚 {{ cit }}</span>
                  </div>
                </details>
              </li>
            </ul>
          </div>

          <div v-if="v3CrossBind.canh_bao_cross?.length" class="paradigm-section section-hung">
            <h4 class="paradigm-heading">
              <span class="paradigm-count">{{ v3CrossBind.canh_bao_cross.length }}</span>
              <span class="paradigm-label">⚠ Cảnh báo — cần chú ý</span>
            </h4>
            <ul class="paradigm-cards">
              <li v-for="(c, i) in v3CrossBind.canh_bao_cross" :key="'hung-'+i" class="paradigm-card hung">
                <div class="card-head">
                  <span class="card-icon">{{ paradigmIcon(c, 'hung') }}</span>
                  <span class="card-headline">{{ parseParadigm(c).headline }}</span>
                </div>
                <details v-if="parseParadigm(c).body || parseParadigm(c).citations.length" class="card-detail">
                  <summary>Xem giải thích & trích dẫn</summary>
                  <p v-if="parseParadigm(c).body" class="detail-body">{{ parseParadigm(c).body }}</p>
                  <div v-if="parseParadigm(c).citations.length" class="detail-cites">
                    <span v-for="(cit, j) in parseParadigm(c).citations" :key="j" class="citation-chip">📚 {{ cit }}</span>
                  </div>
                </details>
              </li>
            </ul>
          </div>
        </div>

        <details v-if="v3Rules" class="v3-details">
          <summary>Xem chi tiết 22 quy luật cross-bind (Q10-Q72)</summary>
          <div class="rule-grid">
            <!-- Q10-Q13: Xương-Khúc + Văn Khúc Kỵ + Địa Không -->
            <div class="rule">
              <strong>Q10 · Văn Khúc Hóa Kỵ ở Phúc Đức / Phu Thê / Mệnh:</strong>
              <span :class="v3Rules['10_van_khuc_hoa_ki_cross']?.detected ? 'warning' : 'muted'">
                {{ v3Rules['10_van_khuc_hoa_ki_cross']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q11 · Xương-Khúc giáp Phu Thê:</strong>
              <span :class="v3Rules['11_xuong_khuc_giap_phu_the']?.detected ? 'warning' : 'muted'">
                {{ v3Rules['11_xuong_khuc_giap_phu_the']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q12 · Xương-Khúc chia rẽ cát:</strong>
              <span :class="v3Rules['12_xuong_khuc_chia_re_cat']?.detected ? 'success' : 'muted'">
                {{ v3Rules['12_xuong_khuc_chia_re_cat']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q13 · Địa Không cross Phúc/Phu/Tử:</strong>
              <span :class="v3Rules['13_dia_khong_cross_tam_phuc']?.detected ? 'warning' : 'muted'">
                {{ v3Rules['13_dia_khong_cross_tam_phuc']?.paradigm }}
              </span>
            </div>
            <!-- Q14-Q18: combo Phúc Đức + sao đôi + Hóa + Mệnh Tướng cô độc -->
            <div class="rule">
              <strong>Q14 · Combo Phúc Đức cảnh báo (Liêm-Thất / Tử-Phá / Cơ-Cự / Vũ-Phá):</strong>
              <span :class="v3Rules['14_phuc_duc_combo_canh_bao']?.detected ? 'warning' : 'muted'">
                {{ v3Rules['14_phuc_duc_combo_canh_bao']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q15 · Tả-Hữu tại Phúc Đức (đôi/lẻ):</strong>
              <span :class="ruleColor(v3Rules['15_ta_huu_phuc_duc'])">
                {{ v3Rules['15_ta_huu_phuc_duc']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q16 · Khôi-Việt tại Phúc Đức (đôi/lẻ):</strong>
              <span :class="ruleColor(v3Rules['16_khoi_viet_phuc_duc'])">
                {{ v3Rules['16_khoi_viet_phuc_duc']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q17 · Hóa Lộc/Quyền/Khoa tại Phúc Đức:</strong>
              <span :class="v3Rules['17_cat_hoa_phuc_duc']?.detected ? 'success' : 'muted'">
                {{ v3Rules['17_cat_hoa_phuc_duc']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q18 · Mệnh Thiên Tướng kỵ cô độc:</strong>
              <span :class="ruleColor(v3Rules['18_menh_thien_tuong_co_doc'])">
                {{ v3Rules['18_menh_thien_tuong_co_doc']?.paradigm }}
              </span>
            </div>
            <!-- Q19-Q21: từ thâm nhuần vòng 1 Trung Châu Q2 (2026-06-08) -->
            <div class="rule">
              <strong>Q19 · Tử Vi Phu Thê "Tại Dã Cô Quân":</strong>
              <span :class="ruleColor(v3Rules['19_tu_vi_phu_the_tai_da_co_quan'])">
                {{ v3Rules['19_tu_vi_phu_the_tai_da_co_quan']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q20 · Thái Dương HÃM + sinh ban đêm:</strong>
              <span :class="ruleColor(v3Rules['20_thai_duong_ham_sinh_dem'])">
                {{ v3Rules['20_thai_duong_ham_sinh_dem']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q21 · Thiên Cơ + Thái Âm Tử Tức (con cái):</strong>
              <span :class="ruleColor(v3Rules['21_thien_co_thai_am_tu_tuc'])">
                {{ v3Rules['21_thien_co_thai_am_tu_tuc']?.paradigm }}
              </span>
            </div>
            <!-- Q22-Q24: từ thâm nhuần vòng 2 Trung Châu Q2 (2026-06-08) -->
            <div class="rule">
              <strong>Q22 · Sao đôi cặp (Mệnh + Phúc Đức + Phu Thê):</strong>
              <span :class="ruleColor(v3Rules['22_sao_doi_cap_3_cung'])">
                {{ v3Rules['22_sao_doi_cap_3_cung']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q23 · Vũ-Phá Tỵ-Hợi → quyết định xung động:</strong>
              <span :class="ruleColor(v3Rules['23_vu_pha_ty_hoi_nong_nay'])">
                {{ v3Rules['23_vu_pha_ty_hoi_nong_nay']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q24 · Vũ-Phá + sát Thiên Di → tai nạn xa nhà:</strong>
              <span :class="ruleColor(v3Rules['24_vu_pha_sat_thien_di'])">
                {{ v3Rules['24_vu_pha_sat_thien_di']?.paradigm }}
              </span>
            </div>
            <!-- Q29 + Q35 + Q40: từ thâm nhuần vòng 3-5 Trung Châu (2026-06-08) -->
            <div class="rule">
              <strong>Q29 · Tham Lang vượng — vật chất hay đào hoa phạm chủ:</strong>
              <span :class="ruleColor(v3Rules['29_tham_lang_chi_nam_tam_hop'])">
                {{ v3Rules['29_tham_lang_chi_nam_tam_hop']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q35 · Thiên Tướng Mệnh — Tài Ấm vs Hình Kỵ giáp:</strong>
              <span :class="ruleColor(v3Rules['35_thien_tuong_menh_giap_cuc'])">
                {{ v3Rules['35_thien_tuong_menh_giap_cuc']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q40 · "Phùng Phủ khán Tướng" cross-bind:</strong>
              <span :class="ruleColor(v3Rules['40_phung_phu_khan_tuong'])">
                {{ v3Rules['40_phung_phu_khan_tuong']?.paradigm }}
              </span>
            </div>
            <!-- Q54 + Q57: từ thâm nhuần vòng 6-8 Trung Châu (2026-06-08) -->
            <div class="rule">
              <strong>Q54 · Địa Không + Địa Kiếp đối Mệnh → khó khăn lúc nhỏ:</strong>
              <span :class="ruleColor(v3Rules['54_khong_kiep_doi_xung_menh'])">
                {{ v3Rules['54_khong_kiep_doi_xung_menh']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q57 · Đà La cung lục thân → âm ỉ kéo dài:</strong>
              <span :class="ruleColor(v3Rules['57_da_la_cung_luc_than'])">
                {{ v3Rules['57_da_la_cung_luc_than']?.paradigm }}
              </span>
            </div>
            <!-- Q71 + Q72: từ thâm nhuần vòng 9-11 (2026-06-08) -->
            <div class="rule">
              <strong>Q71 · Phá Toái + tài tinh → làm yếu tài khí:</strong>
              <span :class="ruleColor(v3Rules['71_pha_toai_tai_tinh'])">
                {{ v3Rules['71_pha_toai_tai_tinh']?.paradigm }}
              </span>
            </div>
            <div class="rule">
              <strong>Q72 · Long Trì-Phượng Các cung trọng yếu → tài nghệ:</strong>
              <span :class="ruleColor(v3Rules['72_phuong_cac_menh'])">
                {{ v3Rules['72_phuong_cac_menh']?.paradigm }}
              </span>
            </div>
            <!-- Q101 + Q103: từ thâm nhuần vòng 16 CHƯƠNG CỐT (2026-06-08) -->
            <div v-if="v3Rules['101_thien_tuong_ty_hoi_menh']" class="rule">
              <strong>Q101 · Thiên Tướng Tỵ/Hợi Mệnh = ổn nhất 12 cung:</strong>
              <span :class="ruleColor(v3Rules['101_thien_tuong_ty_hoi_menh'])">
                {{ v3Rules['101_thien_tuong_ty_hoi_menh']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['103_tu_tham_mao_dau_phu_the']" class="rule">
              <strong>Q103 · Tử-Tham Mão/Dậu Phu Thê = thuần dục vọng:</strong>
              <span :class="ruleColor(v3Rules['103_tu_tham_mao_dau_phu_the'])">
                {{ v3Rules['103_tu_tham_mao_dau_phu_the']?.paradigm }}
              </span>
            </div>
            <!-- Q105 + Q106: từ thâm nhuần vòng 17 CHƯƠNG CỐT (2026-06-08) -->
            <div v-if="v3Rules['105_liem_that_hung_tu_kien_nguyen']" class="rule">
              <strong>Q105 · Liêm-Thất Phúc Đức Mùi → Hùng Tú Kiển Nguyên:</strong>
              <span :class="ruleColor(v3Rules['105_liem_that_hung_tu_kien_nguyen'])">
                {{ v3Rules['105_liem_that_hung_tu_kien_nguyen']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['106_thien_luong_ngo_phu_mau']" class="rule">
              <strong>Q106 · Thiên Lương Ngọ Phụ Mẫu → lục thân khắc nhẹ:</strong>
              <span :class="ruleColor(v3Rules['106_thien_luong_ngo_phu_mau'])">
                {{ v3Rules['106_thien_luong_ngo_phu_mau']?.paradigm }}
              </span>
            </div>
            <!-- Q107 + Q112: từ thâm nhuần vòng 18-19 (2026-06-08, Anh confirm) -->
            <div v-if="v3Rules['107_liem_that_doat_kiem_tien_an_tu']" class="rule">
              <strong>Q107 · Liêm-Thất Phúc Đức → đoạt kiếm tiền xen ẩn tu:</strong>
              <span :class="ruleColor(v3Rules['107_liem_that_doat_kiem_tien_an_tu'])">
                {{ v3Rules['107_liem_that_doat_kiem_tien_an_tu']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['112_thien_tuong_loc_ton_an_tam_o_nha']" class="rule">
              <strong>Q112 · Mệnh Tướng có Lộc Tồn → an tâm khi ở nhà:</strong>
              <span :class="ruleColor(v3Rules['112_thien_tuong_loc_ton_an_tam_o_nha'])">
                {{ v3Rules['112_thien_tuong_loc_ton_an_tam_o_nha']?.paradigm }}
              </span>
            </div>
            <!-- Q127 + Q128 + Q131: từ thâm nhuần §5.1 Cung Viên Luận (2026-06-08, Anh confirm 3/3) -->
            <div v-if="v3Rules['127_thien_tuong_tham_moi_truong']" class="rule">
              <strong>Q127 · Thiên Tướng gặp thiện thì thiện, gặp ác thì ác:</strong>
              <span :class="ruleColor(v3Rules['127_thien_tuong_tham_moi_truong'])">
                {{ v3Rules['127_thien_tuong_tham_moi_truong']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['128_thien_luong_phu_mau_am_tinh']" class="rule">
              <strong>Q128 · Thiên Lương Phụ Mẫu = "ấm tinh" tinh thần:</strong>
              <span :class="ruleColor(v3Rules['128_thien_luong_phu_mau_am_tinh'])">
                {{ v3Rules['128_thien_luong_phu_mau_am_tinh']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['131_an_tu_tham_luyen_tran']" class="rule">
              <strong>Q131 · Chân dung tâm linh — ẩn tu nhưng tham luyến trần:</strong>
              <span :class="ruleColor(v3Rules['131_an_tu_tham_luyen_tran'])">
                {{ v3Rules['131_an_tu_tham_luyen_tran']?.paradigm }}
              </span>
            </div>
            <!-- Q134 + Q135 + Q139: từ §5.3 Phu Thê + §5.7 Thiên Di (2026-06-08, Anh confirm 3/4) -->
            <div v-if="v3Rules['134_tu_tham_phu_the_vo_chu_so_huu']" class="rule">
              <strong>Q134 · Tử-Tham Phu Thê → vợ là chủ sở hữu / đứng tên pháp lý:</strong>
              <span :class="ruleColor(v3Rules['134_tu_tham_phu_the_vo_chu_so_huu'])">
                {{ v3Rules['134_tu_tham_phu_the_vo_chu_so_huu']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['135_nam_tu_vi_phu_the_vo_su_nghiep']" class="rule">
              <strong>Q135 · Vợ NÊN có sự nghiệp riêng:</strong>
              <span :class="ruleColor(v3Rules['135_nam_tu_vi_phu_the_vo_su_nghiep'])">
                {{ v3Rules['135_nam_tu_vi_phu_the_vo_su_nghiep']?.paradigm }}
              </span>
            </div>
            <div v-if="v3Rules['139_thien_di_di_xa_khong_dinh_cu']" class="rule">
              <strong>Q139 · Thiên Di → đi xa OK, không định cư lâu dài:</strong>
              <span :class="ruleColor(v3Rules['139_thien_di_di_xa_khong_dinh_cu'])">
                {{ v3Rules['139_thien_di_di_xa_khong_dinh_cu']?.paradigm }}
              </span>
            </div>
          </div>
        </details>
      </div>

      <!-- Lưu Niên Markers -->
      <div v-if="v2Rules?.['9_luu_nien_markers']?.length" class="card luu-nien-card">
        <h3>🌸 Năm Hồng Loan / Thiên Hỉ đến Mệnh-Phu Thê (10 năm)</h3>
        <p class="hint-note">
          <em>Sách Trung Châu: "Lưu niên có Hồng Loan/Thiên Hỉ bay đến cung Mệnh hoặc Phu Thê có thể là ứng kỳ kết hôn / thai sản — NHƯNG cần tinh hệ chính diệu cát lợi ổn định."</em>
        </p>
        <ul class="luu-nien-list">
          <li v-for="m in v2Rules['9_luu_nien_markers']" :key="m.year">
            <strong>{{ m.year }}</strong> ({{ m.year_branch }}): {{ m.triggers.join("; ") }}
          </li>
        </ul>
      </div>

      <!-- Cảnh báo -->
      <div v-if="canhBao.length" class="card warning-card">
        <h3>⚠ Cảnh báo paradigm</h3>
        <ul>
          <li v-for="(cb, i) in canhBao" :key="i">{{ cb }}</li>
        </ul>
      </div>

      <!-- Per-star paradigm -->
      <div v-for="sao in banChatSao" :key="sao.ten" class="card star-card">
        <h3>⭐ {{ sao.ten }}</h3>
        <p v-if="sao.ban_chat" class="ban-chat">
          <strong>Bản chất:</strong> {{ sao.ban_chat }}
        </p>
        <p v-if="sao.co_ban" class="co-ban">
          <strong>Cơ bản:</strong> {{ sao.co_ban }}
        </p>

        <div v-if="viTriParadigm[sao.ten]" class="vi-tri">
          <h4>Tại cung {{ viTriParadigm[sao.ten].branch_pair }}:</h4>

          <!-- ✅ MATCHED — ứng với lá số riêng -->
          <div v-if="(viTriParadigm[sao.ten].matched || []).length" class="match-block">
            <div class="match-block-header">
              <span class="badge badge-match">✓ ỨNG VỚI LÁ SỐ NÀY</span>
              <span class="match-count">{{ viTriParadigm[sao.ten].matched.length }} dòng</span>
            </div>
            <ul class="paradigm-list matched">
              <li v-for="m in viTriParadigm[sao.ten].matched" :key="'m-'+m.key">
                <div class="row-head">
                  <strong>{{ m.label }}:</strong>
                  <span class="text">{{ m.text }}</span>
                </div>
                <div class="row-reason" v-if="m.reason">
                  <em>↪ lý do áp dụng:</em> {{ m.reason }}
                </div>
              </li>
            </ul>
          </div>

          <!-- ❌ UNMATCHED — paradigm chung, KHÔNG áp dụng -->
          <details v-if="(viTriParadigm[sao.ten].unmatched || []).length" class="unmatch-block">
            <summary>
              <span class="badge badge-unmatch">○ Paradigm CHUNG — KHÔNG ứng với lá số</span>
              <span class="match-count">{{ viTriParadigm[sao.ten].unmatched.length }} dòng (xem để hiểu sách nói gì)</span>
            </summary>
            <ul class="paradigm-list unmatched">
              <li v-for="u in viTriParadigm[sao.ten].unmatched" :key="'u-'+u.key">
                <div class="row-head">
                  <strong>{{ u.label }}:</strong>
                  <span class="text muted">{{ u.text }}</span>
                </div>
                <div class="row-reason" v-if="u.reason">
                  <em>↪ vì sao KHÔNG áp dụng:</em> {{ u.reason }}
                </div>
              </li>
            </ul>
          </details>

          <!-- 📚 Citation -->
          <div v-if="viTriParadigm[sao.ten].citation" class="citation">
            📖 <strong>Nguồn:</strong>
            {{ viTriParadigm[sao.ten].citation.book }} —
            <em>{{ viTriParadigm[sao.ten].citation.section }}</em>
          </div>
        </div>
      </div>

      <!-- ─── Cross-Reference Panel — Mệnh + Phúc Đức + Đại Vận + Thái Dương/Thái Âm -->
      <div v-if="crossRef" class="card cross-ref-card">
        <h3>🔗 Cần xem kèm — Render thật cho lá số của bạn</h3>
        <p class="cross-ref-intro">
          Sách Trung Châu §5.3: <em>cung Phu Thê KHÔNG đứng một mình</em> —
          phải đối chiếu 4 yếu tố sau để hiểu chính xác.
        </p>

        <!-- 1. Cung Mệnh -->
        <details v-if="crossRef.cung_menh" class="xr-block" open>
          <summary>
            <span class="xr-badge xr-menh">① Cung Mệnh</span>
            <span class="xr-pos">tại <strong>{{ crossRef.cung_menh.branch }}</strong></span>
          </summary>
          <div class="xr-body">
            <div class="xr-stars">
              <span v-for="s in crossRef.cung_menh.chinh_tinh" :key="'mc-'+s" class="star-chip primary">{{ s }}</span>
              <span v-for="s in crossRef.cung_menh.phu_tinh" :key="'mp-'+s" class="star-chip">{{ s }}</span>
              <span v-for="s in crossRef.cung_menh.sat_tinh" :key="'ms-'+s" class="star-chip warning">{{ s }}</span>
              <span v-for="s in crossRef.cung_menh.sao_q2" :key="'mq-'+s" class="star-chip">{{ s }}</span>
            </div>
            <div v-if="crossRef.cung_menh.hoa_in_palace?.length" class="xr-hoa">
              <span v-for="h in crossRef.cung_menh.hoa_in_palace" :key="h" class="hoa-chip">{{ h }}</span>
            </div>
            <ul class="xr-paradigm">
              <li v-for="(p, i) in crossRef.cung_menh.paradigms" :key="i">{{ p }}</li>
            </ul>
            <p class="xr-note"><em>{{ crossRef.cung_menh.note }}</em></p>
          </div>
        </details>

        <!-- 2. Cung Phúc Đức -->
        <details v-if="crossRef.cung_phuc_duc" class="xr-block" open>
          <summary>
            <span class="xr-badge xr-phuc">② Cung Phúc Đức</span>
            <span class="xr-pos">tại <strong>{{ crossRef.cung_phuc_duc.branch }}</strong></span>
            <span class="xr-tag">cross-bind QUAN TRỌNG NHẤT</span>
          </summary>
          <div class="xr-body">
            <div class="xr-stars">
              <span v-for="s in crossRef.cung_phuc_duc.chinh_tinh" :key="'pc-'+s" class="star-chip primary">{{ s }}</span>
              <span v-for="s in crossRef.cung_phuc_duc.phu_tinh" :key="'pp-'+s" class="star-chip">{{ s }}</span>
              <span v-for="s in crossRef.cung_phuc_duc.sat_tinh" :key="'ps-'+s" class="star-chip warning">{{ s }}</span>
              <span v-for="s in crossRef.cung_phuc_duc.sao_q2" :key="'pq-'+s" class="star-chip">{{ s }}</span>
            </div>
            <div v-if="crossRef.cung_phuc_duc.hoa_in_palace?.length" class="xr-hoa">
              <span v-for="h in crossRef.cung_phuc_duc.hoa_in_palace" :key="h" class="hoa-chip">{{ h }}</span>
            </div>
            <ul v-if="crossRef.cung_phuc_duc.paradigms?.length" class="xr-paradigm">
              <li v-for="(p, i) in crossRef.cung_phuc_duc.paradigms" :key="i">{{ p }}</li>
            </ul>
            <ul v-if="crossRef.cung_phuc_duc.sao_doi_notes?.length" class="xr-sao-doi">
              <li v-for="(n, i) in crossRef.cung_phuc_duc.sao_doi_notes" :key="i"
                  :class="{ ok: n.startsWith('✓'), warn: n.startsWith('⚠') }">
                {{ n }}
              </li>
            </ul>
            <ul v-if="crossRef.cung_phuc_duc.canh_bao_cross?.length" class="xr-canh-bao">
              <li v-for="(c, i) in crossRef.cung_phuc_duc.canh_bao_cross" :key="i">{{ c }}</li>
            </ul>
            <p class="xr-note"><em>{{ crossRef.cung_phuc_duc.note }}</em></p>
          </div>
        </details>

        <!-- 3. Đại Vận hiện tại -->
        <details v-if="crossRef.dai_van_hien_tai" class="xr-block" open>
          <summary>
            <span class="xr-badge xr-dv">③ Đại Vận hiện tại</span>
            <span v-if="crossRef.dai_van_hien_tai.current_age" class="xr-pos">
              tuổi <strong>{{ crossRef.dai_van_hien_tai.current_age }}</strong>
            </span>
          </summary>
          <div class="xr-body">
            <div v-if="crossRef.dai_van_hien_tai.current_dai_van" class="xr-dv-current">
              <strong>Đang trong đại vận {{ crossRef.dai_van_hien_tai.current_dai_van.start_age }}–{{ crossRef.dai_van_hien_tai.current_dai_van.end_age }} tuổi</strong> ·
              Mệnh đại vận tại <strong>{{ crossRef.dai_van_hien_tai.current_dai_van.menh_branch }}</strong> ·
              Phu Thê đại vận tại <strong>{{ crossRef.dai_van_hien_tai.current_dai_van.phu_the_branch }}</strong>
              <span v-if="crossRef.dai_van_hien_tai.current_dai_van.phu_the_chinh_tinh?.length">
                ({{ crossRef.dai_van_hien_tai.current_dai_van.phu_the_chinh_tinh.join(", ") }})
              </span>
            </div>
            <table v-if="crossRef.dai_van_hien_tai.all_dai_van?.length" class="dai-van-table">
              <thead>
                <tr>
                  <th>Tuổi</th>
                  <th>Mệnh đại vận</th>
                  <th>Phu Thê đại vận</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(dv, i) in crossRef.dai_van_hien_tai.all_dai_van" :key="i"
                    :class="{ 'dv-current': isCurrentDv(dv) }">
                  <td>{{ dv.start_age }}–{{ dv.end_age }}</td>
                  <td>{{ dv.menh_branch }}</td>
                  <td>
                    <strong>{{ dv.phu_the_branch }}</strong>
                    <span v-if="dv.phu_the_chinh_tinh?.length" class="muted">
                      ({{ dv.phu_the_chinh_tinh.join(", ") }})
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
            <p class="xr-note"><em>{{ crossRef.dai_van_hien_tai.note }}</em></p>
          </div>
        </details>

        <!-- 4. Thái Dương / Thái Âm miếu hãm -->
        <details v-if="crossRef.thai_duong_thai_am" class="xr-block" open>
          <summary>
            <span class="xr-badge xr-tdta">④ Thái Dương / Thái Âm — miếu hãm</span>
          </summary>
          <div class="xr-body">
            <div v-if="crossRef.thai_duong_thai_am.thai_duong" class="xr-tdta-row">
              <strong>☀ Thái Dương</strong>
              tại <strong>{{ crossRef.thai_duong_thai_am.thai_duong.branch }}</strong> ·
              <span class="xr-level" :class="'lvl-' + (crossRef.thai_duong_thai_am.thai_duong.level || '').toLowerCase()">
                {{ crossRef.thai_duong_thai_am.thai_duong.level_label || crossRef.thai_duong_thai_am.thai_duong.level }}
              </span>
              <div class="xr-paradigm-single">→ {{ crossRef.thai_duong_thai_am.thai_duong.paradigm }}</div>
            </div>
            <div v-if="crossRef.thai_duong_thai_am.thai_am" class="xr-tdta-row">
              <strong>☾ Thái Âm</strong>
              tại <strong>{{ crossRef.thai_duong_thai_am.thai_am.branch }}</strong> ·
              <span class="xr-level" :class="'lvl-' + (crossRef.thai_duong_thai_am.thai_am.level || '').toLowerCase()">
                {{ crossRef.thai_duong_thai_am.thai_am.level_label || crossRef.thai_duong_thai_am.thai_am.level }}
              </span>
              <div class="xr-paradigm-single">→ {{ crossRef.thai_duong_thai_am.thai_am.paradigm }}</div>
            </div>
            <p class="xr-note"><em>{{ crossRef.thai_duong_thai_am.note }}</em></p>
          </div>
        </details>
      </div>

      <!-- Disclaimer (trí tuệ Iron Rule) -->
      <div class="card disclaimer-card">
        <p class="disclaimer">
          📜 <em>Paradigm Bắc phái Trung Châu = đọc ĐỒNG DẠNG, KHÔNG predict tuyệt đối.
          Cung Phu Thê chỉ phản chiếu KHUYNH HƯỚNG hôn nhân, không phải số phận cố định.</em>
        </p>
        <div class="thay-credit">
          <strong>Thầy tổ sư:</strong> {{ thayToSu.join(", ") }}
        </div>
        <div class="source">
          <strong>Nguồn:</strong> {{ result?.data?.source }}
        </div>
      </div>

      <button class="btn-secondary" @click="result = null">
        🔄 Đoán lại
      </button>
    </div>
  </div>
</template>

<style scoped>
/* ─── Dark sepia theme matching project reading-comfort tokens
   --read-bg: #1d1813 (warm dark)
   --read-text: #e9dcc6 (cream)
   --read-heading: #f3e6c8 (light cream)
   --read-han: #d9b977 (amber)
   --read-rule: #c9a14a (gold)
   --read-border: rgba(201, 161, 74, 0.22)

   Tất cả surface dùng translucent dark — dễ đọc, không chói. */

.phu-the-panel {
  padding: 16px;
  font-family: var(--font-family, "Inter", -apple-system, sans-serif);
  color: var(--read-text, #e9dcc6);
  background: var(--read-bg, #1d1813);
  border-radius: 8px;
  line-height: 1.55;
}
.panel-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
  border-bottom: 2px solid var(--read-rule, #c9a14a);
  padding-bottom: 10px;
  margin-bottom: 16px;
}
.panel-header h2 {
  margin: 0;
  font-size: 1.45em;
  color: var(--read-heading, #f3e6c8);
}
.school-tag {
  font-size: 0.85em;
  color: var(--read-han, #d9b977);
  font-style: italic;
}

/* ─── Buttons ──────────────────────────────────────────────── */
.btn-primary {
  background: var(--read-han, #d9b977);
  color: #1d1813;
  border: none;
  padding: 12px 24px;
  border-radius: 6px;
  font-size: 1.05em;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}
.btn-primary:hover { background: var(--read-rule, #c9a14a); }
.btn-secondary {
  background: transparent;
  color: var(--read-han, #d9b977);
  border: 1px solid var(--read-rule, #c9a14a);
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 12px;
}
.btn-secondary:hover {
  background: rgba(201, 161, 74, 0.12);
}

/* ─── States ──────────────────────────────────────────────── */
.loading { padding: 24px; text-align: center; font-style: italic; color: var(--read-text-dim, rgba(233, 220, 198, 0.72)); }
.error {
  padding: 12px;
  color: #ff8a8a;
  background: rgba(204, 51, 51, 0.15);
  border: 1px solid rgba(204, 51, 51, 0.35);
  border-radius: 6px;
}

.no-chart-hint {
  padding: 14px;
  background: rgba(201, 161, 74, 0.10);
  border: 1px dashed var(--read-rule, #c9a14a);
  border-radius: 6px;
  font-size: 0.95em;
  color: var(--read-text, #e9dcc6);
}
.no-chart-hint ul { margin: 8px 0 8px 20px; }
.no-chart-hint code {
  background: rgba(217, 185, 119, 0.18);
  color: var(--read-han, #d9b977);
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 0.92em;
}
.hint-note {
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.88em;
  margin-top: 8px;
}

/* ─── Cards: tất cả dùng translucent dark — KHÔNG trắng ──────── */
.result { display: flex; flex-direction: column; gap: 14px; }

.card {
  background: var(--read-surface, #221b14);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 8px;
  padding: 16px;
  color: var(--read-text, #e9dcc6);
}

.card h3 {
  color: var(--read-heading, #f3e6c8);
  margin: 0 0 10px;
  font-size: 1.1em;
}
.card h4 {
  color: var(--read-han, #d9b977);
  margin: 12px 0 6px;
  font-size: 0.98em;
}

/* ─── Bắc Phái Phu Thê art — dot09 Trung Châu ─────────────── */
.phu-the-art {
  margin: 0;
  overflow: hidden;
  background: rgba(10, 8, 6, 0.42);
  border: 1px solid rgba(217, 185, 119, 0.24);
  border-radius: 8px;
}
.phu-the-art img {
  display: block;
  width: 100%;
  height: auto;
  object-fit: cover;
}
.phu-the-art figcaption {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 10px 12px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.88em;
  line-height: 1.45;
}
.phu-the-art figcaption strong {
  color: var(--read-han, #d9b977);
  font-size: 1.02em;
}
.phu-the-hero-art {
  border-color: rgba(217, 185, 119, 0.38);
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.24);
}
.phu-the-hero-art img {
  aspect-ratio: 16 / 9;
  max-height: 420px;
}
.phu-the-inline-art {
  display: grid;
  grid-template-columns: minmax(220px, 38%) 1fr;
  align-items: stretch;
  margin: 4px 0 12px;
}
.phu-the-inline-art img {
  height: 100%;
  min-height: 170px;
}
.phu-the-inline-art figcaption {
  justify-content: center;
}
.phu-the-rule-art {
  display: grid;
  grid-template-columns: 132px 1fr;
  align-items: center;
  gap: 0;
  margin: 6px 0 8px;
}
.phu-the-rule-art img {
  height: 96px;
}
.phu-the-rule-art figcaption {
  font-size: 0.84em;
}

/* ─── Ngũ Uẩn focus — Mệnh × Phu Thê ─────────────────────── */
.ngu-uan-focus-card {
  background:
    radial-gradient(circle at 12% 18%, rgba(126, 87, 194, 0.16), transparent 34%),
    radial-gradient(circle at 88% 12%, rgba(72, 187, 120, 0.12), transparent 30%),
    rgba(18, 14, 10, 0.78);
  border-color: rgba(217, 185, 119, 0.30);
}
.ngu-uan-focus-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
  margin-bottom: 14px;
}
.ngu-uan-focus-head h3 {
  margin-bottom: 4px;
}
.ngu-uan-focus-head p {
  margin: 0;
  max-width: 760px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.9em;
}
.ngu-uan-focus-head > span {
  flex: 0 0 auto;
  color: var(--read-han, #d9b977);
  font-size: 0.78em;
  font-style: italic;
  white-space: nowrap;
  opacity: 0.85;
}
.ngu-uan-focus-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.ngu-uan-focus-panel {
  padding: 13px;
  border: 1px solid rgba(217, 185, 119, 0.20);
  border-radius: 8px;
  background: rgba(10, 8, 6, 0.42);
}
.ngu-uan-focus-panel.menh {
  border-left: 3px solid rgba(126, 87, 194, 0.82);
}
.ngu-uan-focus-panel.phu-the {
  border-left: 3px solid rgba(72, 187, 120, 0.82);
}
.focus-kicker {
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
  font-size: 0.78em;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}
.ngu-uan-focus-panel h4 {
  margin: 3px 0 8px;
  color: var(--read-heading, #f3e6c8);
  font-size: 1.02em;
}
.focus-main {
  margin: 0;
  color: var(--read-text, #e9dcc6);
  font-size: 0.93em;
  line-height: 1.65;
}
.focus-level {
  margin: 8px 0 0;
  color: var(--read-han, #d9b977);
  font-size: 0.84em;
}
.focus-two-sides,
.focus-hoa-notes {
  display: grid;
  gap: 6px;
  margin-top: 10px;
}
.focus-two-sides p,
.focus-hoa-notes p {
  margin: 0;
  padding: 7px 9px;
  border-radius: 6px;
  background: rgba(217, 185, 119, 0.08);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.85em;
  line-height: 1.5;
}
.focus-details {
  margin-top: 10px;
}
.focus-details summary {
  color: var(--read-han, #d9b977);
  cursor: pointer;
  font-size: 0.86em;
  font-weight: 650;
}
.focus-details dl {
  margin: 9px 0 0;
}
.focus-details dt {
  margin-top: 8px;
  color: var(--read-heading, #f3e6c8);
  font-size: 0.84em;
  font-weight: 700;
}
.focus-details dd {
  margin: 3px 0 0;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.84em;
  line-height: 1.58;
}

/* ─── Cung position card ──────────────────────────────────── */
.cung-card {
  background: linear-gradient(135deg, rgba(217, 185, 119, 0.12) 0%, rgba(201, 161, 74, 0.06) 100%);
  border-color: rgba(217, 185, 119, 0.35);
}
.cung-pos { font-size: 1.1em; margin-bottom: 10px; }
.cung-pos .label { color: var(--read-text-dim, rgba(233, 220, 198, 0.72)); }
.cung-pos .branch {
  font-size: 1.8em;
  font-weight: bold;
  color: var(--read-han, #d9b977);
  margin-left: 10px;
}
.stars-list { display: flex; flex-direction: column; gap: 8px; }
.star-row { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.star-label {
  font-weight: 600;
  min-width: 110px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
}
.star-chip {
  background: rgba(217, 185, 119, 0.12);
  border: 1px solid rgba(217, 185, 119, 0.30);
  color: var(--read-text, #e9dcc6);
  padding: 3px 10px;
  border-radius: 14px;
  font-size: 0.92em;
}
.star-chip.primary {
  background: rgba(217, 185, 119, 0.22);
  border-color: var(--read-han, #d9b977);
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}
.star-chip.warning {
  background: rgba(204, 51, 51, 0.15);
  border-color: rgba(204, 51, 51, 0.55);
  color: #ff8a8a;
}
.vo-chinh { font-style: italic; color: var(--read-text-faint, rgba(233, 220, 198, 0.5)); }

/* ─── Tổ hợp đôi card ─────────────────────────────────────── */
.to-hop-card {
  background: rgba(91, 229, 211, 0.06);
  border-color: rgba(91, 229, 211, 0.25);
}
.to-hop-note { margin: 0; font-style: italic; color: var(--read-text, #e9dcc6); }

/* ─── Engine v2 — Phân tích bias ──────────────────────────── */
.v2-card {
  background: linear-gradient(135deg, rgba(91, 229, 211, 0.10) 0%, rgba(126, 234, 218, 0.04) 100%);
  border-color: rgba(91, 229, 211, 0.30);
}
.bias-headline {
  font-size: 1.18em;
  font-weight: bold;
  padding: 8px 0;
  color: var(--read-heading, #f3e6c8);
}
.bias-reasons { margin: 4px 0 0 20px; padding: 0; font-size: 0.95em; }
.bias-reasons li { margin: 5px 0; }

.v2-details, .v3-details, .v4-details { margin-top: 12px; }
.v2-details summary,
.v3-details summary,
.v4-details summary {
  cursor: pointer;
  font-weight: 600;
  padding: 6px 8px;
  background: rgba(217, 185, 119, 0.08);
  border-radius: 4px;
  color: var(--read-han, #d9b977);
}
.v2-details summary:hover,
.v3-details summary:hover,
.v4-details summary:hover { background: rgba(217, 185, 119, 0.16); }

.rule-grid { display: flex; flex-direction: column; gap: 10px; margin-top: 10px; }
.rule { font-size: 0.93em; }
.rule strong {
  display: block;
  margin-bottom: 3px;
  color: var(--read-heading, #f3e6c8);
}
.rule .muted { color: var(--read-text-faint, rgba(233, 220, 198, 0.5)); font-style: italic; }
.rule .success { color: #7eeada; }
.rule .warning { color: #ffb88a; font-weight: 600; }

/* ─── Đại Vận table ───────────────────────────────────────── */
.dai-van-card {
  background: rgba(232, 201, 90, 0.06);
  border-color: rgba(232, 201, 90, 0.30);
}
.dai-van-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.92em;
  color: var(--read-text, #e9dcc6);
}
.dai-van-table th,
.dai-van-table td {
  padding: 8px;
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  text-align: left;
}
.dai-van-table th {
  background: rgba(217, 185, 119, 0.12);
  font-weight: 600;
  color: var(--read-han, #d9b977);
}
.dai-van-table td strong { color: var(--read-han, #d9b977); }

/* ─── Lưu Niên markers ────────────────────────────────────── */
.luu-nien-card {
  background: rgba(232, 201, 90, 0.06);
  border-color: rgba(232, 201, 90, 0.30);
}
.luu-nien-list { margin: 8px 0 0 20px; padding: 0; font-size: 0.95em; }
.luu-nien-list li { margin: 5px 0; }
.luu-nien-list strong { color: var(--read-han, #d9b977); }

/* ─── Cross-bind v3 ───────────────────────────────────────── */
.cross-bind-card {
  background: rgba(169, 200, 160, 0.08);
  border-color: rgba(169, 200, 160, 0.30);
}
.v3-stars-row {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  margin: 10px 0 8px;
}
.v3-palace-stars {
  flex: 1;
  min-width: 240px;
  padding: 8px 12px;
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.6));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 5px;
  font-size: 0.92em;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}
.v3-palace-stars strong {
  color: var(--read-han, #d9b977);
  margin-right: 6px;
}
.v3-summary {
  margin: 10px 0;
  padding: 8px 12px;
  background: rgba(217, 185, 119, 0.10);
  border-left: 3px solid var(--read-rule, #c9a14a);
  border-radius: 3px;
  color: var(--read-han, #d9b977);
  font-weight: 600;
  font-size: 0.95em;
}

/* ─── Panorama v4 (meta 26 quy luật) — nổi bật ────────────── */
.panorama-card {
  background: linear-gradient(135deg, rgba(217, 185, 119, 0.18) 0%, rgba(201, 161, 74, 0.10) 100%);
  border-color: var(--read-rule, #c9a14a);
  border-width: 2px;
}
.panorama-card h3 { color: var(--read-han, #d9b977); }

/* ═══════════════════════════════════════════════════
 * Paradigm Results — Cảnh báo + Điểm cát giao diện mới
 * ═══════════════════════════════════════════════════ */
.paradigm-results {
  margin: 18px 0 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
.paradigm-section {
  background: rgba(255, 255, 255, 0.025);
  border-radius: 10px;
  padding: 14px 16px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.18));
}
.section-cat {
  background: linear-gradient(180deg, rgba(96, 195, 130, 0.08) 0%, rgba(96, 195, 130, 0.02) 100%);
  border-color: rgba(96, 195, 130, 0.32);
}
.section-hung {
  background: linear-gradient(180deg, rgba(232, 164, 104, 0.08) 0%, rgba(232, 164, 104, 0.02) 100%);
  border-color: rgba(232, 164, 104, 0.32);
}
.paradigm-heading {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 12px;
  font-size: 1.02em;
  font-weight: 600;
  letter-spacing: 0.2px;
}
.section-cat .paradigm-heading { color: rgba(150, 220, 175, 0.95); }
.section-hung .paradigm-heading { color: rgba(232, 180, 130, 0.95); }
.paradigm-count {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 28px;
  height: 28px;
  padding: 0 8px;
  border-radius: 14px;
  font-size: 0.92em;
  font-weight: 700;
  background: rgba(255, 255, 255, 0.08);
  color: var(--read-fg, #e6dfca);
}
.section-cat .paradigm-count { background: rgba(96, 195, 130, 0.22); color: #d6f3e1; }
.section-hung .paradigm-count { background: rgba(232, 164, 104, 0.22); color: #fadcc0; }
.paradigm-label { flex: 1; }

.paradigm-cards {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.paradigm-card {
  background: rgba(255, 255, 255, 0.035);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.16));
  border-radius: 8px;
  padding: 10px 12px;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}
.paradigm-card:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(201, 161, 74, 0.32);
}
.paradigm-card.cat { border-left: 3px solid rgba(96, 195, 130, 0.55); }
.paradigm-card.hung { border-left: 3px solid rgba(232, 164, 104, 0.55); }

.card-head {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}
.card-icon {
  font-size: 1.18em;
  line-height: 1.3;
  min-width: 22px;
}
.card-headline {
  flex: 1;
  font-size: 0.99em;
  line-height: 1.55;
  color: var(--read-fg, #e6dfca);
}

.card-detail {
  margin-top: 10px;
  border-top: 1px dashed var(--read-border, rgba(201, 161, 74, 0.14));
  padding-top: 8px;
}
.card-detail summary {
  cursor: pointer;
  color: var(--read-meta, rgba(230, 223, 202, 0.7));
  font-size: 0.86em;
  font-style: italic;
  user-select: none;
  outline: none;
  padding: 2px 0;
}
.card-detail summary:hover {
  color: var(--read-han, #d9b977);
}
.card-detail[open] summary {
  margin-bottom: 8px;
  color: var(--read-han, #d9b977);
}
.detail-body {
  margin: 8px 0 10px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.025);
  border-radius: 6px;
  font-size: 0.92em;
  line-height: 1.6;
  color: rgba(230, 223, 202, 0.88);
}
.detail-cites {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}
.citation-chip {
  display: inline-block;
  padding: 3px 10px;
  background: rgba(217, 185, 119, 0.14);
  border: 1px solid rgba(217, 185, 119, 0.32);
  border-radius: 12px;
  font-size: 0.82em;
  color: var(--read-han, #d9b977);
  font-style: italic;
}

/* Partner Traits card — đặc điểm vợ/chồng */
.partner-traits-card {
  background: linear-gradient(135deg, rgba(195, 100, 165, 0.10) 0%, rgba(170, 90, 145, 0.05) 100%);
  border-color: rgba(195, 130, 175, 0.55);
  border-width: 2px;
}
.partner-traits-card h3 { color: rgba(220, 165, 200, 0.95); }
.partner-traits-list {
  list-style: none;
  padding: 0;
  margin: 12px 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.partner-traits-list li {
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
  padding: 10px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.trait-cat-badge {
  display: inline-block;
  font-size: 0.78em;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 2px 8px;
  border-radius: 4px;
  background: rgba(217, 185, 119, 0.18);
  color: var(--read-han, #d9b977);
  align-self: flex-start;
}
.trait-text {
  font-size: 0.96em;
  color: var(--read-fg, #e6dfca);
  line-height: 1.6;
}
.trait-warning {
  font-size: 0.92em;
  color: #e8a468;
  font-style: italic;
  padding-left: 8px;
  border-left: 3px solid rgba(232, 164, 104, 0.6);
}
.trait-source {
  font-size: 0.78em;
  color: var(--read-meta, rgba(230, 223, 202, 0.55));
  font-style: italic;
}
.partner-summary {
  margin-top: 14px;
  font-weight: 600;
}
.panorama-score {
  display: flex;
  gap: 12px;
  margin: 14px 0;
  flex-wrap: wrap;
}
.score-item {
  flex: 1;
  min-width: 100px;
  text-align: center;
  padding: 14px 8px;
  background: rgba(255, 255, 255, 0.04);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
}
.score-item .num {
  display: block;
  font-size: 2em;
  font-weight: bold;
}
.score-item .num-text {
  display: block;
  font-size: 1.2em;
  font-weight: bold;
}
.score-item .lbl {
  display: block;
  font-size: 0.85em;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  margin-top: 4px;
}
.score-item.cat .num { color: #7eeada; }
.score-item.hung .num { color: #ffb88a; }
.score-item.overall.cát-thắng .num-text { color: #7eeada; }
.score-item.overall.hung-thắng .num-text { color: #ffb88a; }
.score-item.overall.trung-hòa .num-text { color: var(--read-han, #d9b977); }
.score-item.overall { border-color: rgba(217, 185, 119, 0.45); }

.v4-rules-list { margin: 8px 0 0 20px; font-size: 0.92em; }
.v4-rules-list li { margin: 6px 0; }
.v4-rules-list strong { color: var(--read-han, #d9b977); }

/* ─── Alerts inline (cảnh báo / điểm cát) ─────────────────── */
.alert.warning {
  background: rgba(204, 51, 51, 0.10);
  border: 1px solid rgba(204, 51, 51, 0.35);
  padding: 10px;
  border-radius: 4px;
  margin-top: 10px;
  color: #ffb88a;
}
.alert.success {
  background: rgba(91, 229, 211, 0.08);
  border: 1px solid rgba(91, 229, 211, 0.35);
  padding: 10px;
  border-radius: 4px;
  margin-top: 10px;
  color: #7eeada;
}
.alert ul { margin: 6px 0 0 20px; }
.alert strong { color: inherit; }

/* ─── Hoa chip (Tứ Hóa highlight) ─────────────────────────── */
.hoa-chip {
  display: inline-block;
  background: var(--read-han, #d9b977);
  color: #1d1813;
  border: 1px solid var(--read-rule, #c9a14a);
  padding: 2px 10px;
  border-radius: 12px;
  margin: 2px 4px 2px 0;
  font-size: 0.88em;
  font-weight: 600;
}

/* ─── Warning card (general) ──────────────────────────────── */
.warning-card {
  background: rgba(204, 51, 51, 0.08);
  border-color: rgba(204, 51, 51, 0.30);
}
.warning-card h3 { color: #ffb88a; }
.warning-card ul { margin: 0; padding-left: 20px; color: #ffb88a; }

/* ─── Per-star paradigm card ──────────────────────────────── */
.star-card {
  background: var(--read-surface, #221b14);
  border-color: rgba(217, 185, 119, 0.22);
}
.star-card h3 { color: var(--read-han, #d9b977); }
.ban-chat, .co-ban { margin: 6px 0; }
.ban-chat strong, .co-ban strong { color: var(--read-heading, #f3e6c8); }

.vi-tri h4 {
  margin: 14px 0 8px;
  font-size: 0.98em;
  color: var(--read-han, #d9b977);
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  padding-bottom: 4px;
}
.paradigm-list { margin: 0; padding-left: 20px; font-size: 0.92em; }
.paradigm-list li { margin: 8px 0; }
.paradigm-list strong { color: var(--read-han, #d9b977); }

/* ─── Match vs Unmatch blocks ────────────────────────────────────── */
.match-block {
  margin-top: 10px;
  padding: 12px;
  background: rgba(91, 229, 211, 0.06);
  border: 1px solid rgba(91, 229, 211, 0.32);
  border-left: 4px solid #5be5d3;
  border-radius: 6px;
}
.match-block-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}
.badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 4px;
  font-size: 0.82em;
  font-weight: 700;
  letter-spacing: 0.3px;
}
.badge-match {
  background: rgba(91, 229, 211, 0.22);
  color: #7eeada;
  border: 1px solid rgba(91, 229, 211, 0.45);
}
.badge-unmatch {
  background: rgba(233, 220, 198, 0.10);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
}
.badge-chart {
  background: rgba(126, 234, 218, 0.16);
  color: #7eeada;
  border: 1px solid rgba(126, 234, 218, 0.45);
}
.la-so-full-card {
  background: var(--read-surface, #221b14);
  border: 1px solid rgba(126, 234, 218, 0.30);
  border-left: 4px solid #7eeada;
}
.la-so-full-card summary {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  user-select: none;
  padding: 4px 0;
}
.la-so-full-card[open] summary {
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1px dashed var(--read-border, rgba(201, 161, 74, 0.22));
}
.match-count {
  font-size: 0.84em;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-style: italic;
}
.paradigm-list.matched li {
  border-bottom: 1px dashed rgba(91, 229, 211, 0.18);
  padding-bottom: 8px;
}
.paradigm-list.matched li:last-child { border-bottom: none; }
.row-head {
  line-height: 1.55;
}
.row-head .text {
  margin-left: 6px;
  color: var(--read-text, #e9dcc6);
}
.row-head .text.muted {
  color: var(--read-text-faint, rgba(233, 220, 198, 0.55));
  text-decoration: line-through;
  text-decoration-color: rgba(233, 220, 198, 0.25);
  text-decoration-style: dotted;
}
.row-reason {
  margin-top: 4px;
  padding: 4px 8px;
  font-size: 0.86em;
  color: var(--read-han, #d9b977);
  background: rgba(217, 185, 119, 0.06);
  border-radius: 3px;
  font-style: italic;
}
.unmatch-block {
  margin-top: 10px;
  padding: 8px 12px;
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.5));
  border: 1px dashed var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
  font-size: 0.92em;
}
.unmatch-block summary {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px 0;
  user-select: none;
}
.unmatch-block summary:hover { color: var(--read-han, #d9b977); }
.unmatch-block .paradigm-list { margin-top: 8px; }
.unmatch-block .row-reason {
  color: var(--read-text-faint, rgba(233, 220, 198, 0.55));
  background: rgba(204, 51, 51, 0.06);
}
.citation {
  margin-top: 10px;
  padding: 6px 10px;
  font-size: 0.84em;
  background: rgba(217, 185, 119, 0.06);
  border-left: 2px solid var(--read-rule, #c9a14a);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  border-radius: 3px;
}
.citation strong { color: var(--read-han, #d9b977); }

/* ─── Cross-Reference Panel ──────────────────────────────────────── */
.cross-ref-card {
  background: linear-gradient(135deg, rgba(126, 234, 218, 0.06) 0%, rgba(217, 185, 119, 0.06) 100%);
  border-color: rgba(126, 234, 218, 0.32);
  border-left: 4px solid #7eeada;
}
.cross-ref-card h3 {
  color: #7eeada;
  margin: 0 0 8px;
}
.cross-ref-intro {
  margin: 0 0 12px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
  font-size: 0.92em;
}

.xr-block {
  margin: 10px 0;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.6));
  padding: 4px 0;
}
.xr-block summary {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  flex-wrap: wrap;
  user-select: none;
}
.xr-block summary:hover { background: rgba(217, 185, 119, 0.06); }

.xr-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 0.86em;
  font-weight: 700;
  letter-spacing: 0.2px;
}
.xr-menh    { background: rgba(217, 185, 119, 0.18); color: var(--read-han, #d9b977); border: 1px solid var(--read-rule, #c9a14a); }
.xr-phuc    { background: rgba(255, 138, 138, 0.16); color: #ffb88a; border: 1px solid rgba(255, 138, 138, 0.45); }
.xr-dv      { background: rgba(126, 234, 218, 0.16); color: #7eeada; border: 1px solid rgba(126, 234, 218, 0.45); }
.xr-tdta    { background: rgba(255, 217, 102, 0.16); color: #ffd966; border: 1px solid rgba(255, 217, 102, 0.45); }

.xr-pos {
  color: var(--read-text, #e9dcc6);
  font-size: 0.92em;
}
.xr-pos strong { color: var(--read-han, #d9b977); font-size: 1.1em; }

.xr-tag {
  font-size: 0.78em;
  padding: 2px 8px;
  background: rgba(255, 138, 138, 0.10);
  color: #ffb88a;
  border-radius: 3px;
  font-style: italic;
}

.xr-body {
  padding: 4px 14px 12px;
}
.xr-stars {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin: 8px 0;
}
.xr-hoa {
  margin: 6px 0;
}
.xr-paradigm {
  margin: 8px 0 8px 20px;
  padding: 0;
  font-size: 0.93em;
}
.xr-paradigm li {
  margin: 6px 0;
  color: var(--read-text, #e9dcc6);
  line-height: 1.55;
}

.xr-paradigm-single {
  margin: 6px 0 0 18px;
  color: var(--read-text, #e9dcc6);
  font-size: 0.93em;
  line-height: 1.5;
}

.xr-sao-doi {
  list-style: none;
  margin: 8px 0;
  padding: 0;
}
.xr-sao-doi li {
  padding: 4px 10px;
  border-radius: 3px;
  margin: 3px 0;
  font-size: 0.92em;
}
.xr-sao-doi li.ok {
  background: rgba(126, 234, 218, 0.10);
  color: #7eeada;
  border-left: 3px solid #7eeada;
}
.xr-sao-doi li.warn {
  background: rgba(255, 184, 138, 0.10);
  color: #ffb88a;
  border-left: 3px solid #ffb88a;
}

.xr-canh-bao {
  margin: 8px 0 8px 20px;
  padding: 0;
}
.xr-canh-bao li {
  margin: 6px 0;
  color: #ff8a8a;
  font-size: 0.93em;
  line-height: 1.5;
}

.xr-note {
  margin: 10px 0 0;
  padding: 8px 10px;
  background: rgba(217, 185, 119, 0.06);
  border-left: 2px solid var(--read-rule, #c9a14a);
  border-radius: 3px;
  font-size: 0.86em;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
  line-height: 1.5;
}

.xr-dv-current {
  padding: 10px 12px;
  background: rgba(126, 234, 218, 0.12);
  border: 1px solid rgba(126, 234, 218, 0.42);
  border-radius: 6px;
  margin-bottom: 10px;
  color: var(--read-text, #e9dcc6);
  line-height: 1.5;
}
.xr-dv-current strong { color: #7eeada; }

tr.dv-current {
  background: rgba(126, 234, 218, 0.12);
}
tr.dv-current td { font-weight: 600; }
tr.dv-current strong { color: #7eeada; }
td .muted {
  margin-left: 4px;
  font-size: 0.88em;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
}

.xr-tdta-row {
  margin: 10px 0;
  padding: 10px 12px;
  background: rgba(255, 217, 102, 0.06);
  border-left: 3px solid rgba(255, 217, 102, 0.55);
  border-radius: 4px;
  color: var(--read-text, #e9dcc6);
  line-height: 1.55;
}
.xr-tdta-row strong { color: var(--read-han, #d9b977); }
.xr-level {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 0.86em;
  font-weight: 600;
  margin-left: 4px;
}
.xr-level.lvl-miếu  { background: rgba(126, 234, 218, 0.22); color: #7eeada; }
.xr-level.lvl-vượng { background: rgba(126, 234, 218, 0.18); color: #7eeada; }
.xr-level.lvl-đắc   { background: rgba(217, 185, 119, 0.20); color: var(--read-han, #d9b977); }
.xr-level.lvl-bình  { background: rgba(233, 220, 198, 0.12); color: var(--read-text-dim, rgba(233, 220, 198, 0.85)); }
.xr-level.lvl-lạc   { background: rgba(255, 184, 138, 0.16); color: #ffb88a; }
.xr-level.lvl-hãm   { background: rgba(255, 138, 138, 0.18); color: #ff8a8a; }

/* ─── Disclaimer card ─────────────────────────────────────── */
.disclaimer-card {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.10));
  border-color: var(--read-cite-accent, #d9b977);
  font-size: 0.88em;
}
.disclaimer {
  margin: 0 0 10px;
  color: var(--read-text, #e9dcc6);
  line-height: 1.5;
}
.thay-credit, .source {
  margin-top: 6px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.85em;
}
.thay-credit strong, .source strong { color: var(--read-han, #d9b977); }

@media (max-width: 680px) {
  .ngu-uan-focus-head {
    display: grid;
  }
  .ngu-uan-focus-head > span {
    white-space: normal;
  }
  .ngu-uan-focus-grid {
    grid-template-columns: 1fr;
  }
  .phu-the-hero-art img { max-height: none; }
  .phu-the-inline-art,
  .phu-the-rule-art {
    grid-template-columns: 1fr;
  }
  .phu-the-inline-art img,
  .phu-the-rule-art img {
    height: auto;
    min-height: 0;
    aspect-ratio: 4 / 3;
  }
}
</style>
