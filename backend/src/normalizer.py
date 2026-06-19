import json
import logging
from datetime import date, datetime, timezone

from .config import EXCLUDED_NATURES
from .models import Opportunity, OpportunityLot

logger = logging.getLogger(__name__)

ATTRIBUTION_NATURES = EXCLUDED_NATURES | {"ATTRIBUTION_MARCHE", "AVIS_ATTRIBUTION"}


def normalize_record(raw: dict) -> Opportunity | None:
    try:
        return _normalize(raw)
    except Exception:
        idweb = raw.get("idweb", "?")
        logger.warning("Failed to normalize record %s", idweb, exc_info=True)
        return None


def _normalize(raw: dict) -> Opportunity | None:
    idweb = raw.get("idweb")
    if not idweb:
        return None

    nature = (raw.get("nature") or "").upper()
    if nature in ATTRIBUTION_NATURES:
        return None

    deadline_raw = raw.get("datelimitereponse")
    if not deadline_raw:
        return None

    try:
        submission_deadline = _parse_datetime(deadline_raw)
    except Exception:
        logger.debug("Unparseable deadline for %s: %r", idweb, deadline_raw)
        return None

    today = date.today()
    days_remaining = (submission_deadline.date() - today).days
    if days_remaining < 0:
        return None

    pub_raw = raw.get("dateparution")
    try:
        publication_date = date.fromisoformat(pub_raw[:10]) if pub_raw else today
    except Exception:
        publication_date = today

    buyer = (raw.get("nomacheteur") or "").strip() or "Acheteur non renseigné"
    title = (raw.get("objet") or "").strip() or "Sans titre"

    dept_top = raw.get("code_departement") or ""
    dept_prest = raw.get("code_departement_prestation") or ""
    departments: list[str] = []
    for d in [dept_top, dept_prest]:
        if d and d not in departments:
            departments.append(d)

    desc_code = raw.get("descripteur_code") or ""
    desc_lib = raw.get("descripteur_libelle") or ""
    descriptors: list[str] = []
    if desc_lib:
        for part in desc_lib.split(";"):
            s = part.strip()
            if s and s not in descriptors:
                descriptors.append(s)
    elif desc_code:
        for part in desc_code.split(";"):
            s = part.strip()
            if s and s not in descriptors:
                descriptors.append(s)

    criteres_raw = raw.get("criteres") or ""
    procurement_criteria: list[str] = []
    if criteres_raw:
        for part in criteres_raw.split(";"):
            s = part.strip()
            if s and s not in procurement_criteria:
                procurement_criteria.append(s)

    contract_type = raw.get("type_marche_facette") or None
    procedure_type = raw.get("procedure_libelle") or None
    source_url = raw.get("url_avis") or f"https://www.boamp.fr/avis/detail/{idweb}"

    annonce_lie = raw.get("annonce_lie") or None
    annonces_anterieures_raw = raw.get("annonces_anterieures") or ""
    annonces_anterieures: list[str] = []
    if annonces_anterieures_raw:
        for part in str(annonces_anterieures_raw).split(";"):
            s = part.strip()
            if s:
                annonces_anterieures.append(s)

    donnees = _parse_donnees(raw.get("donnees"))

    description = donnees.get("description") or None
    cpv_codes = donnees.get("cpv_codes", [])
    lots = donnees.get("lots", [])
    location = donnees.get("location") or None
    duration = donnees.get("duration") or None
    estimated_value = donnees.get("estimated_value") or None
    eu_funded = donnees.get("eu_funded")
    sme_suitable = donnees.get("sme_suitable")
    procurement_document_url = donnees.get("procurement_document_url") or None

    return Opportunity(
        id=str(idweb),
        title=title,
        description=description,
        buyer=buyer,
        publication_date=publication_date,
        submission_deadline=submission_deadline,
        days_remaining=days_remaining,
        departments=departments,
        location=location,
        contract_type=contract_type,
        procedure_type=procedure_type,
        descriptors=descriptors,
        cpv_codes=cpv_codes,
        procurement_criteria=procurement_criteria,
        lots=lots,
        duration=duration,
        estimated_value=estimated_value,
        eu_funded=eu_funded,
        sme_suitable=sme_suitable,
        source_url=source_url,
        procurement_document_url=procurement_document_url,
    )


