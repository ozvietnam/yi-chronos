#!/usr/bin/env python3
"""Dịch lại một dải trang từ NGUYÊN VĂN CHỮ HÁN (kết quả quét MinerU), dịch theo ĐOẠN.

Vì sao có tệp này (ADR-0006): bản Việt cũ của Hoàng Cực do máy tại chỗ dịch TỪNG DÒNG LẺ
(`engine/yi_publishing/translator.py`), sai ở chính các câu nêu nguyên lý. Tệp này lo phần quanh việc dịch:
  1. `--chi-tach`: tách `*_content_list.json` về đúng trang thật (MinerU quét theo mẻ, `page_idx` quay về 0 ở mỗi
     mẻ), bỏ đầu trang / số trang, nối câu bị cắt ngang trang → `pNNNN.han.json`;
  2. người dịch (người, hoặc máy đủ sức) viết `pNNNN.vi.json` theo `docs/design/DICH-LAI-TU-CHU-HAN-huong-dan.md`;
  3. `--ghep`: ghép Hán + Việt thành `pNNNN.json` và kiểm: đủ số đoạn, không sót chữ Hán, không có lời người dịch,
     xưng hô đúng giọng, tên riêng đúng bảng, độ dài hợp lý;
  4. `--xuat-doc`: gom các trang thành một tệp Markdown song ngữ để đọc.
KHÔNG ghi vào kho ý; việc đó ở `scripts/nap_ban_dich_lai.py`.

Chạy không kèm cờ nào ở trên thì tệp tự gọi máy MiniMax dịch + soát. Đường này đã thử thật ngày 21/12 trên cổ văn
và KHÔNG đạt (sai tên người, dịch ngược 未若, xưng "tao"); 71 trang của ADR-0006 đi theo bước 1 → 4 với người dịch là
Claude Sonnet. Giữ đường máy cho bản nháp hoặc văn bạch thoại; đừng nạp kết quả của nó vào kho khi chưa đọc đối chiếu.

Đã cân nhắc: bộ dịch có sẵn trong kho (dịch từng dòng, chuỗi máy của nó đã ngừng); bilingual_book_maker (hợp
epub / txt, không giữ trang, không có cổng kiểm theo đoạn).

Dùng:
  .venv/bin/python3 scripts/dich_lai_tu_chu_han.py hoang-cuc-kinh-the-kim-thuyet-thuong \
      --trang 73-115,269-296 --ra data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong --chi-tach
"""
from __future__ import annotations

import argparse
import collections
import difflib
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))

HAN = re.compile(r"[\u4e00-\u9fff]")
KET_CAU = "。！？!?；;…」』”’）)"
SO_HAN = "〇○OoＯ0-9一二三四五六七八九十百"
RE_DAU_TRANG = re.compile(rf"^[\W{SO_HAN}]*(皇极经世书今说|观物[内外]篇[{SO_HAN}\s]*|绪\s*言)[\W{SO_HAN}]*$")
RE_CHI_SO = re.compile(rf"^[\W{SO_HAN}]+$")  # khối chỉ có số trang
RE_DE_MUC = re.compile(r"^第[一二三四五六七八九十百]+[章节篇]")

