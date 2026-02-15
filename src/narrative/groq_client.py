"""Groq LLM API wrapper."""

import logging
from dataclasses import dataclass

from groq import Groq

from config.settings import Settings

logger = logging.getLogger(__name__)


@dataclass
class NarrativeResult:
    content: str
    model_used: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class GroqNarrativeClient:
    """Groq API üzerinden AI rapor üretimi."""

    def __init__(self, settings: Settings = None):
        settings = settings or Settings()
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = settings.groq_model

    def generate(self, system_prompt: str, user_prompt: str,
                 max_tokens: int = 800, temperature: float = 0.3) -> NarrativeResult:
        """Groq LLM ile metin üret."""
        logger.info("Groq AI rapor üretiliyor (model=%s)...", self.model)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
        )

        result = NarrativeResult(
            content=response.choices[0].message.content,
            model_used=self.model,
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            total_tokens=response.usage.total_tokens,
        )

        logger.info("Rapor üretildi (%d token kullanıldı)", result.total_tokens)
        return result
