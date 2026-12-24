"""Soát data/mai_hoa/cau_sach.json với chữ của trang sách (tệp quét không vào git nên không nằm trong cổng kiểm tra).

Chạy: .venv/bin/python3 scripts/soat_cau_mai_hoa.py  → in câu nào không thấy nguyên văn ở đúng trang."""
import json
import re
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
trang = {o["trang_pdf"]: re.sub(r"\s", "", o["chu"] or "")
         for o in map(json.loads, (GOC / "data/yi_publishing/doc_gg/tu-jie-mei-hua-yi-shu/trang.jsonl").read_text(encoding="utf-8").splitlines())}
bang = json.loads((GOC / "data/mai_hoa/cau_sach.json").read_text(encoding="utf-8"))
cau = bang["cau"] + bang["ung"]
lech = [(r["ma"], r["trang"], r["han"]) for r in cau if re.sub(r"\s", "", r["han"]) not in trang[r["trang"]]]
print(f"{len(cau)} câu, {len(lech)} câu không khớp trang", *lech, sep="\n")
sys.exit(bool(lech))
