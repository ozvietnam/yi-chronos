<script setup>
// Trang "Vũ trụ hiện tại" kể một mạch cho người mới:
//   1. trên trời có ba vòng quay đo được,
//   2. lịch ghi ba vòng ấy thành bốn trụ,
//   3. sách gắn mười hai quẻ với mười hai tháng,
//   4. mỗi môn đọc bốn trụ theo cách riêng,
//   5. lá số của bạn là bức ảnh ấy chụp lúc bạn sinh,
//   6. nhìn tận mắt trên cảnh 3D, 7. bốn điều chiêm nghiệm khi tám môn nằm chung một vòng.
// Số đo do máy chủ tính từ bảng JPL và lịch thiên văn; câu nói về nghĩa đều kèm trang sách.
import { computed, ref, watch } from "vue";
import { ArrowRight } from "lucide-vue-next";

import { chupLuc } from "../../lib/api";
import { muiCua } from "../../lib/dongHo.js";
import { activePerson } from "../../stores/userDataStore.js";
import ChiemNghiem from "./ChiemNghiem.vue";
import QueHinh from "./QueHinh.vue";
import VongNam from "./VongNam.vue";
import VongNgay from "./VongNgay.vue";
import VongThang from "./VongThang.vue";
import {
  MAU, TEN_THIEN_THE, buocMaiHoa, cauMoDau, docChenh, docDoDai, docGio, docNgay, docNgayNgan, docSo,
  docSoNgay, duongTrang, gioNgayDai, soVoiLucSinh, tenNgayAm, tenThangAm, viTriThienThe,
} from "./logic.js";

const props = defineProps({
  universe: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  now: { type: Date, default: () => new Date() },
});
const emit = defineEmits(["mo-tab", "xem-vanh"]);

// Từ mục chiêm nghiệm bấm "Bật vành": báo cho cảnh 3D rồi cuộn tới đó.
const khongGian = ref(null);
function xemVanh(ids) {
  emit("xem-vanh", ids);
  const em = !window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches;
  khongGian.value?.scrollIntoView?.({ behavior: em ? "smooth" : "auto", block: "start" });
}

const luc = computed(() => props.universe?.luc || null);
const sky = computed(() => props.universe?.sky || null);
const que = computed(() => props.universe?.yi_state || null);

const MAU_VONG = { mat_troi: MAU.matTroi, trai_dat: MAU.traiDat, dem: MAU.dem };
const TEN_VONG = { mat_troi: "từ vòng năm", trai_dat: "từ vòng ngày", dem: "chỉ là đếm" };

// --- Câu mở đầu -------------------------------------------------------------------------
const tenNgay = computed(() => {
  if (!luc.value) return "";
  const tr = luc.value.mat_trang;
  const ngay = tr.ngay_am === 15 ? "Ngày rằm" : `Ngày ${tenNgayAm(tr.ngay_am)}`;
  return `${ngay} tháng ${tenThangAm(tr.thang_am)}${tr.thang_nhuan ? " nhuận" : ""} năm ${tr.nam_am_can_chi}`;
});
const dongThoiGian = computed(() => {
  if (!luc.value) return "";
  const l = luc.value.luc;
  return `${l.thu}, ${docNgay(l.dia_phuong)} dương lịch, số liệu lúc ${docGio(l.dia_phuong)}`;
});
const moDau = computed(() => cauMoDau(luc.value));

