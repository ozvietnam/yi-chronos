<script setup>
/**
 * Khối xem nhanh Tổng Vận Đinh Mùi 2027 (liên thông Bát Tự – Hà Lạc – Mai Hoa).
 * Tải lười 100% khi người xem mở ngăn; 0-LLM, Zero-PII, bảng màu `--read-*`.
 */
import { computed, onMounted, ref, watch } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { resolvePersonTimezone } from "../lib/dongHo.js";
import { currentUser, isAuthenticated } from "../stores/authStore.js";
import { activePerson } from "../stores/userDataStore.js";
import {
  ACTIVE_DILEMMAS,
  CAREER_INDUSTRIES,
  CAREER_ROLES,
  useSoulmateProfile,
} from "../composables/useSoulmateProfile.js";
import { downloadTongVan2027CardPng } from "../utils/tongVan2027CardPng.js";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const CONCERN_META = Object.freeze({
  su_nghiep: Object.freeze({
    label: "Sự nghiệp",
    order: Object.freeze(["bat_tu", "ha_lac", "mai_hoa"]),
    hint: "Ưu tiên nhịp vai trò, thế mạnh và hướng tiến trong năm Đinh Mùi 2027.",
  }),
  tien_bac: Object.freeze({
    label: "Tiền bạc",
    order: Object.freeze(["bat_tu", "ha_lac", "mai_hoa"]),
    hint: "Ưu tiên nhịp thu–giữ và biên an toàn nguồn lực trong năm Đinh Mùi 2027.",
  }),
  tinh_cam: Object.freeze({
    label: "Tình cảm",
    order: Object.freeze(["ha_lac", "bat_tu", "mai_hoa"]),
    hint: "Ưu tiên nhịp gắn kết, hào ứng và sự đồng điệu trong năm Đinh Mùi 2027.",
  }),
  suc_khoe: Object.freeze({
    label: "Sức khỏe",
    order: Object.freeze(["bat_tu", "mai_hoa", "ha_lac"]),
    hint: "Ưu tiên điều tiết sinh hoạt và giữ nhịp nghỉ ngơi theo mùa năm 2027.",
  }),
  quyet_dinh: Object.freeze({
    label: "Quyết định",
    order: Object.freeze(["mai_hoa", "bat_tu", "ha_lac"]),
    hint: "Ưu tiên tín hiệu thời điểm từ quẻ khai xuân trước khi chốt bước ngoặt.",
  }),
});

const STAGE_TOP_CONCERN = Object.freeze({
  khoi_lap: "su_nghiep",
  but_pha: "su_nghiep",
  giu_co_nghiep: "tien_bac",
  an_hoa: "suc_khoe",
});

const PROFILE_CONCERN_TO_TV27 = Object.freeze({
  mo_rong_lam_an: "su_nghiep",
  doi_viec: "su_nghiep",
  giu_an_toan_tien: "tien_bac",
  go_khuc_mac_tinh_cam: "tinh_cam",
  huong_di_con_cai: "tinh_cam",
  hoi_phuc_nang_luong: "suc_khoe",
});

const PROFILE_CONCERN_LABELS = Object.freeze({
  mo_rong_lam_an: "Mở rộng làm ăn",
  doi_viec: "Đổi việc",
  giu_an_toan_tien: "Giữ an toàn tiền",
  go_khuc_mac_tinh_cam: "Gỡ khúc mắc tình cảm",
  huong_di_con_cai: "Hướng đi con cái",
  hoi_phuc_nang_luong: "Hồi phục năng lượng",
});

const DILEMMA_TO_TV27 = Object.freeze({
  ky_hop_dong: "quyet_dinh",
  hun_von: "tien_bac",
  doi_viec: "su_nghiep",
  mua_nha: "quyet_dinh",
  tinh_cam: "tinh_cam",
  can_pin: "suc_khoe",
});

const CAREER_ROLE_LABELS = Object.freeze(
  Object.fromEntries(CAREER_ROLES.map((item) => [item.id, item.label])),
);
const CAREER_INDUSTRY_LABELS = Object.freeze(
  Object.fromEntries(CAREER_INDUSTRIES.map((item) => [item.id, item.label])),
);
const DILEMMA_LABELS = Object.freeze(
  Object.fromEntries(ACTIVE_DILEMMAS.map((item) => [item.id, item.label])),
);

function pickLabel(map, key) {
  if (typeof key !== "string" || !key) return "";
  return Object.hasOwn(map, key) ? map[key] : "";
}

