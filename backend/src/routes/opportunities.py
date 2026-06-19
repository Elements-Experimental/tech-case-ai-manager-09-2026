import logging
from datetime import date, datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from ..ai_analysis import (
    AIAnalysisTimeoutError,
    AIAnalysisUnavailableError,
    analyze_opportunity,
    clear_cache,
)
from ..boamp_client import BOAMPTimeoutError, BOAMPUpstreamError, fetch_candidates
from ..config import CANDIDATE_LIMIT, DEFAULT_WEIGHTS
from ..deduplicator import deduplicate
from ..models import AIAnalysis, Opportunity, OpportunitiesResponse, RankingWeights
from ..normalizer import normalize_record
from ..scorer import score_opportunity

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory store for the last-loaded candidate set (for AI analysis lookups)
_candidate_store: dict[str, Opportunity] = {}


@router.get("/opportunities", response_model=OpportunitiesResponse)
async def get_opportunities(
    published_since: date | None = Query(default=None),
    candidate_limit: int | None = Query(default=None, le=CANDIDATE_LIMIT),
) -> OpportunitiesResponse:
    upstream_warning: str | None = None

    try:
        raw_records = await fetch_candidates(
            published_since=published_since,
            limit=candidate_limit,
        )
    except BOAMPTimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc))
    except BOAMPUpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    candidate_count = len(raw_records)
    normalized: list[Opportunity] = []
    malformed = 0

    for raw in raw_records:
        opp = normalize_record(raw)
        if opp is None:
            malformed += 1
        else:
            normalized.append(opp)

    if malformed > 0:
        logger.warning("%d record(s) could not be normalized", malformed)
        if malformed > candidate_count * 0.2:
            upstream_warning = f"{malformed} annonce(s) ignorée(s) en raison de données incomplètes."

    scored = [score_opportunity(opp) for opp in normalized]
    deduplicated = deduplicate(scored)

    # Update in-memory store; clear AI cache on refresh
    clear_cache()
    _candidate_store.clear()
    for opp in deduplicated:
        _candidate_store[opp.id] = opp

    return OpportunitiesResponse(
        opportunities=deduplicated,
        candidate_count=candidate_count,
        returned_count=len(deduplicated),
        retrieved_at=datetime.now(tz=timezone.utc),
        source="BOAMP",
        upstream_warning=upstream_warning,
        default_ranking_weights=RankingWeights(**DEFAULT_WEIGHTS),
    )


@router.post("/opportunities/{opportunity_id}/ai-analysis", response_model=AIAnalysis)
async def post_ai_analysis(opportunity_id: str) -> AIAnalysis:
    opp = _candidate_store.get(opportunity_id)
    if opp is None:
        raise HTTPException(
            status_code=404,
            detail="Opportunité introuvable dans l'ensemble chargé. Rafraîchissez les données.",
        )

    try:
        return await analyze_opportunity(opp)
    except AIAnalysisUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except AIAnalysisTimeoutError as exc:
        raise HTTPException(status_code=504, detail=str(exc))
