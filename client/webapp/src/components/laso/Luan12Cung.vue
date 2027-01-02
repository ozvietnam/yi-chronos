<script setup>
/** Luận mười hai cung (3 tầng đời thường — decisions/0052): Tầng 1 thuần đời thường mở sẵn, Tầng 2 nền năng lượng & giải thích sâu mặc định đóng, Tầng 3 nguyên văn sách cổ & thư viện mặc định đóng. */
import { isRef, ref } from "vue";
import { hoiTheoNguoi, khoaNguoi, useTheoLaSo } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, interpretation: { type: Object, default: null } });
const emit = defineEmits(["mo-thu-vien", "mo-phu"]);

const expandedPalace = ref(null);
const { ketQua: cungReading } = useTheoLaSo(() => props.laSo, async () => {
  const pk = khoaNguoi();
  if (!pk) return null;
  const r = await fetch(`/api/tu-vi/analyze/${encodeURIComponent(pk)}/cung_reading`);
  if (pk !== khoaNguoi()) return null;
  let raw = null;
  if (r.ok) {
    try { raw = await r.json(); } catch { raw = null; }
  }
  const luu = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
  if (pk !== khoaNguoi()) return null;
  if (luu?.status === "ok") return luu;
  const postRes = await hoiTheoNguoi("/api/tu-vi/analyze/cung_reading");
  return pk !== khoaNguoi() ? null : postRes;
});

const CHU_DE_DOI_THUONG = {
  "Mệnh": "tính cách gốc và cách bạn tự ra quyết định",
  "Phụ Mẫu": "cha mẹ, bề trên và chuyện học hành giấy tờ",
  "Phúc Đức": "nếp nghĩ, giấc ngủ và sự an yên trong lòng",
  "Điền Trạch": "nhà cửa, nơi nghỉ ngơi và tích lũy lâu dài",
  "Quan Lộc": "công việc, vai trò và đường nghề bền vững",
  "Cộng sự": "bạn bè, đồng nghiệp và người cùng làm",
  "Thiên Di": "việc đi xa, ra ngoài và gặp gỡ người mới",
  "Tật Ách": "thân thể, nhịp sinh hoạt và chăm sóc sức khỏe",
  "Tài Bạch": "cách kiếm tiền, chi tiêu và giữ tiền",
  "Tử Tức": "con cái và điều bạn muốn trao lại",
  "Phu Thê": "người đồng hành và chuyện gắn bó lứa đôi",
  "Huynh Đệ": "anh chị em và người ngang vai quanh mình",
};

const CAU_HOI_TU_SOI = {
  "Mệnh": "Khi tự quyết việc lớn, mình thường lắng nghe điều gì trước tiên?",
  "Phụ Mẫu": "Điều gì mình vẫn làm theo ý bề trên mà chưa từng hỏi lại bản thân?",
  "Phúc Đức": "Lúc rảnh rỗi không phải lo cho ai, lòng mình yên hay bồn chồn?",
  "Điền Trạch": "Nơi mình đang sống giúp mình hồi sức hay khiến mình thêm mỏi?",
  "Quan Lộc": "Phần việc nào cho mình hứng thú bền lâu, phần nào đang bào sức?",
  "Cộng sự": "Ai ở bên khiến mình thấy nhẹ lòng và rõ ràng trong công việc?",
  "Thiên Di": "Khi rời khỏi chỗ quen, cách mình cư xử thay đổi ra sao?",
  "Tật Ách": "Lần gần nhất cơ thể báo mệt, mình đã chịu nghỉ đúng lúc chưa?",
  "Tài Bạch": "Khi có khoản tiền dư, điều đầu tiên mình nghĩ tới là gì?",
  "Tử Tức": "Mình mong người nhỏ nhớ điều gì nhất về cách mình ở bên?",
  "Phu Thê": "Điều mình cần nhất ở người bên cạnh, mình đã nói rõ bằng lời chưa?",
  "Huynh Đệ": "Trong nhóm người ngang vai, mình đang tự nhận vai nào từ lâu?",
};

