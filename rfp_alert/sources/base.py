from __future__ import annotations

from datetime import date
from typing import Protocol

from rfp_alert.models import Opportunity


class Source(Protocol):
    """A federal opportunity source.

    Implement for eBuy, DIBBS, agency forecasts later.
    """

    name: str

    def fetch_new(self, since: date) -> list[Opportunity]:
        ...
