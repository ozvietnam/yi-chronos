<template>
  <div class="gd2">
    <header class="gd2-hero">
      <div class="gd2-icon">🏡</div>
      <h2>Gia Đạo</h2>
      <p class="gd2-sub">Cưới rồi — ăn ở thế nào cho hợp đạo, đón con năm nào thuận, đặt tên con ra sao.</p>
      <p class="gd2-tag">Đọc đồng dạng để tham khảo, không bói toán · mệnh là động từ — cấu trúc cho biết nên vận hành thế nào</p>
    </header>

    <div class="gd2-mode">
      <button :class="{ on: tab==='nha' }" @click="tab='nha'">🧭 Nếp nhà & đón con</button>
      <button :class="{ on: tab==='con' }" @click="tab='con'">👶 Luận lá số con</button>
      <button :class="{ on: tab==='ten' }" @click="tab='ten'">✍️ Đặt tên con</button>
      <button :class="{ on: tab==='phuc' }" @click="tab='phuc'">🏮 Phúc ấm & quan hệ</button>
    </div>

    <!-- Phúc Đức (phúc ấm tổ tiên) + Cộng sự (bạn bè / đối tác / lứa đôi) -->
    <section v-if="tab==='phuc'" class="gd2-card">
      <p class="gd2-sub">Đọc sâu cung Phúc Đức (phúc ấm tổ tiên) và Cộng sự (bạn bè / đối tác / lứa đôi) — theo Toàn Thư cổ + góc dân gian Việt (ghi rõ nguồn).</p>
      <div class="gd2-person" style="max-width:340px;margin:0 auto;">
        <PersonPicker v-model="pbirth" label="Chọn hồ sơ" @picked="p => { pgender = p.gender || pgender; }" />
        <select v-model="pgender" class="gd2-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
      </div>
      <button class="gd2-run" :disabled="!pbirth || ploading" @click="runPhuc">{{ ploading ? '⏳ Đang đọc...' : '🏮 Đọc Phúc Đức & Cộng sự' }}</button>
      <p v-if="perr" class="gd2-err" role="alert">{{ perr }}</p>
      <div v-if="phuc" class="gd2-result">
        <div class="gd2-box" v-for="(blk,key) in {'🏮 Phúc Đức (phúc ấm tổ tiên)':phuc.phuc_duc, '🤝 Cộng sự (bạn bè / đối tác / lứa đôi)':phuc.no_boc}" :key="key">
          <h5>{{ key }} — {{ Array.isArray(blk.chinh_tinh) && blk.chinh_tinh.length ? blk.chinh_tinh.join(', ') : 'không có sao chính' }}</h5>
          <ul><li v-for="(l,i) in blk.luan_co_van" :key="i">{{ l }}</li></ul>
          <div class="gd2-viet">
            <b>🇻🇳 Góc dân gian Việt:</b> {{ blk.goc_dan_gian_viet.noi_dung }}
            <div class="gd2-nguon">Nguồn: {{ blk.goc_dan_gian_viet.nguon }}</div>
          </div>
          <p class="gd2-note">{{ blk.goc_nhin || blk.paradigm }}</p>
        </div>
      </div>
    </section>

    <!-- Nếp nhà + năm đón con (cặp) -->
    <section v-if="tab==='nha'" class="gd2-card">
      <div class="gd2-form">
        <div class="gd2-person">
          <h4>Chồng</h4>
          <input v-model="h.ten" placeholder="Tên" class="gd2-in" />
          <PersonPicker v-model="h.birth" label="Chọn hồ sơ" @picked="p => { h.ten = p.name || h.ten; h.gender = p.gender || h.gender; }" />
          <select v-model="h.gender" class="gd2-in"><option value="nam">Nam</option><option value="nữ">Nữ</option></select>
        </div>
        <div class="gd2-person">
          <h4>Vợ</h4>
          <input v-model="w.ten" placeholder="Tên" class="gd2-in" />
          <PersonPicker v-model="w.birth" label="Chọn hồ sơ" @picked="p => { w.ten = p.name || w.ten; w.gender = p.gender || w.gender; }" />
          <select v-model="w.gender" class="gd2-in"><option value="nữ">Nữ</option><option value="nam">Nam</option></select>
        </div>
      </div>
      <button class="gd2-run" :disabled="!h.birth || !w.birth || loading" @click="runNha">
        {{ loading ? '⏳ Đang xem...' : '🧭 Xem nếp nhà & năm đón con' }}
      </button>
      <p v-if="err" class="gd2-err" role="alert">{{ err }}</p>

      <div v-if="nha" class="gd2-result">
        <div class="gd2-box">
          <h5>📜 Gia quy ăn ở hợp đạo</h5>
          <ol><li v-for="(g,i) in nha.gia_quy.gia_quy" :key="i">{{ g }}</li></ol>
          <p class="gd2-note">{{ nha.gia_quy.tinh_than }}</p>
        </div>
        <div class="gd2-box">
          <h5>🍼 Năm thuận đón con ({{ nha.nam_sinh_con.tu_nam }}–{{ nha.nam_sinh_con.den_nam }})</h5>
          <div v-if="nha.nam_sinh_con.nam.length" class="gd2-years">
            <span v-for="(y,i) in nha.nam_sinh_con.nam" :key="i" class="gd2-year"><b>{{ y.nam }}</b> <small>({{ Array.isArray(y.cung) ? y.cung.join('/') : '' }} · {{ y.sao }})</small></span>
          </div>
          <p v-else class="gd2-note">Không có năm sao hỉ nổi bật — cứ thuận theo sức khỏe & kế hoạch của hai vợ chồng.</p>
          <p class="gd2-note">{{ nha.nam_sinh_con.ghi_chu }}</p>
        </div>
      </div>
    </section>

    <!-- Luận lá số con cái -->
    <section v-if="tab==='con'" class="gd2-card">
      <p class="gd2-sub">Nhập ngày + giờ sinh của bé. Thêm ngày sinh Bố/Mẹ → đối chiếu <b>trường năng lượng</b>
        (con = năng lượng lúc sinh ⊗ gen bố mẹ ⊗ môi trường) để biết hướng <b>nuôi dưỡng</b>.
        Đọc cái NỀN bé được trao, KHÔNG phán định đời bé.</p>
      <div class="gd2-form">
        <div class="gd2-person">
          <h4>👶 Con</h4>
          <PersonPicker v-model="con.birth" label="Chọn hồ sơ" @picked="p => { con.gender = p.gender || con.gender; }" />
          <select v-model="con.gender" class="gd2-in"><option value="nam">Bé trai</option><option value="nữ">Bé gái</option></select>
        </div>
        <div class="gd2-person">
          <h4>Bố / Mẹ <small>(tuỳ chọn — để đối chiếu trường khí)</small></h4>
          <label class="gd2-lbl">Bố — ngày sinh</label>
          <PersonPicker v-model="con.bo" :mode="'date'" label="Chọn hồ sơ" @picked="p => {}" />
          <label class="gd2-lbl">Mẹ — ngày sinh</label>
          <PersonPicker v-model="con.me" :mode="'date'" label="Chọn hồ sơ" @picked="p => {}" />
        </div>
      </div>
      <button class="gd2-run" :disabled="!con.birth || lloading" @click="runLuanCon">
        {{ lloading ? '⏳ Đang luận...' : '👶 Luận lá số con' }}
      </button>
      <p v-if="lerr" class="gd2-err" role="alert">{{ lerr }}</p>

      <div v-if="luancon" class="gd2-result">
        <div v-if="luancon.bat_tu && luancon.bat_tu.nhat_chu" class="gd2-box gd2-hanh">
          <h5>🌱 Hướng nuôi dưỡng (theo Bát Tự bé)</h5>
          <p class="gd2-mini">Nhật chủ bé: <b>{{ luancon.bat_tu.nhat_chu }}</b> ({{ luancon.bat_tu.nhat_chu_hanh }})
            · thân {{ luancon.bat_tu.than }}<template v-if="Array.isArray(luancon.bat_tu.hanh_con_can) && luancon.bat_tu.hanh_con_can.length"> · hành con cần: <b>{{ luancon.bat_tu.hanh_con_can.join(', ') }}</b></template></p>
          <p class="gd2-mini">{{ luancon.bat_tu.huong_nuoi }}</p>
          <div v-if="conDualCards.length" class="gd2-dual-imagery" data-test="gia-dao-con-dual-imagery">
            <article v-for="item in conDualCards" :key="item.key" class="gd2-dual-card">
              <p class="gd2-dual-kicker">{{ item.kicker }}</p>
              <div class="gd2-dual-grid">
                <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
                <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
              </div>
              <p class="gd2-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
            </article>
          </div>
        </div>

        <div v-if="luancon.truong_bo_me" class="gd2-box">
          <h5>👨‍👩‍👧 Trường năng lượng Bố Mẹ ⊗ cái con cần ({{ luancon.truong_bo_me.con_can }})</h5>
          <ul>
            <li v-for="(x,i) in luancon.truong_bo_me.doi_chieu" :key="i">
              <b>{{ x.vai }}</b> ({{ x.hanh }}) — <span v-html="md(x.loi)"></span>
            </li>
          </ul>
          <p class="gd2-note">{{ luancon.truong_bo_me.ghi_chu }}</p>
        </div>

        <div v-for="(c,i) in luancon.cung" :key="i" class="gd2-box">
          <h5>{{ c.cung }}
            <small v-if="!c.vo_chinh_dieu && Array.isArray(c.chinh_tinh)">— {{ c.chinh_tinh.join(', ') }}</small>
            <small v-else>— không có sao chính</small>
          </h5>
          <p class="gd2-mini"><b>Khí chất:</b> {{ c.khi_chat }}</p>
          <p class="gd2-mini"><b>Hướng dìu:</b> {{ c.nuoi }}</p>
        </div>

        <div v-if="luancon.van_tinh" class="gd2-box gd2-hanh">
          <h5>📚 Văn tinh — duyên học</h5>
          <p class="gd2-mini">{{ luancon.van_tinh.luan }}</p>
        </div>

        <p class="gd2-note">{{ luancon.goc_nhin || luancon.paradigm }}</p>
      </div>
    </section>

    <!-- Đặt tên con -->
    <section v-if="tab==='ten'" class="gd2-card">
      <p class="gd2-sub">Nhập ngày + giờ sinh của bé — hệ thống tính Bát Tự, tìm hành bé cần (dụng thần) và gợi ý chữ/tên.</p>
      <div class="gd2-person" style="max-width:340px;margin:0 auto;">
        <PersonPicker v-model="cbirth" label="Chọn hồ sơ" @picked="p => {}" />
      </div>
      <button class="gd2-run" :disabled="!cbirth || tloading" @click="runTen">
        {{ tloading ? '⏳ Đang tính...' : '👶 Gợi ý tên cho bé' }}
      </button>
      <p v-if="terr" class="gd2-err" role="alert">{{ terr }}</p>

      <div v-if="ten" class="gd2-result">
        <div class="gd2-box">
          <p class="gd2-mini">Nhật chủ bé: <b>{{ ten.nhat_chu }}</b> ({{ ten.nhat_chu_hanh }}) · thân {{ ten.than }} · thiếu nhất: <b>{{ ten.hanh_thieu_nhat }}</b></p>
          <p v-if="Array.isArray(ten.hanh_nen_bo) && ten.hanh_nen_bo.length" class="gd2-mini">Hành nên bổ (dụng thần): <b>{{ ten.hanh_nen_bo.join(', ') }}</b></p>
          <div v-if="tenDualCards.length" class="gd2-dual-imagery" data-test="gia-dao-ten-dual-imagery">
            <article v-for="item in tenDualCards" :key="item.key" class="gd2-dual-card">
              <p class="gd2-dual-kicker">{{ item.kicker }}</p>
              <div class="gd2-dual-grid">
                <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
                <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
              </div>
              <p class="gd2-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
            </article>
          </div>
        </div>
        <div v-for="(g,i) in ten.goi_y_ten" :key="i" class="gd2-box gd2-hanh">
          <h5>{{ g.hanh }} — {{ g.y_nghia }}</h5>
          <p class="gd2-mini">Bộ thủ: {{ g.bo_thu }}</p>
          <div class="gd2-names"><span v-for="(t,j) in g.goi_y" :key="j" class="gd2-name">{{ t }}</span></div>
        </div>
        <p class="gd2-note">{{ ten.ghi_chu }}</p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { kemMui } from "../lib/dongHo.js";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";
