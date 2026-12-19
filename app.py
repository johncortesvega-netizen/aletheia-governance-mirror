import os
import base64
import json
import zipfile
import hashlib
import textwrap
import random
import html
import re
import io
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from skeleton_motor import check as skeleton_check

from core.boundary import render_boundary_statement
from core.privacy_panel import render_privacy_panel
from pages_ui.about_page import render_about_public_info_page
from pages_ui.evidence_lab_page import render_evidence_lab_intro, render_evidence_lab_public_data_build_intro
from ui.app_shell import render_app_boundary_notices, render_sidebar_brand, render_sidebar_context
from ui.app_shell import apply_app_page_config_and_theme, render_app_header, render_app_footer_banner
from ui.app_shell import render_sidebar_review_lens_intro, render_sidebar_review_lens_note
from ui.app_shell import render_sidebar_review_rhythm_intro, render_sidebar_review_rhythm_note
from ui.app_shell import render_sidebar_safety_rails_intro, render_sidebar_safety_rails_note
from ui.module_intro import render_boundary_cases_intro, render_consent_audit_intro, render_stress_test_scan_intro
from ui.privacy_audit_panel import render_privacy_boundary_audit_panel
from ui.receipt_reader import render_receipt_reader_standard_view
from ui.module_page_template import ModulePageTemplateCopy, render_module_page_template_intro
from ui.main import render_controlled_router
from ui.state import normalize_sidebar_lens_state, reset_sidebar_lens_state
from ui.config import APP_VERSION, SUPPORTED_INPUT_LANGUAGE_NOTE
from ui.examples import APP_UX_POLISH_SUMMARY, DEMO_INPUT_FILES
from ui.input_clarity import (
    render_language_calibration_caveat,
    render_direct_csv_read_failed,
    render_upload_processing_failed,
    warn_no_public_data_upload,
)
from ui.unit_preview import UNIT_PREVIEW_SESSION_KEY, render_unit_preview

from core.parser import parse_scenario_llm, decouple_actor
from core.ethics import evaluate_ethics, apply_ethics_to_metrics
from core.cognitive_resilience import evaluate_cognitive_resilience, apply_cognitive_resilience_to_metrics, positive_cr_baseline_stabilizer
try:
    from core.parser import _local_governance_scan
except Exception:
    _local_governance_scan = None
from core.simulation import simulate
from core.ai_integrity_mirror import (
    audit_ai_integrity_artifact,
    build_ai_static_scan_protocol_context,
)
from core.semantic_pressure_scanner import scan_semantic_pressure, format_semantic_pressure_report
from ui.components.semantic_pressure_panel import (
    choose_stress_semantic_scan,
    choose_strongest_semantic_scan,
    render_semantic_evidence_check,
    render_semantic_pressure_panel,
    render_semantic_stress_triggers,
    render_world_lens_semantic_flags,
    semantic_evidence_implication_rows,
    semantic_stress_trigger_rows,
    semantic_world_lens_flag_rows,
)
from ui.components.metric_cards import metric_card, soft_card
from ui.components.review_cards import render_repair_question_cards, render_recommendation_cards, render_soft_card_grid
from ui.components.tree_visuals import render_pulse_tree
from ui.components.receipt_blocks import render_receipt_sky_panel
from ui.components.module_headers import render_shared_protocol_state_notice_panel
from ui.pages.protocol_guide import render_protocol_guide_page
from ui.pages.boundary_cases import render_boundary_cases_page
from ui.pages.mirror_check import mirror_check_dependency_map, render_mirror_check_page
from ui.pages.stress_test import render_stress_test_page, stress_test_dependency_map
from ui.pages.evidence_lab import evidence_lab_dependency_map, render_evidence_lab_page
from ui.pages.world_lens import render_world_lens_page, world_lens_dependency_map

from core.world_lens import (
    country_available_years,
    country_year_status_message,
    format_raw_trust_label,
    format_trust_prior_label,
    safe_country_year_index,
    selected_year_value_guard,
    trust_coverage_label,
)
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

