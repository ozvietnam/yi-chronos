<script setup>
/**
 * ChanDungPanel — Trang "Chân Dung khách hàng" (Anh chốt 2026-06-24).
 * Tổng hợp DETERMINISTIC "khách LÀ AI" từ 3 lá số (Bát Tự cốt cách + Tử Vi mệnh + Chiếu Đởm nội
 * tâm) + lịch sử đã hỏi + bệ phóng tới sản phẩm tốt nhất. Đọc đồng dạng — KHÔNG predict.
 */
import { kemTuHoaPhai, phaiTuHoa } from "../composables/useTuHoaPhai.js";
import { ref, computed, watch, onMounted } from "vue";
import { lazyPanel } from "../lib/lazyPanel.js";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { sessionToken } from "../stores/authStore.js";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";
import { layHinhTuongThanSo } from "../lib/thanSoHinhTuong.js";
import ActivePersonBar from "./ActivePersonBar.vue";
const BanHoiTuMotTrangCard = lazyPanel(() => import("./BanHoiTuMotTrangCard.vue"));

const emit = defineEmits(["open-product", "open-page"]);

const cd = ref(null);
const hoiTu1Trang = ref(null);
const history = ref([]);
const loading = ref(false);
const err = ref("");

const personKey = computed(() => activePerson.value?.person_key || activePerson.value?.id || "self");
const personName = computed(() => (activePerson.value ? personLabel(activePerson.value) : (cd.value?.name || "Quý khách")));
const hasBirth = computed(() => !!activePerson.value?.birth_datetime_local);

