from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class IndexArtifacts:
    package_id: str
    version: int
    files: dict[str, str]


@dataclass(slots=True)
class PublishedVersion:
    version: int
    is_active: bool


class IndexRegistry:
    def __init__(self, root: Path) -> None:
        self.root = root

    def publish(self, package_id: str, artifacts: IndexArtifacts) -> PublishedVersion:
        package_root = self.root / package_id / str(artifacts.version)
        temp_root = self.root / package_id / f"{artifacts.version}.tmp"
        temp_root.mkdir(parents=True, exist_ok=True)
        for filename, contents in artifacts.files.items():
            (temp_root / filename).write_text(contents)
        temp_root.replace(package_root)
        return PublishedVersion(version=artifacts.version, is_active=True)
