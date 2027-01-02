<script setup>
/**
 * GlobalBookSourceModal — Bộ bọc mỏng nghe sự kiện `yi:open-book-source` toàn cục
 * và tái sử dụng trực tiếp `BookSourceModal.vue` (ADR-0059, không nhân bản modal).
 *
 * Chỉ nhận sự kiện có `slug` / `bookId` / `monographSlug` hợp lệ và thuộc phạm vi công cộng;
 * yêu cầu `{ libSubTab: "sach" }` không kèm mã cụ thể sẽ đi qua bình thường để `App.vue`
 * chuyển tab Thư viện như cũ.
 */
import BookSourceModal from "./BookSourceModal.vue";
import { useBookSourceModal } from "../composables/useBookSourceModal.js";

const { isOpen, activeSource, closeBookSource } = useBookSourceModal();
</script>

<template>
  <BookSourceModal
    :open="isOpen"
    :source="activeSource"
    @close="closeBookSource"
  />
</template>
