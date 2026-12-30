#!/usr/bin/env python3
"""Đợt 13: Đối chiếu thực chứng 101 dị bản Toàn Thư với Đạo Tạng (1445 CE) & Toàn Thư Việt (La Hồng Tiên)."""
from __future__ import annotations

import json
from collections import Counter
from math import comb
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DI_BAN_PATH = ROOT / "data/tu_vi/di_ban_toan_thu.json"
DAO_TANG_PATH = ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md"
TOAN_THU_VIET_PATH = ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md"
Q1_JSON_PATH = ROOT / "data/tu_vi/toan_thu_q1.json"
Q2_JSON_PATH = ROOT / "data/tu_vi/toan_thu_q2.json"

# Ánh xạ Phồn -> Giản tối thiểu cho biến thể tự dạng chắc chắn (TUYỆT ĐỐI không gộp 甲/申, 官/宫, 眼/限, 吉/凶, 福/祸, 金/全, 入/人, 动/劫!)
T2S = str.maketrans({
    "殺":"杀","無":"无","祿":"禄","宮":"宫","陽":"阳","陰":"阴","數":"数","機":"机","極":"极","權":"权",
    "貴":"贵","賤":"贱","財":"财","運":"运","廟":"庙","輔":"辅","處":"处","見":"见","會":"会","為":"为",
    "與":"与","從":"从","來":"来","時":"时","說":"说","話":"话","進":"进","對":"对","開":"开","關":"关",
    "頭":"头","實":"实","虛":"虚","壽":"寿","獨":"独","雙":"双","難":"难","變":"变","斷":"断","離":"离",
    "應":"应","當":"当","發":"发","後":"后","裡":"里","氣":"气","書":"书","馬":"马","龍":"龙","鳳":"凤",
    "鳥":"鸟","魚":"鱼","歲":"岁","萬":"万","門":"门","長":"长","東":"东","車":"车","軍":"军","國":"国",
    "學":"学","體":"体","醫":"医","藥":"药","華":"华","歸":"归","點":"点","歷":"历","經":"经","緯":"纬",
    "絕":"绝","網":"网","羅":"罗","勝":"胜","負":"负","貧":"贫","資":"资","論":"论","訣":"诀","賦":"赋",
    "註":"注","釋":"释","廣":"广","餘":"余","災":"灾","兇":"凶","惡":"恶","險":"险","穩":"稳","榮":"荣",
    "寵":"宠","將":"将","帥":"帅","師":"师","儀":"仪","衛":"卫","護":"护","邊":"边","遠":"远","還":"还",
    "過":"过","達":"达","遷":"迁","遲":"迟","動":"动","勵":"励","勞":"劳","勢":"势","轉":"转","輕":"轻",
    "輪":"轮","軒":"轩","輩":"辈","辭":"辞","農":"农","鐵":"铁","鈴":"铃","鎖":"锁","鎮":"镇","鏡":"镜",
    "錄":"录","錢":"钱","錦":"锦","錯":"错","鋒":"锋","際":"际","隨":"随","隱":"隐","電":"电","雲":"云",
    "靈":"灵","靜":"静","風":"风","飛":"飞","養":"养","驗":"验","驚":"惊","髮":"发","鬱":"郁","齊":"齐",
    "齒":"齿","龜":"龟","鬥":"斗","傷":"伤","優":"优","僅":"仅","傾":"倾","價":"价","儉":"俭","備":"备",
    "傳":"传","內":"内","兩":"两","準":"准","眾":"众","條":"条","檢":"检","樂":"乐","橋":"桥","樣":"样",
    "構":"构","節":"节","總":"总","績":"绩","結":"结","線":"线","續":"续","維":"维","統":"统","約":"约",
    "紅":"红","純":"纯","級":"级","細":"细","終":"终","組":"组","織":"织","緣":"缘","義":"义","習":"习",
    "聖":"圣","聞":"闻","職":"职","聽":"听","舉":"举","興":"兴","舊":"旧","覺":"觉","觀":"观","計":"计",
    "訂":"订","記":"记","設":"设","許":"许","診":"诊","評":"评","詞":"词","詢":"询","試":"试","詩":"诗",
    "詳":"详","語":"语","誠":"诚","誤":"误","誰":"谁","課":"课","調":"调","談":"谈","諧":"谐","諸":"诸",
    "諾":"诺","謀":"谋","謝":"谢","謹":"谨","證":"证","識":"识","譜":"谱","警":"警","譯":"译","議":"议",
    "譽":"誉","讀":"读","讓":"让","讚":"赞","貞":"贞","貨":"货","貪":"贪","貫":"贯","責":"责","貸":"贷",
    "貿":"贸","賀":"贺","賞":"赏","賢":"贤","質":"质","贈":"赠","則":"则","別":"别","剛":"刚","創":"创",
    "劉":"刘","單":"单","嚴":"严","營":"营","壓":"压","縣":"县","參":"参","類":"类","顯":"显","願":"愿",
    "題":"题","額":"额","顏":"颜","飲":"饮","驅":"驱","騎":"骑","騙":"骗","黨":"党","亂":"乱","閣":"阁",
    "閃":"闪","閉":"闭","閏":"闰","閒":"闲","間":"间","陸":"陆","陳":"陈","隊":"队","階":"阶","雜":"杂",
    "雖":"虽","雞":"鸡","順":"顺","須":"须","預":"预","領":"领","頻":"频","顆":"颗","禍":"祸","蔭":"荫",
    "憂":"忧","儘":"尽","盡":"尽","喪":"丧","並":"并","併":"并","屬":"属","於":"于","臺":"台",
})


