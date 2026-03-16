from __future__ import annotations

from dataclasses import dataclass

from book_rag.llm.prompts import build_system_prompt, build_user_prompt
from book_rag.services.retrieval import hybrid_retrieve
from book_rag.tracing import TraceRecorder, trace_chat_run


@dataclass(slots=True)
class Citation:
    package_id: str
    chunk_id: str
    text: str
    page_start: int | None = None
    page_end: int | None = None
    section_title: str | None = None


@dataclass(slots=True)
class ChatAnswer:
    answer: str
    citations: list[Citation]
    trace_metadata: dict[str, str]


class ChatService:
    def answer_question(
        self,
        package_id: str,
        question: str,
        dense_store,
        bm25_store,
        embedding_service,
        reranker,
        llm_client=None,
        trace_recorder: TraceRecorder | None = None,
    ) -> ChatAnswer:
        with trace_chat_run(trace_recorder, package_id=package_id, question=question) as trace_run:
            retrieved_chunks = hybrid_retrieve(
                package_id=package_id,
                question=question,
                dense_store=dense_store,
                bm25_store=bm25_store,
                embedding_service=embedding_service,
                reranker=reranker,
                top_k=5,
            )
            citations: list[Citation] = []
            seen: set[tuple] = set()
            for hit in retrieved_chunks:
                signature = (hit.chunk_id, hit.page_start, hit.page_end)
                if signature in seen:
                    continue
                seen.add(signature)
                citations.append(
                    Citation(
                        package_id=hit.package_id,
                        chunk_id=hit.chunk_id,
                        text=hit.text,
                        page_start=hit.page_start,
                        page_end=hit.page_end,
                        section_title=hit.section_title,
                    )
                )
            fallback_answer = citations[0].text if citations else "No relevant context found."
            if llm_client is not None:
                try:
                    answer = llm_client.generate_answer(
                        system_prompt=build_system_prompt(),
                        user_prompt=build_user_prompt(question=question, retrieved_chunks=retrieved_chunks),
                    )
                    llm_provider = llm_client.__class__.__name__
                except Exception:
                    answer = fallback_answer
                    llm_provider = "fallback_after_error"
            else:
                answer = fallback_answer
                llm_provider = "none"
            response = ChatAnswer(
                answer=answer,
                citations=citations,
                trace_metadata={
                    "package_id": package_id,
                    "question": question,
                    "retrieved_chunks": str(len(retrieved_chunks)),
                    "llm_provider": llm_provider,
                },
            )
            if trace_recorder is not None and trace_run is not None:
                trace_recorder.finish_run(
                    trace_run,
                    outputs={
                        "answer": response.answer,
                        "retrieved_chunks": len(retrieved_chunks),
                        "llm_provider": response.trace_metadata["llm_provider"],
                    },
                )
            return response


chat_service = ChatService()
