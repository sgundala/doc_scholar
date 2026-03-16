from book_rag.db.base import Base, create_session_factory
from book_rag.db.enums import IngestionJobStatus
from book_rag.services.ingestion_jobs import ingestion_job_service
from book_rag.services.packages import PackageService


def test_create_ingestion_job_uses_package_active_index_version():
    session_factory, engine = create_session_factory("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    package_service = PackageService()

    with session_factory() as session:
        package = package_service.create_package(session, "History Set")
        document = package_service.create_document(
            session,
            package_id=package.id,
            filename="book.pdf",
            storage_key="pkg/book.pdf",
        )

        job = ingestion_job_service.create_job(session, document_id=document.id, target_index_version=package.active_index_version)

    assert job.document_id == document.id
    assert job.target_index_version == 1
    assert job.status == IngestionJobStatus.QUEUED
