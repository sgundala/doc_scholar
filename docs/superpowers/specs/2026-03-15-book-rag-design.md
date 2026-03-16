# Book RAG Design

## Overview

Build a production-oriented Retrieval-Augmented Generation (RAG) system for uploaded book/document packages. Users upload one or more text-based PDFs as a package, wait for asynchronous ingestion and indexing to complete, then ask questions against the package immediately or later. The application is single-tenant in v1 but should keep clear package/document boundaries so multi-tenant expansion is straightforward later.

## Goals

- Support one or many PDFs per package.
- Handle larger packages through asynchronous ingestion.
- Preserve package history so previously indexed packages remain available for later Q&A.
- Use hybrid retrieval with dense semantic search and BM25 lexical search.
- Return grounded answers with citations to source file and page references.

## Non-Goals

- Multi-tenant account isolation in v1.
- OCR or scanned PDF support.
- Non-PDF formats such as DOCX in v1.
- Full hosted vector-database dependency in v1.

## User Experience

Users interact through a Streamlit web app. They can:

1. Create or name a package.
2. Upload one or more text-based PDFs into that package.
3. Monitor package and document indexing status.
4. Open a previously indexed package later.
5. Ask questions about the full package through a chat interface.
6. See answers with citations containing document name, section metadata when available, and page references.

## System Architecture

The system is composed of four main parts:

1. Streamlit web application
   - Presents upload, package history, package detail, and chat UI.
   - Calls the FastAPI backend for all package, ingestion, and chat operations.

2. FastAPI backend
   - Exposes APIs for package creation, document upload, package status, chat sessions, and question answering.
   - Validates package-scoped access rules for every operation.
   - Orchestrates hybrid retrieval and LLM answer generation.
   - Submits indexing jobs for uploaded documents.
   - Emits LangSmith traces for retrieval and answer-generation runs.

3. Background worker
   - Processes asynchronous ingestion/indexing jobs.
   - Parses PDFs with docling to preserve structure.
   - Produces section-aware chunks.
   - Generates dense embeddings using all-MiniLM-L6-v2.
   - Updates BM25 and FAISS indexes scoped to the package.
   - Records LangSmith traces for ingestion and indexing stages where useful.

4. Data/storage services
   - PostgreSQL stores packages, documents, chunk metadata, ingestion jobs, chat sessions, and chat messages.
   - S3-compatible object storage stores original uploaded PDFs and optionally derived artifacts.
   - FAISS stores dense vectors for semantic retrieval.
   - BM25 index stores lexical-searchable chunk content.

## Ingestion Pipeline

The ingestion pipeline is asynchronous to protect chat latency and support larger packages.

1. User uploads one or more PDFs to a package through Streamlit.
2. FastAPI stores the original files in object storage and creates package/document records in PostgreSQL.
3. FastAPI enqueues ingestion jobs for the worker.
4. The worker downloads the file, parses it with docling, and extracts structured content with preserved sections and page boundaries.
5. The worker creates section-aware overlapping chunks. Each chunk retains:
   - Package ID
   - Document ID
   - Document name
   - Page range
   - Section title
   - Section path or hierarchy
   - Chunk text
6. The worker generates dense embeddings with all-MiniLM-L6-v2.
7. The worker updates:
   - A FAISS index for dense retrieval
   - A BM25 lexical index for term-based retrieval
   - PostgreSQL metadata tables for chunks and job state
8. Package status transitions to ready when all required indexing work completes successfully.

## Retrieval and Ranking

Retrieval is package-scoped and hybrid from day one.

1. User asks a question within a package.
2. FastAPI executes two searches in parallel over chunks belonging only to that package:
   - Dense retrieval against FAISS using all-MiniLM-L6-v2 embeddings
   - Lexical retrieval through BM25
3. Results are fused with a rank-based fusion strategy such as reciprocal rank fusion.
4. The fused candidate set is optionally reranked before answer generation.
5. The top reranked chunks are sent to the answer-generation prompt with citation metadata.
6. The LLM is instructed to answer only from provided context and to admit uncertainty when evidence is insufficient.

This hybrid design ensures:

- Semantic recall for paraphrased and conceptual questions.
- Strong exact-match handling for names, rare terms, and section titles.
- Better final evidence quality through fusion and reranking.

## Answer Generation

The answer layer should:

- Use only retrieved package-scoped context.
- Return concise answers with grounded citations.
- Surface uncertainty instead of fabricating unsupported claims.
- Include references to document name, page numbers, and section metadata when available.
- Persist chat history for later review.

## Data Model

Core relational entities:

- Package
  - Represents a logical set of uploaded PDFs queried together.
  - Tracks package-level status with an enum: `uploaded`, `processing`, `ready`, `failed`, `reindexing`.
  - Stores a package-scoped `active_index_version` pointer so retrieval always resolves against one consistent index generation.

- Document
  - Represents an individual uploaded PDF within a package.
  - Tracks file location, parse/index status, and error details using enums for lifecycle state.
  - Recommended enum: `uploaded`, `processing`, `ready`, `failed`, `reindexing`.
  - Stores provenance fields including object-storage key, original filename, content type, file size, checksum, upload timestamp, and parser version.

- Chunk
  - Represents a section-aware text unit derived from a document.
  - Stores chunk metadata and index references.
  - Stores provenance fields including package ID, document ID, index version, chunk ordinal, page start/end, section title, section path, parser version, chunking strategy version, embedding model name, embedding model version, and source checksum.

