from datetime import date


def _safe_int(x):
    return int(x) if x is not None else None


def _safe_float(x):
    return float(x) if x is not None else None


def compute_scope_alerts(trial):
    alerts = []

    # Budget creep
    ob = _safe_float(trial.original_budget)
    cb = _safe_float(trial.current_budget)
    if ob is not None and cb is not None and cb > ob:
        alerts.append(("Budget", f"Current budget increased ({ob:,.0f} → {cb:,.0f})"))

    # Timeline creep
    od = trial.original_end_date
    cd = trial.current_end_date
    if od and cd and cd > od:
        delta = (cd - od).days
        alerts.append(("Timeline", f"End date extended by {delta} days ({od} → {cd})"))

    # Enrollment target creep (if target increased)
    ot = _safe_int(trial.original_enrollment_target)
    # if you later add current_target, compare; for now compare only completion
    ce = _safe_int(trial.current_enrollment)
    if ot is not None and ce is not None and ce > ot:
        alerts.append(("Enrollment", f"Enrollment exceeds original target ({ce} > {ot})"))

    # Sites creep
    os = _safe_int(trial.original_sites_count)
    cs = _safe_int(trial.current_sites_count)
    if os is not None and cs is not None and cs > os:
        alerts.append(("Sites", f"Sites increased ({os} → {cs})"))

    # Endpoints creep
    b_primary = set(trial.primary_endpoints or [])
    b_secondary = set(trial.secondary_endpoints or [])
    # For now: treat any endpoint list edits as scope-relevant:
    # (Later, we’ll split baseline vs current endpoints via versioning or explicit baseline fields.)
    # This is still useful: dashboard shows "changed endpoints" based on version diffs.

    # (No direct alert here without baseline/current endpoints split.)
    return alerts


def status_from_alerts(alerts):
    return "GREEN" if len(alerts) == 0 else "RED"