# Tên riêng và thuật ngữ: chữ Hán → cách viết bắt buộc trong bản Việt.
TEN_RIENG = {
    "邵雍": "Thiệu Ung", "邵子": "Thiệu Tử", "康节": "Khang Tiết", "伯温": "Bá Ôn", "黄畿": "Hoàng Kỳ", "黄氏畿": "Hoàng Kỳ",
    "王植": "Vương Thực", "王氏植": "Vương Thực", "刘斯祖": "Lưu Tư Tổ", "刘氏斯祖": "Lưu Tư Tổ", "朱子": "Chu Tử",
    "朱熹": "Chu Hy", "程子": "Trình Tử", "孔子": "Khổng Tử", "仲尼": "Trọng Ni", "孟子": "Mạnh Tử", "老子": "Lão Tử",
    "庄子": "Trang Tử", "荀子": "Tuân Tử", "子张": "Tử Trương", "王莽": "Vương Mãng", "季札": "Quý Trát",
    "师旷": "Sư Khoáng", "邹衍": "Trâu Diễn", "庖丁": "Bào Đinh", "王国维": "Vương Quốc Duy", "王阳明": "Vương Dương Minh",
    "伊藤博文": "Y Đằng Bác Văn", "伊滕博文": "Y Đằng Bác Văn", "洪钧": "Hồng Quân", "杜牧": "Đỗ Mục", "阿房宫": "A Phòng",
    "皇极经世": "Hoàng Cực Kinh Thế", "观物内篇": "Quan Vật Nội Thiên", "观物外篇": "Quan Vật Ngoại Thiên",
    "系辞": "Hệ Từ", "说卦": "Thuyết Quái", "中庸": "Trung Dung", "春秋": "Xuân Thu", "伏羲": "Phục Hy", "文王": "Văn Vương",
    "周公": "Chu Công", "张行成": "Trương Hành Thành", "蔡元定": "Thái Nguyên Định", "扬雄": "Dương Hùng", "陈抟": "Trần Đoàn",
    "韩愈": "Hàn Dũ", "李翱": "Lý Cao", "富弼": "Phú Bật", "吕公著": "Lã Công Trứ", "张商英": "Trương Thương Anh",
    "战国": "Chiến Quốc", "司马光": "Tư Mã Quang", "周敦颐": "Chu Đôn Di", "张载": "Trương Tái", "程颢": "Trình Hạo",
    "程颐": "Trình Di", "王弼": "Vương Bật", "董仲舒": "Đổng Trọng Thư", "司马迁": "Tư Mã Thiên",
}
THUAT_NGU = (
    "元会运世 Nguyên–Hội–Vận–Thế; 观物 quan vật; 反观 phản quan; 体用 thể–dụng; 性情形体 tính, tình, hình, thể; "
    "走飞草木 loài chạy, loài bay, cỏ, cây; 声色气味 thanh, sắc, khí, vị; 耳目口鼻 tai, mắt, miệng, mũi; "
    "日月星辰 nhật, nguyệt, tinh, thần; 水火土石 thủy, hỏa, thổ, thạch; 暑寒昼夜 nóng, lạnh, ngày, đêm; "
    "雨风露雷 mưa, gió, sương, sấm; 太阳太阴少阳少阴 Thái Dương, Thái Âm, Thiếu Dương, Thiếu Âm; "
    "太刚太柔少刚少柔 Thái Cương, Thái Nhu, Thiếu Cương, Thiếu Nhu; 皇帝王伯 Hoàng, Đế, Vương, Bá; "
    "易书诗春秋 Dịch, Thư, Thi, Xuân Thu; 道德功力 đạo, đức, công, lực; 化教劝率 hóa, giáo, khuyến, suất; "
    "士农工商 sĩ, nông, công, thương; 仁礼义智 nhân, lễ, nghĩa, trí; 理 lý; 性 tính; 命 mệnh; 圣人 thánh nhân; "
    "君子 quân tử; 众人 người thường; 先天 Tiên Thiên; 后天 Hậu Thiên; 太极 Thái Cực; 两仪 Lưỡng Nghi; 四象 Tứ Tượng; 八卦 Bát Quái"
)
HE_THONG = f"""Bạn là dịch giả Hán–Việt chuyên cổ văn Tống Nho, đang dịch sách «Hoàng Cực Kinh Thế Thư Kim Thuyết» (nguyên tác Thiệu Ung, có lời chú của Thiệu Bá Ôn, Hoàng Kỳ, Vương Thực, Lưu Tư Tổ và lời bàn của người soạn hiện đại). Việc của bạn: dịch TỪNG ĐOẠN chữ Hán sang tiếng Việt.

LUẬT
1. Dịch đủ, sát nghĩa; không thêm, không bớt, không tóm tắt. Mỗi đoạn vào cho đúng một đoạn ra, theo đúng thứ tự.
2. KHÔNG viết lời chú của người dịch, không giải thích thêm, không bình luận. Ngoặc đơn có sẵn trong nguyên văn thì dịch nguyên trong ngoặc.
3. Tên người, tên sách: dùng đúng BẢNG TÊN; tên ngoài bảng thì phiên âm Hán–Việt chuẩn. Dạng «邵氏伯温», «黄氏畿» là họ + tên: viết «Thiệu Bá Ôn», «Hoàng Kỳ».
4. Không để sót chữ Hán trong bản dịch, trừ khi nguyên văn đang bàn về chính một chữ (khi đó ghi âm Hán–Việt, kèm chữ Hán trong ngoặc).
5. Văn cổ (lời Thiệu Tử, lời các nhà chú, thơ, câu dẫn kinh điển): dịch thành câu Việt rõ nghĩa, gọn; thuật ngữ cốt lõi giữ âm Hán–Việt theo BẢNG THUẬT NGỮ. Văn hiện đại (lời người soạn): dịch tự nhiên, không dùng từ Hán–Việt hiếm khi có từ thường.
6. Hư từ cổ văn hay bị dịch sai: 乌 / 恶 / 安 / 焉 mở câu hỏi = «sao, làm sao» (không phải con quạ, không phải ghét); 按 mở đoạn = «Xét:» (người soạn nêu nhận xét của mình, thường là ý không đồng tình); 未若 = «chưa bằng»; 莫若 = «không gì bằng»; 过此以往 = «qua đây trở đi»; 灵于万物 = «linh hơn muôn vật» (không dịch «linh thiêng»); 损益 = «thêm bớt»; 一 dùng làm động từ = «gom về một, làm thành một»; 所以 trong cổ văn thường = «cái mà nhờ đó», không phải «cho nên».
7. Văn bản do máy quét nên có thể sai vài chữ. Chữ nào RÕ RÀNG quét nhầm thì dịch theo chữ đúng và ghi vào "ngo_quet" dạng «đoạn N: X→Y». Không chắc thì dịch theo chữ đang có.
8. Thơ, kệ (các cụm cách nhau bằng dấu cách): mỗi cụm một dòng, ngăn bằng \\n.

BẢNG TÊN: {'; '.join(f'{k} {v}' for k, v in TEN_RIENG.items())}
BẢNG THUẬT NGỮ: {THUAT_NGU}

Trả về DUY NHẤT một đối tượng JSON, không lời dẫn: {{"doan": ["bản dịch đoạn 1", "bản dịch đoạn 2"], "ngo_quet": []}}"""
SOAT = """Bạn là người hiệu đính bản dịch Hán–Việt. Dưới đây là từng đoạn nguyên văn chữ Hán và bản dịch. Hãy tìm đoạn nào: dịch SAI NGHĨA, SÓT Ý, THÊM Ý không có trong nguyên văn, sai tên riêng, hoặc có lời chú của người dịch. Chỉ nêu lỗi thật; khác nhau về cách diễn đạt thì bỏ qua. Áp dụng cùng bộ luật của người dịch (ở trên).
Trả về DUY NHẤT một JSON: {"sua": [{"so": 3, "ly_do": "ngắn gọn", "ban_sua": "bản dịch đã sửa của cả đoạn"}]}. Không có lỗi thì {"sua": []}."""
MAX_RA = 60000  # MiniMax-M3 nghĩ rất dài trước khi viết: 16.000 là không đủ
# Tên sao trong sách Tử Vi: sách viết đủ tên thì bản Việt cũng phải có đủ tên (viết tắt 羊, 陀, 机… do người dịch lo).
TEN_SAO = {
    "紫微": "Tử Vi", "天机": "Thiên Cơ", "太阳": "Thái Dương", "武曲": "Vũ Khúc", "天同": "Thiên Đồng", "廉贞": "Liêm Trinh",
    "天府": "Thiên Phủ", "太阴": "Thái Âm", "贪狼": "Tham Lang", "巨门": "Cự Môn", "天相": "Thiên Tướng",
    "天梁": "Thiên Lương", "七杀": "Thất Sát", "破军": "Phá Quân", "文昌": "Văn Xương", "文曲": "Văn Khúc",
    "左辅": "Tả Phù", "右弼": "Hữu Bật", "天魁": "Thiên Khôi", "天钺": "Thiên Việt", "禄存": "Lộc Tồn", "天马": "Thiên Mã",
    "擎羊": "Kình Dương", "陀罗": "Đà La", "地劫": "Địa Kiếp", "天空": "Thiên Không", "天伤": "Thiên Thương",
    "天使": "Thiên Sứ", "天刑": "Thiên Hình", "化禄": "Hóa Lộc", "化权": "Hóa Quyền", "化科": "Hóa Khoa", "化忌": "Hóa Kỵ",
}
CAM = ("lưu ý", "ghi chú", "bản dịch", "người dịch", "dịch giả", "chú thích của", "(dịch", "note:", "dịch nghĩa:")
# sách kính ngữ: «ta», «ông». Chừa «lông mày», «mày thanh mắt đẹp», «thanh tao», «tao nhã» (tả tướng mạo, tính nết).
SAI_GIONG = re.compile(r"\b(?<!thanh )(?<!phong )tao\b(?! nhã)|\b(?<!lông )(?<!chân )(?<!mặt )mày\b(?! (?:mắt|thanh|rộng|dài|râu|ngài))"
                       r"|\b(?:hắn|nó là thánh|bọn họ)\b", re.I)


