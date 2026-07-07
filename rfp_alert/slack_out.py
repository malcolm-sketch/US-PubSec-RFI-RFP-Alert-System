from __future__ import annotations

from collections import defaultdict
from datetime import date

from slack_sdk import WebClient

from rfp_alert import config
from rfp_alert.models import EnrichedOpportunity


def format_digest(enriched: list[EnrichedOpportunity]) -> str:
    if not enriched:
        return f"*Federal RFI/RFP digest — {date.today().isoformat()}*\n\nNo new opportunities."
    by_agency: dict[str, list[EnrichedOpportunity]] = defaultdict(list)
    for e in enriched:
        by_agency[e.opportunity.agency or "UNKNOWN"].append(e)
    lines = [
        f"*Federal RFI/RFP digest — {date.today().isoformat()}* ({len(enriched)} new)",
        "",
    ]
    for agency in sorted(by_agency):
        lines.append(f"*{agency}*")
        for e in sorted(
            by_agency[agency],
            key=lambda x: (x.relevance_score if x.relevance_score is not None else -1),
            reverse=True,
        ):
            lines.append(_format_line(e))
            lines.append(f"    _{e.summary if e.summary is not None else '(not enriched)'}_")
        lines.append("")
    return "\n".join(lines)


def _format_line(e: EnrichedOpportunity) -> str:
    opp = e.opportunity
    due = opp.response_due_date.isoformat() if opp.response_due_date else "n/a"
    urgent = " ⚠️URGENT" if e.urgent else ""
    owner = f" — owner: @{e.owner['owner_name']}" if e.owner else ""
    score = e.relevance_score if e.relevance_score is not None else "?"
    return (
        f"  [{score}/5] *{opp.title}* ({opp.notice_type}) — due {due}{urgent}"
        f" — <{opp.url}|view>{owner} — _suggested: {e.suggested_response}_"
    )


def format_dm(e: EnrichedOpportunity) -> str:
    opp = e.opportunity
    due = opp.response_due_date.isoformat() if opp.response_due_date else "n/a"
    urgent = " ⚠️URGENT" if e.urgent else ""
    return (
        f"New {opp.notice_type} in your patch:{urgent}\n"
        f"*{opp.title}*\n"
        f"{opp.agency} / {opp.sub_agency} — due {due}\n"
        f"[{e.relevance_score if e.relevance_score is not None else '?'}/5] "
        f"{e.summary if e.summary is not None else '(not enriched)'}\n"
        f"Suggested: *{e.suggested_response}* — <{opp.url}|view on SAM.gov>"
    )


def _client() -> WebClient:
    if not config.SLACK_BOT_TOKEN:
        raise RuntimeError("SLACK_BOT_TOKEN not set")
    return WebClient(token=config.SLACK_BOT_TOKEN)


def post_digest(text: str) -> None:
    if not config.SLACK_CHANNEL_ID:
        raise RuntimeError("SLACK_CHANNEL_ID not set")
    _client().chat_postMessage(channel=config.SLACK_CHANNEL_ID, text=text)


def dm_owner(slack_user_id: str, text: str) -> None:
    _client().chat_postMessage(channel=slack_user_id, text=text)
