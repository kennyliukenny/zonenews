import json
import logging
import re
from pathlib import Path

import spacy

from zonenews.config import Settings
from zonenews.pipeline.fetcher import RawArticle

logger = logging.getLogger(__name__)

GAZETTEER_FILE = Path(__file__).parent.parent / "data" / "gazetteer.json"


class GeoTagger:
    def __init__(self, settings: Settings):
        logger.info("Loading spaCy model: %s", settings.spacy_model)
        self._nlp = spacy.load(settings.spacy_model)
        self._gazetteer = self._load_gazetteer()
        self._has_api_key = bool(settings.claude_api_key)
        logger.info("Gazetteer loaded with %d entries", len(self._gazetteer))

    @staticmethod
    def _normalize(text: str) -> str:
        return re.sub(r"[^\w\s]", "", text.lower()).strip()

    def _load_gazetteer(self) -> dict[str, list[str]]:
        data = json.loads(GAZETTEER_FILE.read_text())
        # Normalize all keys using the same function used for lookups
        normalized: dict[str, list[str]] = {}
        for k, v in data.items():
            nk = self._normalize(k)
            if nk in normalized:
                # Merge zone slugs if multiple raw keys normalize to the same thing
                existing = set(normalized[nk])
                existing.update(v)
                normalized[nk] = list(existing)
            else:
                normalized[nk] = v
        return normalized

    def _gazetteer_lookup(self, text: str) -> list[str]:
        normalized = self._normalize(text)

        # Exact match first
        if normalized in self._gazetteer:
            return self._gazetteer[normalized]

        # Try without common prefixes/suffixes
        for prefix in ("the ", "north ", "south ", "east ", "west "):
            stripped = normalized.removeprefix(prefix)
            if stripped in self._gazetteer:
                return self._gazetteer[stripped]

        # Word-boundary match: check if any gazetteer key appears as a
        # complete word/phrase in the text (avoid partial substring matches
        # like "stuy" matching inside "bedstuy")
        matches = []
        for key, slugs in self._gazetteer.items():
            if len(key) >= 5 and re.search(
                r"\b" + re.escape(key) + r"\b", normalized
            ):
                matches.extend(slugs)

        return list(set(matches))

    async def tag(self, article: RawArticle) -> list[str]:
        zones: set[str] = set()

        # Layer 1: Source-level default zones
        if article.default_zone_slugs:
            zones.update(article.default_zone_slugs)

        # Layer 2: NLP entity extraction + gazetteer lookup
        text = f"{article.title}. {article.description}"
        doc = self._nlp(text)

        for ent in doc.ents:
            if ent.label_ in ("GPE", "LOC", "FAC", "ORG"):
                matches = self._gazetteer_lookup(ent.text)
                if matches:
                    zones.update(matches)
                    logger.debug(
                        "Entity '%s' (%s) -> zones: %s",
                        ent.text,
                        ent.label_,
                        matches,
                    )

        # Also try direct gazetteer lookup on the raw title
        title_matches = self._gazetteer_lookup(article.title)
        if title_matches:
            zones.update(title_matches)

        # Layer 3: LLM fallback (stubbed)
        if not zones:
            fallback = await self._llm_fallback(article)
            zones.update(fallback)

        return list(zones) if zones else ["citywide"]

    async def _llm_fallback(self, article: RawArticle) -> list[str]:
        if self._has_api_key:
            # Future: call Claude API to classify zones
            # For now, fall through to citywide
            pass
        logger.debug(
            "LLM fallback (stubbed) for: %s -> citywide", article.title
        )
        return ["citywide"]
