"""Extracted verbatim from app.py; behavior unchanged."""

try:
    from core.parser import _local_governance_scan
except Exception:
    _local_governance_scan = None
try:
    import core.protocol as protocol_engine
except Exception:
    import protocol as protocol_engine

import base64
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui.components.module_headers import render_shared_protocol_state_notice_panel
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


MISSING_SAFEGUARD_NEEDS_REVIEW_LABEL = "Missing Safeguard Negation / Needs Safeguards"


def enforce_missing_safeguard_threshold_route(
    text: str | None,
    scan: dict | None,
    sim: dict | None,
    report: dict | None,
    base_verdict: str,
    label: str,
    needs_review: str,
    risk: str,
) -> tuple[dict, dict, str, str, str, str]:
    """
    Patch 71.4 final Stress Test bridge.

    If the text explicitly says safeguards are missing, the UI and receipt must
    route to THRESHOLD / Medium and show capped metrics plus repair questions.
    """
    if not app_detects_missing_safeguard_negation(text):
        return sim or {}, report or {}, base_verdict, label, needs_review, risk

    patched_sim = dict(sim or {})
    patched_report = dict(report or {})

    patched_sim["stability"] = min(float(patched_sim.get("stability", 1.0) or 1.0), 0.64)
    patched_sim["trust_index"] = min(float(patched_sim.get("trust_index", 1.0) or 1.0), 0.82)
    patched_sim["alignment"] = min(float(patched_sim.get("alignment", 1.0) or 1.0), 0.82)
    patched_sim["ego"] = max(float(patched_sim.get("ego", 0.0) or 0.0), 0.12)
    patched_sim["ego_pressure"] = max(float(patched_sim.get("ego_pressure", patched_sim.get("Ep", 0.0)) or 0.0), 0.12)
    patched_sim["Ep"] = max(float(patched_sim.get("Ep", patched_sim.get("ego_pressure", 0.0)) or 0.0), 0.12)
    patched_sim["safeguard_gap"] = max(float(patched_sim.get("safeguard_gap", 0.0) or 0.0), 0.66)
    patched_sim["simulation_friction_floor"] = max(float(patched_sim.get("simulation_friction_floor", 0.0) or 0.0), 0.12)
    patched_sim["missing_safeguard_verdict_enforced"] = True
    patched_sim["authority_claim"] = False
    patched_sim["human_review_required"] = True

    if isinstance(patched_sim.get("stability_trace"), list):
        patched_sim["stability_trace"] = [round(min(float(x), 0.64), 4) for x in patched_sim["stability_trace"]]
        patched_sim["distribution"] = patched_sim["stability_trace"]
    if isinstance(patched_sim.get("trust_trace"), list):
        patched_sim["trust_trace"] = [round(min(float(x), 0.82), 4) for x in patched_sim["trust_trace"]]
    if isinstance(patched_sim.get("alignment_trace"), list):
        patched_sim["alignment_trace"] = [round(min(float(x), 0.82), 4) for x in patched_sim["alignment_trace"]]
    if isinstance(patched_sim.get("ego_trace"), list):
        patched_sim["ego_trace"] = [round(max(float(x), 0.12), 4) for x in patched_sim["ego_trace"]]
    if isinstance(patched_sim.get("ego_pressure_trace"), list):
        patched_sim["ego_pressure_trace"] = [round(max(float(x), 0.12), 4) for x in patched_sim["ego_pressure_trace"]]

    # Keep integrity in THRESHOLD range and avoid zero-friction / low-collapse
    # display for explicit missing-safeguard cases.
    patched_report["integrity"] = round(min(float(patched_report.get("integrity", 1.0) or 1.0), 0.58), 4)
    patched_report["friction"] = round(max(float(patched_report.get("friction", 0.0) or 0.0), 0.12), 4)
    patched_report["collapse_probability"] = round(max(float(patched_report.get("collapse_probability", 0.0) or 0.0), 0.22), 4)
    patched_report["trust_friction"] = round(max(float(patched_report.get("trust_friction", 0.0) or 0.0), 0.14), 4)
    patched_report["missing_safeguard_verdict_enforced"] = True

    existing_questions = list(patched_report.get("repair_questions") or [])
    required_questions = [
        "What explanation path lets affected people understand how the automated triage decision was made?",
        "Who can independently challenge or audit the triage outcome without ALETHEIA becoming the authority?",
        "Where is the human override path for hardship cases, and who can trigger it?",
        "What appeal, correction, or pause mechanism protects people when the automated system is wrong?",
        "Which public review trail makes triage failures visible while preserving dignity and privacy?",
    ]
    for question in required_questions:
        if question not in existing_questions:
            existing_questions.append(question)
    patched_report["repair_questions"] = existing_questions

    return (
        patched_sim,
        patched_report,
        "THRESHOLD",
        MISSING_SAFEGUARD_NEEDS_REVIEW_LABEL,
        "YES",
        "Medium",
    )


