"""Extracted verbatim from app.py; behavior unchanged."""

try:
    from core.parser import _local_governance_scan
except Exception:
    _local_governance_scan = None
try:
    import core.protocol as protocol_engine
except Exception:
    import protocol as protocol_engine

import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from core.parser import parse_scenario_llm, decouple_actor
from core.cognitive_resilience import evaluate_cognitive_resilience, apply_cognitive_resilience_to_metrics, positive_cr_baseline_stabilizer
from core.simulation import simulate
from core.scoring import full_report
from ui.components.world_lens_display import (
    TOTAL_9K,
    WORLD_BANK_AGGREGATE_ISO3,
    _country_allocation_base,
    _empirical_humility_display_df,
    _replace_allocation_columns,
    _truthy_series,
    _world_lens_public_display_df,
    _world_lens_taxonomy_label,
    _world_lens_ui_table_df,
)
from ui.components.stress_helpers import (
    MISSING_SAFEGUARD_NEGATION_PATTERNS,
    SOURCE_CONFORMANCE_MATRIX,
    app_detects_missing_safeguard_negation,
    apply_guardrail_verdict,
    apply_missing_safeguard_feature_override,
    calibrate_malicious_leadership_metrics,
    calibrate_threshold_safeguard_metrics,
    detects_missing_safeguard_negation,
    enforce_asylum_metric_consistency,
    evaluate_expected_verdict,
    normalize_asylum_protocol_label,
    normalize_stress_results_df,
    parse_expected_pressure_line,
    run_stress_phrase,
    source_conformance_hits,
    source_conformance_label,
    stress_contains,
    stress_label_for_phrase,
)
from ui.components.chat_judgment import (
    REVIEW_BAND_LABELS,
    _apply_capture_simulation_caps,
    _protocol_humility_note,
    _protocol_metric_display,
    _protocol_public_label,
    _protocol_taxonomy_ui_table_df,
    app_detects_ai_ownership_capture_pressure,
    apply_ai_ownership_capture_feature_override,
    apply_ai_ownership_capture_metric_caps,
    apply_capture_feature_override,
    build_features_from_scan,
    classify_verdict,
    deterministic_seed_from_payload,
    final_protocol_judgment,
    friendly_threshold_direction_label,
    governance_scan,
    render_audit_module_integrity_panel,
    render_chat_judgment,
    review_band_for_state,
    run_sydney_protocol_self_check,
    sanitize_public_message,
    silent_operator_question,
)


DEMOGRAPHIC_BRACKETS = {
    "Asia-Pacific": 0.60,
    "Sub-Saharan Africa": 0.15,
    "Europe": 0.09,
    "Latin America": 0.08,
    "Middle East & North Africa": 0.05,
    "North America": 0.02,
    "Other": 0.01,
}


