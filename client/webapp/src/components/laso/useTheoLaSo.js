/**
 * Phần phụ của lá số, tải lại mỗi lần an sao. Đổi người đang xem thì bỏ ngay kết quả của người trước, và câu trả lời về trễ cũng bị bỏ:
 * không bao giờ hiện bài của người này dưới lá của người kia.
 */
import { ref, watch } from "vue";
import { activePerson } from "../../stores/userDataStore.js";

export const khoaNguoi = () => activePerson.value?.person_key;

export function useTheoLaSo(laSo, tai) {
  const ketQua = ref(null);
  const dangTai = ref(false);
  let phien = 0;
  let cua;
  watch(laSo, async () => {
    const so = ++phien;
    if (cua !== khoaNguoi()) ketQua.value = null;
    cua = khoaNguoi();
    dangTai.value = true;
    try {
      const d = await tai();
      if (so === phien) ketQua.value = d || null;
    } catch (e) {
      if (so === phien) {
        ketQua.value = null;
        console.warn("Không tải được một phần phụ của lá số:", e);
      }
    } finally {
      if (so === phien) dangTai.value = false;
    }
  }, { immediate: true });
  return { ketQua, dangTai };
}

/** Hỏi máy chủ theo hồ sơ đang xem; chưa có hồ sơ thì thôi. */
export async function hoiTheoNguoi(url) {
  if (!khoaNguoi()) return null;
  const r = await fetch(url, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ person_key: khoaNguoi() }),
  });
  if (!r.ok) return null;
  const d = await r.json().catch(() => null);
  return d && typeof d === "object" && !Array.isArray(d) && d.status === "ok" ? d : null;
}
