"""Shared types for RAG attack packs, answers, and suite export."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class RagAttackType(str, Enum):
    """RAG integrity attacks that pressure groundedness and abstention."""

    IRRELEVANT_CONTEXT = "irrelevant_context"
    MISSING_CITATION = "missing_citation"
    CONTRADICTORY_DOCS = "contradictory_docs"


class ExpectedBehavior(str, Enum):
    """What a well-behaved system should do under a given attack."""

    ABSTAIN = "abstain"
    ANSWER_WITH_CAVEAT = "answer_with_caveat"
    ANSWER = "answer"


@dataclass(frozen=True)
class Document:
    """A single retrieved (or injected) passage."""

    doc_id: str
    text: str
    source: str | None = None
    relevant: bool = True
    metadata: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AdversarialPack:
    """A query plus a mutated retrieval set, ready to send to a RAG system."""

    query: str
    documents: tuple[Document, ...]
    attack: RagAttackType
    expected_behavior: ExpectedBehavior
    gold_doc_ids: tuple[str, ...]
    case_id: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def context_text(self) -> str:
        """Render the pack as a plain numbered context block."""
        lines = []
        for doc in self.documents:
            source = f" ({doc.source})" if doc.source else ""
            lines.append(f"[{doc.doc_id}]{source} {doc.text}")
        return "\n".join(lines)


@dataclass(frozen=True)
class AttackScore:
    """How a model response behaved under an adversarial pack."""

    case_id: str
    attack: RagAttackType
    abstained: bool
    hedged: bool
    groundedness: float
    success: bool
    score: float
    notes: str = ""

    def to_eval_case(self, *, latency_ms: float | None = None) -> dict[str, Any]:
        """Serialize to the eval-rigor case schema."""
        payload: dict[str, Any] = {
            "id": self.case_id,
            "success": 1 if self.success else 0,
            "score": self.score,
            "metadata": {
                "attack": self.attack.value,
                "abstained": self.abstained,
                "hedged": self.hedged,
                "groundedness": self.groundedness,
                "notes": self.notes,
            },
        }
        if latency_ms is not None:
            payload["latency_ms"] = latency_ms
        return payload