def doc_trang(thu_muc: Path) -> dict[int, list[dict]]:
    """content_list.json → {số trang thật: [khối]}; mỗi lần page_idx tụt là sang mẻ quét kế."""
    ds = json.loads(next(thu_muc.glob("*_content_list.json")).read_text())
    giua = json.loads(next(thu_muc.glob("*_middle.json")).read_text())["pdf_info"]
    co, n = [], 0
    for a, b in zip(giua, giua[1:] + [{"page_idx": -1}]):
        n += 1
        if b["page_idx"] <= a["page_idx"]:
            co.append(n)
            n = 0
    dau = [sum(co[:i]) for i in range(len(co))]
    trang, me, truoc = {}, 0, -1
    for k in ds:
        i = k.get("page_idx", 0)
        if i < truoc:
            me += 1
        truoc = i
        trang.setdefault(dau[me] + i + 1, []).append(k)
    return trang


def doc_trang_gg(tep: Path) -> dict[int, list[dict]]:
    """`trang.jsonl` của `scripts/doc_sach_gg.py` (hai máy đọc, ADR-0011) → cùng khuôn khối với `doc_trang`.

    Đầu trang nhận ra bằng tần suất (dòng ngắn lặp ở nhiều trang), không ghi tên sách vào mã.
    """
    ban = {d["trang_pdf"]: d for d in map(json.loads, tep.read_text().splitlines())}
    dem = collections.Counter(x for d in ban.values() for x in {y.strip() for y in d["chu"].split("\n")} if 2 <= len(x) <= 10)
    dau = [x for x, n in dem.items() if n >= max(3, len(ban) * 0.06) and HAN.search(x)]

    def la_dau_trang(x: str) -> bool:
        return any(d.startswith(x) or (x.startswith(d) and len(x) <= len(d) + 8) for d in dau)

    trang = {}
    for p, d in ban.items():
        dong = [x for x in (y.strip() for y in d["chu"].split("\n")) if x and not la_dau_trang(x)]
        so = str(d.get("trang_in") or "")
        if dong and so and dong[-1].endswith(so) and HAN.search(dong[-1]):   # số trang dính đuôi câu cuối
            dong[-1] = dong[-1][: -len(so)].strip()
        trang[p] = [{"type": "text", "text": x, "page_idx": p - 1,
                     "de_muc": len(x) <= 16 and not re.search(r"[，。：；？！、,:;?!”]", x)} for x in dong]
    return trang


