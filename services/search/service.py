"""
Search service orchestrator.
Maps a free-text intent onto the catalogue's actual taxonomy, then scores
and ranks stored SKUs against the matched attributes. Optionally composites
each result's product image onto an intent-matched background scene.
"""

from PIL import Image

from services.background_generation.service import BackgroundGenerationService
from services.compositing.service import CompositingService
from services.compression.service import CompressionService
from services.intent.service import IntentMappingService
from services.storage.metadata_store import MetadataStore


class SearchService:
    """Intent-based search over ingested catalogue metadata."""

    _SCORED_FIELDS = ("category", "subcategory", "style", "occasion")

    def __init__(self):
        self._intent_mapping = IntentMappingService()
        self._metadata_store = MetadataStore()
        self._background_generation = BackgroundGenerationService()
        self._compositing = CompositingService()
        self._compression = CompressionService()

    @staticmethod
    def _build_vocabulary(records: list) -> dict:
        vocabulary = {field: set() for field in SearchService._SCORED_FIELDS}
        for record in records:
            attributes = record.get("attributes", {})
            for field in vocabulary:
                value = attributes.get(field)
                if value:
                    vocabulary[field].add(value)
        return {field: sorted(values) for field, values in vocabulary.items()}

    @staticmethod
    def _score(record: dict, mapping: dict) -> int:
        attributes = record.get("attributes", {})
        targets = set()
        for key in ("matched_article_types", "matched_occasions", "matched_styles"):
            targets.update(v.strip().lower() for v in mapping.get(key, []))

        score = 0
        for field in SearchService._SCORED_FIELDS:
            # Fields outside _SCORED_FIELDS (e.g. confidence, a float) are
            # never touched, so only string-typed attributes reach here.
            value = str(attributes.get(field) or "").strip().lower()
            if value and any(target in value or value in target for target in targets):
                score += 1
        return score

    def search(self, query: str) -> dict:
        """
        Rank stored SKUs against a free-text intent query. Cheap -- no
        image generation.

        Returns:
            dict with keys:
                - query: str
                - intent: the raw IntentMappingService.process result
                - results: list of metadata records with a "match_score"
                    field, sorted descending, empty if nothing matches
        """
        records = self._metadata_store.list_all()
        vocabulary = self._build_vocabulary(records)
        intent_result = self._intent_mapping.process(query, vocabulary)
        mapping = intent_result["mapping"]

        scored = []
        for record in records:
            score = self._score(record, mapping)
            if score > 0:
                scored.append({**record, "match_score": score})
        scored.sort(key=lambda r: r["match_score"], reverse=True)

        return {"query": query, "intent": intent_result, "results": scored}

    def search_with_backgrounds(self, query: str) -> dict:
        """
        Same as search(), but composites each result's product image onto
        an intent-matched background scene. Expensive -- generates or
        reuses a cached background image and re-encodes each result.
        """
        search_result = self.search(query)
        scene_prompt = search_result["intent"]["mapping"].get("background_scene_prompt", "")

        background = None
        if scene_prompt:
            background = self._background_generation.process(scene_prompt)["image"]

        for result in search_result["results"]:
            image_path = result.get("image_path")
            if not background or not image_path:
                continue
            product = Image.open(image_path).convert("RGBA")
            composited = self._compositing.composite(product, background)
            compressed = self._compression.process(composited)
            result["composited_image_bytes"] = compressed["bytes"]
            result["composited_image_mime_type"] = compressed["mime_type"]

        return search_result
