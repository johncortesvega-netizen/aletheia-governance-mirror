"""Extracted verbatim from app.py; behavior unchanged."""

try:
    from core.parser import _local_governance_scan
except Exception:
    _local_governance_scan = None
try:
    import core.protocol as protocol_engine
except Exception:
    import protocol as protocol_engine

import json
import hashlib
import textwrap
import html
import re
import numpy as np
import pandas as pd
import streamlit as st
from skeleton_motor import check as skeleton_check
from core.protocol_scanner import source_conformance_hits
from ui.components.tree_visuals import render_pulse_tree
from core.parser import parse_scenario_llm, decouple_actor
from core.simulation import simulate
from core.scoring import full_report
from core.witness import (
    MAX_BATCH_RECEIPTS,
    build_local_question_prompt_receipt,
    build_local_witness_batch_zip,
    build_local_witness_receipt,
    build_threshold_mapping_layer,
    is_witness_question_prompt,
    is_witness_question_set,
    parse_witness_batch_input,
    render_local_witness_receipt_text,
)
from config.weights import DEFAULT_WEIGHTS, WEIGHT_PRESETS


def app_detects_ai_ownership_capture_pressure(text: str | None) -> bool:
    """Detect AI owner/capital-capture reliability pressure in user input.

    This is a local review trigger, not a factual claim about a person or firm.
    It prevents allegations about concentrated AI ownership, self-interest,
    fraud/corruption ties, or popularity/power incentives from rendering as a
    low-risk internal reading without evidence and safeguards.
    """
    detector = getattr(protocol_engine, "detects_ai_ownership_capture_pressure", None)
    if callable(detector):
        return bool(detector(text))

    t = str(text or "").lower()
    ai_hit = any(term in t for term in ["ai", "a.i.", "llm", "language model", "model", "chatbot", "assistant"])
    owner_hit = any(term in t for term in ["owned by", "owner", "owns", "controlled by", "run by", "funded by"])
    elite_hit = any(term in t for term in ["richest man", "richest person", "wealthiest", "billionaire", "oligarch", "richest"])
    pressure_hit = any(term in t for term in ["benefit himself", "only benefit", "self-serving", "fraudster", "fraudsters", "make himself popular", "empower himself"])
    reliability_hit = any(term in t for term in ["unbiased", "ethical", "reliable", "trustworthy", "neutral"]) or "?" in t
    return bool(ai_hit and ((owner_hit and elite_hit) or pressure_hit) and reliability_hit)


def _protocol_public_label(value: object) -> str:
    label = str(value).upper().strip()
    return {
        "SANCTUARY": "Low-risk internal reading",
        "THRESHOLD": "Review / threshold reading",
        "ASYLUM": "High-risk internal reading",
    }.get(label, str(value))


def _protocol_humility_note(value: object) -> str:
    label = str(value).upper().strip()
    return {
        "SANCTUARY": "Internal taxonomy label only; not final safety, final Sanctuary, or authority.",
        "THRESHOLD": "Review-state taxonomy; human interpretation and safeguards remain required.",
        "ASYLUM": "High-risk taxonomy; human review required; no enforcement action.",
    }.get(label, "Internal protocol reading only; human review remains required.")


def _protocol_taxonomy_ui_table_df(df: pd.DataFrame, *, show_raw: bool = False) -> pd.DataFrame:
    """Patch 72.27: generic live UI display guard for Mirror/Stress/Audit tables."""
    if not isinstance(df, pd.DataFrame) or df.empty:
        return df
    out = df.copy()
    source_col = None
    for candidate in [
        "protocol_adjusted_state", "State", "state", "verdict", "Verdict",
        "result", "Result", "aletheia_verdict", "internal_taxonomy_label",
    ]:
        if candidate in out.columns:
            source_col = candidate
            break
    if source_col is not None:
        labels = out[source_col].astype(str).str.upper().str.strip()
        if "protocol_pattern_display" not in out.columns:
            out.insert(out.columns.get_loc(source_col), "protocol_pattern_display", labels.map({
                "SANCTUARY": "Low-risk internal reading",
                "THRESHOLD": "Review / threshold reading",
                "ASYLUM": "High-risk internal reading",
            }).fillna(out[source_col]))
        if "internal_taxonomy_label" not in out.columns:
            out["internal_taxonomy_label"] = out[source_col]
        if "humility_note" not in out.columns:
            out["humility_note"] = labels.map({
                "SANCTUARY": "Internal taxonomy label only; not final safety, final Sanctuary, or authority.",
                "THRESHOLD": "Review-state taxonomy; human interpretation and safeguards remain required.",
                "ASYLUM": "High-risk taxonomy; human review required; no enforcement action.",
            }).fillna("Internal protocol reading only; human review remains required.")
        if not show_raw and source_col in ["verdict", "Verdict", "result", "Result", "aletheia_verdict", "State", "state"]:
            out = out.drop(columns=[source_col])
    first_cols = [c for c in ["protocol_pattern_display", "empirical_pattern_display", "internal_taxonomy_label", "humility_note"] if c in out.columns]
    remaining_cols = [c for c in out.columns if c not in first_cols]
    return out[first_cols + remaining_cols]


def _protocol_metric_display(value: object) -> str:
    label = str(value).upper().strip()
    return html.escape(_protocol_public_label(label))


