from pydantic import BaseModel, ConfigDict


class CreatePackageRequest(BaseModel):
    name: str


class PackageResponse(BaseModel):
    id: str
    name: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    package_id: str
    document_ids: list[str]
    ingestion_job_ids: list[str]


class PackageDetailResponse(PackageResponse):
    active_index_version: int
    documents: list[dict] = []
    ingestion_jobs: list[dict] = []
