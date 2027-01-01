<script setup>
// "Cùng chiêm nghiệm": bốn điều nhận ra khi tám môn nằm trên cùng một vòng trời.
// Mỗi điều tách rõ hai phần: đo được trên hình, và cách hiểu của người làm trang.
import { computed, ref } from "vue";

import QueHinh from "./QueHinh.vue";
import { baVanhDongChi, catTai, doDai, haiChoNgoi, menhTheoGio, mocChung } from "./chiemNghiem.js";
import { diem, gioNgayDai, gocVongNam, oVong } from "./logic.js";
import { KIEU_VANH } from "./phai3d.js";

const props = defineProps({
  luc: { type: Object, required: true },
});
const emit = defineEmits(["xem-vanh"]);

const phai = computed(() => props.luc.phai);
const mau = (id) => KIEU_VANH[id]?.mau;
const ten = (id) => phai.value.find((p) => p.id === id)?.ten || id;
const f = (x) => x.toFixed(2);

// --- 1. Tám vành ---
const moc = computed(() => mocChung(phai.value));
const tietChon = ref("Đông chí");
const tietXem = computed(() => moc.value.tamTiet.find((t) => t.ten === tietChon.value));
const cacVanh = computed(() =>
  phai.value.map((p, i) => {
    const r = 46 + i * 11;
    return {
      id: p.id,
      r,
      cat: catTai(p, tietXem.value.kinhDo),
      vach: p.o.map((o) => {
        const a = diem(gocVongNam(o.tu), r - 4);
        const b = diem(gocVongNam(o.tu), r + 4);
        return `M ${f(a.x)} ${f(a.y)} L ${f(b.x)} ${f(b.y)}`;
      }).join(" "),
    };
  }),
);
const tia = computed(() => ({ a: diem(gocVongNam(tietXem.value.kinhDo), 38), b: diem(gocVongNam(tietXem.value.kinhDo), 131) }));
const nhanTiet = computed(() =>
  moc.value.tamTiet.map((t) => {
    const p = diem(gocVongNam(t.kinhDo), 141);
    return { ...t, ...p, neo: p.x > 20 ? "nhan-phai" : p.x < -20 ? "nhan-trai" : "" };
  }),
);

// --- 2. Ba vành cùng đổi ở Đông chí ---
const RONG = 340;
const x2 = (do_) => (do_ / 360) * RONG;
const ba = computed(() => baVanhDongChi(phai.value));
const viDo = computed(() => props.luc.luc?.lat ?? 21.03);
const duongNgay = computed(() => {
  const gio = Array.from({ length: 73 }, (_, i) => gioNgayDai(90 + i * 5, viDo.value));
  const nho = Math.min(...gio);
  const lon = Math.max(...gio);
  const bien = lon - nho || 1;
  return gio.map((g, i) => `${f(x2(i * 5))},${f(62 - ((g - nho) / bien) * 44)}`).join(" ");
});

// --- 3. Hai chỗ ngồi ---
const cho = computed(() => haiChoNgoi(phai.value));
const x3 = (do_) => ((do_ + 18) / 206) * RONG;
const giua = ([a, b]) => (a + b) / 2;
const caBuoc = computed(() => cho.value.buoc.map(doDai).join(", "));
const MOC_3 = [["Đông chí", 0], ["Lập xuân", 45], ["Xuân phân", 90], ["Lập hạ", 135], ["Hạ chí", 180]];

// --- 4. Mệnh theo giờ ---
const menh = computed(() => menhTheoGio(phai.value, props.luc.trai_dat.gio_chi));
const oMenh = computed(() =>
  menh.value.map((o) => ({
    ...o,
    duong: oVong(gocVongNam(o.tu), gocVongNam(o.tu) + 30, 118, 74),
    chu: diem(gocVongNam(o.tu) + 15, 97),
    ngoai: diem(gocVongNam(o.tu) + 15, 134),
  })),
);
const menhNay = computed(() => menh.value.find((o) => o.dang));
const matTroi = computed(() => diem(gocVongNam(props.luc.mat_troi.kinh_do), 60));
</script>