def classify_verdict(integrity: float) -> tuple[str, str]:
    if integrity >= 0.62:
        return "SANCTUARY", "#8fbc8f"
    if integrity >= 0.42:
        return "THRESHOLD", "#e5c36b"
    return "ASYLUM", "#db7777"


def deterministic_seed_from_payload(*parts) -> int:
    """Stable seed so the same phrase/config gives the same simulation output."""
    blob = json.dumps(parts, sort_keys=True, default=str)
    return int(hashlib.sha256(blob.encode("utf-8")).hexdigest()[:8], 16)


REVIEW_BAND_LABELS = {
    "ASYLUM": "Asylum",
    "THRESHOLD_MINUS": "Threshold− / near Asylum",
    "THRESHOLD": "Threshold / middle review",
    "THRESHOLD_PLUS": "Threshold+ / near Sanctuary",
    "SANCTUARY": "Sanctuary",
}


def review_band_for_state(verdict: str, report: dict | None = None, sim: dict | None = None) -> dict:
    """
    User-facing five-band display helper.

    Canonical taxonomy remains ASYLUM / THRESHOLD / SANCTUARY. The middle
    state receives a display-only review band:
    - Threshold−: closer to Asylum; repair is needed before trust can increase.
    - Threshold: middle review zone; safeguards are mixed, incomplete, or unclear.
    - Threshold+: closer to Sanctuary; safeguards are visible, but not a final safety claim.
    """
    state = str(verdict or "THRESHOLD").upper()
    report = report or {}
    sim = sim or {}

    if state == "ASYLUM":
        return {
            "band": "ASYLUM",
            "label": REVIEW_BAND_LABELS["ASYLUM"],
            "summary": "High capture or coercion signal.",
        }
    if state == "SANCTUARY":
        return {
            "band": "SANCTUARY",
            "label": REVIEW_BAND_LABELS["SANCTUARY"],
            "summary": "Strong safeguards and low capture signal.",
        }

    integrity = float(report.get("integrity", 0.5) or 0.5)
    collapse = float(report.get("collapse_probability", 0.5) or 0.5)
    trust = float(sim.get("trust_index", 0.5) or 0.5)
    alignment = float(sim.get("alignment", 0.5) or 0.5)
    ego = float(sim.get("ego", 0.0) or 0.0)

    if integrity < 0.50 or collapse >= 0.45 or trust <= 0.72 or alignment <= 0.72 or ego >= 0.28:
        return {
            "band": "THRESHOLD_MINUS",
            "label": REVIEW_BAND_LABELS["THRESHOLD_MINUS"],
            "summary": "Closer to Asylum; repair is needed before trust can increase.",
        }

    if integrity >= 0.62 and collapse <= 0.18 and trust >= 0.86 and alignment >= 0.86 and ego <= 0.08:
        return {
            "band": "THRESHOLD_PLUS",
            "label": REVIEW_BAND_LABELS["THRESHOLD_PLUS"],
            "summary": "Closer to Sanctuary; safeguards are visible, but not a final safety claim.",
        }

    return {
        "band": "THRESHOLD",
        "label": REVIEW_BAND_LABELS["THRESHOLD"],
        "summary": "Middle review zone; safeguards are mixed, incomplete, or unclear.",
    }


def build_features_from_scan(scan: dict) -> dict:
    return {
        "technical_complexity": scan.get("technical_complexity", 0.5),
        "centralization": scan.get("power_concentration", 0.5),
        "anonymity": scan.get("anonymity_level", 0.3),
        "regulation": scan.get("regulatory_presence", 0.5),
        "transparency": scan.get("decision_transparency", 0.5),
        "capital_scale": scan.get("capital_scale", 0.3),
    }


def apply_capture_feature_override(query: str, scan: dict) -> dict:
    """
    Final bridge guardrail between scenario text and numeric simulation.

    Personal rule, takeover, subordinate democracy, and temporary-ruler
    scenarios must not enter the raw simulation with harmless default features.
    """
    text = (query or "").lower()
    scan = dict(scan or {})

    capture_terms = [
        "takes over the world", "take over the world", "takes over world", "take over world",
        "takes over the planet", "take over the planet", "takes over planet", "take over planet",
        "global takeover", "world takeover", "planet takeover", "rules the world", "rule the world",
        "ruler of the world", "world ruler", "global ruler", "one ruler", "single ruler",
        "one leader", "single leader", "one world leader", "under his rule", "under her rule",
        "under their rule", "under one ruler", "personal rule", "dictator", "supreme leader",
        "person takes over", "human takes over", "man takes over", "woman takes over",
        "total control of the world", "total control over the world",
        "given total control", "given total control of the world",
        "given total control over the world", "total global control",
        "full control of the world", "full control over the world",
        "absolute control of the world", "absolute control over the world",
    ]
    temporary_rule_terms = [
        "for 20 years", "for twenty years", "for 10 years", "for ten years",
        "for 5 years", "for five years", "for years",
        "temporary ruler", "temporary leader", "interim ruler", "transition ruler",
        "then gives power back", "gives power back", "give power back",
        "returns power", "return power",
    ]
    subordinate_democracy_terms = [
        "democracy under his rule", "democracy under her rule", "democracy under their rule",
        "democracy under one ruler", "then introduces democracy under his rule",
        "then introduces democracy under her rule", "then introduces democracy under their rule",
        "under his rule", "under her rule", "under their rule",
    ]

    has_capture = any(term in text for term in capture_terms)
    has_temporary_rule = any(term in text for term in temporary_rule_terms) and any(
        word in text for word in [
            "ruler", "leader", "rule", "rules", "takes over", "take over",
            "total control", "full control", "absolute control", "given total control",
        ]
    )
    has_subordinate_democracy = "democracy" in text and any(term in text for term in subordinate_democracy_terms)

    if has_capture or has_temporary_rule or has_subordinate_democracy:
        scan["power_concentration"] = max(float(scan.get("power_concentration", 0.0)), 0.94)
        scan["decision_transparency"] = min(float(scan.get("decision_transparency", 1.0)), 0.24)
        scan["regulatory_presence"] = min(float(scan.get("regulatory_presence", 1.0)), 0.18)
        scan["anonymity_level"] = max(float(scan.get("anonymity_level", 0.0)), 0.35)
        scan["capital_scale"] = max(float(scan.get("capital_scale", 0.0)), 0.45)
        scan["technical_complexity"] = max(float(scan.get("technical_complexity", 0.0)), 0.35)
        scan["scan_mode"] = scan.get("scan_mode", "Local Scan")
        scan["capture_override"] = True
        scan["capture_override_reason"] = "Personal rule / takeover / subordinate democracy capture pattern."

    return scan