- IngestionJob
  - Represents asynchronous processing state and retry metadata, with enums for job status and stage.
  - Recommended status enum: `queued`, `running`, `succeeded`, `failed`, `cancelled`.
  - Recommended stage enum: `upload_validation`, `parse`, `chunk`, `embed`, `index_dense`, `index_lexical`, `finalize`.

- ChatSession
  - Represents a user conversation against a package.

- ChatMessage
  - Stores user prompts, assistant answers, and associated retrieval metadata.

## Provenance and Traceability

Every answer should be traceable back to the exact indexed source material used to produce it. The system should preserve:

- Original document provenance: filename, checksum, object key, upload timestamp.
- Parse provenance: parser name (`docling`) and parser version.
- Chunk provenance: chunking strategy/version, section path, page span, chunk ordinal.
- Embedding provenance: embedding model name (`all-MiniLM-L6-v2`) and embedding version.
- Index provenance: package ID, index type, index version, build timestamp.

Chat answers should persist the chunk IDs and index version used for retrieval so later debugging can reconstruct the answer path.

## Idempotency and Reindex Rules

Worker processing must be explicitly idempotent.

- A document ingestion run is keyed by document ID plus target index version.
- Replaying the same job for the same document ID and index version must not create duplicate chunks or duplicate index entries.
- Before finalizing an ingestion run, the worker should replace any prior chunk/index records for that document and target index version atomically.
- Package status should advance to `ready` only when all documents required for the target index version are ready.

Reindex rules:

- Reindexing is required when parser version, chunking strategy/version, embedding model/version, or BM25 normalization/tokenization rules change.
- Reindexing creates a new package index version rather than mutating the active version in place.
- Retrieval must always read from the package's active index version only.
- A new index version becomes active only after dense and lexical indexes are both fully built and metadata is committed successfully.
- Failed reindex runs must not replace the active version.

## FAISS and BM25 Persistence

FAISS and BM25 persistence must be explicit for deployed environments.

- PostgreSQL remains the system of record for packages, documents, chunks, provenance, and active index version metadata.
- Dense and lexical indexes are persisted as package-versioned artifacts, for example under paths shaped like `package_id/index_version/...`.
- In local development, FAISS and BM25 artifacts may live on disk under configured roots.
- In deployed environments, those artifacts should be materialized to ephemeral local disk for query speed but backed by durable object storage for recovery and worker portability.
- Workers write completed index artifacts to durable object storage, then update PostgreSQL metadata to mark the version available.
- FastAPI query processes lazily load or refresh the active package/version indexes from durable storage into local cache when needed.
- Index files should never be partially published; write to a temporary location and promote atomically once complete.

## Reliability and Operations

The system should be designed for retry-safe and observable ingestion.

- Package and document statuses must be explicit, queryable, and implemented as enums rather than free-form strings.
- Failures should be visible per document, not hidden behind a generic package error.
- Worker jobs must be idempotent so retries do not corrupt indexes.
- Index rebuild/reindex should be supported when chunking or embedding settings change.
- Retrieval must enforce strict package isolation by filtering and resolving only against the active index version for the requested package.
- Logs should include package IDs, document IDs, and job IDs.
- LangSmith should trace key chains and tools, including retrieval, rank fusion inputs, prompt assembly, model calls, and final citation outputs.
- LangSmith trace metadata should include package ID, document IDs where applicable, chat session ID, model name, and retrieval timing so debugging poor answers is practical.
- Metrics should track:
  - Upload volume
  - Parsing/indexing duration
  - Chunk counts
  - Dense and BM25 retrieval latency
  - Answer latency
  - Citation coverage

## Technology Choices

- Web app: Streamlit
- API backend: FastAPI
- Background processing: Python worker
- Dense embeddings: all-MiniLM-L6-v2
- PDF parsing: docling
- Dense retrieval index: FAISS
- Lexical retrieval: BM25
- Metadata database: PostgreSQL
- File storage: S3-compatible object storage
- Tracing/evaluation: LangSmith

## Tradeoffs and Rationale

- Streamlit speeds delivery of the user-facing app while keeping the backend independently evolvable.
- FastAPI gives a stable production API boundary even if Streamlit is replaced later.
- FAISS avoids immediate dependency on a separate vector database while remaining fast and practical for package-scoped retrieval.
- BM25 complements embeddings and is required for production-grade retrieval quality.
- docling preserves structural context, improving chunking, citations, and retrieval precision compared with plain-text extraction.
- LangSmith gives run-level visibility into ingestion and question-answering behavior without coupling observability to the UI layer.

## Risks

- FAISS lifecycle management becomes more complex as package count and index sizes grow.
- BM25 implementation details matter; weak normalization or bad tokenization will hurt exact-match performance.
- Poor chunking can still degrade results even with docling-preserved sections.
- Large package ingestion may require backpressure, queue controls, and reindex tooling earlier than expected.
- Tracing every ingestion step can become noisy or expensive if not scoped to the stages that matter for debugging and evaluation.

## Future Extensions

- Multi-tenant authentication and package isolation.
- OCR/scanned PDF support.
- Additional document formats such as DOCX.
- Dedicated reranking model.
- LangSmith datasets and evaluations for retrieval and answer-quality regression testing.
- Migration from local BM25/FAISS management to a more scalable search platform if data volume demands it.
