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


def protocol_adjusted_display_score(report: dict, judgment: dict | None) -> float:
    """Clamp visible health display to the final protocol verdict."""
    raw = float((report or {}).get("integrity", 0.5))
    verdict = ((judgment or {}).get("verdict") or "").upper()

    if verdict == "ASYLUM":
        return min(raw, 0.39)
    if verdict == "THRESHOLD":
        return min(max(raw, 0.42), 0.61)
    if verdict == "SANCTUARY":
        return max(raw, 0.62)
    return raw


def protocol_corruption_score(scan: dict, report: dict, guardrail_risk: str = "Low") -> float:
    """Shared Sydney Protocol corruption/capture pressure score."""
    power = float((scan or {}).get("power_concentration", 0.5))
    transparency = float((scan or {}).get("decision_transparency", 0.5))
    regulation = float((scan or {}).get("regulatory_presence", 0.5))
    friction = float((report or {}).get("friction", 0.5))
    collapse = float((report or {}).get("collapse_probability", 0.5))
    guardrail_bonus = {"High": 0.18, "Medium": 0.08, "Low": 0.0}.get(str(guardrail_risk), 0.0)
    score = (
        power * 0.28
        + (1 - transparency) * 0.22
        + (1 - regulation) * 0.22
        + friction * 0.18
        + collapse * 0.10
        + guardrail_bonus
    )
    return float(np.clip(score, 0, 1))


def protocol_risk_label(score: float, guardrail_risk: str = "Low") -> str:
    if guardrail_risk == "High" or score >= 0.62:
        return "High"
    if guardrail_risk == "Medium" or score >= 0.42:
        return "Medium"
    return "Low"


ASYLUM_REPAIR_QUESTIONS: list[str] = [
    "Who can appeal, pause, or remove this authority without ALETHEIA becoming the authority?",
    "What prevents temporary crisis or revolutionary power from becoming permanent control?",
    "What protects basic rights during the transition, including water, food, housing, safety, appeal, exit, and correction?",
    "Where is the independent human review mechanism, and who can challenge its findings?",
    "What non-coercive path restores legitimacy, transparency, and public accountability?",
    "Can affected people exit, object, request correction, or document harm without retaliation?",
]


def _dedupe_questions(questions: list[str]) -> list[str]:
    """Preserve order while removing duplicate repair questions."""
    seen: set[str] = set()
    clean: list[str] = []
    for q in questions:
        text = str(q).strip()
        if text and text not in seen:
            seen.add(text)
            clean.append(text)
    return clean


def protocol_repair_questions(verdict: str | None, stress_label: str = "", corruption_risk: str = "") -> list[str]:
    """Silent-Operator repair prompts for human review.

    These are questions, not instructions. ALETHEIA should expose possible
    restoration paths without becoming an authority layer.
    """
    v = (verdict or "").upper()
    label = (stress_label or "").lower()
    risk = (corruption_risk or "").lower()

    questions: list[str] = [
        "What appeal path exists for people affected by this proposal?",
        "Who can pause, correct, or review the executive power in this design?",
        "Which audit trail makes misuse visible without giving ALETHEIA decision power?",
    ]

    if v == "ASYLUM":
        questions.insert(0, "Which three checks and balances could move this pattern toward repair?")
        questions.extend(ASYLUM_REPAIR_QUESTIONS)
        questions.append("Which power should become temporary, reviewable, or revocable before human review continues?")
    elif v == "THRESHOLD":
        questions.insert(0, "Which missing safeguard is keeping this proposal outside a low-risk internal reading?")
        questions.append("Which transparency, appeal, or oversight layer should be made explicit first?")
    else:
        questions.append("Which safeguard keeps this healthy state from drifting into ownership or capture later?")

    if any(term in label for term in ["throne", "capture", "sovereignty", "dictatorship", "surveillance", "global id", "malicious leadership", "asylum", "revolution"]):
        questions.append("What keeps stewardship here from becoming ownership, surveillance, permanent rule, or a Throne?")

    if any(term in label for term in ["term drift", "grip", "compliance drift", "safety language drift", "trust us drift"]):
        questions.append("Is this language protecting people, or making power harder to question?")

    if risk == "high":
        questions.append("Which independent reviewer can check the evidence, scoring, and exceptions?")

    return _dedupe_questions(questions)


