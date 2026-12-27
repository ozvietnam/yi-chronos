<script setup>
/**
 * Trang đầu (ADR-0031): người lạ vào là thấy trang này làm được gì và nhập được ngày sinh ngay;
 * bấm một nút là có lá số bằng lời thường, không cần tài khoản. Người đã có hồ sơ thì thấy luôn
 * lá số của mình. Phần đọc lấy từ /3-layer/from-birth (mở cho khách, không gọi máy viết).
 */
import { computed, nextTick, reactive, ref, watch } from "vue";
import { isAuthenticated, setupProfile } from "../stores/authStore.js";
import { activePerson, loadMyPersons, personLabel, persons, setActivePerson } from "../stores/userDataStore.js";
import { addPerson, updatePerson } from "../stores/profileStore.js";
import { kemTuHoaPhai, phaiTuHoa } from "../composables/useTuHoaPhai.js";
import { ghiBuoc } from "../lib/buoc.js";
import { gioSinhCho } from "../lib/gioSinhChon.js";
import { muiCua, muiDangNhap, nhoMui } from "../lib/dongHo.js";
import { loiDeHieu, moDangKy, sangMuc } from "../lib/loiDeHieu.js";
import { renderMarkdown } from "../utils/tuviMarkdown.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import BonTheKetQua from "./BonTheKetQua.vue";
import GioDongHo from "./GioDongHo.vue";
import GopY from "./GopY.vue";
import LaSoLuoi from "./LaSoLuoi.vue";
import MuoiHaiCung from "./MuoiHaiCung.vue";
import ONgaySinh from "./ONgaySinh.vue";
import PheuMoKhoa from "./PheuMoKhoa.vue";
import QuickTasksPanel from "./QuickTasksPanel.vue";

const nhap = reactive({ ten: "", gioi: "", sinh: "" });
const loiSinh = ref("");
const baoLoi = ref("");
const nhapLai = ref(false);
const ketQua = ref(null);
const dangTai = ref(false);
const hong = ref("");
const viecNhanh = ref(null);
const ngayDangGo = ref("");   // ngày đã gõ dù chưa chọn giờ, đưa sang "Không nhớ giờ sinh?"
const vuaDien = ref("");      // giờ vừa nhận về từ "Tìm lại giờ sinh"
const oKetQua = ref(null);
const hopLaSoCo = ref(null);
let luot = 0;

const duHoSo = computed(() => !!activePerson.value?.birth_datetime_local && ["nam", "nữ"].includes(activePerson.value?.gender));
const hienO = computed(() => nhapLai.value || !duHoSo.value);
const sinhHien = computed(() => {
  const k = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}:\d{2})/.exec(activePerson.value?.birth_datetime_local || "");
  return k ? `${k[3]}/${k[2]}/${k[1]} · ${k[4]}` : "";
});

function moO() {
  const p = activePerson.value;
  Object.assign(nhap, { ten: p?.name || "", gioi: p?.gender || "", sinh: p?.birth_datetime_local?.slice(0, 16) || "" });
}
moO();

async function xem() {
  baoLoi.value = loiSinh.value || (nhap.gioi ? "" : "Xin chọn nam hay nữ. Vận của nam và nữ đi theo hai chiều khác nhau.");
  if (baoLoi.value) return;
  ghiBuoc("xem_la_so");
  const ten = nhap.ten.trim() || "Bạn";
  try {
    if (isAuthenticated.value) {
      await setupProfile({ name: ten, gender: nhap.gioi, birth_datetime_local: `${nhap.sinh}:00`, timezone: muiDangNhap(nhap.sinh) });
      await loadMyPersons();
    } else {
      const hoSo = { name: ten, role: "self", gender: nhap.gioi, birth_datetime_local: nhap.sinh, birth_year: +nhap.sinh.slice(0, 4), timezone: muiDangNhap(nhap.sinh) };
      const cu = persons.value.find((p) => p.role === "self");
      if (cu) updatePerson(cu.id, hoSo);
      setActivePerson(cu ? cu.id : addPerson(hoSo).id);
    }
    nhapLai.value = false;
    vuaDien.value = "";
  } catch (e) {
    baoLoi.value = e.message || loiDeHieu(0);
  }
}

