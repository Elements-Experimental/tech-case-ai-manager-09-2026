import os

BOAMP_URL = "https://boamp-datadila.opendatasoft.com/api/explore/v2.1/catalog/datasets/boamp/records"

CANDIDATE_LIMIT = 200
LOOKBACK_DAYS = 45

BOAMP_CONNECT_TIMEOUT = 5.0
BOAMP_RESPONSE_TIMEOUT = 30.0
OPENAI_TIMEOUT = 60.0

SCORE_THRESHOLD = 55

OPENAI_DEFAULT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1")

DEFAULT_WEIGHTS = {
    "expertise_fit": 0.45,
    "impact_alignment": 0.30,
    "actionability": 0.20,
    "urgency": 0.05,
}

EXCLUDED_NATURES = {"ATTRIBUTION", "RESULTAT", "RECTIFICATIF", "CORRIGENDUM"}

BOAMP_FIELDS = ",".join([
    "idweb",
    "objet",
    "nomacheteur",
    "dateparution",
    "datelimitereponse",
    "nature",
    "nature_libelle",
    "type_marche_facette",
    "descripteur_code",
    "descripteur_libelle",
    "criteres",
    "code_departement",
    "code_departement_prestation",
    "procedure_libelle",
    "etat",
    "annonce_lie",
    "annonces_anterieures",
    "url_avis",
    "donnees",
])
