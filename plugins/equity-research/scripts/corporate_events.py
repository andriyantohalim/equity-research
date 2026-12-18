"""Validate a point-in-time corporate event ledger; no implied source verification."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from schema_validator import validate_contract
from regulatory_guard import check_tree


def timestamp(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("Offset-aware timestamp required")
    return t


def validate(payload):
    check_tree(payload)
    issues = validate_contract("inputs/corporate-events.schema.json", payload)
    if issues:
        raise ValueError("Corporate event schema: " + str(issues[0]))
    cutoff = timestamp(payload["as_of"])
    sources = {}
    for s in payload["sources"]:
        if s["id"] in sources or timestamp(s["available_at"]) > cutoff:
            raise ValueError("Duplicate or future source")
        sources[s["id"]] = timestamp(s["available_at"])
    def check_sources(ids, at):
        if any(i not in sources or sources[i] > at for i in ids):
            raise ValueError("Unresolved or not-yet-available source")
    seen, updates, kinds = set(), set(), {}
    latest = {}
    for e in payload["events"]:
        at = timestamp(e["available_at"])
        case = e["case_id"]
        if e["id"] in seen or (case, at) in updates or at > cutoff:
            raise ValueError("Duplicate, ambiguous or future event update")
        if case in kinds and kinds[case] != e["kind"]:
            raise ValueError("Inconsistent event kind for case")
        kinds[case] = e["kind"]
        seen.add(e["id"]); updates.add((case, at))
        if e["announced_at"] is not None and timestamp(e["announced_at"]) > at:
            raise ValueError("Announcement after availability")
        check_sources(e["source_ids"], at)
        for o in e["observations"].values():
            when = timestamp(o["available_at"])
            if when > cutoff:
                raise ValueError("Future observation")
            check_sources(o["source_ids"], when)
        if case not in latest or at > timestamp(latest[case]["available_at"]):
            latest[case] = e
    if payload["coverage"] == "complete" and not sources:
        raise ValueError("Complete coverage requires dated evidence")
    if payload["coverage"] == "blocked" and (payload["events"] or payload.get("market_study")):
        raise ValueError("Blocked coverage cannot contain assessed events")
    return sorted(latest.values(), key=lambda e: (timestamp(e["available_at"]), e["id"]), reverse=True)


def calculate(payload):
    latest = validate(payload)
    from transaction_analysis import calculate as transactions
    from restructuring_analysis import calculate as restructuring
    from event_study import calculate as study
    impacts = [{"event_id": e["id"], "conditional": e["status"] != "completed", "forecast_adjustment_allowed": False, "already_reflected": e["already_reflected"], "metrics": transactions(e) or restructuring(e)} for e in latest]
    result = {"as_of": payload["as_of"], "issuer": payload["issuer"], "currency": payload["currency"], "coverage": payload["coverage"], "latest_events": latest, "impacts": impacts, "market_study": study(payload), "limitations": "Source references and cutoff validated; factual source verification and semantic review remain required."}
    issues = validate_contract("outputs/corporate-events.schema.json", result)
    if issues:
        raise ValueError("Corporate event output schema: " + str(issues[0]))
    return result


def validate_snapshot(snapshot):
    if "corporate_events" not in snapshot:
        return []
    try:
        payload = snapshot["corporate_events"]
        calculate(payload)
        if payload["issuer"] != snapshot["security"]["issuer"] or payload["currency"] != snapshot["security"]["currency"]:
            raise ValueError("Corporate event issuer/currency mismatch")
        if timestamp(payload["as_of"]).date().isoformat() != snapshot["as_of"]:
            raise ValueError("Corporate event cutoff mismatch")
        known = {s["id"]: s for s in snapshot["sources"]}
        for s in payload["sources"]:
            canonical = known.get(s["id"])
            if canonical is None or canonical["url"] != s["url"]:
                raise ValueError("Corporate source not in canonical snapshot")
            if canonical.get("published_on") and canonical["published_on"] > timestamp(s["available_at"]).date().isoformat():
                raise ValueError("Corporate source available before publication")
        if payload.get("market_study") and payload["market_study"]["price_basis"] != snapshot["price_basis"]:
            raise ValueError("Corporate event price basis differs from snapshot")
    except (ValueError, TypeError, KeyError, OverflowError, AttributeError) as exc:
        return ["Corporate events blocked: " + str(exc)]
    return []


def report_lines(payload):
    result=calculate(payload)
    yield "Coverage: "+result["coverage"]+"; cutoff "+result["as_of"]+".", []
    for e in result["latest_events"]:
        if e["materiality"]=="low":
            continue
        yield e["title"]+" | "+e["kind"]+" | "+e["status"]+" | "+e["available_at"]+" | materiality "+e["materiality"]+".", e["source_ids"]
        impact=next(x for x in result["impacts"] if x["event_id"]==e["id"])
        for key, metric in impact["metrics"].items():
            if metric is None:
                continue
            value=metric["value"]
            if key in ("offer_premium","pro_forma_ebitda_margin","simple_operating_return_on_capex"):
                label=f"{value:.2%}"
            elif key=="simple_payback_years":
                label=f"{value:.2f} years"
            elif key in ("pro_forma_net_leverage","purchase_enterprise_value_to_ebitda"):
                label=f"{value:.2f}x"
            else:
                label=result["currency"]+" "+format(value,",.8g")+("/share" if key=="eps_change" else "")
            yield "Conditional calculation: "+key.replace("_"," ")+" = "+label+" ("+metric["basis"]+").", metric["source_ids"]
        if impact["metrics"] and not any(v is not None for v in impact["metrics"].values()):
            yield "Financial inputs insufficient for quantified impact.", []
    study=result["market_study"]
    if study:
        for e in study["events"]:
            for key,ids,label,fmt in (("pre_event_5_session_return","pre_event_source_ids","pre-event five-session return",".2%"),("pre_event_daily_volatility_20","volatility_source_ids","pre-event daily volatility",".2%"),("next_session_volume_ratio","volume_source_ids","next-session volume ratio",".2f")):
                if key in e:
                    yield e["id"]+" | "+label+" "+format(e[key],fmt)+".", e[ids]
            for n,w in e["windows"].items():
                if w["status"] in ("descriptive","confounded"):
                    yield e["id"]+" | "+n+" sessions | excess return "+format(w["excess_return"],".2%")+" vs "+study["benchmark"]+" | "+w["status"]+".", w["source_ids"]
                    if "market_model_car" in w:
                        yield e["id"]+" | "+n+" sessions | market-model CAR "+format(w["market_model_car"],".2%")+"; estimation returns "+str(w["estimation_sessions"])+".", w["market_model_source_ids"]
        yield study["limitations"], []
    yield "Pro forma calculations are not automatic forecast changes; verify timing, accounting and double counting.", []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--out", required=True)
    a = parser.parse_args()
    from audit import reject_overwrite
    reject_overwrite(a.out, a.input)
    result = calculate(json.loads(Path(a.input).read_text(encoding="utf-8")))
    Path(a.out).write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")


if __name__ == "__main__":
    main()
