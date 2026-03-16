from enum import Enum


class PackageStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"
    REINDEXING = "reindexing"


class DocumentStatus(str, Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"
    REINDEXING = "reindexing"


class IngestionJobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


class IngestionStage(str, Enum):
    UPLOAD_VALIDATION = "upload_validation"
    PARSE = "parse"
    CHUNK = "chunk"
    EMBED = "embed"
    INDEX_DENSE = "index_dense"
    INDEX_LEXICAL = "index_lexical"
    FINALIZE = "finalize"
