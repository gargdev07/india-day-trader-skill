"""News intelligence: ingestion, normalisation, entity resolution, classification, an auditable store, and a news gate
that can only REFUSE new entries in the existing engine (docs/NEWS_INTELLIGENCE_ARCHITECTURE.md).

It runs without any language model: every classification is a deterministic, versioned rule. A headline's tone is
never treated as ground truth, never turns into a BUY or SELL, and never closes a position.
"""

PROCESSING_VERSION = "news-1"