const HANH_COLOR = { "Mộc": "var(--hanh-moc)", "Hoả": "var(--hanh-hoa)", "Thổ": "var(--hanh-tho)", "Kim": "var(--hanh-kim)", "Thuỷ": "var(--hanh-thuy)" };
const ELEMENT_TOKEN_RE = /(?:^|[\s·(,–—-])(kim|mộc|thủy|thuỷ|hỏa|hoả|thổ)(?:$|[\s·),.–—-])/i;
const cotCachDualCard = computed(() => {
  const nc = cd.value?.cot_cach?.nhat_chu;
  if (typeof nc !== "string") return null;
  const m = ELEMENT_TOKEN_RE.exec(nc.normalize("NFC"));
  return m ? layHinhTuongHanh(m[1]) : null;
});
const thanSoDualCard = computed(() => {
  const val = cd.value?.than_so?.life_path?.value;
  if (typeof val !== "number" && typeof val !== "string") return null;
  if (typeof val === "string" && !val.trim()) return null;
  const card = layHinhTuongThanSo(val);
  return card ? { value: typeof val === "string" ? val.trim() : val, card } : null;
});
const METHOD_LABEL = {
  hermes_council: "Hội Đồng", hermes_quick: "Hỏi nhanh", mai_hoa: "Mai Hoa",
  bat_tu: "Bát Tự", tu_vi: "Tử Vi", luc_hao: "Lục Hào", ha_lac: "Hà Lạc",
  lien_hoa: "Liên Hoa", cross_paradigm_couple_sync: "So đôi", cross_paradigm_hon_nhan: "Hôn nhân",
};
function methodLabel(m) { return METHOD_LABEL[m] || m; }
function fmtDate(ts) { try { return new Date(ts * 1000).toLocaleDateString("vi-VN"); } catch { return ""; } }
const TS_KEYS = ["life_path", "expression", "soul_urge", "personality", "birthday", "maturity", "attitude", "personal_year"];
const TS_LABEL = {
  life_path: "Đường đời",
  expression: "Sứ mệnh",
  soul_urge: "Linh hồn",
  personality: "Nhân cách",
  birthday: "Ngày sinh",
  maturity: "Trưởng thành",
  attitude: "Thái độ",
  personal_year: "Năm cá nhân",
};
function stripMd(s) { return (s || "").replace(/\*\*/g, "").replace(/^#+\s*/gm, ""); }

const PALACE_VI = {
  menh: "Mệnh", huynh_de: "Huynh Đệ", phu_the: "Phu Thê", tu_tuc: "Tử Tức", tai_bach: "Tài Bạch",
  tat_ach: "Tật Ách", thien_di: "Thiên Di", no_boc: "Cộng sự", quan_loc: "Quan Lộc",
  dien_trach: "Điền Trạch", phuc_duc: "Phúc Đức", phu_mau: "Phụ Mẫu",
};
function fnLabel(fn) { return PALACE_VI[fn] || fn || ""; }
function loaiLabel(l) { return l === "hung" ? "cần lưu tâm" : (l === "cat" || l === "cát") ? "lợi thế" : l === "trung" ? "hai mặt" : (l || ""); }

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

let loadSeq = 0;
async function load() {
  const seq = ++loadSeq;
  const pk = personKey.value;
  if (!hasBirth.value) {
    loading.value = false;
    err.value = "";
    cd.value = null;
    hoiTu1Trang.value = null;
    history.value = [];
    return;
  }
  loading.value = true; err.value = ""; hoiTu1Trang.value = null; history.value = [];
  try {
    const hoi = new URLSearchParams(kemTuHoaPhai({ person_key: pk }));
    const r = await fetch(`/api/chan-dung?${hoi}`,
      { headers: authHeaders(), credentials: "include" });
    const d = await r.json().catch(() => null);
    if (seq !== loadSeq) return;
    if (!r.ok || !d || typeof d !== "object" || Array.isArray(d) || d.ok !== true) {
      const reason = typeof d?.reason === "string" ? d.reason : "";
      const detail = typeof d?.detail === "string" ? d.detail : "";
      err.value = reason || detail || (r.ok ? "Dữ liệu chân dung không hợp lệ." : `Lỗi ${r.status}`);
      cd.value = null;
      hoiTu1Trang.value = null;
    } else {
      cd.value = d;
      loadHoiTu1Trang(pk, seq);
      loadHistory(pk, seq);
    }
  } catch (e) {
    if (seq !== loadSeq) return;
    err.value = String(e.message || e);
    cd.value = null;
    hoiTu1Trang.value = null;
  }
  finally { if (seq === loadSeq) loading.value = false; }
}

async function loadHoiTu1Trang(pk, seq) {
  try {
    const r = await fetch("/api/cross-paradigm/hoi-tu-1-trang", {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify({ person_key: pk }),
    });
    if (seq !== loadSeq) return;
    if (!r.ok) { hoiTu1Trang.value = null; return; }
    const d = await r.json().catch(() => null);
    if (seq !== loadSeq) return;
    hoiTu1Trang.value = d && d.schools_included ? d : null;
  } catch {
    if (seq === loadSeq) hoiTu1Trang.value = null;
  }
}

async function loadHistory(pk, seq) {
  try {
    const r = await fetch("/api/auth/my/castings?limit=8", { headers: authHeaders(), credentials: "include" });
    if (seq !== loadSeq) return;
    if (!r.ok) { history.value = []; return; }
    const d = await r.json().catch(() => null);
    if (seq !== loadSeq) return;
    const list = Array.isArray(d?.castings) ? d.castings : [];
    history.value = list.filter(c => c && typeof c === "object" && !Array.isArray(c) && (!c.subject_person_key || c.subject_person_key === pk));
  } catch {
    if (seq === loadSeq) history.value = [];
  }
}

watch([activePerson, phaiTuHoa], load);
onMounted(load);
</script>

<template>
  <div class="chan-dung reading-surface">
    <header class="cd-head">
      <h2>Chân dung: {{ personName }}</h2>
      <p class="cd-sub">Nhìn lại tính cách và điểm mạnh của bạn qua ba góc nhìn cổ điển, <b>không phán trước tốt xấu</b>.
        Lá số cho biết nét bẩm sinh, còn cách sống và rèn giũa vẫn nằm ở chính mình.</p>
    </header>
    <ActivePersonBar />

    <p v-if="!hasBirth" class="cd-empty">Chọn người có <b>giờ sinh</b> ở tab Hồ sơ để xem chân dung.</p>
    <p v-else-if="loading" class="cd-loading">Đang dựng chân dung…</p>
    <p v-else-if="err" class="cd-err">Lưu ý: {{ err }}</p>

    <template v-else-if="cd && cd.ok">
      <p class="cd-intro">Tổng kết từ <b>3 trường phái chính</b> — bấm “Xem chi tiết” để vào trang chuyên gia luận sâu.</p>

      <!-- Cảnh báo thiếu GIỜ sinh: lá Mệnh đang giả định giờ Tý → có thể sai -->
      <p v-if="cd.gio_sinh_thieu" class="cd-warn-gio">Lưu ý giờ sinh: {{ cd.canh_bao_gio }}</p>

      <BanHoiTuMotTrangCard v-if="hoiTu1Trang" :data="hoiTu1Trang" />

      <div class="cd-hoitu-cta">
        <p class="cd-hoitu-text">
          Muốn đối chiếu cả <strong>12 môn</strong> trên 3 trục thời gian (bản mệnh · câu hỏi quyết định · không gian &amp; lịch)?
        </p>
        <button type="button" class="cd-detail cd-hoitu-btn" @click="emit('open-page', 'hoi-tu')">
          Mở Trang Hội Tụ 12 môn →
        </button>
      </div>

      <!-- ══ 3 TRƯỜNG PHÁI CHÍNH (kết quả cuối) ══ -->
      <!-- 1. Bát Tự -->
      <section class="cd-card cd-cot cd-main">
        <h3>Cốt cách <small>Bát Tự</small></h3>
        <div class="cd-nhatchu">
          <span class="cd-nc-label">{{ cd.cot_cach.nhat_chu }}</span>
          <span v-if="cd.cot_cach.hinh_anh" class="cd-nc-img">{{ cd.cot_cach.hinh_anh }}</span>
        </div>
        <p v-if="cd.cot_cach.tinh_cach" class="cd-tinhcach">{{ cd.cot_cach.tinh_cach }}</p>
        <div v-if="cotCachDualCard" class="cd-dual-card" data-test="chan-dung-battu-dual">
          <p class="cd-dual-kicker">Nhật chủ · Hành {{ cotCachDualCard.ten }} ({{ cotCachDualCard.tang }})</p>
          <div class="cd-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ cotCachDualCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ cotCachDualCard.doi_song_2027 }}</p>
          </div>
          <p class="cd-dual-lai"><strong>Cách giữ nhịp:</strong> {{ cotCachDualCard.cam_lai }}</p>
        </div>
        <div v-if="cd.cot_cach.ngu_hanh" class="cd-nguhanh">
          <span v-for="(n, h) in cd.cot_cach.ngu_hanh" :key="h" class="cd-hanh"
            :style="{ '--c': HANH_COLOR[h] || 'var(--read-text-dim)' }">{{ h }} <b>{{ n }}</b></span>
        </div>
        <p v-if="cd.cot_cach.thieu_hanh && cd.cot_cach.thieu_hanh.length" class="cd-note">
          Thiếu: <b>{{ cd.cot_cach.thieu_hanh.join(", ") }}</b>
          <span v-if="cd.cot_cach.thua_hanh && cd.cot_cach.thua_hanh.length"> · Thừa: <b>{{ cd.cot_cach.thua_hanh.join(", ") }}</b></span>
        </p>
        <p v-if="cd.cot_cach.favorable && cd.cot_cach.favorable.colors" class="cd-fav">
          Dụng hỷ: màu {{ cd.cot_cach.favorable.colors }} · hướng {{ cd.cot_cach.favorable.direction }} · số {{ (cd.cot_cach.favorable.numbers || []).join(", ") }}
        </p>
        <button class="cd-detail" @click="emit('open-page', 'bat-tu')">Xem chi tiết ở trang Bát Tự →</button>
      </section>

      <!-- 2. Tử Vi (chỉ render khi engine trả lá Mệnh — tránh card rỗng treo) -->
      <section v-if="cd.menh && cd.menh.menh_cung" class="cd-card cd-menh cd-main">
        <h3>Mệnh <small>Tử Vi Đẩu Số</small></h3>
        <div class="cd-menh-top">
          <span class="cd-pill">Mệnh tại <b>{{ cd.menh.menh_cung }}</b></span>
          <span class="cd-pill">{{ cd.menh.cuc }}</span>
          <span class="cd-pill">Mệnh chủ <b>{{ cd.menh.menh_chu }}</b></span>
          <span class="cd-pill">Thân chủ <b>{{ cd.menh.than_chu }}</b></span>
        </div>
        <p v-if="cd.menh.vo_chinh_dieu && cd.menh.vo_chinh_dieu_note" class="cd-vcd-note">{{ cd.menh.vo_chinh_dieu_note }}</p>
        <div v-for="s in cd.menh.chinh_tinh_tai_menh" :key="s.sao" class="cd-sao">
          <b>{{ s.sao }}</b><span v-if="s.muon_doi_cung" class="cd-sao-muon"> (mượn đối cung)</span><span v-if="s.nghia"> — {{ s.nghia }}</span>
        </div>
        <div v-if="cd.menh.tu_hoa" class="cd-tuhoa">
          <span v-for="(star, hoa) in cd.menh.tu_hoa" :key="hoa" class="cd-hoa">Hóa {{ hoa }}: <b>{{ star }}</b></span>
        </div>
        <p v-if="cd.menh.dai_van_hien_tai" class="cd-daivan">
          Hiện ở <b>Đại Vận {{ cd.menh.dai_van_hien_tai.start_age }}–{{ cd.menh.dai_van_hien_tai.end_age }} tuổi</b>
          — vận cung {{ fnLabel(cd.menh.dai_van_hien_tai.fn) }}
        </p>
        <div v-if="cd.menh.cach_cuc && cd.menh.cach_cuc.length" class="cd-caccuc">
          <p class="cd-cc-label">Cách cục nổi bật:</p>
          <details v-for="c in cd.menh.cach_cuc" :key="c.ten" class="cd-cc">
            <summary><b>{{ c.ten }}</b> <span class="cd-cc-loai" :class="c.loai">{{ loaiLabel(c.loai) }}</span></summary>
            <p v-if="c.do_hiem" class="cd-cc-dk">Độ hiếm: {{ c.do_hiem }}</p>
            <p v-if="c.y_nghia" class="cd-cc-nghia">{{ c.y_nghia }}
              <span class="cd-cc-note">— lời sách cổ (Toàn Thư, quyển 1), đọc đồng dạng, không phải lời phán định</span></p>
          </details>
        </div>
        <button class="cd-detail" @click="emit('open-page', 'tu-vi')">Xem chi tiết ở trang Tử Vi →</button>
      </section>

      <!-- 3. Thần số -->
      <section v-if="cd.than_so && cd.than_so.life_path && cd.than_so.life_path.value" class="cd-card cd-thanso cd-main">
        <h3>Thần số học <small>lăng kính tâm lý phương Tây</small></h3>
        <div class="cd-ts-grid">
          <div v-for="key in TS_KEYS" :key="key" v-show="cd.than_so[key] && cd.than_so[key].value" class="cd-ts-item">
            <span class="cd-ts-label">{{ TS_LABEL[key] }}</span>
            <span class="cd-ts-val">{{ cd.than_so[key] && cd.than_so[key].value }}</span>
            <span class="cd-ts-arch">{{ cd.than_so[key] && cd.than_so[key].archetype }}</span>
          </div>
        </div>
        <p v-if="cd.than_so.life_path && cd.than_so.life_path.dong_dang" class="cd-ts-dd">{{ cd.than_so.life_path.dong_dang }}</p>
        <div v-if="thanSoDualCard" class="cd-dual-card" data-test="chan-dung-thanso-dual">
          <p class="cd-dual-kicker">Đường đời {{ thanSoDualCard.value }} · {{ thanSoDualCard.card.nhan }}</p>
          <div class="cd-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ thanSoDualCard.card.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ thanSoDualCard.card.doi_song_2027 }}</p>
          </div>
          <p class="cd-dual-lai"><strong>Cách giữ nhịp:</strong> {{ thanSoDualCard.card.cam_lai }}</p>
        </div>
        <button class="cd-detail" @click="emit('open-page', 'pytago')">Xem chi tiết ở trang Thần Số →</button>
      </section>

      <!-- ══ LĂNG KÍNH PHỤ (thu gọn — bấm để mở) ══ -->
      <section class="cd-extra">
        <p class="cd-extra-h">Thêm lăng kính <small>(bấm mở từng mục)</small></p>

        <details class="cd-ex" v-if="cd.huong_dan && ((cd.huong_dan.su_nghiep && cd.huong_dan.su_nghiep.length) || (cd.huong_dan.loi_khuyen && cd.huong_dan.loi_khuyen.length))">
          <summary>Đường đời — gợi mở từ Bát Tự</summary>
          <p v-if="cd.huong_dan.su_nghiep && cd.huong_dan.su_nghiep.length" class="cd-hd-row">
            <b>Hướng nghề hợp</b><span v-if="cd.huong_dan.dung_hanh"> (dụng hành {{ cd.huong_dan.dung_hanh }})</span>:
            {{ cd.huong_dan.su_nghiep.join(" · ") }}
          </p>
          <div v-if="cd.huong_dan.suc_khoe && cd.huong_dan.suc_khoe.length" class="cd-hd-row">
            <b>Sức khỏe lưu tâm:</b>
            <p v-for="s in cd.huong_dan.suc_khoe" :key="s.hanh" class="cd-hd-sk"><b>{{ s.hanh }}</b> — {{ s.note }}</p>
          </div>
          <div v-if="cd.huong_dan.loi_khuyen && cd.huong_dan.loi_khuyen.length" class="cd-hd-row">
            <b>Lời khuyên:</b>
            <ul class="cd-hd-lk"><li v-for="(l, i) in cd.huong_dan.loi_khuyen" :key="i">{{ l }}</li></ul>
          </div>
        </details>

        <details class="cd-ex" v-if="cd.ha_lac && cd.ha_lac.overview">
          <summary>Cung đường đời — Hà Lạc Lý Số</summary>
          <p class="cd-hl-over">{{ stripMd(cd.ha_lac.overview) }}</p>
          <p v-if="cd.ha_lac.tien_thien || cd.ha_lac.hau_thien" class="cd-hl-quai">
            Tiên Thiên: <b>{{ cd.ha_lac.tien_thien }}</b> · Hậu Thiên: <b>{{ cd.ha_lac.hau_thien }}</b></p>
          <p v-if="cd.ha_lac.giai_doan_hien_tai" class="cd-hl-stage">{{ stripMd(cd.ha_lac.giai_doan_hien_tai) }}</p>
          <p v-if="cd.ha_lac.closing" class="cd-hl-close">{{ stripMd(cd.ha_lac.closing) }}</p>
        </details>

        <details class="cd-ex" v-if="cd.noi_tam && cd.noi_tam.phi_tinh_tai_menh && cd.noi_tam.phi_tinh_tai_menh.length">
          <summary>Nội tâm — Chiếu Đởm Kinh (Bắc phái)</summary>
          <p class="cd-noitam-body">
            Phi tinh tọa mệnh nội tâm (cung <b>{{ cd.noi_tam.menh_cung }}</b><span v-if="cd.noi_tam.cung_polarity"> — {{ cd.noi_tam.cung_polarity }} cung</span>):
            <span v-for="(p, i) in cd.noi_tam.phi_tinh_tai_menh" :key="p.sao">
              <b>{{ p.sao }}</b><span v-if="p.ngu_hanh" class="cd-nt-nh"> ({{ p.ngu_hanh }})</span>{{ i < cd.noi_tam.phi_tinh_tai_menh.length - 1 ? ", " : "" }}</span>
          </p>
          <p v-if="cd.noi_tam.polarity_note" class="cd-nt-pol">{{ cd.noi_tam.polarity_note }}</p>
        </details>

        <details class="cd-ex" v-if="cd.duyen && cd.duyen.nua_kia && cd.duyen.nua_kia.chinh_tinh && cd.duyen.nua_kia.chinh_tinh.length">
          <summary>Đường tình duyên — Tử Vi cung Phu Thê</summary>
          <p class="cd-dy-row"><b>Nửa kia</b> (chính tinh {{ cd.duyen.nua_kia.chinh_tinh.join(", ") }}):</p>
          <ul class="cd-dy-list"><li v-for="(m, i) in (cd.duyen.nua_kia.mo_ta || [])" :key="i">{{ m }}</li></ul>
          <p v-if="cd.duyen.nua_kia.con_giap_hop" class="cd-dy-row">Con giáp hợp: tam hợp <b>{{ (cd.duyen.nua_kia.con_giap_hop.tam_hop || []).join(", ") }}</b> · lục hợp <b>{{ cd.duyen.nua_kia.con_giap_hop.luc_hop }}</b></p>
          <p v-if="cd.duyen.xu_huong" class="cd-dy-row">Xu hướng duyên: <b>{{ cd.duyen.xu_huong }}</b></p>
          <p v-if="cd.duyen.nua_kia.loi_khuyen" class="cd-dy-note">{{ cd.duyen.nua_kia.loi_khuyen }}</p>
          <button class="cd-detail" @click="emit('open-page', 'gieo-duyen')">Xem sâu ở trang Gieo Duyên →</button>
        </details>
      </section>

      <!-- Hành trình -->
      <section v-if="history.length" class="cd-card cd-history">
        <h3>Hành trình đã hỏi <small>({{ history.length }})</small></h3>
        <div v-for="h in history" :key="h.id" class="cd-hrow">
          <span class="cd-hmethod">{{ methodLabel(h.method) }}</span>
          <span class="cd-hq">{{ (h.question || "").slice(0, 70) || "—" }}</span>
          <span class="cd-hdate">{{ fmtDate(h.created_at) }}</span>
        </div>
      </section>

      <!-- Sản phẩm tốt nhất -->
      <section class="cd-products">
        <h3>Muốn hiểu sâu hơn?</h3>
        <div class="cd-prod-grid">
          <button v-for="p in cd.products" :key="p.key" class="cd-prod" @click="emit('open-product', p.key)">
            <span class="cd-prod-icon">{{ p.icon }}</span>
            <span class="cd-prod-ten">{{ p.ten }}</span>
            <span class="cd-prod-mota">{{ p.mo_ta }}</span>
            <span class="cd-prod-cta">{{ p.cta }} · {{ p.xu }} xu →</span>
          </button>
        </div>
      </section>

      <p class="cd-paradigm">{{ cd.paradigm_note }}</p>
    </template>
  </div>
</template>

<style scoped>
.chan-dung { max-width: 920px; margin: 0 auto; color: var(--read-text); }
.cd-head h2 { margin-bottom: .2rem; color: var(--read-heading); }
.cd-sub { color: var(--read-text-dim); font-size: .9rem; line-height: 1.6; }
.cd-empty, .cd-loading, .cd-err { padding: .7rem; border-radius: 8px; }
.cd-err { color: var(--read-vermilion-text); background: var(--read-vermilion-soft); border: 1px solid var(--read-border); }
.cd-empty, .cd-loading { color: var(--read-text-dim); }
.cd-card { border: 1px solid var(--read-border); border-radius: 10px; padding: .9rem 1.1rem;
  margin: .9rem 0; background: var(--read-surface); }
.cd-card h3 { margin: 0 0 .6rem; font-family: var(--font-display); font-size: 1.2rem; color: var(--read-heading); }
.cd-card h3 small { color: var(--read-text-dim); font-family: var(--font-sans); font-weight: 400; font-size: .84rem; margin-left: .35rem; }
.cd-cot { border-left: 2px solid var(--read-note-accent); }
.cd-menh { border-left: 2px solid var(--read-rule); }
.cd-noitam { border-left: 2px solid var(--read-jade); }
.cd-nhatchu { display: flex; align-items: baseline; gap: .6rem; }
.cd-nc-label { font-size: 1.4rem; font-weight: 800; color: var(--read-heading); }
.cd-nc-img { color: var(--read-text-dim); }
.cd-tinhcach { line-height: 1.7; margin: .5rem 0; color: var(--read-text-soft); }
.cd-dual-card { margin: .65rem 0; padding: .65rem .8rem; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-bg-soft); }
.cd-dual-card .cd-dual-kicker { margin: 0 0 .35rem; font-size: .78rem; font-weight: 700; color: var(--read-heading); }
.cd-dual-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); gap: .45rem .85rem; }
.cd-dual-card p { margin: 0; font-size: .86rem; line-height: 1.5; color: var(--read-text); }
.cd-dual-card .cd-dual-lai { margin-top: .4rem; padding-top: .4rem; border-top: 1px dashed var(--read-rule); font-size: .82rem; color: var(--read-text-soft); }
.cd-nguhanh { display: flex; gap: .4rem; flex-wrap: wrap; margin: .5rem 0; }
.cd-hanh { padding: .2rem .6rem; border-radius: 6px; font-size: .85rem;
  border: 1px solid var(--c); color: var(--c); background: var(--read-bg-soft); }
