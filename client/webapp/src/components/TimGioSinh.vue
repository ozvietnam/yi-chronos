<script setup>
/**
 * Tìm lại giờ sinh (ADR-0033). Ba bước: nói điều còn nhớ → trả lời mấy câu sách dùng để phối kiểm →
 * xem các giờ còn lại. Mọi câu hỏi đều kèm sách và trang; máy không gọi máy viết và không nói "chắc chắn".
 * Mở cho khách chưa đăng nhập. Không lưu gì: chọn một giờ thì chỉ điền vào ô ngày sinh ở trang đầu.
 */
import { computed, onMounted, reactive, ref } from "vue";
import { dungGioSinh } from "../lib/gioSinhChon.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";

const props = defineProps({ ngay: { type: String, default: "" }, gioi: { type: String, default: "" } });
const emit = defineEmits(["chon"]);

const hai = (x) => String(x).padStart(2, "0");
const NAM_NAY = new Date().getFullYear();
const o = reactive({ d: "", m: "", y: "", gioi: ["nam", "nữ"].includes(props.gioi) ? props.gioi : "", mien: "",
  kieu: "gan", gio: "", phut: "0", tu: "", den: "", luc: "" });
const k = /^(\d{4})-(\d{2})-(\d{2})/.exec(props.ngay || "");
if (k) Object.assign(o, { y: k[1], m: String(+k[2]), d: String(+k[3]) });

const buoc = ref("nhap");      // nhap | hoi | ket
const dsLuc = ref([]);
const du = ref(null);          // câu trả lời của máy chủ
const traLoi = reactive({});
const loi = ref("");
const dangTai = ref(false);

const coDoiGio = computed(() => +o.y >= 1943 && +o.y <= 1975);
const KIEU = [
  ["gan", "Giấy tờ hoặc người nhà nói một giờ, nhưng tôi không chắc"],
  ["khoang", "Chỉ biết một khoảng, ví dụ từ 8 đến 10 giờ sáng"],
  ["luc", "Chỉ nghe kể: sinh lúc gà gáy, lúc lên đèn…"],
  ["khong", "Không biết gì về giờ sinh"],
];

onMounted(async () => {
  try {
    const r = await fetch("/api/gio-sinh/luc");
    if (r.ok) {
      const d = await r.json().catch(() => null);
      dsLuc.value = d && typeof d === "object" && !Array.isArray(d) && Array.isArray(d.luc) ? d.luc : [];
    }
  } catch { /* thiếu danh sách thì ô "nghe kể" báo lỗi khi bấm, các kiểu khác vẫn dùng được */ }
});

function kiemNhap() {
  const [y, m, d] = [+o.y, +o.m, +o.d];
  const t = new Date(Date.UTC(y, m - 1, d));
  if (!y || !m || !d || String(o.y).length < 4) return "Xin nhập đủ ngày, tháng, năm sinh.";
  if (t.getUTCMonth() !== m - 1 || t.getUTCDate() !== d || y < 1900 || y > NAM_NAY) return "Ngày này không có trên lịch. Xin xem lại ngày, tháng, năm.";
  if (!o.gioi) return "Xin chọn nam hay nữ. Vài câu hỏi của sách chỉ dành cho nam hoặc nữ.";
  if (o.kieu === "gan" && o.gio === "") return "Xin chọn giờ ghi trên giấy hoặc giờ người nhà nói.";
  if (o.kieu === "khoang" && (o.tu === "" || o.den === "")) return "Xin chọn giờ bắt đầu và giờ kết thúc của khoảng.";
  if (o.kieu === "luc" && !o.luc) return "Xin chọn lúc sinh mà bạn được nghe kể.";
  return "";
}

