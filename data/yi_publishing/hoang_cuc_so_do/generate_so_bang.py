#!/usr/bin/env python3
"""Generator BẢNG SỐ KHỞI-CHUNG (天地始終之數表) — Hoàng Cực Kinh Thế.

Chứng minh hiểu: tái sinh toàn bộ 64 ô từ NGUYÊN LÝ của Thiệu Ung,
KHÔNG chép số. Đối chiếu với bản qwen-VL đọc từ ảnh để verify.

Nguyên lý (giải mã từ tr.230-231 + Nội Thiên tr.235):
- 8 hàng đẳng (rank) đồng dạng 3 lớp:
    quẻ tiên-thiên | đơn vị thời gian | thiên thể
- 8 số nền S: khởi 1, nhân luân phiên ×12 (số hội/thế/nguyệt...) rồi ×30 (vận/tuế/nhật...)
- SỐ tại ô (ngoài a, trong b) = S[a] × S[b]   (bảng đối xứng theo số)
- QUẺ tại ô = quẻ-ngoài(thượng) + quẻ-trong(hạ) theo tiên thiên phương đồ
"""
import json
from pathlib import Path

# 8 đẳng — đồng dạng 3 lớp (thứ tự tiên thiên: Càn Đoài Ly Chấn Tốn Khảm Cấn Khôn)
TRIGRAM = ["乾","兌","離","震","巽","坎","艮","坤"]
TRI_VI  = ["Càn","Đoài","Ly","Chấn","Tốn","Khảm","Cấn","Khôn"]
TIME    = ["元","會","運","世","歲","月","日","時"]
TIME_VI = ["Nguyên","Hội","Vận","Thế","Tuế","Nguyệt","Nhật","Thời"]
BODY    = ["日","月","星","辰","石","土","火","水"]
BODY_VI = ["Nhật","Nguyệt","Tinh","Thần","Thạch","Thổ","Hỏa","Thủy"]

# 8 số nền: 1, ×12, ×30, ×12, ×30, ×12, ×30, ×12
S = [1]
for i in range(1, 8):
    S.append(S[-1] * (12 if i % 2 == 1 else 30))

# 64 quẻ Phục Hy phương đồ: hàng = quẻ THƯỢNG (ngoài), cột = quẻ HẠ (trong).
# Tên 64 quẻ theo cặp (thượng, hạ) — bảng chuẩn Kinh Dịch.
HEX64 = {
 ("乾","乾"):"乾",("乾","兌"):"夬",("乾","離"):"大有",("乾","震"):"大壯",("乾","巽"):"小畜",("乾","坎"):"需",("乾","艮"):"大畜",("乾","坤"):"泰",
 ("兌","乾"):"履",("兌","兌"):"兌",("兌","離"):"睽",("兌","震"):"歸妹",("兌","巽"):"中孚",("兌","坎"):"節",("兌","艮"):"損",("兌","坤"):"臨",
 ("離","乾"):"同人",("離","兌"):"革",("離","離"):"離",("離","震"):"豐",("離","巽"):"家人",("離","坎"):"既濟",("離","艮"):"賁",("離","坤"):"明夷",
 ("震","乾"):"無妄",("震","兌"):"隨",("震","離"):"噬嗑",("震","震"):"震",("震","巽"):"益",("震","坎"):"屯",("震","艮"):"頤",("震","坤"):"復",
 ("巽","乾"):"姤",("巽","兌"):"大過",("巽","離"):"鼎",("巽","震"):"恆",("巽","巽"):"巽",("巽","坎"):"井",("巽","艮"):"蠱",("巽","坤"):"升",
 ("坎","乾"):"訟",("坎","兌"):"困",("坎","離"):"未濟",("坎","震"):"解",("坎","巽"):"渙",("坎","坎"):"坎",("坎","艮"):"蒙",("坎","坤"):"師",
 ("艮","乾"):"遯",("艮","兌"):"咸",("艮","離"):"旅",("艮","震"):"小過",("艮","巽"):"漸",("艮","坎"):"蹇",("艮","艮"):"艮",("艮","坤"):"謙",
 ("坤","乾"):"否",("坤","兌"):"萃",("坤","離"):"晉",("坤","震"):"豫",("坤","巽"):"觀",("坤","坎"):"比",("坤","艮"):"剝",("坤","坤"):"坤",
}
HEX_VI = {"乾":"Càn","夬":"Quải","大有":"Đại Hữu","大壯":"Đại Tráng","小畜":"Tiểu Súc","需":"Nhu","大畜":"Đại Súc","泰":"Thái",
 "履":"Lý","兌":"Đoài","睽":"Khuê","歸妹":"Quy Muội","中孚":"Trung Phu","節":"Tiết","損":"Tổn","臨":"Lâm",
 "同人":"Đồng Nhân","革":"Cách","離":"Ly","豐":"Phong","家人":"Gia Nhân","既濟":"Ký Tế","賁":"Bí","明夷":"Minh Di",
 "無妄":"Vô Vọng","隨":"Tùy","噬嗑":"Phệ Hạp","震":"Chấn","益":"Ích","屯":"Truân","頤":"Di","復":"Phục",
 "姤":"Cấu","大過":"Đại Quá","鼎":"Đỉnh","恆":"Hằng","巽":"Tốn","井":"Tỉnh","蠱":"Cổ","升":"Thăng",
 "訟":"Tụng","困":"Khốn","未濟":"Vị Tế","解":"Giải","渙":"Hoán","坎":"Khảm","蒙":"Mông","師":"Sư",
 "遯":"Độn","咸":"Hàm","旅":"Lữ","小過":"Tiểu Quá","漸":"Tiệm","蹇":"Kiển","艮":"Cấn","謙":"Khiêm",
 "否":"Bĩ","萃":"Tụy","晉":"Tấn","豫":"Dự","觀":"Quán","比":"Tỷ","剝":"Bác","坤":"Khôn"}

def build():
    cells = []
    for a in range(8):        # ngoài (thượng) — cột nhóm
        for b in range(8):    # trong (hạ) — hàng trong nhóm
            out = HEX64[(TRIGRAM[a], TRIGRAM[b])]
            cells.append({
                "stt": f"{b+1}-{a+1}",
                "que": out, "que_vi": HEX_VI[out],
                "thoi_gian": f"{TIME[a]}之{TIME[b]}", "tg_vi": f"{TIME_VI[a]}-chi-{TIME_VI[b]}",
                "thien_the": f"{BODY[a]}之{BODY[b]}", "tt_vi": f"{BODY_VI[a]}-chi-{BODY_VI[b]}",
                "que_kep": f"{TRIGRAM[a]}之{TRIGRAM[b]}", "qk_vi": f"{TRI_VI[a]}-chi-{TRI_VI[b]}",
                "so": S[a] * S[b],
            })
    return cells

if __name__ == "__main__":
    cells = build()
    Path("data/yi_publishing/hoang_cuc_so_do/so_bang_64.json").write_text(
        json.dumps({"S_nen": S, "cells": cells}, ensure_ascii=False, indent=1))
    print(f"Sinh {len(cells)} ô. S nền = {S}")
    print("Vài ô kiểm chứng:")
    idx = {c["que_kep"]: c for c in cells}
    for qk in ["乾之乾","乾之兌","離之離","離之坤","震之坤","坤之坤"]:
        c = idx[qk]
        print(f"  {c['que']:>4}({c['que_vi']:<8}) {c['que_kep']:>6} {c['thoi_gian']:>6} {c['thien_the']:>6} = {c['so']:,}")