<template>
  <div class="chiem">
    <!-- 1 -->
    <article class="dieu">
      <h4>Không mốc nào được cả tám môn cùng chọn</h4>
      <svg class="hinh" viewBox="-196 -156 392 312" role="img" :aria-label="`Tám vành tròn lồng nhau, vạch là chỗ mỗi môn chia. Ở ${tietXem.ten} có ${tietXem.mon.length} môn đặt mốc.`">
        <line class="tia" :x1="tia.a.x" :y1="tia.a.y" :x2="tia.b.x" :y2="tia.b.y" />
        <g v-for="v in cacVanh" :key="v.id" :style="{ color: mau(v.id) }" :class="['vanh', { mo: !v.cat }]">
          <circle :r="v.r" />
          <path :d="v.vach" />
        </g>
        <text v-for="t in nhanTiet" :key="t.ten" :x="t.x" :y="t.y + 4" :class="[t.neo, { chon: t.ten === tietChon }]">{{ t.ten }}</text>
      </svg>
      <div class="chon-tiet" role="group" aria-label="Chọn một tiết để xem môn nào đặt mốc ở đó">
        <button v-for="t in moc.tamTiet" :key="t.ten" type="button" :aria-pressed="t.ten === tietChon" @click="tietChon = t.ten">{{ t.ten }}</button>
      </div>
      <p class="ket" aria-live="polite">
        <b>{{ tietXem.ten }}: {{ tietXem.mon.length }} trên {{ moc.soMon }} môn đặt mốc ở đây.</b>
        <span v-for="id in tietXem.mon" :key="id" class="the-mon" :style="{ '--mau-vanh': mau(id) }"><i></i>{{ ten(id) }}</span>
      </p>
      <p><strong>Đo được.</strong> Nhiều nhất là {{ moc.nhieuNhat }} môn gặp nhau, ở {{ moc.choNhieuNhat.join(", ") }}. Hà Lạc, Kỳ Môn và Chiêm tinh Tây cắt ngay tại Đông chí. Bát Tự và Mai Hoa cắt lệch, nên Đông chí nằm giữa một ô.</p>
      <p class="hieu"><strong>Cách hiểu.</strong> Với môn này Đông chí là cái cửa, bước qua là đổi. Với môn kia nó là phần ruột của mùa đông. Không bên nào sai, chỉ là đứng ở hai chỗ mà nhìn.</p>
      <p class="hoi">Một ngày bước ngoặt trong đời bạn: nó là cái cửa, hay là giữa một mùa dài?</p>
      <button type="button" class="xem" @click="emit('xem-vanh', phai.map((p) => p.id))">Bật cả tám vành trên hình 3D</button>
    </article>

    <!-- 2 -->
    <article class="dieu">
      <h4>Khí dương sinh ra ở ngày ngắn nhất, không phải ở mùa xuân</h4>
      <svg class="hinh" :viewBox="`-6 0 ${RONG + 12} 232`" role="img" aria-label="Đường độ dài ngày xuống thấp nhất ở Đông chí. Ngay dưới đó vành Kinh Dịch và vành Hoàng Cực cùng ở quẻ Phục, vành Kỳ Môn đổi từ Âm độn sang Dương độn.">
        <text x="0" y="11" class="trai">Độ dài ngày</text>
        <polyline class="ngay" :points="duongNgay" />
        <line class="tia" :x1="x2(180)" y1="66" :x2="x2(180)" y2="212" />
        <circle class="day" :cx="x2(180)" cy="62" r="4" />

        <text x="0" y="86" class="trai">Kinh Dịch, 12 quẻ của 12 tháng</text>
        <g v-for="q in ba.kinhDich" :key="q.nhan" :transform="`translate(${f(x2(q.giua) - 9)} 92)`" :style="{ color: q.nhan === 'Phục' ? 'var(--read-han)' : mau('kinh_dich') }" :class="{ nhat: q.nhan !== 'Phục' }">
          <QueHinh v-if="q.giua > 8 && q.giua < 352" :hao="q.hao" :rong="18" :ten="q.nhan" />
        </g>
        <text :x="x2(180) + 13" y="122" class="chon dau">Phục</text>

        <text x="0" y="142" class="trai">Hoàng Cực, 64 quẻ</text>
        <rect v-for="(o, i) in ba.hoangCuc" :key="i" :x="f(x2(o.dau))" y="148" :width="f(x2(o.cuoi - o.dau) - 0.7)" height="13" :fill="o.nhan === 'Phục' ? 'var(--read-han)' : mau('hoang_cuc')" :opacity="o.nhan === 'Phục' ? 1 : o.hao[0] ? 0.75 : 0.2" />
        <text :x="x2(180) + 9" y="173" class="chon dau">Phục</text>

        <text x="0" y="186" class="trai">Kỳ Môn</text>
        <g v-for="(o, i) in ba.kyMon" :key="`k${i}`">
          <rect :x="f(x2(o.dau))" y="192" :width="f(x2(o.cuoi - o.dau) - 1)" height="18" rx="3" :fill="mau('ky_mon')" :opacity="o.nhan === 'Dương độn' ? 0.75 : 0.2" />
          <text :x="x2((o.dau + o.cuoi) / 2)" y="205" :class="o.nhan === 'Dương độn' ? 'tren-duong' : 'tren'">{{ o.nhan }}</text>
        </g>
        <text x="0" y="227" class="trai">Hạ chí</text>
        <text :x="x2(180)" y="227" class="chon">Đông chí</text>
        <text :x="RONG" y="227" class="phai">Hạ chí</text>
      </svg>
      <p><strong>Đo được.</strong> Đông chí là ngày ngắn nhất năm ở bán cầu Bắc. Vành Kinh Dịch và vành Hoàng Cực xếp quẻ theo hai phép khác nhau mà cùng đặt quẻ Phục ở đó: một vạch liền nằm dưới năm vạch đứt. Kỳ Môn cũng bắt đầu Dương độn từ ngày ấy.</p>
      <p class="hieu"><strong>Cách hiểu.</strong> Lúc tối nhất cũng là lúc ánh sáng quay về. Nó mới có một vạch, nằm tận dưới cùng, nên nhìn bên ngoài chưa thấy ấm.</p>
      <p class="hoi">Có điều gì trong bạn vừa mới bắt đầu, mà bên ngoài chưa ai thấy?</p>
      <button type="button" class="xem" @click="emit('xem-vanh', ['kinh_dich', 'ky_mon', 'hoang_cuc'])">Bật ba vành này trên hình 3D</button>
    </article>

    <!-- 3 -->
    <article class="dieu">
      <h4>Cùng một quẻ, hai chỗ ngồi</h4>
      <svg class="hinh" :viewBox="`-6 0 ${RONG + 12} 232`" role="img" :aria-label="`Sáu quẻ từ Phục tới Càn. Ở vành mười hai tháng chúng cách đều nhau. Ở vành Hoàng Cực khoảng cách lần lượt là ${caBuoc}.`">
        <text x="0" y="12" class="trai">Vành mười hai tháng: cách đều nhau</text>
        <g v-for="q in cho.que" :key="q.ten" :class="['noi', { chinh: q.ten === 'Thái' }]">
          <rect :x="f(x3(q.thang[0]) + 1)" y="20" :width="f(x3(q.thang[1]) - x3(q.thang[0]) - 2)" height="56" rx="4" class="o-thang" />
          <g :transform="`translate(${f(x3(giua(q.thang)) - 11)} 26)`"><QueHinh :hao="q.hao" :rong="22" :ten="q.ten" /></g>
          <text :x="x3(giua(q.thang))" y="67" class="ten-que">{{ q.ten }}</text>
          <path :d="`M ${f(x3(giua(q.thang)))} 78 C ${f(x3(giua(q.thang)))} 116, ${f(x3(giua(q.tien)))} 112, ${f(x3(giua(q.tien)))} 150`" />
          <rect :x="f(x3(q.tien[0]))" y="151" :width="f(x3(q.tien[1]) - x3(q.tien[0]) - 0.8)" height="18" class="o-tien" />
        </g>
        <line class="truc" :x1="x3(0)" y1="172" :x2="x3(180)" y2="172" />
        <text v-for="q in cho.que.slice(0, 3)" :key="`t${q.ten}`" :x="x3(q.tien[0]) - 4" y="164" :class="['cuoi', { chon: q.ten === 'Thái' }]">{{ q.ten }}</text>
        <g v-for="[nhan, do_] in MOC_3" :key="nhan">
          <line class="truc" :x1="x3(do_)" y1="172" :x2="x3(do_)" y2="178" />
          <text :x="x3(do_)" y="190" class="moc">{{ nhan }}</text>
        </g>
        <text x="0" y="222" class="trai">Vành 64 quẻ của Thiệu Khang Tiết: dồn dần về Hạ chí</text>
      </svg>
      <p><strong>Đo được.</strong> Quẻ Thái ở vành mười hai tháng bắt đầu từ Lập xuân, ở vành Hoàng Cực từ Lập hạ. Sáu quẻ giữ nguyên thứ tự, nhưng trên vành Hoàng Cực các bước dài {{ caBuoc }}: bước sau bằng nửa bước trước. Nửa năm từ Hạ chí cũng vậy, với vạch đứt.</p>
      <p class="hieu"><strong>Cách hiểu.</strong> Vành mười hai tháng đếm đều như lịch. Vành kia cho thấy từ một vạch lên hai vạch là chặng dài nhất; càng về sau càng nhanh, và khi đầy thì đổi chiều ngay ở quẻ kế tiếp.</p>
      <p class="hoi">Việc bạn đang làm ở chặng đầu dài nhất, hay đã tới lúc mọi thứ dồn dập?</p>
      <button type="button" class="xem" @click="emit('xem-vanh', ['kinh_dich', 'hoang_cuc'])">Bật hai vành này trên hình 3D</button>
    </article>

    <!-- 4 -->
    <article class="dieu">
      <h4>Vòng trời là phần chung, giờ sinh mở ra phần riêng</h4>
      <svg class="hinh" viewBox="-172 -146 344 292" role="img" :aria-label="`Mười hai cung. Vào tháng này, sinh giờ ${menhNay.gio} thì cung Mệnh ở ${menhNay.chi}; mỗi giờ sau lùi một cung.`">
        <g v-for="o in oMenh" :key="o.chi" :class="['cung', { dang: o.dang }]">
          <path :d="o.duong" />
          <text :x="o.chu.x" :y="o.chu.y + 4">{{ o.gio }}</text>
          <text :x="o.ngoai.x" :y="o.ngoai.y + 4" class="chi">{{ o.chi }}</text>
        </g>
        <circle class="mt" :cx="matTroi.x" :cy="matTroi.y" r="7" />
        <text x="0" y="-4" class="tam">Trong ô: giờ sinh</text>
        <text x="0" y="12" class="tam chi">Chữ đỏ son: cung Mệnh</text>
      </svg>
      <p><strong>Đo được.</strong> Mặt trời (chấm vàng) mỗi ngày chỉ nhích gần 1°, nên hai người sinh cùng một ngày gần như luôn ở cùng một ô trên bảy vành kia. Riêng ô Mệnh của Tử Vi cứ hai tiếng lại sang cung khác. Mỗi giờ sinh trong hình dẫn tới một cung Mệnh, tính cho tháng âm lịch này: đang là giờ {{ menhNay.gio }}, Mệnh ở {{ menhNay.chi }}.</p>
      <p class="hieu"><strong>Cách hiểu.</strong> Mặt trời cho phần chung của cả một lứa người. Vòng Trái đất tự quay cho biết mỗi người đang quay mặt về đâu. Bát Tự, Hà Lạc và Mai Hoa cũng dùng giờ sinh, chỉ là vành của họ ở đây mới vẽ phần theo năm.</p>
      <p class="hoi">Điều gì ở bạn giống cả một thế hệ, và điều gì chỉ riêng bạn?</p>
      <button type="button" class="xem" @click="emit('xem-vanh', ['bat_tu', 'tu_vi'])">Bật vành Tử Vi và Bát Tự trên hình 3D</button>
    </article>
  </div>

  <div class="gom">
    <p class="gom-cau">Vòng tròn không có điểm đầu. Mỗi môn chọn một điểm đầu, và điểm ấy cho biết môn ấy quan tâm điều gì.</p>
    <p>Kỳ Môn bắt đầu từ lúc khí đổi chiều, Bát Tự từ lúc bước vào xuân, Chiêm tinh Tây từ lúc ngày đêm dài bằng nhau.</p>
    <p class="nho">
      Xin nhớ hai điều. Các môn gặp nhau vì cùng nhìn một Mặt trời; điều đó chưa chứng tỏ lời luận về đời người là đúng.
      Vành Tử Vi và vành Kinh Dịch vốn đi theo tháng âm lịch, chúng tôi đặt lên vòng tiết khí để dễ so.
    </p>
  </div>
