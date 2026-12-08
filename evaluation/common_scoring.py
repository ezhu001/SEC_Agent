"""Version-neutral scoring; raw source enrichment is evaluation-only, never runtime."""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import hashlib
from functools import lru_cache
from pathlib import Path
import warnings

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from evaluation.cases import score


def local(tag):
    return tag.name.split(":")[-1].lower() if tag.name else ""


@lru_cache(maxsize=12)
def source_context(path, digest):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Source changed during independent evaluation")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", XMLParsedAsHTMLWarning)
        soup = BeautifulSoup(raw, "lxml")
    contexts, units = {}, {}
    for ctx in soup.find_all(lambda t: local(t) == "context"):
        def text(name):
            node = ctx.find(lambda t: local(t) == name)
            return node.get_text(strip=True) if node else None
        entity = ctx.find(lambda t: local(t) == "identifier")
        contexts[ctx.get("id")] = {
            "entity_identifier": entity.get_text(strip=True) if entity else None,
            "entity_scheme": entity.get("scheme") if entity else None,
            "start": text("startdate"), "end": text("enddate") or text("instant"),
            "instant": text("instant") is not None,
            "dimensions": {t.get("dimension", "unknown"): t.get_text(strip=True)
                           for t in ctx.find_all(lambda t: local(t) in {"explicitmember", "typedmember"})}}
    for unit in soup.find_all(lambda t: local(t) == "unit"):
        measure = unit.find_all(lambda t: local(t) == "measure")
        units[unit.get("id")] = measure[0].get_text(strip=True).split(":")[-1] if len(measure) == 1 else None
    return soup.find_all("table"), contexts, units


def raw_fact(row, fact, tables, contexts, units):
    """Bind a runtime fact to its reported table/row and raw inline fact."""
    try:
        table = tables[row["table"]]
        rows = [r for r in table.find_all("tr") if r.find_parent("table") is table]
        node_row = rows[row["row"]]
    except (KeyError, IndexError, TypeError):
        return None
    matches = []
    for node in node_row.find_all(lambda t: local(t) == "nonfraction"):
        if node.get("contextref") != fact.get("context_id") or node.get("name") != fact.get("concept"):
            continue
        context = contexts.get(node.get("contextref"), {})
        currency = units.get(node.get("unitref"))
        try:
            value = Decimal(node.get_text("", strip=True).replace(",", "").replace("$", ""))
            if node.get("sign") == "-":
                value = -abs(value)
            scale = int(node.get("scale", 0))
            value *= Decimal(10) ** scale
        except (InvalidOperation, ValueError):
            continue
        raw = {**context, "value": float(value), "scale": scale,
               "unit": "currency" if currency and len(currency) == 3 and currency.isupper() else currency,
               "currency": currency, "concept": node.get("name"), "context_id": node.get("contextref")}
        if all(fact.get(k) == raw.get(k) for k in (
                "concept", "context_id", "value", "scale", "unit", "currency",
                "start", "end", "instant", "dimensions")):
            matches.append(raw)
    return matches[0] if len(matches) == 1 else None


def common_score(case, original):
    # Native strict grade is preserved as a schema/traceability diagnostic.
    native = score(case, original)
    if original.get("final_status") != "SUCCESS":
        return {**native, "comparison_policy": "raw-bound-common-v2", "native_strict_grade": native["grade"]}
    result = deepcopy(original)
    evidence = result.get("final_response", {}).get("evidence", {})
    added, native_complete, checked = [], 0, 0
    raw = None
    for component, row in evidence.items():
        if row.get("filing_hash") != case.source_hash:
            continue
        for fact in row.get("facts", []):
            if fact.get("period") not in case.periods:
                continue
            checked += 1
            native_complete += bool(fact.get("entity_identifier") and fact.get("entity_scheme"))
            if fact.get("entity_identifier") and fact.get("entity_scheme"):
                continue
            raw = raw or source_context(case.source, case.source_hash)
            bound = raw_fact(row, fact, *raw)
            if bound:
                for key in ("entity_identifier", "entity_scheme"):
                    if not fact.get(key):
                        fact[key] = bound[key]
                        added.append({"component": component, "period": fact["period"], "field": key,
                                      "table": row["table"], "row": row["row"], "context_id": fact["context_id"]})
    assessment = score(case, result)
    return {**assessment, "comparison_policy": "raw-bound-common-v2",
            "native_strict_grade": native["grade"], "native_issuer_complete": native_complete,
            "accepted_fact_count": checked, "evaluation_only_raw_joins": added}
