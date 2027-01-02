<script setup>
/**
 * TuViLaSoPanel — full Tử Vi lá số rendering.
 *
 * Tệp này lo ô nhập, gọi máy chủ an sao và các cửa sổ bật lên. Từng khối nằm ở ./laso/:
 *   DiaBan (địa bàn) · VanTheoNam · GhiChuLaSo · NenMenh · PheMenhNgan (5 phần) · DocSauMuoiPhan (99 xu) · NetGiongLichSu · Luan12Cung.
 */

import { computed, ref } from "vue";
import { lazyPanel } from "../lib/lazyPanel.js";
import { namAmLichHienTai } from "../lib/namAmLich.js";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import { saveCasting, activePerson } from "../stores/userDataStore.js";
import { isAuthenticated } from "../stores/authStore.js";
import PhuThaiViModal from "./PhuThaiViModal.vue";
import ActivePersonBar from "./ActivePersonBar.vue";
import ChuDePanel from "./ChuDePanel.vue";
import TuHoaPhaiChon from "./TuHoaPhaiChon.vue";
import DiaBan from "./laso/DiaBan.vue";
import DocSauMuoiPhan from "./laso/DocSauMuoiPhan.vue";
import GhiChuLaSo from "./laso/GhiChuLaSo.vue";
import HoaLinhGhiChu from "./laso/HoaLinhGhiChu.vue";
import Luan12Cung from "./laso/Luan12Cung.vue";
import NenMenh from "./laso/NenMenh.vue";
import NetGiongLichSu from "./laso/NetGiongLichSu.vue";
import PheMenhNgan from "./laso/PheMenhNgan.vue";
import VanTheoNam from "./laso/VanTheoNam.vue";
import { kemTuHoaPhai, nhanLuaChon, phaiTuHoa } from "../composables/useTuHoaPhai.js";
import { useLifeStageGenderLens } from "../composables/useLifeStageGenderLens.js";
import { useReadingPrefs } from "../composables/useReadingPrefs.js";
import { thangAmHienThi as ghiThangAm } from "../utils/thangAm.js";
import { muiCua } from "../lib/dongHo.js";
// 6 panel con chỉ hiện sau khi bấm (v-if mặc định false) → tải riêng khi mở,
// để tab Lá số nhẹ hơn. PhuThaiViModal + ChuDePanel luôn dựng nên giữ import tĩnh.
const CachCucPanel = lazyPanel(() => import("./CachCucPanel.vue"));
const DaiVanPanel = lazyPanel(() => import("./DaiVanPanel.vue"));
const LuuNienPanel = lazyPanel(() => import("./LuuNienPanel.vue"));
const VanHanPanel = lazyPanel(() => import("./VanHanPanel.vue"));
const TuViVsCDKCompare = lazyPanel(() => import("./TuViVsCDKCompare.vue"));
const TuVi3LayerPanel = lazyPanel(() => import("./TuVi3LayerPanel.vue"));
const SongLaGioTyCard = lazyPanel(() => import("./SongLaGioTyCard.vue"));
// Nút "📖 xem sao" → CHUYỂN sang tab Thư viện + mở đúng sao (App xử lý). Hợp nhất
// 1 nơi tra sao duy nhất (bỏ drawer nhúng cũ — kiến-thức-trên-chart, Anh chốt tách sạch).
const emit = defineEmits(["open-library-star"]);
function moThuVienSao(saoVi) {
  emit("open-library-star", saoVi);
}