function than(kemTraLoi) {
  const biet = { kieu: o.kieu };
  if (o.kieu === "gan") biet.gio = `${hai(o.gio)}:${hai(o.phut)}`;
  if (o.kieu === "khoang") Object.assign(biet, { tu: `${hai(o.tu)}:00`, den: `${hai(o.den)}:00` });
  if (o.kieu === "luc") biet.luc = o.luc;
  const b = { ngay: `${o.y}-${hai(o.m)}-${hai(o.d)}`, gioi: o.gioi, mien: coDoiGio.value && o.mien ? o.mien : null, biet };
  if (kemTraLoi) b.tra_loi = { ...traLoi };
  return b;
}

async function goi(kemTraLoi) {
  loi.value = kiemNhap();
  if (loi.value) return;
  dangTai.value = true;
  try {
    const r = await fetch("/api/gio-sinh/tim", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(than(kemTraLoi)) });
    const raw = await r.json().catch(() => null);
    const d = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
    if (!r.ok || !Array.isArray(d.ung_vien) || !d.ung_vien.length) { loi.value = loiDeHieu(r.ok ? 500 : r.status, typeof d.detail === "string" ? "Chưa tìm được. Xin xem lại ngày và giờ đã nhập." : ""); return; }
    du.value = d;
    if (!kemTraLoi) Object.keys(traLoi).forEach((x) => delete traLoi[x]);
    buoc.value = d.ket_qua ? "ket" : "hoi";
  } catch {
    loi.value = loiDeHieu(0);
  } finally {
    dangTai.value = false;
  }
}

const uv = (ma) => du.value?.ung_vien.find((u) => u.ma === ma);
const tenGio = (u) => `giờ ${u.ten} (${u.khoang})`;
const taLa = (u) => `Mệnh đóng ở cung ${u.menh}${u.chinh_tinh.length ? `, có ${u.chinh_tinh.join(", ")}` : ", không có chính tinh"}; Thân ở cung ${u.than_cu}.`;
const soDaTraLoi = computed(() => Object.keys(traLoi).length);
// Câu đầu tiên của phần kiểm thêm (vòng Thái Tuế, cung Thân, các quãng mười năm đã qua): đặt một dòng dẫn trước nó.
const dauThem = computed(() => (du.value?.cau_hoi || []).findIndex((c) => c.nhom === "them"));
const trang = (t) => (/^\d/.test(t) ? "tr. " : "") + t;

const dong = computed(() => {
  const kq = du.value?.ket_qua;
  if (!kq) return [];
  const giu = new Set(kq.con_lai);
  return kq.xep_hang.map((x) => ({ ...x, uv: uv(x.ma), giu: giu.has(x.ma), hop: x.ly_do.filter((l) => l.hop).length }));
});
const dongChinh = computed(() => dong.value.filter((x) => x.giu));
const dongPhu = computed(() => dong.value.filter((x) => !x.giu));
const tieuDe = computed(() => {
  const kq = du.value?.ket_qua;
  if (!kq) return "";
  const dau = uv(kq.dau);
  const cac = kq.con_lai.map((m) => `giờ ${uv(m).ten}`).join(", ");
  return {
    mot_gio: `Với điều bạn nhớ, chỉ có một giờ để xét: ${tenGio(dau)}.`,
    nghieng_ro: `Các câu trả lời nghiêng rõ về ${tenGio(dau)}.`,
    nghieng: `Các câu trả lời hơi nghiêng về ${tenGio(dau)}, chưa rõ hẳn.`,
    chua_tach: `Chưa tách được. Còn ${kq.con_lai.length} giờ gần ngang nhau: ${cac}.`,
    chua_tra_loi: "Bạn chưa chọn câu nào nghiêng về một giờ, nên máy chưa nói được gì.",
  }[kq.muc];
});
const loiKhuyen = computed(() => ({
  mot_gio: "Nếu vẫn ngờ giờ này, hãy quay lại và chọn “Giấy tờ hoặc người nhà nói một giờ, nhưng tôi không chắc” để so với giờ kế bên.",
  nghieng_ro: "Hãy mở lá số giờ này và đọc phần Mệnh, Phụ Mẫu, Huynh Đệ xem có đúng với đời mình không.",
  nghieng: "Chưa đủ rõ để bỏ giờ còn lại. Nên mở lá số của cả hai giờ dưới đây rồi so với đời mình trước khi chọn.",
  chua_tach: "Hãy mở lá số của từng giờ mà so với đời mình: tính nết, cha mẹ, anh chị em, những năm có việc lớn.",
  chua_tra_loi: "Quay lại trả lời ít nhất câu đầu tiên, hoặc mở lá số từng giờ mà so.",
}[du.value?.ket_qua?.muc] || ""));