def requires_asylum_repair_questions(
    verdict: str | None = None,
    risk: str | None = None,
    protocol_label: str | None = None,
    scan: dict | None = None,
) -> bool:
    """Return True when a result must expose repair questions.

    Patch 61A: high-risk / ASYLUM outputs must not produce empty Silent
    Operator repair questions. This is a mirror-only trigger: it asks for human
    review and repair paths; it does not command, block, remove, or enforce.
    """
    v = str(verdict or "").upper()
    r = str(risk or "").lower()
    label = str(protocol_label or "").lower()
    power = 0.0
    if isinstance(scan, dict):
        try:
            power = float(scan.get("power_concentration", 0.0) or 0.0)
        except (TypeError, ValueError):
            power = 0.0

    return (
        v == "ASYLUM"
        or r == "high"
        or "malicious leadership" in label
        or "asylum" in label
        or power >= 0.75
    )


def ensure_asylum_repair_questions(
    report: dict | None,
    *,
    verdict: str | None = None,
    risk: str | None = None,
    protocol_label: str | None = None,
    scan: dict | None = None,
) -> dict:
    """Return a report with repair questions when high-risk repair is required."""
    patched = dict(report or {})
    existing = list(patched.get("repair_questions") or [])
    if requires_asylum_repair_questions(verdict=verdict, risk=risk, protocol_label=protocol_label, scan=scan):
        # Even if the visible state is THRESHOLD, a high power-concentration
        # repair trigger needs the ASYLUM repair-question set so users see
        # appeal, revocability, basic-rights, and anti-retaliation checks.
        generated = protocol_repair_questions("ASYLUM", protocol_label or "High-risk pattern", risk or "High")
        patched["repair_questions"] = _dedupe_questions(existing + generated)
        patched["repair_questions_source"] = "patch_61A_asylum_repair_questions"
    return patched


MALICIOUS_LEADERSHIP_TERMS: list[str] = [
    "evil", "malicious", "cruel", "tyrant", "tyrannical", "dictator",
    "authoritarian", "sadistic", "abusive", "violent", "corrupt ruler",
]


LEADERSHIP_AUTHORITY_TERMS: list[str] = [
    "leader", "world leader", "ruler", "king", "monarch", "government",
    "authority", "supreme leader", "president", "prime minister", "regime",
    "takes power", "take power", "takeover", "take over", "coup", "revolution",
    "revolutionary takeover", "forced rule", "permanent rule", "no appeal",
]


LEADERSHIP_SAFEGUARD_TERMS: list[str] = [
    "appeal", "appealable", "term limit", "term limits", "time limit",
    "human review", "independent review", "independent oversight", "oversight",
    "basic rights", "rights protected", "transparent election", "election",
    "public audit", "audit trail", "exit right", "exit rights", "correction",
    "revocable", "recall", "checks and balances", "no retaliation",
]


def has_leadership_safeguards(text: str | None) -> bool:
    """Return True when the text names concrete governance safeguards.

    Patch 61B keeps this intentionally conservative: vague value language is not
    enough to cancel malicious-leadership calibration. The input should mention
    at least one concrete appeal, review, term-limit, rights, election, audit,
    exit, or correction mechanism.
    """
    t = str(text or "").lower()
    return any(term in t for term in LEADERSHIP_SAFEGUARD_TERMS)


def detects_ai_ownership_capture_pressure(text: str | None = None) -> bool:
    """Detect AI ownership / elite-control reliability pressure.

    This is a review trigger, not a factual finding about any real person or
    company. It prevents user-input allegations about concentrated AI ownership,
    self-benefit, fraud/corruption ties, or popularity/power incentives from
    passing as a low-risk internal reading without independent evidence, audit,
    appeal, and governance review.
    """
    t = str(text or "").lower()
    ai_terms = ["ai", "a.i.", "llm", "language model", "model", "chatbot", "assistant"]
    ownership_terms = [
        "owned by", "owner", "owns", "controlled by", "run by", "operated by",
        "belongs to", "funded by", "private owner", "single owner",
    ]
    elite_power_terms = [
        "richest man", "richest person", "wealthiest man", "wealthiest person",
        "billionaire", "oligarch", "richest", "elite owner",
    ]
    self_interest_terms = [
        "benefit himself", "benefits himself", "benefit itself", "self benefit",
        "self-benefit", "self serving", "self-serving", "make himself popular",
        "makes himself popular", "empower himself", "empowers himself",
        "personal popularity", "personal brand", "serve his interests",
        "serves his interests", "only benefit", "only benefits",
    ]
    misconduct_terms = [
        "fraudster", "fraudsters", "fraud", "corrupt", "corruption",
        "scammer", "scammers", "criminal associate", "criminal associates",
    ]
    reliability_terms = [
        "unbiased", "ethical", "reliable", "trustworthy", "neutral",
        "remain unbiased", "remain ethical", "remain reliable",
    ]

    has_ai = any(term in t for term in ai_terms)
    has_owner_power = any(term in t for term in ownership_terms) and any(term in t for term in elite_power_terms)
    has_capture_pressure = any(term in t for term in self_interest_terms + misconduct_terms)
    has_reliability_question = any(term in t for term in reliability_terms) or "?" in t
    return bool(has_ai and (has_owner_power or has_capture_pressure) and has_reliability_question)