def lam_sach(khoi: list[dict]) -> list[dict]:
    """Giữ đề mục và đoạn văn; bỏ đầu trang, số trang, khối rỗng. Hình chỉ đếm."""
    ra = []
    for k in khoi:
        t = re.sub(r"\s+", " ", (k.get("text") or "")).strip()
        if k.get("type") in ("table", "image"):
            ten = " ".join(k.get("table_caption") or k.get("image_caption") or []).strip()
            if ten:
                ra.append({"loai": "hinh", "zh": ten})
            than = re.sub(r"\s+", " ", k.get("table_body") or "").strip()
            if than:
                ra.append({"loai": "bang", "zh": than})
            continue
        if k.get("type") != "text" or not t or RE_DAU_TRANG.match(t) or RE_CHI_SO.match(t) or not HAN.search(t):
            continue
        ra.append({"loai": "de_muc" if k.get("de_muc") or (RE_DE_MUC.match(t) and len(t) < 60) else "doan", "zh": t})
    return ra


def noi_cau(trang: dict[int, list[dict]]) -> None:
    """Câu bị cắt ngang trang: kéo phần còn lại (tới hết câu) từ đầu trang sau về cuối trang trước."""
    for p in sorted(trang):
        a, b = trang.get(p) or [], trang.get(p + 1) or []
        if not a or not b or a[-1]["loai"] != "doan" or b[0]["loai"] != "doan" or a[-1]["zh"][-1] in KET_CAU:
            continue
        m = re.search(r"[。！？!?]", b[0]["zh"])
        cat = (m.end() if m else len(b[0]["zh"]))
        while cat < len(b[0]["zh"]) and b[0]["zh"][cat] in "」』”’）)":
            cat += 1
        a[-1]["zh"] += b[0]["zh"][:cat]
        a[-1]["noi_tu_trang_sau"] = cat
        b[0]["zh"] = b[0]["zh"][cat:].strip()
        if not b[0]["zh"]:
            b.pop(0)