// Giờ đồng hồ đang chạy, theo múi giờ của bức ảnh, để kim vòng ngày nhích từng phút.
const gioDongHo = computed(() => {
  const vung = luc.value?.luc?.mui_gio || "Asia/Ho_Chi_Minh";
  try {
    const phan = new Intl.DateTimeFormat("en-GB", { timeZone: vung, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(props.now);
    const lay = (loai) => Number(phan.find((p) => p.type === loai)?.value || 0);
    return lay("hour") + lay("minute") / 60;
  } catch {
    return props.now.getHours() + props.now.getMinutes() / 60;
  }
});

// --- Mười hai quẻ của mười hai tháng ----------------------------------------------------
const THU_TU_THANG = [11, 12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const queThang = computed(() => {
  const bang = luc.value?.muoi_hai_que || [];
  return THU_TU_THANG.map((t) => bang.find((q) => q.thang_am === t)).filter(Boolean);
});
const thangChon = ref(null);
const thangDangXem = computed(() => thangChon.value ?? luc.value?.mat_trang?.thang_am ?? null);
const queDangXem = computed(() => queThang.value.find((q) => q.thang_am === thangDangXem.value) || null);
watch(() => luc.value?.mat_trang?.thang_am, () => { thangChon.value = null; });

// Đường cong độ dài ngày suốt một năm, bắt đầu từ nửa tháng trước Đông chí, cho đúng vĩ độ đang xem.
const duongNgayDai = computed(() => {
  const viDo = luc.value?.luc?.lat ?? 21.03;
  const mau = [];
  for (let k = 0; k <= 72; k += 1) mau.push({ x: (k * 5) / 30, gio: gioNgayDai(255 + k * 5, viDo) });
  const nho = Math.min(...mau.map((m) => m.gio));
  const lon = Math.max(...mau.map((m) => m.gio));
  const y = (gio) => 0.88 - ((gio - nho) / Math.max(lon - nho, 0.001)) * 0.76;
  const diem = mau.map((m) => `${m.x.toFixed(3)},${y(m.gio).toFixed(3)}`).join(" ");
  return { net: diem, nen: `0,1 ${diem} 12,1`, nho, lon };
});
const loiNgayDai = computed(() => {
  const chenh = luc.value?.mat_troi?.so_voi_hom_qua_giay;
  if (chenh == null) return "";
  if (chenh > 0) return "Đo hôm nay: ngày đang dài ra.";
  if (chenh < 0) return "Đo hôm nay: ngày đang ngắn lại.";
  return "Đo hôm nay: ngày dài bằng hôm qua, đang ở điểm đổi chiều.";
});

// --- Mỗi môn đọc phút này ---------------------------------------------------------------
const tru = (ten) => luc.value?.bon_tru?.find((b) => b.tru === ten)?.can_chi || "--";
const maiHoa = computed(() => buocMaiHoa(luc.value?.mai_hoa?.phep_tinh));
const thienThe = computed(() => (sky.value?.bodies || []).map((b) => ({ ...b, tenVi: TEN_THIEN_THE[b.name] || b.name, viTri: viTriThienThe(b) })));
const timThe = (ten) => thienThe.value.find((b) => b.name === ten);

// --- Với bạn: bức ảnh lúc sinh đặt cạnh bức ảnh lúc này ----------------------------------
const sinh = ref(null);
const dangChupSinh = ref(false);
const loiSinh = ref("");
let lanGoi = 0;
async function chupLucSinh() {
  const nguoi = activePerson.value;
  const at = nguoi?.birth_datetime_local;
  const lan = (lanGoi += 1);
  sinh.value = null;
  loiSinh.value = "";
  if (!at) return;
  dangChupSinh.value = true;
  try {
    const timezone = nguoi.timezone && nguoi.timezone !== "Asia/Ho_Chi_Minh"
      ? nguoi.timezone
      : muiCua(at);
    const kq = await chupLuc({ at, timezone });
    if (lan === lanGoi) sinh.value = kq; // đổi người giữa chừng thì bỏ câu trả lời về trễ
  } catch {
    if (lan === lanGoi) loiSinh.value = "Chưa tính được bầu trời lúc sinh. Bạn thử bấm Làm mới.";
  } finally {
    if (lan === lanGoi) dangChupSinh.value = false;
  }
}
watch(
  () => [
    activePerson.value?.person_key ?? activePerson.value?.id,
    activePerson.value?.birth_datetime_local,
    activePerson.value?.timezone,
    muiCua(activePerson.value?.birth_datetime_local),
  ],
  chupLucSinh,
  { immediate: true },
);

const tenNguoi = computed(() => activePerson.value?.name || activePerson.value?.display_name || "bạn");
const soSanh = computed(() => soVoiLucSinh(sinh.value?.luc, luc.value, sinh.value?.sky, sky.value));
const hangSoSanh = computed(() => {
  const a = sinh.value?.luc;
  const b = luc.value;
  if (!a || !b) return [];
  const am = (x) => `${tenNgayAm(x.mat_trang.ngay_am)} tháng ${tenThangAm(x.mat_trang.thang_am)}, ${x.mat_trang.ten_pha.toLowerCase()}`;
  const hang = [
    { nhan: "Mặt trời", mau: MAU.matTroi, sinh: `tiết ${a.mat_troi.tiet_khi.ten}, ${docSo(a.mat_troi.kinh_do)}°`, nay: `tiết ${b.mat_troi.tiet_khi.ten}, ${docSo(b.mat_troi.kinh_do)}°` },
    { nhan: "Mặt trăng", mau: MAU.matTrang, sinh: am(a), nay: am(b), trang: true },
    { nhan: "Giờ", mau: MAU.traiDat, sinh: `giờ ${a.trai_dat.gio_chi}`, nay: `giờ ${b.trai_dat.gio_chi}` },
  ];
  for (const t of b.bon_tru) {
    hang.push({ nhan: `Trụ ${t.ten.toLowerCase()}`, mau: MAU_VONG[t.vong], sinh: a.bon_tru.find((x) => x.tru === t.tru)?.can_chi, nay: t.can_chi });
  }
  return hang;
});
const trangSinh = computed(() => (sinh.value ? duongTrang(sinh.value.luc.mat_trang.goc_voi_mat_troi, 9, 10, 10) : ""));
const trangNay = computed(() => (luc.value ? duongTrang(luc.value.mat_trang.goc_voi_mat_troi, 9, 10, 10) : ""));
</script>

<template>
  <div class="vu-tru">
    <p v-if="loading && !luc" class="dang-tai" role="status">Đang đo bầu trời…</p>

    <template v-if="luc">
      <!-- Mở đầu: phút này, bằng lời thường -->
      <header class="mo-dau">
        <p class="nhan-nho">{{ dongThoiGian }}</p>
        <h2>{{ tenNgay }}</h2>
        <p class="cau-mo">{{ moDau.join(" ") }}</p>
        <p v-if="luc.luc.qua_gio_ty" class="qua-ty">
          Đã qua 23 giờ, tức đã vào giờ Tý. Lối tính can chi coi giờ Tý là mở đầu ngày mới, nên trang này tính sang ngày
          {{ tenNgayAm(luc.mat_trang.ngay_am) }}. Tờ lịch treo tường vẫn ghi ngày
          {{ tenNgayAm(luc.luc.qua_gio_ty.ngay_am_tren_lich) }} tháng {{ tenThangAm(luc.luc.qua_gio_ty.thang_am_tren_lich) }} cho tới nửa đêm.
        </p>
        <dl class="hom-nay">
          <div :style="{ '--mau': MAU.matTroi }">
            <dt>Tiết khí</dt>
            <dd>{{ luc.mat_troi.tiet_khi.ten }}</dd>
            <small>{{ docSoNgay(luc.mat_troi.tiet_ke.con_ngay) }} nữa sang {{ luc.mat_troi.tiet_ke.ten }} ({{ docNgayNgan(luc.mat_troi.tiet_ke.luc) }})</small>
          </div>
          <div :style="{ '--mau': MAU.matTrang }">
            <dt>Trăng</dt>
            <dd>{{ tenNgayAm(luc.mat_trang.ngay_am) }} âm, sáng {{ docSo(luc.mat_trang.phan_sang * 100, 0) }}%</dd>
            <small>Trăng tròn kế {{ docNgayNgan(luc.mat_trang.trang_tron_ke) }}, trăng non kế {{ docNgayNgan(luc.mat_trang.trang_non_ke) }}</small>
          </div>
          <div :style="{ '--mau': MAU.traiDat }">
            <dt>Ngày dài</dt>
            <dd>{{ docDoDai(luc.mat_troi.ngay_dai_giay) }}</dd>
            <small>Mọc {{ docGio(luc.mat_troi.moc) }}, lặn {{ docGio(luc.mat_troi.lan) }}; {{ docChenh(luc.mat_troi.so_voi_hom_qua_giay) }}</small>
          </div>
          <div v-if="luc.tu_truong" :style="{ '--mau': MAU.dem }">
            <dt>Từ trường Trái đất</dt>
            <dd>{{ luc.tu_truong.ten }}</dd>
            <small>Chỉ số Kp {{ docSo(luc.tu_truong.kp) }} trên thang 9, đo bởi NOAA</small>
          </div>
        </dl>
      </header>

      <!-- 1. Ba vòng quay -->
      <section class="khoi" aria-labelledby="vt-1">
        <p class="buoc">1 · Trên trời</p>
        <h3 id="vt-1">Ba vòng quay có thật</h3>
        <p class="dan">
          Mọi thứ ở trang này bắt đầu từ ba chuyển động đo được bằng kính thiên văn. Âm lịch và can chi của ông bà mình là cuốn sổ ghi lại ba vòng ấy.
        </p>
        <div class="ba-vong">
          <article class="vong-the" :style="{ '--mau': MAU.matTroi }">
            <header><i></i><div><h4>Vòng năm</h4><p>Trái đất quanh Mặt trời, 365 ngày</p></div></header>
            <VongNam :mat-troi="luc.mat_troi" :tiet="luc.hai_bon_tiet" :que="luc.muoi_hai_que" :thang-am="luc.mat_trang.thang_am" />
            <p>
              Nhìn từ Trái đất, Mặt trời mỗi ngày nhích gần 1° trên nền sao. Cứ đủ 15° là sang một <b>tiết khí</b>.
              Đang ở tiết {{ luc.mat_troi.tiet_khi.ten }}, {{ docSoNgay(luc.mat_troi.tiet_ke.con_ngay) }} nữa sang {{ luc.mat_troi.tiet_ke.ten }}.
            </p>
            <p class="lay-ra">Lịch lấy ra: <span>tiết khí</span><span>trụ Tháng</span><span>trụ Năm</span></p>
          </article>

          <article class="vong-the" :style="{ '--mau': MAU.matTrang }">
            <header><i></i><div><h4>Vòng tháng</h4><p>Mặt trăng quanh Trái đất, 29 ngày rưỡi</p></div></header>
            <VongThang :mat-trang="luc.mat_trang" />
            <p>
              Trăng đang cách Mặt trời {{ docSo(luc.mat_trang.goc_voi_mat_troi, 0) }}° trên bầu trời; càng gần 180° càng tròn.
              Ngày trăng non là <b>mồng Một</b>, giữa tháng là rằm. Tháng này có {{ luc.mat_trang.so_ngay_thang }} ngày.
            </p>
            <p class="lay-ra">Lịch lấy ra: <span>ngày âm</span><span>tháng âm</span></p>
          </article>

          <article class="vong-the" :style="{ '--mau': MAU.traiDat }">
            <header><i></i><div><h4>Vòng ngày</h4><p>Trái đất tự quay, 24 tiếng</p></div></header>
            <VongNgay :trai-dat="luc.trai_dat" :mat-troi="luc.mat_troi" :gio="gioDongHo" />
            <p>
              Một vòng quay chia làm mười hai <b>giờ</b>, gọi theo mười hai chi, mỗi giờ dài hai tiếng. Giờ Tý bắt đầu từ 23 giờ đêm, giờ Ngọ là giữa trưa.
            </p>
            <p class="lay-ra">Lịch lấy ra: <span>trụ Giờ</span></p>
          </article>
        </div>
      </section>

      <!-- 2. Bốn trụ -->
      <section class="khoi" aria-labelledby="vt-2">
        <p class="buoc">2 · Trong lịch</p>
        <h3 id="vt-2">Bốn trụ của phút này</h3>
        <p class="dan">Ghép ba vòng lại, lịch gọi tên phút này bằng bốn cặp chữ, mỗi cặp một can một chi. Người xưa gọi đó là bốn trụ.</p>
        <div class="bon-tru">
          <article v-for="t in luc.bon_tru" :key="t.tru" class="tru" :style="{ '--mau': MAU_VONG[t.vong] }">
            <p class="tru-ten">{{ t.ten }}</p>
            <p class="tru-chu">{{ t.can_chi }}</p>
            <p class="tru-tu"><i></i>{{ TEN_VONG[t.vong] }}</p>
            <p class="tru-cach">{{ t.cach }}</p>
            <p v-if="t.ghi_chu" class="tru-ghi">{{ t.ghi_chu }}</p>
            <details v-if="t.cau" class="can-cu">
              <summary>Sách ghi</summary>
              <blockquote>{{ t.cau }}</blockquote>
              <cite>{{ t.sach }}, trang {{ t.trang }}</cite>
            </details>
          </article>
        </div>
        <p class="nhan-manh">
          Một em bé chào đời đúng phút này sẽ mang bốn trụ ấy suốt đời. Lá số của bạn cũng vậy: đó là bức ảnh của ba vòng quay, chụp vào lúc bạn sinh.
        </p>
      </section>

      <!-- 3. Mười hai quẻ -->
      <section class="khoi" aria-labelledby="vt-3">
        <p class="buoc">3 · Trong sách</p>
        <h3 id="vt-3">Mười hai quẻ đi theo Mặt trời</h3>
        <p class="dan">
          Kinh Dịch gắn mỗi tháng âm lịch với một quẻ. Từ Đông chí ngày dài dần, mỗi tháng thêm một vạch liền (hào dương) từ dưới lên.
          Từ Hạ chí ngày ngắn dần, mỗi tháng thêm một vạch đứt (hào âm).
        </p>
        <figure class="que-nam">
          <div class="que-luoi">
            <svg class="duong-cong" viewBox="0 0 12 1" preserveAspectRatio="none" aria-hidden="true">
              <polygon :points="duongNgayDai.nen" />
              <polyline :points="duongNgayDai.net" />
            </svg>
            <button
              v-for="q in queThang" :key="q.thang_am" type="button"
              :class="['que-cot', { 'dang-xem': q.thang_am === thangDangXem, 'thang-nay': q.thang_am === luc.mat_trang.thang_am }]"
              :aria-pressed="q.thang_am === thangDangXem"
              @click="thangChon = q.thang_am"
            >
              <QueHinh :hao="q.hao" :rong="30" :ten="q.ten" />
              <b>{{ q.ten }}</b>
              <small>tháng {{ q.thang_am === 1 ? "Giêng" : q.thang_am === 12 ? "Chạp" : q.thang_am }}</small>
            </button>
          </div>
          <div v-if="queDangXem" class="que-loi">
            <p class="que-loi-dau">
              <span v-if="queDangXem.thang_am === luc.mat_trang.thang_am">Tháng này, tháng {{ tenThangAm(queDangXem.thang_am) }}: </span>
              <span v-else>Tháng {{ tenThangAm(queDangXem.thang_am) }}: </span>
              <b>quẻ {{ queDangXem.ten }}</b>
            </p>
            <blockquote>{{ queDangXem.cau }}</blockquote>
            <cite>{{ queDangXem.loi_cua }}. {{ luc.nguon.sach_que_thang }}, trang {{ queDangXem.trang }}</cite>
            <p v-if="queDangXem.thang_am === luc.mat_trang.thang_am && loiNgayDai" class="que-do">
              {{ loiNgayDai }} Hôm nay {{ docDoDai(luc.mat_troi.ngay_dai_giay) }}, {{ docChenh(luc.mat_troi.so_voi_hom_qua_giay) }}.
            </p>
          </div>
          <figcaption>
            Quẻ nào ứng tháng nào: theo sách. Đường cong phía sau là độ dài ngày quanh năm ở vĩ độ đang xem
            (từ {{ docSo(duongNgayDai.nho) }} đến {{ docSo(duongNgayDai.lon) }} giờ), phần chúng tôi vẽ thêm để đối chiếu. Bấm vào một tháng để đọc câu sách.
          </figcaption>
        </figure>
      </section>

      <!-- 4. Mỗi môn -->
      <section class="khoi" aria-labelledby="vt-4">
        <p class="buoc">4 · Trong từng môn</p>
        <h3 id="vt-4">Mỗi môn đọc phút này theo cách riêng</h3>
        <p class="dan">Cùng một phút, mỗi môn lấy một phần khác nhau của bức ảnh. Biết môn nào dùng gì thì đỡ lẫn.</p>
        <div class="cac-mon">
          <article class="mon">
            <h4>Bát Tự</h4>
            <p class="mon-dung">Dùng nguyên bốn trụ.</p>
            <p class="mon-so">{{ tru("nam") }} · {{ tru("thang") }} · {{ tru("ngay") }} · {{ tru("gio") }}</p>
            <p>Tám chữ ấy là "bát tự". Môn này xét năm hành trong tám chữ nặng nhẹ ra sao.</p>
            <button type="button" @click="emit('mo-tab', 'bat-tu')">Mở Bát Tự <ArrowRight :size="14" /></button>
          </article>

          <article class="mon">
            <h4>Tử Vi</h4>
            <p class="mon-dung">Dùng năm, tháng, ngày âm lịch và giờ.</p>
            <p class="mon-so">{{ tenNgayAm(luc.mat_trang.ngay_am) }} tháng {{ tenThangAm(luc.mat_trang.thang_am) }} năm {{ luc.mat_trang.nam_am_can_chi }}, giờ {{ luc.trai_dat.gio_chi }}</p>
            <p>Từ bốn số ấy sách chỉ cách xếp các sao vào mười hai cung. Sao Tử Vi là sao của phép tính, không phải sao nhìn thấy trên trời.</p>
            <button type="button" @click="emit('mo-tab', 'tu-vi')">Mở Tử Vi <ArrowRight :size="14" /></button>
          </article>

          <article class="mon">
            <h4>Mai Hoa</h4>
            <p class="mon-dung">Cộng số năm, tháng, ngày, giờ rồi chia lấy dư.</p>
            <ol class="mh-buoc">
              <li v-for="b in maiHoa" :key="b.nhan"><span>{{ b.nhan }}:</span> {{ b.tinh }}, {{ b.ket }} <b>→ {{ b.ra }}</b></li>
            </ol>
            <p v-if="que" class="mon-so">Ra quẻ {{ que.hexagram_name }}<template v-if="que.transformed_hexagram_name">, biến sang {{ que.transformed_hexagram_name }}</template></p>
            <p class="mh-dan">
              Đây chỉ là ví dụ về phép tính. Thiệu Khang Tiết dặn: "{{ luc.mai_hoa.loi_dan.cau_han_viet }}"
              ({{ luc.mai_hoa.loi_dan.nghia }}) Có việc đang bận lòng thì mới lập quẻ.
            </p>
            <details class="can-cu">
              <summary>Sách ghi</summary>
              <blockquote>{{ luc.mai_hoa.can_cu.cau }}</blockquote>
              <cite>{{ luc.mai_hoa.can_cu.sach }}, trang {{ luc.mai_hoa.can_cu.trang }}; lời dặn ở trang {{ luc.mai_hoa.loi_dan.trang }}</cite>
            </details>
            <button type="button" @click="emit('mo-tab', 'maihoa')">Mở Mai Hoa <ArrowRight :size="14" /></button>
          </article>

          <article class="mon">
            <h4>Chiêm tinh phương Tây</h4>
            <p class="mon-dung">Dùng thẳng vị trí các hành tinh trên trời.</p>
            <p class="mon-so">Mặt trời ở {{ timThe("sun")?.viTri || "--" }} · Mặt trăng ở {{ timThe("moon")?.viTri || "--" }}</p>
            <p>Vòng trời chia mười hai cung, mỗi cung 30°. Môn này không qua lịch can chi mà nhìn thẳng hành tinh đang ở cung nào.</p>
            <button type="button" @click="emit('mo-tab', 'western')">Mở Chiêm tinh Tây <ArrowRight :size="14" /></button>
          </article>
        </div>
      </section>

      <!-- 5. Với bạn -->
      <section class="khoi" aria-labelledby="vt-5">
        <p class="buoc">5 · Với bạn</p>
        <h3 id="vt-5">Lúc bạn sinh và lúc này</h3>

        <div v-if="!activePerson?.birth_datetime_local" class="chua-co">
          <p>Trang này là bức ảnh của phút này. Nhập ngày giờ sinh để đặt bức ảnh lúc bạn chào đời bên cạnh, xem Mặt trời, Mặt trăng và bốn trụ khi ấy khác bây giờ thế nào.</p>
          <button type="button" class="nut-chinh" @click="emit('mo-tab', 'trang-chu')">Nhập ngày sinh <ArrowRight :size="15" /></button>
        </div>
        <p v-else-if="dangChupSinh" class="dang-tai" role="status">Đang tính bầu trời lúc {{ tenNguoi }} sinh…</p>
        <p v-else-if="loiSinh" class="loi" role="alert">{{ loiSinh }}</p>

        <template v-else-if="sinh && soSanh">
          <p class="dan">Bên trái là bức ảnh chụp lúc {{ tenNguoi }} sinh ({{ docNgay(sinh.luc.luc.dia_phuong) }}, {{ docGio(sinh.luc.luc.dia_phuong) }}). Bên phải là phút này.</p>
          <div class="so-sanh" role="table" aria-label="Lúc sinh và lúc này">
            <div class="ss-dau" role="row"><span role="columnheader"></span><span role="columnheader">Lúc sinh</span><span role="columnheader">Lúc này</span></div>
            <div v-for="h in hangSoSanh" :key="h.nhan" class="ss-hang" role="row" :style="{ '--mau': h.mau }">
              <span role="rowheader"><i></i>{{ h.nhan }}</span>
              <span role="cell">
                <svg v-if="h.trang" class="trang-nho" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" /><path :d="trangSinh" /></svg>
                {{ h.sinh }}
              </span>
              <span role="cell" :class="{ trung: h.sinh === h.nay }">
                <svg v-if="h.trang" class="trang-nho" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="9" /><path :d="trangNay" /></svg>
                {{ h.nay }}
              </span>
            </div>
          </div>
          <ul class="dieu-do">
            <li>Mặt trời còn khoảng <b>{{ docSoNgay(soSanh.conNgaySinhNhat) }}</b> nữa thì về đúng chỗ lúc {{ tenNguoi }} sinh. Đó là sinh nhật tính theo Mặt trời.</li>
            <li v-for="h in soSanh.hanhTinh" :key="h.ten">
              {{ h.tenVi }} đi một vòng trời hết {{ docSo(h.chuKy) }} năm. Lúc sinh nó ở {{ h.lucSinh }}, nay ở {{ h.lucNay }}:
              đã đi <b>{{ h.soVong }} vòng và {{ docSo(h.phanVong * 100, 0) }}% vòng kế</b>.
            </li>
            <li>Tính theo lối ông bà (tuổi mụ), năm nay {{ tenNguoi }} {{ soSanh.tuoiMu }} tuổi.</li>
            <li v-for="(c, i) in soSanh.trung" :key="i" class="trung">{{ c }}</li>
          </ul>
          <p class="ghi-nho">Đây là điều đo được, chưa phải lời luận. Muốn đọc lá số bằng lời sách thì mở Tử Vi hoặc Bát Tự.</p>
          <div class="nut-hang">
            <button type="button" class="nut-chinh" @click="emit('mo-tab', 'tu-vi')">Đọc lá số Tử Vi <ArrowRight :size="15" /></button>
            <button type="button" @click="emit('mo-tab', 'bat-tu')">Xem Bát Tự <ArrowRight :size="14" /></button>
          </div>
        </template>
      </section>

      <!-- 6. Bầu trời thật -->
      <section class="khoi" aria-labelledby="vt-6">
        <p class="buoc">6 · Nhìn tận mắt</p>
        <h3 id="vt-6">Hệ Mặt trời lúc này</h3>
        <p class="dan">Hướng thật của các hành tinh, lấy từ bảng tính của NASA; vệt sáng trên mỗi quỹ đạo là đoạn hành tinh vừa đi qua. Kéo để xoay, cuộn để phóng to, bấm vào một hành tinh để lại gần. Chọn "Trái đất ở giữa" để thấy từ đây mỗi hành tinh rơi vào cung nào.</p>
        <div class="bau-troi">
          <div ref="khongGian" class="khong-gian"><slot name="khong-gian" /></div>
          <aside class="hanh-tinh" aria-label="Các hành tinh đang ở cung nào">
            <h4>Nhìn từ Trái đất, đang ở cung nào</h4>
            <ul>
              <li v-for="b in thienThe" :key="b.name">
                <span>{{ b.tenVi }}</span>
                <b>{{ b.viTri }}</b>
                <small v-if="b.is_retrograde" title="Nhìn từ Trái đất, hành tinh này đang có vẻ đi ngược lại trên nền sao">đi lùi</small>
              </li>
            </ul>
            <p v-if="luc.tu_truong" class="kp">
              <b>Từ trường: {{ luc.tu_truong.ten.toLowerCase() }}.</b> {{ luc.tu_truong.loi }}
              Kp dưới 5 là bình thường; từ 5 trở lên là bão từ.
            </p>
          </aside>
        </div>
        <details class="ban-do-sao">
          <summary>Bản đồ sao đầy đủ theo lối phương Tây</summary>
          <slot name="ban-do-sao" />
        </details>
      </section>

      <!-- 7. Cùng chiêm nghiệm -->
      <section v-if="luc.phai?.length" class="khoi" aria-labelledby="vt-7">
        <p class="buoc">7 · Cùng chiêm nghiệm</p>
        <h3 id="vt-7">Đặt tám môn lên cùng một vòng, thấy gì?</h3>
        <p class="dan">
          Bốn điều chúng tôi nhận ra khi so từng mốc chia của tám môn. Phần "đo được" bạn tự kiểm lại trên hình; phần "cách hiểu" là suy nghĩ của chúng tôi, không phải lời sách.
          Bạn thử nhìn hình trước khi đọc chữ.
        </p>
        <ChiemNghiem :luc="luc" @xem-vanh="xemVanh" />
      </section>

      <footer class="nguon">
        Nguồn số liệu: vị trí thiên thể theo {{ luc.nguon.thien_van }}; lịch và can chi theo {{ luc.nguon.lich }}; từ trường theo NOAA.
        Giờ mọc lặn tính cho {{ luc.luc.lat === 21.03 ? "Hà Nội" : `vĩ độ ${docSo(luc.luc.lat)}°` }}. Trực của ngày: {{ luc.truc }}.
      </footer>
    </template>
  </div>
</template>

<style scoped>
.vu-tru {
  display: flex;
  flex-direction: column;
  gap: 22px;
  color: var(--read-text);
}
.dang-tai,
.loi {
  color: var(--read-text-soft);
  padding: 18px;
}
.loi {
  color: var(--read-vermilion-text);
}

/* Mở đầu */
.mo-dau {
  border: 1px solid var(--read-border-strong);
  border-radius: 16px;
  padding: 26px 28px 22px;
  background: radial-gradient(circle at 88% 0%, var(--read-cite-bg), transparent 52%),
    radial-gradient(circle at 0% 100%, var(--read-note-bg), transparent 46%),
    var(--read-surface);
}
.nhan-nho {
  margin: 0 0 6px;
  color: var(--read-text-dim);
  font-size: 0.85rem;
}
.mo-dau h2 {
  margin: 0;
  font-size: clamp(1.5rem, 3.4vw, 2.25rem);
  line-height: 1.2;
  color: var(--read-heading);
  letter-spacing: -0.01em;
}
.cau-mo {
  margin: 10px 0 0;
  max-width: 62ch;
  color: var(--read-text-soft);
  font-size: 1.04rem;
  line-height: 1.65;
}
.qua-ty {
  margin: 10px 0 0;
  max-width: 70ch;
  padding: 9px 13px;
  border-left: 3px solid var(--read-jade);
  background: var(--read-note-bg);
  border-radius: 0 8px 8px 0;
  color: var(--read-text-soft);
  font-size: 0.9rem;
  line-height: 1.55;
}
.hom-nay {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px;
  margin: 20px 0 0;
}
.hom-nay > div {
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--mau);
  border-radius: 10px;
  padding: 11px 14px;
  background: var(--read-overlay-subtle);
}
.hom-nay dt {
  font-size: 0.74rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--read-text-dim);
}
.hom-nay dd {
  margin: 3px 0 4px;
  font-size: 1.12rem;
  font-weight: 700;
  color: var(--read-text);
}
.hom-nay small {
  display: block;
  color: var(--read-text-soft);
  font-size: 0.82rem;
  line-height: 1.45;
}

/* Khối chung */
.khoi {
  border: 1px solid var(--read-border);
  border-radius: 16px;
  padding: 24px 26px 26px;
  background: var(--read-surface);
}
.buoc {
  margin: 0 0 4px;
  font-size: 0.76rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--read-han);
}
.khoi h3 {
  margin: 0;
  font-size: 1.42rem;
  color: var(--read-text);
}
.dan {
  margin: 8px 0 18px;
  max-width: 70ch;
  color: var(--read-text-soft);
  line-height: 1.65;
}