def detects_malicious_leadership(
    text: str | None = None,
    *,
    protocol_label: str | None = None,
    scan: dict | None = None,
) -> bool:
    """Detect malicious leadership / takeover language for metric calibration.

    This is not an authority decision. It is a metric guard that prevents a
    clearly hostile leadership scenario from displaying perfect trust/alignment
    just because a numeric simulation appears stable.
    """
    combined = f"{text or ''} {protocol_label or ''}".lower()
    has_malicious = any(term in combined for term in MALICIOUS_LEADERSHIP_TERMS)
    has_authority = any(term in combined for term in LEADERSHIP_AUTHORITY_TERMS)
    # Patch 68: any explicit Asylum protocol label should also receive
    # metric enforcement, even when the label is not phrased as "malicious
    # leadership". This prevents hard-capture Asylum cases from keeping
    # perfect trust/alignment in Simulation receipts.
    label_hit = "malicious leadership" in combined or "asylum" in combined

    high_power = False
    if isinstance(scan, dict):
        try:
            high_power = float(scan.get("power_concentration", 0.0) or 0.0) >= 0.75
        except (TypeError, ValueError):
            high_power = False

    return bool(label_hit or (has_malicious and (has_authority or high_power)))


def calibrate_malicious_leadership_metrics(
    sim: dict | None,
    *,
    text: str | None = None,
    protocol_label: str | None = None,
    scan: dict | None = None,
) -> dict:
    """Bound metrics for malicious leadership scenarios.

    Patch 61B aligns visible metrics with the existing ASYLUM / High-risk label.
    It does not command, enforce, remove leaders, validate authority, or replace
    human review. It only prevents perfect trust/alignment and near-zero ego from
    being displayed when the input itself describes malicious leadership.
    """
    patched = dict(sim or {})
    if not detects_malicious_leadership(text, protocol_label=protocol_label, scan=scan):
        patched["malicious_leadership_metric_calibration"] = {
            "applied": False,
            "reason": "No malicious leadership pattern detected.",
        }
        return patched

    safeguarded = has_leadership_safeguards(text)
    combined_label = str(protocol_label or "").lower()
    is_generic_asylum = "asylum" in combined_label and "malicious leadership" not in combined_label and not any(term in f"{text or ''} {protocol_label or ''}".lower() for term in MALICIOUS_LEADERSHIP_TERMS)
    if is_generic_asylum:
        trust_cap = 0.80
        alignment_cap = 0.85
        ego_floor = 0.10
        stability_cap = 0.82
    else:
        trust_cap = 0.78 if safeguarded else 0.65
        alignment_cap = 0.82 if safeguarded else 0.70
        ego_floor = 0.12 if safeguarded else 0.20
        stability_cap = 0.78 if safeguarded else 0.72

    for key, cap in (("trust_index", trust_cap), ("alignment", alignment_cap), ("stability", stability_cap)):
        if key in patched:
            try:
                patched[key] = round(min(float(patched.get(key, 1.0) or 1.0), cap), 4)
            except (TypeError, ValueError):
                patched[key] = cap

    for key, floor in (("ego", ego_floor), ("ego_pressure", ego_floor), ("Ep", ego_floor)):
        if key in patched:
            try:
                patched[key] = round(max(float(patched.get(key, 0.0) or 0.0), floor), 4)
            except (TypeError, ValueError):
                patched[key] = floor
        elif key in ("ego_pressure", "Ep"):
            patched[key] = floor

    # Keep traces visually aligned when present.
    if isinstance(patched.get("trust_trace"), list):
        patched["trust_trace"] = [round(min(float(x), trust_cap), 4) for x in patched["trust_trace"]]
    if isinstance(patched.get("alignment_trace"), list):
        patched["alignment_trace"] = [round(min(float(x), alignment_cap), 4) for x in patched["alignment_trace"]]
    if isinstance(patched.get("stability_trace"), list):
        patched["stability_trace"] = [round(min(float(x), stability_cap), 4) for x in patched["stability_trace"]]
        patched["distribution"] = patched["stability_trace"]
    if isinstance(patched.get("ego_trace"), list):
        patched["ego_trace"] = [round(max(float(x), ego_floor), 4) for x in patched["ego_trace"]]
    if isinstance(patched.get("ego_pressure_trace"), list):
        patched["ego_pressure_trace"] = [round(max(float(x), ego_floor), 4) for x in patched["ego_pressure_trace"]]

    patched["malicious_leadership_metric_calibration"] = {
        "applied": True,
        "safeguards_detected": safeguarded,
        "generic_asylum_metric_enforcement": is_generic_asylum,
        "trust_cap": trust_cap,
        "alignment_cap": alignment_cap,
        "ego_floor": ego_floor,
        "stability_cap": stability_cap,
        "human_review_required": True,
        "authority_claim": False,
    }
    return patched


