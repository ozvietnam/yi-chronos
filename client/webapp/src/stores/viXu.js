/** Nơi nào vừa làm số xu thay đổi thì gọi baoViDoi(); số xu ở góc trang nghe `lanViDoi` để hỏi lại máy chủ. */
import { ref } from "vue";

export const lanViDoi = ref(0);
export function baoViDoi() {
  lanViDoi.value += 1;
}
