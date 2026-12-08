"""Caches de políticas isolados pela empresa e pela versão de seus documentos."""

import hashlib
import json
import re

from psycopg.types.json import Jsonb

from . import config, db, policy

# Change this version whenever prompt, retrieval or safety policy changes.
POLICY_VERSION = "policies-v2"


def scope_for(tenant_id: str) -> str:
    """Namespace includes every input shared by reusable policy answers.

    A response already in flight may be stored under its old namespace after
    invalidation, but future requests cannot read it after the document change.
    Personal data never belongs in these caches (the caller bypasses them).
    """
    with db.connect() as conn:
        documents = conn.execute(
            "SELECT 'document' AS kind, doc_id, content_hash AS hash FROM documents WHERE tenant_id = %s "
            "UNION SELECT 'index' AS kind, doc_id, doc_hash AS hash FROM chunks WHERE tenant_id = %s "
            "ORDER BY kind, doc_id, hash",
            (tenant_id, tenant_id),
        ).fetchall()
    dependencies = [tenant_id, documents, config.CHAT_MODEL, config.EMBEDDING_MODEL,
                    config.EMBEDDING_DIMENSIONS, config.RETRIEVAL_TOP_K, POLICY_VERSION, policy.VERSION]
    digest = hashlib.sha256(json.dumps(dependencies, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
    return f"{tenant_id}:{digest}"


def invalidate(tenant_id: str, conn=None) -> None:
    """Remove both cache derivatives for a tenant, optionally in a transaction."""
    if conn is None:
        with db.connect() as connection, connection.transaction():
            invalidate(tenant_id, connection)
        return
    conn.execute("DELETE FROM answer_cache WHERE split_part(scope, ':', 1) = %s", (tenant_id,))
    conn.execute("DELETE FROM semantic_cache WHERE split_part(scope, ':', 1) = %s", (tenant_id,))


def normalize(question: str) -> str:
    return re.sub(r"\s+", " ", question).strip().lower()


def exact_key(scope: str, question: str) -> str:
    return hashlib.sha256(json.dumps([scope, normalize(question)]).encode()).hexdigest()


def get_exact(scope: str, question: str) -> dict | None:
    with db.connect() as conn:
        row = conn.execute("SELECT response FROM answer_cache WHERE scope = %s AND cache_key = %s",
                           (scope, exact_key(scope, question))).fetchone()
    return row[0] if row else None


def put_exact(scope: str, question: str, response: dict) -> None:
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO answer_cache (scope, cache_key, question, response) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (cache_key) DO UPDATE SET response = EXCLUDED.response, created_at = NOW()",
            (scope, exact_key(scope, question), question, Jsonb(response)),
        )


def get_semantic(scope: str, embedding: list[float]) -> tuple[dict, float] | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
            "WHERE scope = %s ORDER BY embedding <=> %s::vector LIMIT 1",
            (db.vector_literal(embedding), scope, db.vector_literal(embedding)),
        ).fetchone()
    if row and row[1] >= config.SEMANTIC_CACHE_THRESHOLD:
        return row[0], float(row[1])
    return None


def put_semantic(scope: str, question: str, embedding: list[float], response: dict) -> None:
    with db.connect() as conn:
        conn.execute("INSERT INTO semantic_cache (scope, question, embedding, response) VALUES (%s, %s, %s::vector, %s)",
                     (scope, question, db.vector_literal(embedding), Jsonb(response)))
