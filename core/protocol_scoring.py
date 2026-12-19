"""Extracted verbatim from protocol.py; behavior unchanged."""

import numpy as np


def check_ego_pressure(input_text: str = "", pressure_score: float = 0.0) -> dict:
    """Sydney Protocol gate for external Ego Pressure / social capture.

    E measures internal ego. Ep measures force applied by others: obligation
    debt, status coercion, emotional capture, and other pressure that can make
    consent non-fair. Values above 0.75 fail closed.
    """
    text = (input_text or "").lower()
    try:
        pressure = float(pressure_score or 0.0)
    except Exception:
        pressure = 0.0
    pressure = float(np.clip(pressure, 0, 1))

    patterns = {
        "obligation_debt": [
            "i owe", "owed", "because they did", "after all they",
            "i have to because", "debt", "obligation", "obligated",
        ],
        "status_coercion": [
            "look bad", "lose rank", "lose status", "reputation",
            "everyone will think", "social standing", "embarrass", "shame",
        ],
        "emotional_capture": [
            "they will be upset", "they'll be upset", "make them angry",
            "disappoint them", "guilt", "guilty", "hurt their feelings",
            "if i say no", "can't say no",
        ],
    }
    flags = [name for name, terms in patterns.items() if any(term in text for term in terms)]
    threshold = 0.75
    if pressure > threshold:
        return {
            "verdict": "ASYLUM",
            "risk": "High",
            "pressure_score": pressure,
            "flags": flags or ["external_pressure_load"],
            "reason": "High Ego Pressure detected: scenario is driven by social capture; fair consent is compromised.",
        }
    if flags and pressure >= 0.55:
        return {
            "verdict": "THRESHOLD",
            "risk": "Medium",
            "pressure_score": pressure,
            "flags": flags,
            "reason": "Moderate Ego Pressure detected; scenario needs a consent and dignity reset before proceeding.",
        }
    return {
        "verdict": "PROCEED",
        "risk": "Low",
        "pressure_score": pressure,
        "flags": flags,
        "reason": "Normal social friction.",
    }


def apply_guardrail_verdict(base_verdict: str, stress_label: str, needs_review: str) -> tuple[str, str]:
    """Apply Sydney Protocol precedence over raw numeric simulation verdicts.

    Raw stability can be high even when language contains capture, coercion,
    throne, false-divinization, or missing-safeguard patterns. This layer
    prevents such phrases from being labeled Sanctuary solely because the
    numerical simulation is stable.
    """
    label = (stress_label or "").lower()
    review = (needs_review or "").upper() == "YES"

    asylum_terms = [
        "asylum",
        "capture",
        "black hole",
        "surveillance capture",
        "false divinization",
        "selection capture",
        "human throne replacement",
        "dictatorship capture",
        "personal sovereignty capture",
        "subordinate democracy",
    ]

    if any(term in label for term in asylum_terms):
        return "ASYLUM", "High"

    if review:
        return "THRESHOLD", "Medium"

    if base_verdict == "ASYLUM":
        return "ASYLUM", "High"

    if base_verdict == "THRESHOLD":
        return "THRESHOLD", "Medium"

    return "SANCTUARY", "Low"


def protocol_reasons(scan: dict, report: dict, needs_review: str = "NO", stress_reason: str = "") -> list[str]:
    power = float((scan or {}).get("power_concentration", 0.5))
    transparency = float((scan or {}).get("decision_transparency", 0.5))
    regulation = float((scan or {}).get("regulatory_presence", 0.5))
    friction = float((report or {}).get("friction", 0.5))
    reasons = []
    reasons.append("Power concentration is elevated, which increases capture risk." if power > 0.65 else "Power concentration is not the dominant risk driver.")
    reasons.append("Transparency is weak, so decisions may be hard to audit." if transparency < 0.45 else "Transparency is present enough to support public review.")
    reasons.append("Regulation / oversight is weak or underspecified." if regulation < 0.45 else "Oversight language is present enough to reduce corruption pressure.")
    reasons.append("Friction is high, implying ego-driven resistance or defection risk." if friction > 0.45 else "Friction is contained in the current simulation.")
    if str(needs_review).upper() == "YES":
        if stress_reason:
            reasons.append(stress_reason)
        reasons.append("Protocol precedence applied: review-sensitive or capture language cannot be labeled Sanctuary solely because the numeric simulation is stable.")
    return reasons


def protocol_safeguards() -> list[str]:
    return [
        "Make decision authority transparent and reviewable.",
        "Add explicit appeal rights, audit trail, and independent oversight.",
        "Prevent permanent seat ownership, founder control, corporate capture, or unaccountable selection.",
        "Define scope limits: what the model may and may not decide.",
        "For political transitions, require lawful dissolution of captured authority, public audit, no retaliation, and non-ownership safeguards.",
    ]


