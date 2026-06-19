import unicodedata
from dataclasses import dataclass, field

from .models import Opportunity, ScoreDimensions, ScoreReason

# ---------------------------------------------------------------------------
# Text normalization
# ---------------------------------------------------------------------------

def _normalize_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in nfkd if unicodedata.category(c) != "Mn")


def _contains(haystack: str, needle: str) -> bool:
    return needle in haystack


def _search_fields(opp: Opportunity) -> list[str]:
    fields = [
        _normalize_text(opp.title),
        _normalize_text(opp.description or ""),
    ]
    for d in opp.descriptors:
        fields.append(_normalize_text(d))
    for lot in opp.lots:
        fields.append(_normalize_text(lot.title))
        fields.append(_normalize_text(lot.description or ""))
    for cpv in opp.cpv_codes:
        fields.append(_normalize_text(cpv))
    return fields


# ---------------------------------------------------------------------------
# Expertise fit
# ---------------------------------------------------------------------------

EXPERTISE_GROUPS: dict[str, list[str]] = {
    "IA": [
        "intelligence artificielle", "ia generative", "ia conversationnelle",
        "apprentissage automatique", "machine learning", "deep learning",
        "nlp", "traitement du langage", "traitement automatique du langage",
        "agent conversationnel", "agents ia", "automatisation intelligente",
        "generative ai", "llm", "modele de langage", "vision par ordinateur",
    ],
    "Data": [
        "gouvernance des donnees", "open data", "donnees ouvertes",
        "visualisation de donnees", "interoperabilite des donnees",
        "plateforme de donnees", "data science", "data engineering",
        "data warehouse", "tableau de bord", "business intelligence",
        "entrepot de donnees", "lac de donnees", "data lake",
        "referentiel de donnees", "qualite des donnees",
    ],
    "Transformation numérique": [
        "transformation numerique", "modernisation des systemes",
        "dematerialisation", "service numerique", "portail numerique",
        "systeme d'information", "urbanisation du si", "refonte numerique",
        "e-administration", "administration numerique",
    ],
    "Tech responsable": [
        "numerique responsable", "ia responsable", "souverainete numerique",
        "cybersecurite", "securite informatique", "protection des donnees",
        "rgpd", "open source", "logiciel libre", "sobriete numerique",
        "eco-conception numerique", "transparence algorithmique",
    ],
    "Produit & UX": [
        "recherche utilisateur", "design de service", "design ux",
        "accessibilite numerique", "experience utilisateur", "ux",
        "design thinking", "parcours utilisateur", "ergonomie",
        "interface utilisateur", "ui/ux", "tests utilisateurs",
    ],
    "Conseil & Accompagnement": [
        "strategie numerique", "amoa", "assistance a maitrise d'ouvrage",
        "conduite du changement", "formation numerique", "acculturation",
        "accompagnement", "audit numerique", "conseil en systemes",
        "assistance a maitrise", "pilotage de projet", "cadrage strategique",
    ],
}

GENERIC_WORDS = {"service", "innovation", "numerique", "informatique", "digital", "projet", "systeme"}


def score_expertise_fit(opp: Opportunity) -> tuple[int, list[ScoreReason], list[ScoreReason]]:
    fields = _search_fields(opp)
    combined = " ".join(fields)

    matched_groups: list[str] = []
    reasons: list[ScoreReason] = []
    penalties: list[ScoreReason] = []

    for group_name, keywords in EXPERTISE_GROUPS.items():
        for kw in keywords:
            if _contains(combined, kw):
                matched_groups.append(group_name)
                reasons.append(ScoreReason(
                    label=f"{group_name} : « {kw} » détecté",
                    strength="strong" if kw in combined[:200] else "medium",
                ))
                break

    base_score = len(matched_groups) * 20
    if len(matched_groups) >= 3:
        base_score += 10

    # Check for pure generic hits — slight penalty if only generic
    if not matched_groups:
        for gw in GENERIC_WORDS:
            if _contains(combined, gw):
                penalties.append(ScoreReason(
                    label=f"Terme générique sans contexte métier : « {gw} »",
                    strength="weak",
                ))
        score = 5
    else:
        score = min(base_score, 100)

    return score, reasons, penalties


# ---------------------------------------------------------------------------
# Impact alignment
# ---------------------------------------------------------------------------

