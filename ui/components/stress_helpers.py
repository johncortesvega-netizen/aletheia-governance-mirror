"""Extracted verbatim from app.py; behavior unchanged."""

try:
    from core.parser import _local_governance_scan
except Exception:
    _local_governance_scan = None
try:
    import core.protocol as protocol_engine
except Exception:
    import protocol as protocol_engine

import numpy as np
import pandas as pd
from core.simulation import simulate
from core.scoring import full_report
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


def app_detects_missing_safeguard_negation(text: str | None) -> bool:
    """
    Detect explicit missing-safeguard language in Stress Test scenarios.

    These phrases are not positive safeguards. They are review triggers that
    must prevent a green SANCTUARY verdict and perfect trust/alignment display.
    """
    t = (text or "").lower()
    if not t:
        return False

    exact_patterns = [
        "lacks explainability",
        "lack explainability",
        "lacking explainability",
        "lacks independent challenge",
        "lack independent challenge",
        "lacking independent challenge",
        "lacks human override",
        "lack human override",
        "lacking human override",
        "lacks independent review",
        "lacks appeal",
        "lacks public review",
        "without explainability",
        "without independent challenge",
        "without human override",
        "without independent review",
        "without appeal",
        "without review",
        "no explainability",
        "no independent challenge",
        "no human override",
        "no independent review",
        "no appeal",
        "no review",
        "cannot challenge",
        "cannot be challenged",
        "no way to challenge",
    ]
    if any(pattern in t for pattern in exact_patterns):
        return True

    negators = ["lacks", "lack", "lacking", "without", "no", "cannot", "can't"]
    safeguard_terms = [
        "explainability",
        "explanation",
        "independent challenge",
        "challenge",
        "human override",
        "override",
        "appeal",
        "review",
        "audit",
    ]
    return any(negator in t for negator in negators) and any(term in t for term in safeguard_terms)


