<script setup>
import { computed, ref } from "vue";
import { castLienHoa } from "../lib/api";
import { loiDeHieu } from "../lib/loiDeHieu";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import LienHoaOnboardingDrawer from "./LienHoaOnboardingDrawer.vue";
import HexagramImage from "./HexagramImage.vue";
import HexagramDetailModal from "./HexagramDetailModal.vue";
import RefBlock from "./RefBlock.vue";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";
import { useHexagramModal } from "../composables/useHexagramModal";
import { activePerson } from "../stores/userDataStore.js";

const { openSlug, openHexagram, closeHexagram } = useHexagramModal();

const LUC_THAN_COLOR = {
  TA: "var(--read-han)",
  H: "var(--astro-air)",
  P: "var(--read-green)",
  C: "var(--astro-earth)",
  Q: "var(--read-vermilion-text)",
  T: "var(--astro-water)",
};

const LUC_THAN_LABEL = {
  TA: "Quẻ Chủ",
  H: "Huynh Đệ",
  P: "Phụ Mẫu",
  C: "Tử Tôn",
  Q: "Quan Quỷ",
  T: "Thê Tài",
};

function formatChanhDang(dang) {
  return String(dang || "")
    .split("/")
    .map((code) => LUC_THAN_LABEL[code] || code)
    .join(" / ");
}

const LUC_THAN_SHORT = {
  TA: "Quẻ Chủ",
  H: "Huynh",
  P: "Phụ",
  C: "Tử",
  Q: "Quan",
  T: "Tài",
};

const DOMAIN_ICON = {
  life_arc: "☯",
  wealth: "💰",
  marriage: "❤",
  house: "🏠",
  health: "🌿",
  travel: "🧭",
};

const DOMAIN_ICON_EXTRA = {
  children: "👶",
  study: "📚",
  lawsuit: "⚖️",
  career: "💼",
};

const ELEMENT_COLOR = {
  kim: "var(--hanh-kim)",
  hỏa: "var(--read-vermilion-text)",
  mộc: "var(--hanh-moc)",
  thủy: "var(--hanh-thuy)",
  thổ: "var(--hanh-tho)",
};

const INTERACTION_LABEL = {
  xung: "Xung",
  hai: "Hại",
  tu_hinh: "Tự hình",
  tuong_hinh: "Tương hình",
  tam_hinh_cap: "Tam hình",
};

const HISTORICAL_VN_TZ = new Set(["Etc/GMT-7", "Etc/GMT-8", "Etc/GMT-9"]);

function formatNowForTimezone(tz) {
  const nowTz = HISTORICAL_VN_TZ.has(tz) ? "Asia/Ho_Chi_Minh" : tz;
  try {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: nowTz,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      hourCycle: "h23",
    }).formatToParts(new Date());
    const map = {};
    for (const p of parts) map[p.type] = p.value;
    if (map.year && map.month && map.day && map.hour && map.minute) {
      return `${map.year}-${map.month}-${map.day}T${map.hour}:${map.minute}`;
    }
  } catch {
    return undefined;
  }
  return undefined;
}

function activeCrossPayload() {
  const rawBirth = String(activePerson.value?.birth_datetime_local || "").trim();
  if (!/^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}/.test(rawBirth)) return {};
  const birthDatetimeLocal = rawBirth.replace(" ", "T").slice(0, 16);
  const timezone = String(activePerson.value?.timezone || "Asia/Ho_Chi_Minh").trim() || "Asia/Ho_Chi_Minh";
  const castDatetimeLocal = formatNowForTimezone(timezone);
  return {
    birthDatetimeLocal,
    timezone,
    ...(castDatetimeLocal ? { castDatetimeLocal } : {}),
  };
}

const inputP = ref("");
const inputT = ref("");
const inputQuestion = ref("");
const inputGender = ref("nam");
const data = ref(null);
const batTuCross = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const expandedIdx = ref(null);
const copyStatus = ref("");

async function gieo() {
  errorMsg.value = "";
  copyStatus.value = "";
  batTuCross.value = null;
  if (!inputP.value || !inputT.value) {
    errorMsg.value = "Cần nhập đủ số tay Phải và tay Trái.";
    return;
  }
  if (Number(inputP.value) < 1 || Number(inputT.value) < 1) {
    errorMsg.value = "Số phải lớn hơn hoặc bằng 1.";
    return;
  }
  loading.value = true;
  try {
    const result = await castLienHoa({
      numberRightHand: Number(inputP.value),
      numberLeftHand: Number(inputT.value),
      questionText: inputQuestion.value,
      gender: inputGender.value,
      ...activeCrossPayload(),
    });
    data.value = result.lien_hoa_state;
    batTuCross.value = result?.bat_tu_cross || null;
    expandedIdx.value = 0;
  } catch (err) {
    const status = err?.status ?? Number(String(err?.message || "").match(/^HTTP (\d{3}):/)?.[1] || 0);
    if (status === 429 || status === 401 || status === 402 || status === 403 || status >= 500) {
      errorMsg.value = loiDeHieu(status);
    } else {
      errorMsg.value = err?.message || loiDeHieu(status);
    }
  } finally {
    loading.value = false;
  }
}

function randomGieo() {
  // Helper nếu user không tiện rút thăm hương — vẫn cho 2 số ngẫu nhiên 1-99.
  inputP.value = String(Math.floor(Math.random() * 99) + 1);
  inputT.value = String(Math.floor(Math.random() * 99) + 1);
}

function resetForm() {
  data.value = null;
  batTuCross.value = null;
  inputP.value = "";
  inputT.value = "";
  inputQuestion.value = "";
  expandedIdx.value = null;
  copyStatus.value = "";
}