import { computed, ref, onMounted } from "vue";
import { activeBirthDatetime } from "../stores/userDataStore.js";
import PersonPicker from "./PersonPicker.vue";

const tab = ref("nha");
const h = ref({ ten: "Chồng", birth: "", gender: "nam" });
const w = ref({ ten: "Vợ", birth: "", gender: "nữ" });
const nha = ref(null); const loading = ref(false); const err = ref("");
const cbirth = ref(""); const ten = ref(null); const tloading = ref(false); const terr = ref("");
const pbirth = ref(""); const pgender = ref("nam"); const phuc = ref(null); const ploading = ref(false); const perr = ref("");
const con = ref({ birth: "", gender: "nam", bo: "", me: "" });
const luancon = ref(null); const lloading = ref(false); const lerr = ref("");

const TRE_EM_DOI_SONG_2027 = Object.freeze({
  Kim: Object.freeze({
    doi_song_2027: "Lịch học và chơi có nhịp nghỉ rõ ràng giúp bé tập trung mà không bị căng.",
    cam_lai: "Ưu tiên phòng học thoáng, trò chơi xếp hình gọn và khích lệ bé tự giữ góc đồ của mình.",
  }),
  Mộc: Object.freeze({
    doi_song_2027: "Khung giờ vận động ngoài trời đan xen giờ đọc giúp trí tò mò của bé vươn đều.",
    cam_lai: "Cho bé khoảng chạy nhảy giải tỏa năng lượng mỗi chiều và ngủ sớm để lớn khỏe.",
  }),
  Thủy: Object.freeze({
    doi_song_2027: "Giấc ngủ đủ trước giờ khuya và khoảng chơi yên tĩnh giúp bé nạp lại sức bền tự nhiên.",
    cam_lai: "Giữ ấm bàn chân, uống nước đều và trò chuyện lắng nghe thay vì thúc giục vội.",
  }),
  Hỏa: Object.freeze({
    doi_song_2027: "Bớt màn hình trước giờ ngủ giúp nhịp cảm xúc của bé dịu êm và dễ đi vào giấc hơn.",
    cam_lai: "Khuyến khích bé kể chuyện, vẽ tranh hoặc chơi nhạc cụ để tỏa sức sáng tạo lành mạnh.",
  }),
  Thổ: Object.freeze({
    doi_song_2027: "Bữa ăn đúng giờ không kèm điện thoại giúp bụng bé êm và giữ nếp sinh hoạt vững.",
    cam_lai: "Giữ lịch ăn ngủ đều tay và giao từng việc nhà nhỏ để bé quen cảm giác tự tin.",
  }),
});

