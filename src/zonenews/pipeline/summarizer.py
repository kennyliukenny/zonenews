import logging
import re
from dataclasses import dataclass

import spacy

from zonenews.config import Settings
from zonenews.pipeline.fetcher import RawArticle

logger = logging.getLogger(__name__)


@dataclass
class NewsBite:
    headline: str
    summary: str
    why_it_matters: str | None = None


class Summarizer:
    def __init__(self, settings: Settings):
        self._api_key = settings.claude_api_key
        self._is_live = bool(self._api_key)
        self._nlp = spacy.load(settings.spacy_model)
        if self._is_live:
            logger.info("Summarizer: Claude API mode (live)")
        else:
            logger.info("Summarizer: stub mode (no API key)")

    async def summarize(self, article: RawArticle) -> NewsBite:
        if self._is_live:
            return await self._call_claude(article)
        return self._stub_summarize(article)

    def _stub_summarize(self, article: RawArticle) -> NewsBite:
        clean_text = article.description.strip()
        if not clean_text:
            return NewsBite(headline=article.title, summary=article.title)

        # Use spaCy for sentence segmentation
        doc = self._nlp(clean_text)
        sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]
        summary_sentences = sentences[:3]
        summary = " ".join(summary_sentences) if summary_sentences else clean_text[:300]

        return NewsBite(
            headline=article.title,
            summary=summary,
            why_it_matters=None,
        )

    async def _call_claude(self, article: RawArticle) -> NewsBite:
        # Future: implement with anthropic SDK
        # Prompt: generate headline (8-12 words), summary (2-3 sentences),
        # optional why_it_matters (1 sentence)
        logger.warning("Claude API summarization not yet implemented")
        return self._stub_summarize(article)