.cd-note, .cd-fav { font-size: .88rem; color: var(--read-text-dim); margin: .3rem 0; }
.cd-menh-top { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: .6rem; }
.cd-pill { padding: .25rem .65rem; border-radius: 6px; font-size: .85rem;
  background: var(--read-cite-bg); border: 1px solid var(--read-border); color: var(--read-text); }
.cd-sao { line-height: 1.7; margin: .35rem 0; padding-left: .6rem; border-left: 2px solid var(--read-border); }
.cd-sao-muon { font-size: .82rem; color: var(--read-text-dim); font-style: italic; }
.cd-vcd-note { font-size: .9rem; line-height: 1.65; margin: .2rem 0 .6rem; padding: .55rem .75rem;
  border-radius: 6px; background: var(--read-bg-soft); color: var(--read-text); }
.cd-tuhoa { display: flex; gap: .5rem; flex-wrap: wrap; margin-top: .6rem; }
.cd-hoa { font-size: .84rem; color: var(--read-text-dim); }
.cd-daivan { margin-top: .6rem; font-size: .9rem; padding: .45rem .7rem; border-radius: 6px;
  background: var(--read-cite-bg); font-variant-numeric: tabular-nums; }
.cd-caccuc { margin-top: .7rem; }
.cd-cc-label { font-size: .85rem; color: var(--read-text-dim); margin: 0 0 .3rem; }
.cd-cc { border: 1px solid var(--read-border); border-radius: 8px; margin-bottom: .4rem; padding: .15rem .6rem; background: var(--read-bg-soft); }
.cd-cc summary { cursor: pointer; padding: .4rem 0; font-size: .92rem; color: var(--read-heading); }
.cd-cc-loai { font-size: .72rem; padding: 1px 7px; border-radius: 10px; margin-left: .3rem; }
.cd-cc-loai.hung { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.cd-cc-loai.cat, .cd-cc-loai.cát { background: var(--read-note-bg); color: var(--read-green); }
.cd-cc-dk { font-size: .82rem; color: var(--read-text-dim); margin: .2rem 0; }
.cd-cc-nghia { font-size: .88rem; line-height: 1.6; margin: .2rem 0 .5rem; color: var(--read-text-soft); }
.cd-cc-note { font-size: .75rem; color: var(--read-text-faint); font-style: italic; }
.cd-huongdan { border-left: 3px solid var(--hanh-tho); }
.cd-hd-row { margin: .5rem 0; line-height: 1.6; font-size: .92rem; }
.cd-hd-sk { margin: .25rem 0; font-size: .88rem; color: var(--read-text-dim); }
.cd-hd-lk { margin: .3rem 0 0; padding-left: 1.2rem; }
.cd-hd-lk li { line-height: 1.6; font-size: .9rem; margin: .15rem 0; }
.cd-noitam-body { line-height: 1.7; }
.cd-nt-nh { color: var(--read-text-dim); font-size: .85rem; }
.cd-nt-pol { margin: .4rem 0; font-size: .88rem; line-height: 1.6; color: var(--read-text);
  padding: .4rem .6rem; border-radius: 6px; background: var(--read-note-bg); }
.cd-nt-foot { margin: .4rem 0 0; font-size: .8rem; color: var(--read-text-faint); font-style: italic; }
.cd-hrow { display: flex; gap: .7rem; align-items: baseline; padding: .35rem 0;
  border-bottom: 1px solid var(--read-border); font-size: .9rem; }
.cd-hmethod { white-space: nowrap; font-weight: 600; color: var(--read-han); }
.cd-hq { flex: 1; color: var(--read-text-dim); }
.cd-hdate { white-space: nowrap; color: var(--read-text-faint); font-size: .82rem; }
.cd-halac { border-left: 3px solid var(--hanh-tho); }
.cd-hl-over { line-height: 1.7; }
.cd-hl-quai { font-size: .9rem; margin: .4rem 0; }
.cd-hl-stage { font-size: .9rem; color: var(--read-text); margin: .4rem 0; padding: .45rem .6rem;
  background: var(--read-cite-bg); border-radius: 6px; line-height: 1.6; }
.cd-hl-close { font-size: .85rem; font-style: italic; color: var(--read-text-dim); margin-top: .4rem; }
.cd-thanso { border-left: 2px solid var(--read-han); }
.cd-ts-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(135px, 1fr)); gap: .5rem; }
.cd-ts-item { display: flex; flex-direction: column; gap: .1rem; padding: .4rem .6rem;
  border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-bg-soft); }