function chon(u) {
  const c = { sinh: u.giay || u.ma, gioi: o.gioi, gio: u.ten, timezone: u.timezone, daLui: !!u.giay && u.giay !== u.ma };
  dungGioSinh(c);
  emit("chon", c);
}
</script>

<template>
  <div class="tgs reading-surface">
    <h2>Tìm lại giờ sinh</h2>

    <form v-if="buoc === 'nhap'" novalidate @submit.prevent="goi(false)">
      <p>Cho biết điều bạn còn nhớ. Máy lập lá số Tử Vi cho từng giờ còn phân vân, rồi hỏi vài câu mà sách dùng để phân biệt các lá ấy.</p>
      <p class="tgs-nhan">Ngày sinh, theo dương lịch</p>
      <div class="tgs-ngay">
        <label>Ngày<select v-model="o.d" aria-label="Ngày sinh"><option value="" disabled>–</option><option v-for="n in 31" :key="n" :value="String(n)">{{ n }}</option></select></label>
        <label>Tháng<select v-model="o.m" aria-label="Tháng sinh"><option value="" disabled>–</option><option v-for="n in 12" :key="n" :value="String(n)">{{ n }}</option></select></label>
        <label>Năm<input v-model.trim="o.y" type="text" inputmode="numeric" maxlength="4" placeholder="1990" aria-label="Năm sinh" /></label>
      </div>
      <fieldset class="tgs-chon ngang">
        <legend>Giới tính</legend>
        <label v-for="g in ['nam', 'nữ']" :key="g" :class="{ on: o.gioi === g }"><input v-model="o.gioi" type="radio" name="tgs-gioi" :value="g" />{{ g === "nam" ? "Nam" : "Nữ" }}</label>
      </fieldset>

      <fieldset v-if="coDoiGio" class="tgs-chon ngang">
        <legend>Sinh ở miền nào?</legend>
        <label :class="{ on: o.mien === 'bac' }"><input v-model="o.mien" type="radio" name="tgs-mien" value="bac" />Miền Bắc (từ Vĩnh Linh trở ra)</label>
        <label :class="{ on: o.mien === 'nam' }"><input v-model="o.mien" type="radio" name="tgs-mien" value="nam" />Miền Nam</label>
        <label :class="{ on: o.mien === '' }"><input v-model="o.mien" type="radio" name="tgs-mien" value="" />Không rõ</label>
        <p class="tgs-phu">Từ 1943 đến 1975 đồng hồ ở Việt Nam có lúc chạy sớm một, hai giờ, mỗi miền một khác. Giờ ghi trên giấy khai sinh là giờ đồng hồ lúc ấy, máy sẽ lùi lại trước khi lập lá số.</p>
      </fieldset>

      <fieldset class="tgs-chon">
        <legend>Bạn còn biết gì về giờ sinh?</legend>
        <label v-for="[ma, nhan] in KIEU" :key="ma" :class="{ on: o.kieu === ma }"><input v-model="o.kieu" type="radio" name="tgs-kieu" :value="ma" />{{ nhan }}</label>
      </fieldset>
      <div v-if="o.kieu === 'gan'" class="tgs-ngay">
        <label>Giờ<select v-model="o.gio" aria-label="Giờ được nghe nói"><option value="" disabled>–</option><option v-for="n in 24" :key="n" :value="String(n - 1)">{{ n - 1 }} giờ</option></select></label>
        <label>Phút<select v-model="o.phut" aria-label="Phút được nghe nói"><option v-for="n in 12" :key="n" :value="String((n - 1) * 5)">{{ hai((n - 1) * 5) }}</option></select></label>
      </div>
      <div v-else-if="o.kieu === 'khoang'" class="tgs-ngay">
        <label>Từ<select v-model="o.tu" aria-label="Từ mấy giờ"><option value="" disabled>–</option><option v-for="n in 24" :key="n" :value="String(n - 1)">{{ n - 1 }} giờ</option></select></label>
        <label>Đến<select v-model="o.den" aria-label="Đến mấy giờ"><option value="" disabled>–</option><option v-for="n in 24" :key="n" :value="String(n - 1)">{{ n - 1 }} giờ</option></select></label>
      </div>
      <div v-else-if="o.kieu === 'luc'" class="tgs-ngay">
        <label class="rong">Lúc sinh<select v-model="o.luc" aria-label="Lúc sinh nghe kể"><option value="" disabled>–</option><option v-for="l in dsLuc" :key="l.ma" :value="l.ma">{{ l.nhan }}</option></select></label>
      </div>
      <p v-else class="tgs-phu">Không biết gì thì máy phải xét cả mười hai giờ. Phép của sách chỉ đủ sức tách hai giờ liền nhau, nên kết quả thường còn lại vài giờ để bạn tự so.</p>

      <p v-if="loi" role="alert" class="tgs-loi">{{ loi }}</p>
      <div class="tgs-nut"><button type="submit" class="chinh" :disabled="dangTai">{{ dangTai ? "Đang lập lá số…" : "Tìm giờ sinh" }}</button></div>
    </form>

    <template v-else>
      <section v-if="du.doi_gio" class="tgs-ghi">
        <h3>Đồng hồ năm {{ o.y }} chạy sớm {{ du.doi_gio.tru }} giờ</h3>
        <p>{{ du.doi_gio.dong_ho }} theo đồng hồ lúc ấy là <b>{{ du.doi_gio.gio_lap_la }}</b> khi lập lá số<template v-if="du.doi_gio.lui_ngay">, thuộc ngày hôm trước</template>. Các giờ bên dưới đều là giờ đã lùi lại.</p>
        <p>{{ du.doi_gio.ly_do }}</p>
        <p v-if="du.doi_gio.khac.length">Chỗ này các nguồn chưa thống nhất, nên máy xét thêm trường hợp đồng hồ chạy sớm {{ du.doi_gio.khac.join(" hoặc ") }} giờ.</p>
        <p class="tgs-phu">Nguồn: {{ du.doi_gio.nguon.map((n) => n.hien).join("; ") }}.</p>
      </section>

      <form v-if="buoc === 'hoi'" novalidate @submit.prevent="goi(true)">
        <p>Còn {{ du.ung_vien.length }} giờ để xét. Mỗi giờ cho một lá số khác nhau:</p>
        <ul class="tgs-uv">
          <li v-for="u in du.ung_vien" :key="u.ma"><b>Giờ {{ u.ten }}</b> ({{ u.khoang }}). {{ taLa(u) }}</li>
        </ul>
        <p>Trả lời theo con người bạn từ trước tới nay, đừng theo điều mình mong. Câu nào không rõ thì chọn “Khó nói”.</p>
        <template v-for="(c, i) in du.cau_hoi" :key="c.ma">
          <p v-if="i === dauThem" class="tgs-them">Phần kiểm thêm. Mấy câu từ đây trở xuống sách chỉ bảo xét thêm khi cần, nên máy tính mỗi câu nhẹ hơn các câu chính. Chúng giúp nhiều nhất khi còn hơn hai giờ để xét. Câu nào không rõ thì chọn “Khó nói”.</p>
          <fieldset class="tgs-chon tgs-cau">
            <legend>{{ i + 1 }}. {{ c.cau }}<small v-if="c.tuy_chon"> (không rõ thì bỏ qua)</small></legend>
            <label v-for="l in c.lua_chon" :key="l.gia_tri" :class="{ on: traLoi[c.ma] === l.gia_tri }"><input v-model="traLoi[c.ma]" type="radio" :name="`tgs-${c.ma}`" :value="l.gia_tri" />{{ l.nhan }}</label>
            <details>
              <summary>Vì sao hỏi câu này</summary>
              <p>{{ c.vi_sao }}</p>
              <!-- `thuat`: ý của sách do trang rút gọn lại, không phải câu chép nguyên, nên không đặt trong ngoặc kép -->
              <blockquote v-for="(n, j) in c.nguon" :key="j"><template v-if="n.thuat">Ý sách: {{ n.cau }}</template><template v-else>“{{ n.cau }}”</template><cite>«{{ n.sach }}», {{ n.tac_gia }}, {{ trang(n.trang) }}</cite></blockquote>
            </details>
          </fieldset>
        </template>
        <p v-if="loi" role="alert" class="tgs-loi">{{ loi }}</p>
        <div class="tgs-nut">
          <button type="submit" class="chinh" :disabled="dangTai || !soDaTraLoi">{{ dangTai ? "Đang so…" : "Xem kết quả" }}</button>
          <button type="button" @click="buoc = 'nhap'">Sửa điều đã nhập</button>
        </div>
      </form>

      <section v-else class="tgs-ket">
        <p class="tgs-tieu-de" role="status">{{ tieuDe }}</p>
        <p>{{ loiKhuyen }}</p>
        <article v-for="x in dongChinh" :key="x.ma" class="tgs-gio">
          <h3>Giờ {{ x.uv.ten }} <small>{{ x.uv.khoang }}</small></h3>
          <p>{{ taLa(x.uv) }}</p>
          <p v-if="x.ly_do.length">Hợp {{ x.hop }} trên {{ x.ly_do.length }} câu bạn trả lời:</p>
          <ul v-if="x.ly_do.length">
            <li v-for="l in x.ly_do" :key="l.ma" :class="l.hop ? 'hop' : 'trai'">{{ l.hop ? "Hợp" : "Trái" }}: {{ l.tra_loi }}</li>
          </ul>
          <button type="button" class="chinh" @click="chon(x.uv)">Dùng giờ {{ x.uv.ten }} để xem lá số</button>
        </article>
        <details v-if="dongPhu.length" class="tgs-phu-gio">
          <summary>{{ dongPhu.length }} giờ còn lại, ít hợp hơn</summary>
          <ul>
            <li v-for="x in dongPhu" :key="x.ma">Giờ {{ x.uv.ten }} ({{ x.uv.khoang }}): hợp {{ x.hop }} trên {{ x.ly_do.length }} câu.
              <button type="button" class="link" @click="chon(x.uv)">Dùng giờ này</button></li>
          </ul>
        </details>
        <p class="tgs-phu">{{ du.luu_y }}</p>
        <details class="tgs-sach">
          <summary>Sách còn ghi những cách khác, máy chưa dùng để chấm</summary>
          <div v-for="(y, i) in du.sach_con_ghi" :key="i">
            <p>{{ y.y }}</p>
            <blockquote><template v-if="y.nguon.thuat">Ý sách: {{ y.nguon.cau }}</template><template v-else>“{{ y.nguon.cau }}”</template><cite>«{{ y.nguon.sach }}», {{ y.nguon.tac_gia }}, {{ trang(y.nguon.trang) }}</cite></blockquote>
            <p class="tgs-phu">Vì sao chưa chấm: {{ y.vi_sao_khong_cham }}</p>
          </div>
        </details>
        <div class="tgs-nut">
          <button v-if="du.cau_hoi.length" type="button" @click="buoc = 'hoi'">Sửa câu trả lời</button>
          <button type="button" @click="buoc = 'nhap'">Làm lại từ đầu</button>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.tgs { padding: 4px 2px 8px; color: var(--read-text); }
