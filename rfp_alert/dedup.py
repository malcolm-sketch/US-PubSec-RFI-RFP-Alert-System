from __future__ import annotations

import json
import os
from typing import Iterable

from rfp_alert import config
from rfp_alert.models import Opportunity


class SeenStore:
    def __init__(self, path: str = config.STATE_PATH):
        self.path = path
        self._seen: dict[str, str] = {}

    def load(self) -> "SeenStore":
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as f:
                self._seen = json.load(f)
        return self

    def filter_new(self, opps: Iterable[Opportunity]) -> list[Opportunity]:
        out = []
        for opp in opps:
            if self._seen.get(opp.dedup_key()) != opp.content_hash():
                out.append(opp)
        return out

    def mark_seen(self, opps: Iterable[Opportunity]) -> None:
        for opp in opps:
            self._seen[opp.dedup_key()] = opp.content_hash()
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = f"{self.path}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._seen, f, indent=2)
        os.replace(tmp, self.path)
