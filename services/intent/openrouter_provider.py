"""
OpenRouter intent-mapping provider.
Calls a text-capable model through OpenRouter's OpenAI-compatible API to
map a free-text search query onto the catalogue's actual taxonomy. The
model id is passed in at construction time so the same class serves as
both the primary and fallback provider (see service.py).
"""

import json

from services.intent.base_provider import IntentMappingProvider


class OpenRouterProvider(IntentMappingProvider):
    """Intent mapping using an OpenRouter-hosted text model."""

    def __init__(self, model_id: str, display_name: str):
        self._model_id = model_id
        self._display_name = display_name
        self._client = None

    @property
    def name(self) -> str:
        return self._display_name

    def _get_client(self):
        if self._client is None:
            from openai import OpenAI

            from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL

            if not OPENROUTER_API_KEY:
                raise RuntimeError("OPENROUTER_API_KEY is not set")

            self._client = OpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=OPENROUTER_API_KEY,
            )
        return self._client

    @staticmethod
    def _parse_json(raw_content: str) -> dict:
        cleaned = raw_content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
            cleaned = cleaned.strip()
        return json.loads(cleaned)

    def map_intent(self, query: str, vocabulary: dict) -> dict:
        from config import INTENT_MAPPING_PROMPT

        client = self._get_client()
        prompt = INTENT_MAPPING_PROMPT.format(
            query=query,
            vocabulary=json.dumps(vocabulary),
        )

        from config import OPENROUTER_MAX_TOKENS

        response = client.chat.completions.create(
            model=self._model_id,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=OPENROUTER_MAX_TOKENS,
        )

        raw_content = response.choices[0].message.content
        return self._parse_json(raw_content)
