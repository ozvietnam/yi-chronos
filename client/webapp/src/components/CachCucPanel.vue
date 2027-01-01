<script setup>
/**
 * CachCucPanel — cách cục mà lá số ĐỦ HÌNH theo điều kiện ghi trong Toàn Thư quyển 1 (dịch từ chữ Hán, ADR-0015),
 * kèm phần đối chiếu vợ chồng nếu hồ sơ đã có bài ấy.
 */
import { ref, onMounted, watch, computed } from "vue";
import WikiText from "./WikiText.vue";
import { tuviPersonKey, tuviPersonName, fetchCachedAnalysis, runAnalysis } from "../stores/tuviPersonStore.js";

const data = ref(null);
const synastry = ref(null);
const loading = ref(false);
const error = ref("");
const expanded = ref({});
const activeTab = ref("cach_cuc"); // 'cach_cuc' | 'synastry'
const levelFilter = ref("");       // '' hoặc một trong LEVELS

const LEVELS = ["cát", "hai mặt", "cần giữ", "phá cách"];
const LEVEL_NOTE = {
  "cát": "lời sách nghiêng về tốt",
  "hai mặt": "lời sách có được có mất",
  "cần giữ": "lời sách nặng, đọc như chỗ cần giữ gìn",
  "phá cách": "có hình của cách nhưng gặp điều làm cách giảm hoặc mất",
};

let phien = 0;

async function load() {
  const so = ++phien;
  const pk = tuviPersonKey.value;
  const conMoi = () => so === phien && pk === tuviPersonKey.value;
  loading.value = true;
  error.value = "";
  data.value = null;
  synastry.value = null;
  expanded.value = {};
  levelFilter.value = "";
  activeTab.value = "cach_cuc";
  if (!pk) {
    loading.value = false;
    return;
  }
  try {
    // Đối chiếu điều kiện là phép tính, có ngay và miễn phí: chưa lưu thì tính luôn, không bắt bấm nút.
    let d = await fetchCachedAnalysis(pk, "cach_cuc").catch(() => null);
    if (!conMoi()) return;
    if (!d || d.status !== "ok") d = await runAnalysis(pk, "cach_cuc");
    if (!conMoi()) return;      // đã chuyển người hoặc bấm tải lại trong lúc chờ
    if (!d || d.status !== "ok") throw new Error(d?.message || d?.detail || "Chưa lấy được cách cục");
    data.value = d;
    const s = await fetchCachedAnalysis(pk, "deep_analysis").catch(() => null);
    if (conMoi() && s?.status === "ok") synastry.value = s.synastry || null;
  } catch (e) {
    if (conMoi()) error.value = e?.message || String(e);
  } finally {
    if (conMoi()) loading.value = false;
  }
}

watch(tuviPersonKey, () => load());

const cachs = computed(() => data.value?.cach_cucs || []);
const filteredCachCucs = computed(() => cachs.value.filter(c => !levelFilter.value || c.cap_do === levelFilter.value));
const demLevel = (lv) => cachs.value.filter(c => c.cap_do === lv).length;

function levelColor(level) {
  return { "cát": "#10b981", "hai mặt": "var(--read-han)", "cần giữ": "#fb923c", "phá cách": "var(--read-text-dim)" }[level] || "var(--read-text-dim)";
}

onMounted(load);
</script>