.cd-ts-label { font-size: .76rem; color: var(--read-text-dim); }
.cd-ts-val { font-size: 1.3rem; font-weight: 800; color: var(--read-han); }
.cd-ts-arch { font-size: .82rem; line-height: 1.4; color: var(--read-text-soft); }
.cd-ts-dd { margin-top: .5rem; font-size: .88rem; line-height: 1.6; color: var(--read-text-dim); }
.cd-duyen { border-left: 2px solid var(--read-vermilion); }
.cd-dy-row { margin: .35rem 0; line-height: 1.6; }
.cd-dy-list { margin: .3rem 0; padding-left: 1.1rem; line-height: 1.65; font-size: .92rem; }
.cd-dy-note { font-size: .88rem; font-style: italic; color: var(--read-text-dim); margin-top: .4rem; }
/* Trang Chân Dung = tóm kết quả cuối; 3 trường phái chính nổi + lăng kính phụ thu gọn */
.cd-intro { font-size: .92rem; color: var(--read-text-dim); margin: .2rem 0 1rem; line-height: 1.6; }
.cd-warn-gio { font-size: .88rem; line-height: 1.6; color: var(--read-han); background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong); border-radius: 8px; padding: .55rem .8rem; margin: 0 0 1rem; }
.cd-main { box-shadow: var(--read-shadow-card); }
.cd-detail { margin-top: .85rem; display: inline-block; cursor: pointer; font-size: .875rem; font-weight: 600;
  padding: .45rem .9rem; border-radius: 6px; border: 1px solid var(--read-border);
  background: transparent; color: var(--read-heading); transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart); }
