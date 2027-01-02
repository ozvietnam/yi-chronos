/**
 * Đếm "khách đi tới bước nào" (ADR-0031). Chỉ gửi: tên bước, điện thoại hay máy tính, nhãn nguồn
 * trong link (?tu=ban-be) và một mã phiên ngẫu nhiên nằm trong sessionStorage — đóng thẻ là mất.
 * Không gửi ngày sinh, tên, tài khoản. Không đếm chủ trang, cũng không đếm người đã bật
 * "đừng theo dõi" trong trình duyệt. Gửi hỏng thì thôi, không ảnh hưởng gì tới trang.
 */
import { authReady, isOwner } from "../stores/authStore.js";
import { watch } from "vue";

const daGhi = new Set();

function trongPhien(khoa, tao) {
  try {
    const cu = window.sessionStorage.getItem(khoa);
    if (cu !== null) return cu;
    const moi = tao();
    window.sessionStorage.setItem(khoa, moi);
    return moi;
  } catch {
    return tao();
  }
}
const taoMa = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => b.toString(16).padStart(2, "0")).join("");
let maDuPhong = "";
const phien = () => trongPhien("yi-phien", () => (maDuPhong ||= taoMa()));
const nguon = () => trongPhien("yi-nguon", () => {
  const tu = (new URLSearchParams(window.location.search).get("tu") || "").toLowerCase();
  return /^[a-z0-9-]{1,20}$/.test(tu) ? tu : "";
});

const KEEPALIVE_MAX_BYTES = 60000;

function payloadByteSize(text) {
  try {
    if (typeof TextEncoder !== "undefined") return new TextEncoder().encode(text).length;
  } catch {}
  return text.length * 3;
}

function gui(buoc) {
  if (isOwner.value) return;
  try {
    const may = window.innerWidth <= 760 ? "dt" : "mt";
    const body = JSON.stringify({ phien: phien(), buoc, may, nguon: nguon() });
    const fitsKeepalive = payloadByteSize(body) <= KEEPALIVE_MAX_BYTES;
    if (
      fitsKeepalive
      && typeof navigator !== "undefined"
      && typeof navigator.sendBeacon === "function"
      && typeof Blob !== "undefined"
    ) {
      try {
        const ok = navigator.sendBeacon("/api/buoc", new Blob([body], { type: "application/json" }));
        if (ok) return;
      } catch {}
    }
    const req = fetch("/api/buoc", {
      method: "POST",
      keepalive: fitsKeepalive,
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body,
    });
    if (req && typeof req.catch === "function") req.catch(() => {});
  } catch {}
}

export function ghiBuoc(buoc) {
  if (typeof window === "undefined" || daGhi.has(buoc)) return;
  if (typeof navigator !== "undefined" && (navigator.doNotTrack === "1" || navigator.globalPrivacyControl)) return;
  daGhi.add(buoc);
  if (authReady.value) { gui(buoc); return; }
  const thoi = watch(authReady, (biet) => { if (biet) { thoi(); gui(buoc); } });   // biết ai đang xem rồi mới gửi
}
