import json
from datetime import date, timedelta

import pytest

from src.normalizer import normalize_record


def _future_deadline():
    return (date.today() + timedelta(days=30)).isoformat() + "T12:00:00"


def _base_raw(**kwargs):
    base = {
        "idweb": "TEST-001",
        "objet": "Prestation de conseil en IA",
        "nomacheteur": "Ministère du Numérique",
        "dateparution": date.today().isoformat(),
        "datelimitereponse": _future_deadline(),
        "nature": "AO",
        "nature_libelle": "Appel d'offres ouvert",
        "type_marche_facette": "Services",
        "descripteur_code": "7200",
        "descripteur_libelle": "Informatique",
        "criteres": "",
        "code_departement": "75",
        "code_departement_prestation": "75",
        "procedure_libelle": "Procédure ouverte",
        "etat": "PUBLIE",
        "annonce_lie": None,
        "annonces_anterieures": "",
        "url_avis": "https://boamp.fr/avis/detail/TEST-001",
        "donnees": None,
    }
    base.update(kwargs)
    return base


class TestNormalizerBasic:
    def test_valid_record_normalizes(self):
        raw = _base_raw()
        opp = normalize_record(raw)
        assert opp is not None
        assert opp.id == "TEST-001"
        assert opp.title == "Prestation de conseil en IA"
        assert opp.buyer == "Ministère du Numérique"
        assert opp.days_remaining >= 0

    def test_missing_deadline_returns_none(self):
        raw = _base_raw(datelimitereponse=None)
        assert normalize_record(raw) is None

    def test_past_deadline_returns_none(self):
        raw = _base_raw(datelimitereponse="2020-01-01T12:00:00")
        assert normalize_record(raw) is None

    def test_attribution_nature_excluded(self):
        for nature in ["ATTRIBUTION", "RESULTAT", "RECTIFICATIF"]:
            raw = _base_raw(nature=nature)
            assert normalize_record(raw) is None, f"Should exclude nature={nature}"

    def test_missing_idweb_returns_none(self):
        raw = _base_raw(idweb=None)
        assert normalize_record(raw) is None

    def test_buyer_fallback(self):
        raw = _base_raw(nomacheteur=None)
        opp = normalize_record(raw)
        assert opp is not None
        assert opp.buyer == "Acheteur non renseigné"

    def test_days_remaining_computed(self):
        raw = _base_raw()
        opp = normalize_record(raw)
        assert opp is not None
        assert 25 <= opp.days_remaining <= 35


class TestNormalizerEForms:
    def test_eforms_donnees_description(self):
        donnees = {
            "OBJET": {
                "DESCRIPTION": "Description détaillée du marché eForms"
            },
            "CPV": {
                "CPV_PRINCIPAL": {"CODE": "72000000"}
            }
        }
        raw = _base_raw(donnees=json.dumps(donnees))
        opp = normalize_record(raw)
        assert opp is not None
        assert "eForms" in (opp.description or "")
        assert "72000000" in opp.cpv_codes

    def test_eforms_lots(self):
        donnees = {
            "OBJECT_CONTRACT": {
                "LOT_DIVISION": {
                    "LOT": [
                        {"LOT_NO": "1", "TITLE": "Lot 1 IA", "SHORT_DESCR": "Développement"},
                        {"LOT_NO": "2", "TITLE": "Lot 2 Data"},
                    ]
                }
            }
        }
        raw = _base_raw(donnees=json.dumps(donnees))
        opp = normalize_record(raw)
        assert opp is not None
        assert len(opp.lots) == 2
        assert opp.lots[0].title == "Lot 1 IA"


class TestNormalizerLegacy:
    def test_legacy_flat_description(self):
        donnees = {
            "description": "Description legacy",
            "codeCPV": "72200000",
        }
        raw = _base_raw(donnees=json.dumps(donnees))
        opp = normalize_record(raw)
        assert opp is not None
        assert opp.description == "Description legacy"
        assert "72200000" in opp.cpv_codes

    def test_legacy_duration_months(self):
        donnees = {"dureeMois": 12}
        raw = _base_raw(donnees=json.dumps(donnees))
        opp = normalize_record(raw)
        assert opp is not None
        assert opp.duration == "12 mois"


class TestNormalizerRobustness:
    def test_malformed_donnees_json_still_returns_opportunity(self):
        raw = _base_raw(donnees="{not valid json!!!")
        opp = normalize_record(raw)
        assert opp is not None
        assert opp.description is None
        assert opp.cpv_codes == []

    def test_none_donnees_still_normalizes(self):
        raw = _base_raw(donnees=None)
        opp = normalize_record(raw)
        assert opp is not None

    def test_exception_in_record_returns_none(self):
        # Completely broken record
        opp = normalize_record({"idweb": "broken", "datelimitereponse": "not-a-date"})
        assert opp is None
