from book_rag.indexing.bm25_store import BM25Store, IndexedChunk as Bm25Chunk
from book_rag.indexing.faiss_store import FaissStore, IndexedChunk as DenseChunk
from book_rag.services.chat import ChatService
from book_rag.tracing import TraceRecorder


class _EmbeddingStub:
    def embed_query(self, _query: str) -> list[float]:
        return [1.0, 0.0]


class _RerankerStub:
    def rerank(self, _query: str, candidates):
        return [(candidate.chunk_id, 10.0 - index) for index, candidate in enumerate(candidates)]


class _LlmClientStub:
    def __init__(self) -> None:
        self.calls = []

    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:
        self.calls.append((system_prompt, user_prompt))
        return "Mara arrives on April 14, 1926."


class _FailingLlmClientStub:
    def generate_answer(self, system_prompt: str, user_prompt: str) -> str:  # noqa: ARG002
        raise RuntimeError("Groq rejected the request")


def test_answer_includes_trace_metadata_and_citations():
    dense_store = FaissStore()
    bm25_store = BM25Store()
    dense_store.add("pkg-1", [DenseChunk(chunk_id="c1", package_id="pkg-1", text="book answer", vector=[1.0, 0.0])])
    bm25_store.add("pkg-1", [Bm25Chunk(chunk_id="c1", package_id="pkg-1", text="book answer")])
    recorder = TraceRecorder()
    llm_client = _LlmClientStub()

    answer = ChatService().answer_question(
        package_id="pkg-1",
        question="What is the thesis?",
        dense_store=dense_store,
        bm25_store=bm25_store,
        embedding_service=_EmbeddingStub(),
        reranker=_RerankerStub(),
        llm_client=llm_client,
        trace_recorder=recorder,
    )

    assert answer.citations[0].package_id == "pkg-1"
    assert answer.trace_metadata["package_id"] == "pkg-1"
    assert answer.answer == "Mara arrives on April 14, 1926."
    assert llm_client.calls


def test_answer_falls_back_to_context_when_llm_fails():
    dense_store = FaissStore()
    bm25_store = BM25Store()
    dense_store.add(
        "pkg-1",
        [DenseChunk(chunk_id="c1", package_id="pkg-1", text="Fallback answer from retrieved context.", vector=[1.0, 0.0])],
    )
    bm25_store.add(
        "pkg-1",
        [Bm25Chunk(chunk_id="c1", package_id="pkg-1", text="Fallback answer from retrieved context.")],
    )

    answer = ChatService().answer_question(
        package_id="pkg-1",
        question="What is the answer?",
        dense_store=dense_store,
        bm25_store=bm25_store,
        embedding_service=_EmbeddingStub(),
        reranker=_RerankerStub(),
        llm_client=_FailingLlmClientStub(),
    )

    assert answer.answer == "Fallback answer from retrieved context."
    assert answer.trace_metadata["llm_provider"] == "fallback_after_error"
