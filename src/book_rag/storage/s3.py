from __future__ import annotations

from pathlib import Path


class S3StorageClient:
    def __init__(self, root: str = "data/uploads") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def put_document(self, package_id: str, filename: str, file_obj) -> str:
        package_root = self.root / package_id
        package_root.mkdir(parents=True, exist_ok=True)
        destination = package_root / filename
        payload = file_obj.read()
        destination.write_bytes(payload)
        if hasattr(file_obj, "seek"):
            file_obj.seek(0)
        return str(destination)

    def get_document_path(self, storage_key: str) -> Path:
        return Path(storage_key)
