from sqlalchemy.orm import Session

from book_rag.db.enums import DocumentStatus, PackageStatus
from book_rag.db.models import Document, IngestionJob, Package


class PackageService:
    def create_package(self, session: Session, name: str) -> Package:
        package = Package(
            name=name,
            status=PackageStatus.UPLOADED,
        )
        session.add(package)
        session.commit()
        session.refresh(package)
        return package

    def get_package(self, session: Session, package_id: str) -> Package | None:
        return session.get(Package, package_id)

    def list_packages(self, session: Session) -> list[Package]:
        return list(session.query(Package).order_by(Package.name.asc()).all())

    def list_documents(self, session: Session, package_id: str) -> list[Document]:
        return list(session.query(Document).filter(Document.package_id == package_id).order_by(Document.filename.asc()).all())

    def list_ingestion_jobs(self, session: Session, package_id: str) -> list[IngestionJob]:
        return (
            session.query(IngestionJob)
            .join(Document, IngestionJob.document_id == Document.id)
            .filter(Document.package_id == package_id)
            .order_by(IngestionJob.id.asc())
            .all()
        )

    def create_document(self, session: Session, package_id: str, filename: str, storage_key: str) -> Document:
        document = Document(
            package_id=package_id,
            filename=filename,
            storage_key=storage_key,
            status=DocumentStatus.UPLOADED,
            checksum="pending",
            parser_version="pending",
        )
        session.add(document)
        session.commit()
        session.refresh(document)
        return document


package_service = PackageService()
