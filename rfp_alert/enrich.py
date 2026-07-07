from __future__ import annotations

import json
import logging
import os
import re

import anthropic

from rfp_alert import config
from rfp_alert.models import EnrichedOpportunity, Opportunity

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """\
You are a capture analyst for Anthropic, a frontier AI safety company that builds
large language models (Claude), evaluation tooling, and AI safety research. Anthropic
sells API access, enterprise LLM deployments, AI-powered automation, and supports
government AI adoption initiatives.

Given a federal opportunity notice, assess fit for Anthropic and respond with ONLY
a JSON object (no prose, no markdown fences) with these keys:
  summary: one-sentence plain-English summary of what the government wants
  relevance_score: integer 0-5 (5 = directly asks for LLMs/gen-AI; 0 = unrelated)
  relevance_reasoning: one sentence on why
  suggested_response: one of "bid", "respond_to_shape", "monitor", "skip"
"""


def enrich(opps: list[Opportunity]) -> list[EnrichedOpportunity]:
    try:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise RuntimeError("ANTHROPIC_API_KEY not set")
        client = anthropic.Anthropic()
    except Exception as e:
        log.warning("Enrichment skipped: %s", e)
        return [
            EnrichedOpportunity(
                opportunity=o,
                summary=None,
                relevance_score=None,
                relevance_reasoning=None,
                suggested_response="monitor",
                urgent=False,
                owner=None,
            )
            for o in opps
        ]
    return [_enrich_one(client, opp) for opp in opps]


def _enrich_one(client: anthropic.Anthropic, opp: Opportunity) -> EnrichedOpportunity:
    user_content = (
        f"Agency: {opp.agency} / {opp.sub_agency}\n"
        f"Notice type: {opp.notice_type}\n"
        f"Title: {opp.title}\n"
        f"NAICS: {', '.join(opp.naics)}\n"
        f"Due: {opp.response_due_date}\n"
        f"Snippet: {opp.description_snippet}\n"
        f"URL: {opp.url}"
    )
    try:
        resp = client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=500,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_content}],
        )
        text = next((b.text for b in resp.content if b.type == "text"), "")
        data = _parse_json(text)
        return EnrichedOpportunity(
            opportunity=opp,
            summary=str(data.get("summary", opp.title)),
            relevance_score=int(data.get("relevance_score", 0)),
            relevance_reasoning=str(data.get("relevance_reasoning", "")),
            suggested_response=_coerce_response(data.get("suggested_response")),
        )
    except Exception as e:
        log.warning("enrich failed for %s: %s", opp.solicitation_id, e)
        return EnrichedOpportunity(
            opportunity=opp,
            summary=opp.title,
            relevance_score=0,
            relevance_reasoning="enrichment failed",
            suggested_response="monitor",
        )


def _parse_json(text: str) -> dict:
    text = text.strip()
    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()
    return json.loads(text)


def _coerce_response(val) -> str:
    allowed = {"bid", "respond_to_shape", "monitor", "skip"}
    return val if val in allowed else "monitor"
