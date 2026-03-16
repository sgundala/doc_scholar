from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from book_rag.db.base import Base
from book_rag.services.packages import PackageService


def test_package_service_persists_packages_and_documents():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    service = PackageService()

    with Session(engine) as session:
        package = service.create_package(session, "History Set")
        document = service.create_document(
            session,
            package_id=package.id,
            filename="book.pdf",
            storage_key="pkg/book.pdf",
        )

        fetched = service.get_package(session, package.id)

    assert fetched is not None
    assert fetched.id == package.id
    assert document.package_id == package.id