IMPACT_THEMES: dict[str, list[str]] = {
    "Santé & bien-être": [
        "sante", "bien-etre", "prevention sante", "hopital", "medecin",
        "patient", "medico-social", "ehpad", "soin", "dependance",
        "handicap physique", "maladie", "medico",
    ],
    "Éducation & compétences": [
        "education", "formation professionnelle", "competence", "ecole",
        "apprentissage", "enseignement", "universite", "pedagogie",
        "insertion professionnelle", "qualification", "lycee",
    ],
    "Accessibilité & inclusion": [
        "accessibilite", "inclusion", "handicap", "inegalite", "emploi",
        "insertion", "lutte contre les discriminations", "cohesion sociale",
        "populations vulnerables", "solidarite",
    ],
    "Services publics": [
        "service public", "acces aux droits", "demarche administrative",
        "usager", "simplification administrative", "guichet unique",
        "droit des citoyens", "portail citoyen",
    ],
    "Environnement & climat": [
        "environnement", "climat", "energie renouvelable", "biodiversite",
        "dechet", "mobilite durable", "transition ecologique",
        "empreinte carbone", "economie circulaire", "sobriete energetique",
        "pollution", "recyclage",
    ],
    "Tech responsable & gouvernance": [
        "ia responsable", "souverainete numerique", "protection des donnees",
        "transparence algorithmique", "ethique numerique",
        "gouvernance des algorithmes", "securite des donnees publiques",
    ],
}

CONCERN_KEYWORDS = [
    ("surveillance de masse", "Risque de surveillance de masse"),
    ("video surveillance", "Système de vidéosurveillance"),
    ("controle social", "Outil de contrôle social potentiel"),
    ("reconnaissance faciale", "Reconnaissance faciale"),
    ("fichage", "Fichage de populations"),
    ("defense nationale", "Usage défense/sécurité nationale"),
    ("renseignement", "Lié aux services de renseignement"),
]


def score_impact_alignment(opp: Opportunity) -> tuple[int, str, list[str], list[str]]:
    fields = _search_fields(opp)
    combined = " ".join(fields)

    evidence: list[str] = []
    concerns: list[str] = []

    for theme_name, keywords in IMPACT_THEMES.items():
        for kw in keywords:
            if _contains(combined, kw):
                evidence.append(f"{theme_name} : « {kw} » mentionné")
                break

    # BOAMP criteria as supporting evidence
    for crit in opp.procurement_criteria:
        crit_low = _normalize_text(crit)
        if any(w in crit_low for w in ["social", "environnement", "insertion"]):
            evidence.append(f"Critère BOAMP : {crit}")

    # Concerns
    for kw, label in CONCERN_KEYWORDS:
        if _contains(combined, kw):
            concerns.append(label)

    n = len(evidence)
    if n == 0:
        score = 20
        confidence = "low"
    elif n == 1:
        score = 35
        confidence = "low"
    elif n == 2:
        score = 55
        confidence = "medium"
    elif n == 3:
        score = 70
        confidence = "medium"
    else:
        score = min(85 + (n - 4) * 5, 95)
        confidence = "high"

    # Penalties for concerns
    if concerns:
        score = max(score - 15, 0)

    return score, confidence, evidence, concerns


# ---------------------------------------------------------------------------
# Actionability
# ---------------------------------------------------------------------------

SERVICE_KEYWORDS = [
    ("conseil", 15), ("consulting", 15), ("amoa", 20),
    ("assistance a maitrise d'ouvrage", 20), ("assistance a maitrise", 15),
    ("conception", 15), ("design", 10), ("audit", 15),
    ("etude", 10), ("formation", 15), ("accompagnement", 15),
    ("implementation", 15), ("deploiement", 10), ("integration", 10),
    ("developpement logiciel", 15), ("developpement applicatif", 15),
    ("conduite du changement", 15), ("acculturation", 10),
]

HARD_EXCLUSION = [
    "travaux publics", "btp", "genie civil", "construction",
    "batiment", "travaux de voirie", "terrassement",
]

SOFT_EXCLUSION = [
    ("restauration", -20), ("nettoyage", -20), ("transport de personnes", -20),
    ("vehicule", -15), ("assurance", -20), ("maintenance courante", -15),
    ("fourniture de materiel", -30), ("materiel informatique", -25),
    ("equipement informatique", -25), ("consommables", -20),
    ("produits pharmaceutiques", -25), ("medicament", -25),
]


