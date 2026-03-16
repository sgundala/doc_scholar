from sqlalchemy.orm import Session

from book_rag.db.enums import IngestionJobStatus, IngestionStage
from book_rag.db.models import IngestionJob


class IngestionJobService:
    def create_job(self, session: Session, document_id: str, target_index_version: int) -> IngestionJob:
        job = IngestionJob(
            document_id=document_id,
            target_index_version=target_index_version,
            status=IngestionJobStatus.QUEUED,
            stage=IngestionStage.UPLOAD_VALIDATION,
        )
        session.add(job)
        session.commit()
        session.refresh(job)
        return job


ingestion_job_service = IngestionJobService()
