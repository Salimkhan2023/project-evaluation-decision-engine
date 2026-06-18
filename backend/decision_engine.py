from __future__ import annotations

from typing import Any, Dict, List


MIN_SERVICE_MARGIN = 0.35  # 35%
MIN_ROI = 0.20             # 20%
MAX_PAYBACK_YRS = 3        # years
DISCOUNT_RATE = 0.10       # 10%


def _to_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


def _to_int(value: Any, default: int = 1) -> int:
    try:
        if value is None or value == "":
            return default
        return int(value)
    except (ValueError, TypeError):
        return default


def _to_bool(value: Any, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes", "y", "on"}
    if value is None:
        return default
    return bool(value)


def _normalize_project_type(project_type: str) -> str:
    p = (project_type or "").strip().lower()
    aliases = {
        "service": "service",
        "services": "service",
        "product": "product",
        "platform": "platform",
        "product/platform": "product",
        "product_platform": "product",
    }
    return aliases.get(p, p or "service")


def evaluate_project(project: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate the given project against go/no-go criteria and return verdict, metrics, and explanations."""

    project_name = (project.get("project_name") or "Unnamed Project").strip()
    project_type = _normalize_project_type(project.get("project_type", "service"))
    expected_cost = _to_float(project.get("expected_cost"), 0.0)
    expected_revenue = _to_float(project.get("expected_revenue"), 0.0)
    duration = max(_to_int(project.get("duration_years"), 1), 1)
    strategic_alignment = (project.get("strategic_alignment") or "Medium").strip().lower()
    risk_level = (project.get("risk_level") or "Medium").strip().lower()
    strategic_override = _to_bool(project.get("is_strategic_override"), False)
    capacity_ok = _to_bool(project.get("capacity_ok"), True)

    explanations: List[str] = []
    warnings: List[str] = []
    critical_issues: List[str] = []

    # Basic validation
    if expected_cost < 0 or expected_revenue < 0:
        return {
            "project_name": project_name,
            "decision": "NO GO",
            "summary": "Invalid financial input.",
            "metrics": {},
            "explanation_points": ["Expected cost and revenue must be zero or positive values."],
        }

    # 1) Strategic alignment
    if strategic_alignment == "low":
        explanations.append("Strategic alignment is LOW (outside core focus).")
        critical_issues.append("Strategic misalignment")
    else:
        explanations.append(f"Strategic alignment is {strategic_alignment.upper()} (acceptable).")

    # 2) Capacity / resources
    if capacity_ok:
        explanations.append("Required resources/capacity are available for this project.")
    else:
        explanations.append("Resource or capacity constraints would hinder this project.")
        critical_issues.append("Insufficient resources")

    # 3) Cash flow modelling
    src_cash_flows = project.get("cash_flows")
    cash_flows: List[float] = []
    if isinstance(src_cash_flows, list) and src_cash_flows:
        try:
            cash_flows = [float(x) for x in src_cash_flows]
        except (ValueError, TypeError):
            cash_flows = []

    if not cash_flows:
        if project_type in {"product", "platform"}:
            cash_flows.append(-expected_cost)
            net_gain = expected_revenue - expected_cost
            annual_gain = net_gain / duration if duration > 0 else net_gain
            cash_flows.extend([annual_gain] * duration)
        else:  # service
            cash_flows = [-expected_cost, expected_revenue]

    total_investment = -sum(c for c in cash_flows if c < 0)
    total_return = sum(c for c in cash_flows if c > 0)
    roi = None if total_investment <= 0 else (total_return - total_investment) / total_investment

    npv = 0.0
    for t, cash in enumerate(cash_flows):
        npv += cash / ((1 + DISCOUNT_RATE) ** t)

    cumulative = 0.0
    payback = None
    for t, cash in enumerate(cash_flows):
        cumulative += cash
        if cumulative >= 0:
            payback = t
            break
    if payback is None:
        payback = float("inf")

    metrics: Dict[str, Any] = {
        "expected_cost": round(expected_cost, 2),
        "expected_revenue": round(expected_revenue, 2),
        "duration_years": duration,
        "discount_rate": DISCOUNT_RATE,
        "cash_flows": [round(x, 2) for x in cash_flows],
        "roi": None if roi is None else round(roi, 4),
        "npv": round(npv, 2),
        "payback_years": None if payback == float("inf") else payback,
    }

    # 3a) Service checks
    if project_type == "service":
        gross_margin = ((expected_revenue - expected_cost) / expected_revenue) if expected_revenue > 0 else -1.0
        metrics["gross_margin"] = round(gross_margin, 4)
        if gross_margin >= MIN_SERVICE_MARGIN:
            explanations.append(f"Projected gross margin = {gross_margin*100:.1f}% (meets {MIN_SERVICE_MARGIN*100:.0f}% target).")
        else:
            explanations.append(f"Projected gross margin = {gross_margin*100:.1f}% (below {MIN_SERVICE_MARGIN*100:.0f}% target).")
            critical_issues.append("Margin below minimum")

    # 3b) Product/platform checks
    if project_type in {"product", "platform"}:
        if roi is None:
            explanations.append("ROI could not be determined (invalid inputs).")
            critical_issues.append("Insufficient financial returns")
        elif roi >= MIN_ROI:
            explanations.append(f"ROI ≈ {roi*100:.1f}% (above {MIN_ROI*100:.0f}% target).")
        else:
            explanations.append(f"ROI ≈ {roi*100:.1f}% (below {MIN_ROI*100:.0f}% target).")
            critical_issues.append("Insufficient financial returns")

        if npv > 0:
            explanations.append(f"NPV = ${npv:,.0f} (positive value creation).")
        else:
            explanations.append(f"NPV = ${npv:,.0f} (not positive, value may be insufficient).")
            if "Insufficient financial returns" not in critical_issues:
                critical_issues.append("Insufficient financial returns")

        if payback != float("inf") and payback <= MAX_PAYBACK_YRS:
            explanations.append(f"Payback period ≈ {payback} year(s) (within acceptable {MAX_PAYBACK_YRS}-year limit).")
        else:
            explanations.append(f"Payback period exceeds the acceptable {MAX_PAYBACK_YRS}-year limit.")
            critical_issues.append("Payback too long")

    # 4) Risk checks
    if risk_level == "high":
        explanations.append("Risk level is HIGH – significant caution required.")
        warnings.append("High risk")
        if critical_issues:
            critical_issues.append("High risk level")
    elif risk_level == "medium":
        explanations.append("Risk level is MEDIUM – manageable with mitigation.")
        warnings.append("Medium risk")
    else:
        explanations.append("Risk level is LOW – minimal concerns.")

    # 5) Final decision
    if critical_issues:
        if strategic_override:
            decision = "CONDITIONAL"
            explanations.append("Strategic override applied: proceeding despite some unmet criteria.")
            summary = "Proceed only with explicit mitigation and sponsor approval."
        else:
            decision = "NO GO"
            summary = "One or more critical criteria were not met."
    else:
        decision = "GO" if not warnings else "CONDITIONAL"
        summary = (
            "All key criteria met or exceeded."
            if decision == "GO"
            else "Proceed with caution: some non-critical criteria need monitoring."
        )

    return {
        "project_name": project_name,
        "project_type": project_type,
        "decision": decision,
        "summary": summary,
        "metrics": metrics,
        "critical_issues": critical_issues,
        "explanation_points": explanations,
    }
