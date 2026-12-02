"""Celery entrypoint.

The API defaults to PCS_QUEUE=inline and finishes the job in the request.
With Redis and PCS_QUEUE=celery, run:

    celery -A app.worker.celery_app worker --loglevel=info
"""

from __future__ import annotations

from app.config import load_settings
from app.pharma.catalog import DRUGS, PARAMETER_HASH, SNAPSHOT_ID
from app.pharma.fit import score_fit
from app.pharma.simulate import evaluate

settings = load_settings()
celery_app = None

if settings.redis_url and settings.pcs_queue == "celery":
    from celery import Celery

    celery_app = Celery("pharmacytosim", broker=settings.redis_url, backend=settings.redis_url)
    celery_app.conf.update(task_ignore_result=False, task_serializer="json", accept_content=["json"])


def screen(payload: dict) -> dict:
    validation = evaluate(payload, DRUGS, snapshot_id=SNAPSHOT_ID, parameter_hash=PARAMETER_HASH)
    fit = score_fit(payload)
    return {"validation": validation, "fit": fit}


if celery_app is not None:

    @celery_app.task(name="pharmacytosim.evaluate")
    def evaluate_task(payload: dict) -> dict:
        return screen(payload)
