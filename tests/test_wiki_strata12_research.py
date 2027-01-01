# -*- coding: utf-8 -*-
"""Kiểm thử Mốc 3 Chặng 6 API: tìm từ điển 4 cột 0-LLM, đồ thị lập luận & xuất PDF chuyên khảo."""
from __future__ import annotations

import builtins
import errno
import os
import stat
import sys
import tempfile
import types
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki import strata12_research as R
from engine.yi_wiki.strata12_packs import get_merged_monographs


@pytest.fixture(autouse=True)
def _isolate_pdf_cache(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    """Cô lập disk cache & RAM cache PDF cho mọi test, không bao giờ chạm /tmp thật."""
    monkeypatch.setenv("YI_WIKI12_PDF_CACHE_DIR", str(tmp_path / "pdf-cache"))
    R._cached_render_pdf.cache_clear()
    yield
    R._cached_render_pdf.cache_clear()


def test_search_lexicon_4col_toan_kho_va_khu_trung():
    res = R.search_lexicon_4col(limit=100, offset=0)
    assert res["total"] >= 400
    assert res["total_corpus"] == res["total"]
    assert res["limit"] == 100
    assert res["offset"] == 0
    assert len(res["items"]) == 100
    assert len(res["schools"]) >= 12
    assert all(item["source_license_spdx"] == "PUBLIC-DOMAIN" for item in res["items"])
    # Khử trùng đúng theo (han_co, _fold_vi(viet_han_viet), _fold_vi(school))
    all_keys: set[tuple[str, str, str]] = set()
    for offset in range(0, res["total"], 100):
        page = R.search_lexicon_4col(limit=100, offset=offset)
        for item in page["items"]:
            assert item["source_license_spdx"] == "PUBLIC-DOMAIN"
            key = (item["han_co"].strip(), R._fold_vi(item["viet_han_viet"]), R._fold_vi(item["school"]))
            assert key not in all_keys, f"Trùng lặp mục từ điển: {key}"
            all_keys.add(key)
    assert len(all_keys) == res["total"]


def test_search_lexicon_co_dau_khong_dau_chu_han_loc_phai_va_phan_trang():
    # Có dấu & không dấu cho cùng kết quả hàng đầu
    with_accent = R.search_lexicon_4col(query="Đại vận")
    without_accent = R.search_lexicon_4col(query="dai van")
    assert with_accent["total"] >= 1
    assert without_accent["total"] >= 1
    assert any(it["han_co"] == "大運" for it in with_accent["items"])
    assert any(it["han_co"] == "大運" for it in without_accent["items"])

    # Chữ Hán cổ / phồn thể
    han = R.search_lexicon_4col(query="得垣")
    assert han["total"] >= 1
    assert any(it["viet_han_viet"] == "Đắc viên" and it["school"] == "tu_vi" for it in han["items"])

    # Lọc theo trường phái (gồm cả phái ngoài registry như trach_nhat)
    bt = R.search_lexicon_4col(school="bat_tu", limit=20)
    assert bt["total"] >= 20
    assert all(it["school"] == "bat_tu" for it in bt["items"])
    tn = R.search_lexicon_4col(school="trach_nhat", limit=20)
    assert tn["total"] >= 1
    assert all(it["school"] == "trach_nhat" for it in tn["items"])
    assert R.search_lexicon_4col(school="phai_khong_ton_tai")["total"] == 0

    # Phân trang không chồng lấn
    p1 = R.search_lexicon_4col(limit=5, offset=0)
    p2 = R.search_lexicon_4col(limit=5, offset=5)
    assert len(p1["items"]) == 5 and len(p2["items"]) == 5
    ids_1 = {it["id"] for it in p1["items"]}
    ids_2 = {it["id"] for it in p2["items"]}
    assert ids_1.isdisjoint(ids_2)

    # Kẹp limit, offset, query <= 120
    assert R.search_lexicon_4col(limit=0)["limit"] == 1
    assert R.search_lexicon_4col(limit=999)["limit"] == 100
    assert R.search_lexicon_4col(offset=-7)["offset"] == 0
    long_q = "a" * 200
    assert len(R.search_lexicon_4col(query=long_q)["query"]) == 120

    # Cô lập bộ nhớ đệm (copy.deepcopy): sửa kết quả trả về không làm bẩn lần gọi sau
    first = R.search_lexicon_4col(limit=2)
    orig_han = first["items"][0]["han_co"]
    orig_school_count = first["schools"][0]["count"]
    first["items"][0]["han_co"] = "MUTATED"
    first["schools"][0]["count"] = -999
    second = R.search_lexicon_4col(limit=2)
    assert second["items"][0]["han_co"] == orig_han
    assert second["schools"][0]["count"] == orig_school_count


def test_search_lexicon_fail_closed_chan_nguon_khong_phai_public_domain():
    wave_entries = [
        {
            "id": "ok-pd",
            "licenseSpdx": "PUBLIC-DOMAIN",
            "schoolTags": ["bat_tu"],
            "hanCo": {"glyphTraditional": "中庸", "glyphSimplified": "中庸"},
            "viet": {"hanViet": "Trung dung"},
            "vietGiaiNghia": {"domainMeaningVi": "Giữ mức cân bằng."},
        },
        {
            "id": "bad-nc",
            "licenseSpdx": "CC-BY-NC-4.0",
            "schoolTags": ["bat_tu"],
            "hanCo": {"glyphTraditional": "禁書", "glyphSimplified": "禁书"},
            "viet": {"hanViet": "Cấm thư"},
            "vietGiaiNghia": {"domainMeaningVi": "Không được phép lọt vào API."},
        },
        {
            "id": "bad-empty",
            "licenseSpdx": "",
            "schoolTags": ["bat_tu"],
            "hanCo": {"glyphTraditional": "空碼", "glyphSimplified": "空码"},
            "viet": {"hanViet": "Không mã"},
            "vietGiaiNghia": {"domainMeaningVi": "Thiếu giấy phép."},
        },
    ]
    monographs = [
        {
            "slug": "mono-nc",
            "school": "tu_vi",
            "source_license_spdx": "CC-BY-NC-4.0",
            "lexicon_4col": [{"han_co": "紫微", "viet_han_viet": "Tử Vi", "viet_giai_nghia": "Chặn cả chuyên khảo."}],
        },
        {
            "slug": "mono-mixed",
            "school": "tu_vi",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "lexicon_4col": [
                {"han_co": "天府", "viet_han_viet": "Thiên Phủ", "viet_giai_nghia": "Hợp lệ PD."},
                {
                    "han_co": "私註",
                    "viet_han_viet": "Tư chú",
                    "viet_giai_nghia": "Dòng riêng dính CC-BY-NC.",
                    "source_license_spdx": "CC-BY-NC-4.0",
                },
                {
                    "han_co": "空許",
                    "viet_han_viet": "Không hứa",
                    "viet_giai_nghia": "Giấy phép rỗng phải bị chặn.",
                    "source_license_spdx": "",
                },
                {
                    "han_co": "偽許",
                    "viet_han_viet": "Ngụy hứa",
                    "viet_giai_nghia": "Giấy phép False phải bị chặn.",
                    "source_license_spdx": False,
                },
                {
                    "han_co": "零許",
                    "viet_han_viet": "Linh hứa",
                    "viet_giai_nghia": "Giấy phép 0 phải bị chặn.",
                    "licenseSpdx": 0,
                },
                {
                    "han_co": "白許",
                    "viet_han_viet": "Bạch hứa",
                    "viet_giai_nghia": "Giấy phép toàn khoảng trắng phải bị chặn.",
                    "licenseSpdx": "   ",
                },
                {
                    "han_co": "雙許",
                    "viet_han_viet": "Song hứa",
                    "viet_giai_nghia": "Một khóa rỗng một khóa PD vẫn phải bị chặn.",
                    "source_license_spdx": "",
                    "licenseSpdx": "PUBLIC-DOMAIN",
                },
            ],
        },
    ]
    entries, schools = R._build_lexicon_index(wave_entries=wave_entries, monographs=monographs)
    ids = {e["id"] for e in entries}
    assert ids == {"ok-pd", "mono:mono-mixed:0"}
    assert all(e["source_license_spdx"] == "PUBLIC-DOMAIN" for e in entries)
    assert {s["id"] for s in schools} == {"bat_tu", "tu_vi"}

    # HTML xuất PDF cũng phải chặn dòng lexicon_4col có source_license_spdx="" hoặc False
    html_pdf = R._build_monograph_html(monographs[1], R._build_debate_graph_from_mono(monographs[1]))
    assert "Thiên Phủ" in html_pdf
    for blocked in ("Tư chú", "Không hứa", "Ngụy hứa", "Linh hứa", "Bạch hứa", "Song hứa"):
        assert blocked not in html_pdf


def test_build_debate_graph_chuyen_khao_that_va_suy_tuyen_tinh():
    graph = R.build_debate_graph("bat-tu-trung-hoa-va-dao-chieu-80")
    assert graph is not None
    assert graph["slug"] == "bat-tu-trung-hoa-va-dao-chieu-80"
    assert graph["is_commercial_clean"] is True
    assert graph["inferred_edges"] is False
    assert len(graph["claims"]) >= 2
    assert len(graph["edges"]) >= 1
    assert all(e["inferred"] is False for e in graph["edges"])
    assert graph["author_node"]["node_type"] == "AUTHOR"
    assert graph["author_node"]["authors_vi"]
    assert graph["author_node"]["era_vi"]
    assert graph["citations"]
    primary = graph["citations"][0]
    assert primary["title_zh"]
    assert primary["cts_urn"]
    assert primary["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert primary["source_quote_zh"]

    # Chuyên khảo chưa khai discourse_edges → tự suy cạnh tuyến tính có inferred=True
    synthetic = {
        "slug": "thu-tuyen-tinh",
        "school": "chu_dich",
        "title_vi": "Thử nghiệm tuyến tính",
        "title_zh": "周易",
        "cts_urn": "urn:yi:test:1",
        "source_license_spdx": "PUBLIC-DOMAIN",
        "source_quote_zh": "元亨利貞。",
        "discourse_claims": [
            {"claim_id": "c1", "claim_type": "CLAIM", "statement_vi": "Mệnh đề 1"},
            {"claim_id": "c2", "claim_type": "COUNTER", "statement_vi": "Mệnh đề 2"},
            {"claim_id": "c3", "claim_type": "REVERSAL_BOUNDARY", "statement_vi": "Mệnh đề 3"},
        ],
        "discourse_edges": [],
    }
    inferred = R._build_debate_graph_from_mono(synthetic)
    assert inferred["inferred_edges"] is True
    assert len(inferred["claims"]) == 3
    assert len(inferred["edges"]) == 2
    assert [(e["from_claim_id"], e["to_claim_id"], e["inferred"]) for e in inferred["edges"]] == [
        ("c1", "c2", True),
        ("c2", "c3", True),
    ]

    assert R.build_debate_graph("khong-ton-tai") is None
    assert R.build_debate_graph("../etc/passwd") is None
    assert R.build_debate_graph("..%2fsecret") is None


def test_render_monograph_pdf_xss_ssrf_va_chan_traversal():
    rendered = R.render_monograph_pdf("bat-tu-trung-hoa-va-dao-chieu-80")
    assert rendered is not None
    pdf_bytes, filename = rendered
    assert pdf_bytes.startswith(b"%PDF-")
    assert len(pdf_bytes) > 5000
    assert filename == "yi-chronos-bat-tu-trung-hoa-va-dao-chieu-80.pdf"

    # Kiểm thoát XSS + SVG độc hại + URL nguy hiểm
    poisoned_mono = {
        "slug": "xss-check",
        "school": "bat_tu",
        "school_label_vi": "Bát Tự <script>alert(1)</script>",
        "title_vi": 'Tiêu đề <script>evil()</script> & "nháy"',
        "title_zh": "<b>大運</b>",
        "summary_vi": '<img src="http://127.0.0.1:9/p.png" onerror="alert(2)">',
        "cts_urn": "urn:yi:test:<x>",
        "source_license_spdx": "PUBLIC-DOMAIN",
        "source_quote_zh": "<script>alert(3)</script>乾元亨利貞",
        "primary_source_url": "javascript:alert(4)",
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "epistemic_stop_boundary_vi": "<svg onload=alert(5)>",
        "rendered_svg": '<svg><script>alert(6)</script><rect width="10" height="10"/></svg>',
        "lexicon_4col": [
            {
                "han_co": "<b>火</b>",
                "han_thuong": "<script>x</script>",
                "viet_han_viet": "Hỏa",
                "viet_giai_nghia": '<a href="javascript:bad()">x</a>',
            }
        ],
        "rhetoric_unpacking": [],
        "discourse_claims": [{"claim_id": "c1", "claim_type": "CLAIM", "statement_vi": "<script>c</script>"}],
        "discourse_edges": [],
        "author_context": {"authors_vi": "<b>Tác giả</b>"},
    }
    html_out = R._build_monograph_html(poisoned_mono, R._build_debate_graph_from_mono(poisoned_mono))
    assert "<script>" not in html_out
    assert "<img " not in html_out.lower()
    assert "<a href=" not in html_out.lower()
    assert "<svg onload=" not in html_out.lower()
    assert "&lt;script&gt;" in html_out
    assert "&lt;img src=&quot;http://127.0.0.1:9/p.png&quot; onerror=&quot;alert(2)&quot;&gt;" in html_out
    assert "&lt;a href=&quot;javascript:bad()&quot;&gt;x&lt;/a&gt;" in html_out
    assert "&lt;svg onload=alert(5)&gt;" in html_out
    assert "javascript:alert(4)" not in html_out.lower()
    assert "alert(6)" not in html_out
    assert R._sanitize_inline_svg('<svg><foreignObject/><rect width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><rect onclick="x()" width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><rect style="fill:red" width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><rect fill="url(file:///etc/passwd)" width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><rect fill="url(data:image/svg+xml,x)" width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><rect fill="url( http://127.0.0.1/x)" width="1" height="1"/></svg>') == ""
    assert R._sanitize_inline_svg('<svg><![CDATA[</svg><img src=x>]]></svg>') == ""
    assert R._sanitize_inline_svg('<svg><!-- </svg><img src=x> --><rect width="1" height="1"/></svg>') == ""
    reserialized = R._sanitize_inline_svg('<svg><path d="M0 0" fill="url(#grad1)"/><text>OK</text></svg>')
    assert reserialized.startswith("<svg") and "url(#grad1)" in reserialized
    # Toàn bộ SVG thật của 114 chuyên khảo phải đi qua an toàn (dropped == 0)
    real_with_svg = [m for m in get_merged_monographs() if m.get("rendered_svg")]
    assert real_with_svg
    dropped = [m["slug"] for m in real_with_svg if not R._sanitize_inline_svg(m["rendered_svg"])]
    assert dropped == [], f"SVG thật bị loại nhầm: {dropped}"

    with pytest.raises(ValueError):
        R._blocked_url_fetcher("https://example.com/evil.css")
    with pytest.raises(ValueError):
        R._blocked_url_fetcher("file:///etc/passwd")

    assert R.render_monograph_pdf("../etc/passwd") is None
    assert R.render_monograph_pdf("khong-ton-tai") is None


def test_render_monograph_pdf_va_debate_graph_fail_closed_va_url_fetcher(
    monkeypatch: pytest.MonkeyPatch,
):
    # 1. Thiếu weasyprint (ImportError / OSError) → RuntimeError
    real_import = builtins.__import__
    for err in (ImportError("no weasyprint"), OSError("missing libpango")):
        R._cached_render_pdf.cache_clear()
        monkeypatch.delitem(sys.modules, "weasyprint", raising=False)

        def _fail_import(name, globals=None, locals=None, fromlist=(), level=0, _err=err):
            if name == "weasyprint":
                raise _err
            return real_import(name, globals, locals, fromlist, level)

        monkeypatch.setattr(builtins, "__import__", _fail_import)
        with pytest.raises(RuntimeError):
            R.render_monograph_pdf("bat-tu-trung-hoa-va-dao-chieu-80")
        monkeypatch.setattr(builtins, "__import__", real_import)

    # 2. Xác nhận _blocked_url_fetcher được truyền thật vào weasyprint.HTML
    captured: dict = {}

    class _FakeHTML:
        def __init__(self, *, string, url_fetcher):
            captured["string"] = string
            captured["url_fetcher"] = url_fetcher

        def write_pdf(self):
            return b"%PDF-1.7\nfake"

    fake_wp = types.SimpleNamespace(HTML=_FakeHTML)
    R._cached_render_pdf.cache_clear()
    monkeypatch.setitem(sys.modules, "weasyprint", fake_wp)
    out = R.render_monograph_pdf("bat-tu-trung-hoa-va-dao-chieu-80")
    assert out is not None and out[0].startswith(b"%PDF-")
    assert captured["url_fetcher"] is R._blocked_url_fetcher

    # 3. Chuyên khảo không phải PUBLIC-DOMAIN → cả render_monograph_pdf lẫn build_debate_graph ném PermissionError
    fake_nc = {
        "slug": "nc-only-demo",
        "school": "bat_tu",
        "title_vi": "Chuyên khảo NC",
        "source_license_spdx": "CC-BY-NC-4.0",
        "discourse_claims": [{"claim_id": "c1", "claim_type": "CLAIM", "statement_vi": "x"}],
        "discourse_edges": [],
    }
    monkeypatch.setattr(R, "get_monograph_detail", lambda s: fake_nc if s == "nc-only-demo" else None)
    with pytest.raises(PermissionError):
        R.render_monograph_pdf("nc-only-demo")
    with pytest.raises(PermissionError):
        R.build_debate_graph("nc-only-demo")
    R._cached_render_pdf.cache_clear()


def test_render_monograph_pdf_disk_cache_hit_invalidation_security_va_eviction(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
):
    cache_dir = tmp_path / "pdf-disk-cache"
    monkeypatch.setenv("YI_WIKI12_PDF_CACHE_DIR", str(cache_dir))
    R._cached_render_pdf.cache_clear()

    slug = "bat-tu-trung-hoa-va-dao-chieu-80"
    sig_v1 = (("pack-a.json", 100, 50),)
    sig_v2 = (("pack-a.json", 200, 50),)
    monkeypatch.setattr(R, "_dir_sig", lambda _dir, _pat: sig_v1)

    render_calls: list[dict] = []

    class _FakeHTML:
        def __init__(self, *, string, url_fetcher):
            render_calls.append({"url_fetcher": url_fetcher, "len": len(string)})

        def write_pdf(self, font_config=None):
            render_calls[-1]["font_config"] = font_config
            return b"%PDF-1.7\nrender-" + str(len(render_calls)).encode()

    fake_wp = types.SimpleNamespace(HTML=_FakeHTML)
    monkeypatch.setitem(sys.modules, "weasyprint", fake_wp)

    # 1. Lần 1 (cold): gọi WeasyPrint, tạo thư mục quyền 0700 và ghi file disk cache
    out1 = R.render_monograph_pdf(slug)
    assert out1 == (b"%PDF-1.7\nrender-1", f"yi-chronos-{slug}.pdf")
    assert len(render_calls) == 1
    assert render_calls[0]["url_fetcher"] is R._blocked_url_fetcher
    assert stat.S_IMODE(os.lstat(cache_dir).st_mode) == 0o700
    cache_file_v1 = cache_dir / R._pdf_cache_filename(slug, sig_v1)
    assert cache_file_v1.is_file()
    assert not list(cache_dir.glob(".tmp-*"))

    # Xóa RAM cache → lần 2 đọc trúng disk cache, KHÔNG gọi lại weasyprint.HTML
    R._cached_render_pdf.cache_clear()
    out2 = R.render_monograph_pdf(slug)
    assert out2 == out1
    assert len(render_calls) == 1

    # 2. Đổi packs_sig tự vô hiệu cache cũ và kết xuất bản mới
    monkeypatch.setattr(R, "_dir_sig", lambda _dir, _pat: sig_v2)
    R._cached_render_pdf.cache_clear()
    out3 = R.render_monograph_pdf(slug)
    assert out3 == (b"%PDF-1.7\nrender-2", f"yi-chronos-{slug}.pdf")
    assert len(render_calls) == 2
    assert (cache_dir / R._pdf_cache_filename(slug, sig_v2)).is_file()

    # 3. Chuyên khảo CC-BY-NC-4.0 bị chặn PermissionError TRƯỚC khi chạm disk cache
    nc_slug = "nc-cached-secret"
    nc_sig = (("nc.json", 1, 1),)
    nc_file = cache_dir / R._pdf_cache_filename(nc_slug, nc_sig)
    nc_file.write_bytes(b"%PDF-1.7\nshould-never-read")
    read_called = False
    real_read = R._read_pdf_disk_cache

    def _spy_read(*args, **kwargs):
        nonlocal read_called
        read_called = True
        return real_read(*args, **kwargs)

    fake_nc = {
        "slug": nc_slug,
        "school": "bat_tu",
        "title_vi": "Chuyên khảo NC",
        "source_license_spdx": "CC-BY-NC-4.0",
    }
    with monkeypatch.context() as mp:
        mp.setattr(R, "_read_pdf_disk_cache", _spy_read)
        mp.setattr(R, "_dir_sig", lambda _dir, _pat: nc_sig)
        mp.setattr(R, "get_monograph_detail", lambda s: fake_nc if s == nc_slug else None)
        R._cached_render_pdf.cache_clear()
        with pytest.raises(PermissionError):
            R.render_monograph_pdf(nc_slug)
    assert read_called is False

    # 4. Symlink tại đường dẫn cache bị bỏ qua an toàn, và symlink tại cache_dir cũng bị bỏ qua
    sym_sig = (("sym.json", 1, 1),)
    outside = tmp_path / "outside.pdf"
    outside.write_bytes(b"%PDF-1.7\noutside-secret")
    sym_target = cache_dir / R._pdf_cache_filename(slug, sym_sig)
    sym_target.symlink_to(outside)
    with monkeypatch.context() as mp:
        mp.setattr(R, "_dir_sig", lambda _dir, _pat: sym_sig)
        before_calls = len(render_calls)
        R._cached_render_pdf.cache_clear()
        out_sym = R.render_monograph_pdf(slug)
    assert out_sym is not None and out_sym[0] != b"%PDF-1.7\noutside-secret"
    assert len(render_calls) == before_calls + 1
    assert not sym_target.is_symlink()

    link_dir = tmp_path / "link-cache-dir"
    link_dir.symlink_to(cache_dir)
    with monkeypatch.context() as mp:
        mp.setenv("YI_WIKI12_PDF_CACHE_DIR", str(link_dir))
        before_link_calls = len(render_calls)
        R._cached_render_pdf.cache_clear()
        out_link_dir = R.render_monograph_pdf(slug)
    assert out_link_dir is not None and out_link_dir[0].startswith(b"%PDF-1.7\nrender-")
    assert len(render_calls) == before_link_calls + 1

    # 5. Lỗi read-only filesystem khi ghi disk cache vẫn trả PDF bình thường
    ro_dir = tmp_path / "ro-cache-dir"

    def _raise_erofs(*_args, **_kwargs):
        raise OSError(errno.EROFS, "Read-only file system")

    with monkeypatch.context() as mp:
        mp.setenv("YI_WIKI12_PDF_CACHE_DIR", str(ro_dir))
        mp.setattr(R, "_dir_sig", lambda _dir, _pat: (("ro.json", 1, 1),))
        mp.setattr(tempfile, "mkstemp", _raise_erofs)
        R._cached_render_pdf.cache_clear()
        out_ro = R.render_monograph_pdf(slug)
    assert out_ro is not None and out_ro[0].startswith(b"%PDF-1.7\nrender-")

    # 6. Sai chủ sở hữu (st_uid != euid) hoặc quyền mở 0o755 không chmod được → bỏ qua disk cache an toàn
    open_dir = tmp_path / "open-cache-dir"
    open_dir.mkdir(mode=0o755)
    os.chmod(open_dir, 0o755)
    assert R._is_safe_cache_dir(open_dir) is False
    with monkeypatch.context() as mp:
        mp.setattr(os, "chmod", _raise_erofs)
        assert R._ensure_pdf_cache_dir(open_dir) is False
    real_lstat = os.lstat

    def _foreign_lstat(path):
        st = real_lstat(path)
        return os.stat_result(
            (st.st_mode, st.st_ino, st.st_dev, st.st_nlink, st.st_uid + 1, st.st_gid, st.st_size, st.st_atime, st.st_mtime, st.st_ctime)
        )

    with monkeypatch.context() as mp:
        mp.setattr(os, "lstat", _foreign_lstat)
        assert R._is_safe_cache_dir(cache_dir) is False
        assert R._ensure_pdf_cache_dir(cache_dir) is False
        assert R._read_pdf_disk_cache(cache_dir, slug, sig_v1) is None

    # 7. Eviction giữ đúng trần MAX_DISK_CACHE_FILES, xóa file cũ nhất theo mtime và giữ nguyên .tmp-*
    evict_dir = tmp_path / "evict-cache-dir"
    evict_dir.mkdir(mode=0o700)
    oldest = evict_dir / "old-1.pdf"
    mid = evict_dir / "old-2.pdf"
    newest = evict_dir / "old-3.pdf"
    inflight_tmp = evict_dir / ".tmp-inflight.pdf"
    inflight_tmp.write_bytes(b"%PDF-1.7\ntmp")
    for idx, fpath in enumerate((oldest, mid, newest), start=1):
        fpath.write_bytes(b"%PDF-1.7\nold")
        os.utime(fpath, (1000 * idx, 1000 * idx))

    with monkeypatch.context() as mp:
        mp.setenv("YI_WIKI12_PDF_CACHE_DIR", str(evict_dir))
        mp.setattr(R, "MAX_DISK_CACHE_FILES", 3)
        mp.setattr(R, "_dir_sig", lambda _dir, _pat: (("evict.json", 4, 4),))
        R._cached_render_pdf.cache_clear()
        out_ev = R.render_monograph_pdf(slug)
    assert out_ev is not None and out_ev[0].startswith(b"%PDF-")
    remaining = sorted(p.name for p in evict_dir.glob("*.pdf") if not p.name.startswith(".tmp-"))
    assert len(remaining) == 3
    assert "old-1.pdf" not in remaining
    assert "old-2.pdf" in remaining
    assert "old-3.pdf" in remaining
    assert R._pdf_cache_filename(slug, (("evict.json", 4, 4),)) in remaining
    assert inflight_tmp.is_file()

    # 8. Eviction theo trần MAX_DISK_CACHE_BYTES + không trừ bộ đếm nếu unlink thất bại OSError
    bytes_dir = tmp_path / "bytes-cache-dir"
    bytes_dir.mkdir(mode=0o700)
    b1 = bytes_dir / "b-1.pdf"
    b2 = bytes_dir / "b-2.pdf"
    b3 = bytes_dir / "b-3.pdf"
    for idx, fpath in enumerate((b1, b2, b3), start=1):
        fpath.write_bytes(b"%PDF-" + b"x" * 95)  # 100 bytes each
        os.utime(fpath, (2000 * idx, 2000 * idx))
    real_unlink = Path.unlink

    def _deny_first(self: Path, missing_ok: bool = False):
        if self.name == "b-1.pdf":
            raise PermissionError("cannot unlink b-1")
        return real_unlink(self, missing_ok=missing_ok)

    with monkeypatch.context() as mp:
        mp.setattr(R, "MAX_DISK_CACHE_FILES", 10)
        mp.setattr(R, "MAX_DISK_CACHE_BYTES", 150)
        mp.setattr(Path, "unlink", _deny_first)
        R._evict_pdf_disk_cache(bytes_dir)
    # b-1 xóa thất bại nên không bị trừ khỏi remaining_bytes → b-2 và b-3 đều bị dọn để thử giảm về <= 150
    assert b1.is_file()
    assert not b2.exists()
    assert not b3.exists()

    # Khóa _PDF_TEMPLATE_VERSION phải nằm trong hash tên tệp cache
    with monkeypatch.context() as mp:
        key_v1 = R._pdf_cache_filename(slug, sig_v1)
        mp.setattr(R, "_PDF_TEMPLATE_VERSION", "v3")
        key_v2 = R._pdf_cache_filename(slug, sig_v1)
    assert key_v1 != key_v2


def test_pdf_font_config_singleton_va_fallback(monkeypatch: pytest.MonkeyPatch):
    # Semaphore render phải tuần tự hóa 1 luồng để bảo vệ singleton FontConfiguration
    assert R._PDF_RENDER_SEMAPHORE.acquire(blocking=False) is True
    try:
        assert R._PDF_RENDER_SEMAPHORE.acquire(blocking=False) is False
    finally:
        R._PDF_RENDER_SEMAPHORE.release()

    created: list[object] = []

    class _FakeFontConfig:
        def __init__(self):
            created.append(self)

    fake_fonts_mod = types.SimpleNamespace(FontConfiguration=_FakeFontConfig)
    fake_text_mod = types.SimpleNamespace(fonts=fake_fonts_mod)
    monkeypatch.setitem(sys.modules, "weasyprint.text", fake_text_mod)
    monkeypatch.setitem(sys.modules, "weasyprint.text.fonts", fake_fonts_mod)
    monkeypatch.setattr(R, "_PDF_FONT_CONFIG", None)

    fc1 = R._get_pdf_font_config()
    fc2 = R._get_pdf_font_config()
    assert fc1 is not None and fc1 is fc2
    assert len(created) == 1

    # Graceful fallback khi write_pdf không nhận tham số font_config
    assert R._write_pdf_supports_font_config(lambda: b"%PDF-") is False
    assert R._write_pdf_supports_font_config(lambda font_config=None: b"%PDF-") is True
    assert R._write_pdf_supports_font_config(lambda **kwargs: b"%PDF-") is True


def test_api_3_endpoints_moi_va_ma_loi(monkeypatch: pytest.MonkeyPatch):
    client = TestClient(app)

    # 1. GET /lexicon/search — chặn biên limit/offset (YICHRONOS-338)
    assert client.get("/api/wiki-12-tang/lexicon/search", params={"q": "dai van", "limit": 999}).status_code == 422
    assert client.get("/api/wiki-12-tang/lexicon/search", params={"q": "dai van", "offset": -3}).status_code == 422
    r_lex = client.get("/api/wiki-12-tang/lexicon/search", params={"q": "dai van", "limit": 100, "offset": 0})
    assert r_lex.status_code == 200
    data_lex = r_lex.json()
    assert data_lex["limit"] == 100
    assert data_lex["offset"] == 0
    assert data_lex["total"] >= 1
    assert data_lex["total_corpus"] >= 400
    assert any(it["han_co"] == "大運" for it in data_lex["items"])
    assert all(it["source_license_spdx"] == "PUBLIC-DOMAIN" for it in data_lex["items"])
    assert client.get("/api/wiki-12-tang/lexicon/search", params={"q": "x" * 121}).status_code == 422

    # 2. GET /monographs/{slug}/debate-graph
    r_dg = client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80/debate-graph")
    assert r_dg.status_code == 200
    dg = r_dg.json()
    assert dg["author_node"]["authors_vi"]
    assert len(dg["claims"]) >= 2
    assert len(dg["edges"]) >= 1
    assert dg["citations"][0]["cts_urn"]
    assert client.get("/api/wiki-12-tang/monographs/khong-ton-tai/debate-graph").status_code == 404
    assert client.get("/api/wiki-12-tang/monographs/..%2Fsecret/debate-graph").status_code == 404

    # 3. GET /monographs/{slug}/export-pdf
    r_pdf = client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80/export-pdf")
    assert r_pdf.status_code == 200
    assert r_pdf.headers["content-type"].startswith("application/pdf")
    assert "yi-chronos-bat-tu-trung-hoa-va-dao-chieu-80.pdf" in r_pdf.headers["content-disposition"]
    assert r_pdf.headers.get("x-content-type-options") == "nosniff"
    assert r_pdf.content.startswith(b"%PDF-")
    assert client.get("/api/wiki-12-tang/monographs/khong-ton-tai/export-pdf").status_code == 404
    assert client.get("/api/wiki-12-tang/monographs/..%2Fsecret/export-pdf").status_code == 404

    # Lỗi runtime thiếu thư viện PDF → 503 không rò chi tiết nội bộ (str(exc))
    def _boom(_slug: str):
        raise RuntimeError("SECRET_INTERNAL_PATH=/etc/foo")

    monkeypatch.setattr("api.wiki_strata12.render_monograph_pdf", _boom)
    r_503 = client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80/export-pdf")
    assert r_503.status_code == 503
    assert "SECRET_INTERNAL_PATH" not in r_503.text

    # Lỗi bản quyền không phải PUBLIC-DOMAIN → 403 cho cả export-pdf lẫn debate-graph
    def _deny(_slug: str):
        raise PermissionError("Không phải PUBLIC-DOMAIN")

    monkeypatch.setattr("api.wiki_strata12.render_monograph_pdf", _deny)
    assert client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80/export-pdf").status_code == 403
    monkeypatch.setattr("api.wiki_strata12.build_debate_graph", _deny)
    assert client.get("/api/wiki-12-tang/monographs/bat-tu-trung-hoa-va-dao-chieu-80/debate-graph").status_code == 403


def test_packs_content_sig_ignores_mtime_reset(tmp_path: Path):
    """Mô phỏng Docker COPY làm đổi mtime_ns: cùng nội dung JSON phải giữ nguyên khóa PDF cache."""
    pack = tmp_path / "pack_demo.json"
    pack.write_text('{"monographs": []}', encoding="utf-8")
    R._packs_content_sig_cached.cache_clear()

    sig1 = R._packs_content_sig_cached(str(tmp_path), R._dir_sig(tmp_path, "*.json"))
    os.utime(pack, (1700000000, 1700000000))
    sig2 = R._packs_content_sig_cached(str(tmp_path), R._dir_sig(tmp_path, "*.json"))
    assert sig1 == sig2
    assert R._pdf_cache_filename("demo", sig1) == R._pdf_cache_filename("demo", sig2)

    pack.write_text('{"monographs": [{"slug": "x"}]}', encoding="utf-8")
    sig3 = R._packs_content_sig_cached(str(tmp_path), R._dir_sig(tmp_path, "*.json"))
    assert sig3 != sig1
    assert R._pdf_cache_filename("demo", sig3) != R._pdf_cache_filename("demo", sig1)


def test_pdf_cache_filename_invalidates_on_renderer_change(monkeypatch):
    sig = (("pack_demo.json", "abc123"),)
    name1 = R._pdf_cache_filename("demo", sig)
    assert len(R._PDF_RENDERER_DIGEST) == 12
    assert name1 == R._pdf_cache_filename("demo", sig)
    assert R._compute_pdf_renderer_digest() == R._PDF_RENDERER_DIGEST
    monkeypatch.setattr(R, "_PDF_RENDERER_DIGEST", "deadbeef0000")
    name2 = R._pdf_cache_filename("demo", sig)
    assert name2 != name1


def test_monograph_html_cleans_svg_when_et_namespace_cleared(monkeypatch):
    import xml.etree.ElementTree as ET

    mono = R.get_monograph_detail("tu-vi-khong-vong-hai-chieu-tuan-triet")
    assert mono is not None
    monkeypatch.delitem(ET._namespace_map, R._SVG_NS_URI, raising=False)
    html = R._build_monograph_html(mono, R._build_debate_graph_from_mono(mono))
    assert "CONTAINER_BOUNDARY" not in html
    assert "0-LLM SVG" not in html


def test_render_monograph_pdf_restores_svg_namespace(monkeypatch, tmp_path):
    import xml.etree.ElementTree as ET

    cache_dir = tmp_path / "pdf_cache"
    monkeypatch.setenv("YI_WIKI12_PDF_CACHE_DIR", str(cache_dir))
    R._cached_render_pdf.cache_clear()

    # 1) Cold render sau khi ET._namespace_map bị xóa (giống trạng thái sau WeasyPrint import)
    monkeypatch.delitem(ET._namespace_map, R._SVG_NS_URI, raising=False)
    rendered_cold = R.render_monograph_pdf("bat-tu-trung-hoa-va-dao-chieu-80")
    assert rendered_cold is not None
    assert ET._namespace_map.get(R._SVG_NS_URI) == ""
    svg = R._sanitize_inline_svg(f'<svg xmlns="{R._SVG_NS_URI}" viewBox="0 0 10 10"><rect width="10" height="10"/></svg>')
    assert svg.startswith("<svg") and "<ns0:" not in svg

    # 2) Warm disk-cache hit sau khi module khác làm bẩn lại ET._namespace_map
    R._cached_render_pdf.cache_clear()
    monkeypatch.delitem(ET._namespace_map, R._SVG_NS_URI, raising=False)
    rendered_warm = R.render_monograph_pdf("bat-tu-trung-hoa-va-dao-chieu-80")
    assert rendered_warm is not None
    assert ET._namespace_map.get(R._SVG_NS_URI) == ""
    R._cached_render_pdf.cache_clear()
