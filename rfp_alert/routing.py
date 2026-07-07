from __future__ import annotations

import logging
from typing import Optional

import yaml

from rfp_alert import config

log = logging.getLogger(__name__)

# TODO: replace with Salesforce Account query — see routing.salesforce_lookup stub


def load_owners(path: str = config.AGENCY_OWNERS_PATH) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError:
        log.warning("agency_owners.yaml not found at %s", path)
        return {}


def lookup_owner(
    agency: str, sub_agency: str, owners: Optional[dict] = None
) -> Optional[dict]:
    owners = owners if owners is not None else load_owners()
    for candidate in (sub_agency, agency):
        if not candidate:
            continue
        c = candidate.upper()
        for key, val in owners.items():
            if key == "default":
                continue
            if key.upper() in c:
                return val
    return owners.get("default")


def salesforce_lookup(agency: str) -> Optional[dict]:
    raise NotImplementedError(
        "Salesforce lookup not wired yet — replace lookup_owner() with an "
        "Account query keyed on agency name once SFDC creds are available."
    )