</template>

<style scoped>
.chiem {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.dieu {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 18px 18px 20px;
  border: 1px solid var(--read-border);
  border-radius: 12px;
  background: var(--read-surface);
}
.dieu h4 {
  margin: 0 0 10px;
  font-size: 1.12rem;
  line-height: 1.35;
  color: var(--read-heading);
}
.dieu > p {
  margin: 10px 0 0;
  color: var(--read-text-soft);
  font-size: 0.94rem;
  line-height: 1.62;
}
.dieu strong {
  color: var(--read-text);
  font-weight: 600;
}
.dieu .hoi {
  margin: 14px 0 16px;
  padding: 10px 14px;
  border-left: 3px solid var(--read-jade);
  background: var(--read-note-bg);
  border-radius: 0 8px 8px 0;
  color: var(--read-text);
}
.hinh {
  display: block;
  width: 100%;
  max-width: 430px;
  height: auto;
  margin: 0 auto;
  overflow: visible;
}
.hinh text {
  fill: var(--read-text-soft);
  font-size: 10.5px;
  text-anchor: middle;
}
.hinh .trai,
.hinh .dau,
.hinh .nhan-phai {
  text-anchor: start;
}
.hinh .phai,
.hinh .cuoi,
.hinh .nhan-trai {
  text-anchor: end;
}
.hinh text.chon {
  fill: var(--read-han);
  font-weight: 700;
}
.hinh .tren {
  fill: var(--read-text);
}
.hinh .tren-duong {
  fill: #140f0a;
  font-weight: 600;
}
.tia {
  stroke: var(--read-han);
  stroke-width: 1.4;
  stroke-dasharray: 4 3;
}
.vanh {
  fill: none;
  stroke: currentColor;
  transition: opacity 0.2s;
}
.vanh circle {
  stroke-opacity: 0.4;
}
.vanh path {
  stroke-width: 1.5;
}
.vanh.mo {
  opacity: 0.28;
}
.ngay {
  fill: none;
  stroke: var(--read-heading);
  stroke-width: 2;
}
.day,
.mt {
  fill: var(--read-han);
}
.nhat {
  opacity: 0.45;
}
.noi path {
  fill: none;
  stroke: var(--read-text-dim);
  stroke-width: 1.2;
}
.noi {
  color: var(--read-text-soft);
}
.noi .o-thang {
  fill: rgba(255, 255, 255, 0.04);
  stroke: var(--read-border);
}
.noi .o-tien {
  fill: var(--read-text-dim);
}
.noi .ten-que {
  font-size: 9.5px;
}
.noi.chinh {
  color: var(--read-han);
}
.noi.chinh path,
.noi.chinh .o-thang {
  stroke: var(--read-han);
}
.noi.chinh .o-tien,
.noi.chinh .ten-que {
  fill: var(--read-han);
}
.truc {
  stroke: var(--read-text-dim);
}
.cung path {
  fill: rgba(166, 93, 62, 0.10);
  stroke: rgba(166, 93, 62, 0.45);
}
.cung.dang path {
  fill: rgba(166, 93, 62, 0.35);
  stroke: var(--read-vermilion-text);
}
.cung.dang text {
  fill: var(--read-text);
  font-weight: 700;
}
.cung .chi,
.hinh .tam.chi {
  fill: var(--read-vermilion-text);
}
.hinh .tam {
  font-size: 9.5px;
}
.chon-tiet {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 6px;
  margin-top: 10px;
}
.chon-tiet button,
.xem {
  min-height: 36px;
  padding: 6px 12px;
  border: 1px solid var(--read-border-strong);
  border-radius: 999px;
  background: transparent;
  color: var(--read-text-soft);
  font: inherit;
  font-size: 0.84rem;
  cursor: pointer;
}
.chon-tiet button[aria-pressed="true"] {
  border-color: var(--read-han);
  color: var(--read-heading);
}
.chon-tiet button:hover,
.xem:hover {
  border-color: var(--read-han);
}
.chon-tiet button:focus-visible,
.xem:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.xem {
  align-self: flex-start;
  margin-top: auto;
  color: var(--read-text);
}
.ket b {
  display: block;
  color: var(--read-text);
  font-weight: 600;
}
.the-mon {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin: 4px 12px 0 0;
  font-size: 0.86rem;
}
.the-mon i {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--mau-vanh);
}
.gom {
  margin-top: 18px;
  padding: 18px 20px;
  border: 1px dashed var(--read-border-strong);
  border-radius: 12px;
  text-align: center;
}
.gom p {
  max-width: 68ch;
  margin: 8px auto 0;
  color: var(--read-text-soft);
  line-height: 1.62;
}
.gom .gom-cau {
  margin-top: 0;
  color: var(--read-heading);
  font-size: 1.14rem;
}
.gom .nho {
  color: var(--read-text-dim);
  font-size: 0.86rem;
}
@media (max-width: 900px) {
  .chiem {
    grid-template-columns: 1fr;
  }
}
@media (max-width: 720px) {
  /* Hình co lại trên điện thoại nên chữ phải to hơn trong toạ độ của hình thì mới đọc được. */
  .hinh text {
    font-size: 12.5px;
  }
  .noi .ten-que {
    font-size: 10.5px;
  }
  .dieu {
    padding: 14px 12px 16px;
  }
  .chon-tiet button {
    min-height: 40px;
  }
}
</style>
