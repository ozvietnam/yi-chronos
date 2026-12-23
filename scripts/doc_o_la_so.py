#!/usr/bin/env python3
"""Đọc 12 ô của 114 lá số mẫu «紫微斗数全书» quyển 4 (trang tệp 201–257, mỗi trang hai lá).

Chữ trong ô nhỏ và xếp dọc nên máy đọc thẳng trang chỉ ra 45% tên sao. Cách làm ở đây: dò khung 4 × 4 của từng lá, tách
từng cột chữ, xếp lại thành hàng ngang phóng to (mỗi ô một hàng, mỗi lá một tờ), rồi mới cho Google Vision đọc.

    python scripts/doc_o_la_so.py cat  <thư-mục>     # cần a201.png … a257.png: pdftoppm -r 300 -gray -png -singlefile
    python scripts/doc_o_la_so.py goi  <thư-mục>     # chạy trên máy có lệnh oz-gg; 114 lượt Vision, chừng 0,2 USD
    python scripts/doc_o_la_so.py ghep <thư-mục>     # ra data/tu_dien_co_nguon/la_so_mau_12_o_toan_thu_quyen4.json
"""
from __future__ import annotations

import base64
import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
KHO = GOC / "data/tu_dien_co_nguon"
O = [["巳", "午", "未", "申"], ["辰", None, None, "酉"], ["卯", None, None, "戌"], ["寅", "丑", "子", "亥"]]
SAO = ("紫微 天機 太陽 武曲 天同 廉貞 天府 太陰 貪狼 巨門 天相 天梁 七殺 破軍 左輔 右弼 文昌 文曲 天魁 天鉞 祿存 擎羊 陀羅 "
       "火星 鈴星 天馬 龍池 鳳閣 三台 八座 天哭 天虛 天姚 天刑 斗君 太歲 天傷 天使").split()
# chữ máy đọc trật trong khổ nhỏ → chữ đúng. Chỉ nhận chữ mà sau khi đổi ra trọn tên hai chữ của một sao.
LAN = {b: a for a, bs in {
    "機": "枫机訊楓飒", "陽": "阳陪", "陰": "阴险隂", "梁": "粱染", "鉞": "践鋮铖鈸錢鐵鋒誠钱线城", "貞": "贞", "貪": "負貧贪食", "狼": "狠",
    "門": "门", "殺": "杀段穀殿毅", "軍": "军罩", "輔": "辅軸", "祿": "禄綠複", "羅": "罗", "擎": "擘擊攀掌簍警", "府": "麻", "廉": "麿廣魔",
    "弼": "彌弻粥", "同": "两洞", "巨": "臣", "文": "支丈主", "虛": "盧虞虚處", "刑": "利则剂", "閣": "間鬧闊", "馬": "罵", "姚": "映桃跳婆",
    "微": "薇", "歲": "歳",
}.items() for b in bs}


def _khop(P, n, b0, b1, lo, hi):
    """n đường cách đều hợp nhất với phép chiếu P, rồi kéo từng đường về vạch đậm nhất ở gần."""
    import numpy as np
    Q = np.convolve(P, np.ones(9), "same")
    tran = np.percentile(Q, 99)
    _, a, b = max((float(np.minimum(Q[(a + b * np.arange(n)).astype(int)], tran).sum()), a, b)
                  for b in np.arange(b0, b1, 0.5) for a in range(lo, min(hi, int(len(P) - b * (n - 1) - 1))))
    return [max(0, int(a + b * i) - 12) + int(np.argmax(P[max(0, int(a + b * i) - 12):int(a + b * i) + 13])) for i in range(n)]


def _doan(P, nho, lap):
    """Các đoạn có mực trên phép chiếu P: nối khe hẹp hơn `lap`, bỏ đoạn hẹp hơn `nho`."""
    ra, b = [], None
    for i, v in enumerate([*P, 0]):
        if v and b is None:
            b = i
        if not v and b is not None:
            if ra and b - ra[-1][1] < lap:
                ra[-1][1] = i
            else:
                ra.append([b, i])
            b = None
    return [a for a in ra if a[1] - a[0] >= nho]