const inputBirth = ref("");
const inputGender = ref("nam");
const inputTimezone = computed(() => muiCua(inputBirth.value));   // theo hồ sơ (ADR-0040)
const inputTargetYear = ref(namAmLichHienTai());
const data = ref(null);
const thangAmHienThi = computed(() => ghiThangAm(data.value));
const interpretation = ref(null);
const luuTru = ref(null);
const hoaLinhCacLoi = ref([]);   // Hỏa Tinh, Linh Tinh đứng ở đâu theo từng sách (lá an theo Trung Châu)
const thanCu = ref(null);   // Thân cư (đóng cung nào → trọng tâm/hậu vận, grounded có nguồn)
const cucLuan = ref(null);  // Cục = ngũ hành nền của Mệnh (grounded)
const songLaDaTy = ref(null); // Song Lá Giờ Dạ Tý (23:00–00:00)
// Redesign 2026-07-03 (Anh chốt "gọn ngoài, sâu trong"):
const chartMode = ref("co_ban");   // "co_ban" (gọn: chính tinh+Tứ Hóa) | "nang_cao" (đủ 9 lớp)
const showDeepRead = ref(false);   // khối luận sâu — mặc định ẩn, bấm "Đọc sâu" mới hiện
const loading = ref(false);
const errorMsg = ref("");
const copyStatus = ref("");
const showPhuThaiVi = ref(false);  // Phú Thái Vi modal
const { autoLargeFont } = useLifeStageGenderLens(activePerson);
const { scale: readingScale } = useReadingPrefs();
const effectiveLargeFont = computed(() => autoLargeFont.value && readingScale.value < 1.15);
const showCachCuc = ref(false);    // Cách cục đọc sâu modal
const showDaiVan = ref(false);     // 12 Đại Vận modal
const showCompare = ref(false);    // So sánh TVĐS vs CDK modal
const showLuuNien = ref(false);    // Lưu Niên 2026-2030 modal
const showVanHan = ref(false);     // Vận hạn grounded tháng/tuần modal
const show3Layer = ref(false);     // ⭐ Luận giải 3-Layer × 4 hệ phái (9671 atoms)

// Nhập ngày sinh 1 lần ở profile → tự điền + an sao luôn; đổi profile → an lại người mới.
useActivePersonBirth(inputBirth, {
  onReady: castChart,
  onClear: () => {
    reset();
    errorMsg.value = "Chưa có ngày giờ sinh — thêm/chọn hồ sơ ở tab Hồ sơ.";
  },
  genderRef: inputGender,
});