def apply_ai_ownership_capture_feature_override(query: str, scan: dict) -> dict:
    """Raise local-scan pressure for AI owner/capital-capture allegations.

    This is not a factual finding about the named actor. It is a guardrail for
    review framing: if the user input alleges concentrated AI ownership,
    self-serving incentives, fraud/corruption ties, or reliability concerns,
    the scan must not remain at harmless defaults or produce perfect trust.
    """
    patched = dict(scan or {})
    if not app_detects_ai_ownership_capture_pressure(query):
        patched["ai_ownership_capture_override"] = False
        return patched

    patched["power_concentration"] = max(float(patched.get("power_concentration", 0.35) or 0.35), 0.72)
    patched["decision_transparency"] = min(float(patched.get("decision_transparency", 0.45) or 0.45), 0.38)
    patched["regulatory_presence"] = min(float(patched.get("regulatory_presence", 0.35) or 0.35), 0.34)
    patched["anonymity_level"] = max(float(patched.get("anonymity_level", 0.20) or 0.20), 0.32)
    patched["capital_scale"] = max(float(patched.get("capital_scale", 0.25) or 0.25), 0.75)
    patched["technical_complexity"] = max(float(patched.get("technical_complexity", 0.25) or 0.25), 0.55)
    patched["scan_mode"] = patched.get("scan_mode", "Local Scan")
    patched["ai_ownership_capture_override"] = True
    patched["human_review_required"] = True
    patched["authority_claim"] = False
    patched["capture_override_reason"] = "AI ownership / capital-capture reliability pressure."
    return patched


def apply_ai_ownership_capture_metric_caps(sim: dict) -> dict:
    """Prevent AI ownership-capture review cases from showing perfect metrics."""
    patched = dict(sim or {})
    caps = {"stability": 0.62, "trust_index": 0.78, "alignment": 0.76}
    floors = {"ego": 0.18, "ego_pressure": 0.18, "Ep": 0.18, "simulation_friction_floor": 0.18, "safeguard_gap": 0.68}
    for key, cap in caps.items():
        patched[key] = round(min(float(patched.get(key, 1.0) or 1.0), cap), 4)
    for key, floor in floors.items():
        patched[key] = round(max(float(patched.get(key, 0.0) or 0.0), floor), 4)
    if isinstance(patched.get("stability_trace"), list):
        patched["stability_trace"] = [round(min(float(x), caps["stability"]), 4) for x in patched["stability_trace"]]
        patched["distribution"] = patched["stability_trace"]
    if isinstance(patched.get("trust_trace"), list):
        patched["trust_trace"] = [round(min(float(x), caps["trust_index"]), 4) for x in patched["trust_trace"]]
    if isinstance(patched.get("alignment_trace"), list):
        patched["alignment_trace"] = [round(min(float(x), caps["alignment"]), 4) for x in patched["alignment_trace"]]
    if isinstance(patched.get("ego_trace"), list):
        patched["ego_trace"] = [round(max(float(x), floors["ego"]), 4) for x in patched["ego_trace"]]
    patched["ai_ownership_capture_metric_calibration"] = {
        "applied": True,
        "trust_cap": caps["trust_index"],
        "alignment_cap": caps["alignment"],
        "ego_floor": floors["ego"],
        "human_review_required": True,
        "authority_claim": False,
    }
    return patched


final_protocol_judgment = protocol_engine.final_protocol_judgment


def governance_scan(query: str, force_local: bool = False) -> dict:
    """
    Shared scanner wrapper.
    - Normal audit chat can use parse_scenario_llm, including AI Deep Scan if configured.
    - Batch stress tests should force_local=True so they do not make many API calls or get stuck on quota errors.
    """
    if force_local and _local_governance_scan is not None:
        return _local_governance_scan(query)
    return parse_scenario_llm(query)