const _TU_NGHE_CAM = /(miếu|vượng|hãm|tứ hóa|hóa khí|sát tinh|cát tinh|hung tinh|vô chính diệu|tam hợp|xung chiếu|bát chánh đạo|bắc đẩu|nam đẩu|thọ uẩn|tham sân si|đế tọa|bách quan|tử vi bôn ba|video để ngỏ|chẩn-nhân-dứt-đạo|kiêu thần|thực thần|dụng thần|phú quý khả kỳ|điếu thuốc|người yêu thì đá|thằng bạn|cung phúc đức|cái nghiệp)/i;

function hienTenCung(ten) {
  return String(ten ?? "").normalize("NFC").replace(/nô\s+bộc/gi, "Cộng sự");
}

function khoaCung(ten) {
  const clean = hienTenCung(ten).trim();
  return /^cộng\s+sự$/i.test(clean) ? "Cộng sự" : clean;
}

function cungDoc(ten) {
  const raw = isRef(cungReading) ? cungReading.value : cungReading;
  const ps = raw?.palaces;
  if (!ps || typeof ps !== "object") return null;
  if (typeof ten === "string" && Object.hasOwn(ps, ten)) return ps[ten];
  if (khoaCung(ten) === "Cộng sự") {
    for (const k of ["Cộng sự", "Cộng Sự", "Nô Bộc"]) {
      if (Object.hasOwn(ps, k)) return ps[k];
    }
  }
  return null;
}

function tomTatDoiThuong(r) {
  const key = khoaCung(r.palace_name);
  const chuDe = Object.hasOwn(CHU_DE_DOI_THUONG, key) ? CHU_DE_DOI_THUONG[key] : "đời sống hằng ngày của bạn";
  if (r.polarity_tag === "favorable") {
    return `Mảng ${chuDe} đang khá thuận nhịp — dễ phát huy sở trường khi giữ đều thói quen tốt.`;
  }
  if (r.polarity_tag === "challenging") {
    return `Mảng ${chuDe} là chỗ đòi hỏi nhiều kiên nhẫn — đi chậm, nói rõ và giữ nhịp nghỉ dễ nhẹ hơn.`;
  }
  if (r.polarity_tag === "mixed") {
    return `Mảng ${chuDe} có cả điểm tựa lẫn điểm căng xen kẽ — biết chọn ưu tiên thì mọi việc gọn gàng hơn.`;
  }
  return `Mảng ${chuDe} khá linh hoạt, thay đổi theo hoàn cảnh và những người bạn đồng hành.`;
}

function goiYHomNay(r) {
  if (r.polarity_tag === "challenging") {
    return "Hôm nay chọn đúng một điểm đang căng nhất và làm gọn một bước nhỏ, không ôm hết cùng lúc.";
  }
  if (r.polarity_tag === "favorable") {
    return "Hôm nay chia sẻ bớt kinh nghiệm hoặc giữ đều một thói quen lành mạnh đang mang lại kết quả tốt.";
  }
  return "Hôm nay viết ra một điều bạn muốn ưu tiên nhất trong mảng này để tránh phân tán sức lực.";
}

function tuSoiSach(r) {
  const goc = r.ngu_uan?.cau_hoi_tu_soi || "";
  if (goc && !_TU_NGHE_CAM.test(goc)) return goc;
  const key = khoaCung(r.palace_name);
  return Object.hasOwn(CAU_HOI_TU_SOI, key)
    ? CAU_HOI_TU_SOI[key]
    : "Điều gì trong mảng này đang cần bạn chậm lại lắng nghe?";
}

// Chỉ dùng bên trong Tầng 2 (mặc định đóng) — không hiển thị thô ở Tầng 1.
function nuDuongRa(nu) {
  if (!nu) return "";
  if (nu.duong_ra) return nu.duong_ra;
  if ((nu.can_de_phat_huy || []).length) return nu.can_de_phat_huy.join(" ");
  return "";
}

