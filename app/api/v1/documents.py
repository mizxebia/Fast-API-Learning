from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.document import DocumentCreate, DocumentRead, DocumentUpdate

router = APIRouter(prefix="/documents", tags=["documents"])

# Temporary in-memory store (replaced by PostgreSQL in Module 3)
_DOCUMENTS: dict[UUID, DocumentRead] = {}


@router.post(
    "",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_document(payload: DocumentCreate) -> DocumentRead:
    now = datetime.now(UTC)
    document = DocumentRead(
        id=uuid4(),
        title=payload.title,
        content=payload.content,
        tags=payload.tags,
        created_at=now,
        updated_at=now,
    )
    _DOCUMENTS[document.id] = document
    return document


@router.get("", response_model=list[DocumentRead])
async def list_documents(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DocumentRead]:
    items = list(_DOCUMENTS.values())
    return items[offset : offset + limit]


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(document_id: UUID) -> DocumentRead:
    document = _DOCUMENTS.get(document_id)
    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    return document


@router.patch("/{document_id}", response_model=DocumentRead)
async def update_document(
    document_id: UUID,
    payload: DocumentUpdate,
) -> DocumentRead:
    existing = _DOCUMENTS.get(document_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return existing

    updates["updated_at"] = datetime.now(UTC)
    updated = existing.model_copy(update=updates)
    _DOCUMENTS[document_id] = updated
    return updated


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: UUID) -> None:
    if document_id not in _DOCUMENTS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    del _DOCUMENTS[document_id]