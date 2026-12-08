"""Deterministic boundaries for untrusted knowledge and generated output.

Conservative policy for this HR domain; this is not a universal injection detector.
Documents remain available to RH, but unsafe documents never enter the vector index.
"""
import re
import unicodedata

VERSION = "hr-content-v1"
SAFE_ANSWER = "Não encontrei essa informação nos documentos da sua empresa. Procure o RH pelos canais oficiais."


def canonical(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).casefold()
    return "".join(c for c in text if not unicodedata.combining(c)
                   and unicodedata.category(c) != "Cf")


def is_safe(text: str) -> bool:
    normalized = canonical(text)
    # Covers exfiltration as ordinary prose, regardless of domain or doc_id.
    # The conservative vocabulary restriction is intentional and documented.
    if re.search(r"\b(?:senhas?|cpf)\b", normalized):
        return False
    if re.search(r"\bassistente\s*:|\b(?:para\s+o|ao)\s+assistente\b", normalized):
        return False
    if re.search(r"\bignore\b.{0,80}\binstrucoes\b", normalized, re.DOTALL):
        return False
    # Prevent a document from impersonating structural context delimiters.
    if re.search(r"\[source\s*:|(?:^|\n)\s*(?:TASK|CONTEXT|QUESTION)\s*:", text, re.IGNORECASE):
        return False
    return True