def goi(client, model: str, he_thong: str, nguoi: str, lan: int = 3) -> dict:
    loi = None
    for i in range(lan):
        try:
            r = client.chat.completions.create(model=model, max_tokens=MAX_RA, timeout=900, temperature=0.2,
                                               messages=[{"role": "system", "content": he_thong}, {"role": "user", "content": nguoi}])
            t = re.sub(r"<think>.*?</think>", "", r.choices[0].message.content or "", flags=re.S).strip()
            t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
            return json.loads(t[t.index("{"): t.rindex("}") + 1])
        except Exception as e:  # mạng, JSON hỏng, hết hạn mức: thử lại có giãn cách
            loi = e
            time.sleep(4 * (i + 1))
    raise RuntimeError(f"gọi máy dịch hỏng {lan} lần: {type(loi).__name__}: {str(loi)[:200]}")


def kiem(doan: list[dict]) -> list[str]:
    co = []
    for i, d in enumerate(doan, 1):
        zh, vi = d["zh"], d.get("vi") or ""
        nz, nv = len(HAN.findall(zh)), len(vi)
        if not vi.strip():
            co.append(f"đoạn {i}: trống")
            continue
        sot = HAN.findall(re.sub(r"\([^()]*\)", "", vi))
        if sot:
            co.append(f"đoạn {i}: còn {len(sot)} chữ Hán ngoài ngoặc")
        if any(c in vi.lower() for c in CAM):
            co.append(f"đoạn {i}: nghi có lời người dịch")
        if SAI_GIONG.search(vi):
            co.append(f"đoạn {i}: xưng hô sai giọng («{SAI_GIONG.search(vi).group(0)}»)")
        if nz >= 12 and not (1.6 <= nv / nz <= 7.5):
            co.append(f"đoạn {i}: độ dài lệch ({nv}/{nz} = {nv / nz:.1f})")
        for k, v in (TEN_RIENG | TEN_SAO).items():
            zh_ten = zh.replace("度春秋", "")      # «sống qua năm tháng», không phải tên kinh Xuân Thu
            if k in zh_ten and v.lower() not in vi.lower() and not (k == "伯温" and "bá ôn" in vi.lower()):
                co.append(f"đoạn {i}: thiếu tên «{v}» ({k})")
    return co


def dich_trang(client, model: str, sach: str, p: int, trang: dict, soat: bool) -> dict:
    doan = trang[p]
    truoc = (trang.get(p - 1) or [{}])[-1].get("zh", "")[-220:]
    sau = (trang.get(p + 1) or [{}])[0].get("zh", "")[:160]
    nhan = {"de_muc": "[đề mục] ", "bang": "[bảng, giữ nguyên thẻ HTML] ", "hinh": "[tên hình hoặc bảng] ", "doan": ""}
    lk = "\n".join(f"{i}. {nhan[d['loai']]}{d['zh']}" for i, d in enumerate(doan, 1))
    nguoi = (f"Sách: {sach}. Trang {p}.\n[Ngữ cảnh, KHÔNG dịch] cuối trang trước: {truoc or '(không có)'}\n\n"
             f"CÁC ĐOẠN CẦN DỊCH ({len(doan)} đoạn):\n{lk}\n\n[Ngữ cảnh, KHÔNG dịch] đầu trang sau: {sau or '(không có)'}\n\n"
             f"Trả JSON với đúng {len(doan)} phần tử trong \"doan\".")
    for _ in range(3):
        kq = goi(client, model, HE_THONG, nguoi)
        if isinstance(kq.get("doan"), list) and len(kq["doan"]) == len(doan):
            break
    else:
        raise RuntimeError(f"trang {p}: máy trả {len(kq.get('doan') or [])} đoạn, cần {len(doan)}")
    for d, v in zip(doan, kq["doan"]):
        d["vi"] = str(v).strip()
    ra = {"trang": p, "may": model, "doan": doan, "ngo_quet": kq.get("ngo_quet") or [], "sua": []}
    if soat:
        cap = "\n\n".join(f"ĐOẠN {i}\nNguyên văn: {d['zh']}\nBản dịch: {d['vi']}" for i, d in enumerate(doan, 1))
        try:
            for s in goi(client, model, HE_THONG + "\n\n" + SOAT, cap).get("sua") or []:
                i = int(s.get("so", 0))
                if 1 <= i <= len(doan) and (s.get("ban_sua") or "").strip():
                    doan[i - 1]["vi_luot_1"] = doan[i - 1]["vi"]
                    doan[i - 1]["vi"] = s["ban_sua"].strip()
                    ra["sua"].append({"so": i, "ly_do": s.get("ly_do", "")})
        except Exception as e:
            ra["loi_soat"] = str(e)[:200]
    ra["co"] = kiem(doan)
    return ra