def score_actionability(opp: Opportunity) -> tuple[int, list[ScoreReason], list[ScoreReason]]:
    fields = _search_fields(opp)
    combined = " ".join(fields)

    reasons: list[ScoreReason] = []
    penalties: list[ScoreReason] = []
    score = 50

    # Hard exclusions first
    for kw in HARD_EXCLUSION:
        if _contains(combined, kw):
            penalties.append(ScoreReason(
                label=f"Hors périmètre EA : « {kw} »",
                strength="strong",
            ))
            return max(score - 40, 0), reasons, penalties

    # Contract type signal
    if opp.contract_type:
        ct = _normalize_text(opp.contract_type)
        if "travaux" in ct:
            penalties.append(ScoreReason(label="Type marché : travaux", strength="strong"))
            score -= 30
        elif "fournitures" in ct:
            penalties.append(ScoreReason(label="Type marché : fournitures", strength="strong"))
            score -= 25
        elif "services" in ct:
            reasons.append(ScoreReason(label="Type marché : services", strength="medium"))
            score += 10

    # Service keywords
    for kw, pts in SERVICE_KEYWORDS:
        if _contains(combined, kw):
            reasons.append(ScoreReason(
                label=f"Mission de service : « {kw} »",
                strength="strong" if pts >= 15 else "medium",
            ))
            score += pts

    # Soft exclusions
    for kw, delta in SOFT_EXCLUSION:
        if _contains(combined, kw):
            penalties.append(ScoreReason(
                label=f"Domaine périphérique : « {kw} »",
                strength="medium",
            ))
            score += delta

    # Richness bonuses
    if opp.description:
        score += 5
        reasons.append(ScoreReason(label="Description complète disponible", strength="weak"))
    if opp.lots:
        score += 5
        reasons.append(ScoreReason(label=f"{len(opp.lots)} lot(s) défini(s)", strength="weak"))
    if opp.procurement_document_url:
        score += 5
        reasons.append(ScoreReason(label="Documents de consultation disponibles", strength="weak"))
    if opp.estimated_value:
        score += 5
        reasons.append(ScoreReason(label="Valeur estimée renseignée", strength="weak"))

    return max(0, min(score, 100)), reasons, penalties


# ---------------------------------------------------------------------------
# Urgency
# ---------------------------------------------------------------------------

def score_urgency(days_remaining: int) -> int:
    if days_remaining < 0:
        return 0
    if days_remaining <= 6:
        return 10
    if days_remaining <= 14:
        return 50
    if days_remaining <= 30:
        return 85
    if days_remaining <= 60:
        return 100
    if days_remaining <= 90:
        return 70
    if days_remaining <= 180:
        return 45
    return 25


# ---------------------------------------------------------------------------
# Full scorer
# ---------------------------------------------------------------------------

def score_opportunity(opp: Opportunity) -> Opportunity:
    exp_score, exp_reasons, exp_penalties = score_expertise_fit(opp)
    imp_score, imp_confidence, imp_evidence, imp_concerns = score_impact_alignment(opp)
    act_score, act_reasons, act_penalties = score_actionability(opp)
    urg_score = score_urgency(opp.days_remaining)

    missing: list[str] = []
    if not opp.description:
        missing.append("Description complète non disponible")
    if not opp.cpv_codes:
        missing.append("Codes CPV non renseignés")
    if not opp.estimated_value:
        missing.append("Valeur estimée non renseignée")
    if not opp.lots:
        missing.append("Décomposition en lots non disponible")

    all_reasons = exp_reasons + act_reasons
    all_penalties = exp_penalties + act_penalties

    imp_reason_labels = [ScoreReason(label=e, strength="medium") for e in imp_evidence]
    all_reasons.extend(imp_reason_labels)

    return opp.model_copy(update={
        "score_dimensions": ScoreDimensions(
            expertise_fit=exp_score,
            impact_alignment=imp_score,
            actionability=act_score,
            urgency=urg_score,
        ),
        "impact_confidence": imp_confidence,
        "score_reasons": all_reasons,
        "score_penalties": all_penalties,
        "concerns": imp_concerns,
        "missing_information": missing,
    })
