from __future__ import annotations

import logging
from datetime import date, datetime
from typing import Optional

import requests

from rfp_alert import config
from rfp_alert.models import Opportunity

log = logging.getLogger(__name__)

SAM_ENDPOINT = "https://api.sam.gov/opportunities/v2/search"


class SamGovSource:
    name = "sam.gov"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or config.SAM_API_KEY
        if not self.api_key:
            raise RuntimeError(
                "SAM_API_KEY not set. Get one at https://api.data.gov/signup/ "
                "(see https://open.gsa.gov/api/get-opportunities-public-api/)."
            )

    def fetch_new(self, since: date) -> list[Opportunity]:
        today = date.today()
        headers = {"X-Api-Key": self.api_key}
        params = {
            "postedFrom": since.strftime("%m/%d/%Y"),
            "postedTo": today.strftime("%m/%d/%Y"),
            "ncode": ",".join(config.NAICS_CODES),
            "limit": 1000,
            "offset": 0,
        }
        results: list[Opportunity] = []
        offset = 0
        total = None
        while True:
            params["offset"] = offset
            resp = requests.get(SAM_ENDPOINT, params=params, headers=headers, timeout=60)
            resp.raise_for_status()
            payload = resp.json()
            if total is None:
                total = payload.get("totalRecords", 0)
                log.info("sam.gov totalRecords=%d", total)
            batch = payload.get("opportunitiesData", []) or []
            for raw in batch:
                opp = self._map(raw)
                if opp and self._notice_type_allowed(opp.notice_type):
                    results.append(opp)
            offset += len(batch)
            if not batch or offset >= total:
                break
        log.info("sam.gov fetched=%d after filtering", len(results))
        return results

    @staticmethod
    def _notice_type_allowed(notice_type: str) -> bool:
        if notice_type in config.NOTICE_TYPES:
            return True
        return config.NOTICE_TYPE_CODES.get(notice_type.lower()) in config.NOTICE_TYPES

    def _map(self, raw: dict) -> Optional[Opportunity]:
        try:
            path = (raw.get("fullParentPathName") or "").split(".")
            agency = path[0].strip() if path else ""
            sub_agency = path[-1].strip() if len(path) > 1 else agency
            naics = raw.get("naicsCode")
            naics_list = [naics] if naics else []
            title = raw.get("title") or ""
            snippet = title[:300]
            if raw.get("additionalInfoLink"):
                snippet = f"{snippet} ({raw['additionalInfoLink']})"[:300]
            return Opportunity(
                solicitation_id=raw.get("noticeId") or "",
                source=self.name,
                agency=agency,
                sub_agency=sub_agency,
                notice_type=raw.get("type") or "",
                title=title,
                naics=naics_list,
                description_snippet=snippet,
                response_due_date=_parse_date(raw.get("responseDeadLine")),
                posted_date=_parse_date(raw.get("postedDate")) or date.today(),
                url=raw.get("uiLink") or "",
            )
        except Exception as e:  # pragma: no cover - defensive
            log.warning("Failed to map SAM record %s: %s", raw.get("noticeId"), e)
            return None


def _parse_date(val: Optional[str]) -> Optional[date]:
    if not val:
        return None
    try:
        return datetime.fromisoformat(val).date()
    except ValueError:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(val, fmt).date()
        except ValueError:
            continue
    return None
