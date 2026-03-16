from book_rag.db.base import Base, create_session_factory
from book_rag.db.enums import DocumentStatus, IngestionJobStatus, IngestionStage, PackageStatus
from book_rag.services.ingestion_jobs import ingestion_job_service
from book_rag.services.packages import PackageService
from book_rag.worker.tasks import process_ingestion_job


def test_process_ingestion_job_marks_document_and_job_ready():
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

    process_ingestion_job(session_factory, job.id)

    with session_factory() as session:
        refreshed_job = session.get(type(job), job.id)
        refreshed_document = session.get(type(document), document.id)
        refreshed_package = session.get(type(package), package.id)

    assert refreshed_job is not None
    assert refreshed_job.status == IngestionJobStatus.SUCCEEDED
    assert refreshed_job.stage == IngestionStage.FINALIZE
    assert refreshed_document is not None
    assert refreshed_document.status == DocumentStatus.READY
    assert refreshed_package is not None
    assert refreshed_package.status == PackageStatus.READY