function toChildCard(card) {
  if (!card) return null;
  const ov = Object.hasOwn(TRE_EM_DOI_SONG_2027, card.ten) ? TRE_EM_DOI_SONG_2027[card.ten] : null;
  return ov ? { ...card, doi_song_2027: ov.doi_song_2027, cam_lai: ov.cam_lai } : card;
}

function buildHanhDualCards(baseHanh, needList, needRole) {
  const out = [];
  const seen = new Set();
  const baseCard = toChildCard(layHinhTuongHanh(baseHanh));
  const needs = Array.isArray(needList) ? needList : [];
  const needCards = [];
  for (const hanh of needs) {
    const c = toChildCard(layHinhTuongHanh(hanh));
    if (c && !seen.has(c.ten)) {
      seen.add(c.ten);
      needCards.push(c);
    }
  }
  if (baseCard && seen.has(baseCard.ten)) {
    out.push({ key: `same-${baseCard.ten}`, kicker: `Hành nền & ${needRole} · Hành ${baseCard.ten}`, card: baseCard });
    for (const c of needCards) {
      if (c.ten !== baseCard.ten) out.push({ key: `need-${c.ten}`, kicker: `${needRole} · Hành ${c.ten}`, card: c });
    }
    return out;
  }
  if (baseCard) {
    out.push({ key: `base-${baseCard.ten}`, kicker: `Hành nền của bé · Hành ${baseCard.ten}`, card: baseCard });
  }
  for (const c of needCards) {
    out.push({ key: `need-${c.ten}`, kicker: `${needRole} · Hành ${c.ten}`, card: c });
  }
  return out;
}

