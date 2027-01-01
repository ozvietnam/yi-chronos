/** Bộ ảnh sao trên lá số: tên sao (và vòng sao) → thẻ ảnh trong /oracle-cards/tu-vi/cards.json. */
import { computed, onMounted, ref } from "vue";

const ORACLE_TITLE_BY_STAR = {
  "Tử Vi": "TỬ VI",
  "Thiên Cơ": "THIÊN CƠ",
  "Thái Dương": "THÁI DƯƠNG",
  "Vũ Khúc": "VŨ KHÚC",
  "Thiên Đồng": "THIÊN ĐỒNG",
  "Liêm Trinh": "LIÊM TRINH",
  "Thiên Phủ": "THIÊN PHỦ",
  "Thái Âm": "THÁI ÂM",
  "Tham Lang": "THAM LANG",
  "Cự Môn": "CỰ MÔN",
  "Thiên Tướng": "THIÊN TƯỚNG",
  "Thiên Lương": "THIÊN LƯƠNG",
  "Thất Sát": "THẤT SÁT",
  "Phá Quân": "PHÁ QUÂN",
  "Tả Phù": "TẢ PHÙ - HỮU BẬT",
  "Hữu Bật": "TẢ PHÙ - HỮU BẬT",
  "Văn Xương": "VĂN XƯƠNG - VĂN KHÚC",
  "Văn Khúc": "VĂN XƯƠNG - VĂN KHÚC",
  "Thiên Việt": "THIÊN VIỆT",
  "Lộc Tồn": "LỘC TỒN",
  "Kình Dương": "KÌNH DƯƠNG - ĐÀ LA",
  "Đà La": "KÌNH DƯƠNG - ĐÀ LA",
  "Hỏa Tinh": "LIÊM TRINH + HỎA TINH",
  "Linh Tinh": "LINH TINH",
  "Địa Không": "ĐỊA KHÔNG",
  "Địa Kiếp": "ĐỊA KIẾP",
  "Hồng Loan": "HỒNG LOAN - THIÊN HỈ",
  "Thiên Hỉ": "HỒNG LOAN - THIÊN HỈ",
  "Cô Thần": "CÔ THẦN",
  "Quả Tú": "QUẢ TÚ",
  "Tam Thai": "TAM THAI",
  "Thiên Khốc": "THIÊN KHỐC",
  "Đẩu Quân": "ĐẨU QUÂN",
};

function normalizeOracleTitle(value) {
  return String(value || "").trim().toUpperCase();
}

const ORACLE_SLUG_BY_GROUP_STAR = {
  thai_tue: {
    "Quan Phù": "quan-phu-tue-tien",
    "Phúc Đức": "phuc-duc-tue-tien",
  },
  bac_si: {
    "Đại Hao": "dai-hao-bac-si-belt",
    "Quan Phù": "quan-phu-bac-si-belt",
  },
  tuong_tinh: {
    "Tướng Tinh": "tuong-tinh-belt",
  },
};

export function useTheAnhSao() {
  const bo = ref([]);
  const theoTen = computed(() => new Map(bo.value.map((card) => [normalizeOracleTitle(card.title), card])));
  const theoMa = computed(() => new Map(bo.value.map((card) => [card.slug, card])));

  function theCuaSao(sao) {
    const ma = ORACLE_SLUG_BY_GROUP_STAR[sao.group]?.[sao.name];
    if (ma) return theoMa.value.get(ma) ?? null;
    return theoTen.value.get(normalizeOracleTitle(ORACLE_TITLE_BY_STAR[sao.name] || sao.name)) ?? null;
  }

  onMounted(async () => {
    try {
      const r = await fetch("/oracle-cards/tu-vi/cards.json");
      if (r.ok) {
        const d = await r.json().catch(() => null);
        bo.value = Array.isArray(d?.cards) ? d.cards : [];
      }
    } catch (err) {
      console.warn("Cannot load Tử Vi oracle cards:", err);
    }
  });

  return { theCuaSao };
}