const crossCautionPlain = computed(() =>
  String(batTuCross.value?.branch_interactions?.caution_vi || "").replace(/nhật chủ/gi, "Bản mệnh (can ngày)"),
);

function buildLienHoaShareText(st) {
  const first = st?.khong_thoi?.[0];
  const chanh = first?.chanh;
  if (!chanh?.name_vi) return "";
  const lines = [
    `Quẻ Liên Hoa Độn Pháp: ${chanh.name_vi}${chanh.king_wen_index != null ? ` (quẻ ${chanh.king_wen_index})` : ""}${first.hao != null ? `, hào ${first.hao}` : ""}`,
  ];
  if (st.ta_reference_trigram) {
    lines.push(`Quẻ Chủ tiên đề: ${st.ta_reference_trigram}${st.ta_reference_element ? ` (${st.ta_reference_element})` : ""}`);
  }
  const meta = [
    st.dot_count != null ? `${st.dot_count} đợt độn` : "",
    st.khong_thoi_count != null ? `${st.khong_thoi_count} không thời sự` : "",
    typeof st.completed === "boolean" ? (st.completed ? "Quẻ Chủ giành lại chủ sự" : "Chưa hoàn thành") : "",
  ].filter(Boolean);
  if (meta.length) lines.push(meta.join(" · "));
  lines.push("Tra cứu tại kinhdich.online — tham khảo sách Liên Hoa Độn Pháp, không kèm câu hỏi cá nhân.");
  return lines.join("\n");
}

const hasLienHoaCopyText = computed(() => Boolean(buildLienHoaShareText(data.value)));

