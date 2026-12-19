"""Central Sydney Protocol integrity engine for ALETHEIA.

This module is the single source of truth for source-conformance terms,
red-team guardrails, protocol verdict precedence, corruption-risk scoring,
and Pulse Tree display adjustment. UI pages should import from here instead
of maintaining separate protocol logic.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from core.protocol_scanner import (
    ADVANCED_ENGLISH_STRESS_TEST_RISK_SENSITIVITY_RULES,
    DUTCH_STRESS_TEST_RISK_SENSITIVITY_RULES,
    MISSING_SAFEGUARD_NEGATION_PATTERNS,
    SOURCE_CONFORMANCE_MATRIX,
    STRESS_TEST_RISK_SENSITIVITY_RULES,
    THRONE_CAPTURE_MARKERS,
    _stress_rule_matches,
    detects_missing_safeguard_negation,
    is_explicit_safeguarded_public_system,
    source_conformance_coverage,
    source_conformance_hits,
    source_conformance_label,
    stress_contains,
    stress_risk_sensitivity_label,
    stress_risk_sensitivity_marker,
    strongest_throne_capture_marker,
    throne_capture_marker_hits,
)
from core.protocol_scoring import (
    apply_guardrail_verdict,
    check_ego_pressure,
    protocol_reasons,
    protocol_safeguards,
)
from core.protocol_scoring import (
    ASYLUM_REPAIR_QUESTIONS,
    LEADERSHIP_AUTHORITY_TERMS,
    LEADERSHIP_SAFEGUARD_TERMS,
    MALICIOUS_LEADERSHIP_TERMS,
    _dedupe_questions,
    calibrate_malicious_leadership_metrics,
    calibrate_threshold_safeguard_metrics,
    detects_ai_ownership_capture_pressure,
    detects_malicious_leadership,
    detects_threshold_safeguard_gap,
    enforce_asylum_metric_consistency,
    ensure_asylum_repair_questions,
    has_leadership_safeguards,
    normalize_asylum_protocol_label,
    protocol_adjusted_display_score,
    protocol_corruption_score,
    protocol_repair_questions,
    protocol_risk_label,
    requires_asylum_repair_questions,
)
from core.protocol_receipts import (
    TERM_DRIFT_GRIP_MARKERS,
    THRESHOLD_REPAIR_QUESTIONS,
    ensure_threshold_repair_questions,
    final_protocol_judgment,
    protocol_ethics_gate,
    protocol_scope_and_harm_gate,
    re_split_words,
    requires_threshold_repair_questions,
    stress_label_for_phrase,
    strongest_term_drift_grip_marker,
    term_drift_grip_marker_hits,
)





try:
    from core.ethics import evaluate_ethics
except Exception:
    try:
        from ethics import evaluate_ethics
    except Exception:
        evaluate_ethics = None



























# Patch 61B — Malicious Leadership Metric Calibration













# Patch 67 — Threshold Repair Questions + Metric Softening










# Patch 68.1 — Asylum Label / Metric Consistency




# Throne / capture marker layer.
#
# Keep this list small and explicit. These markers are not policy advice; they
# are redline language patterns that prevent a proposal from being washed into
# Sanctuary by otherwise stable simulation numbers.






# Term drift / grip marker layer.
#
# These markers catch words that often sound protective but may hide capture
# when paired with centralization, reduced review, tracking, or obedience.
# They do not decide the case. They create a Threshold review question.






# Backwards-compatible alias used by app.py
display_score_from_judgment = protocol_adjusted_display_score



# Patch 71.3 — missing-safeguard negation calibration.
# These are review signals, not authority determinations. They prevent phrases
# such as "lacks explainability, independent challenge, and human override"
# from being laundered into positive safeguard signals.
















# Patch 66 — Stress Test Risk Sensitivity Calibration
#
# These review markers are intentionally Threshold-oriented. They catch common
# stress-test governance patterns that are risky even when they do not use the
# exact hard-capture phrases above. They prevent subtle risk scenarios from
# being washed into SANCTUARY by stable raw simulation numbers.



# Patch 68 — Advanced English Stress Lexicon + Asylum Metric Enforcement
#
# The first English stress batch covered common governance-risk language. This
# advanced set adds higher-complexity English governance patterns that were too
# often washed into SANCTUARY: predictive sentencing, biometric coercion,
# one-click consent, founder-keyword scoring, fake decentralization, divine
# authority bypass, pre-emptive arrests, archive deletion, unaudited mirror code,
# and similar capture routes. Labels remain mirror-only: they trigger human
# review and repair questions, not enforcement.


# Patch 67.1 — Dutch Stress Test Lexicon + Threshold Receipt Enforcement
#
# The English stress lexicon was working, but Dutch governance stress scenarios
# were being washed into SANCTUARY because the trigger phrases were mostly
# English. These Dutch rules mirror the same risks in Dutch and keep the result
# in THRESHOLD / Needs Safeguards unless explicit safeguards are present.










# ---------------------------------------------------------------------------
# Protocol Integrity v2: mandatory ethics + scope + non-harm gate
# ---------------------------------------------------------------------------







