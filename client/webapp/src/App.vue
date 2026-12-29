<script setup>
import { computed, defineAsyncComponent, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { BookOpen, Compass, House, Link2, MessageCircle, RotateCcw, SlidersHorizontal } from "lucide-vue-next";
import SchoolIcon from "./components/SchoolIcon.vue";
import NavDropdown from "./components/NavDropdown.vue";
import UserBadge from "./components/UserBadge.vue";
import OnboardingModal from "./components/OnboardingModal.vue";
import { rememberActiveTab, takeTabToRestore } from "./lib/chunkReload.js";
import { shouldRefreshUniverse } from "./utils/universeRefresh.js";
const AdminPanel = defineAsyncComponent(() => import("./components/AdminPanel.vue"));
const HermesAdminPanel = defineAsyncComponent(() => import("./components/HermesAdminPanel.vue"));
const MyPublicationsPanel = defineAsyncComponent(() => import("./components/MyPublicationsPanel.vue"));
import WikiPopup from "./components/WikiPopup.vue";
import { authReady, isAuthenticated, isOwner } from "./stores/authStore.js";
import { ghiBuoc } from "./lib/buoc.js";
import TrangChu from "./components/TrangChu.vue";
import MoiDangKy from "./components/MoiDangKy.vue";
import { activePerson, activeBirthDatetime, personLabel } from "./stores/userDataStore.js";
import ReadingControls from "./components/ReadingControls.vue";
import { useReadingPrefs } from "./composables/useReadingPrefs.js";
const UniverseCore = defineAsyncComponent(() => import("./components/UniverseCore.vue"));
const MaiHoaClock3D = defineAsyncComponent(() => import("./components/MaiHoaClock3D.vue"));
const LucHaoResultPage = defineAsyncComponent(() => import("./components/LucHaoResultPage.vue"));
const ThanSoPanel = defineAsyncComponent(() => import("./components/ThanSoPanel.vue"));
const VuTruLucNay = defineAsyncComponent(() => import("./components/vutru/VuTruLucNay.vue"));
const PersonalResonance = defineAsyncComponent(() => import("./components/PersonalResonance.vue"));
const FeedbackPanel = defineAsyncComponent(() => import("./components/FeedbackPanel.vue"));
const SkyChartPanel = defineAsyncComponent(() => import("./components/SkyChartPanel.vue"));
const LifeTimelinePanel = defineAsyncComponent(() => import("./components/LifeTimelinePanel.vue"));
const TransitTimelinePanel = defineAsyncComponent(() => import("./components/TransitTimelinePanel.vue"));
const SolarReturnsPanel = defineAsyncComponent(() => import("./components/SolarReturnsPanel.vue"));
const ProgressionsPanel = defineAsyncComponent(() => import("./components/ProgressionsPanel.vue"));
const LunarReturnsPanel = defineAsyncComponent(() => import("./components/LunarReturnsPanel.vue"));
const SolarArcPanel = defineAsyncComponent(() => import("./components/SolarArcPanel.vue"));
const EclipsesPanel = defineAsyncComponent(() => import("./components/EclipsesPanel.vue"));
const YiTimelineNarrativePanel = defineAsyncComponent(() => import("./components/YiTimelineNarrativePanel.vue"));
const YiDiepPanel = defineAsyncComponent(() => import("./components/YiDiepPanel.vue"));
const PersonalQuaiPanel = defineAsyncComponent(() => import("./components/PersonalQuaiPanel.vue"));
const GPSPanel = defineAsyncComponent(() => import("./components/GPSPanel.vue"));
const FamilySystemPanel = defineAsyncComponent(() => import("./components/FamilySystemPanel.vue"));
const GieoDuyenPanel = defineAsyncComponent(() => import("./components/GieoDuyenPanel.vue"));
const GiaDaoPanel = defineAsyncComponent(() => import("./components/GiaDaoPanel.vue"));
const ProfilesPanel = defineAsyncComponent(() => import("./components/ProfilesPanel.vue"));
import TabIntro from "./components/TabIntro.vue";
const LienHoaPanel = defineAsyncComponent(() => import("./components/LienHoaPanel.vue"));
const BatTuPanel = defineAsyncComponent(() => import("./components/BatTuPanel.vue"));
const HealthPanel = defineAsyncComponent(() => import("./components/HealthPanel.vue"));
const KyMonPanel = defineAsyncComponent(() => import("./components/KyMonPanel.vue"));
const HoangCucPanel = defineAsyncComponent(() => import("./components/HoangCucPanel.vue"));
const PhongThuyPanel = defineAsyncComponent(() => import("./components/PhongThuyPanel.vue"));
const NhanTuongPanel = defineAsyncComponent(() => import("./components/NhanTuongPanel.vue"));
const ThietBanPanel = defineAsyncComponent(() => import("./components/ThietBanPanel.vue"));
const TamThucPanel = defineAsyncComponent(() => import("./components/TamThucPanel.vue"));
const ChinhTinhLibraryPanel = defineAsyncComponent(() => import("./components/ChinhTinhLibraryPanel.vue"));
const NguCucLibraryPanel = defineAsyncComponent(() => import("./components/NguCucLibraryPanel.vue"));
const ThanMenhLibraryPanel = defineAsyncComponent(() => import("./components/ThanMenhLibraryPanel.vue"));
const VongSaoLibraryPanel = defineAsyncComponent(() => import("./components/VongSaoLibraryPanel.vue"));
const TuViLaSoPanel = defineAsyncComponent(() => import("./components/TuViLaSoPanel.vue"));
const DangSonPanel = defineAsyncComponent(() => import("./components/DangSonPanel.vue"));
const CungPhuTheBacPhaiPanel = defineAsyncComponent(() => import("./components/CungPhuTheBacPhaiPanel.vue"));
const ChieuDomKinhPanel = defineAsyncComponent(() => import("./components/ChieuDomKinhPanel.vue"));
const YiHermesChat = defineAsyncComponent(() => import("./components/YiHermesChat.vue"));
const HoiHermesPanel = defineAsyncComponent(() => import("./components/HoiHermesPanel.vue"));
const ChanDungPanel = defineAsyncComponent(() => import("./components/ChanDungPanel.vue"));
const TrangHoiTuPanel = defineAsyncComponent(() => import("./components/TrangHoiTuPanel.vue"));
const DeepReadingPanel = defineAsyncComponent(() => import("./components/DeepReadingPanel.vue"));
const AtomVerifyPanel = defineAsyncComponent(() => import("./components/AtomVerifyPanel.vue"));
const LexiconPanel = defineAsyncComponent(() => import("./components/LexiconPanel.vue"));
const SettingsPanel = defineAsyncComponent(() => import("./components/SettingsPanel.vue"));
const ResearchPanel = defineAsyncComponent(() => import("./components/ResearchPanel.vue"));
const MasterView = defineAsyncComponent(() => import("./components/wiki/MasterView.vue"));
const MaiHoaCastPanel = defineAsyncComponent(() => import("./components/wiki/MaiHoaCastPanel.vue"));
const KinhDichBrowser = defineAsyncComponent(() => import("./components/wiki/KinhDichBrowser.vue"));
const KinhDichGraph = defineAsyncComponent(() => import("./components/wiki/KinhDichGraph.vue"));
const HaoSpacedRepetition = defineAsyncComponent(() => import("./components/wiki/HaoSpacedRepetition.vue"));
const LuuVanDashboard = defineAsyncComponent(() => import("./components/wiki/LuuVanDashboard.vue"));
const NhatKyVanPanel = defineAsyncComponent(() => import("./components/wiki/NhatKyVanPanel.vue"));
const LuuNguyetTimeline = defineAsyncComponent(() => import("./components/wiki/LuuNguyetTimeline.vue"));
const RestoredLibrary = defineAsyncComponent(() => import("./components/library/RestoredLibrary.vue"));
const SachDungToiDau = defineAsyncComponent(() => import("./components/library/SachDungToiDau.vue"));
const WikiChuyenKhao12Phai = defineAsyncComponent(() => import("./components/wiki/WikiChuyenKhao12Phai.vue"));
const CrossCastPanel = defineAsyncComponent(() => import("./components/wiki/CrossCastPanel.vue"));
const PublishingWorkspace = defineAsyncComponent(() => import("./components/publishing/PublishingWorkspace.vue"));
const LibraryView = defineAsyncComponent(() => import("./components/publishing/LibraryView.vue"));
import { applyBirthFromUrlOnMount } from "./composables/useBirthShare.js";
import { getActiveRuleset, getNatalUniverse, getPlanetPositions, getUniverseNow, submitFeedback, submitPersonalProfile } from "./lib/api";
import {
  createEmptyProfile,
  loadProfilesState,
  persistProfilesState,
  toPersonalProfileApiPayload
} from "./lib/profilesStorage";

const { profiles: profilesInitial, activeId: profilesActiveInitial } = loadProfilesState();
const profiles = ref(profilesInitial);
const activeProfileId = ref(profilesActiveInitial);

const universe = ref(null);
const planetPositions = ref(null);
const personal = ref(null);
const feedbackStatus = ref("");
const error = ref("");
const loadingUniverse = ref(false);
const loiVuTru = ref("");

// Lá số trên nền vũ trụ thật (natal mode cho UniverseCore)
const natalData = ref(null);
const vanhMuonXem = ref(null);
const natalLoading = ref(false);
const natalError = ref("");
async function loadNatal() {
  const at = activeBirthDatetime.value;
  if (!at) {
    natalError.value = "Chưa có ngày sinh — chọn người ở hồ sơ trước.";
    return;
  }
  natalLoading.value = true;
  natalError.value = "";
  try {
    natalData.value = await getNatalUniverse({ at });
  } catch (err) {
    natalError.value = err?.message || String(err);
  } finally {
    natalLoading.value = false;
  }
}
function clearNatal() {
  natalData.value = null;
}
const activeRuleset = ref(null);
const SCHOOL_VI = { bac_phai: "Bắc phái", nam_phai: "Nam phái", trung_chau: "Trung Châu", dang_son: "Đằng Sơn", tu_vi_bon_ba: "Bôn Ba", tu_vi_huy_tuan: "Huy Tuấn" };
// Nhãn pill phái: dịch + DEDUPE (school == ruleset_id thì hiện 1, tránh "bac_phai · bac_phai")
const rulesetPill = computed(() => {
  const r = activeRuleset.value;
  if (!r || !r.ziwei_school) return "";
  const school = SCHOOL_VI[r.ziwei_school] || r.ziwei_school;
  let rid = r.ziwei_ruleset_id || "";
  // Bỏ tiền tố trùng tên phái (bac_phai_v1 → v1) để pill gọn: "Bắc phái · v1"
  if (rid.startsWith(r.ziwei_school)) rid = rid.slice(r.ziwei_school.length).replace(/^_/, "");
  return rid ? `${school} · ${rid}` : school;
});
const now = ref(new Date());
const selectedTimeZone = ref("Asia/Ho_Chi_Minh");
const activeMainTab = ref("trang-chu");

// Các mục máy chủ chỉ mở cho người có tài khoản. Khách bấm vào thì thấy lời mời nói rõ mục ấy là gì,
// thay cho màn hình dựng dở với dòng "401 Not authenticated".
const CAN_TAI_KHOAN = {
  "tu-vi": ["Lá số Tử Vi đầy đủ", "Đủ hơn một trăm sao, mười hai đại vận, và lời luận theo từng chủ đề của đời mình."],
  "bat-tu": ["Bát Tự và Hà Lạc", "Bốn trụ năm, tháng, ngày, giờ, năm hành cân lệch ra sao, và hai quẻ gốc của đời mình."],
  "chan-dung": ["Chân dung", "Gộp ba lá số thành một trang để soi mình là người thế nào."],
  "hoi-hermes": ["Hỏi chuyên gia", "Đặt một câu hỏi của bạn. Nhiều trường phái cùng đọc rồi đối chiếu với nhau."],
  "deep-reading": ["Bài đọc sâu cả lá số", "Bài dài nhiều phần, in nguyên câu sách kèm tên sách và trang."],
  "my-publications": ["Kết quả đã lưu", "Các bài bạn từng xem được giữ ở đây."],
  settings: ["Cài đặt", "Chỉnh cách trang hoạt động cho tài khoản của bạn."],
};
const tabHien = computed(() => {
  if (!(activeMainTab.value in CAN_TAI_KHOAN) || isAuthenticated.value) return activeMainTab.value;
  return authReady.value ? "moi-dang-ky" : "cho-dang-nhap";
});

// Thư viện chia 2 sub-tab song song: 🔯 Tử Vi (sao/cung/cục) ⟷ 📚 Sách phục chế.
const libSubTab = ref("tu-vi");
// Hợp nhất 1 nơi tra sao: lá số bấm "📖 sao" → chuyển tab Thư viện + mở đúng sao.
const tuviLibRef = ref(null);
async function openLibraryStar(sao) {
  activeMainTab.value = "library";
  libSubTab.value = "tu-vi";   // mở đúng sub-tab Tử Vi
  await nextTick();
  let tries = 0;
  const tryOpen = () => {
    if (tuviLibRef.value?.openToStar) tuviLibRef.value.openToStar(sao);
    else if (tries++ < 20) setTimeout(tryOpen, 80);   // chờ async component render
  };
  tryOpen();
}

// Cấu trúc nav — gom mỗi nhóm vào 1 dropdown (menu xổ). Data-driven cho gọn.
const NAV_GROUPS = [
  { label: "Dữ liệu", tabs: [
    { id: "profiles", icon: "profiles", label: "Hồ sơ" },
    { id: "my-publications", icon: "my-publications", label: "Kết quả" },
  ] },
  { label: "Luận giải", tabs: [
    { id: "hoi-tu", icon: "hoi-tu", label: "Trang Hội Tụ" },
    { id: "chan-dung", icon: "chan-dung", label: "Chân dung" },
    { id: "hoi-hermes", icon: "hoi-hermes", label: "Hỏi chuyên gia" },
    { id: "deep-reading", icon: "deep-reading", label: "Sổ tay chuyên sâu" },
  ] },
  { label: "Trường phái", tabs: [
    { id: "universe", icon: "universe", label: "Vũ trụ hiện tại" },
    { id: "western", icon: "western", label: "Chiêm tinh phương Tây" },
    { id: "maihoa", icon: "maihoa", label: "Mai Hoa" },
    { id: "luc-hao", icon: "luc-hao", label: "Lục Hào" },
    { id: "lien-hoa", icon: "lien-hoa", label: "Liên Hoa" },
    { id: "bat-tu", icon: "bat-tu", label: "Bát Tự" },
    { id: "tu-vi", icon: "tu-vi", label: "Tử Vi" },
    { id: "ky-mon", icon: "ky-mon", label: "Kỳ Môn" },
    { id: "pytago", icon: "pytago", label: "Thần số học" },
    { id: "hoang-cuc", icon: "hoang-cuc", label: "Hoàng Cực" },
    { id: "phong-thuy", icon: "phong-thuy", label: "Phong Thủy & Trạch Nhật" },
    { id: "nhan-tuong", icon: "nhan-tuong", label: "Nhân Tướng Học" },
    { id: "thiet-ban", icon: "thiet-ban", label: "Thiết Bản Thần Số" },
    { id: "tam-thuc", icon: "tam-thuc", label: "Tam Thức (Lục Nhâm · Thái Ất)" },
  ] },
  { label: "Tổng hợp", tabs: [
    { id: "library", icon: "library", label: "Thư viện" },
    { id: "gieo-duyen", icon: "gieo-duyen", label: "Gieo duyên" },
    { id: "family", icon: "family", label: "Gia đạo" },
    { id: "gps", icon: "gps", label: "Nhịp giờ trong ngày" },
    { id: "health", icon: "health", label: "Sức khỏe" },
    { id: "settings", icon: "settings", label: "Cài đặt" },
  ] },
];
const NAV_USER_GROUPS = [
  { label: "Luận giải", tabs: [
    { id: "hoi-tu", icon: "hoi-tu", label: "Trang Hội Tụ" },
    { id: "chan-dung", icon: "chan-dung", label: "Chân dung" },
    { id: "hoi-hermes", icon: "hoi-hermes", label: "Hỏi chuyên gia" },
    { id: "deep-reading", icon: "deep-reading", label: "Sổ tay chuyên sâu" },
    { id: "my-publications", icon: "my-publications", label: "Bài luận đã lưu" },
  ] },
  { label: "Môn cổ học", tabs: [
    { id: "tu-vi", icon: "tu-vi", label: "Tử Vi" },
    { id: "bat-tu", icon: "bat-tu", label: "Bát Tự & Hà Lạc" },
    { id: "maihoa", icon: "maihoa", label: "Mai Hoa" },
    { id: "luc-hao", icon: "luc-hao", label: "Lục Hào" },
    { id: "lien-hoa", icon: "lien-hoa", label: "Liên Hoa" },
    { id: "ky-mon", icon: "ky-mon", label: "Kỳ Môn" },
    { id: "hoang-cuc", icon: "hoang-cuc", label: "Hoàng Cực" },
    { id: "phong-thuy", icon: "phong-thuy", label: "Phong Thủy & Trạch Nhật" },
    { id: "nhan-tuong", icon: "nhan-tuong", label: "Nhân Tướng Học" },
    { id: "thiet-ban", icon: "thiet-ban", label: "Thiết Bản Thần Số" },
    { id: "tam-thuc", icon: "tam-thuc", label: "Tam Thức (Lục Nhâm · Thái Ất)" },
    { id: "western", icon: "western", label: "Chiêm tinh phương Tây" },
    { id: "pytago", icon: "pytago", label: "Thần số học" },
    { id: "universe", icon: "universe", label: "Vũ trụ hiện tại" },
  ] },
  { label: "Thư viện & Đời sống", tabs: [
    { id: "library", icon: "library", label: "Thư viện sách" },
    { id: "gieo-duyen", icon: "gieo-duyen", label: "Gieo duyên" },
    { id: "family", icon: "family", label: "Gia đạo" },
    { id: "gps", icon: "gps", label: "Nhịp giờ trong ngày" },
    { id: "health", icon: "health", label: "Sức khỏe" },
  ] },
  { label: "Tài khoản", tabs: [
    { id: "profiles", icon: "profiles", label: "Hồ sơ" },
    { id: "settings", icon: "settings", label: "Cài đặt" },
  ] },
];
const NAV_DEV = { label: "Điển tịch · Quản trị", tabs: [
  { id: "lexicon", icon: "lexicon", label: "Từ điển thuật ngữ" },
  { id: "research", icon: "research", label: "Khảo cứu chuyên sâu" },
  { id: "wiki", icon: "wiki", label: "Tàng thư Tổ sư" },
  { id: "publishing", icon: "publishing", label: "Phục chế & Dịch sách" },
  { id: "admin", icon: "admin", label: "Quản trị hệ thống" },
  { id: "admin-hermes", icon: "admin-hermes", label: "Điều phối Hội đồng" },
  { id: "atom-verify", icon: "atom-verify", label: "Kiểm định mệnh đề" },
] };

// 🔒 Chặn user thường lạc vào tab owner-only. Nav đã ẩn nhóm Dev (v-if isOwner);
// đây là LỚP 2: nếu state cũ / điều hướng lập trình đưa user tới tab admin → kéo về trang đầu.
const OWNER_ONLY_TABS = NAV_DEV.tabs.map((t) => t.id);
watch([isOwner, activeMainTab], () => {
  if (!isOwner.value && OWNER_ONLY_TABS.includes(activeMainTab.value)) {
    activeMainTab.value = "trang-chu";
  }
}, { immediate: true });

// Sau một lần TỰ tải lại vì đã có bản build mới (lib/chunkReload.js): đưa người dùng về đúng mục
// họ vừa bấm thay vì mục mặc định. Chỉ nhận mục có trên thanh điều hướng của bản đang chạy; mục
// chỉ-chủ thì chờ tới khi biết chắc là chủ (lớp chặn ở trên sẽ đẩy về trang đầu nếu đặt sớm).
const NAV_KHACH_THEM = { label: "Khám phá thêm", tabs: [
  { id: "hoi-tu", icon: "hoi-tu", label: "Trang Hội Tụ" },
  { id: "chan-dung", icon: "chan-dung", label: "Chân Dung" },
  { id: "tu-vi", icon: "tu-vi", label: "Tử Vi đầy đủ" },
  { id: "bat-tu", icon: "bat-tu", label: "Bát Tự" },
  { id: "maihoa", icon: "maihoa", label: "Mai Hoa" },
  { id: "luc-hao", icon: "luc-hao", label: "Lục Hào" },
  { id: "lien-hoa", icon: "lien-hoa", label: "Liên Hoa" },
  { id: "ky-mon", icon: "ky-mon", label: "Kỳ Môn" },
  { id: "hoang-cuc", icon: "hoang-cuc", label: "Hoàng Cực" },
  { id: "phong-thuy", icon: "phong-thuy", label: "Phong Thủy & Trạch Nhật" },
  { id: "nhan-tuong", icon: "nhan-tuong", label: "Nhân Tướng Học" },
  { id: "thiet-ban", icon: "thiet-ban", label: "Thiết Bản Thần Số" },
  { id: "tam-thuc", icon: "tam-thuc", label: "Tam Thức (Lục Nhâm · Thái Ất)" },
  { id: "western", icon: "western", label: "Chiêm tinh phương Tây" },
  { id: "pytago", icon: "pytago", label: "Thần số học" },
  { id: "universe", icon: "universe", label: "Vũ trụ hiện tại" },
  { id: "profiles", icon: "profiles", label: "Hồ sơ" },
  { id: "my-publications", icon: "my-publications", label: "Kết quả đã lưu" },
  { id: "library", icon: "library", label: "Thư viện sách" },
  { id: "gieo-duyen", icon: "gieo-duyen", label: "Gieo Duyên" },
  { id: "family", icon: "family", label: "Gia đạo" },
  { id: "gps", icon: "gps", label: "Nhịp giờ trong ngày" },
  { id: "health", icon: "health", label: "Sức khỏe" },
  { id: "settings", icon: "settings", label: "Cài đặt" },
] };

const NAV_TAB_IDS = ["trang-chu", "deep-reading", ...NAV_GROUPS.flatMap((group) => group.tabs), ...NAV_DEV.tabs].map((t) => t.id);
let tabToRestore = takeTabToRestore();
if (!NAV_TAB_IDS.includes(tabToRestore)) tabToRestore = null;
function restoreTabIfAllowed() {
  if (!tabToRestore) return;
  if (OWNER_ONLY_TABS.includes(tabToRestore) && !isOwner.value) return;
  activeMainTab.value = tabToRestore;
  tabToRestore = null;
}
restoreTabIfAllowed();
watch(isOwner, restoreTabIfAllowed);
rememberActiveTab(activeMainTab.value);
watch(activeMainTab, (tab) => {
  rememberActiveTab(tab);
  if (tab !== tabToRestore) tabToRestore = null;   // người dùng đã tự sang mục khác → không kéo về nữa
  window.scrollTo({ top: 0 });                      // thanh mục dính trên đầu: đang đọc giữa trang mà sang mục khác thì phải thấy từ đầu
});
// Đang ở trang đầu mà bấm "Trang đầu": quay lên lá số, vì phần đọc rất dài.
function veTrangDau() {
  if (activeMainTab.value === "trang-chu") window.scrollTo({ top: 0, behavior: "smooth" });
  else activeMainTab.value = "trang-chu";
}
// Chân Dung → bấm sản phẩm tốt nhất → nhảy tab tương ứng (deep tạm về Hội Đồng — luận sâu nhất hiện có)
function onOpenProduct(key) {
  const map = { council: "hoi-hermes", deep: "deep-reading", duyen: "gieo-duyen" };
  activeMainTab.value = map[key] || "hoi-hermes";
}
// Chân Dung → nhảy sang TRANG CHUYÊN GIA luận sâu (Bát Tự 'bat-tu' / Tử Vi 'tu-vi' / Thần Số 'pytago')
function onOpenPage(tab) {
  activeMainTab.value = tab;
  if (typeof window !== "undefined") window.scrollTo({ top: 0, behavior: "smooth" });
}
// Publishing tab state: null = Library gallery, "<book_id>" = Workspace
const publishingSelectedBook = ref(null);
function openBookInWorkspace(bookId) { publishingSelectedBook.value = bookId; }
function backToLibrary() { publishingSelectedBook.value = null; }
const activeTuViSchool = ref("bac-phai");
const latestLucHaoResult = ref(null);
const latestLucHaoMeta = ref(null);
const urlBirthBanner = ref(null);
const urlBirthBannerDismissed = ref(false);
let clockTimer;
let universeRefreshTimer;
// Mốc (ms) lần gần nhất gọi loadUniverse — để chỉ làm mới khi đang xem tab Vũ trụ và đã tới hạn.
let lastUniverseLoadAt = 0;
const UNIVERSE_REFRESH_MS = 120000;
const UNIVERSE_REFRESH_CHECK_MS = 30000;

const selectedPrompt = computed(() => personal.value?.milestone_prompts?.[0] || null);
const activeUniverseProfile = computed(
  () => profiles.value.find((p) => p.id === activeProfileId.value) ?? null
);
const timeZoneOptions = computed(() => {
  if (typeof Intl.supportedValuesOf === "function") {
    return Intl.supportedValuesOf("timeZone");
  }
  return [
    "Asia/Ho_Chi_Minh",
    "Asia/Tokyo",
    "Asia/Shanghai",
    "Europe/London",
    "Europe/Paris",
    "America/New_York",
    "America/Los_Angeles",
    "Australia/Sydney",
    "UTC"
  ];
});

function formatClock(date, timeZone, withDate = false) {
  return new Intl.DateTimeFormat("vi-VN", {
    timeZone,
    weekday: withDate ? "short" : undefined,
    year: withDate ? "numeric" : undefined,
    month: withDate ? "2-digit" : undefined,
    day: withDate ? "2-digit" : undefined,
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false
  }).format(date);
}

const selectedClock = computed(() => formatClock(now.value, selectedTimeZone.value, true));
const hanoiClock = computed(() => formatClock(now.value, "Asia/Ho_Chi_Minh"));
const utcClock = computed(() => formatClock(now.value, "UTC"));

async function loadUniverse() {
  lastUniverseLoadAt = Date.now();
  loadingUniverse.value = true;
  loiVuTru.value = "";
  // Vị trí hành tinh có thể mất ~5 s (8 lượt gọi NASA) và chỉ tab Vũ trụ dùng → tải riêng,
  // không chặn pill phái ở header lẫn bootstrapPersonalProfile. UniverseCore tự dựng lại khi dữ liệu tới.
  getPlanetPositions()
    .then((planetsPayload) => {
      planetPositions.value = planetsPayload;
    })
    .catch(() => {});
  try {
    const [universePayload, rulesetPayload] = await Promise.all([
      getUniverseNow(),
      getActiveRuleset()
    ]);
    universe.value = universePayload;
    activeRuleset.value = rulesetPayload;
  } catch (err) {
    loiVuTru.value = "Chưa lấy được số liệu thiên văn. Trang tự thử lại sau ít phút.";
  } finally {
    loadingUniverse.value = false;
  }
}

// Chỉ mục Vũ trụ dùng dữ liệu này: mở mục ấy thì tải lượt đầu, đang xem thì hai phút làm mới một lần.
// Người mới vào trang đầu không phải chờ, cũng không thấy lỗi của thứ họ không xem.
function refreshUniverseIfNeeded() {
  const due = shouldRefreshUniverse({
    onUniverseTab: activeMainTab.value === "universe",
    pageHidden: document.hidden,
    msSinceLastLoad: Date.now() - lastUniverseLoadAt,
    refreshMs: UNIVERSE_REFRESH_MS,
  });
  if (due) loadUniverse();
}
watch(activeMainTab, refreshUniverseIfNeeded);

function persistProfiles() {
  persistProfilesState({
    profiles: profiles.value.map((p) => ({ ...p })),
    activeId: activeProfileId.value
  });
}

function onProfileSelect(id) {
  activeProfileId.value = id;
  persistProfiles();
}

function onProfileCreate() {
  const p = createEmptyProfile();
  profiles.value = [...profiles.value, p];
  activeProfileId.value = p.id;
  persistProfiles();
}

async function handleProfileSubmit(form) {
  error.value = "";
  feedbackStatus.value = "";
  try {
    const payload = toPersonalProfileApiPayload(form);
    // Guard: chưa có sinh thần (guest / chưa chọn hồ sơ) → đừng gọi (tránh 500)
    if (!payload || !(payload.birth_datetime_local || "").trim()) {
      personal.value = null;
      return;
    }
    personal.value = await submitPersonalProfile(payload);
    const ix = profiles.value.findIndex((p) => p.id === activeProfileId.value);
    if (ix >= 0) {
      const cur = profiles.value[ix];
      const label =
        typeof form.profile_label === "string" && form.profile_label.trim() !== ""
          ? form.profile_label.trim()
          : cur.label;
      const next = {
        ...cur,
        label,
        birth_datetime_local: payload.birth_datetime_local,
        timezone: payload.timezone,
        location_ref: form.location_ref || "",
        birth_precision: payload.birth_precision,
        gender_optional: payload.gender_optional
      };
      profiles.value.splice(ix, 1, next);
    }
    persistProfiles();
  } catch (_err) {
    error.value = "Không thể tính cộng hưởng cá nhân với dữ liệu hiện tại.";
  }
}

/** Lần đầu mở app: tính cộng hưởng với hồ sơ mặc định (Lại Minh Thắng) để test luồng. */
async function bootstrapPersonalProfile() {
  const p = profiles.value.find((x) => x.id === activeProfileId.value);
  if (!p) return;
  await handleProfileSubmit({ ...p, profile_label: p.label });
}

async function handleFeedbackSubmit(payload) {
  error.value = "";
  feedbackStatus.value = "";
  try {
    const result = await submitFeedback(payload);
    feedbackStatus.value = `Đã lưu phản hồi ${result.feedback_id.slice(0, 10)}`;
  } catch (err) {
    error.value = "Không thể lưu phản hồi. Vui lòng thử lại.";
  }
}

async function copyDiagnostics() {
  const diagnostics = {
    generated_at_utc: new Date().toISOString(),
    algorithm_version: activeRuleset.value?.algorithm_version || universe.value?.algorithm_version || "unknown",
    ziwei_school: activeRuleset.value?.ziwei_school || universe.value?.ziwei_school || "unknown",
    ziwei_ruleset_id: activeRuleset.value?.ziwei_ruleset_id || universe.value?.ziwei_ruleset_id || "unknown",
    ziwei_ruleset_label: activeRuleset.value?.ziwei_ruleset_label || universe.value?.ziwei_ruleset_label || "unknown",
    universe_timestamp_utc: universe.value?.timestamp_utc || null,
    planet_source: planetPositions.value?.source || null,
    planet_stale: planetPositions.value?.stale ?? null
  };
  try {
    await navigator.clipboard.writeText(JSON.stringify(diagnostics, null, 2));
    feedbackStatus.value = "Đã sao chép thông số chẩn đoán.";
  } catch (err) {
    error.value = "Không thể sao chép thông số chẩn đoán. Trình duyệt có thể đang chặn bộ nhớ tạm.";
  }
}

function handleLucHaoCastResult(payload) {
  latestLucHaoResult.value = payload.result;
  latestLucHaoMeta.value = payload.meta;
}

const { startReadingPrefs, theme: readingTheme, setTheme: setReadingTheme } = useReadingPrefs();
const TAM_CANH = [
  { id: "sepia", label: "Sơn mài", title: "Cảnh Sơn Mài Hắc Kim" },
  { id: "paper", label: "Giấy dó", title: "Cảnh Tống Bản Tuyên Chỉ (Giấy dó)" },
  { id: "dark", label: "Đài đêm", title: "Cảnh Đài Quan Tượng Đêm" },
];

// ActivePersonBar "Đổi người / Nhập ở tab Hồ sơ" → chuyển sang tab quản lý hồ sơ.
function onNavTab(e) {
  const tab = e?.detail;
  if (typeof tab === "string" && tab) activeMainTab.value = tab;
}

onMounted(() => {
  startReadingPrefs(); // apply saved reading theme + text scale to <html>
  window.addEventListener("yi-nav-tab", onNavTab);
  clockTimer = window.setInterval(() => {
    now.value = new Date();
  }, 1000);
  // Kiểm tra mỗi 30 s (hạn làm mới vẫn là 2 phút) để lệch nhịp timer không làm lỡ một lượt tới hạn.
  universeRefreshTimer = window.setInterval(refreshUniverseIfNeeded, UNIVERSE_REFRESH_CHECK_MS);
  document.addEventListener("visibilitychange", refreshUniverseIfNeeded);

  // ?birth=YYYY-MM-DD-HH-{nam|nu} — kabala-compatible URL share contract.
  // If URL has a valid birth slug and no active person is set, create an
  // ephemeral URL-driven person and activate it.
  const urlBirth = applyBirthFromUrlOnMount();
  if (urlBirth) {
    urlBirthBanner.value = urlBirth;
  }

  void bootstrapPersonalProfile();
  ghiBuoc("mo_trang");
});

onBeforeUnmount(() => {
  window.removeEventListener("yi-nav-tab", onNavTab);
  window.clearInterval(clockTimer);
  window.clearInterval(universeRefreshTimer);
  document.removeEventListener("visibilitychange", refreshUniverseIfNeeded);
});
</script>

<template>
  <main class="app-shell">
    <section class="workspace" :class="{ 'workspace-editorial': tabHien !== 'universe' }">
      <header class="topbar-v2">
        <div class="topbar-brand">
          <div class="brand-glyph" aria-hidden="true">
            <svg viewBox="0 0 36 36" width="28" height="28" fill="none">
              <rect x="2" y="2" width="32" height="32" rx="2" stroke="currentColor" stroke-width="1.2" opacity="0.55" />
              <text x="18" y="24.5" text-anchor="middle" font-family="'Noto Serif', Georgia, serif" font-size="20" font-weight="800" fill="currentColor">易</text>
            </svg>
          </div>
          <div class="topbar-brand-text">
            <h1>YI-CHRONOS</h1>
            <p>
              Điển tịch cổ học &amp; Lá số đối chiếu nguyên văn
              <span v-if="tabHien === 'universe' && rulesetPill" class="ruleset-pill">{{ rulesetPill }}</span>
            </p>
          </div>
        </div>

        <div v-if="tabHien === 'universe'" class="topbar-clocks" aria-label="Đồng hồ thời gian thực">
          <div class="clock-chip">
            <span>Khu vực</span>
            <select v-model="selectedTimeZone" class="clock-tz-select">
              <option v-for="zone in timeZoneOptions" :key="zone" :value="zone">{{ zone }}</option>
            </select>
            <strong>{{ selectedClock }}</strong>
          </div>
          <div class="clock-chip secondary">
            <span>Hà Nội</span>
            <strong>{{ hanoiClock }}</strong>
          </div>
          <div class="clock-chip secondary">
            <span>UTC</span>
            <strong>{{ utcClock }}</strong>
          </div>
        </div>

        <div class="topbar-actions">
          <div class="theme-seg" role="group" aria-label="Chọn cảnh đọc">
            <button
              v-for="c in TAM_CANH"
              :key="c.id"
              type="button"
              class="theme-seg-btn"
              :class="{ active: readingTheme === c.id }"
              :title="c.title"
              :aria-pressed="readingTheme === c.id"
              @click="setReadingTheme(c.id)"
            >
              <span class="theme-seg-dot" :class="`theme-seg-dot--${c.id}`" aria-hidden="true"></span>
              <span class="theme-seg-lbl">{{ c.label }}</span>
            </button>
          </div>
          <UserBadge />
          <button v-if="tabHien === 'universe'" class="refresh-button" type="button" @click="loadUniverse" :title="loadingUniverse ? 'Đang tải dữ liệu vũ trụ' : 'Tải lại dữ liệu vũ trụ'">
            <RotateCcw :size="16" :class="{ spinning: loadingUniverse }" />
            <span>{{ loadingUniverse ? "Đang tải" : "Làm mới" }}</span>
          </button>
          <button v-if="isOwner" class="diag-button" type="button" @click="copyDiagnostics" title="Sao chép thông số chẩn đoán" aria-label="Sao chép thông số chẩn đoán">
            <SlidersHorizontal :size="15" />
          </button>
        </div>
      </header>

      <!-- ?birth= URL banner -->
      <div
        v-if="urlBirthBanner && !urlBirthBannerDismissed"
        class="url-birth-banner"
        role="status"
        aria-live="polite"
      >
        <span class="url-birth-icon" aria-hidden="true"><Link2 :size="16" /></span>
        <p>
          Đã nhận ngày sinh từ đường dẫn chia sẻ:
          <b>{{ urlBirthBanner.birthDatetimeLocal.slice(0, 10) }}</b>
          lúc <b>{{ urlBirthBanner.birthDatetimeLocal.slice(11, 16) }}</b>
          <span v-if="urlBirthBanner.gender">· {{ urlBirthBanner.gender }}</span>.
          Các mục đang xem theo ngày sinh này. Muốn giữ thì đặt tên ở mục <em>Hồ sơ</em>.
        </p>
        <button class="url-birth-dismiss" type="button" @click="urlBirthBannerDismissed = true" aria-label="Đóng">×</button>
      </div>

      <section class="main-tabs" aria-label="Điều hướng chính">
        <button type="button" class="tab-dau" :class="{ active: activeMainTab === 'trang-chu' }" @click="veTrangDau">
          <House :size="15" /> Trang đầu
        </button>
        <template v-if="!isAuthenticated">
          <button type="button" class="tab-phu" :class="{ active: activeMainTab === 'hoi-hermes' }" @click="activeMainTab = 'hoi-hermes'">
            <MessageCircle :size="15" /> Hỏi chuyên gia
          </button>
          <button type="button" class="tab-phu" :class="{ active: activeMainTab === 'deep-reading' }" @click="activeMainTab = 'deep-reading'">
            <BookOpen :size="15" /> Sổ tay chuyên sâu
          </button>
          <NavDropdown
            :group="NAV_KHACH_THEM"
            :active="activeMainTab"
            @select="activeMainTab = $event"
          />
        </template>
        <template v-else-if="!isOwner">
          <NavDropdown
            v-for="g in NAV_USER_GROUPS"
            :key="g.label"
            :group="g"
            :active="activeMainTab"
            @select="activeMainTab = $event"
          />
        </template>
        <template v-else>
          <NavDropdown
            v-for="g in NAV_GROUPS"
            :key="g.label"
            :group="g"
            :active="activeMainTab"
            @select="activeMainTab = $event"
          />
          <NavDropdown
            :group="NAV_DEV"
            :active="activeMainTab"
            @select="activeMainTab = $event"
          />
        </template>
      </section>

      <p v-if="error" class="status-message error">{{ error }}</p>
      <p v-if="feedbackStatus" class="status-message success">{{ feedbackStatus }}</p>

      <template v-if="tabHien === 'trang-chu'">
        <div class="hoi-tu-entry-strip">
          <span class="hoi-tu-entry-copy">
            Mới: <strong>Trang Hội Tụ 12 Môn</strong> — gom bản mệnh, câu hỏi quyết định và lịch pháp trên 1 trang.
          </span>
          <button type="button" class="hoi-tu-entry-btn" @click="onOpenPage('hoi-tu')">
            <SchoolIcon name="hoi-tu" :size="15" />
            <span>Mở Trang Hội Tụ →</span>
          </button>
        </div>
        <TrangChu />
      </template>
      <MoiDangKy v-else-if="tabHien === 'moi-dang-ky'" :key="activeMainTab" :ten="CAN_TAI_KHOAN[activeMainTab][0]" :gi="CAN_TAI_KHOAN[activeMainTab][1]" />
      <p v-else-if="tabHien === 'cho-dang-nhap'" class="status-message" role="status">Đang mở…</p>

      <!-- Tab 1: Hồ sơ — unified entity management (Persons/Families/Orgs/Events) -->
      <section v-else-if="tabHien === 'my-publications'" class="single-column" aria-label="Hồ sơ kết quả">
        <MyPublicationsPanel />
      </section>

      <section v-else-if="tabHien === 'profiles'" class="single-column" aria-label="Hồ sơ thực thể">
        <TabIntro
          icon="profiles"
          title="Hồ sơ"
          purpose="Thêm mình và người thân một lần ở đây, các mục khác đều dùng chung. Có thể ghép thành gia đình, tổ chức, và ghi lại những việc đã xảy ra để đối chiếu."
          :steps="[
            'Thêm chính mình trước, chọn vai trò Bản thân.',
            'Thêm vợ chồng, con, bạn bè nếu muốn xem cho họ.',
            'Chọn người đang xem ở ô phía dưới. Các mục khác sẽ đổi theo người ấy.'
          ]"
        />
        <ProfilesPanel />
      </section>

      <!-- Tab 2: Vũ trụ hiện tại — physics + cosmic real-time, no school overlay -->
      <div v-else-if="tabHien === 'universe'">
        <p v-if="loiVuTru" class="status-message error">{{ loiVuTru }}</p>
        <TabIntro
          icon="universe"
          title="Vũ trụ hiện tại"
          purpose="Trên trời đang có gì, và điều đó liên quan thế nào tới âm lịch, bốn trụ và lá số của bạn. Mọi con số ở đây là số đo thiên văn thật."
          :steps="[
            'Xem ba vòng quay: Mặt trời, Mặt trăng và Trái đất đang ở đâu.',
            'Xem lịch ghi ba vòng ấy thành bốn trụ ra sao, và mỗi môn dùng phần nào.',
            'Đặt lúc bạn sinh bên cạnh lúc này để thấy chỗ giống và khác.',
            'Cuối trang có bốn điều để chiêm nghiệm khi tám môn nằm chung một vòng trời.'
          ]"
        />
        <VuTruLucNay :universe="universe" :loading="loadingUniverse" :now="now" @mo-tab="(ten) => (activeMainTab = ten)" @xem-vanh="(ids) => (vanhMuonXem = { ids })">
          <template #khong-gian>
            <section class="core-stage universe-stage" aria-label="Hệ Mặt trời lúc này">
              <UniverseCore
                :universe="universe"
                :planet-positions="planetPositions"
                :selected-time-zone="selectedTimeZone"
                :now="now"
                :natal-data="natalData"
                :vanh-muon-xem="vanhMuonXem"
              />
            </section>
            <div class="universe-natal-row">
              <button type="button" class="universe-natal-btn" :disabled="natalLoading" @click="natalData ? clearNatal() : loadNatal()">
                {{ natalLoading ? "Đang dựng lá số…" : natalData ? "Tắt lá số" : "Đặt lá số của bạn lên nền trời này" }}
              </button>
              <span v-if="natalError" class="universe-natal-error">{{ natalError }}</span>
            </div>
          </template>
          <template #ban-do-sao>
            <SkyChartPanel class="universe-sky" />
          </template>
        </VuTruLucNay>
      </div>

      <!-- Tab 3: Chiêm tinh phương Tây — Western school only -->
      <section v-else-if="tabHien === 'western'" class="single-column" aria-label="Chiêm tinh phương Tây">
        <TabIntro
          icon="western"
          title="Chiêm tinh phương Tây"
          purpose="Bảy cách xem thời gian đời mình theo chiêm tinh phương Tây, tính từ ngày giờ và nơi sinh."
          :steps="[
            'Các mốc lớn của đời người, như lúc Sao Thổ trở về chỗ cũ quanh tuổi 29 và 59.',
            'Ngày hành tinh đi qua các điểm trong lá số của bạn.',
            'Lá số sinh nhật từng năm: năm nay xoay quanh chuyện gì.',
            'Bốn cách xem cổ điển khác nằm phía dưới.'
          ]"
          warning="Đây là cách soi lại mình, không phải lời đoán trước."
        />
        <LifeTimelinePanel />
        <TransitTimelinePanel />
        <SolarReturnsPanel />
        <ProgressionsPanel />
        <LunarReturnsPanel />
        <SolarArcPanel />
        <EclipsesPanel />
      </section>

      <!-- Tab 4: Mai Hoa Dịch Số — Eastern Yi school (NNTT + narrative + diep + natal quẻ) -->
      <section v-else-if="tabHien === 'maihoa'" class="single-column" aria-label="Mai Hoa Dịch Số">
        <TabIntro
          icon="maihoa"
          title="Mai Hoa Dịch Số"
          purpose="Phép xem quẻ của Thiệu Khang Tiết, đời Tống: lấy năm, tháng, ngày, giờ lúc bạn hỏi mà lập quẻ, rồi đọc quẻ để soi lại việc đang nghĩ."
          :steps="[
            'Nghĩ rõ một việc đang thật sự bận lòng. Mỗi việc chỉ hỏi một lần.',
            'Chọn thời điểm, hoặc để nguyên giờ hiện tại, rồi bấm gieo.',
            'Đọc lời quẻ trước, rồi mới tới bên bạn, bên việc và điều nghe thấy lúc hỏi.',
            'Ghi lại vài dòng để tuần sau mở ra đối chiếu.'
          ]"
        />
        <MaiHoaCastPanel />
        <LuuVanDashboard />

        <details>
          <summary style="cursor: pointer; color: var(--read-heading); padding: 0.4rem 0; font-size: 0.9rem; border-top: 1px solid var(--read-border); margin-top: 1rem;">
            Mười hai tháng của ba năm, đặt cạnh nhau
          </summary>
          <LuuNguyetTimeline />
        </details>

        <details>
          <summary style="cursor: pointer; color: var(--read-note-accent); padding: 0.4rem 0; font-size: 0.9rem; border-top: 1px solid var(--read-border); margin-top: 1rem;">
            Nhật ký: ghi việc đã xảy ra bên cạnh quẻ của ngày ấy
          </summary>
          <NhatKyVanPanel />
        </details>

        <h3 style="color: var(--read-han); font-size: 0.95rem; margin-top: 1.5rem; border-top: 1px solid var(--read-border); padding-top: 0.75rem;">
          Tra 64 quẻ Kinh Dịch, có lời Trình Di và Chu Hy
        </h3>
        <details>
          <summary style="cursor: pointer; color: var(--read-han); padding: 0.4rem 0; font-size: 0.85rem;">
            Bấm để mở bảng 64 quẻ, đọc thẳng một quẻ mà không cần gieo
          </summary>
          <KinhDichBrowser />
        </details>

        <details>
          <summary style="cursor: pointer; color: var(--read-text-soft); padding: 0.4rem 0; font-size: 0.85rem;">
            Các quẻ liên quan với nhau thế nào
          </summary>
          <KinhDichGraph />
        </details>

        <details>
          <summary style="cursor: pointer; color: var(--read-note-accent); padding: 0.4rem 0; font-size: 0.85rem;">
            Học thuộc lời các hào bằng thẻ ghi nhớ
          </summary>
          <HaoSpacedRepetition />
        </details>

        <h3 style="color: var(--read-heading); font-size: 0.9rem; margin-top: 1.5rem; border-top: 1px solid var(--read-border); padding-top: 0.75rem;">
          So các quẻ đã gieo với nhau
        </h3>
        <CrossCastPanel />

        <h3 style="color: var(--read-text-dim); font-size: 0.85rem; margin-top: 1.5rem; border-top: 1px solid var(--read-border); padding-top: 0.75rem;">
          Xem thêm: chuỗi quẻ theo thời gian và quẻ của ngày sinh
        </h3>
        <YiTimelineNarrativePanel :now="now" :selected-time-zone="selectedTimeZone" />
        <YiDiepPanel :now="now" :selected-time-zone="selectedTimeZone" />
        <PersonalQuaiPanel />
      </section>

      <!-- Tab 5: Lục Hào — coin-cast school (3D pad + result) -->
      <section v-else-if="tabHien === 'luc-hao'" class="maihoa-page" aria-label="Lục Hào">
        <TabIntro
          icon="luc-hao"
          title="Lục Hào"
          purpose="Gieo một quẻ cho một câu hỏi cụ thể. Quẻ lập từ thời điểm bạn gieo và cách bạn giữ, rê tay trên ô gieo."
          :steps="[
            'Chọn chủ đề, rồi viết câu hỏi nếu muốn.',
            'Nghĩ về câu hỏi, giữ tay hoặc chuột trong ô gieo và rê tự nhiên chừng ba đến mười giây.',
            'Thả tay. Trang kết quả tự mở.'
          ]"
        />
        <MaiHoaClock3D
          :now="now"
          :selected-time-zone="selectedTimeZone"
          @cast-result="handleLucHaoCastResult"
          @open-result-page="activeMainTab = 'luc-hao-result'"
        />
      </section>

      <!-- Tab Liên Hoa — Liên Hoa Độn Pháp (separate school) -->
      <section v-else-if="tabHien === 'lien-hoa'" class="single-column" aria-label="Liên Hoa Độn Pháp">
        <TabIntro
          icon="lien-hoa"
          title="Liên Hoa Độn Pháp"
          purpose="Một phép xem quẻ riêng, khác Mai Hoa. Bạn tự chọn hai con số, máy dựng ra một chuỗi quẻ nối nhau."
          :steps="[
            'Chọn nam hay nữ, vì cách đọc có khác.',
            'Nhập hai số bất chợt: rút thăm, đếm lá, bốc số đều được.',
            'Viết điều muốn hỏi nếu có, rồi bấm Gieo quẻ.',
            'Đọc quẻ của mình trước, rồi mới xem các quẻ xung quanh.'
          ]"
        />
        <LienHoaPanel />
      </section>

      <!-- Tab: Bát Tự + Hà Lạc — Four Pillars + 2-hexagram personal fate -->
      <section v-else-if="tabHien === 'bat-tu'" class="single-column" aria-label="Bát Tự và Hà Lạc Lý Số">
        <TabIntro
          icon="bat-tu"
          title="Bát Tự và Hà Lạc"
          purpose="Bát Tự đọc bốn cặp chữ của năm, tháng, ngày, giờ sinh để thấy con người mình thiên về hành nào. Hà Lạc đi tiếp: từ bốn cặp chữ ấy ra hai quẻ Kinh Dịch và các chặng của đời."
          :steps="[
            'Ngày sinh lấy từ hồ sơ đang chọn. Muốn xem người khác thì đổi ở thanh Đang xem.',
            'Bấm Luận.',
            'Xem ngày sinh thuộc hành nào, hành nào nhiều, hành nào ít.',
            'Xem hai quẻ của mình và chặng đời đang đi qua.'
          ]"
        />
        <BatTuPanel />
      </section>

      <!-- Tab: Tử Vi — Lá số đầy đủ + 14 chính tinh schema -->
      <section v-else-if="tabHien === 'tu-vi'" class="single-column" aria-label="Tử Vi lá số">
        <nav class="tuvi-school-tabs" aria-label="Ba trường phái Tử Vi">
          <button
            type="button"
            :class="{ active: activeTuViSchool === 'bac-phai' }"
            @click="activeTuViSchool = 'bac-phai'"
          >
            <span class="school-mark" aria-hidden="true">北</span>
            <span>
              <b>Lá số Tử Vi</b>
              <small>Lá số thường gặp nhất, đọc theo mười hai cung</small>
            </span>
          </button>
          <button
            type="button"
            :class="{ active: activeTuViSchool === 'chieu-dom' }"
            @click="activeTuViSchool = 'chieu-dom'"
          >
            <span class="school-mark" aria-hidden="true">膽</span>
            <span>
              <b>Chiếu Đởm Kinh</b>
              <small>Mười tám sao riêng, soi nội tâm</small>
            </span>
          </button>
          <button
            type="button"
            :class="{ active: activeTuViSchool === 'dang-son' }"
            @click="activeTuViSchool = 'dang-son'"
          >
            <span class="school-mark" aria-hidden="true">藤</span>
            <span>
              <b>Đằng Sơn — Khoa Học</b>
              <small>Lá số như một phép tính, có hình bầu trời</small>
            </span>
          </button>
        </nav>

        <template v-if="activeTuViSchool === 'bac-phai'">
          <TabIntro
            icon="tu-vi"
            title="Lá số Tử Vi"
            purpose="Hơn một trăm sao xếp vào mười hai cung, mỗi cung nói về một mặt của đời sống. Lá số tự lập từ ngày giờ sinh trong hồ sơ."
            :steps="[
              'Lá số hiện ngay phía dưới. Bấm một ô để đọc riêng cung ấy.',
              'Chế độ Cơ bản chỉ có các sao chính, dễ nhìn. Chọn Nâng cao để thấy đủ sao.',
              'Các chặng mười năm và từng năm nằm ở các nút phía trên lá số.'
            ]"
          />
          <TuViLaSoPanel @open-library-star="openLibraryStar" />

          <!-- Feature flagship cho bạn trẻ: Cung Phu Thê Bắc phái Trung Châu -->
          <h3 class="schema-divider">Luận Cung Phu Thê — Bắc Phái Trung Châu</h3>
          <CungPhuTheBacPhaiPanel
            :birth-datetime-local="activeBirthDatetime"
            :gender="activePerson?.gender || 'nam'"
            :name="activePerson ? personLabel(activePerson) : ''"
            :person-key="activePerson?.person_key || ''"
          />

          <!-- Thư viện 14 chính tinh DỜI sang tab Thư viện -->
          <button
            type="button"
            class="primary-button"
            style="width:100%;margin-top:14px;padding:12px;"
            @click="activeMainTab = 'library'"
          >
            Đọc về từng sao chính trong Thư viện
          </button>
        </template>

        <template v-else-if="activeTuViSchool === 'chieu-dom'">
          <TabIntro
            icon="tu-vi"
            title="Chiếu Đởm Kinh"
            purpose="Một cuốn sách cổ có cách xem riêng, dùng mười tám sao khác với mười bốn sao chính của lá số Tử Vi thường gặp. Hợp để soi nội tâm."
            :steps="[
              'Đọc trước dòng lưu ý về quy ước âm dương của sách này.',
              'Xem chín sao dương và chín sao âm. Bấm ảnh để xem lớn.',
              'Cuối trang là sáu thế sao riêng của sách và câu bốn chữ cho từng sao.'
            ]"
          />
          <ChieuDomKinhPanel />
        </template>

        <template v-else-if="activeTuViSchool === 'dang-son'">
          <TabIntro
            icon="tu-vi"
            title="Tử Vi theo Đằng Sơn"
            purpose="Đằng Sơn là nhà nghiên cứu đời nay, coi lá số là phép tính: biết giờ sinh thì tính ra được hết. Cái tính ra được là tính nết trời cho, còn dùng nó thế nào là việc của mình."
            :steps="[
              'Chọn người có ngày giờ sinh ở mục Hồ sơ.',
              'Bấm Lập hồ sơ tính được.',
              'Xem lá số đặt trên bầu trời thật lúc sinh, và đoạn phim các chặng mười năm.'
            ]"
          />
          <DangSonPanel @go-universe="activeMainTab = 'universe'" />
        </template>
      </section>

      <!-- Tab Kỳ Môn Độn Giáp — trường phái thứ 6 -->
      <section v-else-if="tabHien === 'ky-mon'" class="single-column" aria-label="Kỳ Môn Độn Giáp">
        <TabIntro
          icon="ky-mon"
          title="Kỳ Môn Độn Giáp"
          purpose="Lập một bàn chín ô cho một thời điểm, mỗi ô có cửa, sao và thần riêng, để nhìn lại hoàn cảnh lúc đó."
          :steps="[
            'Chọn thời điểm muốn xem, mặc định là bây giờ.',
            'Để nguyên cách lập bàn theo giờ, đây là cách thông dụng nhất.',
            'Bấm An cục rồi đọc từng ô.'
          ]"
          warning="Bàn này để soi lại hoàn cảnh, không phải lời đoán trước."
        />
        <KyMonPanel />
      </section>

      <!-- Tab Hoàng Cực Kinh Thế — tầng thời cuộc + tra Thiết Bản (Thiệu Khang Tiết) -->
      <section v-else-if="tabHien === 'hoang-cuc'" class="single-column" aria-label="Hoàng Cực Kinh Thế">
        <TabIntro
          icon="hoang-cuc"
          title="Hoàng Cực Kinh Thế"
          purpose="Thiệu Khang Tiết chia thời gian thành những vòng lớn dài 129.600 năm. Mục này đặt một năm, hay cả đời bạn, vào các vòng ấy, và cho tra 11.238 điều văn Thiết Bản Thần Số đã có bản dịch tiếng Việt."
          :steps="[
            'Nhập năm muốn xem rồi bấm Định vị.',
            'Nhập năm sinh nếu muốn thấy đời mình nằm ở những chặng nào.',
            'Đọc các đoạn trích từ sách, có số trang.',
            'Tra điều văn theo số hoặc theo chữ.'
          ]"
        />
        <HoangCucPanel />
      </section>

      <!-- Tab Phong Thủy Dương Trạch & Trạch Nhật -->
      <section v-else-if="tabHien === 'phong-thuy'" class="single-column" aria-label="Phong Thủy & Trạch Nhật">
        <TabIntro
          icon="phong-thuy"
          title="Phong Thủy Dương Trạch & Trạch Nhật"
          purpose="Kết hợp vật lý kiến trúc (nắng, gió, độ thông thoáng), la bàn 24 sơn, Lạc Thư Phi Tinh, Bát Trạch và đối chiếu Trạch Nhật từ lịch thiên văn."
          :steps="[
            'Nhập hướng cửa, tọa độ và ngày muốn xem.',
            'So sánh tiêu chí vật lý khí hậu trước khi xét quy ước phương vị truyền thống.',
            'Đọc chú thích nguồn gốc cho từng chỉ số.'
          ]"
          warning="Cung cấp góc nhìn tham khảo không gian sống và nhịp lịch pháp, không khẳng định tốt xấu tuyệt đối."
        />
        <PhongThuyPanel />
      </section>

      <!-- Tab Nhân Tướng Học Thực Chứng (Zero-Storage — không lưu ảnh) -->
      <section v-else-if="tabHien === 'nhan-tuong'" class="single-column" aria-label="Nhân Tướng Học">
        <TabIntro
          icon="nhan-tuong"
          title="Nhân Tướng Học Thực Chứng"
          purpose="Phân tích hình thái tham khảo theo cổ tịch (Băng Giám, Tâm Tướng, Cheiro 1897, Galton 1892). Ảnh chỉ xử lý tạm trong bộ nhớ và xóa sạch ngay sau khi trả kết quả."
          :steps="[
            'Chọn kênh phân tích (khuôn mặt, lòng bàn tay, vân tay hoặc sách 12 tầng).',
            'Không lưu ảnh, không lưu đặc trưng sinh trắc học xuống máy chủ.',
            'Đọc đối chiếu cổ văn và nhãn độ tin cậy khoa học.'
          ]"
          warning="Không dùng làm kết luận y khoa, tuyển dụng hay phán đoán số phận."
        />
        <NhanTuongPanel />
      </section>

      <!-- Tab Thiết Bản Thần Số độc lập -->
      <section v-else-if="tabHien === 'thiet-ban'" class="single-column" aria-label="Thiết Bản Thần Số">
        <TabIntro
          icon="thiet-ban"
          title="Thiết Bản Thần Số"
          purpose="Tra cứu và lập số Thiết Bản độc lập theo 12.009 điều văn bản chính (đủ 11.238 câu đã dịch tiếng Việt) cùng 6.758 dòng đồ giải, khảo khắc lục thân và Bát Quái gia tắc."
          :steps="[
            'Nhập giờ sinh (kèm nơi sinh để hiệu chỉnh đồng hồ lịch sử nếu cần).',
            'Đối chiếu Khảo Khắc (48 hào hiện + 12 Phục Thần phủ 60/60 trụ năm).',
            'Tra cứu điều văn kèm nguyên văn Hán cổ để tự đối chứng.'
          ]"
          warning="Đọc cấu trúc cổ thư để tham khảo, không phán định định mệnh."
        />
        <ThietBanPanel />
      </section>

      <!-- Tab Tam Thức: Đại Lục Nhâm & Thái Ất Niên Gia -->
      <section v-else-if="tabHien === 'tam-thuc'" class="single-column" aria-label="Tam Thức">
        <TabIntro
          icon="tam-thuc"
          title="Tam Thức — Đại Lục Nhâm & Thái Ất"
          purpose="Dựng quẻ Đại Lục Nhâm theo 9 Tông Môn và định vị chu kỳ Thái Ất Niên Gia (360 năm / 72 cục, loại Trung Cung 5)."
          :steps="[
            'Chọn thời điểm lập bàn Đại Lục Nhâm hoặc năm xem Thái Ất.',
            'Xem rõ phương pháp và nhãn chỉ số đại số rút gọn đối với Chủ/Khách Toán.',
            'Kết hợp đối chiếu cùng Kỳ Môn Độn Giáp để đủ bộ Tam Thức.'
          ]"
          warning="Giữ rõ nhãn nguồn cổ tịch và phương pháp tính, không thay thế quyết định thực tế."
        />
        <TamThucPanel />
      </section>

      <!-- Tab 6: Gia đạo — multi-actor household system -->
      <section v-else-if="tabHien === 'gieo-duyen'" class="single-column" aria-label="Gieo Duyên — đạo phu thê">
        <GieoDuyenPanel />
      </section>

      <section v-else-if="tabHien === 'family'" class="single-column" aria-label="Hệ thống gia đạo">
        <GiaDaoPanel />
        <TabIntro
          icon="family"
          title="Gia đạo"
          purpose="Xem cả nhà cùng lúc: quẻ của ngày cưới, tuổi các thành viên đi với nhau ra sao, và ai hay là người nối mọi người lại."
          :steps="[
            'Vào mục Hồ sơ thêm các thành viên, rồi tạo một gia đình.',
            'Quay lại đây, trang tự đọc gia đình ấy.'
          ]"
        />
        <FamilySystemPanel />
        <PersonalResonance
          :personal="personal"
          :profiles="profiles"
          :active-profile-id="activeProfileId"
          @submit-profile="handleProfileSubmit"
          @profile-select="onProfileSelect"
          @profile-create="onProfileCreate"
        />
        <FeedbackPanel
          :prompt="selectedPrompt"
          :disabled="!selectedPrompt"
          @submit-feedback="handleFeedbackSubmit"
        />
      </section>

      <!-- Tab 7: Nhịp giờ trong ngày — thử nghiệm -->
      <section v-else-if="tabHien === 'gps'" class="single-column" aria-label="Nhịp giờ trong ngày">
        <TabIntro
          icon="gps"
          title="Nhịp giờ trong ngày"
          purpose="Gợi ý việc nên làm theo từng khung giờ của một ngày sắp tới. Gợi ý được khóa lại trước, qua ngày bạn chấm đúng hay sai, nên biết được cách xem này có đáng tin không."
          :steps="[
            'Nhập ngày giờ sinh và chọn một ngày sắp tới.',
            'Bấm Xem gợi ý để đọc nhịp từng khung giờ.',
            'Muốn kiểm chứng thì bấm Khóa dự đoán trước giờ. Gợi ý sẽ bị khóa, sau không sửa được.',
            'Qua ngày ấy, mở lại và chấm đúng, sai, hay một phần.'
          ]"
          warning="Mục này đang thử nghiệm. Chừng ba mươi lượt chấm trở lên thì tỉ lệ đúng mới có ý nghĩa."
        />
        <GPSPanel />
      </section>

      <!-- Tab Sức Khỏe — Bát Tự × Đông y (2026-06-02) -->
      <section v-else-if="tabHien === 'health'" class="single-column" aria-label="Sức khỏe — Bát Tự × Đông y">
        <HealthPanel />
      </section>

      <section v-else-if="tabHien === 'lexicon'" class="single-column" aria-label="Lexicon — Dịch tự điển">
        <TabIntro
          icon="lexicon"
          title="YI-Lexicon — Dịch tự điển đa trường phái"
          purpose="Thư viện ánh xạ symbol → cosmology (Bát Quái, Ngũ Hành, Can-Chi…) trích xuất từ kho sách cổ. Tuyên ngôn: nghiên cứu đa trường phái độc lập, có đối chiếu chéo + tranh luận, khai mở dần điểm chung/riêng."
          :steps="[
            'Browse: tìm 1 concept (vd: lá, Càn, số 5) → xem mappings + source citation + page traceback.',
            'Duyệt mâu thuẫn: anh là arbiter — chọn primary, kept_all (đa phái valid), hoặc dismiss.',
            'Distill queue: LLM auto-extract đã merge YOLO → anh duyệt approve/reject để dạy lại lexicon.',
            'Reading plan: 6 tuần đọc tuần tự theo trường phái (Tier S+A → Bát Tự → Lục Hào → Mai/Liên Hoa → Tử Vi → Trạch nhật).'
          ]"
        />
        <LexiconPanel />
      </section>

      <section v-else-if="tabHien === 'research'" class="single-column" aria-label="AI Research Agent">
        <ResearchPanel />
      </section>

      <!-- Tab Thư viện: 3 mảng SONG SONG -->
      <section v-else-if="tabHien === 'library'" class="single-column" aria-label="Thư viện">
        <nav class="tuvi-school-tabs" aria-label="Thư viện: 3 mảng">
          <button type="button" :class="{ active: libSubTab === 'tu-vi' }" @click="libSubTab = 'tu-vi'">
            <span class="school-mark" aria-hidden="true">星</span>
            <span><b>Tử Vi</b><small>sao · cung · cục · Thân-Mệnh · vòng sao</small></span>
          </button>
          <button type="button" :class="{ active: libSubTab === 'sach' }" @click="libSubTab = 'sach'">
            <span class="school-mark" aria-hidden="true">典</span>
            <span><b>Sách cổ số hóa</b><small>đọc nguyên cuốn · tìm chữ trong toàn bộ kho sách</small></span>
          </button>
          <button type="button" :class="{ active: libSubTab === 'chuyen-khao' }" @click="libSubTab = 'chuyen-khao'">
            <span class="school-mark" aria-hidden="true">考</span>
            <span><b>Chuyên khảo 12 phái</b><small>gốc đồng nguyên · giải nén chữ cổ · sơ đồ lực · thử đảo chiều</small></span>
          </button>
        </nav>

        <div v-show="libSubTab === 'tu-vi'">
          <h3 class="schema-divider">Thư viện Tử Vi (Bắc Phái) — 14 chính tinh · phụ tinh · Cục · Thân-Mệnh · vòng sao</h3>
          <ChinhTinhLibraryPanel ref="tuviLibRef" />
          <NguCucLibraryPanel />
          <ThanMenhLibraryPanel />
          <VongSaoLibraryPanel />
        </div>

        <div v-show="libSubTab === 'sach'">
          <TabIntro
            icon="lexicon"
            title="Thư viện sách"
            purpose="Sách Tử Vi, Bát Tự, Kinh Dịch và bói Dịch đã số hoá, đọc ngay trên trang."
            :steps="[
              'Chọn sách ở danh sách bên trái.',
              'Tìm một chữ trong mọi cuốn, ví dụ Thiên Can hay Tả Phụ, bấm kết quả để mở đúng cuốn.'
            ]"
          />
          <SachDungToiDau v-if="isOwner && libSubTab === 'sach'" />
          <RestoredLibrary @open-chuyen-khao="libSubTab = 'chuyen-khao'" />
        </div>

        <div v-if="libSubTab === 'chuyen-khao'">
          <WikiChuyenKhao12Phai :show-work-packages="isOwner" />
        </div>
      </section>

      <section v-else-if="tabHien === 'wiki'" class="single-column" aria-label="Wiki Tổ sư - Đệ tử">
        <MasterView />
      </section>

      <section v-else-if="tabHien === 'publishing'" class="single-column" aria-label="Workspace dịch sách">
        <LibraryView
          v-if="!publishingSelectedBook"
          @open-book="openBookInWorkspace"
        />
        <PublishingWorkspace
          v-else
          :book-id="publishingSelectedBook"
          @back="backToLibrary"
        />
      </section>

      <section v-else-if="tabHien === 'settings'" class="single-column" aria-label="Cài đặt hệ thống">
        <SettingsPanel />
      </section>

      <section v-else-if="tabHien === 'admin'" class="single-column" aria-label="Admin dashboard">
        <AdminPanel />
      </section>

      <section v-else-if="tabHien === 'hoi-tu'" class="single-column" aria-label="Trang Hội Tụ 12 môn">
        <TrangHoiTuPanel @open-page="onOpenPage" />
      </section>

      <section v-else-if="tabHien === 'chan-dung'" class="single-column" aria-label="Chân Dung khách hàng">
        <ChanDungPanel @open-product="onOpenProduct" @open-page="onOpenPage" />
      </section>

      <section v-else-if="tabHien === 'hoi-hermes'" class="single-column" aria-label="Hỏi chuyên gia — đối chiếu nhiều môn">
        <HoiHermesPanel />
      </section>

      <section v-else-if="tabHien === 'deep-reading'" class="single-column" aria-label="Luận Sâu Trọn Đời">
        <DeepReadingPanel />
      </section>

      <section v-else-if="tabHien === 'admin-hermes'" class="single-column" aria-label="Phòng Quản Trị Hermes">
        <HermesAdminPanel />
      </section>

      <section v-else-if="tabHien === 'atom-verify'" class="single-column" aria-label="Bàn duyệt Atoms">
        <AtomVerifyPanel />
      </section>

      <section v-else-if="tabHien === 'pytago'" class="maihoa-page" aria-label="Trang trường phái Pytago">
        <ThanSoPanel />
      </section>

      <section v-else class="maihoa-page" aria-label="Trang kết quả Lục Hào">
        <LucHaoResultPage :result="latestLucHaoResult" :meta="latestLucHaoMeta" />
      </section>
    </section>

    <!-- Floating Hermes chat — luôn hiện ở góc dưới phải mọi tab -->
    <YiHermesChat v-if="isAuthenticated" :active-tab="activeMainTab" @navigate="(tab) => (activeMainTab = tab)" />

    <!-- Global wiki popup — hiển thị khi click 1 thuật ngữ Tử Vi trong panel -->
    <WikiPopup />

    <!-- First-time profile setup — bắt user mới đăng ký nhập birth_datetime 1 lần -->
    <OnboardingModal />

    <!-- Reading comfort: global text-size + reading-theme control (floating) -->
    <ReadingControls />
  </main>