<template>
  <div class="ccp-wrap">
    <header class="ccp-head">
      <div>
        <h2>🪐 Cách cục: {{ tuviPersonName }}</h2>
        <p>Cách cục là một thế sao mà sách đặt tên. Dưới đây chỉ ghi những thế lá số này thật sự có đủ.<br/>
           <small>Nguồn: Tử Vi Đẩu Số Toàn Thư, quyển 1, dịch từ chữ Hán. Máy đối chiếu từng điều kiện trong sách, không dùng AI đoán.</small></p>
      </div>
      <button class="ccp-refresh" @click="load" :disabled="loading" aria-label="Tải lại">
        {{ loading ? "⏳" : "🔄" }}
      </button>
    </header>

    <div v-if="synastry" class="ccp-tabs">
      <button :class="{ active: activeTab === 'cach_cuc' }" @click="activeTab = 'cach_cuc'">
        🌌 Cách cục lá số ({{ cachs.length }})
      </button>
      <button :class="{ active: activeTab === 'synastry' }" @click="activeTab = 'synastry'">
        💍 Đối chiếu vợ chồng
      </button>
    </div>

    <div v-if="loading" class="ccp-loading">Đang đối chiếu với sách...</div>
    <div v-if="error" class="ccp-error" role="alert"><p>{{ error }}</p></div>

    <!-- TAB 1: Cách cục -->
    <div v-if="activeTab === 'cach_cuc' && data" class="ccp-cach-cucs">
      <p v-if="!cachs.length" class="ccp-trong">
        Lá này không đủ hình cách nào trong {{ data.tong_so_cach }} cách của quyển 1. Chuyện này bình thường: cứ khoảng 15 lá thì có 1 lá như vậy.
        Không có cách đặt tên không phải là kém; khi đó đọc theo từng cung và sao đóng ở cung ấy.
      </p>
      <div v-else class="ccp-filter-bar">
        <span class="ccp-count">{{ filteredCachCucs.length }}/{{ cachs.length }} cách</span>
        <button :class="['ccp-filter-btn', { active: !levelFilter }]" @click="levelFilter = ''">Tất cả</button>
        <template v-for="lv in LEVELS" :key="lv">
          <button v-if="demLevel(lv)" :class="['ccp-filter-btn', { active: levelFilter === lv }]"
                  :style="{ borderColor: levelColor(lv) }" :title="LEVEL_NOTE[lv]" @click="levelFilter = lv">
            {{ lv }} <small>({{ demLevel(lv) }})</small>
          </button>
        </template>
      </div>

      <div v-for="cc in filteredCachCucs" :key="cc.ten" class="ccp-card">
        <button type="button" class="ccp-card-head" :aria-expanded="!!expanded[cc.ten]" @click="expanded[cc.ten] = !expanded[cc.ten]">
          <span class="ccp-title">
            <b class="ccp-ten">{{ cc.ten }}</b>
            <span class="ccp-level" :style="{ borderColor: levelColor(cc.cap_do), color: levelColor(cc.cap_do) }" :title="LEVEL_NOTE[cc.cap_do]">{{ cc.cap_do }}</span>
            <span v-if="cc.do_hiem" class="ccp-hiem">{{ cc.do_hiem }}</span>
          </span>
          <span class="ccp-toggle">{{ expanded[cc.ten] ? '▾' : '▸' }}</span>
        </button>
        <div class="ccp-card-body">
          <p class="ccp-evidence"><b>{{ cc.la_nay }}</b> <WikiText :text="'Điều kiện của sách: ' + cc.bang_chung" /></p>
          <p v-if="cc.bi_pha" class="ccp-luu-y">Có hình của cách, nhưng lá này cũng gặp điều mà theo sách thì cách giảm đi hoặc không còn tính nữa.</p>
          <template v-if="expanded[cc.ten]">
            <p v-if="cc.nang" class="ccp-luu-y">Lời xưa dưới đây rất nặng và nói theo thời của nó. Đọc như một chỗ cần giữ gìn, không phải điều sẽ xảy ra.</p>
            <p class="ccp-meaning"><b>Sách ghi:</b> «{{ cc.loi_sach }}» <span class="ccp-han" lang="zh">{{ cc.cau_han }}</span></p>
            <p v-if="cc.ghi_chu" class="ccp-meaning">{{ cc.ghi_chu }}</p>
            <p class="ccp-source">{{ cc.nguon }}, trang {{ cc.source_pages.join(', ') }}</p>
          </template>
        </div>
      </div>
      <p v-if="cachs.length" class="ccp-chu-thich">Cách cục tả cấu trúc lúc sinh, không phải lời đoán. Cùng một cách, mỗi người vận hành một khác.</p>
    </div>

    <!-- TAB 2: Synastry -->
    <div v-if="activeTab === 'synastry' && synastry" class="ccp-synastry">
      <section class="ccp-syn-block">
        <h4>🌐 Hợp Mệnh Cục</h4>
        <p><WikiText :text="synastry.hop_menh_cuc" /></p>
      </section>

      <section class="ccp-syn-block">
        <h4>⚖️ Mệnh chủ tương tác</h4>
        <p><WikiText :text="synastry.menh_chu_tuong_tac" /></p>
      </section>

      <section class="ccp-syn-block">
        <h4>🏠 Cung Phu Thê anh ↔ Mệnh vợ</h4>
        <p><WikiText :text="synastry.phu_the_vs_menh_vo" /></p>
      </section>

      <section v-if="synastry.phu_the_vo_vs_menh_anh" class="ccp-syn-block">
        <h4>🏡 Cung Phu Thê vợ ↔ Mệnh anh</h4>
        <p><WikiText :text="synastry.phu_the_vo_vs_menh_anh" /></p>
      </section>

      <section v-if="synastry.than_chong_chap" class="ccp-syn-block ccp-special">
        <h4>👫 Thân ↔ Thân (chồng chập)</h4>
        <p><WikiText :text="synastry.than_chong_chap" /></p>
      </section>

      <section class="ccp-syn-block">
        <h4>🔄 Hóa Lộc/Kỵ chéo</h4>
        <p><WikiText :text="synastry.hoa_loc_ky_cheo" /></p>
      </section>

      <section v-if="synastry.tam_hop_luc_xung" class="ccp-syn-block">
        <h4>🔗 Tam hợp / Lục xung các cung</h4>
        <p><WikiText :text="synastry.tam_hop_luc_xung" /></p>
      </section>

      <section class="ccp-syn-block ccp-bright">
        <h4>✨ Điểm sáng</h4>
        <ul>
          <li v-for="(item, i) in synastry.diem_sang" :key="i"><WikiText :text="item" /></li>
        </ul>
      </section>

      <section class="ccp-syn-block ccp-warning">
        <h4>⚠️ Điểm cần chú ý</h4>
        <ul>
          <li v-for="(item, i) in synastry.diem_can_chu_y" :key="i"><WikiText :text="item" /></li>
        </ul>
      </section>

      <section class="ccp-syn-block ccp-apply">
        <h4>💡 Ứng dụng đời sống</h4>
        <p><WikiText :text="synastry.ung_dung_doi_song" /></p>
      </section>
    </div>
  </div>
