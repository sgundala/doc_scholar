from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from book_rag.schemas.packages import (
    CreatePackageRequest,
    DocumentUploadResponse,
    PackageDetailResponse,
    PackageResponse,
)
from book_rag.services.ingestion_jobs import ingestion_job_service
from book_rag.services.packages import package_service

router = APIRouter()


@router.post("/packages", response_model=PackageResponse, status_code=201)
def create_package(payload: CreatePackageRequest, request: Request) -> PackageResponse:
    with request.app.state.session_factory() as session:
        package = package_service.create_package(session, payload.name)
    return PackageResponse.model_validate(package)


@router.get("/packages", response_model=list[PackageResponse])
def list_packages(request: Request) -> list[PackageResponse]:
    with request.app.state.session_factory() as session:
        packages = package_service.list_packages(session)
    return [PackageResponse.model_validate(package) for package in packages]


@router.get("/packages/{package_id}", response_model=PackageDetailResponse)
def get_package(package_id: str, request: Request) -> PackageDetailResponse:
    with request.app.state.session_factory() as session:
        package = package_service.get_package(session, package_id)
        if package is None:
            raise HTTPException(status_code=404, detail="Package not found")
        documents = package_service.list_documents(session, package_id)
        jobs = package_service.list_ingestion_jobs(session, package_id)
    return PackageDetailResponse(
        id=package.id,
        name=package.name,
        status=package.status.value if hasattr(package.status, "value") else package.status,
        active_index_version=package.active_index_version,
        documents=[
            {
                "id": document.id,
                "filename": document.filename,
                "status": document.status.value if hasattr(document.status, "value") else document.status,
            }
            for document in documents
        ],
        ingestion_jobs=[
            {
                "id": job.id,
                "document_id": job.document_id,
                "status": job.status.value if hasattr(job.status, "value") else job.status,
                "stage": job.stage.value if hasattr(job.stage, "value") else job.stage,
            }
            for job in jobs
        ],
    )


@router.post("/packages/{package_id}/process", response_model=PackageDetailResponse)
def process_package(package_id: str, request: Request) -> PackageDetailResponse:
    with request.app.state.session_factory() as session:
        package = package_service.get_package(session, package_id)
        if package is None:
            raise HTTPException(status_code=404, detail="Package not found")
        jobs = package_service.list_ingestion_jobs(session, package_id)

    for job in jobs:
        request.app.state.process_ingestion_job(
            request.app.state.session_factory,
            job.id,
            storage_client=request.app.state.storage_client,
            dense_store=request.app.state.dense_store,
            bm25_store=request.app.state.bm25_store,
            embedding_service=request.app.state.embedding_service,
            trace_recorder=request.app.state.trace_recorder,
        )

    return get_package(package_id, request)


@router.post("/packages/{package_id}/documents", response_model=DocumentUploadResponse, status_code=202)
def upload_documents(
    package_id: str,
    request: Request,
    files: list[UploadFile] = File(...),
) -> DocumentUploadResponse:
    with request.app.state.session_factory() as session:
        package = package_service.get_package(session, package_id)
        if package is None:
            raise HTTPException(status_code=404, detail="Package not found")

        created_documents = []
        created_jobs = []
        for upload in files:
            storage_key = request.app.state.storage_client.put_document(
                package_id,
                upload.filename,
                upload.file,
            )
            document = package_service.create_document(
                session,
                package_id=package_id,
                filename=upload.filename,
                storage_key=storage_key,
            )
            job = ingestion_job_service.create_job(
                session,
                document_id=document.id,
                target_index_version=package.active_index_version,
            )
            request.app.state.enqueue_ingestion_job.send(job.id)
            created_documents.append(document.id)
            created_jobs.append(job.id)

    return DocumentUploadResponse(
        package_id=package_id,
        document_ids=created_documents,
        ingestion_job_ids=created_jobs,
    )