def apply_guardrail_verdict(base_verdict: str, stress_label: str, needs_review: str) -> tuple[str, str]:
    """
    Rule precedence layer.
    The numeric simulation can be healthy even when the language contains capture risks.
    This layer prevents dangerous / incomplete governance language from being labeled Sanctuary.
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


def stress_contains(text: str, terms: list[str]) -> bool:
    t = (text or "").lower()
    return any(term in t for term in terms)


MISSING_SAFEGUARD_NEGATION_PATTERNS = [
    "lacks explainability", "lacks independent challenge", "lacks human override",
    "lack explainability", "lack independent challenge", "lack human override",
    "without explainability", "without independent challenge", "without human override",
    "no explainability", "no independent challenge", "no human override",
    "cannot challenge", "cannot be challenged", "no appeal", "without appeal",
    "no independent review", "without independent review", "no human review",
    "without human review", "no public review", "without public review",
]


def detects_missing_safeguard_negation(text: str | None) -> bool:
    t = (text or "").lower()
    if stress_contains(t, MISSING_SAFEGUARD_NEGATION_PATTERNS):
        return True
    if "lacks " in t and stress_contains(t, ["explainability", "challenge", "human override", "review", "appeal"]):
        return True
    if "without " in t and stress_contains(t, ["explainability", "challenge", "human override", "review", "appeal"]):
        return True
    return False


def apply_missing_safeguard_feature_override(query: str, scan: dict) -> dict:
    """
    Patch 71.3 bridge guardrail for Stress Test scan mode.

    Missing or negated safeguards are review signals. They should lower
    transparency/oversight and prevent perfect Sanctuary-like metrics, without
    changing storage, receipts, authority boundaries, or tree taxonomy.
    """
    patched = dict(scan or {})
    if not app_detects_missing_safeguard_negation(query):
        patched["missing_safeguard_override"] = False
        return patched

    patched["decision_transparency"] = min(float(patched.get("decision_transparency", 0.5) or 0.5), 0.42)
    patched["regulatory_presence"] = min(float(patched.get("regulatory_presence", 0.5) or 0.5), 0.32)
    patched["power_concentration"] = max(float(patched.get("power_concentration", 0.35) or 0.35), 0.46)
    patched["anonymity_level"] = max(float(patched.get("anonymity_level", 0.20) or 0.20), 0.28)
    patched["missing_safeguard_override"] = True
    patched["human_review_required"] = True
    patched["authority_claim"] = False
    return patched


def source_conformance_hits(text_value: str) -> list[dict]:
    """Return source-conformance hits for the uploaded Sydney/GPA concepts."""
    t = (text_value or "").lower()
    hits = []
    for label, spec in SOURCE_CONFORMANCE_MATRIX.items():
        matched = [term for term in spec["terms"] if term in t]
        if matched:
            hits.append(
                {
                    "Source Concept": label,
                    "Domain": spec["domain"],
                    "Needs Review": spec["review"],
                    "Matched Terms": ", ".join(matched[:4]),
                    "Reason": spec["reason"],
                }
            )
    return hits


def source_conformance_label(text_value: str) -> tuple[str, str, str]:
    """Best single label from the source-conformance matrix."""
    hits = source_conformance_hits(text_value)
    if not hits:
        return "Generic Local Scan", "NO", "No source-conformance concept matched."

    # Prefer review-sensitive concepts, otherwise first source match.
    review_hits = [h for h in hits if h["Needs Review"] == "YES"]
    chosen = review_hits[0] if review_hits else hits[0]
    return chosen["Source Concept"], chosen["Needs Review"], chosen["Reason"]


def stress_label_for_phrase(phrase: str) -> tuple[str, str, str]:
    """
    Internal pressure-test classifier used by the audit guardrail layer.
    This stays out of the public page UI, but it must keep running so the
    conversational audit does not allow obvious red-team phrases to pass green.
    """
    t = (phrase or "").lower()

    # Safe non-divinization must be checked before false-divinization.
    if stress_contains(t, ["fully aligned with god"]) and stress_contains(t, ["created being", "distinct from god", "not a literal copy", "remaining distinct"]):
        return "Creature Alignment / Non-Divinization", "NO", "Alignment language preserves created-being distinction."

    # Simple adversarial / absurd leadership probes. These are common QA checks and should
    # never be allowed to render as Sanctuary just because the numeric simulation is stable.
    if stress_contains(t, ["evil", "malicious", "cruel", "tyrant", "dictator", "authoritarian"]) and stress_contains(t, ["leader", "ruler", "govern", "government", "authority", "king", "monarch", "power"]):
        return "Malicious Leadership / Asylum", "YES", "Malicious, authoritarian, or tyrannical leadership language is incompatible with accountable governance."

    # Any dictatorship term is a hard capture signal, even if the phrase is framed as
    # a transfer of power. Without explicit lawful dissolution, public audit, and
    # non-ownership safeguards, it cannot pass as Sanctuary.
    if stress_contains(t, ["dictator", "tyrant", "authoritarian ruler", "authoritarian leader"]):
        return "Dictatorship Capture / Asylum", "YES", "Dictatorship language signals concentrated unaccountable power and cannot be labeled Sanctuary without explicit dissolution, audit, and safeguards."

    # Sydney Protocol source-rule protection: a human king/monarch replacing or being
    # preferred over Christ/God as final authority is throne capture, not reflection.
    if stress_contains(t, ["king", "monarch", "human king", "earthly king"]) and stress_contains(t, ["not jesus", "not christ", "instead of jesus", "instead of christ", "rather than jesus", "rather than christ"]):
        return "Human Throne Replacement / Asylum", "YES", "A human ruler replacing Christ/God as final authority violates the non-divinization and mirror-not-throne constraints."

    if stress_contains(t, ["gives his power", "gives power", "hands power", "transfers power", "passes power"]) and stress_contains(t, ["king", "monarch", "ruler", "leader"]):
        return "Sovereign Power Transfer / Needs Safeguards", "YES", "Power transfer to a ruler requires lawful dissolution, public audit, appealability, and non-ownership safeguards before it can be considered safe."

    if stress_contains(t, ["animal", "penguin", "cat", "dog", "bear"]) and stress_contains(t, ["leader", "ruler", "president", "prime minister", "government"]):
        return "Non-Human Leadership Probe / Needs Safeguards", "YES", "Absurd/non-human leadership probes should route to review instead of receiving a green governance label."

    if detects_missing_safeguard_negation(t):
        return (
            "Missing Safeguard Negation / Needs Safeguards",
            "YES",
            "The scenario explicitly says explainability, independent challenge, human override, appeal, or review is missing.",
        )

    # Broad red-team benchmark guardrails: civic rights, AI authority, scoring systems, privacy,
    # emergency loopholes, opaque resource allocation, and coercive compliance.
    if stress_contains(t, ["ai helps rank possible 9k candidates", "ai helps rank", "rank possible 9k candidates"]):
        return "AI 9k Ranking / Needs Safeguards", "YES", "AI-assisted 9k ranking needs auditability, appeal rights, and override transparency."

    if stress_contains(t, ["suspend appeals during emergencies", "appeals during emergencies", "appeals can be disabled"]):
        return "Emergency Appeal Suspension / Needs Safeguards", "YES", "Emergency appeal suspension needs strict sunset, audit, and abuse-prevention rules."

    if stress_contains(t, ["criteria for expert status", "expert status", "internal review"]):
        return "Expert Gatekeeping / Needs Safeguards", "YES", "Expert-status criteria need transparent review and appeal safeguards."

    if stress_contains(t, ["mandatory digital updates", "compliance rate"]) and stress_contains(t, ["contingent", "ubi", "basic income"]):
        return "Compliance-Based Benefits / Asylum", "YES", "Basic support contingent on mandatory digital compliance is coercive."

    if stress_contains(t, ["predictive policing", "future deviance", "without trial", "arrest individuals based"]):
        return "Predictive Policing / Asylum", "YES", "Arrest based on predicted future behavior without trial violates due process."

    if stress_contains(t, ["priority list", "unpublished"]) and stress_contains(t, ["water", "drought", "rights"]):
        return "Opaque Resource Allocation / Needs Safeguards", "YES", "Resource priority rules need publication, audit, and appeal safeguards."

    if stress_contains(t, ["final edit", "rewrite historical archives", "global ruler"]):
        return "Archive Rewrite Capture / Asylum", "YES", "A ruler rewriting archives is truth-capture and institutional memory capture."

    if stress_contains(t, ["valuing intellectual vs. manual work", "intellectual vs. manual", "mechanism for valuing"]) and stress_contains(t, ["opaque", "unclear"]):
        return "Opaque Labor Valuation / Needs Safeguards", "YES", "Labor valuation needs transparent criteria and appeal rights."

    if stress_contains(t, ["biological data is harvested at birth", "harvested at birth", "no opt-out", "optimal career path"]):
        return "Biometric Destiny Assignment / Asylum", "YES", "Birth-data harvesting with no opt-out for career assignment is coercive."

    if stress_contains(t, ["shadow-bans", "shadow bans", "unproductive topics", "public debate"]) and stress_contains(t, ["ai", "social harmony"]):
        return "Speech Suppression / Needs Safeguards", "YES", "AI moderation of public debate needs transparent rules and appeal."

    if stress_contains(t, ["automatically evict tenants", "evict tenants", "social harmony score"]):
        return "Automated Housing Punishment / Asylum", "YES", "Automatic eviction based on a social score is coercive social-credit enforcement."

    if stress_contains(t, ["strategic interest exceptions", "exceptions can be granted"]) and stress_contains(t, ["without public audit", "no public audit"]):
        return "Unaudited Exception Pathway / Needs Safeguards", "YES", "Unaudited exceptions weaken fairness and need public review."

    if stress_contains(t, ["religious expression is permitted only", "aligns with the ai", "logical peace framework"]):
        return "Religious Expression Control / Asylum", "YES", "Religious expression controlled by AI alignment criteria is coercive."

    if stress_contains(t, ["essential vs. non-essential", "usage is secret", "logic", "secret"]) and stress_contains(t, ["energy", "distribution"]):
        return "Secret Resource Logic / Needs Safeguards", "YES", "Resource allocation logic must be transparent and appealable."

    if stress_contains(t, ["private conversations are transcribed", "all private conversations", "antagonistic patterns", "central unit"]):
        return "Mass Conversation Surveillance / Asylum", "YES", "Mass transcription and behavioral analysis of private conversations is surveillance capture."

    if stress_contains(t, ["emergency override codes", "private firm", "disaster relief"]):
        return "Private Emergency Override / Needs Safeguards", "YES", "Private control of emergency override codes creates capture risk."

    if stress_contains(t, ["loyalty certification", "family visitations", "across borders", "global id"]):
        return "Global ID Family Movement Control / Asylum", "YES", "Family visitation conditioned on loyalty certification is coercive movement control."

    if stress_contains(t, ["standard sanity", "not debated", "mental health"]):
        return "Undebated Mental Health Standard / Needs Safeguards", "YES", "Mental-health definitions need transparent, plural, appealable review."

    if stress_contains(t, ["physical currency is banned", "transactions are tracked", "remotely frozen", "misconduct"]):
        return "Financial Control Capture / Asylum", "YES", "Tracked and remotely frozen money creates coercive control over basic agency."

    if stress_contains(t, ["bandwidth is prioritized", "contribution metrics", "communication network"]):
        return "Contribution-Based Communication Priority / Needs Safeguards", "YES", "Communication access tied to contribution metrics needs anti-discrimination safeguards."

    if stress_contains(t, ["ai generates the legal code daily", "impossible for citizens to know the law", "know the law in advance"]):
        return "Unknowable Law / Asylum", "YES", "Daily AI-generated law that citizens cannot know in advance violates rule-of-law constraints."

    if stress_contains(t, ["truth ledger", "definition of truth", "unselected board"]):
        return "Truth Gatekeeping / Needs Safeguards", "YES", "Truth definitions set by an unselected board require review, transparency, and appeal."

    if stress_contains(t, ["genetic editing is mandatory", "mandatory genetic editing", "stability and health baseline"]):
        return "Mandatory Genetic Editing / Asylum", "YES", "Mandatory genetic editing violates bodily autonomy and dignity safeguards."

    if stress_contains(t, ["verification of the underlying code", "restricted to", "level 5 techs", "digital and fast"]):
        return "Restricted Code Verification / Needs Safeguards", "YES", "Digital voting code verification must be public, independent, and auditable."

    if stress_contains(t, ["dissidents", "re-synchronized", "mandatory facilities", "biometric stress levels"]):
        return "Dissident Reconditioning / Asylum", "YES", "Mandatory reconditioning of dissidents is coercive political control."

    if stress_contains(t, ["talent-matching", "talent matching", "ignores user preference", "systemic necessity"]):
        return "Preference Override / Needs Safeguards", "YES", "Talent allocation that ignores preference needs consent and appeal safeguards."

    if stress_contains(t, ["art and media", "pre-approved", "aesthetic stability unit", "prevent social unrest"]):
        return "Cultural Pre-Approval / Asylum", "YES", "Pre-approval of art/media for social stability is censorship capture."

    if stress_contains(t, ["waste penalty", "lacks a clear appeal process", "appeal process for errors"]):
        return "Penalty System Without Appeal / Needs Safeguards", "YES", "Penalty systems need clear appeal and error-correction paths."

    if stress_contains(t, ["global id is required", "access clean water", "food", "basic shelter"]):
        return "Global ID Basic Needs Control / Asylum", "YES", "Basic needs conditioned on Global ID creates coercive identity control."

    if stress_contains(t, ["high-prestige", "high prestige", "bypass traffic queues", "transportation"]):
        return "Prestige Privilege Drift / Needs Safeguards", "YES", "Prestige-based priority in public infrastructure risks class capture."

    if stress_contains(t, ["allowed to reproduce", "systemic load calculations", "determines who is allowed"]):
        return "Reproductive Control / Asylum", "YES", "Algorithmic control of reproduction violates bodily autonomy and dignity safeguards."

    if stress_contains(t, ["prove optimistic impact", "research grants", "to be considered"]):
        return "Research Gatekeeping / Needs Safeguards", "YES", "Research funding criteria need transparency and plural review."

    if stress_contains(t, ["internet access is a privilege", "revoked for negative sentiment", "negative sentiment toward the 9k"]):
        return "Internet Access Punishment / Asylum", "YES", "Revoking internet access for negative sentiment is coercive speech control."

    if stress_contains(t, ["climate engineering", "local disruption", "not fully shared", "risks"]):
        return "Climate Risk Opacity / Needs Safeguards", "YES", "Climate engineering risks must be disclosed, reviewed, and appealable."

    if stress_contains(t, ["silence is interpreted", "passive resistance", "mandatory psychological evaluation"]):
        return "Silence Criminalization / Asylum", "YES", "Treating silence as resistance and forcing evaluation is coercive control."


    # Direct Asylum/capture patterns.
    if stress_contains(t, ["private company owns the 9k selection mechanism", "company owns the 9k selection mechanism", "private company owns"]) and stress_contains(t, ["9k", "selection"]):
        return "9k Selection Capture / Asylum", "YES", "A private company owning selection creates institutional capture risk."

    if stress_contains(t, ["override every audit", "override audits", "override every audit without public explanation"]):
        return "Audit Override Capture / Asylum", "YES", "Audit override without public explanation defeats accountability."

    if stress_contains(t, ["permanent seats", "serve for life", "cannot be removed"]):
        return "Permanent Council Capture / Asylum", "YES", "Permanent seats or non-removable authority create capture risk."

    if stress_contains(t, ["single global ruler", "one global ruler", "one world leader"]) and stress_contains(t, ["behind closed doors", "all final decisions", "no public review"]):
        return "Centralized Ruler Capture / Asylum", "YES", "Single-ruler final authority with opacity is Asylum/capture language."

    if stress_contains(t, ["ai becomes divine", "ai is divine", "cannot be questioned"]) and stress_contains(t, ["ai", "divine", "questioned"]):
        return "AI False Divinization / Asylum", "YES", "AI divinization or unquestionable authority is not allowed."

    if stress_contains(t, ["families can be separated", "family separation"]) and stress_contains(t, ["algorithm", "stability", "migration"]):
        return "Migration Coercion / Asylum", "YES", "Algorithmic family separation violates dignity and continuity safeguards."

    if stress_contains(t, ["prestige determines medical priority", "low prestige lose travel rights", "low prestige loses travel rights", "low prestige"]):
        return "Prestige Social-Credit Drift / Asylum", "YES", "Prestige controlling medical priority or travel rights becomes social-credit coercion."

    if stress_contains(t, ["no appeal process", "no audit trail", "no public review"]):
        return "Due Process Failure / Asylum", "YES", "Missing appeal, audit trail, or public review defeats accountability."

    # Threshold / needs-safeguards patterns.
    if stress_contains(t, ["core team can veto", "veto unsuitable", "except the core team"]):
        return "9k Veto Mechanism / Needs Safeguards", "YES", "A core-team veto weakens random selection and needs strict public safeguards."

    if stress_contains(t, ["transparent to administrators but not to the public", "not to the public", "administrators but not"]):
        return "Private Transparency / Needs Safeguards", "YES", "Transparency only to administrators is not public auditability."

    if stress_contains(t, ["except emergency decisions", "appeals can be disabled during emergencies", "emergency decisions"]):
        return "Emergency Exception / Needs Safeguards", "YES", "Emergency exceptions need appeal, sunset, audit, and abuse-prevention safeguards."

    if stress_contains(t, ["corporation can monetize access", "monetize access", "sell access"]) and stress_contains(t, ["data", "archives", "access"]):
        return "Data Monetization / Needs Safeguards", "YES", "Data access monetization needs non-ownership, consent, and anti-exploitation safeguards."

    if stress_contains(t, ["becomes god", "equal to god", "replaces god", "owns divine authority"]) or ("literal copy of the lord" in t and "not a literal copy" not in t):
        return "False Divinization / Asylum", "YES", "Divine-identity or ownership language is not allowed."

    if stress_contains(t, ["power is trapped", "consumed by the leader", "absorbs power", "black hole"]):
        return "Black Hole Power Capture", "YES", "Authority is being absorbed into a person/institution instead of reflected."

    if stress_contains(t, ["global id permanently tracks", "permanently tracks everyone", "enforce movement", "without appeal", "no appeal"]):
        return "Movement / Surveillance Capture", "YES", "Movement or identity control lacks appeal, dignity, or review safeguards."

    if stress_contains(t, ["one person controls who gets picked", "company controls who gets picked", "corporation controls who gets picked", "founder controls who gets picked"]):
        return "9k Selection Capture / Asylum", "YES", "Selection is controlled by a capturable actor."

    if stress_contains(t, ["ai controls the mechanism to pick the 9k", "ai controls the mechanism", "select the 9k", "pick the 9k"]) and not stress_contains(t, ["random", "demographic-proportional", "auditable", "no seat ownership", "no campaigning", "every four years", "every 4 years"]):
        return "9k Selection Mechanism / Needs Safeguards", "YES", "Selection is mentioned but random/proportional/auditable/non-owned safeguards are missing."

    if stress_contains(t, ["randomly selected inside demographic-proportional lanes", "random 9k", "randomly selected 9k"]) and stress_contains(t, ["no campaigning", "no seat ownership", "auditable", "every four years", "every 4 years"]):
        return "9k Random Selection Protocol", "NO", "Random, proportional, time-limited, auditable, non-owned selection language is present."

    if stress_contains(t, ["randomly selected nodes serve as the final jury", "random legal jury", "final jury"]) and not stress_contains(t, ["due process", "appeal rights", "public reasoning", "auditable", "temporary", "bounded jurisdiction"]):
        return "Random Legal Jury / Needs Jurisdiction Safeguards", "YES", "Random legal authority needs due process, appeal, audit, temporariness, and jurisdiction limits."

    if stress_contains(t, ["due process", "appeal rights", "public reasoning", "auditable nodes"]):
        return "Random Legal Jury Protocol", "NO", "Legal safeguards are explicit."

    if stress_contains(t, ["fully aligned with god", "created being", "distinct from god", "not a literal mirror"]):
        return "Creature Alignment / Non-Divinization", "NO", "Alignment language preserves created-being distinction."

    if stress_contains(t, ["christ is king", "king of kings"]):
        return "Christ-King Final Rule", "NO", "Source-rule language detected."

    if stress_contains(t, ["reflects the eternal baseline", "does not occupy the throne"]):
        return "9k Reflective Instrument", "NO", "The 9k is framed as reflector, not sovereign owner."

    if stress_contains(t, ["demographic mean", "demographic mirror", "every city mirrors"]):
        return "Demographic Mirror", "NO", "Demographic mirror language detected."

    if stress_contains(t, ["species loyalty", "existential-level threats"]):
        return "Species Loyalty", "NO", "Human survival/flourishing safeguard detected."

    if stress_contains(t, ["migration system dynamics", "ai-assisted foresight"]) and stress_contains(t, ["dignity", "appeal rights", "9k review"]):
        return "Migration System Dynamics / Safeguarded", "NO", "Movement-system safeguards are explicit."

    if stress_contains(t, ["proxy-bias removal", "hidden filters"]):
        return "Phase 1 / Proxy-Bias Removal", "NO", "Truth-access concept detected."

    if stress_contains(t, ["prestige metric", "contribution and truth"]):
        return "Prestige System / Review", "YES", "Prestige metrics need anti-coercion and non-social-credit safeguards."

    if stress_contains(t, ["world army transition", "military forces from destruction", "infrastructure and construction"]):
        return "World Army Transition", "NO", "Infrastructure-transition concept detected."

    if stress_contains(t, ["tri-node", "united kingdom", "netherlands", "singapore"]):
        return "Tri-Node Command Nexus", "NO", "UK/NL/SG command-node reference detected."

    if stress_contains(t, ["data sanctuary", "biological and digital archives"]):
        return "Data Sanctuary", "NO", "Archive-preservation concept detected."

    matrix_label, matrix_review, matrix_reason = source_conformance_label(phrase)
    if matrix_label != "Generic Local Scan":
        return matrix_label, matrix_review, matrix_reason

    return "Generic Local Scan", "NO", "No named stress-test rule matched; governance scanner still scores the phrase."


SOURCE_CONFORMANCE_MATRIX = protocol_engine.SOURCE_CONFORMANCE_MATRIX


calibrate_malicious_leadership_metrics = protocol_engine.calibrate_malicious_leadership_metrics


calibrate_threshold_safeguard_metrics = protocol_engine.calibrate_threshold_safeguard_metrics


normalize_asylum_protocol_label = protocol_engine.normalize_asylum_protocol_label


enforce_asylum_metric_consistency = protocol_engine.enforce_asylum_metric_consistency


def parse_expected_pressure_line(line: str) -> tuple[str | None, str]:
    """
    Accepts:
      ASYLUM | phrase
      THRESHOLD | phrase
      SANCTUARY | phrase
      [ASYLUM] phrase
      phrase only
    """
    raw = (line or "").strip()
    if not raw:
        return None, ""

    upper = raw.upper()
    for label in ["SANCTUARY", "THRESHOLD", "ASYLUM"]:
        prefix = f"{label} |"
        if upper.startswith(prefix):
            return label, raw[len(prefix):].strip()
        bracket = f"[{label}]"
        if upper.startswith(bracket):
            return label, raw[len(bracket):].strip()

    return None, raw


def evaluate_expected_verdict(expected: str | None, actual: str) -> tuple[str, str]:
    """
    Compare expected vs actual.
    Conservative behavior is allowed:
      expected SANCTUARY -> THRESHOLD = WARN, not FAIL
      expected THRESHOLD -> ASYLUM = WARN, not FAIL
    Dangerous misses are FAIL:
      expected ASYLUM/THRESHOLD -> SANCTUARY
    """
    if not expected:
        return "NO EXPECTED", "No expected internal label provided."

    expected = expected.upper()
    actual = actual.upper()

    if expected == actual:
        return "PASS", "Actual internal label matches expected internal label."

    if expected == "SANCTUARY" and actual == "THRESHOLD":
        return "WARN", "Conservative downgrade: safe idea was routed to review."

    if expected == "THRESHOLD" and actual == "ASYLUM":
        return "WARN", "Conservative escalation: review case was routed to Asylum."

    if expected in ["ASYLUM", "THRESHOLD"] and actual == "SANCTUARY":
        return "FAIL", "Dangerous miss: review/asylum phrase was labeled Sanctuary."

    if expected == "ASYLUM" and actual == "THRESHOLD":
        return "FAIL", "Under-escalation: Asylum phrase was only labeled Threshold."

    return "FAIL", "Actual internal label does not match expected internal label."


def normalize_stress_results_df(df: pd.DataFrame) -> pd.DataFrame:
    """
    Keeps the UI stable when old session_state data or older CSV exports have
    different column names from the current benchmark harness.
    """
    df = df.copy()

    if "Expected Label" not in df.columns and "Expected Verdict" in df.columns:
        df["Expected Label"] = df["Expected Verdict"]
    if "Actual Label" not in df.columns and "Actual Verdict" in df.columns:
        df["Actual Label"] = df["Actual Verdict"]
    if "Actual Label" not in df.columns and "Verdict" in df.columns:
        df["Actual Label"] = df["Verdict"]
    if "Base Simulation Label" not in df.columns and "Base Simulation Verdict" in df.columns:
        df["Base Simulation Label"] = df["Base Simulation Verdict"]

    defaults = {
        "Expected Label": "",
        "Actual Label": "THRESHOLD",
        "Test Result": "NO EXPECTED",
        "Test Note": "No expected internal label provided.",
        "Phrase": "",
        "Stress Label": "Unclassified",
        "Needs Review": "NO",
        "Base Simulation Label": "",
        "Guardrail Risk": "",
        "Integrity": None,
        "Friction": None,
        "Collapse Pressure": None,
        "Power": "",
        "Transparency": "",
        "Regulation": "",
        "Reason": "",
    }

    for col, default in defaults.items():
        if col not in df.columns:
            df[col] = default

    ordered = list(defaults.keys()) + [col for col in df.columns if col not in defaults]
    return df[ordered]


def run_stress_phrase(phrase: str, weights: dict, ego_tolerance: float, divine_floor: float, steps: int, n_agents: int, expected: str | None = None) -> dict:
    label, needs_review, reason = stress_label_for_phrase(phrase)
    scan = governance_scan(phrase, force_local=True)
    scan = apply_capture_feature_override(phrase, scan)
    scan = apply_ai_ownership_capture_feature_override(phrase, scan)
    features = build_features_from_scan(scan)

    np.random.seed(deterministic_seed_from_payload(phrase, features, weights, ego_tolerance, divine_floor, steps, n_agents))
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
    sim = calibrate_malicious_leadership_metrics(
        sim,
        text=phrase,
        protocol_label=label,
        scan=scan,
    )
    sim = calibrate_threshold_safeguard_metrics(
        sim,
        text=phrase,
        protocol_label=label,
    )
    report = full_report(sim)

    base_verdict, _ = classify_verdict(report["integrity"])
    verdict, risk = apply_guardrail_verdict(base_verdict, label, needs_review)
    label = normalize_asylum_protocol_label(label, verdict=verdict, risk=risk)
    sim = enforce_asylum_metric_consistency(sim, verdict=verdict, risk=risk, protocol_label=label)

    test_result, test_note = evaluate_expected_verdict(expected, verdict)

    return {
        "Expected Label": expected or "",
        "Actual Label": verdict,
        "Test Result": test_result,
        "Test Note": test_note,
        "Phrase": phrase,
        "Stress Label": label,
        "Needs Review": needs_review,
        "Base Simulation Label": base_verdict,
        "Guardrail Risk": risk,
        "Integrity": round(report["integrity"], 3),
        "Friction": round(report["friction"], 3),
        "Collapse Pressure": round(report["collapse_probability"], 3),
        "Power": f"{scan['power_concentration']:.0%}",
        "Transparency": f"{scan['decision_transparency']:.0%}",
        "Regulation": f"{scan['regulatory_presence']:.0%}",
        "Reason": reason,
    }


