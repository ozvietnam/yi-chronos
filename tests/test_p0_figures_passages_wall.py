# -*- coding: utf-8 -*-
"""Khóa hồi quy P0: /figures, /api/yi-wiki/figures, /api/yi-wiki/passages, /api/yi-wiki/authors/{id}."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as main_mod
from api.main import app

client = TestClient(app)


def test_figures_route_blocks_traversal_non_images_and_non_public_corpora(tmp_path: Path) -> None:
    root = tmp_path / "yi_restored"
    pub_dir = root / "thieu-khang-tiet-tq" / "figures"
    priv_dir = root / "internal-book" / "figures"
    pub_dir.mkdir(parents=True)
    priv_dir.mkdir(parents=True)
    (pub_dir / "ha_do.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (pub_dir / "secret.md").write_text("INTERNAL_MD", encoding="utf-8")
    (pub_dir / "ok.svg").write_text("<svg><script>alert(1)</script></svg>", encoding="utf-8")
    (pub_dir / ".hidden.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (priv_dir / "fig1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (priv_dir / "raw.txt").write_text("RAW_OCR_SECRET", encoding="utf-8")
    (tmp_path / "outside.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (pub_dir / "sym.png").symlink_to(tmp_path / "outside.png")
    (pub_dir / "cross_corpus.png").symlink_to(priv_dir / "fig1.png")
    (pub_dir / "to_txt.png").symlink_to(priv_dir / "raw.txt")

    with patch.object(main_mod, "_YI_ROOT", tmp_path), patch.object(main_mod, "_FIGURES_ROOT", root):
        with patch("api.auth.get_current_user", return_value=None):
            assert client.get("/figures/thieu-khang-tiet-tq/figures/ha_do.png").status_code == 200
            assert client.get("/figures/thieu-khang-tiet-tq/figures/ha_do.png").headers.get("x-content-type-options") == "nosniff"
            assert client.get("/figures/thieu-khang-tiet-tq/figures/secret.md").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/ok.svg").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/.hidden.png").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/sym.png").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/cross_corpus.png").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/to_txt.png").status_code == 404
            assert client.get("/figures/thieu-khang-tiet-tq/figures/..%2F..%2Foutside.png").status_code == 404
            r_403_fig = client.get("/figures/internal-book/figures/fig1.png")
            assert r_403_fig.status_code == 403
            assert "Cookie" in r_403_fig.headers.get("vary", "")
            assert r_403_fig.headers.get("cache-control") == "private, no-store"
            r_pub_list = client.get("/api/yi-wiki/figures?corpus_id=thieu-khang-tiet-tq")
            assert r_pub_list.status_code == 200
            assert [x["filename"] for x in r_pub_list.json()["figures"]] == ["ha_do.png"]
            r_403_list = client.get("/api/yi-wiki/figures?corpus_id=internal-book")
            assert r_403_list.status_code == 403
            assert "Cookie" in r_403_list.headers.get("vary", "")
            assert r_403_list.headers.get("cache-control") == "private, no-store"
            assert client.get("/api/yi-wiki/figures?corpus_id=bad..id").status_code == 400

        with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
            assert client.get("/figures/internal-book/figures/fig1.png").status_code == 403
            assert client.get("/api/yi-wiki/figures?corpus_id=internal-book").status_code == 403

        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            r_priv = client.get("/figures/internal-book/figures/fig1.png")
            assert r_priv.status_code == 200
            assert r_priv.headers.get("cache-control") == "private, no-store"
            r_list = client.get("/api/yi-wiki/figures?corpus_id=internal-book")
            assert r_list.status_code == 200
            assert r_list.json()["count"] == 1
            assert r_list.headers.get("cache-control") == "private, no-store"


def test_wiki_passages_and_author_passages_owner_only_fail_closed() -> None:
    calls = {"passages": 0}

    def fake_passages(**_kw):
        calls["passages"] += 1
        return [{"corpus_id": "du-doan-tu-tru-thieu-vy-hoa", "topic": "Tr.1", "raw_text": "NON_PD_SECRET"}]

    fake_author = SimpleNamespace(
        author_id=1, name_vi="A", name_zh="甲", tier_in_lineage=1, era="X",
        birth_year=None, death_year=None, worldview_school="", bio_summary="",
        foundational_axioms="[]", hermeneutic_style="",
    )
    fake_store = SimpleNamespace(
        list_passages=fake_passages,
        get_author=lambda _id: fake_author,
        list_works=lambda _id: [],
        list_methods=lambda _id: [],
    )
    with patch("engine.yi_wiki.get_store", return_value=fake_store):
        for auth_ctx in (
            patch("api.auth.get_current_user", return_value=None),
            patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}),
            patch("api.auth.get_current_user", side_effect=RuntimeError("auth down")),
        ):
            with auth_ctx:
                rp = client.get("/api/yi-wiki/passages")
                ra = client.get("/api/yi-wiki/authors/1")
            assert rp.status_code == 200 and rp.json()["passages"] == []
            assert ra.status_code == 200 and ra.json()["passages"] == []
            assert "NON_PD_SECRET" not in rp.text and "NON_PD_SECRET" not in ra.text
            assert calls["passages"] == 0
            assert "Cookie" in rp.headers.get("vary", "") and "Cookie" in ra.headers.get("vary", "")

        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            rp_o = client.get("/api/yi-wiki/passages")
            ra_o = client.get("/api/yi-wiki/authors/1")
        assert rp_o.status_code == 200 and len(rp_o.json()["passages"]) == 1
        assert ra_o.status_code == 200 and len(ra_o.json()["passages"]) == 1
        assert rp_o.headers.get("cache-control") == "private, no-store"
        assert ra_o.headers.get("cache-control") == "private, no-store"
