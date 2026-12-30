"""Khóa sửa đường dẫn `engine/tu_vi/concept_dict.py` (Đợt 35).

Trước Đợt 35, `DICT_PATH` gán cứng đường dẫn cá nhân `/Users/...`, khiến trên máy chủ
triển khai (Docker) `load_concepts()` luôn trả `{}` dù `Dockerfile` đã chép tệp vào
`embedded_data/yi_publishing/q1_tuvi/master/concepts_index.json`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import concept_dict


def test_concept_dict_has_no_hardcoded_user_path_and_loads_real_data() -> None:
    src = Path(concept_dict.__file__).read_text(encoding="utf-8")
    assert "/Users/" not in src
    concept_dict.load_concepts.cache_clear()
    data = concept_dict.load_concepts()
    assert len(data) >= 300, f"Expected >= 300 concepts, got {len(data)}"
    assert concept_dict.lookup("Tử Vi") is not None


def test_concept_dict_prefers_embedded_data_over_mounted_data(tmp_path: Path, monkeypatch) -> None:
    rel = Path("yi_publishing") / "q1_tuvi" / "master"
    emb = tmp_path / "embedded_data" / rel
    mnt = tmp_path / "data" / rel
    emb.mkdir(parents=True)
    mnt.mkdir(parents=True)
    (emb / "concepts_index.json").write_text(
        json.dumps({"SaoThử": {"term": "SaoThử", "source": "embedded"}}), encoding="utf-8",
    )
    (mnt / "concepts_index.json").write_text(
        json.dumps({"SaoThử": {"term": "SaoThử", "source": "data"}}), encoding="utf-8",
    )
    monkeypatch.setattr(concept_dict, "PROJECT_ROOT", tmp_path)
    concept_dict.load_concepts.cache_clear()
    try:
        hit = concept_dict.lookup("SaoThử")
        assert hit is not None and hit["source"] == "embedded"
    finally:
        concept_dict.load_concepts.cache_clear()