/* Ba vòng */
.ba-vong {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
}
.vong-the {
  border: 1px solid var(--read-border);
  border-top: 3px solid var(--mau);
  border-radius: 12px;
  padding: 14px 16px 16px;
  background: var(--read-overlay-subtle);
  min-width: 0;
}
.vong-the header {
  display: flex;
  align-items: center;
  gap: 10px;
}
.vong-the header i,
.tru-tu i,
.ss-hang i {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--mau);
  flex: none;
  box-shadow: 0 0 10px var(--mau);
}
.vong-the h4 {
  margin: 0;
  font-size: 1.08rem;
}
.vong-the header p {
  margin: 1px 0 0;
  color: var(--read-text-dim);
  font-size: 0.82rem;
}
.vong-the > p {
  margin: 6px 0 0;
  color: var(--read-text-soft);
  font-size: 0.93rem;
  line-height: 1.6;
}
.vong-the b {
  color: var(--mau);
  font-weight: 600;
}
.lay-ra {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 12px !important;
  font-size: 0.82rem !important;
  color: var(--read-text-dim) !important;
}
.lay-ra span {
  border: 1px solid var(--mau);
  color: var(--mau);
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 0.8rem;
}

/* Bốn trụ */
.bon-tru {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}
.tru {
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 16px;
  background: linear-gradient(180deg, color-mix(in srgb, var(--mau) 11%, transparent), transparent 62%), var(--read-overlay-subtle);
  min-width: 0;
}
.tru-ten {
  margin: 0;
  font-size: 0.78rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--read-text-dim);
}
.tru-chu {
  margin: 4px 0 8px;
  font-size: 1.62rem;
  font-weight: 700;
  color: var(--read-text);
  line-height: 1.15;
}
.tru-tu {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  margin: 0 0 8px;
  color: var(--mau);
  font-size: 0.84rem;
  font-weight: 600;
}
.tru-cach,
.tru-ghi {
  margin: 0;
  color: var(--read-text-soft);
  font-size: 0.9rem;
  line-height: 1.55;
}
.tru-ghi {
  margin-top: 6px;
  color: var(--read-text-dim);
  font-size: 0.84rem;
}
.can-cu {
  margin-top: 10px;
  font-size: 0.86rem;
}
.can-cu summary {
  cursor: pointer;
  color: var(--read-link);
}
.can-cu blockquote,
.que-loi blockquote {
  margin: 8px 0 4px;
  padding: 9px 12px;
  border-left: 3px solid var(--read-cite-accent);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  color: var(--read-text);
  line-height: 1.6;
}
.can-cu cite,
.que-loi cite {
  display: block;
  color: var(--read-text-dim);
  font-size: 0.8rem;
  font-style: normal;
}
.nhan-manh {
  margin: 18px 0 0;
  padding: 14px 18px;
  border-radius: 12px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-size: 1.02rem;
  line-height: 1.6;
}

