from __future__ import annotations

import logging
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import uuid4

logger = logging.getLogger(__name__)


@dataclass
class TraceRecorder:
    runs: list[dict] = field(default_factory=list)
    langsmith_client: object | None = None
    project_name: str | None = None

    def start_run(
        self,
        name: str,
        metadata: dict,
        *,
        inputs: dict | None = None,
        run_type: str = "chain",
    ) -> dict:
        run = {
            "id": str(uuid4()),
            "name": name,
            "metadata": metadata,
            "inputs": inputs or {},
            "run_type": run_type,
        }
        self.runs.append(run)
        if self.langsmith_client is not None and self.project_name is not None:
            try:
                self.langsmith_client.create_run(
                    id=run["id"],
                    name=name,
                    run_type=run_type,
                    inputs=run["inputs"],
                    project_name=self.project_name,
                    start_time=datetime.now(UTC),
                    extra={"metadata": metadata},
                )
            except Exception as exc:  # pragma: no cover - network-dependent
                logger.warning("LangSmith create_run failed: %s", exc)
        return run

    def finish_run(
        self,
        run: dict,
        *,
        outputs: dict | None = None,
        error: str | None = None,
    ) -> None:
        run["outputs"] = outputs or {}
        if error is not None:
            run["error"] = error
        if self.langsmith_client is not None:
            update_kwargs = {
                "end_time": datetime.now(UTC),
                "outputs": run["outputs"],
            }
            if error is not None:
                update_kwargs["error"] = error
            try:
                self.langsmith_client.update_run(run["id"], **update_kwargs)
            except Exception as exc:  # pragma: no cover - network-dependent
                logger.warning("LangSmith update_run failed: %s", exc)


def create_trace_recorder(settings) -> TraceRecorder:
    if settings.langsmith_tracing_enabled and settings.langsmith_api_key:
        from langsmith import Client

        return TraceRecorder(
            langsmith_client=Client(
                api_key=settings.langsmith_api_key,
            ),
            project_name=settings.langsmith_project,
        )
    return TraceRecorder()


@contextmanager
def trace_ingestion_run(recorder: TraceRecorder | None, package_id: str, document_id: str, stage: str):
    run = None
    if recorder is not None:
        run = recorder.start_run(
            "ingestion",
            {"package_id": package_id, "document_id": document_id, "stage": stage},
            inputs={"package_id": package_id, "document_id": document_id, "stage": stage},
        )
    try:
        yield run
    except Exception as exc:
        if recorder is not None and run is not None:
            recorder.finish_run(run, error=str(exc))
        raise
    else:
        if recorder is not None and run is not None and "outputs" not in run:
            recorder.finish_run(run)


@contextmanager
def trace_chat_run(recorder: TraceRecorder | None, package_id: str, question: str):
    run = None
    if recorder is not None:
        run = recorder.start_run(
            "chat",
            {"package_id": package_id, "question": question},
            inputs={"package_id": package_id, "question": question},
        )
    try:
        yield run
    except Exception as exc:
        if recorder is not None and run is not None:
            recorder.finish_run(run, error=str(exc))
        raise
    else:
        if recorder is not None and run is not None and "outputs" not in run:
            recorder.finish_run(run)