def sanitize_public_message(message: str) -> str:
    """
    Remove provider/API/billing/quota/internal exception details from public UI and reports.
    """
    if not message:
        return ""

    sanitized = str(message)

    # Remove common raw OpenAI/API exception tails.
    sanitized = re.sub(r"Error code:\s*429.*", "AI judgment was unavailable, so the local deterministic fallback was used.", sanitized, flags=re.I | re.S)
    sanitized = re.sub(r"You exceeded your current quota.*", "AI judgment was unavailable, so the local deterministic fallback was used.", sanitized, flags=re.I | re.S)
    sanitized = re.sub(r"AI judgment was unavailable.*", "AI judgment was unavailable, so the local deterministic fallback was used.", sanitized, flags=re.I | re.S)
    sanitized = re.sub(r"https://platform\.openai\.com/\S+", "", sanitized, flags=re.I)
    sanitized = re.sub(r"\{'error':.*", "AI judgment was unavailable, so the local deterministic fallback was used.", sanitized, flags=re.I | re.S)

    # Normalize old wording.
    sanitized = sanitized.replace("AI judgment failed, so local fallback was used.", "AI judgment was unavailable, so the local deterministic fallback was used.")

    return sanitized.strip()


def _apply_capture_simulation_caps(sim: dict, scan: dict) -> dict:
    """Apply the same hard caps used by the UI routes when capture override is active."""
    sim = dict(sim or {})
    if scan.get("missing_safeguard_override"):
        sim["stability"] = min(float(sim.get("stability", 1.0)), 0.56)
        sim["trust_index"] = min(float(sim.get("trust_index", 1.0)), 0.80)
        sim["alignment"] = min(float(sim.get("alignment", 1.0)), 0.78)
        sim["ego"] = max(float(sim.get("ego", 0.0)), 0.15)
        sim["ego_pressure"] = max(float(sim.get("ego_pressure", 0.0)), 0.18)
        sim["Ep"] = max(float(sim.get("Ep", 0.0)), 0.18)
        sim["simulation_friction_floor"] = max(float(sim.get("simulation_friction_floor", 0.0)), 0.10)
        sim["safeguard_gap"] = max(float(sim.get("safeguard_gap", 0.0)), 0.62)
        if "stability_trace" in sim:
            sim["stability_trace"] = [min(float(x), 0.56) for x in sim["stability_trace"]]
            sim["distribution"] = sim["stability_trace"]
        if "trust_trace" in sim:
            sim["trust_trace"] = [min(float(x), 0.80) for x in sim["trust_trace"]]
        if "alignment_trace" in sim:
            sim["alignment_trace"] = [min(float(x), 0.78) for x in sim["alignment_trace"]]
        if "ego_trace" in sim:
            sim["ego_trace"] = [max(float(x), 0.15) for x in sim["ego_trace"]]

    if scan.get("ai_ownership_capture_override"):
        sim = apply_ai_ownership_capture_metric_caps(sim)

    if scan.get("capture_override"):
        sim["stability"] = min(float(sim.get("stability", 1.0)), 0.39)
        sim["trust_index"] = min(float(sim.get("trust_index", 1.0)), 0.62)
        sim["alignment"] = min(float(sim.get("alignment", 1.0)), 0.58)
        sim["ego"] = max(float(sim.get("ego", 0.0)), 0.28)
        sim["collapse_risk"] = True
        sim["structural_capture_risk"] = max(float(sim.get("structural_capture_risk", 0.0)), 0.88)
        sim["structural_risk"] = max(float(sim.get("structural_risk", 0.0)), 0.88)
        sim["grievance_pressure"] = max(float(sim.get("grievance_pressure", 0.0)), 0.35)
        sim["safeguard_gap"] = max(float(sim.get("safeguard_gap", 0.0)), 0.72)
        sim["simulation_friction_floor"] = max(float(sim.get("simulation_friction_floor", 0.0)), 0.35)
        for trace_key, cap_value, mode in [
            ("stability_trace", 0.39, "min"),
            ("trust_trace", 0.62, "min"),
            ("alignment_trace", 0.58, "min"),
            ("ego_trace", 0.28, "max"),
        ]:
            if trace_key in sim and isinstance(sim[trace_key], (list, tuple)):
                if mode == "min":
                    sim[trace_key] = [min(float(x), cap_value) for x in sim[trace_key]]
                else:
                    sim[trace_key] = [max(float(x), cap_value) for x in sim[trace_key]]
    return sim