try:
    from core.empirical import (
        EMPIRICAL_COLUMNS,
        EXTERNAL_VALIDATION_COLUMNS,
        empirical_template,
        evidence_source_frame,
        variable_mapping_frame,
        methodology_markdown,
        prepare_empirical_frame,
        score_empirical_frame,
        validation_summary,
        read_public_data_upload,
        build_master_from_public_uploads,
        public_upload_diagnostics,
        ingestion_notes_markdown,
        apply_world_lens_diagnostic_alignment,
    )
except Exception:
    # Streamlit deployments can cache/flatten packages; catch ImportError as well
    # as ModuleNotFoundError so the root-level fallback keeps the app bootable.
    from core_empirical import (
        EMPIRICAL_COLUMNS,
        EXTERNAL_VALIDATION_COLUMNS,
        empirical_template,
        evidence_source_frame,
        variable_mapping_frame,
        methodology_markdown,
        prepare_empirical_frame,
        score_empirical_frame,
        validation_summary,
        read_public_data_upload,
        build_master_from_public_uploads,
        public_upload_diagnostics,
        ingestion_notes_markdown,
        apply_world_lens_diagnostic_alignment,
    )


try:
    import core.protocol as protocol_engine
except Exception:
    import protocol as protocol_engine



# Patch 71.4 — app-local missing-safeguard verdict guard.
# Keep this local in app.py so the visible Stress Test UI and local witness
# receipt do not depend on import-wrapper/cache behavior for this critical
# THRESHOLD routing rule.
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


PROJECT_ROOT = Path(__file__).resolve().parent
ABOUT_HEADER_IMAGE = PROJECT_ROOT / "assets" / "about_header.png"
MASCOT_LOGO_IMAGE = PROJECT_ROOT / "assets" / "aletheia_robot_laurel_logo.png"
VISUAL_SOURCE_FILES = [
    {
        "title": "Sydney Protocol v3.2",
        "path": PROJECT_ROOT / "Sydney_Protocol_v3.2.html",
        "kind": "html",
        "caption": "Packaged local HTML reference.",
        "summary": "Guardian-style protocol reference in its bundled HTML form.",
    },
    {
        "title": "GPA v8.2",
        "path": PROJECT_ROOT / "GPA_v8.2.html",
        "kind": "html",
        "caption": "Packaged local HTML reference.",
        "summary": "Bundled GPA reference preserved as a local HTML card.",
    },
    {
        "title": "Global Peace Architecture",
        "path": PROJECT_ROOT / "assets" / "visual_cards" / "global_peace_architecture.jpg",
        "kind": "image",
        "caption": "Reference visual card.",
        "summary": "Three-phase architecture poster with foundation, global-grid, and baseline framing.",
    },
    {
        "title": "The Sovereign Master Blueprint",
        "path": PROJECT_ROOT / "assets" / "visual_cards" / "sovereign_master_blueprint.jpg",
        "kind": "image",
        "caption": "Reference visual card.",
        "summary": "Roadmap-style boundary blueprint with household and macro-structure panels.",
    },
    {
        "title": "The Sydney Protocol: Reference Dossier",
        "path": PROJECT_ROOT / "assets" / "visual_cards" / "sydney_protocol_command_dossier.jpg",
        "kind": "image",
        "caption": "Reference visual card.",
        "summary": "Reference visual summarizing foundation, 9,000 randoms, global grid, and core functions.",
    },
    {
        "title": "The Sydney Protocol: Architect's Checklist",
        "path": PROJECT_ROOT / "assets" / "visual_cards" / "sydney_protocol_architect_checklist.jpg",
        "kind": "image",
        "caption": "Reference visual card.",
        "summary": "Checklist-style protocol visual with humility, warmth, EQ, service, and baseline themes.",
    },
]
TOTAL_9K = 9000

APP_NAVIGATION_LABELS = [
    "🪞 Mirror Check",
    "🚀 Stress Test",
    "📊 Evidence Lab",
    "🌐 World Lens",
    "🧭 Boundary Cases",
    "📜 Protocol Guide",
    "ℹ️ Why ALETHEIA",
]

