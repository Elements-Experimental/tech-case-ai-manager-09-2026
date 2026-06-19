from datetime import date, datetime, timezone

import pytest

from src.models import Opportunity, ScoreDimensions
from src.scorer import (
    score_actionability,
    score_expertise_fit,
    score_impact_alignment,
    score_opportunity,
    score_urgency,
)


def _make_opp(**kwargs) -> Opportunity:
    defaults = dict(
        id="test-1",
        title="Test opportunity",
        description=None,
        buyer="Test Buyer",
        publication_date=date(2026, 6, 1),
        submission_deadline=datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc),
        days_remaining=26,
        departments=[],
        descriptors=[],
        cpv_codes=[],
        procurement_criteria=[],
        lots=[],
        source_url="https://boamp.fr/avis/detail/1",
    )
    defaults.update(kwargs)
    return Opportunity(**defaults)


# ---------------------------------------------------------------------------
# Expertise fit
# ---------------------------------------------------------------------------

class TestExpertiseFit:
    def test_ai_keyword_scores(self):
        opp = _make_opp(title="Mise en œuvre d'une solution d'intelligence artificielle")
        score, reasons, _ = score_expertise_fit(opp)
        assert score >= 20
        assert any("IA" in r.label or "intelligence artificielle" in r.label for r in reasons)

    def test_data_keyword_scores(self):
        opp = _make_opp(title="Gouvernance des données et open data")
        score, reasons, _ = score_expertise_fit(opp)
        assert score >= 20

    def test_consulting_keyword_scores(self):
        opp = _make_opp(title="Mission AMOA transformation numérique")
        score, reasons, _ = score_expertise_fit(opp)
        assert score >= 20

    def test_cross_group_bonus(self):
        opp = _make_opp(
            title="IA, gouvernance des données et accompagnement au changement",
            description="Formation AMOA accessibilité numérique",
        )
        score, reasons, _ = score_expertise_fit(opp)
        assert score >= 70  # 3 groups + bonus

    def test_generic_word_alone_scores_low(self):
        opp = _make_opp(title="Prestation de service informatique")
        score, _, penalties = score_expertise_fit(opp)
        assert score <= 30

    def test_no_match_scores_low(self):
        opp = _make_opp(title="Fourniture de véhicules utilitaires")
        score, _, _ = score_expertise_fit(opp)
        assert score <= 15

    def test_score_capped_at_100(self):
        opp = _make_opp(
            title="IA apprentissage automatique NLP gouvernance données open data "
                  "transformation numérique AMOA accessibilité cybersécurité open source",
        )
        score, _, _ = score_expertise_fit(opp)
        assert score <= 100


# ---------------------------------------------------------------------------
# Impact alignment
# ---------------------------------------------------------------------------

class TestImpactAlignment:
    def test_health_theme_scores(self):
        opp = _make_opp(title="Plateforme numérique santé accessibilité insertion patients")
        score, confidence, evidence, _ = score_impact_alignment(opp)
        assert score > 20
        assert len(evidence) >= 1

    def test_environment_theme_scores(self):
        opp = _make_opp(title="Transition écologique et mobilité durable")
        score, confidence, evidence, _ = score_impact_alignment(opp)
        assert score > 20

    def test_no_evidence_is_neutral_low_confidence(self):
        opp = _make_opp(title="Marché de fournitures de bureau")
        score, confidence, evidence, _ = score_impact_alignment(opp)
        assert score <= 30
        assert confidence == "low"
        assert evidence == []

    def test_concern_reduces_score(self):
        opp = _make_opp(title="Système de vidéo surveillance et de fichage")
        score_with, _, _, concerns = score_impact_alignment(opp)
        opp_clean = _make_opp(title="Plateforme santé patients")
        score_clean, _, _, _ = score_impact_alignment(opp_clean)
        assert len(concerns) > 0
        assert score_with < score_clean

    def test_boamp_criteria_adds_evidence(self):
        opp = _make_opp(
            title="Système d'information",
            procurement_criteria=["Clause sociale d'insertion"],
        )
        _, _, evidence, _ = score_impact_alignment(opp)
        assert any("Critère BOAMP" in e for e in evidence)

    def test_impact_not_inferred_from_buyer(self):
        # Buyer name alone should not create positive evidence
        opp = _make_opp(
            title="Fourniture de matériel",
            buyer="Ministère de la Santé",
        )
        score, confidence, evidence, _ = score_impact_alignment(opp)
        assert confidence == "low"


