from book_rag.tracing import TraceRecorder, trace_chat_run, trace_ingestion_run


def test_trace_ingestion_run_attaches_package_metadata():
    recorder = TraceRecorder()

    with trace_ingestion_run(recorder, package_id="pkg-1", document_id="doc-1", stage="chunking"):
        pass

    assert recorder.runs[-1]["metadata"]["package_id"] == "pkg-1"


class _LangSmithClientStub:
    def __init__(self) -> None:
        self.created = []
        self.updated = []

    def create_run(self, **kwargs) -> None:
        self.created.append(kwargs)

    def update_run(self, run_id, **kwargs) -> None:
        self.updated.append({"run_id": run_id, **kwargs})


def test_trace_chat_run_updates_langsmith_client():
    client = _LangSmithClientStub()
    recorder = TraceRecorder(langsmith_client=client, project_name="book-rag-dev")

    with trace_chat_run(recorder, package_id="pkg-1", question="Who is Mara?") as run:
        recorder.finish_run(run, outputs={"answer": "Mara Vane."})

    assert client.created[0]["project_name"] == "book-rag-dev"
    assert client.created[0]["run_type"] == "chain"
    assert client.created[0]["extra"]["metadata"]["package_id"] == "pkg-1"
    assert client.updated[0]["outputs"] == {"answer": "Mara Vane."}