def _parse_donnees(donnees_raw) -> dict:
    result: dict = {
        "description": None,
        "cpv_codes": [],
        "lots": [],
        "location": None,
        "duration": None,
        "estimated_value": None,
        "eu_funded": None,
        "sme_suitable": None,
        "procurement_document_url": None,
    }

    if donnees_raw is None:
        return result

    if isinstance(donnees_raw, str):
        try:
            donnees = json.loads(donnees_raw)
        except (json.JSONDecodeError, ValueError):
            return result
    elif isinstance(donnees_raw, dict):
        donnees = donnees_raw
    else:
        return result

    # --- Description ---
    result["description"] = (
        _deep_get(donnees, "OBJET", "DESCRIPTION")
        or _deep_get(donnees, "description")
        or _deep_get(donnees, "objet", "description")
        or _deep_get(donnees, "DESCRIPTION")
    )

    # --- CPV codes ---
    cpv_codes: list[str] = []
    for path in [
        ["CPV", "CPV_PRINCIPAL", "CODE"],
        ["CPV_COMPLEMENTAIRE"],
        ["codeNomenclature"],
        ["codeCPV"],
        ["CPV_PRINCIPAL"],
    ]:
        val = _deep_get(donnees, *path)
        if val:
            if isinstance(val, list):
                cpv_codes.extend(str(v) for v in val if v)
            elif isinstance(val, str):
                cpv_codes.append(val)
    cpv_obj = donnees.get("CPV") or donnees.get("cpv") or {}
    if isinstance(cpv_obj, dict):
        principal = cpv_obj.get("CPV_PRINCIPAL") or cpv_obj.get("cpv_principal")
        if isinstance(principal, dict):
            code = principal.get("CODE") or principal.get("code")
            if code:
                cpv_codes.append(str(code))
        complementaires = cpv_obj.get("CPV_COMPLEMENTAIRE") or []
        if isinstance(complementaires, list):
            for c in complementaires:
                if isinstance(c, dict):
                    code = c.get("CODE") or c.get("code")
                    if code:
                        cpv_codes.append(str(code))
    result["cpv_codes"] = list(dict.fromkeys(cpv_codes))

    # --- Lots ---
    lots_raw = (
        _deep_get(donnees, "OBJECT_CONTRACT", "LOT_DIVISION", "LOT")
        or _deep_get(donnees, "lots")
        or _deep_get(donnees, "LOT")
        or []
    )
    if isinstance(lots_raw, dict):
        lots_raw = [lots_raw]
    lots: list[OpportunityLot] = []
    if isinstance(lots_raw, list):
        for i, lot in enumerate(lots_raw):
            if not isinstance(lot, dict):
                continue
            lot_id = str(
                _deep_get(lot, "LOT_NO")
                or _deep_get(lot, "id")
                or _deep_get(lot, "numero")
                or (i + 1)
            )
            lot_title = (
                _deep_get(lot, "TITLE")
                or _deep_get(lot, "titre")
                or _deep_get(lot, "intitule")
                or f"Lot {lot_id}"
            )
            lot_desc = _deep_get(lot, "SHORT_DESCR") or _deep_get(lot, "description")
            lot_val = _deep_get(lot, "VAL_OBJECT") or _deep_get(lot, "valeurEstimee")
            if lot_val is not None:
                lot_val = str(lot_val)
            lot_cpvs: list[str] = []
            lot_cpv_raw = _deep_get(lot, "CPV_MAIN", "CPV_CODE", "CODE") or _deep_get(lot, "codeCPV")
            if lot_cpv_raw:
                lot_cpvs.append(str(lot_cpv_raw))
            lots.append(
                OpportunityLot(
                    id=lot_id,
                    title=str(lot_title),
                    description=str(lot_desc) if lot_desc else None,
                    estimated_value=lot_val,
                    cpv_codes=lot_cpvs,
                )
            )
    result["lots"] = lots

    # --- Location ---
    result["location"] = (
        _deep_get(donnees, "OBJECT_CONTRACT", "PLACE_OF_PERFORMANCE", "NUTS", "#text")
        or _deep_get(donnees, "lieuExecution")
        or _deep_get(donnees, "PERFORMANCE_OF_CONTRACT", "PLACE_OF_PERFORMANCE", "ADDRESS", "TOWN")
    )

    # --- Duration ---
    months = (
        _deep_get(donnees, "OBJECT_CONTRACT", "DURATION_CONTRACT_FRAMEWORK_DYNAMIC_PURCHASING_SYSTEM", "DURATION_IN_MONTHS")
        or _deep_get(donnees, "dureeMois")
    )
    days_dur = (
        _deep_get(donnees, "OBJECT_CONTRACT", "DURATION_CONTRACT_FRAMEWORK_DYNAMIC_PURCHASING_SYSTEM", "DURATION_IN_DAYS")
        or _deep_get(donnees, "dureeJours")
    )
    if months:
        result["duration"] = f"{months} mois"
    elif days_dur:
        result["duration"] = f"{days_dur} jours"

    # --- Estimated value ---
    val = (
        _deep_get(donnees, "OBJECT_CONTRACT", "VAL_ESTIMATED_TOTAL")
        or _deep_get(donnees, "valeurEstimee")
        or _deep_get(donnees, "montantEstime")
    )
    if val is not None:
        currency = (
            _deep_get(donnees, "OBJECT_CONTRACT", "VAL_ESTIMATED_TOTAL", "CURRENCY")
            or "EUR"
        )
        result["estimated_value"] = f"{val} {currency}"

    # --- EU funded ---
    eu_raw = (
        _deep_get(donnees, "COMPLEMENTARY_INFO", "EUFUNDS", "EU_PROGRAMME")
        or _deep_get(donnees, "financementEuropeen")
    )
    if eu_raw is not None:
        if isinstance(eu_raw, bool):
            result["eu_funded"] = eu_raw
        elif isinstance(eu_raw, str):
            result["eu_funded"] = eu_raw.upper() not in ("NON", "NO", "FALSE", "")

    # --- SME suitability ---
    sme_raw = (
        _deep_get(donnees, "OBJECT_CONTRACT", "RESERVED_CONTRACTS")
        or _deep_get(donnees, "marcheSuitable")
        or _deep_get(donnees, "reserveMarchePME")
    )
    if sme_raw is not None:
        if isinstance(sme_raw, bool):
            result["sme_suitable"] = sme_raw
        elif isinstance(sme_raw, str):
            result["sme_suitable"] = sme_raw.upper() not in ("NON", "NO", "FALSE", "")

    # --- Procurement document URL ---
    result["procurement_document_url"] = (
        _deep_get(donnees, "CONTRACTING_BODY", "URL_DOCUMENT")
        or _deep_get(donnees, "urlDocument")
        or _deep_get(donnees, "urlAccesDocuments")
        or _deep_get(donnees, "URL_PARTICIPATION")
    )

    return result


def _deep_get(d: dict, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
        if d is None:
            return None
    return d


def _parse_datetime(raw: str) -> datetime:
    raw = raw.strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(raw[:len(fmt) - 2] if fmt.endswith("%z") else raw[:19], fmt.replace("%z", ""))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue
    # Last resort: just parse the date part
    dt = datetime.fromisoformat(raw[:10])
    return dt.replace(tzinfo=timezone.utc)