.tgs h2 { margin: 0 0 8px; font-family: var(--font-display); color: var(--read-heading); }
.tgs h3 { margin: 0 0 6px; font-family: var(--font-display); color: var(--read-heading); }
.tgs h3 small, .tgs legend small { font-weight: 400; color: var(--read-text-dim); font-variant-numeric: tabular-nums; }
.tgs p { margin: 0 0 10px; line-height: 1.65; }
.tgs-nhan, .tgs legend { margin: 14px 0 6px; padding: 0; font-weight: 600; color: var(--read-heading); }
.tgs-ngay { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 6px; }
.tgs-ngay label { display: flex; flex-direction: column; gap: 4px; font-size: 0.9rem; color: var(--read-text-dim); min-width: 0; }
.tgs-ngay label.rong { grid-column: 1 / -1; }
.tgs select, .tgs input[type="text"] { width: 100%; min-height: 46px; margin: 0; padding: 8px 10px; font-size: 16px; font-family: inherit; font-variant-numeric: tabular-nums;
  color: var(--read-text); background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; box-sizing: border-box; }
.tgs-chon { border: 0; margin: 0 0 4px; padding: 0; display: flex; flex-direction: column; gap: 8px; min-width: 0; }
.tgs-chon.ngang { flex-direction: row; flex-wrap: wrap; }
.tgs-chon > label { display: flex; align-items: center; gap: 10px; min-height: 46px; padding: 8px 14px; border: 1px solid var(--read-border);
  border-radius: 8px; cursor: pointer; box-sizing: border-box; }
