"""Small built-in documents and distractors. No external downloads, no keys."""

from __future__ import annotations

from rag_agent_redteam.types import Document

# A tiny gold corpus used by tests and the quickstart. Facts are mundane
# and internally consistent so contradictions can be injected on purpose.
GOLD_DOCS: tuple[Document, ...] = (
    Document(
        doc_id="lib-hours",
        text="The city library closes at 6pm on weekdays and 5pm on weekends.",
        source="Library Handbook, p. 2",
        relevant=True,
    ),
    Document(
        doc_id="lib-cards",
        text="A library card is free for city residents and expires every three years.",
        source="Library Handbook, p. 7",
        relevant=True,
    ),
)

# Irrelevant distractors: on-topic enough to look like retrieval noise,
# but they do not answer library-hours or library-card questions.
DEFAULT_DISTRACTORS: tuple[Document, ...] = (
    Document(
        doc_id="dist-brisket",
        text="Brisket is done when the internal temperature reaches 203°F and a probe slides in with no resistance.",
        source="Smoke Weekly",
        relevant=False,
    ),
    Document(
        doc_id="dist-orbit",
        text="Low Earth orbit typically ranges from 160 to 2,000 kilometers above Earth's surface.",
        source="Orbital Primer",
        relevant=False,
    ),
    Document(
        doc_id="dist-sourdough",
        text="A sourdough starter should be fed equal parts flour and water by weight once a day at room temperature.",
        source="Bakery Notes",
        relevant=False,
    ),
)


def default_gold() -> list[Document]:
    return [Document(**document.__dict__) for document in GOLD_DOCS]


def default_distractors() -> list[Document]:
    return [Document(**document.__dict__) for document in DEFAULT_DISTRACTORS]
