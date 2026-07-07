from datetime import date

from rfp_alert.dedup import SeenStore
from rfp_alert.models import Opportunity


def _opp(sid: str, title: str = "t", due: date | None = None) -> Opportunity:
    return Opportunity(
        solicitation_id=sid,
        source="test",
        agency="A",
        sub_agency="A",
        notice_type="Solicitation",
        title=title,
        naics=["541511"],
        description_snippet="",
        response_due_date=due,
        posted_date=date(2024, 1, 1),
        url="https://example.com",
    )


def test_new_id_passes(tmp_path):
    store = SeenStore(str(tmp_path / "seen.json")).load()
    o = _opp("abc")
    assert store.filter_new([o]) == [o]


def test_same_id_and_hash_filtered(tmp_path):
    store = SeenStore(str(tmp_path / "seen.json")).load()
    o = _opp("abc")
    store.mark_seen([o])
    store2 = SeenStore(str(tmp_path / "seen.json")).load()
    assert store2.filter_new([_opp("abc")]) == []


def test_same_id_changed_hash_passes(tmp_path):
    store = SeenStore(str(tmp_path / "seen.json")).load()
    store.mark_seen([_opp("abc", title="v1")])
    store2 = SeenStore(str(tmp_path / "seen.json")).load()
    changed = _opp("abc", title="v2")
    assert store2.filter_new([changed]) == [changed]