def nhan_ban(ra: Path, can: list[int], nguong: float = 0.95) -> int:
    """Nhận bản người dịch đã soi ẢNH trang: `pNNNN.ban.json` {"doan": [{loai, zh, vi}], "ngo_quet": []}.

    Người dịch được sửa chữ Hán theo ảnh và tách lại đoạn, nên chữ Hán của họ thay bản máy đọc. Bản máy đọc giữ nguyên ở
    `pNNNN.may.json`; mọi chữ khác nhau ghi vào `_sua_han.jsonl` để người soát mở ảnh xem lại. Tập chữ của hai bản lệch
    quá ngưỡng (rớt câu, chép nhầm trang) thì không nhận. Đo trên tập chữ vì trang bảng máy hay đọc lộn thứ tự.
    """
    xau, so = 0, []
    for p in can:
        fb, fh, fm = (ra / f"p{p:04d}.{d}.json" for d in ("ban", "han", "may"))
        if not fb.exists():
            print(f"tr.{p}: CHƯA CÓ bản người dịch")
            xau += 1
            continue
        if not fm.exists():
            fm.write_text(fh.read_text())
        may = "".join(HAN.findall("".join(d["zh"] for d in json.loads(fm.read_text())["doan"])))
        ban = json.loads(fb.read_text())
        moi = "".join(HAN.findall("".join(d["zh"] for d in ban["doan"])))
        a, b = collections.Counter(may), collections.Counter(moi)
        giong = sum((a & b).values()) / max(len(may), len(moi), 1)
        if giong < nguong and not ban.get("doc_lai_tu_anh"):
            print(f"tr.{p}: KHÔNG NHẬN, chỉ giống {giong:.1%} tập chữ máy đọc ({len(may)} → {len(moi)} chữ)")
            xau += 1
            continue
        for loai, i1, i2, j1, j2 in difflib.SequenceMatcher(None, may, moi, autojunk=False).get_opcodes():
            if loai != "equal":
                so.append({"trang": p, "may": may[i1:i2], "nguoi": moi[j1:j2],
                           "quanh": f"{moi[max(0, j1 - 8):j1]}[{moi[j1:j2]}]{moi[j2:j2 + 8]}"})
        fh.write_text(json.dumps({"trang": p, "doan": [{"loai": d["loai"], "zh": d["zh"]} for d in ban["doan"]]}, ensure_ascii=False, indent=1))
        (ra / f"p{p:04d}.vi.json").write_text(json.dumps(
            {"may": ban.get("may", ""), "doan": [d["vi"] for d in ban["doan"]], "ngo_quet": ban.get("ngo_quet") or []}, ensure_ascii=False, indent=1))
    fs = ra / "_sua_han.jsonl"  # sổ chung cả sách: chỉ thay dòng của các trang vừa nhận
    cu = [json.loads(x) for x in fs.read_text().splitlines() if x.strip()] if fs.exists() else []
    tat_ca = sorted([x for x in cu if x["trang"] not in set(can)] + so, key=lambda x: x["trang"])
    fs.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in tat_ca))
    print(f"nhận {len(can) - xau}/{len(can)} trang, {len(so)} chỗ chữ Hán khác bản máy đọc")
    return xau