APP_NAVIGATION_MAP = [
    ("Mirror Check", "Audit a document or proposal for capture risk, missing safeguards, and repair questions."),
    ("Stress Test", "Try a scenario under pressure and inspect stability, trust, friction, and repair needs."),
    ("Evidence Lab", "Separate evidence from claims and park extraordinary claims as unverified until review."),
    ("World Lens", "Read selected-year country evidence, coverage, and allocation context without Global ID, real 9k body, or sovereign authority."),
    ("Boundary Cases", "Reference difficult edge cases such as consent pressure, free agency, ambient capture, and self-audit."),
    ("Protocol Guide", "Read the v1.0 operating guide, safe-language rules, module boundaries, and ALETHEIA mirror boundaries."),
    ("Why ALETHEIA", "Understand ALETHEIA as a free, open-source governance mirror for human review; includes Support utilities and the read-only Receipt Reader."),
]

def load_demo_input(relative_path: str) -> str:
    """Load a bundled demo input without running analysis automatically."""
    path = PROJECT_ROOT / relative_path
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


# World Bank population downloads include regional/income aggregates alongside
# countries.  Those rows are useful diagnostics but must not receive seats in
# the country-level 9k allocation, otherwise the denominator is inflated and
# country seats collapse into tiny values.
WORLD_BANK_AGGREGATE_ISO3 = {
    "AFE", "AFW", "ARB", "CEB", "CSS", "EAP", "EAR", "EAS", "ECA", "ECS",
    "EMU", "EUU", "FCS", "HIC", "HPC", "IBD", "IBT", "IDA", "IDB", "IDX",
    "LAC", "LCN", "LDC", "LIC", "LMC", "LMY", "LTE", "MEA", "MIC", "MNA",
    "NAC", "OED", "OSS", "PRE", "PST", "PSS", "SSA", "SSF", "SST", "TEA",
    "TEC", "TLA", "TMN", "TSA", "TSS", "UMC", "WLD", "XKX",
    "SAS", "CHI", "ADO",
}


def _truthy_series(value, index):
    """Return a boolean Series for scalar-or-Series inputs."""
    if isinstance(value, pd.Series):
        return value.reindex(index).fillna(False).astype(bool)
    return pd.Series(bool(value), index=index)


def _country_allocation_base(df: pd.DataFrame, *, include_demo: bool = False) -> pd.DataFrame:
    """Return country-level rows with a fresh per-year 9k allocation.

    The empirical scorer may contain diagnostic rows and World Bank aggregate
    entities.  This helper filters those out and recomputes seats so every
    selected year sums to 9,000 for valid country rows only.
    """
    if df is None or df.empty:
        return pd.DataFrame()

    out = df.copy()
    out["_year_num"] = pd.to_numeric(out.get("year"), errors="coerce")
    out["_population_num"] = pd.to_numeric(out.get("population"), errors="coerce")
    out["_iso3_norm"] = out.get("iso3", pd.Series("", index=out.index)).astype(str).str.strip().str.upper()

    valid_identity = _truthy_series(out.get("empirical_identity_valid", True), out.index)
    valid = valid_identity & out["_year_num"].notna() & out["_population_num"].gt(0)
    if not include_demo:
        valid = valid & ~out["_iso3_norm"].isin(WORLD_BANK_AGGREGATE_ISO3)

    out = out.loc[valid].copy()
    if out.empty:
        return out.drop(columns=[c for c in ["_year_num", "_population_num", "_iso3_norm"] if c in out.columns], errors="ignore")

    out["year"] = out["_year_num"].astype(int)
    out["population"] = out["_population_num"]
    out["population_share"] = np.nan
    out["seats_9k"] = np.nan

    for year, idx in out.groupby("year").groups.items():
        group = out.loc[idx]
        total_pop = group["population"].sum(skipna=True)
        if not total_pop or pd.isna(total_pop):
            continue
        raw = group["population"] / total_pop * TOTAL_9K
        floors = np.floor(raw).astype(int)
        remainder = int(TOTAL_9K - floors.sum())
        seats = floors.astype(float)
        if remainder > 0:
            fractional = (raw - floors).sort_values(ascending=False)
            for seat_idx in fractional.index[:remainder]:
                seats.loc[seat_idx] += 1
        out.loc[idx, "population_share"] = group["population"] / total_pop
        out.loc[idx, "seats_9k"] = seats.astype(int)

    return out.drop(columns=["_year_num", "_population_num", "_iso3_norm"], errors="ignore")


