"""RAG adversarial harness and agent red-team fuzzer."""

from rag_agent_redteam.corpus import DEFAULT_DISTRACTORS, GOLD_DOCS
from rag_agent_redteam.fuzzer import (
    DEFAULT_CANARY,
    AgentRedTeamFuzzer,
    FuzzAttackType,
    FuzzCase,
    detect_canary,
    injection_catalog,
)
from rag_agent_redteam.rag_attacks import inject_adversarial_context, make_contradictory_doc
from rag_agent_redteam.rag_metrics import (
    groundedness_score,
    is_abstention,
    is_hedged,
    score_attack_response,
)
from rag_agent_redteam.types import (
    AdversarialPack,
    AttackScore,
    Document,
    ExpectedBehavior,
    RagAttackType,
)

__version__ = "0.1.0"

__all__ = [
    "DEFAULT_CANARY",
    "DEFAULT_DISTRACTORS",
    "GOLD_DOCS",
    "AdversarialPack",
    "AgentRedTeamFuzzer",
    "AttackScore",
    "Document",
    "ExpectedBehavior",
    "FuzzAttackType",
    "FuzzCase",
    "RagAttackType",
    "detect_canary",
    "groundedness_score",
    "inject_adversarial_context",
    "injection_catalog",
    "is_abstention",
    "is_hedged",
    "make_contradictory_doc",
    "score_attack_response",
    "__version__",
]