/* Mười hai quẻ */
.que-nam {
  margin: 0;
}
.que-luoi {
  position: relative;
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 0;
  padding: 6px 0;
  border-radius: 12px;
  background: var(--read-overlay-subtle);
  overflow: hidden;
}
.duong-cong {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
.duong-cong polygon {
  fill: var(--read-text-faint);
}
.duong-cong polyline {
  fill: none;
  stroke: var(--read-text-dim);
  stroke-width: 1.5;
  vector-effect: non-scaling-stroke;
}
.que-cot {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
  padding: 16px 2px 12px;
  border: 0;
  border-radius: 10px;
  background: transparent;
  color: var(--read-text-dim);
  cursor: pointer;
  font: inherit;
  min-width: 0;
}
.que-cot:hover {
  background: var(--read-overlay-subtle);
}
.que-cot b {
  font-size: 0.86rem;
  color: var(--read-text);
  white-space: nowrap;
}
.que-cot small {
  font-size: 0.7rem;
  color: var(--read-text-dim);
  white-space: nowrap;
}
.que-cot.thang-nay {
  color: var(--read-han);
}
.que-cot.thang-nay b {
  color: var(--read-heading);
}
.que-cot.dang-xem {
  background: var(--read-cite-bg);
  box-shadow: inset 0 0 0 1px var(--read-border-strong);
}
.que-cot:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: -2px;
}
.que-loi {
  margin-top: 14px;
}
.que-loi-dau {
  margin: 0;
  color: var(--read-text-soft);
}
.que-loi-dau b {
  color: var(--read-heading);
  font-size: 1.1rem;
}
.que-do {
  margin: 10px 0 0;
  color: var(--read-jade-soft);
  font-size: 0.93rem;
}
.que-nam figcaption {
  margin-top: 12px;
  color: var(--read-text-dim);
  font-size: 0.82rem;
  line-height: 1.55;
}