const conDualCards = computed(() => {
  const bt = luancon.value?.bat_tu;
  if (!bt) return [];
  return buildHanhDualCards(bt.nhat_chu_hanh, bt.hanh_con_can, "Hành cần bồi đắp");
});
const tenDualCards = computed(() => {
  if (!ten.value) return [];
  return buildHanhDualCards(ten.value.nhat_chu_hanh, ten.value.hanh_nen_bo, "Hành nên bổ");
});
// đổi **đậm** → <b> (loi do server sinh, không phải input user → an toàn v-html)
function md(s) { return String(s || "").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>"); }
let phienLuanCon = 0;
let phienPhuc = 0;
let phienNha = 0;
let phienTen = 0;
async function parseJsonObj(r) {
  const d = await r.json().catch(() => null);
  return d && typeof d === "object" && !Array.isArray(d) ? d : null;
}
async function runLuanCon() {
  if (!con.value.birth) return;
  const ma = ++phienLuanCon;
  lloading.value = true; lerr.value = ""; luancon.value = null;
  try {
    const r = await fetch("/api/tu-vi/luan-con", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({
        birth_con: con.value.birth, gender_con: con.value.gender,
        bo_birth: con.value.bo || null, me_birth: con.value.me || null,
      })),
    });
    if (ma !== phienLuanCon) return;
    const d = await parseJsonObj(r);
    if (ma !== phienLuanCon) return;
    if (!r.ok || !d || d.error) {
      lerr.value = (d && typeof d.detail === "string" ? d.detail : "") || (d && typeof d.error === "string" ? d.error : "") || (!d && r.ok ? "Dữ liệu luận con cái không hợp lệ." : `HTTP ${r.status}`);
    } else {
      luancon.value = d;
    }
  } catch (e) { if (ma === phienLuanCon) lerr.value = "Lỗi kết nối."; } finally { if (ma === phienLuanCon) lloading.value = false; }
}
async function runPhuc() {
  if (!pbirth.value) return;
  const ma = ++phienPhuc;
  ploading.value = true; perr.value = ""; phuc.value = null;
  try {
    const r = await fetch("/api/tu-vi/cung-sau", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({ birth: pbirth.value, gender: pgender.value })),
    });
    if (ma !== phienPhuc) return;
    const d = await parseJsonObj(r);
    if (ma !== phienPhuc) return;
    if (!r.ok || !d || d.error) {
      perr.value = (d && typeof d.detail === "string" ? d.detail : "") || (d && typeof d.error === "string" ? d.error : "") || (!d && r.ok ? "Dữ liệu cung sâu không hợp lệ." : "Không lập được lá số.");
    } else {
      phuc.value = d;
    }
  } catch (e) { if (ma === phienPhuc) perr.value = "Lỗi kết nối."; } finally { if (ma === phienPhuc) ploading.value = false; }
}