</template>

<style scoped>
.hoi-tu-entry-strip {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 14px;
  max-width: 980px;
  margin: 0 auto 12px;
  padding: 9px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: 0.875rem;
}
.hoi-tu-entry-copy strong { color: var(--read-heading); }
.hoi-tu-entry-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-size: 0.84rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.hoi-tu-entry-btn:hover { filter: brightness(1.05); }
.hoi-tu-entry-btn:focus-visible { outline: 2px solid var(--read-han); outline-offset: 2px; }
</style>

<style>
@media print {
  body:has(.ht-shell),
  .app-shell:has(.ht-shell),
  .app-shell:has(.ht-shell) .workspace,
  .app-shell:has(.ht-shell) .workspace-editorial {
    background: #ffffff !important;
    background-image: none !important;
    color: #1c1611 !important;
    padding: 0 !important;
    margin: 0 !important;
    box-shadow: none !important;
  }
  .app-shell:has(.ht-shell) .topbar-v2,
  .app-shell:has(.ht-shell) .main-tabs,
  .app-shell:has(.ht-shell) .url-birth-banner,
  .app-shell:has(.ht-shell) .hoi-tu-entry-strip,
  .app-shell:has(.ht-shell) .rc-root,
  .app-shell:has(.ht-shell) .hermes-fab,
  .app-shell:has(.ht-shell) .hermes-overlay {
    display: none !important;
  }
}
</style>