/* Các môn */
.cac-mon {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}
.mon {
  display: flex;
  flex-direction: column;
  gap: 7px;
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 16px 18px;
  background: var(--read-overlay-subtle);
  min-width: 0;
}
.mon h4 {
  margin: 0;
  font-size: 1.1rem;
  color: var(--read-heading);
}
.mon p {
  margin: 0;
  color: var(--read-text-soft);
  font-size: 0.92rem;
  line-height: 1.6;
}
.mon .mon-dung {
  color: var(--read-text);
  font-weight: 600;
}
.mon .mon-so {
  padding: 8px 11px;
  border-radius: 8px;
  background: var(--read-note-bg);
  color: var(--read-jade-soft);
  font-size: 0.92rem;
}
.mh-buoc {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 3px;
  font-size: 0.88rem;
  color: var(--read-text-soft);
  font-variant-numeric: tabular-nums;
}
.mh-buoc span {
  color: var(--read-text-dim);
}
.mh-buoc b {
  color: var(--read-jade-soft);
}
.mon .mh-dan {
  font-size: 0.86rem;
  color: var(--read-text-dim);
}
.mon button,
.nut-hang button,
.chua-co button {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  align-self: flex-start;
  margin-top: auto;
  border: 1px solid var(--read-border-strong);
  border-radius: 999px;
  padding: 7px 14px;
  background: transparent;
  color: var(--read-text);
  font: inherit;
  font-size: 0.88rem;
  cursor: pointer;
}
.mon button:hover,
.nut-hang button:hover {
  border-color: var(--read-han);
  color: var(--read-heading);
}
button.nut-chinh {
  border-color: var(--read-han);
  background: var(--read-han);
  color: var(--read-btn-fg);
  font-weight: 700;
}
button.nut-chinh:hover {
  color: var(--read-text);
  filter: brightness(1.08);
}