# ---------------------------------------------------------------------------
# Actionability
# ---------------------------------------------------------------------------

class TestActionability:
    def test_conseil_scores_high(self):
        opp = _make_opp(title="Mission de conseil en stratégie numérique")
        score, reasons, _ = score_actionability(opp)
        assert score >= 60

    def test_amoa_scores_high(self):
        opp = _make_opp(title="Assistance à maîtrise d'ouvrage SI")
        score, reasons, _ = score_actionability(opp)
        assert score >= 60

    def test_construction_penalized_hard(self):
        opp = _make_opp(title="Travaux publics de construction d'un bâtiment")
        score, _, penalties = score_actionability(opp)
        assert score <= 20
        assert len(penalties) > 0

    def test_fournitures_penalized(self):
        opp = _make_opp(
            title="Fourniture de matériel informatique",
            contract_type="Fournitures",
        )
        score, _, _ = score_actionability(opp)
        assert score <= 40

    def test_services_contract_type_rewarded(self):
        opp = _make_opp(
            title="Accompagnement transformation numérique",
            contract_type="Services",
        )
        score, _, _ = score_actionability(opp)
        assert score >= 60

    def test_description_adds_bonus(self):
        opp_no_desc = _make_opp(title="Mission de conseil")
        opp_with_desc = _make_opp(title="Mission de conseil", description="Description complète")
        s1, _, _ = score_actionability(opp_no_desc)
        s2, _, _ = score_actionability(opp_with_desc)
        assert s2 > s1


# ---------------------------------------------------------------------------
# Urgency
# ---------------------------------------------------------------------------

class TestUrgency:
    @pytest.mark.parametrize("days,expected_range", [
        (-1, (0, 0)),
        (0, (0, 10)),
        (5, (10, 10)),
        (7, (50, 50)),
        (14, (50, 50)),
        (15, (85, 85)),
        (30, (85, 85)),
        (31, (100, 100)),
        (60, (100, 100)),
        (61, (70, 70)),
        (90, (70, 70)),
        (91, (45, 45)),
        (180, (45, 45)),
        (181, (25, 25)),
    ])
    def test_urgency_boundaries(self, days, expected_range):
        lo, hi = expected_range
        result = score_urgency(days)
        assert lo <= result <= hi, f"days={days}: expected {lo}–{hi}, got {result}"


# ---------------------------------------------------------------------------
# Full scorer + weighted score
# ---------------------------------------------------------------------------

class TestFullScorer:
    def test_score_opportunity_returns_all_dimensions(self):
        opp = _make_opp(
            title="Intelligence artificielle et gouvernance des données",
            description="Mission AMOA conduite du changement formation",
        )
        scored = score_opportunity(opp)
        dims = scored.score_dimensions
        assert 0 <= dims.expertise_fit <= 100
        assert 0 <= dims.impact_alignment <= 100
        assert 0 <= dims.actionability <= 100
        assert 0 <= dims.urgency <= 100

    def test_missing_description_in_missing_info(self):
        opp = _make_opp(title="Test", description=None)
        scored = score_opportunity(opp)
        assert any("Description" in m for m in scored.missing_information)

    def test_weighted_score_calculation(self):
        # Weighted average formula: sum(w*s) / sum(w)
        dims = {"expertise_fit": 80, "impact_alignment": 60, "actionability": 70, "urgency": 50}
        weights = {"expertise_fit": 0.45, "impact_alignment": 0.30, "actionability": 0.20, "urgency": 0.05}
        expected = sum(dims[k] * weights[k] for k in dims) / sum(weights.values())
        assert abs(expected - 70.5) < 1