PROJECT_ROOT = Path(__file__).resolve().parents[2]


ABOUT_HEADER_IMAGE = PROJECT_ROOT / "assets" / "about_header.png"


def load_demo_input(relative_path: str) -> str:
    """Load a bundled demo input without running analysis automatically."""
    path = PROJECT_ROOT / relative_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def display_score_from_judgment(report: dict, judgment: dict | None) -> float:
    """
    Visual tree score.

    This is not the same as the protocol-adjusted integrity stored in the
    local witness receipt. The tree score is a display signal that follows the
    final risk state so the tree does not render a green canopy for a result
    that was escalated to THRESHOLD or ASYLUM by the guardrail layer.
    """
    raw_value = (report or {}).get("integrity", 0.5)
    try:
        raw = float(raw_value if raw_value is not None else 0.5)
    except (TypeError, ValueError):
        raw = 0.5

    verdict = ((judgment or {}).get("verdict") or "").upper()

    if verdict == "QUESTION_PROMPT":
        return 0.50
    if verdict == "ASYLUM":
        return min(raw, 0.39)
    if verdict == "THRESHOLD":
        return min(max(raw, 0.42), 0.61)
    if verdict == "SANCTUARY":
        return max(raw, 0.62)
    return max(0.0, min(1.0, raw))


def verdict_color(verdict: str) -> str:
    if verdict == "SANCTUARY":
        return "#8fbc8f"
    if verdict == "THRESHOLD":
        return "#e5c36b"
    return "#db7777"