.cd-detail:hover { border-color: var(--read-rule); background: var(--read-cite-bg); }
.cd-hoitu-cta { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .6rem 1rem;
  margin: .9rem 0; padding: .75rem 1rem; border-radius: 10px;
  border: 1px solid var(--read-border-strong); background: var(--read-cite-bg); }
.cd-hoitu-text { margin: 0; font-size: .88rem; color: var(--read-text-soft); flex: 1 1 260px; }
.cd-hoitu-btn { margin-top: 0; background: var(--read-btn-bg); color: var(--read-btn-fg); border-color: var(--read-border-strong); }
.cd-hoitu-btn:hover { background: var(--read-btn-bg); filter: brightness(1.05); }
.cd-hoitu-btn:focus-visible { outline: 2px solid var(--read-han); outline-offset: 2px; }
.cd-extra { margin: 1.5rem 0 .6rem; padding-top: .9rem; border-top: 1px dashed var(--read-border); }
.cd-extra-h { font-size: .95rem; font-weight: 700; margin: 0 0 .6rem; color: var(--read-heading); }
.cd-extra-h small { font-weight: 400; color: var(--read-text-faint); font-size: .8rem; }
.cd-ex { border: 1px solid var(--read-border); border-radius: 8px; margin-bottom: .45rem;
  padding: .1rem .85rem; background: var(--read-surface); }