function coTang2(r) {
  return Boolean(
    r.main_reading
    || (r.ngu_hanh && r.ngu_hanh.length)
    || r.ngu_uan?.goc_tham
    || r.ngu_uan?.boi_canh
    || nuDuongRa(r.ngu_uan),
  );
}
</script>

<template>
  <!-- ── Interpretation — 12 cung readings (3 tầng đời thường) ── -->
  <template v-if="interpretation">
    <h4 class="section-h">
      Luận giải 12 cung
      <small class="interp-summary"
        :data-tag="interpretation.chart_summary.total_polarity_score >= 35 ? 'fav' :
                   interpretation.chart_summary.total_polarity_score <= 13 ? 'cha' : 'mid'">
        · {{ interpretation.chart_summary.verdict }}
      </small>
    </h4>
    <div class="interp-counts">
      <span class="ic favorable">⬆ Bối cảnh thuận: <b>{{ interpretation.chart_summary.favorable_palaces }}</b></span>
      <span class="ic mixed">⇆ Đan xen: <b>{{ interpretation.chart_summary.mixed_palaces }}</b></span>
      <span class="ic challenging">⬇ Bài khó: <b>{{ interpretation.chart_summary.challenging_palaces }}</b></span>
      <span class="ic empty">○ Bối cảnh mở: <b>{{ interpretation.chart_summary.empty_palaces }}</b></span>
    </div>
    <p v-if="interpretation.paradigm_note" class="interp-paradigm-note">{{ interpretation.paradigm_note }}</p>

    <ul class="interp-list">
      <li v-for="r in interpretation.palace_readings" :key="r.palace_name"
        class="interp-row" :class="`tag-${r.polarity_tag}`"
        @click="expandedPalace = expandedPalace === r.palace_name ? null : r.palace_name">
        <header>
          <strong>{{ hienTenCung(r.palace_name) }}</strong>
          <small>@ {{ r.branch }}</small>
          <span class="interp-verdict">{{ r.polarity_tag === 'favorable' ? '✓ Thuận đà'
            : r.polarity_tag === 'challenging' ? '⚒ Bài khó'
            : r.polarity_tag === 'mixed' ? '⇆ Đan xen'
            : '○ Mở' }}</span>
          <small class="interp-stars">{{ r.chinh_tinh.join(', ') || 'mảng linh hoạt' }}</small>
        </header>
        <!-- Tầng 1 (mở sẵn trên mọi dòng): 100% tiếng Việt đời thường -->
        <p class="interp-reading">{{ tomTatDoiThuong(r) }}</p>

        <!-- Tầng 1 mở rộng khi bấm cung -->
        <div v-if="expandedPalace === r.palace_name" class="ngu-uan-block l12-t1" @click.stop>
          <h6 class="nu-title">Hiểu mình trong mảng {{ hienTenCung(r.palace_name) }}</h6>
          <div class="nu-summary">
            <p class="nu-duongra">
              <span class="nu-lbl nu-lbl-out">Một việc nhỏ hôm nay</span>
              {{ goiYHomNay(r) }}
            </p>
            <p class="nu-khe">
              <span class="nu-lbl">Khe tỉnh thức</span>
              Trước khi phản ứng vội trong chuyện này, dừng một nhịp thở và tự hỏi: mình đang hành động vì thật sự cần hay vì thói quen cũ?
            </p>
          </div>
          <p class="nu-cauhoi">Tự soi: {{ tuSoiSach(r) }}</p>
        </div>

        <!-- Tầng 2 (mặc định đóng): giải thích sâu & nền năng lượng sao–cung -->
        <details v-if="expandedPalace === r.palace_name && coTang2(r)"
                 class="l12-tier l12-t2" @click.stop>
          <summary>Vì sao nền năng lượng vận hành như vậy?</summary>
          <div class="l12-tier-body">
            <p v-if="r.main_reading" class="l12-deep-main">{{ r.main_reading }}</p>
            <div v-if="r.ngu_uan?.goc_tham || r.ngu_uan?.boi_canh || nuDuongRa(r.ngu_uan)" class="nu-deep-box">
              <p v-if="r.ngu_uan?.goc_tham || r.ngu_uan?.boi_canh" class="nu-goctham">
                <span class="nu-lbl">Nếp quen gốc</span>
                {{ r.ngu_uan.goc_tham || r.ngu_uan.boi_canh }}
              </p>
              <p v-if="nuDuongRa(r.ngu_uan)" class="nu-duongra">
                <span class="nu-lbl nu-lbl-out">Hướng điều chỉnh sâu</span>
                {{ nuDuongRa(r.ngu_uan) }}
              </p>
            </div>
            <div v-if="r.ngu_hanh && r.ngu_hanh.length" class="ngu-hanh-block">
              <div v-for="nh in r.ngu_hanh" :key="nh.sao" class="nh-row">
                <div class="nh-badges">
                  <span class="nh-badge" :data-hanh="nh.hanh_sao">
                    {{ nh.sao }} · {{ nh.am_duong_sao }} {{ nh.hanh_sao }}<template v-if="nh.hanh_phu"> /{{ nh.hanh_phu }}</template>
                  </span>
                  <span class="nh-arrow">{{ nh.quan_he.arrow }}</span>
                  <span class="nh-badge" :data-hanh="nh.hanh_cung">
                    đất {{ nh.cung_chi }} · {{ nh.am_duong_cung }} {{ nh.hanh_cung }}
                  </span>
                  <span v-if="nh.hoa_khi" class="nh-hoakhi">khí gốc: {{ nh.hoa_khi }}</span>
                </div>
                <p class="nh-nhandinh">{{ nh.nhan_dinh }}</p>
                <p v-if="nh.ghi_chu_lech" class="nh-lech">⚖ {{ nh.ghi_chu_lech }}</p>
                <p v-if="nh.hoa_giai" class="nh-hoagiai">
                  🌿 Lối cân bằng — chế: <b :data-hanh="nh.hoa_giai.che">{{ nh.hoa_giai.che }}</b> ·
                  hóa (thông quan): <b :data-hanh="nh.hoa_giai.hoa">{{ nh.hoa_giai.hoa }}</b>.
                  <span class="nh-hg-mota">Thế khắc không bế tắc — để ý sao/cung mang hai hành này làm đòn bẩy cân bằng.</span>
                </p>
              </div>
            </div>
          </div>
        </details>

        <!-- Tầng 3 (mặc định đóng): Ngăn kéo học thuật & sách cổ -->
        <details v-if="expandedPalace === r.palace_name
                       && (r.ngu_uan
                           || cungDoc(r.palace_name)?.q1_passages?.length
                           || cungDoc(r.palace_name)?.q3_passages?.length)"
                 class="l12-tier l12-t3" @click.stop>
          <summary>📜 Xem nguyên văn sách cổ &amp; số trang</summary>
          <div class="l12-tier-body">
            <p v-if="r.ngu_uan?.sao_dinh_vi?.length" class="nu-more">
              Chân dung học thuật 8 lớp:
              <button
                v-for="sv in (r.ngu_uan.sao_dinh_vi || [])"
                :key="'lib' + sv.sao"
                type="button"
                class="nu-more-btn"
                @click.stop="emit('mo-thu-vien', sv.sao)"
              >📖 {{ sv.sao }}</button>
            </p>
            <p v-if="r.ngu_uan?.nhac_paradigm" class="nu-nhac">{{ r.ngu_uan.nhac_paradigm }}</p>
            <p v-if="cungDoc(r.palace_name)?.q1_passages?.length
                     || cungDoc(r.palace_name)?.q3_passages?.length"
               class="cung-lib-link">
              📚 Kiến thức gốc cung này (Phú Thái Vi · nghĩa sao×cung) —
              <button type="button" class="cung-lib-btn" @click="emit('mo-phu')">đọc trong Thư viện →</button>
            </p>
          </div>
        </details>
      </li>
    </ul>
  </template>