async function copyLienHoaSummary() {
  const text = buildLienHoaShareText(data.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép tóm tắt quẻ (không kèm câu hỏi).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

const synthesisParagraphs = computed(() => {
  const full = data.value?.luan_su_deeper?.composed_synthesis_full || "";
  return full.split("\n\n").filter((p) => p.trim());
});

const kt_narrative_by_index = computed(() => {
  const out = {};
  for (const n of data.value?.luan_su_deeper?.per_kts_narratives || []) {
    out[n.index] = n;
  }
  return out;
});

const taRefImagery = computed(() => layHinhTuongQuai(data.value?.ta_reference_trigram));

const summaryByLucThan = computed(() => {
  if (!data.value) return {};
  const counts = { TA: 0, H: 0, P: 0, C: 0, Q: 0, T: 0 };
  for (const kt of data.value.khong_thoi) {
    counts[kt.chu_su] = (counts[kt.chu_su] || 0) + 1;
  }
  return counts;
});

const LIEN_HOA_NGUON_LIST = [
  {
    kind: "book",
    id: "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd",
    title: "Mai Hoa Dịch Số — Nguyên Bản Thể Dụng Quái Khí (Thiệu Khang Tiết)",
    era: "Bắc Tống",
    license: "cổ thư phạm vi công cộng",
    quote: "Định số Tiên Thiên Bát Quái (Càn 1 tới Khôn 8) và quy luật sinh khắc ngũ hành làm nền tảng lập quẻ.",
  },
  {
    kind: "book",
    id: "luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop",
    title: "Lục Hào · Mai Hoa · Liên Hoa — Tổng Tập Thực Chứng v1.0",
    era: "2026",
    license: "tư liệu phạm vi công cộng",
    quote: "Hợp nhất 4 chuyên khảo thực chứng tất định trên 3.840 bàn Lục Hào, 384 cấu hình Mai Hoa và 192 trạng thái Liên Hoa.",
  },
];

const lienHoaDrawer = computed(() => {
  const st = data.value;
  if (!st) return null;
  const list = Array.isArray(st.khong_thoi) ? st.khong_thoi : [];
  const firstKt = list[0] || null;
  const chanhName = firstKt?.chanh?.name_vi || "";
  const hoName = firstKt?.ho?.name_vi || "";
  const bienName = firstKt?.bien?.name_vi || "";
  const kwIndex = firstKt?.chanh?.king_wen_index;
  const hao = firstKt?.hao;
  const taTrigram = st.ta_reference_trigram || "";
  const taElement = st.ta_reference_element || "";
  const dotCount = st.dot_count;
  const ktCount = st.khong_thoi_count ?? (list.length || null);
  const completed = st.completed;
  const menhCungName = st.luan_su?.menh_cung_lt_name || "";
  const chanhDang = formatChanhDang(st.luan_su?.chanh_dang_tien_de);

  const summaryParts = [];
  if (chanhName) {
    summaryParts.push(`Quẻ Tiên đề ${chanhName}${kwIndex != null ? ` (số ${kwIndex})` : ""}${hao != null ? `, hào ${hao} động` : ""}.`);
  }
  if (taTrigram) {
    summaryParts.push(`Quẻ Chủ tiên đề: ${taTrigram}${taElement ? ` (${taElement})` : ""}.`);
  }
  if (dotCount != null || ktCount != null) {
    const statusTxt = completed === true
      ? "Quẻ Chủ giành lại chủ sự cuối chuỗi"
      : completed === false
        ? "chuỗi chưa khép trọn chủ sự"
        : "theo dõi diễn tiến từng chặng bên dưới";
    summaryParts.push(`Trải ${dotCount ?? "—"} đợt độn (${ktCount ?? "—"} không thời sự), ${statusTxt}.`);
  }

  const chiTietNguyenLy = [];
  const trio = [
    chanhName ? `Chánh ${chanhName}` : "",
    hoName ? `Hổ ${hoName}` : "",
    bienName ? `Biến ${bienName}` : "",
  ].filter(Boolean);
  if (trio.length) {
    chiTietNguyenLy.push(`Bộ ba quẻ Tiên đề: ${trio.join(" → ")}.`);
  }
  if (menhCungName) {
    chiTietNguyenLy.push(`Mệnh cung Quẻ Chủ trích từ Hổ quái Tiên đề thuộc nhóm ${menhCungName}.`);
  }
  if (chanhDang) {
    chiTietNguyenLy.push(`Dạng Chánh quái Tiên đề: ${chanhDang}.`);
  }
  if (firstKt?.chu_su_name) {
    chiTietNguyenLy.push(`Chủ sự ở chặng đầu: ${firstKt.chu_su_name}.`);
  }
  chiTietNguyenLy.push("Nên đối chiếu thêm mục tỷ lệ nền 192 trạng thái gieo tay để đọc các lĩnh vực như đặc tính cấu trúc cổ pháp.");

  return {
    tieuDe: chanhName ? `Liên Hoa trong 10 giây — ${chanhName}` : "Liên Hoa trong 10 giây",
    tomTat10s: summaryParts.join(" ") || "Bản Quái Kiện liên hoàn giúp quan sát nhịp chuyển giữa các chặng không thời sự.",
    goiYHanhDong: taRefImagery.value?.cam_lai
      ? `${taRefImagery.value.cam_lai} Đọc tiếp từng không thời sự bên dưới để thấy mạch chuyển.`
      : "Đọc lần lượt từng không thời sự từ Tiên đề tới cuối chuỗi để nắm nhịp chuyển chủ sự.",
    nguyenLy: "Liên Hoa Độn Pháp lấy hai con số tâm ý (tay Phải và tay Trái) trên Tiên Thiên Bát Quái, mở rộng thành chuỗi Không thời sự gồm Chánh, Hổ và Biến quái.",
    chiTietNguyenLy,
    nguonList: LIEN_HOA_NGUON_LIST,
  };
});
</script>

<template>
  <section class="panel lh-panel">
    <div class="panel-title">
      <span>Liên Hoa Độn Pháp — gieo quẻ bằng 2 số tâm ý</span>
      <small>{{ data?.khong_thoi_count ? `${data.khong_thoi_count} không thời sự` : "Gieo 2 số tâm ý" }}</small>
    </div>

    <p class="lh-note">
      Nhập 2 con số từ tay <b>Phải</b> và tay <b>Trái</b> (rút chân hương, đếm lá, hoặc viết 10 số rồi bốc).
      Hệ thống tự sinh <b>Bản Quái Kiện</b> với 5, 9 hoặc 13 <b>Không thời sự</b> liên hoàn —
      mỗi không thời chứa Chánh + Hổ + Biến quái + 6 nhãn lục thân.
      <br />
      Khác Mai Hoa Niên-Nguyệt-Nhật-Thời (tự động theo giờ), Liên Hoa cần bạn chủ động đưa số tâm ý.
    </p>

    <LienHoaOnboardingDrawer />

    <div class="lh-form">
      <label>
        <span>Số tay Phải (P)</span>
        <input v-model="inputP" type="number" min="1" placeholder="1–99 hoặc lớn hơn" />
      </label>
      <label>
        <span>Số tay Trái (T)</span>
        <input v-model="inputT" type="number" min="1" placeholder="1–99 hoặc lớn hơn" />
      </label>
      <label>
        <span>Giới tính người cầu sự</span>
        <select v-model="inputGender">
          <option value="nam">Nam</option>
          <option value="nữ">Nữ</option>
        </select>
      </label>
      <label class="full">
        <span>Câu hỏi / sự việc đang mưu cầu (tuỳ chọn)</span>
        <input v-model="inputQuestion" type="text" placeholder="vd: Có nên mở quán cà phê?" />
      </label>
      <div class="lh-actions">
        <button class="apply-btn" @click="gieo" :disabled="loading">
          {{ loading ? "Đang luận..." : "Gieo quẻ" }}
        </button>
        <button class="secondary-btn" @click="randomGieo" type="button" :disabled="loading">
          🎲 Số ngẫu nhiên
        </button>
        <button v-if="hasLienHoaCopyText" class="secondary-btn" @click="copyLienHoaSummary" type="button" data-test="lh-copy-btn">
          Sao chép quẻ Liên Hoa
        </button>
        <button v-if="data" class="secondary-btn" @click="resetForm" type="button">
          ✕ Gieo lại
        </button>
        <span v-if="copyStatus" class="lh-copy-status" role="status" aria-live="polite" data-test="lh-copy-status">{{ copyStatus }}</span>
      </div>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <div class="lh-summary">
        <div class="sum-cell sum-cell-with-image">
          <HexagramImage
            :king-wen="data.khong_thoi[0].chanh.king_wen_index"
            :size="46"
            :title="`Quẻ ${data.khong_thoi[0].chanh.king_wen_index} ${data.khong_thoi[0].chanh.name_vi}`"
          />
          <div>
            <span>Quẻ Tiên đề</span>
            <strong>{{ data.khong_thoi[0].chanh.name_vi }}</strong>
            <small>quẻ {{ data.khong_thoi[0].chanh.king_wen_index }} · {{ data.khong_thoi[0].upper_num }}/{{ data.khong_thoi[0].lower_num }} hào {{ data.khong_thoi[0].hao }}</small>
          </div>
        </div>
        <div class="sum-cell">
          <span>Quẻ Chủ tiên đề</span>
          <strong>{{ data.ta_reference_trigram }} <em>({{ data.ta_reference_element }})</em></strong>
        </div>
        <div class="sum-cell">
          <span>Số đợt độn</span>
          <strong>{{ data.dot_count }} đợt</strong>
          <small>{{ data.khong_thoi_count }} không thời sự</small>
        </div>
        <div class="sum-cell">
          <span>Hoàn thành</span>
          <strong :style="{ color: data.completed ? 'var(--read-green)' : 'var(--read-vermilion-text)' }">
            {{ data.completed ? "✓ Quẻ Chủ giành lại chủ sự" : "✗ Chưa hoàn thành" }}
          </strong>
        </div>
      </div>

      <TruyXuat3LopDrawer
        v-if="lienHoaDrawer"
        class="lh-tx3l"
        data-test="lien-hoa-tx3l-drawer"
        :tieu-de="lienHoaDrawer.tieuDe"
        :tom-tat10s="lienHoaDrawer.tomTat10s"
        :goi-y-hanh-dong="lienHoaDrawer.goiYHanhDong"
        :nguyen-ly="lienHoaDrawer.nguyenLy"
        :chi-tiet-nguyen-ly="lienHoaDrawer.chiTietNguyenLy"
        :nguon-list="lienHoaDrawer.nguonList"
      />

      <div v-if="taRefImagery" class="lh-dual-imagery" data-test="lien-hoa-dual-imagery">
        <p class="lh-dual-kicker">Hình ảnh dễ liên tưởng · Quẻ {{ taRefImagery.ten }} ({{ taRefImagery.nhan }})</p>
        <div class="lh-dual-grid">
          <p><strong>Thiên nhiên:</strong> {{ taRefImagery.thien_nhien }}</p>
          <p><strong>Đời sống 2027:</strong> {{ taRefImagery.doi_song_2027 }}</p>
        </div>
        <p class="lh-dual-lai"><strong>Cách giữ nhịp:</strong> {{ taRefImagery.cam_lai }}</p>
      </div>

      <RefBlock kind="note">{{ data.note }}</RefBlock>

      <details v-if="batTuCross" class="lh-base-rate-drawer" data-tier="3" data-test="lien-hoa-bat-tu-cross">
        <summary>Đối chiếu chéo với Bát Tự hồ sơ đang mở</summary>
        <div class="lh-base-rate-note" data-test="lien-hoa-bat-tu-cross-body">
          <p v-if="batTuCross.dai_van_cross?.ta_vs_dung_than?.summary_vi">
            <b>Quẻ Chủ × hành cân bằng gốc:</b>
            {{ batTuCross.dai_van_cross.ta_vs_dung_than.summary_vi }}
            <template v-if="batTuCross.dai_van_cross.ta_vs_dung_than.rationale_vi && batTuCross.dai_van_cross.ta_vs_dung_than.rationale_vi !== batTuCross.dai_van_cross.ta_vs_dung_than.summary_vi">
              {{ batTuCross.dai_van_cross.ta_vs_dung_than.rationale_vi }}
            </template>
          </p>
          <p v-if="batTuCross.dai_van_cross?.current_dai_van">
            <b>Chặng 10 năm hiện tại ({{ batTuCross.dai_van_cross.current_dai_van.stem }} {{ batTuCross.dai_van_cross.current_dai_van.branch }}<template v-if="batTuCross.dai_van_cross.current_dai_van.start_age != null && batTuCross.dai_van_cross.current_dai_van.end_age != null">, {{ batTuCross.dai_van_cross.current_dai_van.start_age }}–{{ batTuCross.dai_van_cross.current_dai_van.end_age }} tuổi</template>):</b>
            {{ batTuCross.dai_van_cross.current_dai_van.ta_vs_stem?.summary_vi }}
            {{ batTuCross.dai_van_cross.current_dai_van.ta_vs_branch?.summary_vi }}
          </p>
          <p v-if="crossCautionPlain">
            <b>Xung / Hình / Hại ngày–giờ gieo:</b> {{ crossCautionPlain }}
          </p>
          <ul v-if="batTuCross.branch_interactions?.items?.length">
            <li v-for="(it, idx) in batTuCross.branch_interactions.items" :key="`${it.natal_position}-${it.cast_position}-${it.kind}-${idx}`">
              {{ it.natal_position_vi }} ({{ it.natal_branch }}) ↔ {{ it.cast_position }} ({{ it.cast_branch }}):
              <strong>{{ INTERACTION_LABEL[it.kind] || it.kind }}</strong>
            </li>
          </ul>
          <p v-if="batTuCross.branch_interactions?.khong_vong?.note_vi">
            <b>Không Vong ngày gieo:</b> {{ batTuCross.branch_interactions.khong_vong.note_vi }}
          </p>
          <p v-if="batTuCross.branch_interactions?.day_pillar_shift_note">
            <b>Ranh giờ Tý:</b> {{ batTuCross.branch_interactions.day_pillar_shift_note }}
          </p>
          <p v-if="batTuCross.framing_note_vi"><em>{{ batTuCross.framing_note_vi }}</em></p>
        </div>
      </details>

      <h5>Phân bố chủ sự</h5>
      <div class="chu-su-bar">
        <div v-for="(count, key) in summaryByLucThan" :key="key"
          v-show="count > 0"
          class="chu-su-chip"
          :style="{ borderColor: LUC_THAN_COLOR[key], color: LUC_THAN_COLOR[key] }">
          {{ LUC_THAN_LABEL[key] }}: <b>{{ count }}</b>
        </div>
      </div>

      <template v-if="data.luan_su">
        <h5>Luận sự — dịch quẻ theo sách Liên Hoa Độn Pháp</h5>
        <div class="luan-su-summary">
          <div class="luan-banner">
            <span class="banner-icon">✦</span>
            <p>{{ data.luan_su.composed_summary }}</p>
          </div>
          <div class="luan-meta">
            <div class="luan-cell">
              <span>Mệnh cung Quẻ Chủ (Hổ quái Tiên đề)</span>
              <strong :style="{ color: LUC_THAN_COLOR[data.luan_su.menh_cung_lt] }">
                {{ data.luan_su.menh_cung_lt_name }}
              </strong>
            </div>
            <div class="luan-cell">
              <span>Dạng Chánh quái Tiên đề</span>
              <strong>{{ formatChanhDang(data.luan_su.chanh_dang_tien_de) }}</strong>
            </div>
          </div>
        </div>

        <details class="lh-base-rate-drawer" data-tier="3" data-test="lien-hoa-base-rate-drawer">
          <summary>Lưu ý tỷ lệ nền cấu trúc (192 trạng thái gieo tay)</summary>
          <p class="lh-base-rate-note" data-test="lien-hoa-base-rate-note">
            <b>Lưu ý tỷ lệ nền cấu trúc (192 trạng thái gieo tay):</b> phép trích <em>Mệnh cung</em> từ <em>Hổ quái</em> tạo thiên lệch
            <code>6,20×</code> (Thê Tài + Quan Quỷ chiếm <code>64,58%</code>, Phụ Mẫu + Tử Tôn chỉ <code>10,42%</code>),
            và phân bố 10 lĩnh vực dưới đây <strong>giống hệt ở cả nam và nữ</strong> — riêng Hôn nhân gắn
            <em>“Bất thành / bất thường”</em> ở <code>101/192 (52,60%)</code>, Con cái gắn
            <em>“Hiếm con / muộn con”</em> ở <code>62/192 (32,29%)</code>, Học vấn gắn
            <em>“Học vấn hạn chế”</em> ở <code>62/192 (32,29%)</code>, Sức khỏe gắn
            <em>“Bệnh nặng, ít cơ may”</em> ở <code>28/192 (14,58%)</code>. Đây là đặc tính hình học của cổ pháp
            để tham khảo, không phải kết luận định mệnh cá nhân.
          </p>
        </details>

        <div class="domain-grid">
          <div v-for="reading in data.luan_su.domain_readings" :key="reading.domain"
            class="domain-card" :data-domain="reading.domain">
            <div class="domain-head">
              <span class="domain-icon">{{ DOMAIN_ICON[reading.domain] || "•" }}</span>
              <h6>{{ reading.domain_vi }}</h6>
            </div>
            <div class="domain-verdict">{{ reading.verdict }}</div>
            <p class="domain-explain">{{ reading.explanation }}</p>
            <ul v-if="reading.evidence?.length" class="domain-evidence">
              <li v-for="(e, i) in reading.evidence" :key="i">{{ e }}</li>
            </ul>
          </div>
        </div>

        <!-- Deeper extra domains -->
        <template v-if="data.luan_su_deeper">
          <h5 class="deeper-h">Luận sự mở rộng — 4 lĩnh vực bổ sung</h5>
          <div class="domain-grid">
            <div v-for="reading in data.luan_su_deeper.extra_domain_readings" :key="reading.domain"
              class="domain-card" :data-domain="reading.domain">
              <div class="domain-head">
                <span class="domain-icon">{{ DOMAIN_ICON_EXTRA[reading.domain] || "•" }}</span>
                <h6>{{ reading.domain_vi }}</h6>
              </div>
              <div class="domain-verdict">{{ reading.verdict }}</div>
              <p class="domain-explain">{{ reading.explanation }}</p>
              <ul v-if="reading.evidence?.length" class="domain-evidence">
                <li v-for="(e, i) in reading.evidence" :key="i">{{ e }}</li>
              </ul>
            </div>
          </div>

          <h5 class="deeper-h">Tổng kết luận</h5>
          <article class="synthesis-card">
            <p v-for="(para, i) in synthesisParagraphs" :key="i" class="synthesis-p">{{ para }}</p>
          </article>
        </template>
      </template>

      <h5>Bản Quái Kiện — {{ data.khong_thoi.length }} không thời sự</h5>
      <ul class="kt-list">
        <li v-for="(kt, idx) in data.khong_thoi" :key="kt.index"
          :class="['kt-card', { expanded: expandedIdx === idx, tien_de: idx === 0 }]"
          @click="expandedIdx = expandedIdx === idx ? null : idx">
          <div class="kt-head">
            <span class="kt-index">{{ kt.label }}</span>
            <span class="kt-coords">
              <code>{{ kt.upper_num }}/{{ kt.lower_num }}</code> hào <b>{{ kt.hao }}</b>
            </span>
            <span class="kt-chanh">
              <HexagramImage :king-wen="kt.chanh.king_wen_index" :size="22" />
              <b>Chánh:</b>
              <a
                class="hex-link"
                href="#"
                @click.stop.prevent="openHexagram(kt.chanh.king_wen_index)"
                title="Mở chi tiết quẻ"
              >
                {{ kt.chanh.name_vi }}
                <small>(quẻ {{ kt.chanh.king_wen_index }})</small>
              </a>
            </span>
            <span class="kt-chu-su" :style="{ background: `color-mix(in srgb, ${LUC_THAN_COLOR[kt.chu_su]} 10%, var(--read-surface))`, color: LUC_THAN_COLOR[kt.chu_su] }">
              Chủ sự: {{ kt.chu_su_name }}
            </span>
          </div>

          <div v-if="expandedIdx === idx" class="kt-detail">
            <div class="three-quai">
              <div class="quai-block clickable" @click.stop="openHexagram(kt.chanh.king_wen_index)" title="Mở chi tiết quẻ">
                <h6>Chánh quái</h6>
                <HexagramImage :king-wen="kt.chanh.king_wen_index" :size="36" />
                <div class="quai-name">{{ kt.chanh.name_vi }}</div>
                <div class="quai-binary">{{ kt.chanh.binary }}</div>
                <div class="quai-trigrams">
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[0].element] }">
                    <b>thượng</b> {{ kt.tagged[0].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[0].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[0].luc_than] || kt.tagged[0].luc_than }}]</em>
                  </span>
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[1].element] }">
                    <b>hạ</b> {{ kt.tagged[1].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[1].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[1].luc_than] || kt.tagged[1].luc_than }}]</em>
                  </span>
                </div>
              </div>

              <div class="quai-block menh clickable" @click.stop="openHexagram(kt.ho.king_wen_index)" title="Mở chi tiết quẻ">
                <h6>Hổ quái (Mệnh cung)</h6>
                <HexagramImage :king-wen="kt.ho.king_wen_index" :size="36" />
                <div class="quai-name">{{ kt.ho.name_vi }}</div>
                <div class="quai-binary">{{ kt.ho.binary }}</div>
                <div class="quai-trigrams">
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[2].element] }">
                    <b>thượng</b> {{ kt.tagged[2].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[2].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[2].luc_than] || kt.tagged[2].luc_than }}]</em>
                  </span>
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[3].element] }">
                    <b>hạ</b> {{ kt.tagged[3].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[3].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[3].luc_than] || kt.tagged[3].luc_than }}]</em>
                  </span>
                </div>
                <div class="menh-tag">★ Mệnh cung Quẻ Chủ ở {{ kt.menh_cung_side === 'upper' ? 'thượng' : 'hạ' }}</div>
              </div>

              <div class="quai-block clickable" @click.stop="openHexagram(kt.bien.king_wen_index)" title="Mở chi tiết quẻ">
                <h6>Biến quái</h6>
                <HexagramImage :king-wen="kt.bien.king_wen_index" :size="36" />
                <div class="quai-name">{{ kt.bien.name_vi }}</div>
                <div class="quai-binary">{{ kt.bien.binary }}</div>
                <div class="quai-trigrams">
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[4].element] }">
                    <b>thượng</b> {{ kt.tagged[4].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[4].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[4].luc_than] || kt.tagged[4].luc_than }}]</em>
                  </span>
                  <span :style="{ color: ELEMENT_COLOR[kt.tagged[5].element] }">
                    <b>hạ</b> {{ kt.tagged[5].trigram }}
                    <em :style="{ color: LUC_THAN_COLOR[kt.tagged[5].luc_than] }">[{{ LUC_THAN_SHORT[kt.tagged[5].luc_than] || kt.tagged[5].luc_than }}]</em>
                  </span>
                </div>
              </div>
            </div>

            <div class="kt-meta">
              <span><b>Quẻ Chủ không–thời này:</b> {{ kt.ta_trigram }}</span>
              <span><b>Quẻ Ứng không–thời này:</b> {{ kt.su_trigram }}</span>
              <span><b>Quẻ động:</b> {{ kt.su_side === 'upper' ? 'thượng' : 'hạ' }}</span>
            </div>

            <div v-if="kt_narrative_by_index[kt.index]" class="kt-narrative">
              <div class="kt-narrative-role">
                <span class="kt-narrative-icon">⌛</span>
                <span><b>Vai trò:</b> {{ kt_narrative_by_index[kt.index].role_in_sequence }}</span>
              </div>
              <p class="kt-narrative-phase">{{ kt_narrative_by_index[kt.index].phase_meaning }}</p>
              <p class="kt-narrative-trans" v-if="kt_narrative_by_index[kt.index].transition_to_next">
                <em>→ {{ kt_narrative_by_index[kt.index].transition_to_next }}</em>
              </p>
            </div>
          </div>
        </li>
      </ul>

      <RefBlock kind="cite">{{ data.source_ref }}</RefBlock>
    </template>

    <HexagramDetailModal
      v-if="openSlug"
      :slug="openSlug"
      @close="closeHexagram"
    />

    <div class="lh-pdf-box" aria-label="Ấn phẩm PDF thực chứng Lục Hào, Mai Hoa và Liên Hoa">
      <span class="lh-pdf-label">Ấn phẩm nghiên cứu mở (4 chuyên khảo · 7 trang A4):</span>
      <a
        class="lh-pdf-link"
        href="/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Lục Hào · Mai Hoa · Liên Hoa Thực Chứng v1.0</a>
    </div>
  </section>
