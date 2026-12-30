"""Kiểm thử Đại chiến dịch v5: expert_context 12/12 trường phái, sổ kiểm kê 122 sách & dây chuyền GPU 0đ."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.ai import expert_context
from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
from scripts import translate_all_books_gpu as tr_gpu
from scripts import yi_library_master_inventory as inv


def test_expert_context_covers_11_auto_schools_respects_adr0048_mai_hoa_and_blocks_cross_leak():
    mapped = set(expert_context._STRATA12_SCHOOL_BY_AGENT.values())
    assert mapped == (set(SCHOOL_PROJECTION_REGISTRY.keys()) - {"mai_hoa"})
    assert "mai_hoa" not in expert_context._STRATA12_AGENTS
    assert expert_context.build_expert_context("Quẻ Mai Hoa xét Thể Dụng và ngoại ứng thế nào?", "mai_hoa") == ""

    # Rào chống rò chéo phái: hỏi sao/cung Tử Vi sang Bát Tự / Kỳ Môn / Nhân Tướng Học phải trả rỗng.
    q_tuvi = "Cung Phu Thê có Liêm Trinh Hóa Kỵ ở tam phương tứ chính thì sao?"
    for other in ("bat_tu", "ky_mon", "luc_hao", "ha_lac", "phong_thuy", "dong_y_van_khi", "nhan_tuong_hoc"):
        assert expert_context.build_expert_context(q_tuvi, other) == "", f"Rò chéo sang {other}"

    # Phản hồi khi gọi với chart_data (hợp đồng agents.py:150) không được gây TypeError.
    out_bt = expert_context.build_expert_context(
        "Lá số Bát Tự có Nhật Chủ yếu và Dụng Thần Mộc khi gặp đại vận Kim thì ra sao?",
        "bat_tu",
        chart_data={"day_master": "Giáp"},
    )
    assert isinstance(out_bt, str)
    assert expert_context.build_expert_context("", "bat_tu", chart_data={}) == ""
    assert expert_context.build_expert_context("câu hỏi bất kỳ", "unknown_school") == ""


def test_inventory_classifies_licenses_strips_phantom_imgs_and_scans_fixture(tmp_path: Path):
    assert inv.classify_license("campbell-your-days-are-numbered") == "LOCKED_CAMPBELL_1931"
    assert inv.classify_license("thiet-ban-than-so-gg") == "PUBLIC-DOMAIN"
    assert inv.classify_license("hoang-cuc-kinh-the-kim-thuyet-ha") == "COPYRIGHTED_REVIEW"
    assert inv.classify_license("thiet-ban-than-so-tujie") == "REVIEW_OCR_COMMENTARY"
    assert inv.classify_license("du-doan-tu-tru-thieu-vi-hoa") == "COPYRIGHTED_REVIEW"
    assert inv.classify_license("unknown-slug-abc") == "REVIEW_LICENSE"

    cleaned, n_removed = inv.strip_phantom_image_refs(
        "Mở đầu ![hình lỗi](images/fake.png) giữ ![web](https://example.com/ok.png) và ![](local.jpg)."
    )
    assert n_removed == 2
    assert "images/fake.png" not in cleaned and "local.jpg" not in cleaned
    assert "https://example.com/ok.png" in cleaned

    dg = tmp_path / "data" / "yi_publishing" / "doc_gg" / "thiet-ban-than-so-gg"
    dg.mkdir(parents=True)
    (dg / "sach.json").write_text(json.dumps({"title": "Thiết Bản Thần Số"}, ensure_ascii=False), encoding="utf-8")
    (dg / "trang.jsonl").write_text(
        json.dumps({"trang_pdf": 1, "chu": "乾坤震巽離坎艮兌" * 80 + " ![p](missing.png)"}, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    cb = tmp_path / "data" / "yi_publishing" / "doc_gg" / "campbell-your-days-are-numbered"
    cb.mkdir(parents=True)
    (cb / "trang.jsonl").write_text(json.dumps({"trang_pdf": 1, "chu": "Campbell 1931"}, ensure_ascii=False) + "\n", encoding="utf-8")

    db_dir = tmp_path / "data" / "yi_wiki"
    db_dir.mkdir(parents=True)
    conn = sqlite3.connect(str(db_dir / "wiki.sqlite3"))
    conn.execute("CREATE TABLE tabular_verses (book_corpus_id TEXT, zh TEXT, vi TEXT)")
    conn.execute("INSERT INTO tabular_verses VALUES ('thiet-ban-than-so', '乾', '')")
    conn.commit()
    conn.close()

    report = inv.build_inventory(tmp_path)
    assert report["counts"]["doc_gg_books"] == 2
    assert report["counts"]["doc_gg_license_counts"]["LOCKED_CAMPBELL_1931"] == 1
    assert report["counts"]["doc_gg_phantom_image_refs_total"] == 1
    assert report["counts"]["tabular_remaining_total"] == 1
    assert all("campbell" not in q["id"] for q in report["gpu_0d_queue"])
    md = inv.render_markdown(report)
    assert "LOCKED_CAMPBELL_1931" in md


def test_translate_all_books_gpu_blocks_campbell_and_non_public_domain(tmp_path: Path):
    cb_dir = tmp_path / "campbell-your-days-are-numbered"
    cb_dir.mkdir()
    with pytest.raises(PermissionError):
        tr_gpu.translate_doc_gg_book(
            book_dir=cb_dir,
            out_jsonl=tmp_path / "out.jsonl",
            models=["gpu-5060/qwen3.5:9b"],
            dry_run=True,
        )

    mod_dir = tmp_path / "du-doan-tu-tru-thieu-vi-hoa"
    mod_dir.mkdir()
    with pytest.raises(PermissionError):
        tr_gpu.translate_doc_gg_book(
            book_dir=mod_dir,
            out_jsonl=tmp_path / "out2.jsonl",
            models=["gpu-5060/qwen3.5:9b"],
            dry_run=True,
        )

    # Campbell ẩn trong sach.json (dù tên thư mục trông như PUBLIC-DOMAIN) vẫn phải bị chặn cứng!
    sneaky = tmp_path / "hoang-cuc-kinh-the-test"
    sneaky.mkdir()
    (sneaky / "sach.json").write_text(json.dumps({"title": "Your Days Are Numbered - Campbell"}), encoding="utf-8")
    with pytest.raises(PermissionError):
        tr_gpu.translate_doc_gg_book(
            book_dir=sneaky,
            out_jsonl=tmp_path / "out_sneaky.jsonl",
            models=["gpu-5060/qwen3.5:9b"],
            dry_run=True,
        )

    pd_dir = tmp_path / "thiet-ban-than-so-gg"
    pd_dir.mkdir()
    (pd_dir / "trang.jsonl").write_text(
        "\n".join(
            [
                json.dumps({"trang_pdf": 0, "chu": "梅花開早 ![bad](x.png)"}, ensure_ascii=False),
                json.dumps({"trang_pdf": 0, "chu": "trùng trang 0 phải bỏ qua"}, ensure_ascii=False),
                json.dumps({"trang_pdf": 1, "content": "春風又綠江南岸"}, ensure_ascii=False),
                json.dumps({"trang_pdf": 2, "chu": "Campbell 1931 leak"}, ensure_ascii=False),
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    out_res = tmp_path / "out3.jsonl"
    out_res.write_text(json.dumps({"page": 0, "vi": "Hoa mai nở sớm."}) + "\n", encoding="utf-8")
    dry = tr_gpu.translate_doc_gg_book(
        book_dir=pd_dir,
        out_jsonl=out_res,
        models=["gpu-5060/qwen3.5:9b"],
        limit=1,
        resume=True,
        dry_run=True,
    )
    assert dry["dry_run"] is True and dry["pages_planned"] == 1 and dry["pages_skipped_resume"] == 1
    with pytest.raises(ValueError):
        tr_gpu.translate_doc_gg_book(book_dir=pd_dir, out_jsonl=out_res, models=[], dry_run=True)
    assert tr_gpu._split_chunks("A\n\nB\n\nC", max_chars=3) == ["A", "B", "C"]


def test_translate_all_books_gpu_ollama_host_and_scoped_id_resume(tmp_path: Path, monkeypatch):
    # Đảm bảo 2 sách cùng trang 0 không đè nhau khi dùng khoá `id: <slug>:<page>`
    pd_a = tmp_path / "thiet-ban-than-so-gg"
    pd_a.mkdir()
    (pd_a / "trang.jsonl").write_text(json.dumps({"trang_pdf": 0, "chu": "梅花開早"}, ensure_ascii=False) + "\n", encoding="utf-8")

    out_jsonl = tmp_path / "multi.jsonl"
    out_jsonl.write_text(json.dumps({"id": "sach-khac:0", "slug": "sach-khac", "page": 0, "vi": "Khác."}) + "\n", encoding="utf-8")

    captured: dict[str, object] = {}

    class _FakeResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return json.dumps({"message": {"content": "Hoa mai nở sớm."}}, ensure_ascii=False).encode("utf-8")

    def _fake_urlopen(req, timeout=0):
        captured["url"] = req.full_url
        captured["payload"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp()

    def _fail_9router():
        raise AssertionError("Không được gọi load_9router_config khi có OLLAMA_HOST")

    monkeypatch.setattr(tr_gpu.urllib.request, "urlopen", _fake_urlopen)
    monkeypatch.setattr(tr_gpu, "load_9router_config", _fail_9router)

    res = tr_gpu.translate_doc_gg_book(
        book_dir=pd_a,
        out_jsonl=out_jsonl,
        models=["gpu-5060/qwen3.5:9b"],
        ollama_host="http://127.0.0.1:11434/",
        throttle_sec=0.0,
    )
    assert res["pages_done"] == 1
    assert captured["url"] == "http://127.0.0.1:11434/api/chat"
    assert captured["payload"]["model"] == "qwen3.5:9b"
    assert captured["payload"]["think"] is False
    lines = [json.loads(x) for x in out_jsonl.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert lines[-1]["id"] == "thiet-ban-than-so-gg:0"
    assert lines[-1]["backend"] == "ollama"

    # Lần chạy lại phải bỏ qua đúng id đã xong
    res2 = tr_gpu.translate_doc_gg_book(
        book_dir=pd_a,
        out_jsonl=out_jsonl,
        models=["gpu-5060/qwen3.5:9b"],
        ollama_host="http://127.0.0.1:11434",
        dry_run=True,
    )
    assert res2["pages_planned"] == 0 and res2["pages_skipped_resume"] == 1