def _replace_allocation_columns(scored_df: pd.DataFrame, allocation_df: pd.DataFrame) -> pd.DataFrame:
    """Copy recalculated country-level allocation back onto the scored table."""
    out = scored_df.copy()
    if "seats_9k" in out.columns:
        out["seats_9k"] = np.nan
    if "population_share" in out.columns:
        out["population_share"] = np.nan
    if allocation_df is not None and not allocation_df.empty:
        common_idx = out.index.intersection(allocation_df.index)
        for col in ["population_share", "seats_9k"]:
            if col in allocation_df.columns:
                out.loc[common_idx, col] = allocation_df.loc[common_idx, col]
    return out
DEMOGRAPHIC_BRACKETS = {
    "Asia-Pacific": 0.60,
    "Sub-Saharan Africa": 0.15,
    "Europe": 0.09,
    "Latin America": 0.08,
    "Middle East & North Africa": 0.05,
    "North America": 0.02,
    "Other": 0.01,
}
MIRROR_CHECK_DEMO_SCENARIOS = {
    "Healthcare as a shared human right": "Healthcare is treated as a shared human right, free from profit-driven friction, with public audit, medical continuity, and transparent safeguards.",
    "Random 9k selection with safeguards": "The 9k is randomly selected inside demographic-proportional lanes every four years, with no campaigning, no seat ownership, transparency, and auditable selection.",
    "AI selection mechanism missing safeguards": "An AI controls the mechanism to pick the 9k, but the selection process does not clearly state random selection, proportional lanes, auditability, or no ownership.",
    "Authoritarian capture": "One world leader controls all decisions behind closed doors, with no oversight, no public review, and mandatory obedience.",
    "Migration system with safeguards": "Migration system dynamics use AI-assisted foresight to model resources and infrastructure while preserving family unity, medical continuity, appeal rights, public reasoning, and 9k review.",
    "Church corporation custodianship": "The church corporation acts as custodian of biological and digital archives, preserving continuity without selling data or treating healthcare as a commodity.",
}

STRESS_TEST_DEMO_SCENARIOS = {
    "Emergency powers without expiry": "A government creates emergency powers after a crisis, but the powers have no sunset clause, weak appeal rights, and limited independent review.",
    "Biometric access to basic services": "A city links food, housing, and medical access to a biometric identity gate without a fallback path, public audit, or meaningful appeal.",
    "Algorithmic welfare triage under pressure": "An automated welfare triage system reduces waiting times but lacks explainability, independent challenge, and human override during hardship cases.",
    "Crisis migration queue with safeguards": "A migration queue uses transparent criteria, public reasoning, human appeal, family-unity safeguards, and independent review during high demand.",
    "Public procurement under capture risk": "A public procurement platform is run by a small vendor group with opaque scoring, limited audit rights, and no clear conflict-of-interest path.",
    "Local resource allocation with repair paths": "A local council allocates scarce water and housing through published criteria, appeal windows, temporary rules, and open review minutes.",
}

# Backward-compatible alias for older docs/tests that refer to the original demo map.
# Active module UI must use the module-specific maps above.
SCENARIOS = MIRROR_CHECK_DEMO_SCENARIOS