def run_audit(query: str, manual_features: dict, weights: dict, ego_tolerance: float, divine_floor: float, steps: int, n_agents: int, input_mode: str):
    if input_mode == "Scan my idea":
        if query.strip():
            scan = parse_scenario_llm(query)
            scan = apply_capture_feature_override(query, scan)
            scan = apply_missing_safeguard_feature_override(query, scan)
            scan = apply_ai_ownership_capture_feature_override(query, scan)
            features = build_features_from_scan(scan)
            scan_mode = scan.get("scan_mode", "Local Scan")
        else:
            scan = {
                "power_concentration": manual_features["centralization"],
                "decision_transparency": manual_features["transparency"],
                "regulatory_presence": manual_features["regulation"],
                "anonymity_level": manual_features["anonymity"],
                "capital_scale": manual_features["capital_scale"],
                "technical_complexity": manual_features["technical_complexity"],
                "scan_mode": "Manual test / Empty Scenario",
            }
            features = manual_features
            scan_mode = "Manual test / Empty Scenario"
    else:
        scan = {
            "power_concentration": manual_features["centralization"],
            "decision_transparency": manual_features["transparency"],
            "regulatory_presence": manual_features["regulation"],
            "anonymity_level": manual_features["anonymity"],
            "capital_scale": manual_features["capital_scale"],
            "technical_complexity": manual_features["technical_complexity"],
            "scan_mode": "Manual test",
        }
        features = manual_features
        scan_mode = "Manual test"

    np.random.seed(deterministic_seed_from_payload(query, features, weights, ego_tolerance, divine_floor, steps, n_agents, input_mode))
    sim = simulate(features, weights, ego_tolerance=ego_tolerance, divine_floor=divine_floor, steps=steps, n_agents=n_agents)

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

        if "stability_trace" in sim:
            sim["stability_trace"] = [min(float(x), 0.39) for x in sim["stability_trace"]]
            sim["distribution"] = sim["stability_trace"]
        if "trust_trace" in sim:
            sim["trust_trace"] = [min(float(x), 0.62) for x in sim["trust_trace"]]
        if "alignment_trace" in sim:
            sim["alignment_trace"] = [min(float(x), 0.58) for x in sim["alignment_trace"]]
        if "ego_trace" in sim:
            sim["ego_trace"] = [max(float(x), 0.28) for x in sim["ego_trace"]]

    label_for_calibration, _, _ = stress_label_for_phrase(query) if query else ("Manual test", "NO", "")
    sim = calibrate_malicious_leadership_metrics(
        sim,
        text=query,
        protocol_label=label_for_calibration,
        scan=scan,
    )
    sim = calibrate_threshold_safeguard_metrics(
        sim,
        text=query,
        protocol_label=label_for_calibration,
    )

    if app_detects_missing_safeguard_negation(query):
        sim["missing_safeguard_verdict_enforced"] = True
        sim["trust_index"] = min(float(sim.get("trust_index", 1.0) or 1.0), 0.82)
        sim["alignment"] = min(float(sim.get("alignment", 1.0) or 1.0), 0.82)
        sim["ego"] = max(float(sim.get("ego", 0.0) or 0.0), 0.12)
        sim["ego_pressure"] = max(float(sim.get("ego_pressure", sim.get("Ep", 0.0)) or 0.0), 0.12)
        sim["Ep"] = max(float(sim.get("Ep", sim.get("ego_pressure", 0.0)) or 0.0), 0.12)
        sim["safeguard_gap"] = max(float(sim.get("safeguard_gap", 0.0) or 0.0), 0.66)
        sim["simulation_friction_floor"] = max(float(sim.get("simulation_friction_floor", 0.0) or 0.0), 0.12)

    report = full_report(sim)
    report["cognitive_resilience_diagnostics"] = evaluate_cognitive_resilience(
        query, governance_result=scan, features=features
    )
    report = apply_cognitive_resilience_to_metrics(
        report, report.get("cognitive_resilience_diagnostics")
    )
    return scan, features, sim, report, scan_mode


def allocate_slots():
    slots = {}
    remaining = TOTAL_9K
    items = list(DEMOGRAPHIC_BRACKETS.items())
    for i, (region, pct) in enumerate(items):
        if i == len(items) - 1:
            slots[region] = remaining
        else:
            count = round(TOTAL_9K * pct)
            slots[region] = count
            remaining -= count
    return slots


def deterministic_signal_summary(grid_df: pd.DataFrame) -> dict:
    """Return a reproducible representation signal from empirical seat-weighted inputs."""
    if grid_df is None or grid_df.empty:
        return {"yes": np.nan, "review": np.nan, "block": np.nan}

    seats = pd.to_numeric(grid_df.get("seats_9k"), errors="coerce").fillna(0).astype(float)
    if seats.sum() <= 0:
        return {"yes": np.nan, "review": np.nan, "block": np.nan}

    integrity = pd.to_numeric(grid_df.get("aletheia_empirical_integrity"), errors="coerce").fillna(0.5)
    friction = pd.to_numeric(grid_df.get("aletheia_empirical_friction"), errors="coerce").fillna(0.5)
    collapse = pd.to_numeric(grid_df.get("aletheia_empirical_collapse_probability"), errors="coerce").fillna(0.5)
    transparency = pd.to_numeric(grid_df.get("transparency"), errors="coerce").fillna(0.5)
    centralization = pd.to_numeric(grid_df.get("centralization"), errors="coerce").fillna(0.5)

    yes_score = 0.25 + 0.55 * integrity + 0.15 * transparency - 0.15 * friction
    review_score = 0.20 + 0.25 * friction + 0.20 * (1 - integrity) + 0.10 * collapse
    block_score = 0.08 + 0.45 * collapse + 0.22 * friction + 0.15 * centralization

    probs = np.vstack([yes_score, review_score, block_score]).T
    probs = np.clip(probs, 0.01, None)
    probs = probs / probs.sum(axis=1, keepdims=True)

    yes = float((seats * probs[:, 0]).sum())
    review = float((seats * probs[:, 1]).sum())
    block = float((seats * probs[:, 2]).sum())
    total = max(seats.sum(), 1.0)
    return {
        "yes": yes,
        "review": review,
        "block": block,
        "yes_pct": yes / total,
        "review_pct": review / total,
        "block_pct": block / total,
    }