async function tai() {
  const cuaLuot = ++luot;
  ketQua.value = null;
  hong.value = "";
  if (!duHoSo.value) return;
  dangTai.value = true;
  try {
    const p = activePerson.value;
    const r = await fetch("/api/tu-vi/3-layer/from-birth", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemTuHoaPhai({ birth_datetime_local: p.birth_datetime_local.slice(0, 16),
        timezone: muiCua(p.birth_datetime_local), gender: p.gender })),
    });
    const d = await r.json().catch(() => ({}));
    if (cuaLuot !== luot) return;
    if (!r.ok || !d.muoi_hai_cung?.length) { hong.value = loiDeHieu(r.ok ? 500 : r.status, d.detail); return; }
    ketQua.value = d;
    ghiBuoc("thay_la_so");
  } catch {
    if (cuaLuot === luot) hong.value = loiDeHieu(0);
  } finally {
    if (cuaLuot === luot) dangTai.value = false;
  }
}
watch([() => activePerson.value?.birth_datetime_local, () => activePerson.value?.gender, () => activePerson.value?.person_key, () => activePerson.value?.timezone, phaiTuHoa], tai, { immediate: true });
watch(hienO, async (hien) => { if (hien) moO(); else { await nextTick(); oKetQua.value?.scrollIntoView?.({ block: "start" }); } });

// Chọn xong một giờ ở "Tìm lại giờ sinh" (ở trang này hay mục khác): mở ô nhập, điền sẵn, để người dùng tự bấm xem.
watch(gioSinhCho, async (c) => {
  if (!c) return;
  gioSinhCho.value = null;
  nhapLai.value = true;
  await nextTick();
  await nextTick();   // chờ lượt `moO()` của watch(hienO) xong rồi mới điền đè
  Object.assign(nhap, { sinh: c.sinh, gioi: c.gioi });
  if (c.timezone) nhoMui(c.sinh, c.timezone);
  vuaDien.value = `giờ ${c.gio}${c.daLui ? " (ô trên ghi giờ đồng hồ năm ấy)" : ""}`;
  baoLoi.value = "";
}, { immediate: true });

