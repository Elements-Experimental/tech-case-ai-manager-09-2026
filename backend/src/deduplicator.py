import re
import unicodedata

from .models import Opportunity


def _key(text: str) -> str:
    nfkd = unicodedata.normalize("NFD", text.lower())
    ascii_text = "".join(c for c in nfkd if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", ascii_text)


def deduplicate(opportunities: list[Opportunity]) -> list[Opportunity]:
    if not opportunities:
        return []

    # Sort newest first so we keep the latest version when deduplicating
    sorted_opps = sorted(
        opportunities,
        key=lambda o: (o.publication_date, o.days_remaining),
        reverse=True,
    )

    seen_ids: set[str] = set()
    seen_annonces: set[str] = set()
    seen_buyer_title: set[str] = set()
    result: list[Opportunity] = []

    for opp in sorted_opps:
        # 1. Exact idweb dedup
        if opp.id in seen_ids:
            continue
        seen_ids.add(opp.id)

        # 2. Linked notice dedup (annonce_lie chains)
        linked_key: str | None = None
        # annonce_lie is stored on the raw record; we need to track which
        # chain this notice belongs to. Use source_url pattern or id prefix.
        # As a proxy, use annonces_anterieures stored in the opportunity id if
        # they share a normalized base.
        raw_id_base = opp.id.split("-")[0] if "-" in opp.id else opp.id
        annonce_chain_key = _key(raw_id_base)

        if annonce_chain_key in seen_annonces:
            continue
        seen_annonces.add(annonce_chain_key)

        # 3. Normalized buyer + title dedup
        bt_key = _key(opp.buyer)[:30] + "|" + _key(opp.title)[:60]
        if bt_key in seen_buyer_title:
            continue
        seen_buyer_title.add(bt_key)

        result.append(opp)

    return result