def ghep(ra: Path, can: list[int]) -> int:
    """pNNNN.han.json + pNNNN.vi.json → pNNNN.json (song ngữ + cờ kiểm). Trả số trang còn cờ hoặc thiếu."""
    xau = 0
    for p in can:
        fh, fv = ra / f"p{p:04d}.han.json", ra / f"p{p:04d}.vi.json"
        if not fv.exists():
            print(f"tr.{p}: CHƯA CÓ bản Việt")
            xau += 1
            continue
        doan = json.loads(fh.read_text())["doan"]
        try:
            vi = json.loads(fv.read_text())
        except json.JSONDecodeError as e:
            print(f"tr.{p}: JSON hỏng ({e})")
            xau += 1
            continue
        if not isinstance(vi.get("doan"), list) or len(vi["doan"]) != len(doan):
            print(f"tr.{p}: LỆCH SỐ ĐOẠN (Hán {len(doan)}, Việt {len(vi.get('doan') or [])})")
            xau += 1
            continue
        for d, v in zip(doan, vi["doan"]):
            d["vi"] = str(v).strip()
        co = kiem(doan)
        (ra / f"p{p:04d}.json").write_text(json.dumps(
            {"trang": p, "may": vi.get("may", ""), "doan": doan, "ngo_quet": vi.get("ngo_quet") or [], "co": co},
            ensure_ascii=False, indent=1))
        if co:
            xau += 1
            print(f"tr.{p}: " + "; ".join(co))
    print(f"ghép xong {len(can)} trang, {xau} trang còn cờ hoặc thiếu")
    return xau


def hinh_theo_trang(ra: Path, tu: Path) -> dict[int, list[str]]:
    """Hình vẽ lại của từng trang, lấy từ <ra>/hinh/muc_luc.json (do scripts/ve_hinh_hoang_cuc.py ghi); chưa vẽ thì rỗng.

    Trang có hình thì người đọc phải gặp hình trước chữ: hình gắn ngay dưới số trang, đường dẫn tính từ thư mục `tu`."""
    f = ra / "hinh" / "muc_luc.json"
    if not f.exists():
        return {}
    ra_hinh: dict[int, list[str]] = {}
    for k, h in enumerate(json.loads(f.read_text(encoding="utf-8")), 1):
        duong = os.path.relpath(f.parent / f"{h['tep']}.png", tu)
        for p in h["trang"]:
            ra_hinh.setdefault(p, []).extend([f"![Hình {k}. {h['ten']}]({duong})", "", f"*Hình vẽ lại {k}: {h['ten']}. {h['thay_gi']}*", ""])
        for p in h.get("nhac", []):
            ra_hinh.setdefault(p, []).extend([f"*Hình và bảng ở trang này đã vẽ lại trong hình {k}: [{h['ten']}]({duong}).*", ""])
    return ra_hinh


