from pathlib import Path

from book_rag.indexing.index_registry import IndexArtifacts, IndexRegistry


def test_index_registry_promotes_only_complete_versions(tmp_path: Path):
    registry = IndexRegistry(tmp_path)
    artifacts = IndexArtifacts(package_id="pkg-a", version=2, files={"dense.faiss": "dense", "lexical.json": "lex"})

    version = registry.publish(package_id="pkg-a", artifacts=artifacts)

    assert version.is_active is True
    assert version.version == 2