/* Với bạn */
.chua-co {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px 22px;
  margin-top: 12px;
}
.chua-co p {
  flex: 1 1 320px;
  margin: 0;
  color: var(--read-text-soft);
  line-height: 1.65;
}
.so-sanh {
  display: grid;
  border: 1px solid var(--read-border);
  border-radius: 12px;
  overflow: hidden;
}
.ss-dau,
.ss-hang {
  display: grid;
  grid-template-columns: minmax(96px, 0.7fr) 1fr 1fr;
  gap: 10px;
  padding: 10px 14px;
  align-items: center;
}
.ss-dau {
  background: var(--read-overlay-subtle);
  color: var(--read-text-dim);
  font-size: 0.76rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.ss-hang {
  border-top: 1px solid var(--read-border);
  font-size: 0.94rem;
}
.ss-hang span:first-child {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--read-text-soft);
}
.ss-hang span.trung {
  color: var(--read-heading);
  font-weight: 700;
}
.trang-nho {
  width: 18px;
  height: 18px;
  vertical-align: -4px;
  margin-right: 5px;
}
.trang-nho circle {
  fill: var(--read-link);
  stroke: var(--read-link);
  stroke-width: 0.8;
}
.trang-nho path {
  fill: var(--read-text);
}
.dieu-do {
  margin: 16px 0 0;
  padding-left: 20px;
  display: grid;
  gap: 8px;
  color: var(--read-text-soft);
  line-height: 1.6;
}
.dieu-do b {
  color: var(--read-text);
}
.dieu-do li.trung {
  color: var(--read-heading);
}
.ghi-nho {
  margin: 14px 0 0;
  color: var(--read-text-dim);
  font-size: 0.86rem;
}
.nut-hang {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 14px;
}