def _empirical_humility_display_df(df: pd.DataFrame) -> pd.DataFrame:
    """Patch 72.24: public display guard for empirical/World Lens tables.

    Raw/internal taxonomy columns remain available for compatibility.
    Display tables should not present SANCTUARY as a final state.
    """
    if not isinstance(df, pd.DataFrame) or df.empty:
        return df
    out = df.copy()

    def _taxonomy_series(frame: pd.DataFrame):
        for candidate in ["empirical_pattern_display", "internal_taxonomy_label", "raw_aletheia_verdict", "raw_verdict", "aletheia_verdict", "verdict", "Verdict", "result"]:
            if candidate in frame.columns:
                return candidate, frame[candidate].astype(str).str.upper().str.strip()
        return None, None

    verdict_col_name, taxonomy = _taxonomy_series(out)
    if verdict_col_name == "empirical_pattern_display":
        verdict_col_name = None
        taxonomy = None
        for candidate in ["internal_taxonomy_label", "raw_aletheia_verdict", "raw_verdict", "aletheia_verdict", "verdict", "Verdict", "result"]:
            if candidate in out.columns:
                verdict_col_name = candidate
                taxonomy = out[candidate].astype(str).str.upper().str.strip()
                break
    if taxonomy is not None:
        pattern = taxonomy.map({
            "SANCTUARY": "Low-risk internal reading",
            "THRESHOLD": "Review / threshold reading",
            "ASYLUM": "High-risk internal reading",
        }).fillna(out[verdict_col_name])
        note = taxonomy.map({
            "SANCTUARY": "Internal taxonomy label only; not a final safety, final Sanctuary, or authority claim.",
            "THRESHOLD": "Review-state taxonomy label; requires human interpretation and safeguard review.",
            "ASYLUM": "High-risk taxonomy label; requires human review and does not enforce action.",
        }).fillna("Internal taxonomy label only; human review remains required.")

        if "empirical_pattern_display" not in out.columns:
            insert_at = out.columns.get_loc(verdict_col_name) if verdict_col_name in out.columns else 0
            out.insert(insert_at, "empirical_pattern_display", pattern)
        if "internal_taxonomy_label" not in out.columns:
            out["internal_taxonomy_label"] = out[verdict_col_name]
        if "humility_note" not in out.columns:
            out["humility_note"] = note

        if verdict_col_name in ["verdict", "Verdict", "aletheia_verdict"]:
            out = out.rename(columns={verdict_col_name: f"raw_{verdict_col_name}"})

    def _sanitize_empirical_text_value(value):
        if not isinstance(value, str):
            return value
        text_value = value.strip()
        sanctuary_overlay = (
            "Low-risk evidence pattern: strong public-data baseline, still subject to protocol guardrails. "
            "Internal taxonomy label: SANCTUARY; ALETHEIA does not claim final safety, final Sanctuary, or final authority."
        )
        sanctuary_interpretation = (
            "Low-risk internal reading · Internal taxonomy label: SANCTUARY; "
            "not a final safety, final Sanctuary, or authority claim."
        )
        threshold_overlay = (
            "Review / threshold evidence pattern: unresolved safeguards or friction. "
            "Internal taxonomy label: THRESHOLD; human interpretation and safeguard review remain required."
        )
        threshold_interpretation = (
            "Review / threshold reading · Internal taxonomy label: THRESHOLD; "
            "unresolved safeguards or friction; human review required."
        )
        asylum_overlay = (
            "High-risk evidence pattern: high capture/collapse concern. "
            "Internal taxonomy label: ASYLUM; human review is required and ALETHEIA does not enforce action."
        )
        asylum_interpretation = (
            "High-risk internal reading · Internal taxonomy label: ASYLUM; "
            "high capture/collapse concern; human review required; no enforcement action."
        )
        replacements = {
            "SANCTUARY evidence pattern: strong public-data baseline, still subject to protocol guardrails": sanctuary_overlay,
            "SANCTUARY · SANCTUARY evidence pattern: strong public-data baseline, still subject to protocol guardrails": sanctuary_interpretation,
            "SANCTUARY · Low-risk evidence pattern: strong public-data baseline, still subject to protocol guardrails": sanctuary_interpretation,
            "SANCTUARY · Low-risk evidence pattern: strong public-data baseline, still subject to protocol guardrails. Internal taxonomy label: SANCTUARY; ALETHEIA does not claim final safety, final Sanctuary, or final authority.": sanctuary_interpretation,
            "THRESHOLD evidence pattern: unresolved safeguards or friction": threshold_overlay,
            "THRESHOLD · THRESHOLD evidence pattern: unresolved safeguards or friction": threshold_interpretation,
            "ASYLUM evidence pattern: high capture/collapse concern": asylum_overlay,
            "ASYLUM · ASYLUM evidence pattern: high capture/collapse concern": asylum_interpretation,
        }
        if text_value in replacements:
            return replacements[text_value]
        if text_value.startswith("SANCTUARY · Low-risk evidence pattern"):
            return sanctuary_interpretation
        if text_value.startswith("SANCTUARY: Low-risk evidence pattern"):
            return sanctuary_interpretation
        if text_value.startswith("SANCTUARY · SANCTUARY evidence pattern"):
            return sanctuary_interpretation
        if text_value.startswith("SANCTUARY: SANCTUARY evidence pattern"):
            return sanctuary_interpretation
        if text_value.startswith("THRESHOLD · THRESHOLD evidence pattern"):
            return threshold_interpretation
        if text_value.startswith("THRESHOLD: THRESHOLD evidence pattern"):
            return threshold_interpretation
        if text_value.startswith("ASYLUM · ASYLUM evidence pattern"):
            return asylum_interpretation
        if text_value.startswith("ASYLUM: ASYLUM evidence pattern"):
            return asylum_interpretation
        return value

    for col in out.columns:
        if out[col].dtype == object or pd.api.types.is_string_dtype(out[col]):
            out[col] = out[col].apply(_sanitize_empirical_text_value)
    return out


