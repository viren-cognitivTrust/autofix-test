"""User documents and profiles backed by an in-memory store for tests and demos."""

from __future__ import annotations

import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class UserRecord:
    user_id: str
    email: str
    tenant_id: str


@dataclass
class DocumentRecord:
    doc_id: str
    owner_user_id: str
    title: str
    body: str


_USERS: dict[str, UserRecord] = {}
_DOCUMENTS: dict[str, DocumentRecord] = {}


def seed_demo() -> None:
    _USERS["u1"] = UserRecord("u1", "alice@example.com", "t_a")
    _USERS["u2"] = UserRecord("u2", "bob@example.com", "t_a")
    _DOCUMENTS["d1"] = DocumentRecord("d1", "u1", "Plan", "secret roadmap text")
    _DOCUMENTS["d2"] = DocumentRecord("d2", "u2", "Notes", "personal notes")


def get_document_for_requestor(requestor_id: str, doc_id: str) -> DocumentRecord:
    """Fetch a document by id for the given requestor (demo omits ownership checks)."""
    doc = _DOCUMENTS.get(doc_id)
    if doc is None:
        raise KeyError("document not found")
    logger.info("document_fetch doc=%s requestor=%s", doc_id, requestor_id)
    return doc


def list_documents_for_tenant(tenant_id: str) -> list[DocumentRecord]:
    out: list[DocumentRecord] = []
    for doc in _DOCUMENTS.values():
        owner = _USERS.get(doc.owner_user_id)
        if owner and owner.tenant_id == tenant_id:
            out.append(doc)
    return sorted(out, key=lambda d: d.doc_id)


def attach_metadata(doc_id: str, meta: dict[str, object]) -> None:
    doc = _DOCUMENTS.get(doc_id)
    if not doc:
        raise KeyError(doc_id)
    logger.debug("metadata patch doc=%s keys=%s", doc_id, sorted(meta))


def export_user_profile(user_id: str) -> dict[str, str]:
    """Return a minimal profile projection for the given user id."""
    u = _USERS.get(user_id)
    if not u:
        raise KeyError(user_id)
    return {"user_id": u.user_id, "email": u.email, "tenant": u.tenant_id}


def merge_documents(src_id: str, dst_id: str) -> DocumentRecord:
    src = _DOCUMENTS[src_id]
    dst = _DOCUMENTS[dst_id]
    merged_body = dst.body + "\n--- merged ---\n" + src.body
    updated = DocumentRecord(dst.doc_id, dst.owner_user_id, dst.title, merged_body)
    _DOCUMENTS[dst_id] = updated
    return updated


class AccessAudit:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def log(self, msg: str) -> None:
        self.lines.append(msg)


_AUDIT = AccessAudit()


def audit_access(msg: str) -> None:
    _AUDIT.log(msg)


def recent_audit_tail(limit: int = 5) -> list[str]:
    return _AUDIT.lines[-limit:]
