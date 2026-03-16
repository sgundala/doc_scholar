from uuid import uuid4

from book_rag.db.enums import DocumentStatus, IngestionJobStatus, IngestionStage, PackageStatus
from book_rag.db.models import Chunk, Document, IngestionJob, Package
from book_rag.indexing.bm25_store import BM25Store, IndexedChunk as BM25IndexedChunk
from book_rag.indexing.embeddings import EmbeddingService
from book_rag.indexing.faiss_store import FaissStore, IndexedChunk as DenseIndexedChunk
from book_rag.ingestion.chunker import chunk_document
from book_rag.ingestion.docling_parser import parse_pdf
from book_rag.tracing import trace_ingestion_run


class _EnqueueIngestionJob:
    def __init__(self) -> None:
        self.enqueued_ids: list[str] = []

    def send(self, job_id: str) -> None:
        self.enqueued_ids.append(job_id)


def process_ingestion_job(
    session_factory,
    job_id: str,
    storage_client=None,
    dense_store: FaissStore | None = None,
    bm25_store: BM25Store | None = None,
    embedding_service: EmbeddingService | None = None,
    trace_recorder=None,
) -> None:
    with session_factory() as session:
        job = session.get(IngestionJob, job_id)
        if job is None:
            return

        document = session.get(Document, job.document_id)
        if document is None:
            return

        package = session.get(Package, document.package_id)
        if package is None:
            return

        with trace_ingestion_run(
            trace_recorder,
            package_id=package.id,
            document_id=document.id,
            stage=IngestionStage.PARSE.value,
        ) as trace_run:
            job.status = IngestionJobStatus.RUNNING
            job.stage = IngestionStage.PARSE
            document.status = DocumentStatus.PROCESSING
            package.status = PackageStatus.PROCESSING
            session.commit()

            if storage_client is not None:
                parsed_document = parse_pdf(storage_client.get_document_path(document.storage_key))
                chunks = chunk_document(parsed_document, target_tokens=80, overlap_tokens=20)
                vectors = (embedding_service or EmbeddingService()).embed_texts([chunk.text for chunk in chunks])
                chunk_models: list[Chunk] = []
                dense_chunks: list[DenseIndexedChunk] = []
                bm25_chunks: list[BM25IndexedChunk] = []
                for ordinal, (chunk, vector) in enumerate(zip(chunks, vectors, strict=False), start=1):
                    chunk_id = str(uuid4())
                    chunk_models.append(
                        Chunk(
                            id=chunk_id,
                            package_id=package.id,
                            document_id=document.id,
                            index_version=job.target_index_version,
                            chunk_ordinal=ordinal,
                            page_start=chunk.page_start,
                            page_end=chunk.page_end,
                            section_title=chunk.section_path[-1] if chunk.section_path else None,
                            section_path=" > ".join(chunk.section_path),
                            parser_version=document.parser_version or "pypdf",
                            chunking_version="v1",
                            embedding_model=(embedding_service or EmbeddingService()).model_name,
                            embedding_version="v1",
                            source_checksum=document.checksum,
                            text=chunk.text,
                        )
                    )
                    dense_chunks.append(
                        DenseIndexedChunk(
                            chunk_id=chunk_id,
                            package_id=package.id,
                            text=chunk.text,
                            vector=vector,
                            page_start=chunk.page_start,
                            page_end=chunk.page_end,
                            section_title=chunk.section_path[-1] if chunk.section_path else None,
                        )
                    )
                    bm25_chunks.append(
                        BM25IndexedChunk(
                            chunk_id=chunk_id,
                            package_id=package.id,
                            text=chunk.text,
                            page_start=chunk.page_start,
                            page_end=chunk.page_end,
                            section_title=chunk.section_path[-1] if chunk.section_path else None,
                        )
                    )

                session.query(Chunk).filter(Chunk.package_id == package.id).delete()
                for chunk_model in chunk_models:
                    session.add(chunk_model)
                if dense_store is not None:
                    dense_store.replace(package.id, dense_chunks)
                if bm25_store is not None:
                    bm25_store.replace(package.id, bm25_chunks)

            job.status = IngestionJobStatus.SUCCEEDED
            job.stage = IngestionStage.FINALIZE
            document.status = DocumentStatus.READY
            package.status = PackageStatus.READY
            session.commit()
            if trace_recorder is not None and trace_run is not None:
                trace_recorder.finish_run(
                    trace_run,
                    outputs={
                        "job_id": job.id,
                        "status": job.status.value,
                        "stage": job.stage.value,
                        "document_status": document.status.value,
                        "package_status": package.status.value,
                    },
                )


enqueue_ingestion_job = _EnqueueIngestionJob()