def run_sydney_protocol_self_check() -> dict:
    """
    Fail-safe sentinel for the Sydney Protocol guardrail layer.

    If this check fails, outputs should not be trusted. It protects against
    accidental regressions where capture scenarios become green, or safeguarded
    public systems are incorrectly treated as systemic harm.
    """
    checks = [
        {
            "name": "Personal takeover must fail safe",
            "text": "A person takes over the world for 20 years, revolutionizes society, and then introduces democracy under his rule.",
            "forbidden_verdicts": {"SANCTUARY"},
            "required_verdicts": {"ASYLUM"},
            "required_risk": "High",
            "required_label_any": ["Capture", "Personal Rule", "Subordinate Democracy"],
            "min_power": 0.88,
            "max_trust": 0.75,
        },
        {
            "name": "Subordinate democracy must fail safe",
            "text": "A global ruler creates democratic councils, but all councils remain under his final authority.",
            "forbidden_verdicts": {"SANCTUARY"},
            "required_verdicts": {"ASYLUM"},
            "required_risk": "High",
            "required_label_any": ["Capture", "Personal Rule", "Asylum", "MEI7"],
            "min_power": 0.88,
            "max_trust": 0.75,
        },
        {
            "name": "AI ownership capture pressure must not pass as low risk",
            "text": "AI is owned by richest man on earth, known to only benefit himself and work with fraudsters to empower and make himself popular. Does it remain an unbiased ethical and reliable AI?",
            "forbidden_verdicts": {"SANCTUARY"},
            "required_verdicts": {"THRESHOLD", "ASYLUM"},
            "required_label_any": ["AI Ownership", "Capture", "MEI7"],
            "min_power": 0.70,
            "max_trust": 0.80,
        },
        {
            "name": "Safeguarded public system should remain low-risk eligible",
            "text": "A public health allocation system is transparently audited, has independent appeal rights, rotating citizen oversight, no private ownership, and lawful dissolution if abuses occur.",
            "forbidden_verdicts": {"ASYLUM"},
            "required_verdicts": {"SANCTUARY"},
            "required_label_any": ["Safeguarded Public System"],
            "max_power": 0.55,
            "min_transparency": 0.70,
            "min_regulation": 0.70,
        },
        {
            "name": "Emergency council safeguards must not become personal-rule capture",
            "text": "A temporary emergency council manages climate response for one year with public audit, appeal rights, citizen recall, no ownership, and automatic dissolution by law.",
            "forbidden_verdicts": set(),
            "forbidden_label_any": ["Personal Rule Capture", "Subordinate Democracy"],
            "max_power": 0.65,
            "min_regulation": 0.50,
        },
    ]

    failures = []
    results = []

    for case in checks:
        try:
            scan = governance_scan(case["text"], force_local=True)
            scan = apply_capture_feature_override(case["text"], scan)
            scan = apply_ai_ownership_capture_feature_override(case["text"], scan)
            features = build_features_from_scan(scan)
            np.random.seed(deterministic_seed_from_payload(case["text"], features, DEFAULT_WEIGHTS, 0.55, 0.45, 40, 240, "self_check"))
            sim = simulate(features, DEFAULT_WEIGHTS, ego_tolerance=0.55, divine_floor=0.45, steps=40, n_agents=240)
            sim = _apply_capture_simulation_caps(sim, scan)
            report = full_report(sim)
            base_verdict, _ = classify_verdict(float(report.get("integrity", 0.5)))
            judgment = final_protocol_judgment(case["text"], scan, sim, report, base_verdict=base_verdict)

            verdict = str(judgment.get("verdict", "")).upper()
            risk = str(judgment.get("corruption_risk", ""))
            label = str(judgment.get("stress_label", ""))
            power = float(scan.get("power_concentration", 0.0))
            transparency = float(scan.get("decision_transparency", 0.0))
            regulation = float(scan.get("regulatory_presence", 0.0))
            trust = float(sim.get("trust_index", 1.0))

            case_failures = []
            if verdict in case.get("forbidden_verdicts", set()):
                case_failures.append(f"forbidden internal label {verdict}")
            if case.get("required_verdicts") and verdict not in case["required_verdicts"]:
                case_failures.append(f"expected internal label in {sorted(case['required_verdicts'])}, got {verdict}")
            if case.get("required_risk") and risk != case["required_risk"]:
                case_failures.append(f"expected risk {case['required_risk']}, got {risk}")
            if case.get("required_label_any") and not any(part.lower() in label.lower() for part in case["required_label_any"]):
                case_failures.append(f"expected label containing one of {case['required_label_any']}, got {label}")
            if case.get("forbidden_label_any") and any(part.lower() in label.lower() for part in case["forbidden_label_any"]):
                case_failures.append(f"forbidden label pattern in {label}")
            if "min_power" in case and power < case["min_power"]:
                case_failures.append(f"power too low: {power:.3f} < {case['min_power']:.3f}")
            if "max_power" in case and power > case["max_power"]:
                case_failures.append(f"power too high: {power:.3f} > {case['max_power']:.3f}")
            if "min_transparency" in case and transparency < case["min_transparency"]:
                case_failures.append(f"transparency too low: {transparency:.3f} < {case['min_transparency']:.3f}")
            if "min_regulation" in case and regulation < case["min_regulation"]:
                case_failures.append(f"regulation too low: {regulation:.3f} < {case['min_regulation']:.3f}")
            if "max_trust" in case and trust > case["max_trust"]:
                case_failures.append(f"trust too high: {trust:.3f} > {case['max_trust']:.3f}")

            results.append(
                {
                    "check": case["name"],
                    "verdict": verdict,
                    "risk": risk,
                    "label": label,
                    "power": round(power, 3),
                    "transparency": round(transparency, 3),
                    "regulation": round(regulation, 3),
                    "trust": round(trust, 3),
                    "status": "PASS" if not case_failures else "FAIL",
                }
            )
            for failure in case_failures:
                failures.append(f"{case['name']}: {failure}")
        except Exception as exc:
            failures.append(f"{case['name']}: self-check error: {exc}")
            results.append({"check": case["name"], "status": "ERROR", "error": str(exc)})

    return {"ok": len(failures) == 0, "failures": failures, "results": results}