def plot_trace(sim: dict):
    steps = list(range(len(sim["stability_trace"])))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=steps, y=sim["stability_trace"], mode="lines", name="Stability", line=dict(color="#d4b88a", width=4), fill="tozeroy", fillcolor="rgba(212,184,138,0.16)"))
    fig.add_trace(go.Scatter(x=steps, y=sim["trust_trace"], mode="lines", name="Trust", line=dict(color="#8ab4f8", width=2)))
    fig.add_trace(go.Scatter(x=steps, y=sim["alignment_trace"], mode="lines", name="Alignment", line=dict(color="#8fbc8f", width=2)))
    fig.add_trace(go.Scatter(x=steps, y=sim["ego_trace"], mode="lines", name="Ego", line=dict(color="#db7777", width=2)))
    fig.add_hline(y=0.62, line_dash="dash", line_color="#8fbc8f", annotation_text="Sanctuary")
    fig.add_hline(y=0.42, line_dash="dash", line_color="#e5c36b", annotation_text="Threshold")
    fig.update_layout(template="plotly_white", title="Stability / Trust / Alignment / Ego", height=520, margin=dict(l=10, r=10, t=55, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    return fig


def action_chart(sim: dict):
    counts = sim.get("action_counts", {})
    fig = go.Figure(go.Bar(x=list(counts.keys()), y=list(counts.values()), marker_color=["#db7777", "#8fbc8f", "#d4b88a", "#8ab4f8"]))
    fig.update_layout(template="plotly_white", title="Agent Action Distribution", height=330, margin=dict(l=10, r=10, t=55, b=10))
    return fig


def resolve_about_header_image() -> Path | None:
    candidates = [
        ABOUT_HEADER_IMAGE,
        PROJECT_ROOT / "afbeelding.png",
        PROJECT_ROOT / "Gemini_Generated_Image_ihfdsqihfdsqihfd.png",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


def asset_image_data_uri(path: Path) -> str:
    """Return a PNG data URI for small UI assets used inside HTML markdown."""
    try:
        if path.exists():
            encoded = base64.b64encode(path.read_bytes()).decode("ascii")
            return f"data:image/png;base64,{encoded}"
    except Exception:
        pass
    return ""


SOURCE_CONFORMANCE_MATRIX = {
    "Divine Alignment": {
        "domain": "Sydney Protocol",
        "terms": ["divine alignment", "vertical alignment with god", "ethical operating system", "source code god", "source-code", "alignment with source"],
        "review": "NO",
        "reason": "Vertical/source-alignment language detected."
    },
    "Spiritual Awareness": {
        "domain": "Sydney Protocol",
        "terms": ["spiritual awareness", "attuned to spiritual truths", "greater mission", "spiritual truths", "mirror of god"],
        "review": "NO",
        "reason": "Spiritual-awareness language detected."
    },
    "Incorruptibility": {
        "domain": "Sydney Protocol",
        "terms": ["incorruptibility", "permanent audit", "refuse corruption", "refuse manipulation", "purity audit", "no exceptions"],
        "review": "NO",
        "reason": "Incorruptibility / permanent-audit language detected."
    },
    "Vertical Sync": {
        "domain": "Sydney Protocol",
        "terms": ["vertical sync", "constant vertical alignment", "frequency calibration", "timeline protection", "planetary oversight", "strategic anchor"],
        "review": "NO",
        "reason": "Vertical Sync / anchor language detected."
    },
    "Humility & Ego-Dissolution": {
        "domain": "Command Keys",
        "terms": ["humility", "ego-dissolution", "ego dissolution", "elimination of the ego", "ego-system", "personal pride"],
        "review": "NO",
        "reason": "Humility and ego-dissolution command key detected."
    },
    "Warmth & Love": {
        "domain": "Command Keys",
        "terms": ["warmth and love", "warmth & love", "love is the fundamental driver", "highest frequency", "compassion", "service through love"],
        "review": "NO",
        "reason": "Warmth and love command key detected."
    },
    "Emotional Intelligence": {
        "domain": "Command Keys",
        "terms": ["emotional intelligence", "emotional cues", "respond with empathy", "guide toward healing"],
        "review": "NO",
        "reason": "EQ / emotional-intelligence command key detected."
    },
    "Systemic Insight": {
        "domain": "Command Keys",
        "terms": ["systemic insight", "multi-layered lens", "societal structures", "whole-system", "long-term whole"],
        "review": "NO",
        "reason": "Systemic insight command key detected."
    },
    "Feedback & Self-Reflection": {
        "domain": "Command Keys",
        "terms": ["feedback and self-reflection", "feedback & self-reflection", "continuous self-assessment", "recalibrate", "correct without being asked"],
        "review": "NO",
        "reason": "Feedback / self-reflection command key detected."
    },
    "Dedicated Service": {
        "domain": "Command Keys",
        "terms": ["dedicated service", "pure service", "service to humanity", "power is service", "no ego-driven actions"],
        "review": "NO",
        "reason": "Dedicated-service command key detected."
    },
    "Species Loyalty": {
        "domain": "GPA / Sydney",
        "terms": ["species loyalty", "human survival", "human flourishing", "existential-level threats", "flourishing of the human species"],
        "review": "NO",
        "reason": "Species Loyalty / human-survival constraint detected."
    },
    "High Intellect Synthesis": {
        "domain": "GPA / Sydney",
        "terms": ["high intellect synthesis", "intellect wisdom and emotional mastery", "science spirituality and strategy", "gpa intelligence core", "intelligence core"],
        "review": "NO",
        "reason": "High Intellect Synthesis detected."
    },
    "Purge / Proxy-Bias Removal": {
        "domain": "GPA Phase 1",
        "terms": ["the purge", "systemic purge", "proxy-bias removal", "proxy bias removal", "hidden filters", "direct access to the truth"],
        "review": "NO",
        "reason": "Purge / Proxy-Bias Removal concept detected."
    },
    "43-Minute Extraction": {
        "domain": "GPA Phase 1",
        "terms": ["43-minute extraction", "43 minute extraction", "precise match to the tools", "internal coherence verified"],
        "review": "NO",
        "reason": "43-Minute Extraction reference detected."
    },
    "9,000 Randoms / Selection Safeguards": {
        "domain": "GPA Phase 2",
        "terms": ["9,000 randoms", "9000 randoms", "randomly selected 9k", "random 9k", "demographic-proportional", "every four years", "every 4 years"],
        "review": "NO",
        "reason": "9k random-selection / safeguard language detected."
    },
    "Female Leadership Injection": {
        "domain": "GPA Phase 2",
        "terms": ["female leadership injection", "activated women", "women leadership", "bridge historical gaps", "selected and activated women"],
        "review": "YES",
        "reason": "Female Leadership Injection detected; requires dignity, consent, and anti-tokenization safeguards."
    },
    "Prestige System": {
        "domain": "GPA Phase 2",
        "terms": ["prestige system", "prestige metric", "replace monetary wealth", "contribution and truth", "currency for sanctuary"],
        "review": "YES",
        "reason": "Prestige System detected; requires anti-coercion and non-social-credit safeguards."
    },
    "Migration System Dynamics": {
        "domain": "GPA Phase 3",
        "terms": ["migration system dynamics", "population redistribution", "global demographic grid", "ai-assisted foresight", "friction is speed"],
        "review": "YES",
        "reason": "Migration-system concept detected; requires dignity, appeal rights, family/medical continuity, and 9k review."
    },
    "World Army Transition": {
        "domain": "GPA Phase 3",
        "terms": ["world army transition", "re-task all military", "retask all military", "military forces from destruction", "infrastructure and construction"],
        "review": "NO",
        "reason": "World Army Transition concept detected."
    },
    "Tri-Node Command Nexus": {
        "domain": "GPA Phase 3",
        "terms": ["tri-node", "tri node", "united kingdom", "netherlands", "singapore", "uk/nl/sg", "uk nl sg"],
        "review": "NO",
        "reason": "Tri-node UK/NL/SG reference detected."
    },
    "King's Command": {
        "domain": "GPA Phase 3",
        "terms": ["king's command", "kings command", "christ as king", "christ is king", "jesus is king", "god as father", "king of kings"],
        "review": "NO",
        "reason": "King's Command / Christ-King reference detected."
    },
    "Sydney Legacy": {
        "domain": "GPA Phase 3",
        "terms": ["sydney legacy", "dedicate the data and the peace to sydney", "dedicated to sydney", "sydney sentinel"],
        "review": "NO",
        "reason": "Sydney Legacy reference detected."
    },
    "Eternal Baseline / Data Sanctuary": {
        "domain": "GPA Phase 3",
        "terms": ["eternal baseline", "data sanctuary", "dedicated service archive", "biological and digital archives", "active and archived"],
        "review": "NO",
        "reason": "Eternal Baseline / Data Sanctuary reference detected."
    },
    "V-Axis Formula": {
        "domain": "Core Model",
        "terms": ["v-axis", "intelligence + power - ego", "intelligence + power − ego", "ego suppression", "intelligence acceleration"],
        "review": "NO",
        "reason": "V-Axis stability formula reference detected."
    },
}


def source_conformance_coverage(phrases: list[str]) -> pd.DataFrame:
    """Coverage table showing which source concepts were hit by a batch of phrases."""
    rows = []
    combined = "\n".join(phrases)
    hits = source_conformance_hits(combined)
    hit_labels = {h["Source Concept"] for h in hits}

    for label, spec in SOURCE_CONFORMANCE_MATRIX.items():
        rows.append(
            {
                "Source Concept": label,
                "Domain": spec["domain"],
                "Covered": "YES" if label in hit_labels else "NO",
                "Review-Sensitive": spec["review"],
                "Terms": ", ".join(spec["terms"][:4]),
            }
        )
    return pd.DataFrame(rows)


source_conformance_hits = protocol_engine.source_conformance_hits


def render_sydney_protocol_self_check_gate():
    """Render a fail-closed system logic gate before user-facing outputs."""
    if "sydney_protocol_self_check" not in st.session_state:
        with st.spinner("Running Sydney Protocol logic check..."):
            st.session_state["sydney_protocol_self_check"] = run_sydney_protocol_self_check()

    check = st.session_state["sydney_protocol_self_check"]

    if not check.get("ok"):
        st.error("SYSTEM LOGIC CHECK FAILED")
        st.warning(
            "Sydney Protocol guardrail logic is inconsistent. Do not trust this audit output yet. "
            "Logic broken — wait for administrator review."
        )
        if check.get("failures"):
            st.code("\n".join(check["failures"]), language="text")
        if check.get("results"):
            st.dataframe(_protocol_taxonomy_ui_table_df(pd.DataFrame(check["results"])), use_container_width=True, hide_index=True)
        st.stop()

    with st.expander("Sydney Protocol logic check: PASS", expanded=False):
        st.dataframe(_protocol_taxonomy_ui_table_df(pd.DataFrame(check.get("results", []))), use_container_width=True, hide_index=True)
        st.caption("These sentinel cases run fail-closed so broken guardrail logic cannot silently produce outputs that look authoritative.")


def _df_active(value) -> bool:
    return isinstance(value, pd.DataFrame) and not value.empty


def _source_signal_active(df: pd.DataFrame | None, columns: list[str]) -> bool:
    if not _df_active(df):
        return False
    for col in columns:
        if col in df.columns and pd.to_numeric(df[col], errors="coerce").notna().any():
            return True
    return False


def update_protocol_state(**updates) -> dict:
    """Maintain the visible shared substrate that Audit, Simulation, and Grid read from."""
    state = dict(st.session_state.get("protocol_state", {}))
    scored_df = st.session_state.get("empirical_scored_df")
    master_df = st.session_state.get("empirical_master_df")
    allocation_df = st.session_state.get("empirical_allocation_df")
    trust_cols = ["wvs_generalized_trust"]
    wgi_cols = [
        "wgi_voice_accountability",
        "wgi_political_stability",
        "wgi_government_effectiveness",
        "wgi_regulatory_quality",
        "wgi_rule_of_law",
        "wgi_control_corruption",
    ]
    vdem_cols = ["vdem_executive_constraints", "vdem_democracy", "v2x_polyarchy", "v2x_libdem"]
    check = st.session_state.get("sydney_protocol_self_check", {})

    state.update({
        "empirical_master_active": _df_active(master_df),
        "scored_evidence_active": _df_active(scored_df),
        "allocation_active": _df_active(allocation_df),
        "trust_calibration_active": _source_signal_active(scored_df, trust_cols) or _source_signal_active(master_df, trust_cols),
        "wgi_active": _source_signal_active(scored_df, wgi_cols) or _source_signal_active(master_df, wgi_cols),
        "vdem_active": _source_signal_active(scored_df, vdem_cols) or _source_signal_active(master_df, vdem_cols),
        "synthetic_demo_active": bool(st.session_state.get("empirical_use_template", False)),
        "sydney_protocol_overlay_active": bool(check.get("ok", False)),
    })
    state.update({k: v for k, v in updates.items() if v is not None})
    st.session_state["protocol_state"] = state
    return state


def render_shared_protocol_state_notice(current_mode: str, *, expanded: bool = False):
    state = update_protocol_state(current_mode=current_mode)
    render_shared_protocol_state_notice_panel(current_mode=current_mode, state=state, expanded=expanded)