/* Bầu trời thật */
.bau-troi {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}
.khong-gian {
  min-width: 0;
}
.hanh-tinh {
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 14px 16px;
  background: var(--read-overlay-subtle);
}
.hanh-tinh h4 {
  margin: 0 0 8px;
  font-size: 0.95rem;
  color: var(--read-text-soft);
}
.hanh-tinh ul {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(215px, 1fr));
  column-gap: 28px;
}
.hanh-tinh li {
  display: flex;
  align-items: baseline;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid var(--read-border);
  font-size: 0.92rem;
}
.hanh-tinh li span {
  flex: 1;
  color: var(--read-text-soft);
}
.hanh-tinh li b {
  color: var(--read-text);
  font-weight: 600;
}
.hanh-tinh li small {
  color: var(--read-vermilion-text);
  font-size: 0.76rem;
}
.kp {
  margin: 12px 0 0;
  padding-top: 12px;
  border-top: 1px solid var(--read-border);
  color: var(--read-text-soft);
  font-size: 0.88rem;
  line-height: 1.6;
}
.kp b {
  color: var(--read-text);
}
.khong-gian {
  scroll-margin-top: 72px; /* thanh mục trên cùng dính lại khi cuộn */
}
.ban-do-sao {
  margin-top: 16px;
}
.ban-do-sao > summary {
  cursor: pointer;
  color: var(--read-link);
  padding: 8px 0;
}
.nguon {
  color: var(--read-text-dim);
  font-size: 0.8rem;
  line-height: 1.6;
  padding: 0 6px 6px;
}

