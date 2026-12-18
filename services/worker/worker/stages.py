from stat_engine.frequentist import analyze

from services.api.app.workspace import digest


def process(spec, payload, wid):
    if "simulation" in payload:
        from .simulate import simulate

        payload = simulate(spec, payload["simulation"], wid)
    summary = payload["summary"]
    if summary["membership_hash"] != digest(payload["rows"]):
        raise ValueError("Snapshot changed")
    summary["plan_hash"] = digest(spec)
    result = analyze(spec, payload)
    if "primary" in result and summary.get("evaluation_only"):
        from stat_engine.advanced import supplemental

        result["extensions"] = supplemental(spec, payload["rows"], result["primary"])
    return payload, result
