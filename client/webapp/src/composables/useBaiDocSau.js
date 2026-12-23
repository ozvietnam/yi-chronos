/**
 * Bài đọc sâu 99 xu viết ở nền (ADR-0024). Bấm một lần, máy chủ viết; trang này chỉ hỏi thăm.
 * Mỗi bảng Tứ Hóa một bài riêng: đổi bảng thì gọi lại `xem`.
 * Đóng trang rồi mở lại, hay mở ở máy khác, vẫn thấy bài hoặc thấy bài đang viết tới đâu. Hỏi thăm không trừ xu.
 */
import { ref } from "vue";
import { baoViDoi } from "../stores/viXu.js";
import { kemTuHoaPhai } from "./useTuHoaPhai.js";

const URL = "/api/tu-vi/phe-menh-sau";
const NHIP_MS = 6000;

export function useBaiDocSau() {
  const bai = ref(null);         // bài, hoặc {error, insufficientXu, need, have}
  const dangViet = ref(false);
  const giay = ref(0);
  const bangKhac = ref([]);      // [{ma, ten}]: bảng Tứ Hóa khác mà lá này đã có bài
  let hen = null;
  let phien = 0;                 // đổi người đang xem thì câu trả lời đến muộn của người cũ bị bỏ
  let daCho = false;             // đã đứng chờ bài này → khi xong không ghi "bản đã lưu"

  function dung() {
    phien += 1;
    clearTimeout(hen);
    dangViet.value = false;
    daCho = false;
  }

  async function goi(url, tuyChon) {
    const r = await fetch(url, { credentials: "include", ...tuyChon });
    const d = await r.json().catch(() => ({}));
    return { ok: r.ok, ma: r.status, d };
  }

  function nhan(d, personKey, so) {
    if (d.status === "processing") {
      dangViet.value = true;
      daCho = true;
      giay.value = d.giay || 0;
      hen = setTimeout(() => hoi(personKey, so), NHIP_MS);
      return;
    }
    dangViet.value = false;
    bangKhac.value = d.bai_bang_khac || [];
    if (d.status === "ok") {
      bai.value = { ...d, from_cache: !daCho };
      if (daCho) baoViDoi();                       // vừa viết xong: xu đã trừ, số trên góc trang phải theo kịp
    } else if (d.status !== "empty") {
      const loi = d.message || "Chưa viết được bài. Xin thử lại sau.";
      if (bai.value?.phe_menh_sau) bai.value = { ...bai.value, luu_y: loi };      // viết lại không thành thì bài đã mua vẫn ở đó
      else if (d.reason === "insufficient_xu") bai.value = { insufficientXu: true, need: d.need, have: d.have, error: loi };
      else bai.value = { error: loi };
    }
    daCho = false;
  }

  async function hoi(personKey, so) {
    try {
      const { ok, ma, d } = await goi(`${URL}/tinh-trang?${new URLSearchParams(kemTuHoaPhai({ person_key: personKey }))}`);
      if (so !== phien) return;
      if (ok) nhan(d, personKey, so);
      else if (dangViet.value && ma >= 500) hen = setTimeout(() => hoi(personKey, so), NHIP_MS);     // máy chủ đang thay bản mới
      else dangViet.value = false;
    } catch {
      if (so === phien && dangViet.value) hen = setTimeout(() => hoi(personKey, so), NHIP_MS);      // mất mạng tạm thời
    }
  }

  /** Mở lá số của ai thì tìm bài đã có hoặc bài đang viết của người ấy. */
  function xem(personKey) {
    dung();
    bai.value = null;
    bangKhac.value = [];
    if (!personKey) return Promise.resolve();
    return hoi(personKey, phien);
  }

  async function viet(personKey, vietLai = false) {
    if (!personKey || dangViet.value) return;
    dung();
    const so = phien;
    dangViet.value = true;
    giay.value = 0;
    try {
      const { ok, d } = await goi(URL, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify(kemTuHoaPhai({ person_key: personKey, force: vietLai })),
      });
      if (so !== phien) return;
      nhan(ok ? d : { status: "error", message: typeof d.detail === "string" ? d.detail : "" }, personKey, so);
    } catch {
      if (so !== phien) return;
      nhan({ status: "error", message: "Mất mạng. Mở lại trang này để xem bài đã được nhận chưa." }, personKey, so);
    }
  }

  return { bai, dangViet, giay, bangKhac, xem, viet, dung };
}
