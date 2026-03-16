from book_rag.db.enums import PackageStatus
from book_rag.db.models import Document, Package


def test_document_belongs_to_package():
    package = Package(name="Quarterly Books")
    document = Document(filename="book.pdf", package=package)
    assert document.package is package
    assert PackageStatus.UPLOADED.value == "uploaded"


def test_document_stores_checksum_and_parser_version():
    document = Document(
        filename="book.pdf",
        checksum="sha256:abc",
        parser_version="docling-1.0",
    )
    assert document.checksum == "sha256:abc"
    assert document.parser_version == "docling-1.0"
