from fastapi import APIRouter, Request
from pydantic import BaseModel

from book_rag.services.chat import chat_service

router = APIRouter()


class ChatRequest(BaseModel):
    question: str


@router.post("/packages/{package_id}/chat")
def ask_question(package_id: str, payload: ChatRequest, request: Request) -> dict:
    resolved_package_id = request.app.state.package_aliases.get(package_id, package_id)
    answer = chat_service.answer_question(
        package_id=resolved_package_id,
        question=payload.question,
        dense_store=request.app.state.dense_store,
        bm25_store=request.app.state.bm25_store,
        embedding_service=request.app.state.embedding_service,
        reranker=request.app.state.reranker,
        llm_client=request.app.state.llm_client,
        trace_recorder=request.app.state.trace_recorder,
    )
    return {
        "answer": answer.answer,
        "trace_metadata": answer.trace_metadata,
        "citations": [
            {"package_id": citation.package_id, "chunk_id": citation.chunk_id, "text": citation.text}
            for citation in answer.citations
        ],
    }