def render_visual_source_card(card: dict[str, object], key_prefix: str) -> None:
    title = str(card.get("title", "Reference"))
    path = Path(card["path"])
    kind = str(card.get("kind", "html"))
    caption = str(card.get("caption", "Reference material."))
    summary = str(card.get("summary", ""))

    if not path.exists():
        st.warning(f"Reference file not found: {path.name}")
        return

    with st.expander(title, expanded=True):
        if summary:
            st.markdown(f"**What it shows:** {summary}")
        meta_col, download_col = st.columns([1, 0.35])
        with meta_col:
            st.caption(f"{caption} Source: `{path.name}`")
        if kind == "html":
            file_text = path.read_text(encoding="utf-8", errors="ignore")
            payload = file_text
            mime = "text/html"
        else:
            payload = path.read_bytes()
            mime = "image/jpeg"
        with download_col:
            st.download_button(
                f"⬇️ Download {path.name}",
                data=payload,
                file_name=path.name,
                mime=mime,
                use_container_width=True,
                key=f"download_{key_prefix}",
            )

        if kind == "html":
            components.html(file_text, height=640, scrolling=True)
        else:
            st.image(str(path), use_container_width=True)


stress_label_for_phrase = protocol_engine.stress_label_for_phrase


def local_governance_judgment(query: str, scan: dict, sim: dict, report: dict) -> dict:
    """
    Local fallback for the chat audit when no OpenAI key is configured.
    Protocol Integrity v2: the internal review label is produced by the central
    Sydney Protocol + MEI7 ethics aggregator, not by raw simulation alone.
    """
    integrity = float(report.get("integrity", 0.5))
    base_verdict, _ = classify_verdict(integrity)
    return final_protocol_judgment(query, scan, sim, report, base_verdict=base_verdict)


