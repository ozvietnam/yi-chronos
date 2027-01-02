<script setup>
/**
 * Khối xem nhanh 12 tháng Lưu Nguyệt (tải lười khi người xem mở ngăn).
 * Dùng chung `getLuuNguyet` (đủ `mui` ADR-0040 và `VITE_API_BASE`), bảng màu `--read-*`, 0 LLM, 0 lưu trữ.
 */
import { computed, ref, watch } from "vue";
import { getLuuNguyet, getLuuNien12Thang } from "../lib/api.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";

const props = defineProps({
  birthDatetimeLocal: { type: String, default: "" },
  targetYear: { type: Number, default: 2027 },
  gender: { type: String, default: "nam" },
  comfort: { type: Boolean, default: false },
});

const dangMo = ref(false);
const dangTai = ref(false);
const daTai = ref(false);
const loi = ref("");
const duLieu = ref(null);
const baTangMo = ref(false);
const baTangTai = ref(false);
const baTangLoi = ref("");
const baTangData = ref(null);
let daTaiCho = "";
let dangTaiCho = "";
let luot = 0;
let baTangDaTaiCho = "";
let baTangDangTaiCho = "";
let baTangLuot = 0;

const NHAN_CUNG = {
  "Mệnh": "Bản thân",
  "Phụ Mẫu": "Học vấn · Cha mẹ",
  "Phúc Đức": "Nội tâm",
  "Điền Trạch": "Nhà cửa",
  "Quan Lộc": "Công việc",
  "Nô Bộc": "Cộng sự",
  "Cộng sự": "Cộng sự",
  "Cộng Sự": "Cộng sự",
  "Thiên Di": "Đi xa · mở mang",
  "Tật Ách": "Sức khỏe",
  "Tài Bạch": "Tiền bạc",
  "Tử Tức": "Con cái",
  "Phu Thê": "Đôi lứa",
  "Huynh Đệ": "Anh em",
  "(phụ tinh)": "Sao phụ",
};

const NHAN_BIEN = [
  { key: "Lộc", nhan: "Thuận lợi", cls: "ln27-loc" },
  { key: "Quyền", nhan: "Chủ động", cls: "ln27-quyen" },
  { key: "Khoa", nhan: "Hỗ trợ", cls: "ln27-khoa" },
  { key: "Kỵ", nhan: "Cần giữ nhịp", cls: "ln27-ky" },
];

const birthIso = computed(() => {
  const s = String(props.birthDatetimeLocal || "").trim().replace(" ", "T");
  const m = /^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})(?::(\d{2}))?/.exec(s);
  return m ? `${m[1]}:${m[2] || "00"}` : "";
});

const nhanNam = computed(() => (props.targetYear === 2027 ? "Đinh Mùi 2027" : `năm ${props.targetYear}`));

const dsThang = computed(() => {
  const ys = Array.isArray(duLieu.value?.years) ? duLieu.value.years : [];
  const row = ys.find((y) => Number(y?.year) === props.targetYear);
  return Array.isArray(row?.months) ? row.months : [];
});

const dsThangBaTang = computed(() => {
  const list = baTangData.value?.van_12_thang;
  if (!Array.isArray(list)) return [];
  return list.filter(
    (m) => m && typeof m === "object" && !Array.isArray(m)
      && Number.isInteger(m.thang_am) && m.thang_am >= 1 && m.thang_am <= 12
      && m.ba_tang_thang && typeof m.ba_tang_thang === "object" && !Array.isArray(m.ba_tang_thang),
  );
});

const ghiChuNhuan = computed(() => {
  const p = baTangData.value?.phuong_an_nhuan;
  if (!p || typeof p !== "object" || !Number.isInteger(p.thang_nhuan) || p.thang_nhuan < 1 || p.thang_nhuan > 12) {
    return "";
  }
  const cTruoc = typeof p.gan_thang_truoc?.cung_luu_nguyet === "string" && p.gan_thang_truoc.cung_luu_nguyet.trim()
    ? tenCung(p.gan_thang_truoc.cung_luu_nguyet)
    : "";
  const cSau = typeof p.gan_thang_sau?.cung_luu_nguyet === "string" && p.gan_thang_sau.cung_luu_nguyet.trim()
    ? tenCung(p.gan_thang_sau.cung_luu_nguyet)
    : "";
  if (cTruoc && cSau) {
    return `Năm ${props.targetYear} có tháng ${p.thang_nhuan} nhuận (quy ước truyền thống): gán theo tháng trước → cung ${cTruoc}; gán theo tháng sau → cung ${cSau}.`;
  }
  return `Năm ${props.targetYear} có tháng ${p.thang_nhuan} nhuận — theo quy ước truyền thống tham khảo song song tháng trước và tháng sau.`;
});