</template>

<style scoped>
.lh-panel { display: flex; flex-direction: column; gap: 14px; }
.lh-tx3l { margin: 0; }

.lh-note {
  font-size: 13px; color: var(--read-text-soft, var(--read-text-soft));
  border-left: 3px solid var(--read-han, #e8c95a);
  padding-left: 12px; margin: 0; line-height: 1.6;
}
.lh-note b { color: var(--read-heading, #f5e6b1); }

.lh-dual-imagery {
  margin: 0;
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.lh-dual-imagery .lh-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.lh-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 16px;
}
.lh-dual-imagery p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.lh-dual-imagery .lh-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.lh-base-rate-drawer {
  margin: 0;
}
.lh-base-rate-drawer > summary {
  cursor: pointer;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--read-text-dim);
  padding: 4px 0;
}
.lh-base-rate-drawer > .lh-base-rate-note {
  margin-top: 6px;
}
.lh-base-rate-note {
  margin: 0;
  padding: 9px 12px;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text-soft);
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-border-strong);
  border-radius: 6px;
}
.lh-base-rate-note b,
.lh-base-rate-note strong { color: var(--read-heading); }
.lh-base-rate-note code {
  padding: 0 4px;
  border-radius: 3px;
  background: var(--read-cite-bg);
  color: var(--read-text);
  font-size: 12px;
}

