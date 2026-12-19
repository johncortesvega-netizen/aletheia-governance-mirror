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
from ui.components.app_helpers import (
    ABOUT_HEADER_IMAGE,
    MISSING_SAFEGUARD_NEEDS_REVIEW_LABEL,
    PROJECT_ROOT,
    SOURCE_CONFORMANCE_MATRIX,
    _df_active,
    _source_signal_active,
    action_chart,
    asset_image_data_uri,
    display_score_from_judgment,
    enforce_missing_safeguard_threshold_route,
    load_demo_input,
    plot_trace,
    render_shared_protocol_state_notice,
    render_sydney_protocol_self_check_gate,
    resolve_about_header_image,
    source_conformance_coverage,
    source_conformance_hits,
    update_protocol_state,
    verdict_color,
)

from ui.components.audit_witness import (
    DEMOGRAPHIC_BRACKETS,
    allocate_slots,
    build_witness_report,
    deterministic_signal_summary,
    llm_governance_judgment,
    local_governance_judgment,
    render_visual_source_card,
    run_audit,
    stress_label_for_phrase,
)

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



# World Bank population downloads include regional/income aggregates alongside
# countries.  Those rows are useful diagnostics but must not receive seats in
# the country-level 9k allocation, otherwise the denominator is inflated and
# country seats collapse into tiny values.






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


















apply_app_page_config_and_theme(st)










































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




















# ---------------------------------------------------------------------------
# Protocol Integrity Patch: central Sydney Protocol engine binding.
# The legacy local definitions above are kept for deployment compatibility,
# but every runtime call below this point uses core.protocol as the single
# source of truth for conformance, guardrails, corruption scoring, and display.
# ---------------------------------------------------------------------------
stress_contains = protocol_engine.stress_contains
source_conformance_label = protocol_engine.source_conformance_label
source_conformance_coverage = protocol_engine.source_conformance_coverage
apply_guardrail_verdict = protocol_engine.apply_guardrail_verdict
display_score_from_judgment = protocol_engine.display_score_from_judgment
protocol_corruption_score = protocol_engine.protocol_corruption_score
protocol_risk_label = protocol_engine.protocol_risk_label
protocol_reasons = protocol_engine.protocol_reasons
protocol_safeguards = protocol_engine.protocol_safeguards
ensure_asylum_repair_questions = protocol_engine.ensure_asylum_repair_questions
ensure_threshold_repair_questions = protocol_engine.ensure_threshold_repair_questions
detects_malicious_leadership = protocol_engine.detects_malicious_leadership






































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
