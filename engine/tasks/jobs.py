"""P0-3 — task found, đúng tên/queue. Logic nghiệp vụ thật đến ở các issue sau:
  - yi.deepread.*  → H5 (#38, yi-chronos)
  - yi.hermes.*    → H6 (#39)
  - yi.digest.*    → H7 (#40)
  - yi.compat.*    → cụm D precompute (gieo duyên)

P0-3 chỉ dựng ỐNG (plumbing): app + routing + beat + task mẫu chạy được. Mỗi task
nghiệp vụ là wrapper mỏng sẽ gọi engine tương ứng khi triển khai.
"""
from __future__ import annotations

import logging

from engine.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="yi.ping")
def ping(echo: str = "pong") -> dict:
    """Health task — kiểm tra worker + broker chạy."""
    return {"ok": True, "echo": echo}


@celery_app.task(name="yi.digest.weekly_tick", bind=True, max_retries=3)
def weekly_digest_tick(self) -> dict:
    """H7 (#40) — digest tuần cho user gói: tổng hợp hoạt động 7 ngày → lưu (AppChat
    đẩy FCM). Không gọi LLM (rẻ). Chạy Beat thứ Hai 06:00."""
    from engine.digest import run_weekly_digest_all
    return {"status": "ok", **run_weekly_digest_all()}


@celery_app.task(name="yi.compat.nightly_precompute", bind=True, max_retries=3)
def nightly_compat_precompute(self) -> dict:
    """Cụm D — precompute yiMatches cho user active. P0-3: no-op."""
    logger.info("nightly_compat_precompute: plumbing only (cụm D chưa triển khai)")
    return {"status": "noop", "stage": "P0-3 plumbing"}


@celery_app.task(name="yi.deepread.run", bind=True, max_retries=0,
                 acks_late=False, queue="q_deepread")
def deepread_run(self, *, firebase_uid: str = "", person_key: str = "self",
                 user_id: int | None = None, force: bool = False) -> dict:
    """H5 (#38) — luận sâu DeepSeek async. Gọi orchestration (gating + ngân sách +
    sinh + lưu lịch sử + consume). Heavy LLM → chạy ở worker q_deepread.
    AppChat truyền firebase_uid; web (login) truyền user_id trực tiếp.

    AT-MOST-ONCE (acks_late=False + max_retries=0): orchestration KHÔNG idempotent
    (mỗi lần chạy = 1 lần gọi LLM tốn tiền + 1 lần trừ lượt). Nếu worker crash giữa
    chừng → job mất, KHÔNG redeliver → tránh double-charge. User gọi lại nếu cần."""
    from engine.deep_reading import run_deep_reading
    return run_deep_reading(firebase_uid, person_key, user_id=user_id, force=force)


@celery_app.task(name="yi.deepread.phe_menh_sau", max_retries=0, acks_late=False, ignore_result=True, queue="q_deepread")
def phe_menh_sau_run(*, viec: str, uid: int) -> None:
    """Bài đọc sâu 10 phần, 99 xu (ADR-0024). Kết quả nằm ở phiếu và chỗ lưu bài, không nằm trong hàng đợi. Nhiều nhất một lần."""
    from engine.tu_vi.doc_sau_nen import chay
    chay(viec, uid)


@celery_app.task(name="yi.hermes.council_run", bind=True, max_retries=0,
                 acks_late=False, queue="q_hermes")
def hermes_council_run(self, *, firebase_uid: str = "", question: str,
                       person_key: str = "self", user_id: int | None = None,
                       explicit_agents: list | None = None, luc_hoi: str | None = None) -> dict:
    """H6.0 — Hội Đồng Hermes async. Orchestration: scope guard → gate → ngân sách →
    council → post-filter → lưu → consume. AT-MOST-ONCE như deepread (không idempotent).
    user_id + explicit_agents: cho WEB (login session, user CHỌN sage) — app dùng firebase_uid."""
    from engine.hermes_service import run_council
    return run_council(firebase_uid, question, person_key,
                       user_id=user_id, explicit_agents=explicit_agents, luc_hoi=luc_hoi)


@celery_app.task(name="yi.hermes.quick_run", bind=True, max_retries=0,
                 acks_late=False, queue="q_hermes")
def hermes_quick_run(self, *, firebase_uid: str, question: str,
                     person_key: str = "self") -> dict:
    """H6.0 — trả lời nhanh 1-sage (everyday, rẻ). At-most-once như council."""
    from engine.hermes_service import run_quick
    return run_quick(firebase_uid, question, person_key)
