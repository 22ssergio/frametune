from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_RULES_PATH = Path(__file__).resolve().parent / "knowledge" / "hardware_rules.json"


@dataclass(frozen=True)
class RuleMatch:
    id: str
    topic: str
    rule: str
    source: str
    score: int


def load_rules(rules_path: Path = DEFAULT_RULES_PATH) -> list[dict[str, Any]]:
    return json.loads(rules_path.read_text(encoding="utf-8"))


def retrieve_rules(
    *,
    vram_mb: int | None,
    is_wsl2: bool,
    query: str = "",
    limit: int = 3,
    rules_path: Path = DEFAULT_RULES_PATH,
) -> list[RuleMatch]:
    rules = load_rules(rules_path)
    terms = {t.strip().lower() for t in query.split() if len(t.strip()) > 2}
    matches: list[RuleMatch] = []

    for item in rules:
        max_vram = item.get("max_vram_mb")
        req_wsl2 = item.get("requires_wsl2")

        # Una regla limitada a VRAM baja no es aplicable cuando la GPU conocida
        # supera ese umbral: evitar que aparezca por coincidencia de texto.
        if max_vram is not None and vram_mb is not None and vram_mb > max_vram:
            continue

        score = 0
        if max_vram is not None and vram_mb is not None:
            score += 3
        if req_wsl2 is True and is_wsl2:
            score += 3
        if terms:
            haystack = f"{item.get('topic', '')} {item.get('rule', '')}".lower()
            score += sum(1 for term in terms if term in haystack)

        if score > 0:
            matches.append(
                RuleMatch(
                    id=item["id"],
                    topic=item["topic"],
                    rule=item["rule"],
                    source=item["source"],
                    score=score,
                )
            )

    matches.sort(key=lambda m: (-m.score, m.id))
    return matches[:limit]
