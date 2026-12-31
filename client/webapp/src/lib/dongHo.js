/**
 * Đồng hồ nơi sinh của người sinh ở Việt Nam 1943–1975 (ADR-0040).
 *
 * Mấy năm ấy đồng hồ có lúc chạy sớm một, hai tiếng, có quãng hai miền khác nhau. Ngày giờ sinh luôn giữ đúng như trên giấy;
 * máy chủ tự lùi khi lập lá, miễn là biết nơi sinh theo đồng hồ nào. Câu trả lời ấy nằm ở ô `timezone` của hồ sơ.
 * Mọi lời gọi có ngày sinh lấy múi giờ ở đây (`muiCua`, `kemMui`), đừng tự ghi "Asia/Ho_Chi_Minh".
 */
import { reactive } from "vue";
import { activePerson, persons, updateMyPerson } from "../stores/userDataStore.js";
import { updatePerson } from "../stores/profileStore.js";
import { isAuthenticated } from "../stores/authStore.js";

export const MUI_CHUNG = "Asia/Ho_Chi_Minh";
const DA_NOI = /^Etc\/GMT-[78]$/;
const nho = reactive({});            // câu trả lời trong lần mở trang này: { "1970-06-15": "Etc/GMT-8" }
const khoa = (sinh) => String(sinh || "").replace(" ", "T").slice(0, 16);
const ngay = (sinh) => khoa(sinh).slice(0, 10);      // sửa giờ trong cùng ngày thì nơi sinh vẫn là nơi ấy

export const coDoiGio = (sinh) => {
  const k = khoa(sinh);
  return k.length === 16 && k >= "1943" && k < "1976";
};

/** Hồ sơ mang ngày sinh này: người đang xem trước, rồi tới người trùng cả giờ, rồi tới người trùng ngày. */
function hoSoCua(sinh) {
  const n = ngay(sinh);
  if (n.length < 10) return undefined;
  const cung = [activePerson.value, ...(persons.value || [])].filter((p) => p && ngay(p.birth_datetime_local) === n);
  return cung.find((p) => khoa(p.birth_datetime_local) === khoa(sinh)) || cung[0];
}

/** Múi giờ của đồng hồ nơi sinh, tra theo chính ngày giờ sinh nên đổi ngày là câu trả lời cũ tự hết hiệu lực. */
export function muiCua(sinh) {
  const m = hoSoCua(sinh)?.timezone;
  return DA_NOI.test(m || "") ? m : nho[ngay(sinh)] || m || MUI_CHUNG;
}

/** Ưu tiên múi giờ nước ngoài lưu trên hồ sơ; nếu rỗng hoặc mặc định Việt Nam thì dùng `muiCua(birth)` (ADR-0040). */
export function resolvePersonTimezone(person, birthOverride = undefined) {
  const tz = person?.timezone;
  if (tz && tz !== MUI_CHUNG) return tz;
  return muiCua(birthOverride ?? person?.birth_datetime_local);
}

/** Ở ô nhập: câu vừa chọn đi trước hồ sơ cũ. Bấm "Huỷ" thì mọi lá số vẫn theo hồ sơ. */
export const muiDangNhap = (sinh) => nho[ngay(sinh)] || muiCua(sinh);

export const nhoMui = (sinh, mui) => { nho[ngay(sinh)] = mui; };

/** Khách trả lời ở chỗ đang xem lá: nhớ, và ghi vào hồ sơ để lần sau khỏi hỏi. */
export async function luuMui(sinh, mui) {
  const p = hoSoCua(sinh);
  if (p && isAuthenticated.value) await updateMyPerson(p.id, { timezone: mui });
  else if (p) updatePerson(p.id, { timezone: mui });
  nhoMui(sinh, mui);
}

/** Các nước để chọn trong hồ sơ. Câu trả lời về đồng hồ 1943–1975 cũng là Việt Nam, không bày mã ra cho khách. */
export const NUOC_SINH = [[MUI_CHUNG, "Việt Nam"], ["Asia/Bangkok", "Thái Lan, Lào, Campuchia"], ["Asia/Hong_Kong", "Hồng Kông"], ["Asia/Tokyo", "Nhật Bản"], ["UTC", "Giờ quốc tế (UTC)"]];
export const nuocCua = (mui) => (!mui || DA_NOI.test(mui) || mui === "Asia/Saigon" ? MUI_CHUNG : mui);

/** Múi giờ để ghi vào hồ sơ: sinh ở nước khác thì theo nước ấy, ở Việt Nam thì theo câu trả lời về đồng hồ nơi sinh. */
export const muiDeLuu = (sinh, nuoc) => (nuocCua(nuoc) === MUI_CHUNG ? muiDangNhap(sinh) : nuoc);

const O_SINH = {
  birth_datetime_local: "timezone", birth: "timezone", birth_con: "timezone", birth_iso: "timezone", birth_solar: "timezone",
  spouse_birth_iso: "spouse_timezone", birth1: "timezone1", birth2: "timezone2", bo_birth: "bo_timezone", me_birth: "me_timezone",
  person_a_birth: "person_a_timezone", person_b_birth: "person_b_timezone",
};

/** Thêm múi giờ của từng ngày sinh có trong lời gọi; người sinh ngoài quãng ấy thì lời gọi giữ nguyên. */
export function kemMui(than, tra = muiCua) {
  const them = {};
  for (const [o, mui] of Object.entries(O_SINH)) {
    if (!than?.[o] || (than[mui] && than[mui] !== MUI_CHUNG)) continue;
    const m = tra(than[o]);
    if (m !== MUI_CHUNG) them[mui] = m;
  }
  return Object.keys(them).length ? { ...than, ...them } : than;
}

const daHoi = new Map();
/** Hỏi máy chủ: { tru, can_hoi, lua_chon, ly_do, khac, lap_la, nguon }. Cùng một câu hỏi thì chỉ gọi một lần. */
export function hoiDoiGio(sinh, mui = muiCua(sinh)) {
  const k = `${khoa(sinh)}|${mui}`;
  if (!daHoi.has(k)) {
    const q = new URLSearchParams({ luc: khoa(sinh), timezone: mui });
    daHoi.set(k, fetch(`/api/gio-sinh/doi-gio?${q}`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then((d) => { if (!d?.lap_la) throw new Error("thiếu giờ lập lá"); return d; })
      .catch((e) => { daHoi.delete(k); throw e; }));
  }
  return daHoi.get(k);
}

/** Khoảnh khắc sinh thật (cho các bảng chiêm tinh cần giờ quốc tế). Ngoài 1943–1975 thì như cũ. */
export async function lucSinhThat(sinh) {
  if (!coDoiGio(sinh)) return new Date(sinh);
  return new Date(`${(await hoiDoiGio(sinh)).lap_la}:00+07:00`);
}