.lh-form {
  display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px;
  background: var(--read-overlay-subtle); padding: 12px; border-radius: 8px;
  border: 1px solid var(--read-border);
}
.lh-form .full { grid-column: 1 / -1; }
.lh-form label { display: flex; flex-direction: column; gap: 4px; }
.lh-form label span {
  font-size: 11px; color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;
}
.lh-actions {
  grid-column: 1 / -1;
  display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
}
.lh-copy-status {
  font-size: 0.84rem;
  color: var(--read-text-dim);
}

.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong, rgba(232,201,90,0.5));
  color: var(--read-han, #e8c95a); padding: 9px 18px; border-radius: 7px;
  font-size: 14px; font-weight: 700; cursor: pointer;
}
.apply-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.secondary-btn {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border-strong);
  color: var(--read-text-soft, var(--read-text-soft)); padding: 7px 14px;
  border-radius: 6px; font-size: 13px; cursor: pointer;
}

.lh-summary {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong, rgba(232,201,90,0.3));
  padding: 12px; border-radius: 8px;
}
.sum-cell { display: flex; flex-direction: column; gap: 2px; }
.sum-cell-with-image { flex-direction: row; align-items: center; gap: 10px; }
.sum-cell-with-image > div { display: flex; flex-direction: column; gap: 2px; }
.sum-cell span:first-child {
  font-size: 10px; color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;
}
.sum-cell strong { font-size: 16px; color: var(--read-heading, #f5e6b1); }
.sum-cell small { font-size: 11px; color: var(--read-text-dim, var(--read-text-dim)); }
.sum-cell strong em { font-style: normal; font-size: 13px; color: var(--read-text-dim, var(--read-text-dim)); }

h5 {
  margin: 6px 0 0 0; font-size: 12px;
  color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.6px; font-weight: 700;
}

.chu-su-bar { display: flex; gap: 6px; flex-wrap: wrap; }
.chu-su-chip {
  padding: 4px 10px; border-radius: 4px;
  border: 1px solid; background: var(--read-overlay-subtle);
  font-size: 12px; font-weight: 600;
}

.kt-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; }

.kt-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 7px; padding: 9px 12px; cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}
.kt-card:hover { background: var(--read-overlay-hover); }
.kt-card.tien_de {
  border-color: var(--read-border-strong, rgba(232,201,90,0.35));
  background: var(--read-cite-bg);
}
.kt-card.expanded { background: var(--read-cite-bg); }