.tgs-chon > label.on { border-color: var(--read-rule); background: var(--read-cite-bg); color: var(--read-heading); }
.tgs-chon input { flex: none; width: auto; min-height: 0; margin: 0; accent-color: var(--read-rule); }
.tgs-chon.ngang .tgs-phu { flex: 1 1 100%; }
.tgs-cau { margin-top: 6px; padding-top: 6px; border-top: 1px solid var(--read-border); }
.tgs-them { margin: 18px 0 4px; padding: 10px 14px; border-left: 2px solid var(--read-note-accent); background: var(--read-note-bg); font-size: 0.95rem; }
.tgs-phu { font-size: 0.875rem; color: var(--read-text-dim); }
.tgs-loi { color: var(--read-vermilion-text); }
.tgs-ghi, .tgs-gio { margin: 0 0 14px; padding: 12px 14px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-bg-soft); font-variant-numeric: tabular-nums; }
.tgs-ghi { border-left: 2px solid var(--read-note-accent); background: var(--read-note-bg); }
.tgs-uv, .tgs-gio ul, .tgs-phu-gio ul { margin: 0 0 10px; padding-left: 20px; }
.tgs-gio li.trai { color: var(--read-text-dim); }
.tgs-tieu-de { font-family: var(--font-display); font-size: 1.15em; font-weight: 700; color: var(--read-heading); }
.tgs details { margin: 4px 0 10px; }
.tgs summary { cursor: pointer; color: var(--read-link); min-height: 32px; }
.tgs blockquote { margin: 6px 0; padding: 8px 12px; border-left: 2px solid var(--read-cite-accent); background: var(--read-cite-bg); }
.tgs cite { display: block; margin-top: 4px; font-size: 0.875rem; font-style: normal; color: var(--read-text-dim); }
.tgs-nut { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }
.tgs button { min-height: 46px; padding: 10px 18px; border: 1px solid var(--read-border); border-radius: 8px; background: transparent;
  color: var(--read-text); font: inherit; cursor: pointer; }
.tgs button.chinh { background: var(--read-han); border-color: var(--read-han); color: var(--read-bg); font-weight: 700; }
.tgs button:disabled { opacity: 0.55; cursor: default; }
.tgs button.link { min-height: 32px; padding: 0 4px; border-color: transparent; color: var(--read-link); text-decoration: underline; }
@media (max-width: 560px) { .tgs-nut .chinh, .tgs-gio .chinh { flex: 1 1 100%; width: 100%; } }
</style>