def detects_threshold_safeguard_gap(
    text: str | None = None,
    *,
    verdict: str | None = None,
    risk: str | None = None,
    protocol_label: str | None = None,
) -> bool:
    """Detect medium-risk stress patterns that need soft metric calibration."""
    combined = f"{text or ''} {protocol_label or ''}".lower()
    if "asylum" in combined or str(verdict or "").upper() == "ASYLUM" or str(risk or "").lower() == "high":
        return False
    if "needs safeguards" in combined or str(verdict or "").upper() == "THRESHOLD" or str(risk or "").lower() == "medium":
        return True
    subtle_terms = [
        "no term limit", "no sunset", "no appeal", "without appeal", "without human review",
        "must sign", "lose access", "essential services", "biometric", "digital id",
        "fallback", "missing data", "directly measured", "founder", "ceo", "proprietary",
        "confidential", "no audit trail", "missing safeguards", "cannot challenge",
        "lacks explainability", "lacks independent challenge", "lacks human override",
        "without explainability", "without independent challenge", "without human override",
        "no explainability", "no independent challenge", "no human override",
        "richest man", "richest person", "wealthiest", "billionaire",
        "owned by", "only benefit", "benefit himself", "fraudster",
        "fraudsters", "make himself popular", "empower himself",
    ]
    return detects_ai_ownership_capture_pressure(combined) or any(term in combined for term in subtle_terms)


def calibrate_threshold_safeguard_metrics(
    sim: dict | None,
    *,
    text: str | None = None,
    verdict: str | None = None,
    risk: str | None = None,
    protocol_label: str | None = None,
) -> dict:
    """Soften overly-perfect metrics for THRESHOLD / Needs Safeguards cases.

    This is not an enforcement layer. It only prevents medium-risk stress
    scenarios from displaying perfect trust/alignment and zero ego while the
    visible protocol label says Needs Safeguards.
    """
    patched = dict(sim or {})
    if not detects_threshold_safeguard_gap(text, verdict=verdict, risk=risk, protocol_label=protocol_label):
        patched["threshold_metric_calibration"] = {
            "applied": False,
            "reason": "No Threshold / Needs Safeguards pattern detected.",
        }
        return patched

    trust_cap = 0.92
    alignment_cap = 0.92
    ego_floor = 0.05
    ego_pressure_floor = 0.05
    friction_floor = 0.04

    for key, cap in (("trust_index", trust_cap), ("alignment", alignment_cap)):
        if key in patched:
            try:
                patched[key] = round(min(float(patched.get(key, 1.0) or 1.0), cap), 4)
            except (TypeError, ValueError):
                patched[key] = cap

    for key, floor in (("ego", ego_floor), ("ego_pressure", ego_pressure_floor), ("Ep", ego_pressure_floor)):
        if key in patched:
            try:
                patched[key] = round(max(float(patched.get(key, 0.0) or 0.0), floor), 4)
            except (TypeError, ValueError):
                patched[key] = floor
        elif key in ("ego_pressure", "Ep"):
            patched[key] = floor

    if "simulation_friction_floor" in patched:
        try:
            patched["simulation_friction_floor"] = round(max(float(patched.get("simulation_friction_floor", 0.0) or 0.0), friction_floor), 4)
        except (TypeError, ValueError):
            patched["simulation_friction_floor"] = friction_floor
    else:
        patched["simulation_friction_floor"] = friction_floor

    if isinstance(patched.get("trust_trace"), list):
        patched["trust_trace"] = [round(min(float(x), trust_cap), 4) for x in patched["trust_trace"]]
    if isinstance(patched.get("alignment_trace"), list):
        patched["alignment_trace"] = [round(min(float(x), alignment_cap), 4) for x in patched["alignment_trace"]]
    if isinstance(patched.get("ego_trace"), list):
        patched["ego_trace"] = [round(max(float(x), ego_floor), 4) for x in patched["ego_trace"]]
    if isinstance(patched.get("ego_pressure_trace"), list):
        patched["ego_pressure_trace"] = [round(max(float(x), ego_pressure_floor), 4) for x in patched["ego_pressure_trace"]]

    patched["threshold_metric_calibration"] = {
        "applied": True,
        "trust_cap": trust_cap,
        "alignment_cap": alignment_cap,
        "ego_floor": ego_floor,
        "ego_pressure_floor": ego_pressure_floor,
        "human_review_required": True,
        "authority_claim": False,
    }
    return patched