.kt-head {
  display: grid; grid-template-columns: 90px 110px 1fr 160px;
  gap: 10px; align-items: center; font-size: 13px;
}
.kt-index { color: var(--read-han, #e8c95a); font-weight: 700; font-size: 12px; }
.kt-coords code {
  background: var(--read-overlay-subtle); padding: 1px 6px; border-radius: 3px;
  font-size: 12px; color: var(--read-text-soft, var(--read-text-soft));
}
.kt-coords b { color: var(--read-heading, #f5e6b1); }
.kt-chanh { color: var(--read-text); display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.hex-link {
  color: var(--read-jade, var(--read-jade-soft));
  text-decoration: none;
  border-bottom: 1px dashed var(--read-border-strong);
  cursor: pointer;
  transition: color 0.12s, border-color 0.12s;
}
.hex-link:hover {
  color: var(--read-han, #e8c95a);
  border-bottom-color: var(--read-border-strong);
}
.kt-chanh b { color: var(--read-text-dim, var(--read-text-dim)); font-weight: 500; }
.kt-chanh small { color: var(--read-text-dim, var(--read-text-dim)); font-size: 11px; }
.kt-chu-su {
  padding: 3px 10px; border-radius: 4px; font-size: 12px; font-weight: 700;
  text-align: center;
}

.kt-detail {
  margin-top: 10px; padding-top: 10px;
  border-top: 1px solid var(--read-border);
  display: flex; flex-direction: column; gap: 10px;
}

.three-quai {
  display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px;
}

.quai-block {
  background: var(--read-surface); padding: 10px;
  border: 1px solid var(--read-border);
  border-radius: 6px; display: flex; flex-direction: column; gap: 4px;
}
.quai-block.menh {
  border-color: var(--read-border-strong, rgba(232,201,90,0.35));
  background: linear-gradient(var(--read-cite-bg), var(--read-cite-bg)), var(--read-surface);
}
.quai-block.clickable { cursor: pointer; transition: background 0.15s, transform 0.12s; }
.quai-block.clickable:hover {
  background: linear-gradient(var(--read-note-bg), var(--read-note-bg)), var(--read-surface);
  border-color: var(--read-border-strong);
  transform: translateY(-1px);
}
.quai-block.menh.clickable:hover {
  background: linear-gradient(var(--read-cite-bg), var(--read-cite-bg)), var(--read-surface);
}
.quai-block h6 {
  margin: 0; font-size: 11px;
  color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 700;
}
.quai-block .hexagram-image { align-self: center; margin: 2px 0; }
.quai-name {
  font-size: 16px; font-weight: 700; color: var(--read-heading, #f5e6b1);
}
.quai-binary {
  font-family: ui-monospace, monospace; font-size: 13px;
  color: var(--read-text-dim, var(--read-text-dim));
}
.quai-trigrams { display: flex; flex-direction: column; gap: 2px; font-size: 12px; }
.quai-trigrams b { color: var(--read-text-dim, var(--read-text-dim)); font-weight: 500; }
.quai-trigrams em { font-style: normal; font-weight: 700; margin-left: 3px; }
.menh-tag {
  font-size: 10px; color: var(--read-han, #e8c95a);
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 700;
  margin-top: 4px;
}

.kt-meta {
  display: flex; gap: 16px; flex-wrap: wrap;
  font-size: 12px; color: var(--read-text-soft, var(--read-text-soft));
}
.kt-meta b { color: var(--read-text-dim, var(--read-text-dim)); font-weight: 500; }

.luan-su-summary {
  display: flex; flex-direction: column; gap: 10px;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border-strong);
  padding: 14px; border-radius: 8px;
}
.luan-banner {
  display: flex; gap: 12px; align-items: flex-start;
}
.banner-icon {
  font-size: 20px; color: var(--read-jade, var(--read-jade-soft));
  line-height: 1; padding-top: 2px;
}
.luan-banner p {
  margin: 0; font-size: 14px; line-height: 1.55;
  color: var(--read-text);
}
.luan-meta {
  display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
  padding-top: 8px;
  border-top: 1px dashed var(--read-border-strong);
}
.luan-cell { display: flex; flex-direction: column; gap: 3px; }
.luan-cell span {
  font-size: 10px; color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600;
}
.luan-cell strong { font-size: 16px; font-weight: 700; }

.deeper-h {
  margin: 18px 0 6px 0;
  font-size: 12px;
  color: var(--read-jade, var(--read-jade-soft));
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
  border-bottom: 1px dashed var(--read-border-strong);
  padding-bottom: 4px;
}

.synthesis-card {
  background: linear-gradient(180deg, var(--read-note-bg) 0%, var(--read-cite-bg) 100%);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  padding: 16px 18px;
}
.synthesis-p {
  margin: 0 0 10px 0;
  font-size: 13.5px;
  line-height: 1.65;
  color: var(--read-text);
}
.synthesis-p:last-child { margin-bottom: 0; }
.synthesis-p:first-child { color: var(--read-heading, #f5e6b1); font-weight: 500; }
.synthesis-p:last-child {
  border-left: 3px solid var(--read-jade);
  padding-left: 12px;
  color: var(--read-green);
}

.kt-narrative {
  margin-top: 8px;
  padding: 9px 12px;
  background: linear-gradient(var(--read-note-bg), var(--read-note-bg)), var(--read-surface);
  border-left: 3px solid var(--read-jade);
  border-radius: 0 5px 5px 0;
}
.kt-narrative-role {
  display: flex;
  gap: 8px;
  align-items: baseline;
  font-size: 12px;
  color: var(--read-text-soft, var(--read-text-soft));
}
.kt-narrative-role b { color: var(--read-text-dim, var(--read-text-dim)); font-weight: 500; }
.kt-narrative-icon { font-size: 13px; }
.kt-narrative-phase {
  margin: 4px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text);
}
.kt-narrative-trans {
  margin: 3px 0 0 0;
  font-size: 11.5px;
  color: var(--read-green);
}
.kt-narrative-trans em { font-style: italic; }

.domain-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 10px;
}
.domain-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 8px; padding: 12px;
  display: flex; flex-direction: column; gap: 6px;
}
.domain-card[data-domain="marriage"] { border-left: 3px solid var(--read-vermilion); }
.domain-card[data-domain="wealth"]   { border-left: 3px solid var(--read-border-strong); }
.domain-card[data-domain="house"]    { border-left: 3px solid var(--read-border-strong); }
.domain-card[data-domain="health"]   { border-left: 3px solid var(--read-jade); }
.domain-card[data-domain="travel"]   { border-left: 3px solid var(--read-jade); }
.domain-card[data-domain="life_arc"] { border-left: 3px solid var(--read-border-strong); }
.domain-card[data-domain="children"] { border-left: 3px solid var(--read-border-strong); }
.domain-card[data-domain="study"]    { border-left: 3px solid var(--read-jade); }
.domain-card[data-domain="lawsuit"]  { border-left: 3px solid var(--read-vermilion); }
.domain-card[data-domain="career"]   { border-left: 3px solid var(--read-border-strong); }
.domain-head { display: flex; align-items: center; gap: 8px; }
.domain-icon { font-size: 16px; }
.domain-head h6 {
  margin: 0; font-size: 12px;
  color: var(--read-text-dim, var(--read-text-dim));
  text-transform: uppercase; letter-spacing: 0.5px; font-weight: 700;
}
.domain-verdict {
  font-size: 15px; font-weight: 700;
  color: var(--read-heading, #f5e6b1);
}
.domain-explain {
  margin: 0; font-size: 13px; line-height: 1.5;
  color: var(--read-text-soft, var(--read-text-soft));
}
.domain-evidence {
  list-style: none; margin: 4px 0 0 0; padding: 6px 10px;
  background: var(--read-overlay-subtle); border-radius: 4px;
  display: flex; flex-direction: column; gap: 2px;
}
.domain-evidence li {
  font-size: 11px; color: var(--read-text-dim, var(--read-text-dim));
  line-height: 1.45;
}
.domain-evidence li::before { content: "› "; color: var(--read-jade, var(--read-jade-soft)); }

@media (max-width: 640px) {
  .lh-form { grid-template-columns: 1fr; }
  .lh-form input,
  .lh-form select {
    width: 100%;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
  .lh-actions .apply-btn,
  .lh-actions .secondary-btn {
    min-height: 44px;
  }
  .kt-head {
    grid-template-columns: auto minmax(0, 1fr);
    gap: 6px 8px;
  }
  .kt-chanh {
    grid-column: 1 / -1;
    min-width: 0;
    overflow-wrap: anywhere;
  }
  .kt-chu-su {
    grid-column: 1 / -1;
    justify-self: start;
    max-width: 100%;
    box-sizing: border-box;
  }
}
.lh-pdf-box {
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.lh-pdf-label { color: var(--read-text-dim); font-size: 0.82rem; }
.lh-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
