"""Bản kê đường dẫn API — mất nguyên một router, hoặc mất hàng loạt endpoint, phải làm đỏ cổng kiểm tra.

Thay cho phép đếm `len(app.routes) >= 450` từng đặt trong CI. Con số đó KHÔNG dùng được:
từ FastAPI 0.137 mỗi `include_router` chỉ còn là MỘT nút trong `app.routes` (bản 0.136 trải
phẳng từng route), nên cùng một bộ mã cho 526 trên máy dev (0.136.1) và 348 trên máy chủ thật
(0.137.1) — đo 2026-12-04. Số đường dẫn trong OpenAPI thì giống nhau ở cả hai bản (485), và
việc đối chiếu từng router với OpenAPI thì không cần con số nào cả.

Bản kê từng endpoint nằm ở tests/api_route_inventory.txt (mỗi dòng: `PHƯƠNG-THỨC /đường-dẫn`).
Thêm hoặc bỏ endpoint CÓ CHỦ ĐÍCH thì ghi lại bản kê rồi commit cùng thay đổi:

    YI_UPDATE_ROUTE_INVENTORY=1 .venv/bin/python3 -m pytest tests/test_route_inventory.py -q
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.routing import APIRoute

import api.admin
import api.atomization
import api.auth
import api.buoc_di
import api.cross_paradigm
import api.gio_sinh
import api.hoang_cuc
import api.sync
import api.thiet_ban
import api.topup
import api.tu_vi_3layer
import api.tu_vi_routes
import api.wiki_strata12
import api.phong_thuy_routes
import api.nhan_tuong_routes
import api.thiet_ban_tam_thuc_routes
import api.bat_tu_holistic
import api.trang_hoi_tu_routes
from api.main import app

# Mọi router mà api/main.py gắn bằng `app.include_router(...)`.
_ROUTERS = {
    "admin": api.admin.router,
    "atomization": api.atomization.router,
    "auth": api.auth.router,
    "bat_tu_holistic": api.bat_tu_holistic.router,
    "buoc_di": api.buoc_di.router,
    "gio_sinh": api.gio_sinh.router,
    "cross_paradigm": api.cross_paradigm.router,
    "hoang_cuc": api.hoang_cuc.router,
    "nhan_tuong_routes": api.nhan_tuong_routes.router,
    "phong_thuy_routes": api.phong_thuy_routes.router,
    "sync": api.sync.router,
    "thiet_ban": api.thiet_ban.router,
    "thiet_ban_tam_thuc_routes": api.thiet_ban_tam_thuc_routes.router,
    "topup": api.topup.router,
    "trang_hoi_tu_routes": api.trang_hoi_tu_routes.router,
    "tu_vi_3layer": api.tu_vi_3layer.router,
    "tu_vi_routes": api.tu_vi_routes.router,
    "wiki_strata12": api.wiki_strata12.router,
}

_INVENTORY = Path(__file__).with_name("api_route_inventory.txt")
_HTTP_METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}
_UPDATE_HINT = (
    "Nếu là thay đổi CÓ CHỦ ĐÍCH, ghi lại bản kê rồi commit cùng thay đổi:\n"
    "    YI_UPDATE_ROUTE_INVENTORY=1 .venv/bin/python3 -m pytest tests/test_route_inventory.py -q"
)


@pytest.fixture(scope="module")
def api_paths() -> dict:
    return app.openapi()["paths"]


def _served(api_paths: dict) -> set[str]:
    return {
        f"{method.upper()} {path}"
        for path, operations in api_paths.items()
        for method in operations
        if method in _HTTP_METHODS
    }


def _listed() -> set[str]:
    lines = (line.strip() for line in _INVENTORY.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line and not line.startswith("#")}


@pytest.fixture(scope="module")
def inventory(api_paths) -> tuple[set[str], set[str]]:
    """(endpoint app đang phục vụ, endpoint ghi trong bản kê)."""
    served = _served(api_paths)
    if os.environ.get("YI_UPDATE_ROUTE_INVENTORY") == "1":
        if os.environ.get("CI") == "true":
            pytest.fail("không ghi lại bản kê trên CI — bản kê phải được commit từ máy người sửa")
        _INVENTORY.write_text(
            "# Bản kê endpoint của API — do tests/test_route_inventory.py ghi, đừng sửa tay.\n"
            "# Ghi lại: YI_UPDATE_ROUTE_INVENTORY=1 .venv/bin/python3 -m pytest tests/test_route_inventory.py -q\n"
            + "".join(f"{line}\n" for line in sorted(served, key=lambda item: item.split(" ", 1)[::-1])),
            encoding="utf-8",
        )
    return served, _listed()


def test_no_endpoint_was_lost(inventory):
    """Mất dù chỉ MỘT endpoint là đỏ — kể cả khi có endpoint mới bù vào cho đủ số."""
    served, listed = inventory
    lost = sorted(listed - served)
    assert not lost, (
        f"{len(lost)} endpoint có trong bản kê nhưng app không còn phục vụ:\n  "
        + "\n  ".join(lost[:40]) + f"\n{_UPDATE_HINT}"
    )


def test_every_endpoint_is_listed(inventory):
    """Endpoint mới phải vào bản kê ngay — không thì lần sau nó biến mất sẽ không ai hay."""
    served, listed = inventory
    unlisted = sorted(served - listed)
    assert not unlisted, (
        f"{len(unlisted)} endpoint mới chưa có trong bản kê:\n  "
        + "\n  ".join(unlisted[:40]) + f"\n{_UPDATE_HINT}"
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
    # cho phép thụt dòng (router gắn bên trong một khối `if`/`try` vẫn là gắn thật)
    mounted = re.findall(r"^[ \t]*app\.include_router\((\w+)", source, flags=re.MULTILINE)
    assert len(mounted) == len(_ROUTERS), (
        f"api/main.py gắn {len(mounted)} router ({mounted}) nhưng test đang kê {len(_ROUTERS)}"
    )