onMounted(() => {
  const bd = activeBirthDatetime?.value;
  if (bd) { h.value.birth = String(bd).slice(0, 16); pbirth.value = String(bd).slice(0, 16); }
});

async function runNha() {
  if (!h.value.birth || !w.value.birth) return;
  const ma = ++phienNha;
  loading.value = true; err.value = ""; nha.value = null;
  try {
    const r = await fetch("/api/tu-vi/gia-dao", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({
        birth1: h.value.birth, gender1: h.value.gender, ten1: h.value.ten || "Chồng",
        birth2: w.value.birth, gender2: w.value.gender, ten2: w.value.ten || "Vợ",
      })),
    });
    if (ma !== phienNha) return;
    const d = await parseJsonObj(r);
    if (ma !== phienNha) return;
    if (!r.ok || !d || d.error) {
      err.value = (d && typeof d.detail === "string" ? d.detail : "") || (d && typeof d.error === "string" ? d.error : "") || (!d && r.ok ? "Dữ liệu gia đạo không hợp lệ." : "Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh.");
    } else {
      nha.value = d;
    }
  } catch (e) { if (ma === phienNha) err.value = "Lỗi kết nối."; } finally { if (ma === phienNha) loading.value = false; }
}

async function runTen() {
  if (!cbirth.value) return;
  const ma = ++phienTen;
  tloading.value = true; terr.value = ""; ten.value = null;
  try {
    const r = await fetch("/api/tu-vi/dat-ten", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({ birth_con: cbirth.value })),
    });
    if (ma !== phienTen) return;
    const d = await parseJsonObj(r);
    if (ma !== phienTen) return;
    if (!r.ok || !d || d.error) {
      terr.value = (d && typeof d.detail === "string" ? d.detail : "") || (d && typeof d.error === "string" ? d.error : "") || (!d && r.ok ? "Dữ liệu đặt tên không hợp lệ." : "Không lập được Bát Tự cho bé, vui lòng kiểm tra lại thông tin ngày giờ sinh.");
    } else {
      ten.value = d;
    }
  } catch (e) { if (ma === phienTen) terr.value = "Lỗi kết nối."; } finally { if (ma === phienTen) tloading.value = false; }
}
</script>

