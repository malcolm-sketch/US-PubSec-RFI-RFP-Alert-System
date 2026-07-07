from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date
from typing import Literal, Optional


@dataclass
class Opportunity:
    solicitation_id: str
    source: str
    agency: str
    sub_agency: str
    notice_type: str
    title: str
    naics: list[str]
    description_snippet: str
    response_due_date: Optional[date]
    posted_date: date
    url: str

    def dedup_key(self) -> str:
        return self.solicitation_id

    def content_hash(self) -> str:
        due = self.response_due_date.isoformat() if self.response_due_date else ""
        payload = f"{self.title}|{due}|{self.notice_type}"
        return hashlib.md5(payload.encode("utf-8")).hexdigest()


SuggestedResponse = Literal["bid", "respond_to_shape", "monitor", "skip"]


@dataclass
class EnrichedOpportunity:
    opportunity: Opportunity
    summary: Optional[str]
    relevance_score: Optional[int]  # 0-5, None if enrichment skipped
    relevance_reasoning: Optional[str]
    suggested_response: SuggestedResponse
    urgent: bool = False
    owner: Optional[dict] = None  # {"owner_name": str, "slack_user_id": str}
