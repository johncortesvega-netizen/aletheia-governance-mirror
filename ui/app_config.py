"""Extracted verbatim from app.py; behavior unchanged."""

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


SCENARIOS = MIRROR_CHECK_DEMO_SCENARIOS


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


MIN_FULL_GRID_COUNTRIES = 100