def _cat_dai(q, z, muc, tran):
    """Đoạn dài hơn `tran` là hai chữ dính nhau: cắt ở chỗ mực mỏng nhất."""
    import numpy as np
    ra = []
    while z - q > tran:
        m = q + 20 + int(np.argmin(muc[q + 20:min(q + 40, z - 8)]))
        ra.append((q, m))
        q = m
    return [*ra, (q, z)]


def _mot_trang(f):
    import cv2
    import numpy as np
    f = Path(f)
    den = (cv2.imread(str(f), 0) < 140).astype(np.uint8)
    ng = cv2.morphologyEx(cv2.dilate(den, np.ones((3, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((1, 110), np.uint8))
    do = cv2.morphologyEx(cv2.dilate(den, np.ones((9, 3), np.uint8)), cv2.MORPH_OPEN, np.ones((130, 1), np.uint8))
    y = _khop(ng.sum(1).astype(float), 5, 295, 325, 380, 520)
    x9 = _khop(do[y[0]:y[4]].sum(0).astype(float), 9, 132, 150, 130, 300)
    for ben, x in (("trai", x9[:5]), ("phai", x9[4:])):
        hang = []
        for h, c in ((h, c) for h in range(4) for c in range(4) if O[h][c]):
            o = den[y[h] + 5:y[h + 1] - 4, x[c] + 4:x[c + 1] - 3].copy()
            H, W = o.shape
            n, lab, st, _ = cv2.connectedComponentsWithStats(o, 8)
            for i in range(1, n):  # bỏ vạch khung và hạt bụi
                _, _, w, hh, a = st[i]
                if w > 0.6 * W or hh > 0.42 * H or (min(w, hh) <= 5 and max(w, hh) > 40) or a < 6:
                    o[lab == i] = 0
            chu = []
            for tang, t in (("tren", o[:int(.52 * H)]), ("duoi", o[int(.52 * H):])):
                cot = [k for u, v in _doan(cv2.dilate(t, np.ones((1, 3), np.uint8)).sum(0) > 0, 9, 2) for k in _cat_dai(u, v, t.sum(0), 44)]
                for u, v in sorted(cot, reverse=True):
                    t2 = t[:, u:v]
                    ds = [k for q, z in _doan(t2.sum(1) > 0, 10, 5) for k in _cat_dai(q, z, t2.sum(1), 46)]
                    chu += [(i == 0, tang, t2[q:z]) for i, (q, z) in enumerate(ds)]
            hang.append((O[h][c], chu))
        cao, vt = 112, []
        rong = max(2400, 120 + max(sum(96 + 60 * dau for dau, _, _ in k) for _, k in hang))
        to = np.full((cao * 12 + 60, rong), 255, np.uint8)
        for i, (chi, k) in enumerate(hang):
            X, Y = 40, 30 + i * cao
            for dau, tang, g in k:
                X += 60 * dau
                g = cv2.resize((1 - g) * 255, None, fx=2.2, fy=2.2, interpolation=cv2.INTER_CUBIC)
                if g.shape[0] > 104:
                    g = cv2.resize(g, (max(1, g.shape[1] * 104 // g.shape[0]), 104))
                hh, ww = g.shape
                if X + ww >= rong:
                    break
                to[Y + (cao - hh) // 2:Y + (cao - hh) // 2 + hh, X:X + ww] = g
                vt.append([chi, tang, X, X + ww, Y, Y + cao, int(dau)])
                X += max(ww, 66) + 10
        ten = f"{f.stem[1:]}-{ben}"
        cv2.imwrite(str(f.with_name(f"to-{ten}.png")), to)
        f.with_name(f"to-{ten}.json").write_text(json.dumps(vt, ensure_ascii=False))
    return f.stem


def goi(thu):
    from importlib.machinery import SourceFileLoader
    gg = SourceFileLoader("oz_gg", str(Path.home() / ".local/bin/oz-gg")).load_module()
    khoa = gg.khoa("yi-chronos", None)

    def mot(f):
        ra = f.with_name("r" + f.stem[2:] + ".json")
        if ra.exists():
            return 0
        r = gg.goi("https://vision.googleapis.com/v1/images:annotate", {"requests": [{
            "image": {"content": base64.b64encode(f.read_bytes()).decode()}, "features": [{"type": "DOCUMENT_TEXT_DETECTION"}],
            "imageContext": {"languageHints": ["zh-Hant"]}}]}, khoa)
        gg.ghi_so("yi-chronos", "vision-trang", 1)
        x = r["responses"][0]
        if "error" in x:
            raise RuntimeError(x["error"])
        ra.write_text(json.dumps([{"c": s["text"], "k": [[v.get("x", 0), v.get("y", 0)] for v in s["boundingBox"]["vertices"]]}
                                  for pg in x["fullTextAnnotation"]["pages"] for b in pg["blocks"] for q in b["paragraphs"]
                                  for w in q["words"] for s in w["symbols"]], ensure_ascii=False))
        return 1
    with ThreadPoolExecutor(4) as ex:
        print("đã gọi", sum(ex.map(mot, sorted(thu.glob("to-*.png")))), "tờ")


def ten_sao(cot):
    """Tên sao đầu tiên đọc trọn hai chữ trong một cột chữ, hoặc None."""
    w = "".join(LAN.get(c, c) for c in cot)
    return next((w[i:i + 2] for i in range(len(w) - 1) if w[i:i + 2] in SAO), None)


def ghep(thu):
    la = json.loads((KHO / "la_so_mau_toan_thu_quyen4.json").read_text(encoding="utf-8"))["la"]
    ra = []
    for r in la:
        t = f"{r['trang_tep']}-{r['ben']}"
        chu = [(s["c"], sum(a[0] for a in s["k"]) / 4, sum(a[1] for a in s["k"]) / 4) for s in json.loads((thu / f"r-{t}.json").read_text())]
        cot = []
        for chi, tang, x0, x1, y0, y1, dau in json.loads((thu / f"to-{t}.json").read_text()):
            c = "".join(a for a, x, y in chu if x0 - 4 <= x < x1 + 4 and y0 <= y < y1)[:1] or "□"
            if dau or not cot:
                cot.append([chi, tang, ""])
            cot[-1][2] += c
        sao = {}
        for chi, tang, w in cot:
            s = ten_sao(w) if tang == "tren" else None
            if s and chi not in sao.setdefault(s, []):
                sao[s].append(chi)
        ra.append({"trang_tep": r["trang_tep"], "ben": r["ben"], "ten": r["ten"], "sao": {s: "".join(sao[s]) for s in SAO if s in sao}})
    d = {"schema_version": "la_so_mau_12_o_v1",
         "ten": "Sao trong 12 ô của 114 lá số mẫu «紫微斗数全书» quyển 4",
         "nguon": "Bản quét chữ Hán 347 trang, trang tệp 201–257. Google Vision đọc trên tờ đã tách cột và xếp ngang (scripts/doc_o_la_so.py).",
         "cach_doc": "«sao» = {tên sao: chi của ô có tên ấy}. Chỉ ghi tên đọc trọn hai chữ. Sao vắng mặt là máy CHƯA ĐỌC RA, không phải sách không in.",
         "la": ra}
    dong = ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in d.pop("la"))
    dau = json.dumps(d, ensure_ascii=False, indent=1)[:-2]
    (KHO / "la_so_mau_12_o_toan_thu_quyen4.json").write_text(f'{dau},\n "la": [\n{dong}\n ]\n}}\n', encoding="utf-8")
    print(len(ra), "lá,", sum(len(x["sao"]) for x in ra), "chỗ sao đọc được")


if __name__ == "__main__":
    lenh, thu = sys.argv[1], Path(sys.argv[2])
    if lenh == "cat":
        with ProcessPoolExecutor(6) as ex:
            print("đã cắt", len(list(ex.map(_mot_trang, sorted(map(str, thu.glob("a2??.png")))))), "trang")
    else:
        {"goi": goi, "ghep": ghep}[lenh](thu)
