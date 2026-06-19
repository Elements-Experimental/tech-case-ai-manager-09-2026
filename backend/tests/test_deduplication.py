from datetime import date, datetime, timezone

from src.deduplicator import deduplicate
from src.models import Opportunity


def _opp(id, title="Conseil IA", buyer="Acheteur A", days=30, pub_date=None) -> Opportunity:
    return Opportunity(
        id=id,
        title=title,
        buyer=buyer,
        publication_date=pub_date or date(2026, 6, 1),
        submission_deadline=datetime(2026, 7, 15, tzinfo=timezone.utc),
        days_remaining=days,
        source_url=f"https://boamp.fr/{id}",
        score_dimensions={"expertise_fit": 0, "impact_alignment": 0, "actionability": 0, "urgency": 0},
    )


class TestDeduplicate:
    def test_empty_list(self):
        assert deduplicate([]) == []

    def test_single_item_passes_through(self):
        result = deduplicate([_opp("A")])
        assert len(result) == 1

    def test_exact_id_duplicate_removed(self):
        opps = [_opp("A"), _opp("A")]
        result = deduplicate(opps)
        assert len(result) == 1

    def test_different_ids_and_titles_kept(self):
        opps = [
            _opp("A", title="Conseil IA"),
            _opp("B", title="Gouvernance des données"),
            _opp("C", title="Transformation numérique"),
        ]
        result = deduplicate(opps)
        assert len(result) == 3

    def test_same_buyer_and_title_deduped(self):
        # Same normalized buyer + title → keep only one
        opps = [
            _opp("A001", title="Conseil IA Avancée", buyer="Acheteur X"),
            _opp("A002", title="Conseil IA Avancée", buyer="Acheteur X"),
        ]
        result = deduplicate(opps)
        assert len(result) == 1

    def test_different_buyer_same_title_kept(self):
        opps = [
            _opp("A001", title="Conseil IA", buyer="Acheteur X"),
            _opp("B001", title="Conseil IA", buyer="Acheteur Y"),
        ]
        result = deduplicate(opps)
        assert len(result) == 2

    def test_newest_kept_on_dedup(self):
        older = _opp("A001", pub_date=date(2026, 5, 1))
        newer = _opp("A002", pub_date=date(2026, 6, 15))
        # Same normalized buyer + title
        older = older.model_copy(update={"title": "Conseil IA Avancée", "buyer": "Acheteur X"})
        newer = newer.model_copy(update={"title": "Conseil IA Avancée", "buyer": "Acheteur X"})
        result = deduplicate([older, newer])
        assert len(result) == 1
        assert result[0].id == newer.id