</template>

<style scoped>
/* ── Đại Vận strip ───────────────────────────────────────────────────── */
.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}

/* ── Interpretation list ─────────────────────────────────────────────── */
.interp-summary {
  font-weight: 400;
  font-size: 12px;
  letter-spacing: 0;
  text-transform: none;
  margin-left: 8px;
}
.interp-summary[data-tag="fav"] { color: var(--read-green); }
.interp-summary[data-tag="cha"] { color: var(--read-vermilion-text); }
.interp-summary[data-tag="mid"] { color: var(--read-text-dim); }

.interp-counts {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.ic {
  font-size: 12px;
  padding: 3px 9px;
  border-radius: 3px;
  background: var(--read-overlay-subtle);
}
.ic.favorable { color: var(--read-green); background: var(--read-note-bg); }
.ic.mixed { color: var(--read-han); background: var(--read-cite-bg); }
.ic.challenging { color: var(--read-vermilion-text); background: var(--read-vermilion-soft); }
.ic.empty { color: var(--read-text-dim); }
.ic b { font-weight: 700; }

.interp-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; }
.interp-row {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.15s var(--ease-out-quart);
}
.interp-row:hover { background: var(--read-overlay-hover); }
.interp-row.tag-favorable { border-left: 3px solid var(--read-jade); }
.interp-row.tag-mixed { border-left: 3px solid var(--read-rule); }
.interp-row.tag-challenging { border-left: 3px solid var(--read-vermilion); }
.interp-row.tag-empty { border-left: 3px solid var(--read-border-strong); }
.interp-row header {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.interp-row header strong {
  font-size: 13px;
  color: var(--read-heading);
}
.interp-row header small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.interp-verdict {
  font-size: 12px;
  padding: 1px 7px;
  border-radius: 2px;
  background: var(--read-overlay-subtle);
  color: var(--read-text-soft);
  font-weight: 600;
}
.tag-favorable .interp-verdict { color: var(--read-green); background: var(--read-note-bg); }
.tag-mixed .interp-verdict { color: var(--read-han); background: var(--read-cite-bg); }
.tag-challenging .interp-verdict { color: var(--read-vermilion-text); background: var(--read-vermilion-soft); }
.interp-stars {
  margin-left: auto;
  font-style: italic;
}
.interp-reading {
  margin: 4px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text-soft);
}
.interp-paradigm-note {
  margin: 6px 0 10px 0;
  font-size: 12px;
  line-height: 1.5;
  font-style: italic;
  color: var(--read-text-dim);
  border-left: 2px solid var(--read-rule);
  padding-left: 8px;
}
/* ── ⚛ Khối nền Âm Dương Ngũ Hành (sinh khắc sao↔cung) ── */
.ngu-hanh-block {
  margin-top: 10px;
  padding: 9px 12px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  cursor: default;
}
.nh-row + .nh-row { margin-top: 8px; padding-top: 8px; border-top: 1px dashed var(--read-border); }
.nh-badges { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.nh-badge {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  color: var(--read-text);
}
/* Màu 5 hành — khoáng sắc Đông phương, đủ tương phản 3 cảnh đọc */
.nh-badge[data-hanh="mộc"] { border-color: var(--hanh-moc); color: var(--hanh-moc); }
.nh-badge[data-hanh="hỏa"] { border-color: var(--hanh-hoa); color: var(--hanh-hoa); }
.nh-badge[data-hanh="thổ"] { border-color: var(--hanh-tho); color: var(--hanh-tho); }
.nh-badge[data-hanh="kim"] { border-color: var(--hanh-kim); color: var(--hanh-kim); }
.nh-badge[data-hanh="thủy"] { border-color: var(--hanh-thuy); color: var(--hanh-thuy); }
.nh-arrow { font-size: 12px; color: var(--read-text-dim); }
.nh-hoakhi {
  font-size: 12px;
  font-style: italic;
  color: var(--read-han);
}
.nh-nhandinh {
  margin: 6px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text);
}
.nh-lech {
  margin: 5px 0 0 0;
  font-size: 12px;
  font-style: italic;
  line-height: 1.5;
  color: var(--read-text-dim);
}
.nh-hoagiai {
  margin: 6px 0 0 0;
  padding: 6px 9px;
  font-size: 12px;
  line-height: 1.55;
  border-left: 2px solid var(--read-jade);
  background: var(--read-note-bg);
  border-radius: 4px;
  color: var(--read-text-soft);
}
.nh-hoagiai b { color: var(--read-heading); }
.nh-hg-mota { display: block; margin-top: 2px; font-size: 12px; color: var(--read-text-dim); }
/* ── ☸ Khối Quán chiếu Ngũ Uẩn (Tử Vi Bôn Ba) — TÁCH LỚP 8 lớp ── */
.ngu-uan-block {
  margin-top: 10px;
  padding: 10px 12px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  cursor: default;
  color: var(--read-text);
}
.nu-title {
  margin: 0 0 8px 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-han);
  letter-spacing: 0.02em;
}
.nu-title small {
  font-weight: 400;
  font-size: calc(12px * var(--reading-scale, 1));
  color: var(--read-text-faint);
  margin-left: 6px;
}

