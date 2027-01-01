<script setup>
/**
 * ActivePersonBar — thanh "Đang xem [tên] · Đổi người" cho mọi panel phân tích.
 *
 * Anh chốt 2026-07-18: ngày sinh NHẬP 1 LẦN DUY NHẤT ở quản lý tài khoản (tab Hồ sơ);
 * panel phân tích KHÔNG còn ô gõ ngày sinh — chỉ hiện người đang xem + đổi profile.
 * Đọc từ MỘT NGUỒN: userDataStore.activePerson. Đổi người = setActivePerson (mọi panel theo).
 */
import { computed } from "vue";
import { persons, activePerson, activePersonKey, setActivePerson, personLabel } from "../stores/userDataStore.js";
import GioDongHo from "./GioDongHo.vue";

const props = defineProps({
  hideName: { type: Boolean, default: false },
});

const hasBirthDatetime = computed(() => !!(activePerson.value && String(activePerson.value.birth_datetime_local || "").trim()));
const hasPerson = computed(() => {
  const p = activePerson.value;
  if (!p) return false;
  return !!(
    String(p.birth_datetime_local || "").trim()
    || p.birth_year
    || String(p.name || "").trim()
  );
});
const list = computed(() => persons.value || []);

function fmtBirth(bd) {
  if (!bd) return "—";
  const [d, t] = String(bd).split("T");
  const [y, m, day] = (d || "").split("-");
  if (!y) return bd;
  return `${day}/${m}/${y}${t ? " " + t.slice(0, 5) : ""}`;
}
function onSwitch(e) { setActivePerson(e.target.value); }
function goProfiles() { window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: "profiles" })); }
</script>

<template>
  <div class="apb">
    <template v-if="hasPerson">
      <span v-if="!hideName" class="apb-name">{{ personLabel(activePerson) }}</span>
      <span v-if="hasBirthDatetime" class="apb-meta">
        sinh {{ fmtBirth(activePerson.birth_datetime_local) }} <em>dương</em>
        <template v-if="activePerson.gender"> · {{ activePerson.gender }}</template>
      </span>
      <span v-else-if="activePerson.birth_year" class="apb-meta">
        sinh {{ activePerson.birth_year }}
        <template v-if="activePerson.gender"> · {{ activePerson.gender }}</template>
      </span>
      <span v-else class="apb-meta">Chưa có ngày sinh</span>
      <select
        v-if="list.length > 1"
        class="apb-switch"
        :value="activePersonKey"
        aria-label="Đổi người xem"
        @change="onSwitch"
      >
        <option v-for="p in list" :key="p.person_key || p.person_id" :value="p.person_key || p.person_id">
          {{ personLabel(p) }}
        </option>
      </select>
      <button type="button" class="apb-link" @click="goProfiles" title="Thêm / sửa hồ sơ ở tab Hồ sơ">
        {{ list.length > 1 ? "+ Hồ sơ" : "Đổi người" }}
      </button>
      <GioDongHo v-if="hasBirthDatetime" :sinh="activePerson.birth_datetime_local || ''" />
    </template>
    <template v-else>
      <span class="apb-name">Chưa có hồ sơ</span>
      <button type="button" class="apb-link" @click="goProfiles">+ Nhập ngày sinh ở tab Hồ sơ</button>
    </template>
  </div>
</template>

<style scoped>
.apb {
  display: flex; align-items: baseline; flex-wrap: wrap; gap: 8px 12px;
  padding: 8px 0 10px; margin-bottom: 14px;
  border: 0;
  border-bottom: 1px solid var(--read-border);
  background: transparent;
  font-size: calc(0.875rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text);
}
.apb-name { font-family: var(--font-display); font-weight: 700; color: var(--read-heading); }
.apb-meta { color: var(--read-text-dim); font-size: 0.92em; font-variant-numeric: tabular-nums; }
.apb-meta em { font-style: normal; opacity: 0.88; }
.apb-switch {
  margin-left: auto; min-height: 36px; padding: 4px 10px; border-radius: 6px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface); color: var(--read-text);
  font-size: 0.875rem;
}
.apb-link {
  background: none; border: none; cursor: pointer; padding: 2px 4px;
  color: var(--read-link); font-size: 0.875rem; font-weight: 600;
  text-decoration: underline; text-underline-offset: 3px;
}
.apb-switch + .apb-link { margin-left: 0; }
</style>
