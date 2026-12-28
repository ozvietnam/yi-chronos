"""YI-Wiki — Master-Apprentice Digital Twin of Thiệu Khang Tiết.

Design source of truth: docs/design/wiki-master-apprentice.md
Schema reference: §5 (Layer 3: PASSAGE + METHOD + CASE STUDY)

Modules:
- models      dataclasses (Author, Passage, Method, CaseStudy, Prediction, ConceptIndex)
- store       SQLite CRUD
- seed_master seed Thiệu Khang Tiết + Tier-1 consultant Lý Chi Tài
"""
from engine.yi_wiki.models import (
    Author,
    Passage,
    Method,
    CaseStudy,
    Prediction,
    ConceptIndex,
)
from engine.yi_wiki.store import WikiStore, get_store
from engine.yi_wiki.strata12 import (
    COSMOLOGY_ROOT_SEEDS,
    SCHOOL_PROJECTION_REGISTRY,
    TWELVE_REFERENCE_ANGLES,
    evaluate_rule_ast,
    init_strata12_schema,
    is_commercial_clean_license,
    load_published_rule_cards,
    project_root_relation,
    render_image_schema_svg,
    route_progressive_reading,
    seed_cosmology_roots,
    verify_monotonic_ratchet,
)
from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
from engine.yi_wiki.strata12_seeds import (
    GOLDEN_MONOGRAPHS,
    GOLDEN_RULE_CARDS,
    seed_golden_pilot,
)

__all__ = [
    "Author",
    "Passage",
    "Method",
    "CaseStudy",
    "Prediction",
    "ConceptIndex",
    "WikiStore",
    "get_store",
    "COSMOLOGY_ROOT_SEEDS",
    "SCHOOL_PROJECTION_REGISTRY",
    "TWELVE_REFERENCE_ANGLES",
    "GOLDEN_MONOGRAPHS",
    "GOLDEN_RULE_CARDS",
    "evaluate_rule_ast",
    "init_strata12_schema",
    "is_commercial_clean_license",
    "load_published_rule_cards",
    "project_root_relation",
    "render_image_schema_svg",
    "route_progressive_reading",
    "seed_cosmology_roots",
    "seed_golden_pilot",
    "verify_monotonic_ratchet",
    "build_strata12_grounding_block",
]