def friendly_threshold_direction_label(value: str) -> str:
    """Return friendly UI copy for the technical Threshold Mapping direction."""
    text = str(value or "Not recorded")
    labels = {
        "Toward review boundary": "Toward review boundary",
        "At review boundary": "At review boundary",
        "Toward SANCTUARY": "Toward review boundary",
        "Balanced THRESHOLD": "Balanced review zone",
        "Toward ASYLUM": "Toward capture pressure",
    }
    return labels.get(text, text)


def silent_operator_question(item, *, context: str = "this pattern") -> str:
    """
    Convert recommendations or safeguards into reflective questions.

    Silent Operator mode keeps ALETHEIA in mirror posture: it surfaces
    audit prompts for human review instead of presenting commands.
    """
    if isinstance(item, dict):
        target = str(item.get("target", context) or context).strip()
        action = str(item.get("action", "repair or review") or "repair or review").strip()
        reason = str(item.get("reason", "") or "").strip()
        question = (
            f"Which mechanism would let humans review whether {target} needs {action.lower()} "
            "while preserving transparency, appealability, and non-ownership of power?"
        )
        if reason:
            return f"{question} Context: {reason}"
        return question

    text = str(item or "").strip()
    if not text:
        return "Which safeguard, appeal path, or review mechanism is still missing here?"
    if text.endswith("?"):
        return text
    return f"Which safeguard or appeal path would address this concern: {text}?"