/* TÓM GỌN — nổi bật, luôn hiện (gốc tham + 1 dòng hướng tu tập) */
.nu-summary {
  margin: 0 0 8px 0;
  padding: 8px 10px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-cite-accent);
  border-radius: 4px;
}
.nu-goctham, .nu-duongra {
  margin: 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-text);
}
.nu-duongra { margin-top: 5px; }
.nu-lbl {
  display: inline-block;
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
  margin-right: 6px;
}
.nu-lbl-out { color: var(--read-note-accent); }

/* LỚP bung — <details> */
.nu-cauhoi {
  margin: 5px 0 0 0;
  font-size: calc(12px * var(--reading-scale, 1));
  line-height: 1.55;
  font-style: italic;
  color: var(--read-text);
  border-left: 2px solid var(--read-rule);
  padding-left: 8px;
}
.nu-nhac {
  margin: 8px 0 0 0;
  font-size: calc(12px * var(--reading-scale, 1));
  font-style: italic;
  color: var(--read-text-faint);
}
.nu-more {
  margin: 6px 0 0 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-text-dim);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.nu-more-btn {
  font-size: calc(12.5px * var(--reading-scale, 1));
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: transparent;
  color: var(--read-link);
  cursor: pointer;
}
.nu-more-btn:hover {
  background: var(--read-overlay-hover);
}
/* Nút nối kiến thức nền → Thư viện (thay tường trích sách Q1/Q3 cũ) */
.cung-lib-link { margin: 8px 0 0; font-size: 12px; color: var(--read-text-dim); }
.cung-lib-btn { background: none; border: none; padding: 0; cursor: pointer;
  color: var(--read-link); font-size: 12px; font-weight: 600; text-decoration: underline; }
.cung-lib-btn:hover { color: var(--read-heading); }
.l12-tier {
  margin-top: 8px;
  padding-top: 6px;
  border-top: 1px dashed var(--read-border);
  cursor: default;
}
.l12-tier > summary {
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  color: var(--read-text-soft);
}
.l12-tier > summary:hover { color: var(--read-han); }
.l12-tier-body { margin-top: 6px; }
.l12-deep-main {
  margin: 0 0 8px;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--read-text-soft);
}
.nu-deep-box {
  margin: 0 0 8px;
  padding: 8px 10px;
  background: var(--read-bg-soft);
  border-left: 2px solid var(--read-rule);
  border-radius: 4px;
}
.nu-khe {
  margin: 6px 0 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-heading);
}
</style>