def norm_han(s: str) -> str:
    return "".join(ch for ch in s.translate(T2S) if "\u4e00" <= ch <= "\u9fff")


def _two_sided_binomial_p(k: int, n: int) -> float:
    if n <= 0:
        return 1.0
    m = max(k, n - k)
    return min(1.0, 2.0 * sum(comb(n, i) for i in range(m, n + 1)) / (2 ** n))


def run_stemma_audit(root: Path = ROOT) -> dict[str, Any]:
    db = json.loads((root / "data/tu_vi/di_ban_toan_thu.json").read_text(encoding="utf-8"))
    dt = norm_han((root / "data/restored_books/dao-tang-tu-vi-dau-so/content.md").read_text(encoding="utf-8"))
    tv = norm_han((root / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md").read_text(encoding="utf-8"))
    q1n = norm_han((root / "data/tu_vi/toan_thu_q1.json").read_text(encoding="utf-8"))
    q2n = norm_han((root / "data/tu_vi/toan_thu_q2.json").read_text(encoding="utf-8"))

    counts = Counter()
    dt_exclusive_witnesses: list[dict[str, Any]] = []
    skipped_short = 0
    json_leaks: list[dict[str, Any]] = []

    for q, lst, q_corpus in (("Q1", db["quyen_1"], q1n), ("Q2", db["quyen_2"], q2n)):
        for r in lst:
            a, b = norm_han(r["ban_dang_dich"]), norm_han(r["ban_in_khac"])
            counts[(q, "total")] += 1
            counts[(q, f"can_cu_{r['can_cu']}")] += 1

            # Kiểm rò chữ A trong toan_thu_q1/q2.json khi can_cu = ban_in_khac
            if r["can_cu"] == "ban_in_khac" and a and b and a != b and (a in q_corpus) and (b not in q_corpus):
                json_leaks.append({"q": q, "trang_in": r["trang_in"], "a": r["ban_dang_dich"], "b": r["ban_in_khac"]})

            # Chỉ so khớp chuỗi con >= 2 chữ Hán để tránh dương tính giả 1 chữ (vd: 戌□ -> 戌)
            if len(a) < 2 or len(b) < 2:
                skipped_short += 1
                counts[(q, "dao_tang_bo_qua_1_chu")] += 1
                counts[(q, "toan_thu_viet_bo_qua_1_chu")] += 1
                continue

            ha_dt, hb_dt = (a in dt), (b in dt)
            ha_tv, hb_tv = (a in tv), (b in tv)
            tag_dt = "ca_hai" if (ha_dt and hb_dt) else ("ban_dang_dich" if ha_dt else ("ban_in_khac" if hb_dt else "khong_thay"))
            tag_tv = "ca_hai" if (ha_tv and hb_tv) else ("ban_dang_dich" if ha_tv else ("ban_in_khac" if hb_tv else "khong_thay"))
            counts[(q, f"dt_{tag_dt}")] += 1
            counts[(q, f"tv_{tag_tv}")] += 1
            if tag_dt in ("ban_dang_dich", "ban_in_khac"):
                dt_exclusive_witnesses.append({
                    "q": q,
                    "trang_in": r["trang_in"],
                    "match": tag_dt,
                    "ban_dang_dich": r["ban_dang_dich"],
                    "ban_in_khac": r["ban_in_khac"],
                    "can_cu": r["can_cu"],
                })

    dt_b = counts[("Q1", "dt_ban_in_khac")] + counts[("Q2", "dt_ban_in_khac")]
    dt_a = counts[("Q1", "dt_ban_dang_dich")] + counts[("Q2", "dt_ban_dang_dich")]
    tv_b = counts[("Q1", "tv_ban_in_khac")] + counts[("Q2", "tv_ban_in_khac")]
    tv_a = counts[("Q1", "tv_ban_dang_dich")] + counts[("Q2", "tv_ban_dang_dich")]

    return {
        "total_variants": len(db["quyen_1"]) + len(db["quyen_2"]),
        "q1_variants": len(db["quyen_1"]),
        "q2_variants": len(db["quyen_2"]),
        "skipped_short_lt2_han": skipped_short,
        "dao_tang_1445": {
            "ban_in_khac_only": dt_b,
            "ban_dang_dich_only": dt_a,
            "both": counts[("Q1", "dt_ca_hai")] + counts[("Q2", "dt_ca_hai")],
            "p_two_sided_binomial": round(_two_sided_binomial_p(dt_b, dt_a + dt_b), 6),
            "exclusive_witnesses": dt_exclusive_witnesses,
        },
        "toan_thu_viet": {
            "ban_in_khac_only": tv_b,
            "ban_dang_dich_only": tv_a,
            "both": counts[("Q1", "tv_ca_hai")] + counts[("Q2", "tv_ca_hai")],
        },
        "json_leaks_count": len(json_leaks),
        "json_leaks": json_leaks,
    }


if __name__ == "__main__":
    print(json.dumps(run_stemma_audit(), ensure_ascii=False, indent=2))