<style scoped>
.gd2 { max-width: 720px; margin: 0 auto; padding: 14px; color: var(--read-text); }
.gd2-hero { text-align: center; padding: 24px 16px 18px; background: var(--read-note-bg); border: 1px solid color-mix(in srgb, var(--read-jade) 34%, transparent); border-radius: 16px; margin-bottom: 18px; }
.gd2-icon { font-size: 2.2em; }
.gd2-hero h2 { margin: 6px 0 4px; color: var(--read-jade-soft); font-size: 1.7em; }
.gd2-sub { margin: 4px 0; color: var(--read-text-soft); font-size: 0.92em; }
.gd2-tag { margin: 8px 0 0; color: var(--read-text-dim); font-size: 0.84em; font-style: italic; }
.gd2-mode { display: flex; gap: 10px; justify-content: center; margin-bottom: 16px; }
.gd2-mode button { flex: 1; max-width: 240px; padding: 11px; border: 1.5px solid var(--read-border-strong); border-radius: 22px; background: var(--read-surface); color: var(--read-jade-soft); font: inherit; cursor: pointer; transition: background-color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart), color 150ms var(--ease-out-quart); }
.gd2-mode button.on { background: var(--read-btn-grad); color: var(--read-btn-fg); border-color: var(--read-han); font-weight: 600; }
.gd2-card { padding: 20px; background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 14px; }
.gd2-form { display: flex; gap: 12px; flex-wrap: wrap; }
.gd2-person { flex: 1; min-width: 200px; display: flex; flex-direction: column; gap: 8px; padding: 12px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 10px; }
.gd2-person h4 { margin: 0 0 2px; color: var(--read-jade-soft); font-size: 0.95em; }
.gd2-in { width: 100%; min-width: 0; box-sizing: border-box; padding: 8px 10px; border: 1px solid var(--read-border); border-radius: 8px; font: inherit; font-size: 0.9em; background: var(--read-surface-elevated); color: var(--read-text); }
.gd2-lbl { font-size: 0.78em; color: var(--read-text-dim); margin: 2px 0 -4px; }
.gd2-box ul { margin: 0; padding-left: 18px; } .gd2-box li { margin: 6px 0; font-size: 0.9em; line-height: 1.55; color: var(--read-text); }
.gd2-run { display: block; width: 100%; margin-top: 14px; padding: 12px; border: none; border-radius: 22px; background: var(--read-btn-grad); color: var(--read-btn-fg); font: inherit; font-weight: 600; font-size: 1em; cursor: pointer; box-shadow: var(--read-btn-shadow); }
.gd2-run:disabled { opacity: .5; cursor: not-allowed; }
.gd2-err { color: var(--read-vermilion-text); text-align: center; margin-top: 10px; }
.gd2-result { margin-top: 18px; }
.gd2-box { margin: 12px 0; padding: 14px 16px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 12px; }
.gd2-box h5 { margin: 0 0 8px; color: var(--read-jade-soft); }
.gd2-box ol { margin: 0; padding-left: 20px; } .gd2-box li { margin: 6px 0; font-size: 0.9em; line-height: 1.55; color: var(--read-text); }
.gd2-mini { margin: 4px 0; font-size: 0.9em; color: var(--read-text-soft); } .gd2-mini b { color: var(--read-jade-soft); }
.gd2-dual-imagery { display: grid; gap: 8px; margin-top: 10px; }
.gd2-dual-card { padding: 10px 12px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-surface); }
.gd2-dual-card .gd2-dual-kicker { margin: 0 0 6px; font-size: 0.78em; font-weight: 700; color: var(--read-heading); }
.gd2-dual-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); gap: 6px 12px; }
.gd2-dual-card p { margin: 0; font-size: 0.86em; line-height: 1.5; color: var(--read-text); }
.gd2-dual-card .gd2-dual-lai { margin-top: 6px; padding-top: 6px; border-top: 1px dashed var(--read-rule); font-size: 0.82em; color: var(--read-text-soft); }
.gd2-note { margin: 8px 0 0; font-size: 0.82em; font-style: italic; color: var(--read-text-faint); line-height: 1.5; }
.gd2-years { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0; }
.gd2-year { padding: 5px 12px; background: var(--read-note-bg); border: 1px solid color-mix(in srgb, var(--read-jade) 34%, transparent); border-radius: 16px; font-size: 0.88em; color: var(--read-text); } .gd2-year b { color: var(--read-jade-soft); }
.gd2-hanh h5 { color: var(--read-han); }
.gd2-names { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.gd2-name { padding: 6px 14px; background: var(--read-surface-elevated); border: 1px solid var(--read-border-strong); border-radius: 16px; color: var(--read-han); font-size: 0.95em; }
.gd2-viet { margin: 10px 0 4px; padding: 10px 12px; background: var(--read-cite-bg); border: 1px solid var(--read-border); border-radius: 8px; font-size: 0.86em; color: var(--read-text-soft); line-height: 1.55; }
.gd2-nguon { margin-top: 4px; font-size: 0.82em; font-style: italic; color: var(--read-text-dim); }
@media (max-width: 640px) {
  .gd2-card { padding: 14px; }
  .gd2-mode { flex-wrap: wrap; }
  .gd2-mode button { flex: 1 1 calc(50% - 5px); max-width: none; min-height: 44px; }
  .gd2-form { flex-direction: column; }
  .gd2-person { width: 100%; min-width: 0; box-sizing: border-box; }
  .gd2-in { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .gd2-person :deep(.pp) { width: 100%; min-width: 0; }
  .gd2-person :deep(.pp-sel) { flex: 1; width: 100%; min-width: 120px; min-height: 44px; box-sizing: border-box; }
  .gd2-run { min-height: 44px; }
}
</style>