// tuyChon.luu === false: vẽ lại vì đổi phái Tứ Hóa, không ghi thêm một lượt xem.
let luot = 0;   // đổi người liên tiếp: chỉ nhận lời đáp của lần gọi sau cùng
let phaiHopLe = phaiTuHoa.value;
async function castChart(tuyChon) {
  const laDoiPhai = tuyChon?.luu === false;
  if (!inputBirth.value) {
    reset();
    errorMsg.value = "Chưa có ngày giờ sinh — thêm/chọn hồ sơ ở tab Hồ sơ.";
    return;
  }
  const so = ++luot;
  const phaiGui = phaiTuHoa.value;
  loading.value = true;
  errorMsg.value = "";
  copyStatus.value = "";
  try {
    const payload = kemTuHoaPhai({
      birth_datetime_local: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      include_interpretation: true,
      target_year: inputTargetYear.value || null,
    });
    const raw = await fetch("/api/tu-vi/cast", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (so !== luot) return;
    let rawResp = null;
    try { rawResp = await raw.json(); } catch { rawResp = null; }
    const resp = rawResp && typeof rawResp === "object" && !Array.isArray(rawResp) ? rawResp : null;
    if (so !== luot) return;
    if (!raw.ok) {
      throw new Error((typeof resp?.detail === "string" && resp.detail) || `HTTP ${raw.status}`);
    }
    if (!resp?.la_so || typeof resp.la_so !== "object" || Array.isArray(resp.la_so)) {
      throw new Error(
        (typeof resp?.detail === "string" && resp.detail)
        || (typeof resp?.reason === "string" && resp.reason)
        || (typeof resp?.message === "string" && resp.message)
        || "Máy chủ chưa trả lá số hợp lệ.",
      );
    }
    phaiHopLe = phaiGui;
    data.value = resp.la_so;
    nhanLuaChon(resp.tu_hoa_lua_chon);
    hoaLinhCacLoi.value = Array.isArray(resp.hoa_linh_cac_loi) ? resp.hoa_linh_cac_loi : [];
    interpretation.value = resp.interpretation || null;
    luuTru.value = resp.luu_tru_year || null;
    thanCu.value = resp.than_cu || null;
    cucLuan.value = resp.cuc_luan || null;
    songLaDaTy.value = resp.song_la_da_ty || null;

    // Auto-save to user_castings (silent — only if logged in)
    if (isAuthenticated.value && resp.la_so && !laDoiPhai) {
      const verdict = resp.la_so.menh_branch
        ? `Mệnh ${resp.la_so.menh_branch} · ${resp.la_so.cuc_name || ""} · ${resp.la_so.menh_chu || ""}`
        : "";
      saveCasting({
        method: "tu_vi",
        subject_person_key: activePerson.value?.person_key || null,
        question: null,
        input_json: payload,
        result_json: resp,
        verdict: verdict.trim() || null,
      });
    }
  } catch (err) {
    if (so === luot) {
      const msg = err?.message || String(err);
      if (laDoiPhai && data.value) {
        phaiTuHoa.value = phaiHopLe;
        errorMsg.value = `Không đổi được phái Tứ Hóa (giữ nguyên phái cũ): ${msg}`;
      } else {
        reset();
        errorMsg.value = msg;
      }
    }
  } finally {
    if (so === luot) loading.value = false;
  }
}

function reset() {
  luot += 1;
  loading.value = false;
  data.value = null;
  hoaLinhCacLoi.value = [];
  interpretation.value = null;
  luuTru.value = null;
  thanCu.value = null;
  cucLuan.value = null;
  songLaDaTy.value = null;
  errorMsg.value = "";
  copyStatus.value = "";
}

function buildTuViShareText(ls, tc) {
  if (!ls) return "";
  const parts = [
    ls.cuc_name ? `Cục: ${ls.cuc_name}` : "",
    ls.menh_branch ? `Mệnh: ${ls.menh_branch}` : "",
    ls.than_branch ? `Thân: ${ls.than_branch}${tc?.than_cung ? ` (cư ${tc.than_cung})` : ""}` : "",
    ls.menh_chu ? `Mệnh chủ: ${ls.menh_chu}` : "",
    ls.than_chu ? `Thân chủ: ${ls.than_chu}` : "",
  ].filter(Boolean);
  if (!parts.length) return "";
  return [
    "Tóm tắt khung lá số Tử Vi (không kèm ngày/giờ sinh hay giới tính)",
    parts.join(" · "),
    "Tra cứu tại kinhdich.online — đối chiếu cổ thư Tử Vi Đẩu Số, không đoán vận.",
  ].join("\n");
}

const hasTuViCopyText = computed(() => Boolean(buildTuViShareText(data.value, thanCu.value)));

async function copyTuViSummary() {
  const text = buildTuViShareText(data.value, thanCu.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép khung lá số (không kèm ngày giờ sinh).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

function formatSolarDateTime(iso) {
  if (!iso) return "";
  const [d, t] = iso.split("T");
  if (!d) return iso;
  const [y, m, day] = d.split("-");
  const time = (t || "").slice(0, 5);
  return time ? `${day}/${m}/${y} ${time}` : `${day}/${m}/${y}`;
}
</script>

<template>
  <section class="panel tvls-panel">
    <div class="panel-title">
      <span>Lá số Tử Vi</span>
    </div>

    <ActivePersonBar />

    <div class="tvls-form">
      <!-- Ngày-giờ sinh + giới tính: nhập 1 lần ở tab Hồ sơ (ActivePersonBar trên). -->
      <label>
        <span>Năm muốn xem</span>
        <input v-model.number="inputTargetYear" type="number" min="1900" max="2100" />
      </label>
      <div class="tvls-actions">
        <button class="apply-btn" @click="castChart" :disabled="loading">
          {{ loading ? "Đang xếp sao…" : "Xem lá số" }}
        </button>
        <button v-if="data" class="secondary-btn" @click="reset" type="button">Xoá</button>
        <!-- "📜 Phú Thái Vi" (sách học thuyết chung) DỜI khỏi header lá số — mở qua nút
             nối trong bung-cung / Thư viện (Anh chốt: lá số chỉ giữ kết quả). -->
        <button class="cach-cuc-btn" type="button" @click="showCachCuc = true"
                title="Những cách cục mà lá số này đủ hình, theo Tử Vi Đẩu Số Toàn Thư quyển 1">
          Cách cục theo sách
        </button>
        <button class="dai-van-btn" type="button" @click="showDaiVan = true"
                title="Mười hai chặng của đời, mỗi chặng mười năm">
          Các chặng mười năm
        </button>
        <button class="luu-nien-btn" type="button" @click="showLuuNien = true"
                title="Năm năm tới, từng năm một">
          Năm năm tới
        </button>
        <button class="dai-van-btn dai-van-btn--compare" type="button" @click="showCompare = true"
                title="So lá số này với cách xem của Chiếu Đởm Kinh">
          So với Chiếu Đởm Kinh
        </button>
      </div>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <!-- ── Lá số 4×4 grid ─────────────────────────────────────────── -->
    <template v-if="data">
      <!-- Sinh thần dương + âm -->
      <div class="tv-birth-summary">
        <span class="tv-bs-item">
          <span class="tv-bs-label">☀ Dương</span>
          <span class="tv-bs-val">{{ formatSolarDateTime(inputBirth) }}</span>
        </span>
        <span class="tv-bs-item">
          <span class="tv-bs-label">🌙 Âm</span>
          <span class="tv-bs-val">
            ngày {{ data.lunar_day }} tháng {{ thangAmHienThi }} năm {{ data.year_stem }} {{ data.year_branch }}
          </span>
        </span>
        <span class="tv-bs-item">
          <span class="tv-bs-label">⏰ Giờ</span>
          <span class="tv-bs-val">{{ data.hour_branch }} ({{ data.gender }})</span>
        </span>
      </div>

      <DiaBan v-model:che-do="chartMode" :la-so="data" :luu-tru="luuTru" :than-cu="thanCu" :thang-am="thangAmHienThi"
        @mo-thu-vien="moThuVienSao" />

      <div v-if="hasTuViCopyText" class="tvls-copy-row">
        <button type="button" class="secondary-btn" data-test="tvls-copy-btn" @click="copyTuViSummary">
          Sao chép khung lá số
        </button>
        <span v-if="copyStatus" class="tvls-copy-status" role="status" aria-live="polite" data-test="tvls-copy-status">{{ copyStatus }}</span>
      </div>

      <TuHoaPhaiChon :disabled="loading" @doi="castChart({ luu: false })" />
      <HoaLinhGhiChu :cac-loi="hoaLinhCacLoi" />

      <VanTheoNam :la-so="data" :luu-tru="luuTru" />

      <GhiChuLaSo :la-so="data" :ngay-sinh="inputBirth" />

      <SongLaGioTyCard
        v-if="songLaDaTy"
        :key="`${inputBirth}:${inputGender}`"
        :song-la="songLaDaTy"
      />

      <!-- ── 🗓️ VẬN HẠN — CTA nổi bật ngay dưới lá số (mở VanHanPanel: đủ mọi tầng) ── -->
      <!-- 🎯 Đọc theo chủ đề — dời tâm sang cung của việc Anh đang bận tâm (miễn phí) -->
      <ChuDePanel v-if="data" :birth-datetime-local="inputBirth" :gender="inputGender" />

      <button v-if="data" type="button" class="van-han-cta" @click="showVanHan = true">
        <span class="vhc-icon">🗓️</span>
        <span class="vhc-text">
          <b>Xem Vận Hạn theo thời gian →</b>
          <small>Đại Vận (10 năm) · Lưu Niên (năm) · Lưu Nguyệt (tháng) · Tuần · Lưu Nhật — đọc Thể-Dụng + tam phương tứ chính, luận CÓ NGUỒN</small>
        </span>
      </button>

      <NenMenh :than-cu="thanCu" :cuc-luan="cucLuan" />

      <!-- ── Cổng "Đọc sâu": gom các khối luận NẶNG (mặc định ẩn — "gọn ngoài, sâu trong") ── -->
      <button class="deep-read-toggle" @click="showDeepRead = !showDeepRead">
        <span v-if="!showDeepRead">🔎 Đọc sâu lá số — phê mệnh · luận 12 cung · cách cục · 3 tầng ▾</span>
        <span v-else>▴ Thu gọn phần đọc sâu</span>
      </button>

      <PheMenhNgan :hien="showDeepRead" />

      <DocSauMuoiPhan :la-so="data" :hien="showDeepRead" @ve-lai="castChart({ luu: false })" />

      <NetGiongLichSu :la-so="data" :hien="showDeepRead" />

      <Luan12Cung v-if="interpretation && showDeepRead" :la-so="data" :interpretation="interpretation"
        @mo-thu-vien="moThuVienSao" @mo-phu="showPhuThaiVi = true" />
    </template>

    <!-- ── ⭐ Luận giải 3-Layer × 4 hệ phái (atoms bám sách) ──────── -->
    <template v-if="data">
      <section v-show="showDeepRead" class="three-layer-block">
        <h4 class="section-h" style="cursor:pointer" @click="show3Layer = !show3Layer">
          📚 Luận giải 4 hệ phái — 3 tầng đọc
          <small style="opacity:.7; font-size: 0.75rem">(Trung Châu · Trần Đoàn · Thiên Lương · Hàm Số — 9.671 trích dẫn bám sách · 5 hệ phái)</small>
          <span style="float:right">{{ show3Layer ? '▾' : '▸' }}</span>
        </h4>
        <TuVi3LayerPanel
          v-if="show3Layer"
          :birth-datetime-local="inputBirth"
          :gender="inputGender"
          :timezone="inputTimezone"
        />
      </section>
    </template>

    <!-- Phú Thái Vi modal — kinh điển từ TVDSTT Q.1 -->
    <PhuThaiViModal :visible="showPhuThaiVi" @close="showPhuThaiVi = false" />

    <!-- Cách cục đọc sâu modal (teleported to body — escape .panel backdrop-filter containing block) -->
    <Teleport to="body">
      <div v-if="showCachCuc" class="cc-modal-backdrop" @click.self="showCachCuc = false">
        <div class="cc-modal">
          <button type="button" class="cc-modal-close" aria-label="Đóng" @click="showCachCuc = false">✕</button>
          <CachCucPanel />
        </div>
      </div>
    </Teleport>

    <!-- 12 Đại Vận modal -->
    <Teleport to="body">
      <div v-if="showDaiVan" class="cc-modal-backdrop" @click.self="showDaiVan = false">
        <div class="cc-modal">
          <button type="button" class="cc-modal-close" aria-label="Đóng" @click="showDaiVan = false">✕</button>
          <DaiVanPanel :comfort="effectiveLargeFont" />
        </div>
      </div>
    </Teleport>

    <!-- Lưu Niên 2026-2030 modal -->
    <Teleport to="body">
      <div v-if="showLuuNien" class="cc-modal-backdrop" @click.self="showLuuNien = false">
        <div class="cc-modal">
          <button type="button" class="cc-modal-close" aria-label="Đóng" @click="showLuuNien = false">✕</button>
          <LuuNienPanel />
        </div>
      </div>
    </Teleport>

    <!-- Vận hạn grounded (tháng/tuần) modal -->
    <Teleport to="body">
      <div v-if="showVanHan" class="cc-modal-backdrop" @click.self="showVanHan = false">
        <div class="cc-modal">
          <button type="button" class="cc-modal-close" aria-label="Đóng" @click="showVanHan = false">✕</button>
          <VanHanPanel :birth-datetime-local="inputBirth" :gender="inputGender" />
        </div>
      </div>
    </Teleport>

    <!-- So sánh TVĐS vs CDK modal -->
    <Teleport to="body">
      <div v-if="showCompare" class="cc-modal-backdrop" @click.self="showCompare = false">
        <div class="cc-modal">
          <button type="button" class="cc-modal-close" aria-label="Đóng" @click="showCompare = false">✕</button>
          <TuViVsCDKCompare />
        </div>
      </div>
    </Teleport>

    <div class="tvls-pdf-quicklinks" aria-label="Tải nhanh ấn phẩm PDF Tử Vi phạm vi công cộng">
      <a
        href="/api/library/restored-books/tu-vi-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Tử Vi Thực Chứng v2.0 (50 tr A4)</a>
      <a
        href="/api/library/restored-books/tu-vi-dau-so-toan-thu-viet/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tử Vi Đẩu Số Toàn Thư — La Hồng Tiên (Hán cổ &amp; Hán-Việt, 242 tr)</a>
    </div>

  </section>
</template>

<style scoped>
.tvls-panel { display: flex; flex-direction: column; gap: 14px; }

.tv-birth-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  padding: 10px 14px;
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-rule);
  border-radius: 4px;
  font-size: 13px;
  line-height: 1.5;
}
.tv-bs-item {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
}
.tv-bs-label {
  color: var(--read-text-dim);
  font-weight: 600;
  font-size: 12px;
}
.tv-bs-val {
  color: var(--read-heading);
}

.tvls-form {
  display: grid;
  grid-template-columns: 1.4fr 1fr 1fr;
  gap: 10px;
  background: var(--read-overlay-subtle);
  padding: 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
}
.tvls-form label { display: flex; flex-direction: column; gap: 4px; }
.tvls-form span {
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 600;
}
.tvls-actions { grid-column: 1 / -1; display: flex; gap: 8px; flex-wrap: wrap; }
.tvls-copy-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 10px 0 6px; }
.tvls-copy-status { font-size: 0.84rem; color: var(--read-text-dim); }

