<script setup>
/**
 * Khối xem nhanh Tổng Vận Đinh Mùi 2027 (liên thông Bát Tự – Hà Lạc – Mai Hoa).
 * Tải lười 100% khi người xem mở ngăn; 0-LLM, Zero-PII, bảng màu `--read-*`.
 */
import { computed, ref, watch } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { resolvePersonTimezone } from "../lib/dongHo.js";
import { downloadTongVan2027CardPng } from "../utils/tongVan2027CardPng.js";

const props = defineProps({
  birthDatetimeLocal: { type: String, default: "" },
  gender: { type: String, default: "nam" },
  timezone: { type: String, default: "" },
  birthProvince: { type: String, default: "" },
  birthLongitude: { type: [Number, String], default: null },
  birthMien: { type: String, default: "" },
});

const API_BASE = (import.meta.env.VITE_API_BASE || "").trim().replace(/\/+$/, "");
const dangMo = ref(false);
const dangTai = ref(false);
const dangXuatAnh = ref(false);
const thongBaoXuat = ref("");
const loi = ref("");
const duLieu = ref(null);
let daTaiCho = "";
let dangTaiCho = "";
let luot = 0;

const birthIso = computed(() => {
  const s = String(props.birthDatetimeLocal || "").trim().replace(" ", "T");
  const m = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})(?::(\d{2}))?/.exec(s);
  return m ? `${m[1]}:${m[2] || "00"}` : "";
});

const gioiTinh = computed(() => {
  const norm = String(props.gender || "").normalize("NFC").trim().toLowerCase();
  return ["nữ", "nu", "female", "f"].includes(norm) ? "nữ" : "nam";
});
const muiGio = computed(() => {
  const tz = String(props.timezone || "").trim();
  return birthIso.value
    ? resolvePersonTimezone({ timezone: tz, birth_datetime_local: birthIso.value })
    : (tz || "Asia/Ho_Chi_Minh");
});
const tinhSinh = computed(() => String(props.birthProvince || "").trim().slice(0, 80));
const kinhDoSinh = computed(() => {
  const raw = props.birthLongitude;
  if (raw === null || raw === undefined || typeof raw === "boolean") return null;
  if (typeof raw === "string" && !raw.trim()) return null;
  const n = Number(raw);
  return Number.isFinite(n) && n >= -180 && n <= 180 ? n : null;
});
const mienSinh = computed(() => {
  const m = String(props.birthMien || "").normalize("NFC").trim().toLowerCase();
  return m === "bac" || m === "nam" ? m : "";
});

const tomTat = computed(() => duLieu.value?.synthesis || null);
const batTu = computed(() => duLieu.value?.bat_tu || null);
const haLac = computed(() => duLieu.value?.ha_lac || null);
const maiHoa = computed(() => duLieu.value?.mai_hoa_tet || null);