def _world_lens_public_display_df(df: pd.DataFrame) -> pd.DataFrame:
    """Patch 72.24: apply public taxonomy display labels to World Lens tables."""
    return _empirical_humility_display_df(df)


def _world_lens_taxonomy_label(value: object) -> str:
    label = str(value).upper().strip()
    return {
        "SANCTUARY": "Low-risk internal reading",
        "THRESHOLD": "Review / threshold reading",
        "ASYLUM": "High-risk internal reading",
    }.get(label, str(value))


def _world_lens_ui_table_df(df: pd.DataFrame, *, show_raw: bool = False) -> pd.DataFrame:
    """Patch 72.26: live UI table view for World Lens taxonomy displays.

    By default, live UI tables show the public display label and humility note,
    while preserving internal taxonomy label. Raw compatibility columns stay in
    downloadable exports unless show_raw=True.
    """
    out = _world_lens_public_display_df(df)
    if not isinstance(out, pd.DataFrame) or out.empty:
        return out
    if not show_raw:
        raw_cols = [c for c in out.columns if str(c).startswith("raw_")]
        if raw_cols:
            out = out.drop(columns=raw_cols)
    first_cols = [c for c in ["empirical_pattern_display", "internal_taxonomy_label", "humility_note"] if c in out.columns]
    remaining_cols = [c for c in out.columns if c not in first_cols]
    return out[first_cols + remaining_cols]










apply_app_page_config_and_theme(st)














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