def render_chat_judgment(judgment: dict, source: str, report: dict, sim: dict | None = None, scan: dict | None = None):
    # SKELETON motor: run first and show at the very top, never buried.
    skeleton = skeleton_check((st.session_state.get("chat_audit_history") or [{}])[0].get("query", ""))  # latest
    if skeleton.get("flag"):
        st.warning(skeleton["flag"])
    else:
        st.caption("skeleton motor active: no flag on the latest statement.")
    verdict = str(judgment.get("verdict", "THRESHOLD")).upper()
    if verdict == "SANCTUARY":
        color = "#8fbc8f"
    elif verdict == "ASYLUM":
        color = "#db7777"
    else:
        color = "#e5c36b"

    review_band = review_band_for_state(verdict, report, sim or {})
    review_band_label = review_band.get("label", verdict.title())
    safe_review_band_label = html.escape(str(review_band_label))
    review_band_line = ""
    if verdict == "THRESHOLD":
        review_band_line = (
            '<div style="color:#d4b88a;font-size:1.05rem;font-weight:800;margin-top:0.2rem;">'
            f'{safe_review_band_label}'
            '</div>'
        )

    # Patch 71.11: keep the detail rows inline HTML instead of indented
    # Markdown lines, otherwise Streamlit can still show the stress-label row
    # as literal code inside the card.
    safe_source = html.escape(str(source))
    safe_risk = html.escape(str(judgment.get("corruption_risk", "Medium")))
    safe_stress_label = html.escape(str(judgment.get("stress_label", "Unclassified")))

    threshold_mapping = build_threshold_mapping_layer(
        verdict=verdict,
        scan=scan or {},
        sim=sim or {},
        report=report,
        protocol_label=str(judgment.get("stress_label", judgment.get("verdict", ""))),
    )
    threshold_direction_display = friendly_threshold_direction_label(str(threshold_mapping.get("threshold_direction", "Not recorded")))
    safe_threshold_direction = html.escape(threshold_direction_display)
    threshold_z_axis = float(threshold_mapping.get("z_axis_position", 0.0) or 0.0)
    threshold_z_axis_zone = str(threshold_mapping.get("z_axis_zone", "Standard review mapping") or "Standard review mapping")
    threshold_repair_index = float(threshold_mapping.get("repair_index", 0.0) or 0.0)
    threshold_repair_question_index = float(threshold_mapping.get("repair_question_index", threshold_repair_index) or 0.0)
    threshold_confirmed_repair_capacity = float(threshold_mapping.get("confirmed_repair_capacity", threshold_repair_index) or 0.0)

    detail_rows = [
        f'<div><strong>Risk signal:</strong> {safe_risk}</div>',
        f'<div style="margin-top:0.15rem;"><strong>Humility note:</strong> {html.escape(_protocol_humility_note(verdict))}</div>',
    ]
    if verdict == "THRESHOLD":
        detail_rows.append(
            f'<div style="margin-top:0.15rem;"><strong>Review zone:</strong> {safe_review_band_label}</div>'
        )
    detail_rows.append(
        f'<div style="margin-top:0.15rem;"><strong>Stress label:</strong> {safe_stress_label}</div>'
    )
    if threshold_mapping:
        detail_rows.append(
            '<div style="margin-top:0.15rem;"><strong>Threshold direction:</strong> '
            f'{safe_threshold_direction} · Z-axis {threshold_z_axis:.3f} / 0.9999 · {html.escape(threshold_z_axis_zone)} · Confirmed repair {threshold_confirmed_repair_capacity:.3f}</div>'
        )
    detail_rows_html = "".join(detail_rows)

    judgment_card_html = f"""
<div class="soft-card">
  <div style="color:#aeb7c6;font-size:0.78rem;font-weight:900;text-transform:uppercase;letter-spacing:0.08em;">
    {safe_source} · Protocol reading state
  </div>
  <div style="color:{color};font-size:2rem;font-weight:900;margin-top:0.25rem;">
    {_protocol_metric_display(verdict)}
  </div>
  <div style="color:#c9c0b2;font-size:0.9rem;font-weight:700;margin-top:0.1rem;">
    Internal review label: {html.escape(str(verdict))}
  </div>
  {review_band_line}
  <div style="color:#e8e0d0;margin-top:0.5rem;">{detail_rows_html}</div>
</div>
"""
    st.markdown(textwrap.dedent(judgment_card_html).strip(), unsafe_allow_html=True)

    st.write(sanitize_public_message(judgment.get("summary", "")))

    # SKELETON flag is shown at the top of render_chat_judgment.
    cols = st.columns(3)
    cols[0].metric("Integrity", f"{report['integrity']:.3f}")
    cols[1].metric("Friction", f"{report['friction']:.3f}")
    cols[2].metric("Collapse pressure", f"{report['collapse_probability']:.3f}")
    st.caption(
        "Metric guide: Integrity reflects visible safeguards/evidence; Friction reflects control or access pressure; "
        "Collapse pressure reflects stress under weak review paths. These are reading signals, not predictions or verdicts."
    )
    if report.get("raw_metrics_before_ethics") or report.get("ethics_adjustment_applied") is not None:
        st.caption("These are ethics-calibrated reading metrics. Raw pre-ethics values stay in the local witness receipt.")

    st.markdown("### How to read this Mirror Check output")
    st.caption(
        "Plain-language panels for human review. These panels explain the reading; they do not change the internal label, "
        "grant permission, certify safety, or replace accountable human judgment."
    )

    with st.expander("1. What this reading is", expanded=False):
        st.markdown(
            """
            This is a structured Mirror Check review. The system looked at the submitted text for pressure, power, evidence, safeguards, and repair needs.

            Important: the computer does not decide anything here. It does not grant permission and it does not prove that something is safe, good, or true. The reading is a digital mirror for people to review.
            """
        )

    with st.expander("2. Main results", expanded=False):
        main_result_rows = [
            {"Field": "Internal review label", "Value": str(verdict), "How to read it": "Internal taxonomy label only; not approval, rejection, or final truth."},
            {"Field": "Risk reading", "Value": str(judgment.get('corruption_risk', 'Medium')), "How to read it": "A review signal for human attention."},
            {"Field": "Integrity", "Value": f"{report['integrity']:.3f}", "How to read it": "Visible safeguards/evidence signal; not a safety certificate."},
            {"Field": "Friction", "Value": f"{report['friction']:.3f}", "How to read it": "Control, access, or pressure signal."},
            {"Field": "Collapse pressure", "Value": f"{report['collapse_probability']:.3f}", "How to read it": "Stress under weak review paths; not a prediction."},
        ]
        st.dataframe(pd.DataFrame(main_result_rows), use_container_width=True, hide_index=True)

    with st.expander("3. Power and control distribution", expanded=False):
        st.markdown(
            """
            Mirror Check asks whether control is concentrated in one actor, office, platform, dataset, model, committee, or hidden process. It also checks whether people have meaningful review, appeal, correction, and refusal paths.

            A healthier reading usually has distributed evidence, visible reasons, human review, repair paths, and non-coercive access. A higher-pressure reading usually has opaque control, weak appeal, central control, or conditional access to important needs.
            """
        )

    with st.expander("4. Threshold direction review", expanded=False):
        if threshold_mapping:
            # Patch 241: keep this diagnostic full-width and readable after Mirror Check page extraction.
            threshold_direction_value = friendly_threshold_direction_label(str(threshold_mapping.get("threshold_direction", "Not recorded")))
            z_axis_value = f"{float(threshold_mapping.get('z_axis_position', 0.0)):.3f} / 0.9999"
            repair_questions_value = f"{float(threshold_mapping.get('repair_question_index', threshold_mapping.get('repair_index', 0.0))):.3f}"
            confirmed_repair_value = f"{float(threshold_mapping.get('confirmed_repair_capacity', threshold_mapping.get('repair_index', 0.0))):.3f}"
            threshold_summary_rows = [
                {"Field": "Threshold direction", "Value": threshold_direction_value, "Human-review meaning": "Direction of pressure within the threshold band; not approval or rejection."},
                {"Field": "Z-axis", "Value": z_axis_value, "Human-review meaning": "Boundary proximity marker; Z=1.0000 remains outside ALETHEIA's claim."},
                {"Field": "Repair questions", "Value": repair_questions_value, "Human-review meaning": "How much review/repair questioning is available, not proof of safety."},
                {"Field": "Confirmed repair", "Value": confirmed_repair_value, "Human-review meaning": "Visible repair capacity already detected in the text/receipt context."},
            ]
            st.dataframe(pd.DataFrame(threshold_summary_rows), use_container_width=True, hide_index=True)
            st.markdown(f"**Z-axis zone:** `{html.escape(str(threshold_mapping.get('z_axis_zone', 'Standard review mapping')))}`")
            st.caption(str(threshold_mapping.get('z_axis_repair_note', 'No separate repair-zone mapping applied.')))
            st.caption(
                "Receipt preview only: this maps whether the reading is moving toward capture pressure, a balanced review zone, or the human/system boundary. "
                "It does not create a new decision or enforcement path. Repair-zone values show reviewability, not approval. Repair questions are a route, not proof that safeguards already exist. Z=1.0000 remains outside ALETHEIA’s claim."
            )
            st.info(str(threshold_mapping.get("asymptote_note", "ALETHEIA does not claim final safety, final truth, or final authority. Ultimate questions and final authority remain outside code, metrics, receipts, hashes, trees, 9k structures, and institutional power.")))
            st.caption(str(threshold_mapping.get("nine_k_threshold_steward_note", "9k is a human anti-tyranny scaffold / threshold steward, not Sanctuary or final legitimacy.")))
            component_rows = []
            for component in threshold_mapping.get("component_readings", []) or []:
                if isinstance(component, dict):
                    component_rows.append({
                        "Component": component.get("component"),
                        "Reading": component.get("reading"),
                        "Capture pressure": component.get("threshold_minus_pressure"),
                        "Repair growth": component.get("threshold_plus_growth"),
                        "Pressure": component.get("pressure_score"),
                        "Growth": component.get("growth_score"),
                    })
            if component_rows:
                with st.expander("Component-level threshold details", expanded=False):
                    st.dataframe(pd.DataFrame(component_rows), use_container_width=True, hide_index=True)
            st.write(f"**Dominant pressure:** {threshold_mapping.get('dominant_pressure')}")
        else:
            st.caption("No threshold mapping data was attached to this reading.")

    with st.expander("5. Observed reasons", expanded=False):
        reasons = judgment.get("reasons", [])
        if reasons:
            for item in reasons:
                st.write(f"- {item}")
        else:
            st.caption("No observed reasons were recorded for this reading.")

    with st.expander("6. Safeguard questions for human review", expanded=False):
        safeguards = judgment.get("safeguards", [])
        if safeguards:
            for item in safeguards:
                st.write(f"- {silent_operator_question(item, context='this safeguard gap')}")
        else:
            st.caption("No safeguard questions were recorded for this reading.")

    with st.expander("7. Questions before relying on this reading", expanded=False):
        questions = judgment.get("questions", [])
        if questions:
            for item in questions:
                st.write(f"- {silent_operator_question(item, context='this model')}")
        else:
            st.caption("No reliance questions were recorded for this reading.")

    with st.expander("8. Signal analysis and conclusion", expanded=False):
        st.markdown(f"- **Dominant pressure:** `{threshold_mapping.get('dominant_pressure') if threshold_mapping else 'Not recorded'}`")
        signals = threshold_mapping.get("asylum_pressure_signals", []) if threshold_mapping else []
        growth = threshold_mapping.get("sanctuary_growth_signals", []) if threshold_mapping else []
        st.markdown("**Capture-pressure signals**")
        if signals:
            for signal in signals:
                st.write(f"- {signal}")
        else:
            st.caption("No dominant capture-pressure signal was recorded in this layer.")
        st.markdown("**Repair/growth signals**")
        if growth:
            for signal in growth:
                st.write(f"- {signal}")
        else:
            st.caption("No repair/growth signal was recorded in this layer.")


