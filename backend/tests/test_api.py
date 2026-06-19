import json
from datetime import date, timedelta

import httpx
import pytest
import respx
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def _future_date(days=30):
    return (date.today() + timedelta(days=days)).isoformat()


def _make_boamp_record(idweb="MOCK-001"):
    future = (date.today() + timedelta(days=30)).isoformat() + "T12:00:00"
    return {
        "idweb": idweb,
        "objet": "Conseil en intelligence artificielle",
        "nomacheteur": "Agence Test",
        "dateparution": date.today().isoformat(),
        "datelimitereponse": future,
        "nature": "AO",
        "nature_libelle": "Appel d'offres ouvert",
        "type_marche_facette": "Services",
        "descripteur_code": "7200",
        "descripteur_libelle": "Services informatiques",
        "criteres": "",
        "code_departement": "75",
        "code_departement_prestation": "75",
        "procedure_libelle": "Procédure ouverte",
        "etat": "PUBLIE",
        "annonce_lie": None,
        "annonces_anterieures": "",
        "url_avis": f"https://boamp.fr/avis/detail/{idweb}",
        "donnees": json.dumps({
            "description": "Mission de conseil en intelligence artificielle et accompagnement",
        }),
    }


BOAMP_URL = "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records"


class TestHealth:
    def test_health_returns_ok(self):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestGetOpportunities:
    @respx.mock
    def test_success_returns_opportunities(self):
        mock_response = {
            "results": [_make_boamp_record("MOCK-001"), _make_boamp_record("MOCK-002")],
            "total_count": 2,
        }
        respx.get(BOAMP_URL).mock(return_value=httpx.Response(200, json=mock_response))

        response = client.get("/api/opportunities")
        assert response.status_code == 200
        data = response.json()
        assert "opportunities" in data
        assert "candidate_count" in data
        assert data["source"] == "BOAMP"
        assert isinstance(data["default_ranking_weights"], dict)

    @respx.mock
    def test_boamp_timeout_returns_504(self):
        respx.get(BOAMP_URL).mock(side_effect=httpx.TimeoutException("timeout"))
        response = client.get("/api/opportunities")
        assert response.status_code == 504

    @respx.mock
    def test_boamp_500_returns_502(self):
        respx.get(BOAMP_URL).mock(return_value=httpx.Response(500, text="Internal Server Error"))
        response = client.get("/api/opportunities")
        assert response.status_code == 502

    def test_invalid_query_param_returns_422(self):
        response = client.get("/api/opportunities?published_since=not-a-date")
        assert response.status_code == 422

    @respx.mock
    def test_empty_boamp_returns_empty_list(self):
        respx.get(BOAMP_URL).mock(return_value=httpx.Response(200, json={"results": [], "total_count": 0}))
        response = client.get("/api/opportunities")
        assert response.status_code == 200
        data = response.json()
        assert data["opportunities"] == []
        assert data["candidate_count"] == 0

    @respx.mock
    def test_malformed_record_does_not_break_response(self):
        mock_response = {
            "results": [
                _make_boamp_record("GOOD-001"),
                {"idweb": None, "objet": "broken"},  # malformed
            ],
            "total_count": 2,
        }
        respx.get(BOAMP_URL).mock(return_value=httpx.Response(200, json=mock_response))
        response = client.get("/api/opportunities")
        assert response.status_code == 200
        data = response.json()
        assert len(data["opportunities"]) >= 1


class TestAIAnalysis:
    def test_ai_analysis_404_when_not_loaded(self):
        response = client.post("/api/opportunities/NONEXISTENT-999/ai-analysis")
        assert response.status_code == 404

    @respx.mock
    def test_ai_analysis_503_when_no_api_key(self, monkeypatch):
        # Load an opportunity first
        mock_response = {
            "results": [_make_boamp_record("AI-TEST-001")],
            "total_count": 1,
        }
        respx.get(BOAMP_URL).mock(return_value=httpx.Response(200, json=mock_response))
        client.get("/api/opportunities")

        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        response = client.post("/api/opportunities/AI-TEST-001/ai-analysis")
        assert response.status_code == 503