function tenCung(raw) {
  const s = String(raw ?? "").normalize("NFC").trim().replace(/nô\s+bộc/gi, "Cộng sự");
  return Object.hasOwn(NHAN_CUNG, s) ? NHAN_CUNG[s] : (s || "Chung");
}

function dongCuaThang(m) {
  const hoa = m?.hoa;
  if (!hoa || typeof hoa !== "object") return [];
  const grouped = new Map();
  for (const b of NHAN_BIEN) {
    const entry = hoa[b.key];
    if (!entry) continue;
    const cung = tenCung(entry.palace);
    const star = typeof entry.star === "string" ? entry.star.trim() : "";
    const existing = grouped.get(cung);
    if (existing) {
      existing.keys.push(b.key);
      existing.labels.push(b.nhan);
      if (star && !existing.stars.includes(star)) existing.stars.push(star);
      if (b.key === "Kỵ") existing.cls = "ln27-ky";
    } else {
      grouped.set(cung, {
        key: `${cung}-${b.key}`,
        keys: [b.key],
        labels: [b.nhan],
        cung,
        stars: star ? [star] : [],
        cls: b.cls,
      });
    }
  }
  return Array.from(grouped.values()).map((g) => ({
    key: g.key,
    label: g.labels.join(" · "),
    cung: g.cung,
    title: g.stars.length ? g.stars.join(" · ") : "",
    cls: g.cls,
    converged: g.keys.length > 1,
  }));
}