/* Cách cục button */
.cach-cuc-btn {
  background: var(--read-note-bg);
  color: var(--read-jade-soft);
  border: 1px solid var(--read-jade);
  padding: 0.5rem 0.95rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  font-family: inherit;
  transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart);
}
.cach-cuc-btn:hover {
  background: var(--read-jade);
  color: var(--read-btn-fg);
}

/* Đại Vận button */
.van-han-cta {
  display: flex; align-items: center; gap: 14px; width: 100%;
  margin: 16px 0; padding: 14px 18px; cursor: pointer; text-align: left;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-note-bg));
  transition: transform 0.12s var(--ease-out-quart), box-shadow 0.12s var(--ease-out-quart), border-color 0.12s var(--ease-out-quart);
}
.van-han-cta:hover { transform: translateY(-1px); border-color: var(--read-rule); }
.vhc-icon { font-size: 1.9rem; line-height: 1; }
.vhc-text { display: flex; flex-direction: column; gap: 3px; }
.vhc-text b { font-size: 1.02rem; color: var(--read-han); }
.vhc-text small { font-size: 0.8rem; color: var(--read-text-dim); line-height: 1.5; }

.dai-van-btn {
  background: var(--read-cite-bg);
  color: var(--read-heading);
  border: 1px solid var(--read-rule);
  padding: 0.5rem 0.95rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  font-family: inherit;
  transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart);
}
.dai-van-btn--compare {
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-overlay-hover));
}
.dai-van-btn:hover {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  box-shadow: var(--read-btn-shadow);
}

