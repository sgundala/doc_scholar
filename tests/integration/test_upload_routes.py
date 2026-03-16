from fastapi.testclient import TestClient

from book_rag.api.main import create_app


class _QueueStub:
    def __init__(self) -> None:
        self.enqueued_count = 0
        self.enqueued_ids: list[str] = []

    def send(self, job_id: str) -> None:
        self.enqueued_count += 1
        self.enqueued_ids.append(job_id)


class _StorageStub:
    def put_document(self, package_id: str, filename: str, _file_obj) -> str:
        return f"{package_id}/{filename}"


def test_upload_pdfs_enqueues_ingestion_job():
    client = TestClient(create_app())
    queue_stub = _QueueStub()
    storage_stub = _StorageStub()
    client.app.state.enqueue_ingestion_job = queue_stub
    client.app.state.storage_client = storage_stub

    package = client.post("/packages", json={"name": "History Set"}).json()

    response = client.post(
        f"/packages/{package['id']}/documents",
        files=[("files", ("book.pdf", b"%PDF-1.4 test", "application/pdf"))],
    )

    assert response.status_code == 202
    assert queue_stub.enqueued_count == 1
    assert queue_stub.enqueued_ids[0] in response.json()["ingestion_job_ids"]