</template>

<style scoped>
.ccp-wrap {
  padding: 1rem 1.5rem; max-width: 920px; margin: 0 auto;
  color: var(--read-text);
}
.ccp-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  border-bottom: 1px solid var(--read-border); padding: 0 2.4rem 0.7rem 0; margin-bottom: 1rem;  /* chừa chỗ cho nút đóng của khung */
}
.ccp-head h2 { margin: 0 0 0.2rem 0; color: var(--read-han); font-size: 1.35rem; }
.ccp-head p { margin: 0; font-size: 0.85rem; color: var(--read-text-dim); line-height: 1.5; }
.ccp-head small { color: var(--read-text-faint); font-size: 0.72rem; }
.ccp-refresh {
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.4rem 0.7rem; border-radius: 4px; cursor: pointer; font-size: 0.9rem;
}
.ccp-refresh:disabled { opacity: 0.5; cursor: not-allowed; }

.ccp-tabs { display: flex; gap: 0.4rem; margin-bottom: 1rem; }
.ccp-tabs button {
  background: var(--read-surface); border: 1px solid var(--read-border); color: var(--read-text-dim);
  padding: 0.5rem 0.95rem; border-radius: 4px 4px 0 0; cursor: pointer;
  font-size: 0.85rem; font-family: inherit;
  transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart), opacity 0.15s var(--ease-out-quart), transform 0.15s var(--ease-out-quart);
}
.ccp-tabs button:hover { background: #283248; }
.ccp-tabs button.active {
  background: linear-gradient(135deg, #6d2727, #4a1a1a); color: #fffaf0;
  border-color: #6d2727;
}

.ccp-loading { text-align: center; padding: 2rem; color: var(--read-text-dim); }
.ccp-error { color: var(--read-red); padding: 0.6rem; background: rgba(239,68,68,0.1); border-radius: 4px; }
/* Cards */
.ccp-card {
  background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 6px;
  margin-bottom: 0.7rem; overflow: hidden; transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart), opacity 0.15s var(--ease-out-quart), transform 0.15s var(--ease-out-quart);
}
.ccp-card:hover { border-color: var(--read-border-strong); }
.ccp-card-head {
  display: flex; justify-content: space-between; align-items: center; gap: 0.6rem;
  width: 100%; text-align: left; border: none; font: inherit; color: inherit;
  padding: 0.7rem 0.9rem; cursor: pointer;
  background: linear-gradient(180deg, rgba(253,230,138,0.04), transparent);
}
.ccp-title { display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; }
.ccp-ten { color: var(--read-han); font-size: 1.05rem; font-weight: 600; }
.ccp-level {
  font-size: 0.72rem; padding: 1px 8px; border-radius: 10px; border: 1px solid;
  font-weight: 600; font-family: ui-sans-serif, sans-serif; white-space: nowrap;
}
.ccp-hiem { font-size: 0.78rem; color: var(--read-text-dim); font-family: ui-sans-serif, sans-serif; }

.ccp-filter-bar {
  display: flex; gap: 0.4rem; flex-wrap: wrap;
  margin-bottom: 0.8rem; padding-bottom: 0.6rem;
  border-bottom: 1px dashed var(--read-border);
  align-items: center;
}
.ccp-count {
  color: var(--read-han); font-weight: 600; font-size: 0.85rem;
  margin-right: 0.4rem;
}
.ccp-filter-btn {
  background: var(--read-surface); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.3rem 0.6rem; border-radius: 4px; cursor: pointer;
  font-size: 0.8rem; font-family: inherit;
}
.ccp-filter-btn small { color: var(--read-text-dim); margin-left: 0.2rem; }
.ccp-filter-btn:hover { background: var(--read-overlay-hover); }
.ccp-filter-btn.active {
  background: var(--read-surface-elevated); color: var(--read-han); font-weight: 600;
  box-shadow: 0 0 0 1.5px currentColor;
}

.ccp-source {
  margin: 0.5rem 0 0 0; padding-top: 0.4rem;
  border-top: 1px dashed var(--read-border);
  font-size: 0.78rem; color: var(--read-text-dim);
}
.ccp-han { color: var(--read-text-dim); margin-left: 0.35rem; }
.ccp-luu-y { margin: 0.5rem 0 0; font-size: 0.88rem; line-height: 1.6; color: var(--read-red); }
.ccp-trong, .ccp-chu-thich { font-size: 0.92rem; line-height: 1.7; color: var(--read-text-soft); }
.ccp-chu-thich { margin-top: 1rem; color: var(--read-text-dim); font-size: 0.85rem; }
.ccp-toggle { color: var(--read-text-dim); font-size: 0.85rem; }
.ccp-card-body { padding: 0.7rem 0.9rem; border-top: 1px solid var(--read-border-strong); }
.ccp-evidence, .ccp-meaning {
  margin: 0; font-size: 0.88rem; line-height: 1.65; color: var(--read-text-soft);
}
.ccp-evidence b { color: var(--read-text); }
.ccp-meaning { margin-top: 0.5rem; }
.ccp-meaning b { color: var(--read-han); }

/* Synastry */
.ccp-synastry { display: flex; flex-direction: column; gap: 0.7rem; }
.ccp-syn-block {
  background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 6px;
  padding: 0.75rem 0.95rem;
}
.ccp-syn-block h4 {
  margin: 0 0 0.45rem 0; color: var(--read-han); font-size: 0.95rem;
  border-left: 3px solid var(--read-han); padding-left: 0.5rem;
}
.ccp-syn-block p {
  margin: 0; font-size: 0.92rem; line-height: 1.7; color: var(--read-text-soft);
}
.ccp-syn-block ul {
  margin: 0; padding-left: 1.2rem;
}
.ccp-syn-block ul li {
  margin: 0.25rem 0; font-size: 0.9rem; line-height: 1.55; color: var(--read-text-soft);
}
.ccp-bright { border-left: 4px solid #10b981; }
.ccp-bright h4 { color: var(--read-green); border-left-color: var(--read-green); }
.ccp-warning { border-left: 4px solid #f59e0b; }
.ccp-warning h4 { color: var(--read-han); border-left-color: var(--read-han); }
.ccp-apply { border-left: 4px solid var(--hanh-thuy); background: var(--read-note-bg); }
.ccp-apply h4 { color: var(--hanh-thuy); border-left-color: var(--hanh-thuy); }
.ccp-special {
  border-left: 4px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
}
.ccp-special h4 { color: var(--read-vermilion-text); border-left-color: var(--read-vermilion); }

</style>
