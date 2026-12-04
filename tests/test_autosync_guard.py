"""Lớp chặn cuối của auto-sync: tệp MỚI có tên nhạy cảm thì không được tự commit + đẩy lên.

Kho là kho CÔNG KHAI và daemon auto-sync chạy `git add -A` rồi đẩy thẳng lên main. Sự cố 27/05:
một lần nới .gitignore làm 5.221 tệp (có tệp chứa khoá API) lên GitHub trong vài phút. Lớp chặn là
hai mẫu `grep -iE` trong scripts/deploy/auto-sync.sh; gõ sai một ký tự là nó lặng lẽ thôi chặn,
nên test này đọc đúng hai mẫu đó ra và thử bằng chính `grep`.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "deploy" / "auto-sync.sh"
_SOURCE = _SCRIPT.read_text(encoding="utf-8")


def _pattern(name: str) -> str:
    found = re.findall(rf"^{name}='([^'\n]+)'$", _SOURCE, flags=re.MULTILINE)
    assert len(found) == 1, f"không tìm thấy đúng một dòng {name}='...' trong {_SCRIPT.name}"
    return found[0]


def _blocked(paths: list[str]) -> set[str]:
    """Đúng phép lọc của daemon: khớp mẫu chặn, rồi bỏ những tên khớp mẫu cho-qua."""
    hits = subprocess.run(
        ["grep", "-iE", _pattern("AUTO_SYNC_BLOCK_RE")], input="\n".join(paths) + "\n", capture_output=True, text=True
    )
    assert hits.returncode in (0, 1), hits.stderr
    kept = subprocess.run(
        ["grep", "-ivE", _pattern("AUTO_SYNC_ALLOW_RE")], input=hits.stdout, capture_output=True, text=True
    )
    assert kept.returncode in (0, 1), kept.stderr
    return set(kept.stdout.split("\n")) - {""}


_MUST_BLOCK = [
    # khoá, chứng thư, tệp đăng nhập
    "server.pem", "deploy/tls.key", "certs/site.p12", "certs/site.pfx", "android/app.keystore", "app.jks",
    "id_rsa", "id_rsa.pub", ".ssh/id_ed25519", "id_dsa", "id_ecdsa", ".htpasswd", ".netrc",
    "data/hermes_yi/profiles/arbiter/auth.json", "auth.json",
    "config/secrets.json", "my-secret.yaml", "client_secret.yml", "secret.txt", "app-secret.env",
    "gcp-credentials.json", "credential.yaml", "access_token.json", "refresh-token.txt",
    "data/ai_keys.json", "service-keys.json", "api_key.json", "data/sub/keys.json", "keys.json",
    # cơ sở dữ liệu và bản kết xuất
    "foo.db", "data/kanban.db", "data/foo/bar.db", "data/x.sqlite3", "dump.sqlite", "wiki.SQLITE3",
    "data/a.db-wal", "data/a.db-shm", "data/a.sqlite3-wal", "data/a.sqlite3-journal",
    "prod.dump", "backups/users.dump", "backup.sql", "data/full_dump_2026.sql", "db/prod-backup.sql",
    "all.sql.gz", "data/wiki.sql.gz",
    # biến môi trường
    ".env", ".env.production", ".env.local", "client/webapp/.env.staging", "deploy/.env",
    # tệp nén ở gốc repo
    "secrets.zip", "backup.tar", "site.tar.gz", "export.tgz", "all.7z", "old.rar",
]

_MUST_PASS = [
    "api/auth.py", "api/service_auth.py", "engine/token_utils.py", "core/secrets_manager.py",
    "engine/keys.py", "docs/tokens.md", "tests/test_auth_hardening.py", "tests/test_autosync_guard.py",
    ".env.example", "client/webapp/.env.example", ".env.sample", ".env.template",
    "db/postgres/schema.sql", "engine/atomization/schema.sql", "engine/atomization/schema_tabular.sql",
    "docs/archive/slides.zip", "client/webapp/public/fonts.tar.gz",
    "client/webapp/src/components/EnvPanel.vue", "data/tu_vi/cach_cuc.json", "tests/api_route_inventory.txt",
    "engine/db/__init__.py", "docs/db.md", "scripts/dump_wiki.py", "docs/design/backup-plan.md",
    ".github/workflows/deploy.yml", "client/webapp/package.json", "requirements.lock",
]


def test_sensitive_new_files_are_blocked():
    missed = sorted(set(_MUST_BLOCK) - _blocked(_MUST_BLOCK))
    assert not missed, f"auto-sync sẽ tự commit + đẩy những tệp này lên kho công khai: {missed}"


def test_ordinary_source_files_are_not_blocked():
    """Chặn nhầm tệp thường thì daemon dừng hẳn mỗi lần lưu — và người ta sẽ tắt luôn lớp chặn."""
    wrongly = sorted(_blocked(_MUST_PASS))
    assert not wrongly, f"auto-sync chặn nhầm tệp thường: {wrongly}"


def test_the_daemon_actually_applies_both_patterns():
    """Hai mẫu phải được dùng ở đúng chỗ lọc tệp MỚI — có biến mà không ai gọi thì bằng không."""
    filter_lines = [line for line in _SOURCE.splitlines() if "_secret_hits=$(" in line]
    assert len(filter_lines) == 1
    line = filter_lines[0]
    assert "--diff-filter=A" in line
    assert 'grep -iE "$AUTO_SYNC_BLOCK_RE"' in line and 'grep -ivE "$AUTO_SYNC_ALLOW_RE"' in line
    after = _SOURCE.split(line, 1)[1]
    abort = after.split('if [ -n "$_secret_hits" ]; then', 1)[1].split("\n  fi", 1)[0]
    assert "git reset -q" in abort and "return 1" in abort      # bỏ khỏi vùng chờ và KHÔNG commit
    assert after.index("return 1") < after.index("git commit")


def _ignored_by_this_repo(name: str) -> bool:
    """Hỏi git xem .gitignore CỦA KHO có chặn tên này không (không tính ignore toàn cục của máy)."""
    root = _SCRIPT.parents[2]
    inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True, text=True)
    if inside.returncode != 0:
        pytest.skip("thư mục này không phải kho git (bản xuất mã nguồn) — không hỏi được git check-ignore")
    result = subprocess.run(
        ["git", "-c", "core.excludesFile=/dev/null", "check-ignore", "-q", "--no-index", name], cwd=root
    )
    assert result.returncode in (0, 1), f"git check-ignore lỗi ({result.returncode}) với {name}"
    return result.returncode == 0


@pytest.mark.parametrize(
    "name",
    ["foo.db", "data/x/kanban.db", "dump.sqlite", "prod.dump", "backup.sql", "data/full_dump_2026.sql",
     "all.sql.gz", ".env.production", "client/webapp/.env.staging", "secrets.zip", "export.tgz",
     "data/sub/keys.json"],
)
def test_gitignore_blocks_the_same_kinds_of_files(name):
    """Tầng 1: cùng những loại tệp đó phải bị .gitignore chặn sẵn (để `git add -A` không nhặt)."""
    assert _ignored_by_this_repo(name), f".gitignore không chặn {name}"


@pytest.mark.parametrize(
    "name",
    [".env.example", "client/webapp/.env.example", "db/postgres/schema.sql", "engine/atomization/schema.sql",
     "docs/archive/slides.zip"],
)
def test_gitignore_keeps_the_tracked_templates(name):
    assert not _ignored_by_this_repo(name), f".gitignore chặn nhầm {name}"