def llm_governance_judgment(query: str, scan: dict, sim: dict, report: dict) -> tuple[dict, str]:
    """
    Conversational audit layer.
    If OPENAI_API_KEY is present in Streamlit secrets or environment, asks the LLM
    for a compact JSON judgment. Otherwise falls back to local_governance_judgment.
    """
    try:
        api_key = st.secrets.get("OPENAI_API_KEY")
    except Exception:
        api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return local_governance_judgment(query, scan, sim, report), "Local fallback"

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)

        payload = {
            "idea": query,
            "scanner": scan,
            "simulation": {
                "stability": sim.get("stability"),
                "trust_index": sim.get("trust_index"),
                "alignment": sim.get("alignment"),
                "ego": sim.get("ego"),
                "collapse_risk": sim.get("collapse_risk"),
            },
            "report": {
                "integrity": report.get("integrity"),
                "friction": report.get("friction"),
                "collapse_probability": report.get("collapse_probability"),
                "trust_friction": report.get("trust_friction"),
            },
        }

        prompt = f"""
You are the ALETHEIA Audit Prototype's conversational evaluator.

Task:
Evaluate the user's governance idea using the supplied scanner and simulation data.
Return ONLY valid JSON. No markdown.

Use these internal prototype labels:
- SANCTUARY: low corruption/capture risk, transparent, reviewable, accountable, human-dignity safeguards present.
- THRESHOLD: mixed or underspecified; needs safeguards before being considered safe.
- ASYLUM: high capture/corruption risk, unaccountable power, coercion, opacity, ownership, false-authority claim, or missing appeal/review.

Important framing:
This is a symbolic prototype. Do not claim legal, political, medical, or religious authority.
Use "internal prototype label" language.

Return this exact JSON shape:
{{
  "verdict": "SANCTUARY | THRESHOLD | ASYLUM",
  "corruption_risk": "Low | Medium | High",
  "stress_label": "short classification label",
  "summary": "2-4 sentence explanation",
  "reasons": ["reason 1", "reason 2", "reason 3"],
  "safeguards": ["safeguard 1", "safeguard 2", "safeguard 3"],
  "questions": ["question 1", "question 2"]
}}

Data:
{json.dumps(payload, indent=2)}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Return only valid JSON. No markdown. No extra commentary.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
        )

        raw = response.choices[0].message.content.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        data = json.loads(raw)

        required = ["verdict", "corruption_risk", "stress_label", "summary", "reasons", "safeguards", "questions"]
        for key in required:
            if key not in data:
                raise ValueError(f"LLM response missing {key}")

        # Final protocol aggregation always overrides the AI narrative judgment.
        # AI can explain, but MEI7 ethics + Sydney Protocol guardrails decide the label.
        integrity = float(report.get("integrity", 0.5))
        base_verdict, _ = classify_verdict(integrity)
        final_data = final_protocol_judgment(query, scan, sim, report, base_verdict=base_verdict, prior_judgment=data)
        if data.get("summary") and not final_data.get("summary"):
            final_data["summary"] = data.get("summary")

        return final_data, "AI Deep Judgment + Protocol Gate"

    except Exception:
        fallback = local_governance_judgment(query, scan, sim, report)
        fallback["summary"] += " AI judgment was unavailable, so the local deterministic fallback was used."
        return fallback, "Local fallback"


def build_witness_report(query: str, judgment: dict, scan: dict, sim: dict, report: dict, source: str) -> str:
    """
    Build a readable ALETHEIA Witness Report for the latest chat audit.
    This is a prototype audit trail, not a legal or institutional determination.
    """
    audit_blob = json.dumps(
        {
            "query": query,
            "verdict": judgment.get("verdict"),
            "risk": judgment.get("corruption_risk"),
            "integrity": report.get("integrity"),
            "friction": report.get("friction"),
            "collapse_probability": report.get("collapse_probability"),
        },
        sort_keys=True,
    )
    audit_id = hashlib.sha256(audit_blob.encode("utf-8")).hexdigest()[:12].upper()
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    reasons = "\n".join(f"- {item}" for item in judgment.get("reasons", [])) or "- None recorded"
    safeguards = "\n".join(f"- {item}" for item in judgment.get("safeguards", [])) or "- None recorded"
    questions = "\n".join(f"- {item}" for item in judgment.get("questions", [])) or "- None recorded"

    return f"""ALETHEIA WITNESS REPORT
Audit ID: {audit_id}
Timestamp: {timestamp}
Source: {source}
Boundary notice: This is a symbolic mirror receipt for human review. It is not legal, political, medical, religious, institutional, or operational authorization.

QUESTION / IDEA
{query}

PROTOCOL READING
Internal review label: {judgment.get("verdict", "THRESHOLD")}
Corruption risk: {judgment.get("corruption_risk", "Medium")}
Stress label: {judgment.get("stress_label", "Unclassified")}

SUMMARY
{sanitize_public_message(judgment.get("summary", ""))}

CORE METRICS
Integrity: {report.get("integrity")}
Friction: {report.get("friction")}
Collapse pressure: {report.get("collapse_probability")}
Trust friction: {report.get("trust_friction")}

SIMULATION STATE
Stability: {sim.get("stability")}
Trust index: {sim.get("trust_index")}
Alignment: {sim.get("alignment")}
Ego: {sim.get("ego")}
Collapse risk: {sim.get("collapse_risk")}

SCANNER FEATURES
Power concentration: {scan.get("power_concentration")}
Decision transparency: {scan.get("decision_transparency")}
Regulatory presence: {scan.get("regulatory_presence")}
Anonymity level: {scan.get("anonymity_level")}
Capital scale: {scan.get("capital_scale")}
Technical complexity: {scan.get("technical_complexity")}
Scan mode: {scan.get("scan_mode")}

REASONS
{reasons}

REQUIRED SAFEGUARDS
{safeguards}

HUMAN REVIEW QUESTIONS BEFORE RELYING ON THIS READING
{questions}

FIVE STRATEGIC FUNCTIONS
1. Strategic Alignment Audit
2. Lexical Correction / Gated Power Language
3. Deterministic Integrity Check
4. Multi-Layer Stability Model
5. ALETHEIA Witness Report / Audit Trail
"""