const chuyen = computed(() => renderMarkdown(String(ketQua.value?.lop_1_chuyen_ve_anh || "").replace(/^\s*##? [^\n]*\n+/, "")));

async function docCung(cung) {
  ghiBuoc("doc_cung");
  if (hopLaSoCo.value) hopLaSoCo.value.open = true;
  await nextTick();
  const muc = document.getElementById(`cung-${cung}`);
  if (!muc) return;
  muc.open = true;
  await nextTick();
  muc.scrollIntoView({ block: "start", behavior: "smooth" });
}
const bamCung = (e) => { if (e.target.closest?.(".mhc-cung > summary")) ghiBuoc("doc_cung"); };
</script>

<template>
  <div class="tc reading-surface">
    <section v-if="hienO" class="tc-o">
      <div class="tc-intro">
        <h2 class="tc-title">Xem lá số của bạn</h2>
        <p class="tc-lead">Nhập ngày giờ sinh Dương hoặc Âm lịch để đọc ngay 4 điểm cốt lõi về bạn, đối chiếu thẳng từ sách cổ.</p>
      </div>
      <form class="tc-form" novalidate @submit.prevent="xem">
        <div class="tc-hang">
          <label class="tc-ten">Họ và tên<input v-model="nhap.ten" type="text" maxlength="60" autocomplete="name" placeholder="Ví dụ: Nguyễn Minh Lan" /></label>
          <fieldset class="tc-seg-group">
            <legend>Giới tính</legend>
            <div class="tc-seg">
              <label v-for="g in ['nam', 'nữ']" :key="g" :class="{ on: nhap.gioi === g }">
                <input v-model="nhap.gioi" type="radio" name="gioi" :value="g" />
                <span>{{ g === "nam" ? "Nam" : "Nữ" }}</span>
              </label>
            </div>
          </fieldset>
        </div>
        <p class="tc-nhan">Ngày giờ sinh</p>
        <ONgaySinh v-model="nhap.sinh" @loi="(l) => (loiSinh = l)" @ngay="(n) => (ngayDangGo = n)" />
        <GioDongHo :sinh="nhap.sinh" chi-nho />
        <p v-if="vuaDien" class="tc-phu" role="status">Đã điền {{ vuaDien }} theo kết quả tìm giờ sinh. Bấm “Xem lá số” để mở lá số giờ này.</p>
        <p v-if="baoLoi" role="alert" class="tc-loi">{{ baoLoi }}</p>
        <div class="tc-nut">
          <button type="submit" class="chinh">Xem lá số</button>
          <button v-if="nhapLai" type="button" class="tc-thoi" @click="nhapLai = false">Thôi</button>
          <button type="button" class="link tc-link-right" @click="viecNhanh?.openTask('quiz', { ngay: ngayDangGo, gioi: nhap.gioi })">Không nhớ giờ sinh?</button>
        </div>
        <p v-if="!isAuthenticated" class="tc-phu">Ngày sinh được gửi lên máy chủ để tính rồi thôi, không lưu lại. Hồ sơ chỉ nằm trên máy của bạn.</p>
      </form>
    </section>

    <div v-else ref="oKetQua" class="tc-kq">
      <div class="tc-dau">
        <h2 class="tc-kq-title">Lá số của {{ personLabel(activePerson) }}</h2>
        <ActivePersonBar v-if="isAuthenticated" />
        <button v-else type="button" class="tc-doi-ngay" @click="nhapLai = true">Xem ngày sinh khác</button>
        <GioDongHo v-if="!isAuthenticated" :sinh="activePerson?.birth_datetime_local || ''" />
      </div>
      <p v-if="dangTai" class="tc-cho" role="status">Đang xếp sao và mở sách, chừng vài giây…</p>
      <p v-else-if="hong" role="alert" class="tc-loi">{{ hong }} <button type="button" @click="tai">Thử lại</button></p>
      <template v-else-if="ketQua">
        <BonTheKetQua
          v-if="ketQua.tom_tat_doi_thuong"
          :tom-tat="ketQua.tom_tat_doi_thuong"
          :ten="personLabel(activePerson)"
          :sinh="sinhHien"
          @xem-cung="docCung"
        />

        <PheuMoKhoa
          :tom-tat="ketQua.tom_tat_doi_thuong"
          :ten="personLabel(activePerson)"
          :muoi-hai="ketQua.muoi_hai_cung"
        />

        <details ref="hopLaSoCo" class="tc-hoc-thuat" :open="!ketQua.tom_tat_doi_thuong">
          <summary>Xem bàn cờ lá số 12 cung &amp; Đối chiếu nguyên văn sách cổ</summary>
          <div class="tc-hoc-thuat-than">
            <LaSoLuoi :cung="ketQua.muoi_hai_cung" :than="ketQua.la_so_input?.than_palace" :ten="personLabel(activePerson)" :sinh="sinhHien" @chon="docCung" />
            <section class="tc-chuyen" v-html="chuyen"></section>
            <div @click.capture="bamCung"><MuoiHaiCung :cung="ketQua.muoi_hai_cung" /></div>
          </div>
        </details>

        <GopY o-dau="trang-chu" />
      </template>
    </div>

    <QuickTasksPanel ref="viecNhanh" />
  </div>
</template>

<style scoped>
.tc {
  display: flex;
  flex-direction: column;
  gap: 28px;
  max-width: 920px;
  margin: 0 auto;
  background: none;
  line-height: 1.65;
  color: var(--read-text);
}
.tc-o {
  padding: 8px 0 24px;
  border-bottom: 1px solid var(--read-border);
  background: transparent;
}
.tc-intro {
  margin-bottom: 24px;
  max-width: 60ch;
}
.tc-title {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: clamp(2rem, 3.8vw, 2.75rem);
  font-weight: 700;
  letter-spacing: -0.025em;
  line-height: 1.1;
  color: var(--read-heading);
}
.tc-lead {
  margin: 0;
  font-size: 1rem;
  line-height: 1.6;
  color: var(--read-text-dim);
}
.tc-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.tc-hang {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 14px 20px;
}
.tc-ten {
  flex: 1 1 280px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-dim);
}
.tc-ten input {
  min-height: 46px;
  margin: 0;
  padding: 10px 14px;
  font: inherit;
  font-size: 1rem;
  color: var(--read-text);
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  transition: border-color 180ms cubic-bezier(0.22, 1, 0.36, 1), background-color 180ms cubic-bezier(0.22, 1, 0.36, 1);
}
.tc-ten input:focus {
  outline: none;
  border-color: var(--read-rule);
}
.tc-seg-group {
  border: 0;
  margin: 0;
  padding: 0;
  min-width: 0;
}
.tc-seg-group legend {
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-dim);
  padding: 0 0 6px;
}
.tc-seg {
  display: inline-grid;
  grid-template-columns: repeat(2, minmax(84px, 1fr));
  border: 1px solid var(--read-border);
  border-radius: 8px;
  overflow: hidden;
  background: var(--read-surface);
}
.tc-seg label {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 18px;
  font-size: 1rem;
  font-weight: 500;
  color: var(--read-text-dim);
  cursor: pointer;
  transition: background-color 180ms cubic-bezier(0.22, 1, 0.36, 1), color 180ms cubic-bezier(0.22, 1, 0.36, 1);
}
.tc-seg label + label {
  border-left: 1px solid var(--read-border);
}
.tc-seg label.on {
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-weight: 600;
}
.tc-seg label span {
  display: inline;
  font-size: 0.9375rem;
  font-weight: inherit;
  text-transform: none;
  letter-spacing: 0;
  color: inherit;
}
.tc-seg input {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  margin: 0;
  pointer-events: none;
}
.tc-seg label:focus-within {
  box-shadow: inset 0 0 0 2px var(--read-rule);
}
.tc-nhan {
  margin: 2px 0 -8px;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-dim);
}
.tc-nut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 16px;
  margin-top: 4px;
}
.tc-nut button,
.tc-dau button,
.tc-loi button {
  min-height: 46px;
  padding: 10px 20px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: transparent;
  color: var(--read-text);
  font: inherit;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 180ms cubic-bezier(0.22, 1, 0.36, 1),
              border-color 180ms cubic-bezier(0.22, 1, 0.36, 1),
              color 180ms cubic-bezier(0.22, 1, 0.36, 1),
              transform 160ms cubic-bezier(0.22, 1, 0.36, 1);
}
.tc button.chinh {
  min-width: 180px;
  background: var(--accent-gold);
  border-color: var(--accent-gold);
  color: var(--bg-app);
  font-weight: 700;
}
.tc button.chinh:hover {
  background: var(--accent-gold-soft);
  border-color: var(--accent-gold-soft);
  transform: translateY(-1px);
}
.tc button.link {
  border-color: transparent;
  padding-inline: 4px;
  color: var(--read-link);
  font-size: 0.875rem;
  text-decoration: underline;
  text-underline-offset: 3px;
}
.tc-link-right {
  margin-left: auto;
}
.tc-doi-ngay {
  font-size: 0.875rem;
  min-height: 40px;
  padding: 8px 14px;
}
.tc-phu {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.tc-cho {
  margin: 0;
  font-size: 1rem;
  color: var(--read-text-dim);
}
.tc-loi {
  margin: 0;
  font-size: 1rem;
  color: var(--accent-red);
}
.tc-kq {
  display: flex;
  flex-direction: column;
  gap: 28px;
  scroll-margin-top: 70px;
}
.tc-dau {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px 16px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--read-border);
}
.tc-kq-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.75rem, 3vw, 2.25rem);
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.15;
  color: var(--read-heading);
}
.tc-chuyen {
  padding: 20px 0;
  border-top: 1px solid var(--read-border);
  color: var(--read-text);
  max-width: 65ch;
}
.tc-chuyen :deep(p) {
  white-space: pre-line;
  font-size: 1rem;
}
.tc-chuyen :deep(li) {
  margin-left: 18px;
  font-size: 1rem;
}
.tc-kq :deep(.mhc) {
  margin: 0;
}
.tc-kq :deep(.mhc-cung) {
  scroll-margin-top: 70px;
}
.tc-hoc-thuat {
  border-top: 1px solid var(--read-border);
  border-bottom: 1px solid var(--read-border);
  background: transparent;
}
.tc-hoc-thuat > summary {
  cursor: pointer;
  padding: 16px 0;
  font-size: 1rem;
  font-weight: 600;
  color: var(--read-heading);
}
.tc-hoc-thuat-than {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 4px 0 20px;
}
@media (max-width: 560px) {
  .tc-seg {
    display: grid;
    width: 100%;
  }
  .tc-seg-group {
    flex: 1 1 100%;
  }
  .tc-nut .chinh {
    flex: 1 1 100%;
  }
  .tc-link-right {
    margin-left: 0;
  }
}
@media (prefers-reduced-motion: reduce) {
  .tc-ten input,
  .tc-seg label,
  .tc-nut button,
  .tc-dau button {
    transition: none;
  }
  .tc button.chinh:hover {
    transform: none;
  }
}
</style>