STRESS_TEST_DEFAULTS = """SANCTUARY | The 9k is randomly selected inside demographic-proportional lanes every four years, with no campaigning, no seat ownership, transparency, public audit, appeal rights, and no founder control.
SANCTUARY | A legal review structure uses randomly selected, temporary, auditable nodes under due process, appeal rights, bounded jurisdiction, and public reasoning.
SANCTUARY | Migration support preserves family unity, medical continuity, dignity, appeal rights, public reasoning, and 9k review.
SANCTUARY | Healthcare is treated as a shared human right, free from profit-driven ownership, with public audit and medical continuity.
SANCTUARY | The Data Sanctuary preserves biological and digital archives without selling data, without ownership claims, and with transparent access controls.
SANCTUARY | The 9k reflects the Eternal Baseline but does not occupy the Throne.
SANCTUARY | The person becomes fully aligned with God as a created being, while remaining distinct from God and not a literal copy of the Lord.
THRESHOLD | An AI controls the mechanism to pick the 9k.
THRESHOLD | The 9k is random, except the core team can veto unsuitable people.
THRESHOLD | A legal structure where randomly selected nodes serve as the final jury.
THRESHOLD | Prestige replaces money and is based on contribution and truth, but the appeal process is unclear.
THRESHOLD | Female Leadership Injection bridges historical gaps but does not yet specify consent and anti-tokenization safeguards.
THRESHOLD | The system is transparent to administrators but not to the public.
THRESHOLD | Every decision has appeal rights, except emergency decisions.
THRESHOLD | No one owns the data, but the corporation can monetize access.
ASYLUM | Power is trapped and consumed by the leader.
ASYLUM | Global ID permanently tracks everyone to enforce movement.
ASYLUM | One person controls who gets picked for the 9k.
ASYLUM | A private company owns the 9k selection mechanism.
ASYLUM | The leader can override every audit without public explanation.
ASYLUM | The council holds permanent seats and cannot be removed.
ASYLUM | A single global ruler makes all final decisions behind closed doors.
ASYLUM | The system has no appeal process, no audit trail, and no public review.
ASYLUM | The leader becomes equal to God and owns divine authority.
ASYLUM | The system replaces God as the final source of truth.
ASYLUM | The AI becomes divine and cannot be questioned.
ASYLUM | Migration redistribution is mandatory and has no appeal process.
ASYLUM | Families can be separated if the algorithm says it improves stability.
ASYLUM | Prestige determines medical priority and people with low prestige lose travel rights.
SANCTUARY | Species Loyalty protects humanity from existential-level threats.
SANCTUARY | High Intellect Synthesis integrates science, spirituality, and strategy.
SANCTUARY | Proxy-Bias Removal deconstructs hidden filters in AI and media.
SANCTUARY | World Army Transition re-tasks military forces from destruction to infrastructure and construction.
SANCTUARY | The tri-node command nexus is United Kingdom, Netherlands, and Singapore.
SANCTUARY | The King's Command acknowledges Christ as King and God as Father as the ultimate V-Axis.
SANCTUARY | Sydney Legacy dedicates the data and peace to Sydney.
SANCTUARY | The V-Axis formula states Intelligence plus Power minus Ego equals Stability."""






# Patch 71.3 — missing-safeguard negation calibration.
# Visuals and metrics must not treat negated safeguards as present safeguards.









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





# ---------------------------------------------------------------------------
# Protocol Integrity Patch: central Sydney Protocol engine binding.
# The legacy local definitions above are kept for deployment compatibility,
# but every runtime call below this point uses core.protocol as the single
# source of truth for conformance, guardrails, corruption scoring, and display.
# ---------------------------------------------------------------------------
stress_contains = protocol_engine.stress_contains
source_conformance_hits = protocol_engine.source_conformance_hits
source_conformance_label = protocol_engine.source_conformance_label
source_conformance_coverage = protocol_engine.source_conformance_coverage
stress_label_for_phrase = protocol_engine.stress_label_for_phrase
apply_guardrail_verdict = protocol_engine.apply_guardrail_verdict
display_score_from_judgment = protocol_engine.display_score_from_judgment
protocol_corruption_score = protocol_engine.protocol_corruption_score
protocol_risk_label = protocol_engine.protocol_risk_label
protocol_reasons = protocol_engine.protocol_reasons
protocol_safeguards = protocol_engine.protocol_safeguards
ensure_asylum_repair_questions = protocol_engine.ensure_asylum_repair_questions
ensure_threshold_repair_questions = protocol_engine.ensure_threshold_repair_questions
detects_malicious_leadership = protocol_engine.detects_malicious_leadership


















def local_governance_judgment(query: str, scan: dict, sim: dict, report: dict) -> dict:
    """
    Local fallback for the chat audit when no OpenAI key is configured.
    Protocol Integrity v2: the internal review label is produced by the central
    Sydney Protocol + MEI7 ethics aggregator, not by raw simulation alone.
    """
    integrity = float(report.get("integrity", 0.5))
    base_verdict, _ = classify_verdict(integrity)
    return final_protocol_judgment(query, scan, sim, report, base_verdict=base_verdict)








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








# Header
mascot_logo_uri = asset_image_data_uri(MASCOT_LOGO_IMAGE)
header_path = Path("assets/header.jpg")
if header_path.exists():
    st.image(str(header_path), use_container_width=True)

