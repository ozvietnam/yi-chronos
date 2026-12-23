<script setup>
/**
 * Chọn bảng Tứ Hóa theo phái, một dòng dưới lá số.
 * Các phái chép khác nhau ở ba can Mậu, Canh, Nhâm; phái nào cũng kèm nguồn, không phái nào được coi là đúng hơn.
 */
import { computed } from "vue";
import { luaChonTuHoa, phaiTuHoa, tenPhaiDangChon } from "../composables/useTuHoaPhai.js";

defineProps({ disabled: { type: Boolean, default: false } });
const emit = defineEmits(["doi"]);

const dangChon = computed(() => luaChonTuHoa.value?.cac_phai?.find((p) => p.ma === phaiTuHoa.value));

function nhan(phai) {
  if (!luaChonTuHoa.value.khac_nhau) return phai.ten;
  return `${phai.ten}: ${phai.tu_hoa["Khoa"]} hóa Khoa, ${phai.tu_hoa["Kỵ"]} hóa Kỵ`;
}

function chon(event) {
  phaiTuHoa.value = event.target.value;
  emit("doi");
}
</script>

<template>
  <div v-if="luaChonTuHoa" class="thp">
    <label>
      Bảng Tứ Hóa
      <select :value="phaiTuHoa" :disabled="disabled" @change="chon">
        <option v-for="p in luaChonTuHoa.cac_phai" :key="p.ma" :value="p.ma">{{ nhan(p) }}</option>
      </select>
    </label>
    <p v-if="luaChonTuHoa.khac_nhau">Can {{ luaChonTuHoa.can }}: các phái chép khác nhau.</p>
    <p v-else>
      Can {{ luaChonTuHoa.can }}: các phái chép như nhau, lá số không đổi. Chọn phái khác chỉ đổi vận hạn ở những tầng
      có can Mậu, Canh, Nhâm.
    </p>
    <p v-if="dangChon">Nguồn: {{ dangChon.nguon }}.</p>
    <p v-if="tenPhaiDangChon">Bảng này áp cho lá số, vận hạn, bài luận theo sách, đọc theo chủ đề, chân dung, bài đọc sâu (99 xu) và mục tình duyên, hợp tuổi. Bài đọc sâu viết theo bảng nào thì lưu riêng cho bảng ấy; viết thêm một bảng khác là một bài mới, 99 xu.</p>
  </div>
</template>

<style scoped>
.thp {
  margin: 14px 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.6;
  color: var(--read-text-dim);
}
.thp p {
  margin: 4px 0 0;
}
.thp select {
  display: block;
  box-sizing: border-box;
  width: 100%;
  margin: 4px 0 0;
  padding: 6px 8px;
  color: var(--read-text);
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  font: inherit;
}
</style>