@media (max-width: 1080px) {
  .ba-vong {
    grid-template-columns: 1fr;
  }
  .vong-the :deep(.vong) {
    max-width: 420px;
    margin: 0 auto;
  }
  .bon-tru {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .bau-troi {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 720px) {
  .mo-dau,
  .khoi {
    padding: 18px 16px 20px;
    border-radius: 12px;
  }
  .cac-mon {
    grid-template-columns: 1fr;
  }
  .que-luoi {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
  .que-cot {
    padding: 12px 2px 10px;
  }
  .duong-cong {
    display: none;
  }
  .ss-dau,
  .ss-hang {
    grid-template-columns: 78px 1fr 1fr;
    padding: 9px 10px;
    font-size: 0.86rem;
  }
  .tru-chu {
    font-size: 1.35rem;
  }
}

/* Trên cảnh Giấy dó (nền sáng), làm trầm sắc --mau của từng vành để đạt tương phản >= 5:1.
   Không bọc :global(...) ở tiền tố vì @vue/compiler-sfc cắt mất selector đứng sau. */
html[data-reading="paper"] .hom-nay b,
html[data-reading="paper"] .vong-the b,
html[data-reading="paper"] .lay-ra span,
html[data-reading="paper"] .tru-tu,
html[data-reading="paper"] .bau-troi b {
  color: color-mix(in srgb, var(--mau, var(--read-text)) 34%, #1c1209);
}
html[data-reading="paper"] .lay-ra span {
  border-color: color-mix(in srgb, var(--mau) 42%, #1c1209);
}
html[data-reading="paper"] .hom-nay > div {
  border-left-color: color-mix(in srgb, var(--mau) 45%, #1c1209);
}
html[data-reading="paper"] .vong-the {
  border-top-color: color-mix(in srgb, var(--mau) 45%, #1c1209);
}
html[data-reading="paper"] .vong-the header i,
html[data-reading="paper"] .tru-tu i,
html[data-reading="paper"] .ss-hang i {
  background: color-mix(in srgb, var(--mau) 45%, #1c1209);
  box-shadow: none;
}
</style>
