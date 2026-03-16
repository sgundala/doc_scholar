from __future__ import annotations

from uuid import uuid4

from sqlalchemy import Enum, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from book_rag.db.base import Base
from book_rag.db.enums import PackageStatus


class Package(Base):
    __tablename__ = "packages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[PackageStatus] = mapped_column(
        Enum(PackageStatus, name="package_status"),
        nullable=False,
        default=PackageStatus.UPLOADED,
    )
    active_index_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    documents: Mapped[list["Document"]] = relationship(
        "Document",
        back_populates="package",
        cascade="all, delete-orphan",
    )
