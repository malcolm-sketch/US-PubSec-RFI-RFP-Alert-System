from __future__ import annotations

import argparse
import logging
from datetime import date, timedelta

from rfp_alert import config
from rfp_alert.dedup import SeenStore
from rfp_alert.enrich import enrich
from rfp_alert.routing import load_owners, lookup_owner
from rfp_alert.slack_out import dm_owner, format_digest, format_dm, post_digest
from rfp_alert.sources.sam import SamGovSource
from rfp_alert.urgency import is_urgent

log = logging.getLogger(__name__)


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    parser = argparse.ArgumentParser(prog="rfp_alert")
    parser.add_argument("--dry-run", action="store_true", help="print digest, don't post or persist")
    parser.add_argument("--since-hours", type=int, default=config.LOOKBACK_HOURS)
    parser.add_argument("--limit", type=int, default=None, help="cap opportunities (testing)")
    args = parser.parse_args(argv)

    since = date.today() - timedelta(hours=args.since_hours)

    source = SamGovSource()
    opps = source.fetch_new(since)
    log.info("fetched=%d", len(opps))

    store = SeenStore().load()
    new_opps = store.filter_new(opps)
    log.info("new_after_dedup=%d", len(new_opps))

    if args.limit:
        new_opps = new_opps[: args.limit]
        log.info("limited=%d", len(new_opps))

    enriched = enrich(new_opps)

    owners = load_owners()
    for e in enriched:
        e.urgent = is_urgent(e.opportunity.response_due_date)
        e.owner = lookup_owner(e.opportunity.agency, e.opportunity.sub_agency, owners)
    log.info("enriched=%d urgent=%d", len(enriched), sum(1 for e in enriched if e.urgent))

    digest = format_digest(enriched)
    dm_targets = [
        e
        for e in enriched
        if e.urgent or (e.relevance_score is not None and e.relevance_score >= 4)
    ]

    if args.dry_run:
        print(digest)
        for e in dm_targets:
            uid = e.owner.get("slack_user_id") if e.owner else None
            print(f"\n--- would DM {uid or '(no owner)'} ---")
            print(format_dm(e))
        return 0

    post_digest(digest)
    for e in dm_targets:
        if e.owner and e.owner.get("slack_user_id"):
            dm_owner(e.owner["slack_user_id"], format_dm(e))
    store.mark_seen(new_opps)
    log.info("posted digest, sent %d DMs, persisted state", len(dm_targets))
    return 0
