"""
Centralized configuration for Intent FX.
Defines paths, constants, and auto-creates required directories.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ──────────────────────────────────────────────
# Base Paths
# ──────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

UPLOADS_DIR = DATA_DIR / "uploads"
PROCESSED_DIR = DATA_DIR / "processed"
METADATA_DIR = DATA_DIR / "metadata"
BACKGROUNDS_DIR = DATA_DIR / "backgrounds"

for directory in [UPLOADS_DIR, PROCESSED_DIR, METADATA_DIR, BACKGROUNDS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# ──────────────────────────────────────────────
# Supported File Types
# ──────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# ──────────────────────────────────────────────
# BiRefNet Configuration
# ──────────────────────────────────────────────
BIREFNET_MODEL_ID = "ZhengPeng7/BiRefNet"

# ──────────────────────────────────────────────
# Compression Configuration
# ──────────────────────────────────────────────
MAX_IMAGE_DIMENSION = 2048  # longest side, in pixels
WEBP_QUALITY = 80

# ──────────────────────────────────────────────
# OpenRouter Configuration
# Vision model via OpenRouter's OpenAI-compatible API. Swap these two
# model strings for a different vision model later (e.g. "anthropic/claude-
# ...", "openai/gpt-4o") -- no provider code changes needed.
# NOTE: the free-tier vision models originally configured here
# (qwen/qwen2.5-vl-32b-instruct:free, meta-llama/llama-3.2-11b-vision-
# instruct:free) were retired by OpenRouter and returned 404s when tested
# live. qwen/qwen2.5-vl-72b-instruct (paid, cheap) was confirmed working
# against a real key; every other free/open candidate tried also 404'd, so
# it's used for both slots until a second working model is found -- the
# fallback currently has no real diversity from the primary.
# ──────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_PRIMARY_MODEL = "qwen/qwen2.5-vl-72b-instruct"
OPENROUTER_FALLBACK_MODEL = "qwen/qwen2.5-vl-72b-instruct"
# Responses are short JSON -- without a cap some models default to their
# max output (tens of thousands of tokens) and the request gets rejected
# by OpenRouter for exceeding the account's remaining credit balance.
OPENROUTER_MAX_TOKENS = 1000

# ──────────────────────────────────────────────
# Classification Prompt
# ──────────────────────────────────────────────
CLASSIFICATION_PROMPT = """Analyze this product image and return a JSON response with the following structure:

{
  "category": "",
  "subcategory": "",
  "primary_color": "",
  "gender": "",
  "pattern": "",
  "material": "",
  "style": "",
  "occasion": "",
  "season": "",
  "confidence": ""
}

Rules:
- Return JSON only
- No markdown formatting (no backticks, no ```json blocks)
- No explanations
- Leave fields blank if uncertain
- confidence should be a decimal between 0 and 1
- style should be a short descriptor (e.g. "casual", "formal", "resort", "athletic")
- occasion should describe where/when this item would be worn (e.g. "beach", "office", "evening", "everyday")
"""

# ──────────────────────────────────────────────
# Intent Mapping Prompt
# ──────────────────────────────────────────────
INTENT_MAPPING_PROMPT = """You are mapping a shopper's search intent onto an existing product catalogue's taxonomy.

Search query: "{query}"

Catalogue vocabulary (the only values that actually exist -- do not invent values outside these lists):
{vocabulary}

Return a JSON response with the following structure:

{{
  "matched_article_types": [],
  "matched_occasions": [],
  "matched_styles": [],
  "background_scene_prompt": ""
}}

Rules:
- Return JSON only
- No markdown formatting (no backticks, no ```json blocks)
- No explanations
- matched_article_types, matched_occasions, matched_styles must only contain values taken from the catalogue vocabulary above
- Leave a list empty if nothing in the vocabulary matches the query
- background_scene_prompt is a short, one-sentence visual description of a background scene matching the search intent, to be used for AI image generation (e.g. "a sunlit sandy beach with a turquoise sea view")
"""

# ──────────────────────────────────────────────
# Background Generation Configuration
# Image-generation-capable model via OpenRouter. Swap for a paid model
# (e.g. Bria, Stability, Adobe Firefly) later by changing this string.
# google/gemini-2.0-flash-exp:free (originally configured) 404'd against a
# live key; google/gemini-2.5-flash-image is confirmed working.
# ──────────────────────────────────────────────
OPENROUTER_IMAGE_MODEL = "google/gemini-2.5-flash-image"
