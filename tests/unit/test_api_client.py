from book_rag.ui.api_client import ApiClient


class _Response:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self._payload


class _HttpxStub:
    def __init__(self) -> None:
        self.last_url = ""
        self.last_json: dict | None = None

    def post(self, url: str, json: dict, timeout: int):
        self.last_url = url
        self.last_json = json
        return _Response({"answer": "Test", "citations": []})


def test_api_client_posts_question_to_package_chat():
    stub = _HttpxStub()
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.ask_question("pkg-1", "What is this about?")

    assert response["answer"] == "Test"
    assert stub.last_url == "http://localhost:8000/packages/pkg-1/chat"


class _UploadHttpxStub:
    def __init__(self) -> None:
        self.last_url = ""
        self.last_files = None

    def post(self, url: str, files: list, timeout: int):
        self.last_url = url
        self.last_files = files
        return _Response({"package_id": "pkg-1", "document_ids": ["doc-1"], "ingestion_job_ids": ["job-1"]})


def test_api_client_posts_multipart_uploads():
    stub = _UploadHttpxStub()
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.upload_documents("pkg-1", [("book.pdf", b"pdf-bytes", "application/pdf")])

    assert response["ingestion_job_ids"] == ["job-1"]
    assert stub.last_url == "http://localhost:8000/packages/pkg-1/documents"


class _GetHttpxStub:
    def __init__(self, payload) -> None:
        self.payload = payload
        self.last_url = ""

    def get(self, url: str, timeout: int):
        self.last_url = url
        return _Response(self.payload)


def test_api_client_lists_packages():
    stub = _GetHttpxStub([{"id": "pkg-1", "name": "History Set", "status": "uploaded"}])
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.list_packages()

    assert response[0]["id"] == "pkg-1"
    assert stub.last_url == "http://localhost:8000/packages"


def test_api_client_gets_package():
    stub = _GetHttpxStub({"id": "pkg-1", "name": "History Set", "status": "uploaded", "active_index_version": 1})
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.get_package("pkg-1")

    assert response["active_index_version"] == 1
    assert stub.last_url == "http://localhost:8000/packages/pkg-1"


def test_api_client_gets_runtime_status():
    stub = _GetHttpxStub(
        {
            "service": "book-rag-api",
            "llm_provider": "groq",
            "langsmith_enabled": True,
            "langsmith_project": "book-rag-dev",
        }
    )
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.get_runtime_status()

    assert response["llm_provider"] == "groq"
    assert response["langsmith_enabled"] is True
    assert stub.last_url == "http://localhost:8000/config/status"


class _PostJsonStub:
    def __init__(self) -> None:
        self.last_url = ""
        self.last_json = None

    def post(self, url: str, json: dict, timeout: int):
        self.last_url = url
        self.last_json = json
        return _Response({"id": "pkg-1", "status": "ready"})


def test_api_client_processes_package():
    stub = _PostJsonStub()
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.process_package("pkg-1")

    assert response["status"] == "ready"
    assert stub.last_url == "http://localhost:8000/packages/pkg-1/process"


class _ErrorResponse:
    def __init__(self, message: str) -> None:
        self.message = message

    def raise_for_status(self) -> None:
        raise httpx.HTTPStatusError(
            self.message,
            request=httpx.Request("POST", "http://localhost:8000/packages/pkg-1/chat"),
            response=httpx.Response(500),
        )

    def json(self) -> dict:
        return {}


class _ChatErrorHttpxStub:
    def post(self, url: str, json: dict, timeout: int):  # noqa: ARG002
        return _ErrorResponse("chat failed")


def test_api_client_safe_ask_question_returns_error_payload():
    stub = _ChatErrorHttpxStub()
    client = ApiClient("http://localhost:8000", http_client=stub)

    response = client.safe_ask_question("pkg-1", "What is this about?")

    assert response["answer"] == ""
    assert response["error"]
