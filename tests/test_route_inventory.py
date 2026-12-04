"""Bản kê đường dẫn API — mất nguyên một router, hoặc mất hàng loạt endpoint, phải làm đỏ cổng kiểm tra.

Thay cho phép đếm `len(app.routes) >= 450` từng đặt trong CI. Con số đó KHÔNG dùng được:
từ FastAPI 0.137 mỗi `include_router` chỉ còn là MỘT nút trong `app.routes` (bản 0.136 trải
phẳng từng route), nên cùng một bộ mã cho 526 trên máy dev (0.136.1) và 348 trên máy chủ thật
(0.137.1) — đo 2026-12-04. Số đường dẫn trong OpenAPI thì giống nhau ở cả hai bản (485), và
việc đối chiếu từng router với OpenAPI thì không cần con số nào cả.
"""
from __future__ import annotations

import pytest
from fastapi.routing import APIRoute

import api.admin
import api.atomization
import api.auth
import api.cross_paradigm
import api.hoang_cuc
import api.sync
import api.thiet_ban
import api.tu_vi_3layer
import api.tu_vi_routes
from api.main import app

# Mọi router mà api/main.py gắn bằng `app.include_router(...)`.
_ROUTERS = {
    "admin": api.admin.router,
    "atomization": api.atomization.router,
    "auth": api.auth.router,
    "cross_paradigm": api.cross_paradigm.router,
    "hoang_cuc": api.hoang_cuc.router,
    "sync": api.sync.router,
    "thiet_ban": api.thiet_ban.router,
    "tu_vi_3layer": api.tu_vi_3layer.router,
    "tu_vi_routes": api.tu_vi_routes.router,
}

# Sàn cho tổng số đường dẫn (hiện 485). Cố ý bỏ hơn chục endpoint thì hạ con số này trong
# cùng commit — để lần mất endpoint NGOÀI ý muốn không lọt qua.
_MIN_API_PATHS = 470


@pytest.fixture(scope="module")
def api_paths() -> dict:
    return app.openapi()["paths"]


def test_api_did_not_lose_a_chunk_of_its_endpoints(api_paths):
    assert len(api_paths) >= _MIN_API_PATHS, (
        f"OpenAPI chỉ còn {len(api_paths)} đường dẫn (sàn {_MIN_API_PATHS}) — mất router hoặc một loạt endpoint?"
    )


@pytest.mark.parametrize("name", sorted(_ROUTERS))
def test_every_route_of_each_router_is_served(api_paths, name):
    own = {
        route.path
        for route in _ROUTERS[name].routes
        if isinstance(route, APIRoute) and route.include_in_schema
    }
    assert own, f"router {name} không còn route nào"
    missing = sorted(own - set(api_paths))
    assert not missing, f"router {name} chưa được gắn vào app (thiếu {len(missing)} đường dẫn, vd {missing[:3]})"


def test_the_router_list_above_matches_what_main_mounts():
    """Thêm router mới vào api/main.py mà quên thêm vào `_ROUTERS` thì test này nhắc."""
    import re
    from pathlib import Path

    source = Path(api.main.__file__).read_text(encoding="utf-8")
    mounted = re.findall(r"^app\.include_router\((\w+)", source, flags=re.MULTILINE)
    assert len(mounted) == len(_ROUTERS), (
        f"api/main.py gắn {len(mounted)} router ({mounted}) nhưng test đang kê {len(_ROUTERS)}"
    )
