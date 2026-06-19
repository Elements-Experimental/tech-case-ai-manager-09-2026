import logging
import os

from .config import OPENAI_DEFAULT_MODEL, OPENAI_TIMEOUT
from .models import AIAnalysis, Opportunity

logger = logging.getLogger(__name__)

try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None  # type: ignore[assignment,misc]

_cache: dict[str, AIAnalysis] = {}


class AIAnalysisUnavailableError(Exception):
    pass


class AIAnalysisTimeoutError(Exception):
    pass


def clear_cache() -> None:
    _cache.clear()


def _build_prompt(opp: Opportunity) -> str:
    desc = (opp.description or "")[:2000]
    lots_summary = "; ".join(f"Lot {l.id}: {l.title}" for l in opp.lots[:5]) if opp.lots else "Non défini"
    dimensions = opp.score_dimensions
    return f"""Appel d'offres à analyser :

Titre : {opp.title}
Acheteur : {opp.buyer}
Description : {desc}
Descripteurs : {', '.join(opp.descriptors) or 'Non renseignés'}
Codes CPV : {', '.join(opp.cpv_codes) or 'Non renseignés'}
Lots : {lots_summary}
Critères BOAMP : {', '.join(opp.procurement_criteria) or 'Aucun'}
Scores préliminaires — Expertise: {dimensions.expertise_fit}/100, Impact: {dimensions.impact_alignment}/100, Actionabilité: {dimensions.actionability}/100, Urgence: {dimensions.urgency}/100
Jours restants : {opp.days_remaining}

Fournis une analyse structurée en JSON conforme au schéma demandé."""


async def analyze_opportunity(opp: Opportunity) -> AIAnalysis:
    if opp.id in _cache:
        logger.debug("Returning cached AI analysis for %s", opp.id)
        return _cache[opp.id]

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise AIAnalysisUnavailableError("OPENAI_API_KEY not configured")

    if AsyncOpenAI is None:
        raise AIAnalysisUnavailableError("openai package not available")

    client = AsyncOpenAI(api_key=api_key, timeout=OPENAI_TIMEOUT)
    model = OPENAI_DEFAULT_MODEL

    system_prompt = (
        "Tu es un assistant d'analyse d'appels d'offres publics pour Elements Accelerate, "
        "cabinet de conseil spécialisé en IA, data et transformation numérique responsable. "
        "Analyse l'opportunité suivante et retourne une analyse structurée. "
        "Toutes tes analyses sont préliminaires — Estimation préliminaire — non évalué par Elements Impact. "
        "Réponds uniquement avec le JSON structuré demandé."
    )

    try:
        response = await client.responses.parse(
            model=model,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": _build_prompt(opp)},
            ],
            text_format=AIAnalysis,
        )
        analysis = response.output_parsed
    except Exception as exc:
        exc_name = type(exc).__name__
        if "Timeout" in exc_name or "timeout" in str(exc).lower():
            raise AIAnalysisTimeoutError(f"OpenAI request timed out: {exc}") from exc
        if "APIConnectionError" in exc_name or "connection" in str(exc).lower():
            raise AIAnalysisUnavailableError(f"OpenAI connection error: {exc}") from exc
        raise AIAnalysisUnavailableError(f"OpenAI error: {exc}") from exc

    if analysis is None:
        raise AIAnalysisUnavailableError("OpenAI returned empty structured output")

    _cache[opp.id] = analysis
    logger.info("AI analysis completed for opportunity %s", opp.id)
    return analysis