/* Lưu Niên button */
.luu-nien-btn {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  border: 1px solid var(--read-vermilion);
  padding: 0.5rem 0.95rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
  font-family: inherit;
  transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart);
}
.luu-nien-btn:hover {
  background: var(--read-vermilion);
  color: #fffaf0;
}

/* Cổng "Đọc sâu" — mở các khối luận nặng */
.deep-read-toggle { display: block; width: 100%; margin: 14px 0; padding: 12px; border-radius: 10px;
  font-size: 13.5px; font-weight: 700; cursor: pointer; text-align: center;
  background: linear-gradient(180deg, var(--read-cite-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border-strong); color: var(--read-heading); transition: background 0.15s var(--ease-out-quart); }
.deep-read-toggle:hover { background: var(--read-overlay-hover); }

/* ── Đại Vận strip ───────────────────────────────────────────────────── */
.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}

/* LỚP bung — <details> */

.tvls-pdf-quicklinks {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--read-border);
}
.tvls-pdf-quicklinks a {
  display: inline-flex;
  align-items: center;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong, var(--read-border));
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-size: 0.8rem;
  font-weight: 600;
  text-decoration: none;
}
.tvls-pdf-quicklinks a:hover,
.tvls-pdf-quicklinks a:focus-visible {
  background: var(--read-overlay-hover);
}

@media (max-width: 640px) {
  .tvls-form { grid-template-columns: 1fr; }
  .tvls-pdf-quicklinks a { min-height: 44px; }
}
</style>

<style>
.cc-modal-backdrop {
  position: fixed; inset: 0;
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(4px);
  z-index: 2000;
  display: flex; justify-content: center; align-items: center;
  padding: 1rem;
}
.cc-modal {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  max-width: 960px;
  width: 100%;
  max-height: 92vh;
  overflow-y: auto;
  position: relative;
  box-shadow: 0 30px 90px rgba(0,0,0,0.7);
}
.cc-modal-close {
  position: absolute; top: 0.6rem; right: 0.8rem;
  background: var(--read-overlay-hover); border: none; color: var(--read-text-soft);
  width: 32px; height: 32px; border-radius: 4px;
  cursor: pointer; font-size: 1.1rem;
  z-index: 1;
}
.cc-modal-close:hover { background: var(--read-cite-bg); color: var(--read-heading); }
</style>