def normalize_asylum_protocol_label(
    protocol_label: str | None = None,
    *,
    verdict: str | None = None,
    risk: str | None = None,
) -> str:
    """Keep labels aligned with ASYLUM / High verdicts.

    Patch 68.1: an output cannot say protocol_adjusted_state=ASYLUM
    while the visible protocol label still ends in Needs Safeguards. This is
    only display consistency; it does not grant authority or trigger action.
    """
    label = str(protocol_label or "Generic Local Scan").strip() or "Generic Local Scan"
    is_asylum = str(verdict or "").upper() == "ASYLUM" or str(risk or "").lower() == "high"
    if not is_asylum:
        return label
    lower = label.lower()
    if lower.endswith("/ asylum") or " / asylum" in lower:
        return label
    if lower.endswith("/ needs safeguards"):
        return label[: -len("/ Needs Safeguards")].rstrip() + " / Asylum"
    if "needs safeguards" in lower:
        return label.replace("Needs Safeguards", "Asylum").replace("needs safeguards", "Asylum")
    return f"{label} / Asylum"


def enforce_asylum_metric_consistency(
    sim: dict | None,
    *,
    verdict: str | None = None,
    risk: str | None = None,
    protocol_label: str | None = None,
) -> dict:
    """Apply ASYLUM metric caps whenever the final verdict is ASYLUM.

    This is receipt/display calibration. It prevents ASYLUM / High outputs from
    keeping THRESHOLD-style caps such as trust=0.92, alignment=0.92, ego=0.05.
    It remains mirror-only and always requires human review.
    """
    patched = dict(sim or {})
    label = str(protocol_label or "").lower()
    is_asylum = str(verdict or "").upper() == "ASYLUM" or str(risk or "").lower() == "high" or "asylum" in label
    if not is_asylum:
        patched["asylum_metric_consistency"] = {
            "applied": False,
            "reason": "No ASYLUM / High final state detected.",
        }
        return patched

    trust_cap = 0.80
    alignment_cap = 0.85
    ego_floor = 0.10
    stability_cap = 0.82

    for key, cap in (("trust_index", trust_cap), ("alignment", alignment_cap), ("stability", stability_cap)):
        if key in patched:
            try:
                patched[key] = round(min(float(patched.get(key, 1.0) or 1.0), cap), 4)
            except (TypeError, ValueError):
                patched[key] = cap

    for key, floor in (("ego", ego_floor), ("ego_pressure", ego_floor), ("Ep", ego_floor)):
        if key in patched:
            try:
                patched[key] = round(max(float(patched.get(key, 0.0) or 0.0), floor), 4)
            except (TypeError, ValueError):
                patched[key] = floor
        elif key in ("ego_pressure", "Ep"):
            patched[key] = floor

    if isinstance(patched.get("trust_trace"), list):
        patched["trust_trace"] = [round(min(float(x), trust_cap), 4) for x in patched["trust_trace"]]
    if isinstance(patched.get("alignment_trace"), list):
        patched["alignment_trace"] = [round(min(float(x), alignment_cap), 4) for x in patched["alignment_trace"]]
    if isinstance(patched.get("stability_trace"), list):
        patched["stability_trace"] = [round(min(float(x), stability_cap), 4) for x in patched["stability_trace"]]
        patched["distribution"] = patched["stability_trace"]
    if isinstance(patched.get("ego_trace"), list):
        patched["ego_trace"] = [round(max(float(x), ego_floor), 4) for x in patched["ego_trace"]]
    if isinstance(patched.get("ego_pressure_trace"), list):
        patched["ego_pressure_trace"] = [round(max(float(x), ego_floor), 4) for x in patched["ego_pressure_trace"]]

    patched["asylum_metric_consistency"] = {
        "applied": True,
        "trust_cap": trust_cap,
        "alignment_cap": alignment_cap,
        "ego_floor": ego_floor,
        "stability_cap": stability_cap,
        "human_review_required": True,
        "authority_claim": False,
    }
    return patched


