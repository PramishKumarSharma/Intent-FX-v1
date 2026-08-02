"""
Metadata storage for ingested SKUs.
One JSON file per SKU under METADATA_DIR.
"""

import json
from typing import Optional

from config import METADATA_DIR


class MetadataStore:
    """Flat-file JSON store for SKU metadata records."""

    def save(self, sku_id: str, record: dict) -> None:
        path = METADATA_DIR / f"{sku_id}.json"
        path.write_text(json.dumps(record, indent=2))

    def get(self, sku_id: str) -> Optional[dict]:
        path = METADATA_DIR / f"{sku_id}.json"
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_all(self) -> list[dict]:
        records = []
        for path in sorted(METADATA_DIR.glob("*.json")):
            record = json.loads(path.read_text())
            record.setdefault("sku_id", path.stem)
            records.append(record)
        return records