const PUBLIC_DOMAIN_RE = /PUBLIC[-_\s]+DOMAIN/gi;

function sanitizeLabel(raw) {
  return String(raw || "")
    .replace(PUBLIC_DOMAIN_RE, "cổ thư phạm vi công cộng")
    .replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng")
    .replace(/urn:yi:[a-z0-9:_/.-]+/gi, "cổ thư phạm vi công cộng")
    .replace(/`?rule-[a-z0-9-]+`?/gi, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

const props = defineProps({
  birthDatetimeLocal: { type: String, default: "" },
  gender: { type: String, default: "nam" },
  timezone: { type: String, default: "" },
  birthProvince: { type: String, default: "" },
  birthLongitude: { type: [Number, String], default: null },
  birthMien: { type: String, default: "" },
  concern: { type: String, default: "" },
  lifeStage: { type: String, default: "" },
  defaultOpen: { type: Boolean, default: false },
});

const API_BASE = (import.meta.env.VITE_API_BASE || "").trim().replace(/\/+$/, "");
const dangMo = ref(Boolean(props.defaultOpen));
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

const numericPersonId = computed(() => {
  const raw = activePerson.value?.id;
  if (typeof raw === "number" && Number.isInteger(raw) && raw > 0) return raw;
  const s = String(raw ?? "").trim();
  return /^[1-9]\d*$/.test(s) ? Number(s) : "";
});

const soulmateUserId = computed(() => {
  const raw = currentUser.value?.user_id ?? currentUser.value?.id;
  return raw !== null && raw !== undefined ? raw : "";
});

const soulmateProfile = useSoulmateProfile({
  activePerson,
  userId: soulmateUserId,
  personId: numericPersonId,
  isLoggedIn: isAuthenticated,
});

const profileLayers = computed(() => soulmateProfile.layers.value || {});
const savedDilemmaLayer = computed(() => {
  const d = profileLayers.value?.dilemma;
  return d && typeof d === "object" ? d : {};
});
const savedCareerLayer = computed(() => {
  const c = profileLayers.value?.career;
  return c && typeof c === "object" ? c : {};
});

const savedContextLine = computed(() => {
  const parts = [];
  const concernLabel = pickLabel(PROFILE_CONCERN_LABELS, savedDilemmaLayer.value.concern);
  const dilemmaLabel = pickLabel(DILEMMA_LABELS, savedDilemmaLayer.value.active_dilemma);
  const roleLabel = pickLabel(CAREER_ROLE_LABELS, savedCareerLayer.value.role);
  const industryLabel = pickLabel(CAREER_INDUSTRY_LABELS, savedCareerLayer.value.industry);
  if (concernLabel) parts.push(concernLabel);
  else if (dilemmaLabel) parts.push(dilemmaLabel);
  if (roleLabel) parts.push(roleLabel);
  if (industryLabel) parts.push(industryLabel);
  return parts.join(" · ");
});

const activeConcernKey = computed(() => {
  const propConcern = String(props.concern || "").trim();
  if (CONCERN_META[propConcern]) return propConcern;

  const profileConcern = String(savedDilemmaLayer.value.concern || "").trim();
  if (CONCERN_META[profileConcern]) return profileConcern;
  const mappedProfileConcern = pickLabel(PROFILE_CONCERN_TO_TV27, profileConcern);
  if (mappedProfileConcern) return mappedProfileConcern;

  const activeDilemma = String(savedDilemmaLayer.value.active_dilemma || "").trim();
  const mappedDilemma = pickLabel(DILEMMA_TO_TV27, activeDilemma);
  if (mappedDilemma) return mappedDilemma;

  const stage = String(props.lifeStage || "").trim();
  if (STAGE_TOP_CONCERN[stage]) return STAGE_TOP_CONCERN[stage];

  if (
    pickLabel(CAREER_ROLE_LABELS, savedCareerLayer.value.role)
    || pickLabel(CAREER_INDUSTRY_LABELS, savedCareerLayer.value.industry)
  ) {
    return "su_nghiep";
  }
  return "";
});

const activeConcernMeta = computed(() =>
  activeConcernKey.value ? CONCERN_META[activeConcernKey.value] : null,
);

const orderedCards = computed(() => {
  const available = {};
  if (batTu.value) {
    available.bat_tu = {
      key: "bat_tu",
      heading: "Bát Tự",
      val: batTu.value.year_can_chi || "Đinh Mùi",
      desc: batTu.value.verdict_label_vi || "",
    };
  }
  if (haLac.value) {
    available.ha_lac = {
      key: "ha_lac",
      heading: "Hà Lạc",
      val: haLac.value.active_stage?.quai_name_vi
        ? `${haLac.value.active_stage.quai_name_vi} · Hào ${haLac.value.active_stage.line_position}`
        : `Tuổi âm ${haLac.value.age_2027}`,
      desc: `${haLac.value.tien_thien_quai || ""}${haLac.value.hau_thien_quai ? ` → ${haLac.value.hau_thien_quai}` : ""}`,
    };
  }
  if (maiHoa.value) {
    available.mai_hoa = {
      key: "mai_hoa",
      heading: "Mai Hoa khai xuân",
      val: `${maiHoa.value.chanh_quai || "—"}${maiHoa.value.bien_quai ? ` → ${maiHoa.value.bien_quai}` : ""}`,
      desc: maiHoa.value.the_dung_summary_vi || `Hào động ${maiHoa.value.moving_line}`,
    };
  }
  const order = activeConcernMeta.value?.order || ["bat_tu", "ha_lac", "mai_hoa"];
  const leadKey = activeConcernMeta.value ? order[0] : "";
  return order
    .filter((k) => Boolean(available[k]))
    .map((k) => ({
      ...available[k],
      focused: Boolean(leadKey && k === leadKey),
    }));
});

const drawerTitle = computed(() => {
  if (activeConcernMeta.value) {
    return `Đối chiếu nguồn Tổng Vận 2027 · trọng tâm ${activeConcernMeta.value.label}`;
  }
  return "Đối chiếu nguồn Tổng Vận Đinh Mùi 2027";
});

const drawerSummary = computed(() => sanitizeLabel(tomTat.value?.plain_summary_vi || ""));

const drawerHint = computed(() =>
  sanitizeLabel(activeConcernMeta.value?.hint || tomTat.value?.framing_note_vi || ""),
);

const drawerPrincipleDetails = computed(() => {
  const details = [];
  if (batTu.value) {
    details.push(
      sanitizeLabel(
        `Bát Tự (${batTu.value.year_can_chi || "Đinh Mùi"}): ${batTu.value.verdict_label_vi || "đối chiếu tiết khí và dụng thần"}.`,
      ),
    );
  }
  if (haLac.value) {
    const stageText = haLac.value.active_stage?.quai_name_vi
      ? `đại vận ${haLac.value.active_stage.quai_name_vi} hào ${haLac.value.active_stage.line_position}`
      : `tuổi âm ${haLac.value.age_2027}`;
    const pairText = [haLac.value.tien_thien_quai, haLac.value.hau_thien_quai].filter(Boolean).join(" → ");
    details.push(sanitizeLabel(`Hà Lạc: ${stageText}${pairText ? ` (${pairText})` : ""}.`));
  }
  if (maiHoa.value) {
    const pairText = [maiHoa.value.chanh_quai, maiHoa.value.bien_quai].filter(Boolean).join(" → ");
    details.push(
      sanitizeLabel(
        `Mai Hoa khai xuân: ${pairText || "quẻ năm"}${maiHoa.value.the_dung_summary_vi ? ` — ${maiHoa.value.the_dung_summary_vi}` : ""}.`,
      ),
    );
  }
  return details;
});

const drawerSources = computed(() => {
  if (!tomTat.value) return [];
  const sources = [];
  if (batTu.value) {
    sources.push({
      kind: "book",
      id: "bat-tu-trich-thien-tuy-nguyen-ban-pd",
      title: "Trích Thiên Tủy — Bản Nguyên Văn & Cổ Chú Kinh Điển",
      era: "Minh–Thanh",
      license: "Phạm vi công cộng",
      quote: sanitizeLabel(
        `Dữ liệu năm ${batTu.value.year_can_chi || "Đinh Mùi"}: ${batTu.value.verdict_label_vi || "đối chiếu khí thế ngũ hành"}.`,
      ),
    });
    sources.push({
      kind: "book",
      id: "bat-tu-uyen-hai-tu-binh-tuyen-tap-pd",
      title: "Uyên Hải Tử Bình — Tuyển Tập Cốt Lõi Mệnh Lý",
      era: "Tống–Minh",
      license: "Phạm vi công cộng",
      quote: sanitizeLabel(tomTat.value.plain_summary_vi || ""),
    });
    sources.push({
      kind: "book",
      id: "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd",
      title: "Tam Mệnh Thông Hội — Quyển 1 & 2",
      era: "Minh",
      license: "Phạm vi công cộng",
      quote: sanitizeLabel(
        `Khung đối chiếu lưu niên ${batTu.value.year_can_chi || "Đinh Mùi"}: ${tomTat.value.framing_note_vi || "tham chiếu đồng dạng đa môn"}.`,
      ),
    });
    sources.push({
      kind: "book",
      id: "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd",
      title: "Cùng Thông Bảo Giám (Lan Giang Võng)",
      era: "Minh–Thanh",
      license: "Phạm vi công cộng",
      quote: sanitizeLabel(
        `Điều hầu & nhịp mùa năm ${batTu.value.year_can_chi || "Đinh Mùi"}: ${batTu.value.verdict_label_vi || tomTat.value.plain_summary_vi || "cân bằng theo tiết lệnh"}.`,
      ),
    });
  }
  return sources;
});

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

onMounted(() => {
  if (props.defaultOpen && birthIso.value) tai();
});

watch(
  () => props.defaultOpen,
  (openVal) => {
    if (openVal) {
      dangMo.value = true;
      if (birthIso.value) tai();
    }
  },
);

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
  <details class="tv27" data-test="tong-van-2027" :open="dangMo ? true : undefined" @toggle="onToggle">
    <summary class="tv27-sum">
      Tổng Vận Đinh Mùi 2027 (liên thông Bát Tự · Hà Lạc · Mai Hoa)
    </summary>
    <div class="tv27-body">
      <p v-if="activeConcernMeta" class="tv27-focus-bar" data-test="tv27-focus-bar">
        <strong>Ưu tiên góc nhìn: {{ activeConcernMeta.label }}</strong> — {{ activeConcernMeta.hint }}
        <span v-if="savedContextLine" class="tv27-saved-context" data-test="tv27-saved-context">
          Hồ sơ đã lưu: {{ savedContextLine }}
        </span>
      </p>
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
          <article
            v-for="card in orderedCards"
            :key="card.key"
            class="tv27-card"
            :class="{ 'is-focused': card.focused }"
            :data-card-key="card.key"
            :data-focused="card.focused ? 'true' : undefined"
          >
            <div class="tv27-card-head">
              <h4>{{ card.heading }}</h4>
              <span v-if="card.focused" class="tv27-focus-pill" data-test="tv27-focus-pill">Ưu tiên</span>
            </div>
            <p class="tv27-val">{{ card.val }}</p>
            <p class="tv27-desc">{{ card.desc }}</p>
          </article>
        </div>
        <p class="tv27-note">{{ tomTat.framing_note_vi }}</p>
        <TruyXuat3LopDrawer
          v-if="drawerSources.length"
          class="tv27-drawer"
          data-test="tv27-trace-drawer"
          :tieu-de="drawerTitle"
          :tom-tat-10s="drawerSummary"
          :goi-y-hanh-dong="drawerHint"
          nguyen-ly="Ghép song song ba hệ quy chiếu cổ truyền cho năm Đinh Mùi 2027 theo tinh thần đọc đồng dạng, không đoán vận."
          :chi-tiet-nguyen-ly="drawerPrincipleDetails"
          :nguon-list="drawerSources"
        />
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
  min-width: 0;
}
.tv27-card.is-focused {
  border-color: var(--read-note-accent);
  background: var(--read-note-bg);
}
.tv27-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 4px;
}
.tv27-card h4 {
  margin: 0;
  font-size: 0.82rem;
  font-weight: 700;
  color: var(--read-text-dim);
}
.tv27-focus-bar {
  margin: 0;
  padding: 8px 10px;
  border-radius: 8px;
  border-left: 3px solid var(--read-note-accent);
  background: var(--read-note-bg);
  color: var(--read-text-soft);
  font-size: 0.85rem;
  line-height: 1.5;
}
.tv27-focus-bar strong {
  color: var(--read-note-accent);
}
.tv27-saved-context {
  display: block;
  margin-top: 3px;
  font-size: 0.78rem;
  color: var(--read-text-dim);
}
.tv27-focus-pill {
  display: inline-flex;
  align-items: center;
  padding: 1px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-note-accent);
  font-size: 0.75rem;
  font-weight: 700;
}
.tv27-drawer {
  margin-top: 2px;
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