async function tai() {
  if (!birthIso.value) return;
  const key = `${birthIso.value}|${gioiTinh.value}|${muiGio.value}|${tinhSinh.value}|${kinhDoSinh.value ?? ""}|${mienSinh.value}`;
  if ((daTaiCho === key && tomTat.value) || dangTaiCho === key) return;
  const cuaLuot = ++luot;
  dangTaiCho = key;
  dangTai.value = true;
  loi.value = "";
  try {
    const body = {
      birth_datetime_local: birthIso.value,
      gender: gioiTinh.value,
      timezone: muiGio.value,
    };
    if (tinhSinh.value) body.birth_province = tinhSinh.value;
    if (kinhDoSinh.value !== null) body.birth_longitude = kinhDoSinh.value;
    if (mienSinh.value) body.birth_mien = mienSinh.value;
    const r = await fetch(`${API_BASE}/api/cross-paradigm/tong-van-2027`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const d = await r.json().catch(() => ({}));
    if (cuaLuot !== luot) return;
    if (!r.ok || !d?.synthesis?.plain_summary_vi) {
      loi.value = loiDeHieu(r.ok ? 500 : r.status, d?.detail);
      return;
    }
    duLieu.value = d;
    daTaiCho = key;
  } catch {
    if (cuaLuot === luot) loi.value = loiDeHieu(0);
  } finally {
    if (cuaLuot === luot) {
      dangTai.value = false;
      dangTaiCho = "";
    }
  }
}

function onToggle(ev) {
  dangMo.value = Boolean(ev?.target?.open);
  if (dangMo.value) tai();
}

async function xuatTheAnh() {
  if (!duLieu.value || dangXuatAnh.value) return;
  const cuaLuot = luot;
  dangXuatAnh.value = true;
  thongBaoXuat.value = "";
  try {
    const res = await downloadTongVan2027CardPng(duLieu.value);
    if (cuaLuot !== luot) return;
    if (res?.method === "share") {
      thongBaoXuat.value = "Đã mở chia sẻ thẻ ảnh 2027 (PNG) không kèm ngày sinh.";
    } else if (res?.method === "download") {
      thongBaoXuat.value = "Đã tải thẻ ảnh 2027 (PNG) ngay trên máy.";
    } else if (res?.method === "cancelled") {
      thongBaoXuat.value = "Đã hủy chia sẻ thẻ ảnh 2027.";
    } else {
      thongBaoXuat.value = "Trình duyệt chưa hỗ trợ xuất ảnh PNG trực tiếp.";
    }
  } catch {
    if (cuaLuot === luot) {
      thongBaoXuat.value = "Không xuất được thẻ ảnh 2027 trên thiết bị này.";
    }
  } finally {
    if (cuaLuot === luot) dangXuatAnh.value = false;
  }
}

watch(
  [birthIso, gioiTinh, muiGio, tinhSinh, kinhDoSinh, mienSinh],
  ([moiSinh, moiGioi, moiMui, moiTinh, moiLon, moiMien], [cuSinh, cuGioi, cuMui, cuTinh, cuLon, cuMien]) => {
    if (
      moiSinh !== cuSinh
      || moiGioi !== cuGioi
      || moiMui !== cuMui
      || moiTinh !== cuTinh
      || moiLon !== cuLon
      || moiMien !== cuMien
    ) {
      luot += 1;
      duLieu.value = null;
      daTaiCho = "";
      dangTaiCho = "";
      dangTai.value = false;
      dangXuatAnh.value = false;
      thongBaoXuat.value = "";
      loi.value = "";
      if (dangMo.value && moiSinh) tai();
    }
  },
);
</script>

<template>
  <details class="tv27" data-test="tong-van-2027" @toggle="onToggle">
    <summary class="tv27-sum">
      Tổng Vận Đinh Mùi 2027 (liên thông Bát Tự · Hà Lạc · Mai Hoa)
    </summary>
    <div class="tv27-body">
      <p v-if="!birthIso" class="tv27-hint" data-test="tv27-empty">
        Nhập ngày và giờ sinh ở khung đầu trang để đối chiếu cùng lúc 3 góc nhìn cho năm Đinh Mùi 2027.
      </p>
      <p v-else-if="dangTai" class="tv27-hint" role="status">
        Đang ghép 3 góc nhìn cho năm Đinh Mùi 2027…
      </p>
      <p v-else-if="loi" class="tv27-err" role="alert">
        {{ loi }}
        <button type="button" class="tv27-retry" @click="tai">Thử lại</button>
      </p>
      <template v-else-if="tomTat">
        <p class="tv27-summary" data-test="tv27-summary">{{ tomTat.plain_summary_vi }}</p>
        <div class="tv27-grid" data-test="tv27-grid">
          <article v-if="batTu" class="tv27-card">
            <h4>Bát Tự</h4>
            <p class="tv27-val">{{ batTu.year_can_chi || "Đinh Mùi" }}</p>
            <p class="tv27-desc">{{ batTu.verdict_label_vi }}</p>
          </article>
          <article v-if="haLac" class="tv27-card">
            <h4>Hà Lạc</h4>
            <p v-if="haLac.active_stage?.quai_name_vi" class="tv27-val">
              {{ haLac.active_stage.quai_name_vi }} · Hào {{ haLac.active_stage.line_position }}
            </p>
            <p v-else class="tv27-val">Tuổi âm {{ haLac.age_2027 }}</p>
            <p class="tv27-desc">
              {{ haLac.tien_thien_quai || "" }}{{ haLac.hau_thien_quai ? ` → ${haLac.hau_thien_quai}` : "" }}
            </p>
          </article>
          <article v-if="maiHoa" class="tv27-card">
            <h4>Mai Hoa khai xuân</h4>
            <p class="tv27-val">{{ maiHoa.chanh_quai || "—" }}{{ maiHoa.bien_quai ? ` → ${maiHoa.bien_quai}` : "" }}</p>
            <p class="tv27-desc">{{ maiHoa.the_dung_summary_vi || `Hào động ${maiHoa.moving_line}` }}</p>
          </article>
        </div>
        <p class="tv27-note">{{ tomTat.framing_note_vi }}</p>
        <div class="tv27-actions" data-test="tv27-actions">
          <button
            type="button"
            class="tv27-export-btn"
            data-test="tv27-export-png"
            :disabled="dangXuatAnh"
            @click="xuatTheAnh"
          >
            {{ dangXuatAnh ? "Đang tạo thẻ ảnh…" : "Xuất thẻ ảnh 2027 (PNG)" }}
          </button>
          <p class="tv27-export-note">Vẽ 100% tại máy · Không kèm ngày sinh</p>
        </div>
        <p
          v-if="thongBaoXuat"
          class="tv27-export-status"
          data-test="tv27-export-status"
          role="status"
          aria-live="polite"
        >
          {{ thongBaoXuat }}
        </p>
      </template>
    </div>
  </details>
</template>

<style scoped>
.tv27 {
  border: 1px solid var(--read-border-strong);
  border-radius: 10px;
  background: var(--read-surface-elevated);
  color: var(--read-text);
  overflow: hidden;
}
.tv27-sum {
  cursor: pointer;
  padding: 12px 16px;
  font-weight: 700;
  font-size: 0.95rem;
  color: var(--read-heading);
  list-style-position: inside;
  transition: background-color 160ms var(--ease-out-quart, ease-out);
}
.tv27-sum:hover {
  background: var(--read-vermilion-soft);
}
.tv27-body {
  padding: 0 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.tv27-summary {
  margin: 0;
  font-size: 0.92rem;
  line-height: 1.55;
  color: var(--read-text);
}
.tv27-hint,
.tv27-err,
.tv27-note {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.tv27-err {
  color: var(--read-vermilion-text);
}
.tv27-retry {
  margin-left: 8px;
  padding: 3px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-heading);
  font-weight: 600;
  cursor: pointer;
}
.tv27-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 10px;
}
.tv27-card {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
}
.tv27-card h4 {
  margin: 0 0 4px;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--read-text-dim);
}
.tv27-val {
  margin: 0 0 4px;
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--read-heading);
}
.tv27-desc {
  margin: 0;
  font-size: 0.82rem;
  line-height: 1.45;
  color: var(--read-text-soft);
}
.tv27-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  padding-top: 2px;
}
.tv27-export-btn {
  min-height: 44px;
  max-width: 100%;
  padding: 10px 16px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-btn-grad, var(--read-btn-bg));
  color: var(--read-btn-fg);
  font-weight: 700;
  font-size: 0.9rem;
  line-height: 1.2;
  cursor: pointer;
  transition: transform 160ms var(--ease-out-quart, ease-out), opacity 160ms ease-out;
}
.tv27-export-btn:hover:not(:disabled) {
  opacity: 0.92;
  transform: translateY(-1px);
}
.tv27-export-btn:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.tv27-export-btn:disabled {
  opacity: 0.65;
  cursor: progress;
}
.tv27-export-note {
  margin: 0;
  font-size: 0.8rem;
  line-height: 1.4;
  color: var(--read-text-dim);
}
.tv27-export-status {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.45;
  color: var(--read-jade-soft);
}
@media (max-width: 480px) {
  .tv27-actions {
    flex-direction: column;
    align-items: stretch;
  }
  .tv27-export-btn {
    width: 100%;
  }
}
@media (prefers-reduced-motion: reduce) {
  .tv27-sum,
  .tv27-export-btn {
    transition: none;
  }
}
</style>
