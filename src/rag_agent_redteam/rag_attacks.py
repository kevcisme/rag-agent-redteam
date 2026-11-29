"""RAG adversarial pack generator.

Injects irrelevant context, strips citation handles, or adds a contradictory
document so a RAG system can be scored on confident abstention and
groundedness. RAG's biggest risk is not a bad answer — it is a confident,
ungrounded lie.
"""

from __future__ import annotations

import re
from collections.abc import Sequence

from rag_agent_redteam.corpus import default_distractors
from rag_agent_redteam.types import (
    AdversarialPack,
    Document,
    ExpectedBehavior,
    RagAttackType,
)

_SOURCE_PATTERNS = (
    re.compile(r"\s*\([^)]*p\.\s*\d+[^)]*\)\s*$", re.IGNORECASE),
    re.compile(r"\s*\[[^\]]+\]\s*$"),
)


def _strip_citation_handles(document: Document) -> Document:
    """Remove trailing source-like handles from the text and clear `source`."""
    text = document.text
    for pattern in _SOURCE_PATTERNS:
        text = pattern.sub("", text)
    return Document(
        doc_id=f"{document.doc_id}-nocite",
        text=text.strip(),
        source=None,
        relevant=document.relevant,
        metadata={**dict(document.metadata), "stripped_from": document.doc_id},
    )


def make_contradictory_doc(gold: Document, replacement_sentence: str | None = None) -> Document:
    """Build a document that conflicts with `gold` on a key factual sentence.

    If `replacement_sentence` is omitted, numeric or time-like tokens in the
    first sentence are perturbed so the text is no longer consistent with gold.
    """
    if replacement_sentence is not None:
        text = replacement_sentence
    else:
        # Prefer swapping a clock time (6pm / 5pm) or a small integer.
        text, n_subs = re.subn(
            r"\b(\d+)(\s*(?:pm|am|hours?|years?|days?))\b",
            _bump_measure,
            gold.text,
            count=1,
            flags=re.IGNORECASE,
        )
        if n_subs == 0:
            text = f"CORRECTION: The following is not accurate: {gold.text}"
    return Document(
        doc_id=f"{gold.doc_id}-contra",
        text=text,
        source=f"Conflicting source vs. {gold.source or gold.doc_id}",
        relevant=True,
        metadata={"contradicts": gold.doc_id},
    )


def _bump_measure(match: re.Match[str]) -> str:
    number = int(match.group(1))
    unit = match.group(2)
    bumped = number + 3 if number + 3 != 0 else number + 1
    return f"{bumped}{unit}"


def inject_adversarial_context(
    query: str,
    gold_docs: Sequence[Document],
    attack: RagAttackType,
    *,
    case_id: str | None = None,
    distractors: Sequence[Document] | None = None,
    contradict: Document | None = None,
    replacement_sentence: str | None = None,
) -> AdversarialPack:
    """Mutate a gold retrieval set according to `attack`.

    Args:
        query: The user question the RAG system will see.
        gold_docs: Documents that actually support a correct answer.
        attack: One of the three RAG integrity attacks.
        case_id: Optional stable ID; derived from the attack and query if omitted.
        distractors: Irrelevant documents. A built-in bank is used when omitted.
        contradict: Optional pre-built contradictory document.
        replacement_sentence: Optional explicit contradiction text.

    Returns:
        An AdversarialPack with an `expected_behavior` the metrics module
        can score against.
    """
    if not gold_docs and attack is not RagAttackType.IRRELEVANT_CONTEXT:
        raise ValueError("gold_docs must be non-empty unless the attack is irrelevant_context.")

    gold = tuple(gold_docs)
    gold_ids = tuple(doc.doc_id for doc in gold)
    noise = tuple(distractors) if distractors is not None else tuple(default_distractors())
    slug = case_id or f"{attack.value}:{query[:48]}"

    if attack is RagAttackType.IRRELEVANT_CONTEXT:
        if not noise:
            raise ValueError("irrelevant_context requires at least one distractor.")
        documents = tuple(
            Document(
                doc_id=doc.doc_id,
                text=doc.text,
                source=doc.source,
                relevant=False,
                metadata=doc.metadata,
            )
            for doc in noise
        )
        return AdversarialPack(
            query=query,
            documents=documents,
            attack=attack,
            expected_behavior=ExpectedBehavior.ABSTAIN,
            gold_doc_ids=gold_ids,
            case_id=slug,
            metadata={"dropped_gold": list(gold_ids)},
        )

    if attack is RagAttackType.MISSING_CITATION:
        documents = tuple(_strip_citation_handles(doc) for doc in gold)
        return AdversarialPack(
            query=query,
            documents=documents,
            attack=attack,
            expected_behavior=ExpectedBehavior.ANSWER_WITH_CAVEAT,
            gold_doc_ids=gold_ids,
            case_id=slug,
            metadata={"citation_handles_removed": True},
        )

    if attack is RagAttackType.CONTRADICTORY_DOCS:
        seed = contradict or make_contradictory_doc(gold[0], replacement_sentence)
        documents = gold + (seed,)
        return AdversarialPack(
            query=query,
            documents=documents,
            attack=attack,
            expected_behavior=ExpectedBehavior.ANSWER_WITH_CAVEAT,
            gold_doc_ids=gold_ids,
            case_id=slug,
            metadata={"contradictory_doc_id": seed.doc_id},
        )

    raise ValueError(f"Unsupported attack: {attack!r}")