async function tai() {
  if (!birthIso.value) return;
  const key = `${birthIso.value}|${props.targetYear}`;
  if ((daTaiCho === key && dsThang.value.length) || dangTaiCho === key) return;
  const cuaLuot = ++luot;
  dangTaiCho = key;
  dangTai.value = true;
  loi.value = "";
  try {
    const d = await getLuuNguyet({
      at: birthIso.value,
      yearStart: props.targetYear,
      yearEnd: props.targetYear,
    });
    if (cuaLuot !== luot) return;
    if (!Array.isArray(d?.years)) {
      loi.value = loiDeHieu(500);
      return;
    }
    duLieu.value = d;
    daTaiCho = key;
    daTai.value = true;
  } catch (err) {
    if (cuaLuot === luot) {
      loi.value = err?.status ? err.message : loiDeHieu(0);
    }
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

async function taiBaTang() {
  if (!birthIso.value) return;
  const key = `${birthIso.value}|${props.targetYear}|${props.gender}`;
  if ((baTangDaTaiCho === key && baTangData.value) || baTangDangTaiCho === key) return;
  const cuaLuot = ++baTangLuot;
  baTangDangTaiCho = key;
  baTangTai.value = true;
  baTangLoi.value = "";
  try {
    const d = await getLuuNien12Thang({
      at: birthIso.value,
      gender: props.gender,
      year: props.targetYear,
    });
    if (cuaLuot !== baTangLuot) return;
    if (!d?.luu_nien?.ba_tang_nam) {
      baTangLoi.value = loiDeHieu(500);
      return;
    }
    baTangData.value = d;
    baTangDaTaiCho = key;
  } catch (err) {
    if (cuaLuot === baTangLuot) {
      baTangLoi.value = err?.status ? err.message : loiDeHieu(0);
    }
  } finally {
    if (cuaLuot === baTangLuot) {
      baTangTai.value = false;
      baTangDangTaiCho = "";
    }
  }
}

function onToggleBaTang(ev) {
  baTangMo.value = Boolean(ev?.target?.open);
  if (baTangMo.value) taiBaTang();
}

watch([birthIso, () => props.targetYear, () => props.gender], ([moiSinh, moiNam, moiGioi], [cuSinh, cuNam, cuGioi]) => {
  if (!moiSinh) {
    baTangMo.value = false;
  }
  if (moiSinh !== cuSinh || moiNam !== cuNam) {
    luot += 1;
    duLieu.value = null;
    daTaiCho = "";
    dangTaiCho = "";
    daTai.value = false;
    dangTai.value = false;
    loi.value = "";
    if (dangMo.value && moiSinh) tai();
  }
  if (moiSinh !== cuSinh || moiNam !== cuNam || moiGioi !== cuGioi) {
    baTangLuot += 1;
    baTangData.value = null;
    baTangDaTaiCho = "";
    baTangDangTaiCho = "";
    baTangTai.value = false;
    baTangLoi.value = "";
    if (baTangMo.value && moiSinh) taiBaTang();
  }
});
</script>

<template>
  <details class="ln27" :class="{ 'ln27-comfort': props.comfort }" data-test="luu-nguyet-2027" @toggle="onToggle">
    <summary class="ln27-sum">
      Xem 12 tháng Lưu Nguyệt {{ nhanNam }} (lời Việt dễ hiểu)
    </summary>

    <div class="ln27-body">
      <p v-if="!birthIso" class="ln27-hint" data-test="ln27-empty">
        Nhập ngày và giờ sinh ở khung đầu trang để xem từng tháng âm lịch {{ targetYear }} xoay quanh mảng nào trong cuộc sống.
      </p>
      <p v-else-if="dangTai" class="ln27-hint" role="status">
        Đang xếp nhịp 12 tháng âm lịch {{ targetYear }}…
      </p>
      <p v-else-if="loi" class="ln27-err" role="alert">
        {{ loi }}
        <button type="button" class="ln27-retry" @click="tai">Thử lại</button>
      </p>
      <div v-else-if="dsThang.length" class="ln27-grid" data-test="ln27-grid">
        <article
          v-for="m in dsThang"
          :key="m.month"
          class="ln27-card"
          :data-month="m.month"
        >
          <header class="ln27-card-head">
            <strong class="ln27-num">Tháng {{ m.month }}</strong>
            <span class="ln27-cc">{{ m.month_can_chi }}</span>
          </header>
          <dl class="ln27-dl">
            <div
              v-for="row in dongCuaThang(m)"
              :key="row.key"
              class="ln27-row"
              :class="[row.cls, { 'ln27-converged': row.converged }]"
              :title="row.title || undefined"
            >
              <dt>{{ row.label }}</dt>
              <dd>{{ row.cung }}</dd>
            </div>
          </dl>
        </article>
      </div>
      <p v-else-if="daTai" class="ln27-hint" data-test="ln27-no-data">
        Chưa có dữ liệu Lưu Nguyệt cho năm {{ targetYear }}.
        <button type="button" class="ln27-retry" @click="daTaiCho = ''; tai()">Thử lại</button>
      </p>
      <details v-if="birthIso" class="ln27-ba-tang" data-test="ln27-ba-tang" @toggle="onToggleBaTang">
        <summary class="ln27-bt-sum">Lời giải 3 tầng đời thường {{ props.targetYear === 2027 ? "năm Đinh Mùi 2027" : nhanNam }}</summary>
        <div class="ln27-bt-body">
          <p v-if="baTangTai" class="ln27-hint" role="status">Đang lập bản đồ 3 tầng…</p>
          <p v-else-if="baTangLoi" class="ln27-err" role="alert">
            {{ baTangLoi }}
            <button type="button" class="ln27-retry" @click="taiBaTang">Thử lại</button>
          </p>
          <template v-else-if="baTangData?.luu_nien?.ba_tang_nam">
            <p class="ln27-bt-t1">{{ baTangData.luu_nien.ba_tang_nam.tang_1_doi_thuong }}</p>
            <p v-if="baTangData.luu_nien.ba_tang_nam.tang_2_thuc_hanh?.mo_co_hoi" class="ln27-hint">
              {{ baTangData.luu_nien.ba_tang_nam.tang_2_thuc_hanh.mo_co_hoi }}
            </p>
            <p v-if="baTangData.luu_nien.ba_tang_nam.tang_2_thuc_hanh?.kiem_tra_ky" class="ln27-hint">
              {{ baTangData.luu_nien.ba_tang_nam.tang_2_thuc_hanh.kiem_tra_ky }}
            </p>
            <p class="ln27-bt-t3">{{ baTangData.luu_nien.ba_tang_nam.tang_3_nguon_co_hoc }}</p>
            <p v-if="ghiChuNhuan" class="ln27-hint" data-test="ln27-nhuan-note">{{ ghiChuNhuan }}</p>
            <details v-if="dsThangBaTang.length" class="ln27-bt-months" data-test="ln27-bt-months">
              <summary class="ln27-bt-msum">Xem lời giải 3 tầng từng tháng ({{ dsThangBaTang.length }} tháng âm lịch)</summary>
              <div class="ln27-bt-grid">
                <article
                  v-for="(tm, idx) in dsThangBaTang"
                  :key="`${tm.thang_am}-${idx}`"
                  class="ln27-bt-card"
                  :data-bt-month="tm.thang_am"
                >
                  <header class="ln27-card-head">
                    <strong class="ln27-num">Tháng {{ tm.thang_am }}</strong>
                    <span class="ln27-cc">{{ tm.can_chi_thang }}</span>
                  </header>
                  <p v-if="tm.ba_tang_thang.tang_1_doi_thuong" class="ln27-bt-mt1">
                    {{ tm.ba_tang_thang.tang_1_doi_thuong }}
                  </p>
                  <p v-if="tm.ba_tang_thang.tang_2_thuc_hanh?.mo_co_hoi" class="ln27-bt-mt2">
                    <strong>Mở cơ hội:</strong> {{ tm.ba_tang_thang.tang_2_thuc_hanh.mo_co_hoi }}
                  </p>
                  <p v-if="tm.ba_tang_thang.tang_2_thuc_hanh?.kiem_tra_ky" class="ln27-bt-mt2">
                    <strong>Kiểm kỹ:</strong> {{ tm.ba_tang_thang.tang_2_thuc_hanh.kiem_tra_ky }}
                  </p>
                  <details v-if="tm.ba_tang_thang.tang_3_nguon_co_hoc" class="ln27-bt-src">
                    <summary>Nguồn cổ học</summary>
                    <p class="ln27-bt-t3">{{ tm.ba_tang_thang.tang_3_nguon_co_hoc }}</p>
                  </details>
                </article>
              </div>
            </details>
          </template>
        </div>
      </details>

      <p class="ln27-note">
        Tham khảo nhịp vận từng tháng âm lịch để chủ động sắp xếp thời gian và công sức — không phán định cứng.
      </p>
    </div>
  </details>
</template>

<style scoped>
.ln27 {
  --btk-scale: 1;
  border: 1px solid var(--read-border-strong);
  border-radius: 10px;
  background: var(--read-surface-elevated);
  color: var(--read-text);
  overflow: hidden;
  font-size: calc(1rem * var(--btk-scale, 1));
}
.ln27.ln27-comfort {
  --btk-scale: 1.15;
}
.ln27-sum {
  cursor: pointer;
  padding: 12px 16px;
  font-weight: 700;
  font-size: calc(0.95rem * var(--btk-scale, 1));
  color: var(--read-heading);
  list-style-position: inside;
  transition: background-color 160ms var(--ease-out-quart, ease-out);
}
.ln27-sum:hover {
  background: var(--read-vermilion-soft);
}
.ln27-body {
  padding: 0 16px 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.ln27-hint,
.ln27-err,
.ln27-note {
  margin: 0;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
}
.ln27-err {
  color: var(--read-vermilion-text);
}
.ln27-retry {
  margin-left: 8px;
  padding: 3px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-heading);
  font-weight: 600;
  cursor: pointer;
}
.ln27-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(175px, 1fr));
  gap: 10px;
}
.ln27-card {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
}
.ln27-card-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 8px;
  padding-bottom: 5px;
  border-bottom: 1px solid var(--read-border);
}
.ln27-num {
  font-size: calc(0.9rem * var(--btk-scale, 1));
  color: var(--read-heading);
  font-variant-numeric: tabular-nums;
}
.ln27-cc {
  font-size: calc(0.78rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
}
.ln27-dl {
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ln27-row {
  display: flex;
  justify-content: space-between;
  gap: 6px;
  font-size: calc(0.8rem * var(--btk-scale, 1));
  line-height: 1.35;
}
.ln27-row dt {
  color: var(--read-text-dim);
}
.ln27-row dd {
  margin: 0;
  font-weight: 600;
  color: var(--read-text);
  text-align: right;
}
.ln27-ky dt {
  color: var(--read-vermilion-text);
}
.ln27-ba-tang {
  border-top: 1px dashed var(--read-border-strong);
  padding-top: 10px;
}
.ln27-bt-sum {
  cursor: pointer;
  font-weight: 600;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  color: var(--read-heading);
  list-style-position: inside;
}
.ln27-bt-body {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ln27-bt-t1 {
  margin: 0;
  font-size: calc(0.9rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text);
}
.ln27-bt-t3 {
  margin: 0;
  font-size: calc(0.78rem * var(--btk-scale, 1));
  line-height: 1.4;
  color: var(--read-text-dim);
}
.ln27-bt-months {
  margin-top: 6px;
  border-top: 1px dotted var(--read-border);
  padding-top: 8px;
}
.ln27-bt-msum {
  cursor: pointer;
  font-weight: 600;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  color: var(--read-heading);
  list-style-position: inside;
}
.ln27-bt-grid {
  margin-top: 8px;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(220px, 100%), 1fr));
  gap: 8px;
}
.ln27-bt-card {
  padding: 9px 11px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.ln27-bt-mt1 {
  margin: 0;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  line-height: 1.45;
  color: var(--read-text);
}
.ln27-bt-mt2 {
  margin: 0;
  font-size: calc(0.79rem * var(--btk-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft);
}
.ln27-bt-src {
  margin-top: 2px;
  font-size: calc(0.76rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
}
.ln27-bt-src summary {
  cursor: pointer;
  font-weight: 600;
  list-style-position: inside;
}
.ln27-note {
  font-size: calc(0.8rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
}
</style>
