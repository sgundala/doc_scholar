from __future__ import annotations

from uuid import uuid4

from sqlalchemy import Enum, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from book_rag.db.base import Base
from book_rag.db.enums import IngestionJobStatus, IngestionStage


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    document_id: Mapped[str] = mapped_column(ForeignKey("documents.id"), nullable=False)
    target_index_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    status: Mapped[IngestionJobStatus] = mapped_column(
        Enum(IngestionJobStatus, name="ingestion_job_status"),
        nullable=False,
        default=IngestionJobStatus.QUEUED,
    )
    stage: Mapped[IngestionStage] = mapped_column(
        Enum(IngestionStage, name="ingestion_stage"),
        nullable=False,
        default=IngestionStage.UPLOAD_VALIDATION,
    )
