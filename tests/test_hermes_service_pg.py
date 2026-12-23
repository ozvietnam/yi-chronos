"""Phần của test_hermes_service cần máy PostgreSQL (đặt YI_TEST_PG_DSN). Tách riêng để tệp kia vào được cổng: cổng cấm test bị bỏ qua."""
import pytest
from test_hermes_service import BACKENDS, PG_DSN, _seed

import engine.db as db
import engine.hermes_service as hs


@pytest.mark.skipif("pg" not in BACKENDS, reason="cần PG (memory tables qua schema.sql)")
def test_user_context_isolated_pg():
    """Ký ức riêng + KHÔNG lẫn data người khác — kiểm trên PG (driver prod)."""
    import os
    os.environ["DATABASE_URL"] = PG_DSN
    db.get_engine.cache_clear()
    with db.get_engine().begin() as c:
        c.exec_driver_sql("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        db.apply_schema(c)
    from engine.yi_hermes import memory
    a = _seed("uid_A"); b = _seed("uid_B")
    memory.add_fact(user_id=str(a), fact="Chuyển việc năm 2019", category="event")
    memory.add_fact(user_id=str(b), fact="Thích hội hoạ trừu tượng", category="preference")
    person = {"birth_datetime_local": "1990-01-01T01:00:00", "gender": "nam"}
    ctx_a = hs.build_user_context(a, person, query_hint="sự nghiệp")
    assert "Chuyển việc năm 2019" in ctx_a          # biết bối cảnh chính A
    assert "hội hoạ" not in ctx_a                   # KHÔNG rò data của B
    db.get_engine.cache_clear()