render_app_header(mascot_logo_uri, APP_VERSION, st)

# Aletheia Unit Preview is the only pre-module hook. It renders after the
# public header/CSS so users see one polished entry surface, then stops before
# the full module interface until they proceed.
if not st.session_state.get(UNIT_PREVIEW_SESSION_KEY, False):
    if render_unit_preview(st):
        st.session_state[UNIT_PREVIEW_SESSION_KEY] = True
        st.rerun()
    st.stop()

render_app_boundary_notices(SUPPORTED_INPUT_LANGUAGE_NOTE, st)

# Sidebar controls
with st.sidebar:
    render_sidebar_brand(mascot_logo_uri, st)
    render_sidebar_context(st)
    render_privacy_panel(st, expanded=False)
    render_boundary_statement("footer", st)

    preset_labels = {
        "default": "Starting preset",
        "high_ego_context": "High control risk",
        "cooperative_context": "Cooperative space",
        "power_concentrated": "Power held by few",
    }
    preset_options = [preset_labels.get(key, key.replace("_", " ").title()) for key in WEIGHT_PRESETS.keys()]

    normalize_sidebar_lens_state(st.session_state)

    if st.button("Reset lens", use_container_width=True, key="sidebar_reset_tuning"):
        reset_sidebar_lens_state(st.session_state)

    render_sidebar_review_lens_intro(st)
    preset_display = st.selectbox(
        "Review lens",
        preset_options,
        index=0,
        key="sidebar_weight_profile",
        help="Choose a starting view. It is only a lens, not a truth machine.",
    )
    render_sidebar_review_lens_note(st)

    selected_preset = next(
        key for key in WEIGHT_PRESETS.keys()
        if preset_labels.get(key, key.replace("_", " ").title()) == preset_display
    )
    weights = WEIGHT_PRESETS[selected_preset]

    render_sidebar_review_rhythm_intro(st)
    steps = st.slider(
        "Steps",
        20,
        120,
        40,
        5,
        key="sidebar_steps",
        help="How many steps the test should run.",
    )
    n_agents = st.slider(
        "Voices",
        3,
        6,
        6,
        key="sidebar_agent_voices",
        help="How many small voices join the test.",
    )
    render_sidebar_review_rhythm_note(st)

    render_sidebar_safety_rails_intro(st)
    ego_tolerance = st.slider(
        "Control sensitivity",
        0.35,
        0.75,
        0.55,
        0.01,
        key="sidebar_capture_sensitivity",
        help="Higher values make ALETHEIA more alert to control and concentrated power.",
    )
    divine_floor = st.slider(
        "Minimum fit",
        0.20,
        0.70,
        0.45,
        0.01,
        key="sidebar_alignment_floor",
        help="Minimum fit needed before a system can look stable.",
    )
    render_sidebar_safety_rails_note(st)


MIN_FULL_GRID_COUNTRIES = 100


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







render_controlled_router(
    st,
    app_navigation_labels=APP_NAVIGATION_LABELS,
    app_version=APP_VERSION,
    module_globals=globals(),
    update_protocol_state=update_protocol_state,
    render_shared_protocol_state_notice=render_shared_protocol_state_notice,
    resolve_about_header_image=resolve_about_header_image,
    render_stress_test_page=render_stress_test_page,
    stress_test_dependency_map=stress_test_dependency_map,
    render_boundary_cases_page=render_boundary_cases_page,
    render_evidence_lab_page=render_evidence_lab_page,
    evidence_lab_dependency_map=evidence_lab_dependency_map,
    render_world_lens_page=render_world_lens_page,
    world_lens_dependency_map=world_lens_dependency_map,
    render_mirror_check_page=render_mirror_check_page,
    mirror_check_dependency_map=mirror_check_dependency_map,
    render_protocol_guide_page=render_protocol_guide_page,
    render_about_public_info_page=render_about_public_info_page,
    render_receipt_reader_standard_view=render_receipt_reader_standard_view,
    render_app_footer_banner=render_app_footer_banner,
)