.cd-ex > summary { cursor: pointer; padding: .55rem 0; font-size: .94rem; font-weight: 600; color: var(--read-heading); }
.cd-ex[open] > summary { margin-bottom: .35rem; border-bottom: 1px solid var(--read-border); }
.cd-products { margin: 1.2rem 0; }
.cd-products h3 { margin: 0 0 .7rem; color: var(--read-heading); }
.cd-prod-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: .7rem; }
.cd-prod { text-align: left; display: flex; flex-direction: column; gap: .35rem; cursor: pointer;
  border: 1px solid var(--read-border); border-radius: 8px; padding: .9rem; background: var(--read-surface);
  color: var(--read-text); transition: border-color .15s var(--ease-out-quart), background-color .15s var(--ease-out-quart); }
.cd-prod:hover { background: var(--read-cite-bg); border-color: var(--read-rule); }
.cd-prod-icon { font-size: 1.4rem; }
.cd-prod-ten { font-family: var(--font-display); font-weight: 700; color: var(--read-heading); }
.cd-prod-mota { font-size: .875rem; color: var(--read-text-dim); line-height: 1.5; }
.cd-prod-cta { margin-top: .3rem; font-size: .875rem; font-weight: 600; color: var(--read-link); }
.cd-paradigm { font-size: .82rem; color: var(--read-text-dim); font-style: italic;
  border-top: 1px dashed var(--read-border); padding-top: .7rem; margin-top: 1rem; line-height: 1.6; }
</style>
