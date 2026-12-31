"""Import the starter deck (data/seed_cards.json) into the user's card bank.

Idempotent: re-running upserts on the card id, so it won't create duplicates.
Cards are owned by the importing user (owner_id), which keeps Row-Level
Security simple for a personal app.
"""
import json
from pathlib import Path
from . import db

_DATA = Path(__file__).resolve().parent.parent / "data"
SEED_PATH = _DATA / "seed_cards.json"
# Exam-style questions can be split across several files; all are merged.
EXAM_PATHS = [_DATA / "exam_cards.json", _DATA / "exam_cards_2.json",
              _DATA / "exam_cards_3.json", _DATA / "exam_cards_4.json",
              _DATA / "exam_cards_5.json"]


def load_seed() -> list[dict]:
    with open(SEED_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_exam() -> list[dict]:
    cards: list[dict] = []
    for p in EXAM_PATHS:
        if p.exists():
            with open(p, encoding="utf-8") as f:
                cards.extend(json.load(f))
    return cards


def import_seed(user_id: str) -> int:
    """Insert/overwrite the seed cards for this user. Returns count."""
    cards = load_seed()
    rows = [{
        "id": c["id"],
        "topic": c["topic"],
        "module": c.get("module"),
        "type": c["type"],
        "front": c["front"],
        "model_answer": c["model_answer"],
        "hint": c.get("hint"),
        "max_marks": c.get("max_marks", 3),
        "source": "seed",
        "owner_id": user_id,
        "is_active": True,
    } for c in cards]
    db.upsert_cards(rows)
    return len(rows)


def import_exam(user_id: str) -> int:
    """Insert/overwrite the past-paper-style exam questions (with mark schemes)."""
    cards = load_exam()
    rows = [{
        "id": c["id"],
        "topic": c["topic"],
        "module": c.get("module"),
        "type": c["type"],
        "front": c["front"],
        "model_answer": c["model_answer"],
        "mark_scheme": c.get("mark_scheme"),
        "max_marks": c.get("max_marks", 6),
        "hint": c.get("hint"),
        "source": "exam",
        "owner_id": user_id,
        "is_active": True,
    } for c in cards]
    db.upsert_cards(rows)
    return len(rows)


def outdated(cards: list[dict]) -> dict[str, list[str]]:
    """Ids of already-imported built-in cards whose text differs from data/*.json,
    grouped as {"seed": [...], "exam": [...]}. Drives the Home update prompt."""
    mine = {c["id"]: c for c in cards}

    def changed(built_in, fields):
        return [b["id"] for b in built_in if b["id"] in mine
                and any(mine[b["id"]].get(f) != b.get(f) for f in fields)]

    return {"seed": changed(load_seed(), ("front", "model_answer")),
            "exam": changed(load_exam(), ("front", "model_answer", "mark_scheme"))}


def is_seeded(user_id: str) -> bool:
    return len(db.get_cards(user_id)) > 0


def exam_loaded(cards: list[dict]) -> bool:
    return any(c.get("source") == "exam" for c in cards)