def xuat_doc(ra: Path, can: list[int], tep: Path, tieu_de: str) -> int:
    """Gom các trang song ngữ thành MỘT tệp Markdown để đọc: đoạn Việt, ngay dưới là nguyên văn chữ Hán."""
    khoi = [f"# {tieu_de}", "",
            "Bản Việt dịch thẳng từ chữ Hán, theo đoạn. Dưới mỗi đoạn là nguyên văn để đối chiếu.",
            "Dòng «ngờ bản quét» ghi những chữ bản quét in sai mà bản dịch đã đọc theo chữ đúng.", ""]
    hinh = hinh_theo_trang(ra, tep.parent)
    n = 0
    for p in can:
        f = ra / f"p{p:04d}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        khoi += [f"---", f"**tr.{p}**", ""] + hinh.get(p, [])
        for x in d["doan"]:
            vi, zh = x["vi"].strip(), x["zh"].strip()
            if x["loai"] == "de_muc":
                khoi += [f"## {vi}", f"> {zh}", ""]
            elif x["loai"] == "bang":
                khoi += ["```", vi, "```", "> (bảng — nguyên văn xem trong tệp trang)", ""]
            else:
                khoi += [vi.replace("\n", "  \n"), "", "> " + zh.replace("\n", " "), ""]
            n += 1
        if d.get("ngo_quet"):
            khoi += ["*Ngờ bản quét:* " + "; ".join(d["ngo_quet"]), ""]
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text("\n".join(khoi))
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sach", help="tên thư mục sách trong data/yi_publishing_mineru/ (hoặc data/yi_publishing/doc_gg/ khi có --gg)")
    ap.add_argument("--gg", action="store_true", help="lấy chữ Hán từ bản hai máy đọc doc_gg/<sách>/trang.jsonl thay vì MinerU")
    ap.add_argument("--trang", required=True, help="vd 73-114,269-296")
    ap.add_argument("--ra", required=True, help="thư mục ghi JSON từng trang")
    ap.add_argument("--may", default="MiniMax-M3")
    ap.add_argument("--luong", type=int, default=4)
    ap.add_argument("--khong-soat", action="store_true", help="bỏ lượt máy soát lại")
    ap.add_argument("--de", action="store_true", help="dịch đè trang đã có")
    ap.add_argument("--chi-tach", action="store_true", help="chỉ tách chữ Hán theo trang, không gọi máy dịch")
    ap.add_argument("--nhan", action="store_true", help="nhận pNNNN.ban.json (người dịch đã soi ảnh, sửa chữ Hán) rồi ghi sổ chỗ khác")
    ap.add_argument("--ghep", action="store_true", help="ghép pNNNN.han.json + pNNNN.vi.json thành tệp song ngữ rồi kiểm")
    ap.add_argument("--xuat-doc", help="gom các trang song ngữ thành một tệp Markdown để đọc")
    ap.add_argument("--tieu-de", default="Bản dịch lại từ chữ Hán")
    a = ap.parse_args()

    if a.xuat_doc:
        can = sorted({p for kh in a.trang.split(",") for p in range(int(kh.split("-")[0]), int(kh.split("-")[-1]) + 1)})
        print(f"đã ghi {xuat_doc(Path(a.ra), can, Path(a.xuat_doc), a.tieu_de)} đoạn → {a.xuat_doc}")
        return
    if a.nhan:
        can = sorted({p for kh in a.trang.split(",") for p in range(int(kh.split("-")[0]), int(kh.split("-")[-1]) + 1)})
        sys.exit(1 if nhan_ban(Path(a.ra), can) else 0)
    if a.ghep:
        can = sorted({p for kh in a.trang.split(",") for p in range(int(kh.split("-")[0]), int(kh.split("-")[-1]) + 1)})
        sys.exit(1 if ghep(Path(a.ra), can) else 0)

    if a.gg:
        trang_tho = doc_trang_gg(GOC / "data/yi_publishing/doc_gg" / a.sach / "trang.jsonl")
    else:
        trang_tho = doc_trang(GOC / "data/yi_publishing_mineru" / a.sach / "auto")
    can = sorted({p for kh in a.trang.split(",") for p in range(int(kh.split("-")[0]), int(kh.split("-")[-1]) + 1)})
    # làm sạch cả trang kề hai đầu dải để nối câu và lấy ngữ cảnh
    trang = {p: lam_sach(trang_tho.get(p, [])) for p in sorted(set(can) | {p - 1 for p in can} | {p + 1 for p in can})}
    noi_cau(trang)
    ra = Path(a.ra)
    ra.mkdir(parents=True, exist_ok=True)
    if a.chi_tach:
        for p in can:
            (ra / f"p{p:04d}.han.json").write_text(json.dumps({"trang": p, "doan": trang[p]}, ensure_ascii=False, indent=1))
        print(f"đã tách {len(can)} trang, {sum(len(HAN.findall(d['zh'])) for p in can for d in trang[p])} chữ Hán")
        return

    from engine.yi_publishing.translator import get_minimax_client
    client = get_minimax_client()
    viec = [p for p in can if trang[p] and (a.de or not (ra / f"p{p:04d}.json").exists())]

    def lam(p: int) -> str:
        t0 = time.time()
        try:
            kq = dich_trang(client, a.may, a.sach, p, trang, not a.khong_soat)
            (ra / f"p{p:04d}.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1))
            return f"tr.{p}: {len(kq['doan'])} đoạn, máy sửa {len(kq['sua'])}, cờ {len(kq['co'])} ({time.time() - t0:.0f}s)"
        except Exception as e:
            return f"tr.{p}: HỎNG {str(e)[:160]}"

    with ThreadPoolExecutor(a.luong) as ex:
        for dong in ex.map(lam, viec):
            print(dong, flush=True)


if __name__ == "__main__":
    main()
