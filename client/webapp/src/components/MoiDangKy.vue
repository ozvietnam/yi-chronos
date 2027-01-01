<script setup>
/** Thay cho màn hình báo lỗi 401: cho khách xem trước bố cục mẫu (Tử Vi / Bát Tự / Chân dung — P1-04) rồi mời đăng ký miễn phí. */
import { computed } from "vue";
import { moDangKy, sangMuc } from "../lib/loiDeHieu.js";

const props = defineProps({
  ten: { type: String, required: true },
  gi: { type: String, default: "" },
  muc: { type: String, default: "" },
});

const XEM_TRUOC = {
  "tu-vi": {
    nhan: "Xem trước cấu trúc mẫu · Lá số Tử Vi 12 cung",
    chuDe: "Bạn thấy ngay cách hệ thống đối chiếu cổ thư (Độ sáng theo phái · Tứ Hóa theo phái · Song Lá giờ Dạ Tý) trước khi tạo tài khoản:",
    the: [
      { tieu: "Cung Mệnh (mẫu)", nd: "Chính tinh + độ sáng theo bảng phái đang chọn, tách bạch lời sách gốc và phần diễn giải dễ hiểu." },
      { tieu: "Tài Bạch · Quan Lộc", nd: "Đối chiếu tam phương tứ chính, nêu rõ tỷ lệ nền thực nghiệm thay vì phán đoán một chiều." },
      { tieu: "12 Đại Vận & Lưu Niên", nd: "Đánh dấu năm chuyển vận và so sánh song song nếu giờ sinh nằm sát mốc 23:00–00:00." },
    ],
    nutPhu: "Mở lá số 12 cung miễn phí tại Trang đầu",
  },
  "bat-tu": {
    nhan: "Xem trước cấu trúc mẫu · Bát Tự Tứ Trụ & Hà Lạc",
    chuDe: "Mỗi hồ sơ hiển thị minh bạch bốn trụ quy đổi theo giờ mặt trời thật và giữ song song các góc nhìn cổ thư:",
    the: [
      { tieu: "Tứ Trụ (Năm · Tháng · Ngày · Giờ)", nd: "Tính theo tiết khí chính xác và hiệu chỉnh giờ đồng hồ Việt Nam giai đoạn 1943–1975." },
      { tieu: "Ngũ hành & Phù ức ↔ Điều hầu", nd: "Khi tỷ trọng phe mình rơi vùng cực biên (< 40% hoặc ≥ 80%), giữ nguyên cả hai cách đọc để tự kiểm chứng." },
      { tieu: "Hai quẻ Hà Lạc", nd: "Tiên Thiên & Hậu Thiên kèm từng lời hào đối chiếu gốc Kinh Dịch, không đoán vận cố định." },
    ],
    nutPhu: "Xem trước lá số miễn phí tại Trang đầu",
  },
  "chan-dung": {
    nhan: "Xem trước cấu trúc mẫu · Chân dung đa phái",
    chuDe: "Gộp ba hệ tham chiếu (Tử Vi · Bát Tự · Hà Lạc) vào một trang duy nhất — chỉ rõ điểm gặp nhau và chỗ khác nhau:",
    the: [
      { tieu: "Điểm đồng thuận", nd: "Gom các tín hiệu lặp lại qua nhiều trường phái để bạn tự soi nhịp năng lượng và phong cách làm việc." },
      { tieu: "Khác biệt & lý do", nd: "Giải thích rõ vì sao Tử Vi và Bát Tự có lúc đọc khác chiều thay vì ép gộp thành một câu kết luận." },
      { tieu: "Gợi ý hành động thực tế", nd: "Chuyển hóa nguyên lý cổ học thành việc cụ thể có thể kiểm chứng qua thực tế đời sống." },
    ],
    nutPhu: "Xem trước lá số miễn phí tại Trang đầu",
  },
};

const banMau = computed(() => XEM_TRUOC[props.muc] || null);
</script>

<template>
  <section class="mdk yi-double-frame yi-corners" :class="{ 'mdk-co-mau': !!banMau }">
    <p v-if="banMau" class="mdk-nhan">{{ banMau.nhan }}</p>
    <h2>{{ ten }}</h2>
    <p v-if="gi">{{ gi }}</p>

    <div v-if="banMau" class="mdk-mau" aria-label="Bản xem trước mẫu minh họa">
      <p class="mdk-chu-de">{{ banMau.chuDe }}</p>
      <div class="mdk-luoi">
        <article v-for="o in banMau.the" :key="o.tieu" class="mdk-the">
          <h3>{{ o.tieu }}</h3>
          <p>{{ o.nd }}</p>
        </article>
      </div>
      <p class="mdk-ghi-chu">Bản xem trước chỉ mô tả cấu trúc mẫu, không chứa dữ liệu cá nhân. Đăng nhập để tính theo ngày sinh của riêng bạn.</p>
    </div>

    <p>Phần này cần tài khoản để lưu hồ sơ và xem lại kết quả đầy đủ. Đăng ký miễn phí, chỉ cần email và mật khẩu.</p>
    <div class="mdk-nut">
      <button type="button" class="chinh" @click="moDangKy('signup')">Đăng ký miễn phí</button>
      <button type="button" @click="moDangKy('login')">Tôi đã có tài khoản</button>
      <button type="button" @click="sangMuc('trang-chu')">{{ banMau ? banMau.nutPhu : 'Xem lá số không cần đăng ký' }}</button>
    </div>
  </section>
</template>

<style scoped>
.mdk {
  max-width: 640px;
  margin: 28px auto;
  padding: 28px 26px;
  border-radius: 8px;
  background: var(--read-surface);
  color: var(--read-text);
  line-height: 1.65;
}
.mdk-co-mau {
  max-width: 820px;
}
.mdk .mdk-nhan {
  display: inline-block;
  margin: 0 0 10px;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-han);
  font-size: 0.78rem;
  font-weight: 700;
}
.mdk h2 {
  margin: 0 0 10px;
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  color: var(--read-heading);
}
.mdk p {
  margin: 0 0 10px;
  font-size: 0.95rem;
  color: var(--read-text-soft);
}
.mdk-mau {
  margin: 18px 0 16px;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.mdk .mdk-chu-de {
  margin: 0 0 12px;
  font-size: 0.9rem;
  color: var(--read-text);
}
.mdk-luoi {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px;
}
.mdk-the {
  padding: 12px 14px;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
}
.mdk-the h3 {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 0.96rem;
  color: var(--read-heading);
}
.mdk-the p {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.mdk .mdk-ghi-chu {
  margin: 12px 0 0;
  font-size: 0.8rem;
  color: var(--read-text-dim);
  font-style: italic;
}
.mdk-nut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 18px;
  margin-top: 20px;
}
.mdk button {
  min-height: 44px;
  padding: 8px 4px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: var(--read-link);
  font: inherit;
  font-size: 0.9375rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 4px;
  cursor: pointer;
  transition: color 160ms var(--ease-out-quart), filter 160ms var(--ease-out-quart);
}
.mdk button:hover {
  color: var(--read-heading);
}
.mdk button:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.mdk .chinh {
  padding: 10px 22px;
  background: var(--read-btn-grad);
  border: 1px solid var(--read-btn-bg);
  color: var(--read-btn-fg);
  box-shadow: var(--read-btn-shadow);
  font-weight: 700;
  text-decoration: none;
}
.mdk .chinh:hover {
  filter: brightness(1.06);
  color: var(--read-btn-fg);
}
@media (prefers-reduced-motion: reduce) {
  .mdk button {
    transition: none;
  }
}
</style>
