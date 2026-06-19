from datetime import date, datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.ai_analysis import (
    AIAnalysisTimeoutError,
    AIAnalysisUnavailableError,
    analyze_opportunity,
    clear_cache,
)
from src.models import AIAnalysis, Opportunity, ScoreDimensions


def _make_opp(id="OPP-001") -> Opportunity:
    return Opportunity(
        id=id,
        title="Conseil IA et données",
        description="Mission AMOA intelligence artificielle",
        buyer="Agence Test",
        publication_date=date(2026, 6, 1),
        submission_deadline=datetime(2026, 7, 15, tzinfo=timezone.utc),
        days_remaining=26,
        source_url="https://boamp.fr/1",
        score_dimensions=ScoreDimensions(
            expertise_fit=70, impact_alignment=50, actionability=65, urgency=85
        ),
    )


def _make_analysis() -> AIAnalysis:
    return AIAnalysis(
        summary="Appel d'offres pertinent pour EA",
        expertise_evidence="IA et accompagnement bien alignés",
        impact_evidence="Impact modéré sur les services publics",
        risks="Pas de lots définis, scope flou",
        review_questions=["Quels sont les livrables attendus ?"],
        confidence="medium",
    )


@pytest.fixture(autouse=True)
def reset_cache():
    clear_cache()
    yield
    clear_cache()


class TestAIAnalysis:
    async def test_missing_api_key_raises_unavailable(self, monkeypatch):
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        with pytest.raises(AIAnalysisUnavailableError):
            await analyze_opportunity(_make_opp())

    async def test_successful_analysis_returns_model(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
        analysis = _make_analysis()

        mock_response = MagicMock()
        mock_response.output_parsed = analysis

        mock_client = MagicMock()
        mock_client.responses.parse = AsyncMock(return_value=mock_response)

        with patch("src.ai_analysis.AsyncOpenAI", return_value=mock_client):
            result = await analyze_opportunity(_make_opp())

        assert isinstance(result, AIAnalysis)
        assert result.confidence == "medium"

    async def test_cached_result_not_called_twice(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")
        analysis = _make_analysis()

        mock_response = MagicMock()
        mock_response.output_parsed = analysis
        mock_client = MagicMock()
        mock_client.responses.parse = AsyncMock(return_value=mock_response)

        with patch("src.ai_analysis.AsyncOpenAI", return_value=mock_client):
            await analyze_opportunity(_make_opp("CACHE-TEST"))
            await analyze_opportunity(_make_opp("CACHE-TEST"))

        assert mock_client.responses.parse.call_count == 1

    async def test_timeout_raises_timeout_error(self, monkeypatch):
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test-key")

        import httpx
        mock_client = MagicMock()
        mock_client.responses.parse = AsyncMock(
            side_effect=Exception("ReadTimeout: request timed out")
        )

        with patch("src.ai_analysis.AsyncOpenAI", return_value=mock_client):
            with pytest.raises((AIAnalysisUnavailableError, AIAnalysisTimeoutError)):
                await analyze_opportunity(_make_opp())