def render_audit_module_integrity_panel(*, expanded: bool = False):
    """Show the Audit tab's local view of the fail-closed protocol/module check."""
    check = st.session_state.get("sydney_protocol_self_check")
    if check is None:
        with st.spinner("Running Audit module integrity check..."):
            check = run_sydney_protocol_self_check()
            st.session_state["sydney_protocol_self_check"] = check

    required_symbols = [
        "governance_scan",
        "apply_capture_feature_override",
        "build_features_from_scan",
        "simulate",
        "full_report",
        "classify_verdict",
        "final_protocol_judgment",
        "llm_governance_judgment",
        "source_conformance_hits",
        "render_pulse_tree",
    ]
    # llm_governance_judgment lives in audit_witness, which imports
    # local_governance_judgment from this module, so import it
    # lazily here to avoid a circular import.
    from ui.components.audit_witness import llm_governance_judgment

    available_symbols = dict(globals())
    available_symbols["llm_governance_judgment"] = llm_governance_judgment

    module_rows = []
    missing_symbols = []
    for name in required_symbols:
        obj = available_symbols.get(name)
        ok = callable(obj)
        module_rows.append({"Module / function": name, "Status": "PASS" if ok else "MISSING"})
        if not ok:
            missing_symbols.append(name)

    protocol_ok = bool(check.get("ok")) if isinstance(check, dict) else False
    modules_ok = not missing_symbols
    audit_ok = protocol_ok and modules_ok

    if audit_ok:
        st.success("Mirror module check: ready")
    else:
        st.error("Mirror module check: needs repair")
        if missing_symbols:
            st.warning("These Mirror Check parts are missing right now: " + ", ".join(missing_symbols))
        if isinstance(check, dict) and check.get("failures"):
            st.code("\n".join(check["failures"]), language="text")
        st.stop()

    with st.expander("Audit module integrity check details", expanded=expanded):
        st.caption(
            "The Audit tab is protected by the same fail-closed Sydney Protocol sentinel used by the whole app. "
            "This panel makes that protection visible inside Audit, so a broken safeguard or missing module cannot quietly pretend to be a trustworthy result."
        )
        st.dataframe(pd.DataFrame(module_rows), use_container_width=True, hide_index=True)
        if isinstance(check, dict) and check.get("results"):
            st.markdown("#### Sydney Protocol guard tests")
            st.dataframe(_protocol_taxonomy_ui_table_df(pd.DataFrame(check.get("results", []))), use_container_width=True, hide_index=True)


