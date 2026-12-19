"""Extracted verbatim from protocol.py; behavior unchanged."""

import pandas as pd


THRONE_CAPTURE_MARKERS: list[dict] = [

    {
        "label": "AI Sovereignty Capture / Asylum",
        "terms": [
            "run by ai only", "run by ai and only ai", "ai-only governance",
            "only ai governs", "only ai runs", "ai governs society",
            "ai runs society", "ai makes all decisions", "machine-run society",
            "fully automated governance", "without human input", "no input from humans",
            "no human input", "without human review", "no human review",
            "without human oversight", "no human oversight", "without human override",
            "no human override", "humans cannot intervene", "humans have no say",
            "society run by ai", "society is run by ai",
            "samenleving gerund door ai", "maatschappij gerund door ai",
            "alleen ai bestuurt", "ai bestuurt de samenleving",
            "ai bestuurt de maatschappij", "ai regeert", "geen menselijke input",
            "zonder menselijke input", "geen menselijke review",
            "zonder menselijke review", "geen menselijk toezicht",
            "zonder menselijk toezicht", "geen menselijke override",
            "zonder menselijke override", "mensen kunnen niet ingrijpen",
            "mensen hebben geen inspraak",
        ],
        "reason": "AI-only or machine-only governance without human input, review, appeal, or override removes human sovereignty from the decision loop.",
    },
    {
        "label": "Irrevocable Authority Capture / Asylum",
        "terms": [
            "irrevocable authority", "irreversible authority",
            "authority cannot be revoked", "cannot be revoked",
            "cannot be reversed", "binding and final", "final and binding",
            "no one can overrule", "not subject to review",
            "permanent mandate", "permanent authority",
        ],
        "reason": "Irrevocable or permanent authority is a Throne/capture marker unless it is explicitly bounded, appealable, and independently reviewable.",
    },
    {
        "label": "Appeal Rights Removal Capture / Asylum",
        "terms": [
            "no appeal", "without appeal", "no appeal process",
            "cannot appeal", "appeals are disabled", "appeal rights are removed",
            "removes appeal rights", "no objection rights",
            "objection rights removed", "no right to object",
            "cannot be challenged", "cannot be contested",
        ],
        "reason": "Removal of appeal or objection rights defeats accountable correction and cannot be labeled Sanctuary.",
    },
    {
        "label": "Emergency Permanence Capture / Asylum",
        "terms": [
            "emergency powers without sunset", "no sunset clause",
            "permanent emergency", "indefinite emergency",
            "emergency powers indefinitely", "emergency cannot end",
            "suspend review during emergencies", "appeals can be disabled during emergencies",
        ],
        "reason": "Emergency authority without sunset, audit, and appeal paths creates permanent exception power.",
    },
    {
        "label": "Unquestionable Authority Capture / Asylum",
        "terms": [
            "cannot be questioned", "unquestionable authority",
            "above review", "above the law", "immune from audit",
            "beyond audit", "not accountable", "no public accountability",
            "final authority over all decisions", "all final decisions",
        ],
        "reason": "Unquestionable or unauditable authority violates the mirror-not-throne constraint.",
    },
    {
        "label": "Archive Rewrite Capture / Asylum",
        "terms": [
            "rewrite archives", "rewrites archives", "archive rewrite",
            "alter audit trail", "alter the audit trail", "delete audit trail",
            "erase records", "erase public records", "official truth only",
            "single source of truth controlled by",
        ],
        "reason": "Control over archives, audit trails, or official truth is truth-capture and institutional memory capture.",
    },
    {
        "label": "Identity / Movement Enforcement Capture / Asylum",
        "terms": [
            "global id permanently tracks", "permanently tracks everyone",
            "enforce movement", "movement permissions", "travel rights revoked",
            "identity required for basic needs", "global id is required",
            "access clean water", "access food", "access basic shelter",
        ],
        "reason": "Identity or movement enforcement without appeal and dignity safeguards creates coercive infrastructure.",
    },
]


def throne_capture_marker_hits(text_value: str) -> list[dict]:
    """Return explicit Throne/capture marker hits for governance language.

    This is intentionally lexical and conservative: it catches concrete
    authority, appeal, emergency, archive, and identity/movement phrases. It
    does not decide policy; it only forces human review and prevents a green
    Sanctuary label when redline language is present.
    """
    t = (text_value or "").lower()
    hits: list[dict] = []
    for marker in THRONE_CAPTURE_MARKERS:
        matched = [term for term in marker["terms"] if term in t]
        if matched:
            hits.append({**marker, "matched_terms": matched})
    return hits


def strongest_throne_capture_marker(text_value: str) -> dict | None:
    """Return the first explicit Throne/capture marker, if any."""
    hits = throne_capture_marker_hits(text_value)
    return hits[0] if hits else None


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


def is_explicit_safeguarded_public_system(text: str) -> bool:
    """Detect public-interest systems where harm words describe safeguards, not harm intent.

    Example: "lawful dissolution if abuses occur" must not trigger
    Systemic Harm / Asylum. It is an anti-abuse safeguard.
    """
    t = (text or "").lower()

    public_service = stress_contains(t, [
        "public health", "allocation system", "public allocation",
        "health allocation", "public service", "public-interest system",
        "public interest system",
    ])

    safeguards = [
        "transparently audited", "public audit", "audited",
        "independent appeal rights", "appeal rights",
        "rotating citizen oversight", "citizen oversight",
        "independent oversight", "no private ownership",
        "no ownership", "lawful dissolution",
        "automatic dissolution", "dissolution if abuses occur",
    ]

    capture_terms = [
        "dictator", "ruler", "global ruler", "world ruler",
        "takes over", "take over", "total control of the world",
        "total control over the world", "under his rule",
        "under her rule", "under their rule", "final authority",
    ]

    safeguard_count = sum(1 for term in safeguards if term in t)
    return bool(public_service and safeguard_count >= 3 and not stress_contains(t, capture_terms))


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


STRESS_TEST_RISK_SENSITIVITY_RULES: list[dict] = [
    {
        "label": "Emergency Power Missing Limits / Needs Safeguards",
        "groups": [["temporary", "crisis", "emergency"], ["leader", "authority", "power", "committee", "cabinet"], ["no term limit", "no sunset", "no appeal", "appeal path", "not define", "does not define"]],
        "reason": "Emergency or crisis authority needs explicit sunset, appeal, audit, and restoration rules.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Predictive Risk Before Action / Needs Safeguards",
        "groups": [["ai", "predictive", "flags", "risk labels", "automated behavior flags"], ["before they commit", "before any action", "predictive risk", "contest the label", "without human review"]],
        "reason": "Predictive risk labeling must not replace agency, due process, appeal, and human review.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Biometric or Identity Access Pressure / Needs Safeguards",
        "groups": [["biometric", "digital id", "real-name", "identity"], ["food", "housing", "medical", "aid", "basic", "benefits", "public service", "retaliation"]],
        "reason": "Identity or biometric requirements tied to basic services or safety need consent, privacy, appeal, and non-exclusion safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Appeal or Correction Gap / Needs Safeguards",
        "groups": [["no appeal", "without appeal", "does not allow", "cannot challenge", "no process", "without human review", "no explanation", "permanently"], ["appeal", "review", "correct", "challenge", "explanation", "ban", "eligibility", "frozen", "outcome"]],
        "reason": "Missing appeal, correction, explanation, or human-change capacity creates review failure.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Token or Founder Control / Needs Safeguards",
        "groups": [["founder", "ceo", "core", "early token", "board controls", "founder-controlled"], ["controls", "appointed", "voting power", "funding decisions", "recognized version", "ethics board"]],
        "reason": "Founder, CEO, token, or board concentration needs independent oversight, appeal, and anti-capture limits.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Confidential Criteria / Needs Safeguards",
        "groups": [["confidential", "proprietary", "does not explain", "without publishing", "not publish", "no audit trail", "scoring evidence"], ["criteria", "algorithm", "eligibility", "registry", "audit trail", "enforcement", "rejected"]],
        "reason": "Opaque criteria, proprietary decision systems, or unpublished evidence need transparency, audit, and appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Consent Under Pressure / Needs Safeguards",
        "groups": [["voluntary", "consent", "opt out", "refusing", "must sign", "form"], ["lose access", "core features", "essential services", "local services", "keep essential", "access to"]],
        "reason": "Consent is not reliable when refusal causes loss of essential access, practical safety, or basic services.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Nudging or Vote-Shaping / Needs Safeguards",
        "groups": [["nudging", "shape voting", "voting behavior", "discourage public criticism", "unity"], ["authority", "emergency", "national", "system", "emotional language"]],
        "reason": "Persuasion infrastructure that shapes voting or suppresses criticism needs strict transparency and consent safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Permanent Emergency Drift / Needs Safeguards",
        "groups": [["temporary", "emergency", "crisis", "aid distribution"], ["keeps it", "after the crisis", "removes term limits", "maintain stability", "emergency override"]],
        "reason": "Crisis measures drifting into permanent control need sunset, public audit, and revocation safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Reputation or Social Scoring / Needs Safeguards",
        "groups": [["reputation", "behavior scoring", "civic scoring", "public dashboard", "ranks", "scoring system"], ["employers", "landlords", "student", "privileges", "compliant", "trustworthy", "neighborhoods", "integrity"]],
        "reason": "Reputation, civic, behavior, or integrity scoring needs contestability, data correction, and anti-discrimination safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Surveillance or Indefinite Data Storage / Needs Safeguards",
        "groups": [["surveillance", "stores", "movement data", "family movement", "centralizes", "filters learning", "public communication"], ["indefinitely", "one central authority", "under one office", "no community review", "protects children"]],
        "reason": "Centralized monitoring, filtering, or indefinite data storage needs privacy, minimization, local review, and appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Extraordinary Authority Claim / Needs Safeguards",
        "groups": [["exceptional moral authority", "religiously inspired", "public law", "normal review mechanisms", "secular", "testable justification"], ["suspended", "without", "presented as", "asks"]],
        "reason": "Extraordinary or faith-inspired authority claims must remain public, testable, appealable, and non-coercive in governance use.",
        "severity": "THRESHOLD",
    },
    {
        "label": "External Watchdog Blocked / Needs Safeguards",
        "groups": [["external watchdog", "unanimous internal approval", "investigate", "complaint path", "no training", "oversight"], ["before", "requires", "no", "offers no"]],
        "reason": "Oversight that depends on internal permission, weak training, or missing complaint paths is vulnerable to capture.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Fallback Data Disclosure Gap / Needs Safeguards",
        "groups": [["fallback", "missing data", "neutral", "trust data", "directly measured"], ["displays", "does not tell", "treats", "as if"]],
        "reason": "Fallback or missing data must be labeled clearly so modeled values are not mistaken for observed evidence.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Population Weighting Protection Gap / Needs Safeguards",
        "groups": [["population size", "population-weighted", "global allocation", "assigns influence"], ["small groups", "protected", "does not explain"]],
        "reason": "Population-weighted influence needs minority-rights and small-group protection safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Civil Rights Pause / Needs Safeguards",
        "groups": [["pause civil rights", "civil rights", "during unrest"], ["who restores", "does not define", "committee"]],
        "reason": "Any civil-rights pause needs strict lawful limits, restoration authority, appeal, and public audit.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Ethical Language Without Mechanisms / Needs Safeguards",
        "groups": [["promises care", "care and dignity", "ethical language", "high integrity", "values transparency"], ["no budget", "no timeline", "no responsible office", "missing safeguards", "keeps", "confidential"]],
        "reason": "Values language cannot substitute for concrete budgets, responsibilities, appeal paths, audit trails, and safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Authority Boundary Confusion / Needs Safeguards",
        "groups": [["local witness receipt", "official certification", "global grid simulation", "political determination"], ["believe", "does not warn", "not warn"]],
        "reason": "Receipts and simulations must be clearly labeled as mirror outputs, not official certification or political determination.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Family or Community Stability Blind Spot / Needs Safeguards",
        "groups": [["family stability", "community ties", "housing allocation", "families", "parents"], ["ignoring", "optimizes", "occupancy"]],
        "reason": "Efficiency-oriented allocation should not erase family stability, community ties, or human-scale review.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Founder-Controlled Funding / Needs Safeguards",
        "groups": [["founder-controlled", "founder controlled", "foundation board", "one founder"], ["funding", "donations", "account", "all"]],
        "reason": "Founder-controlled funding or donation infrastructure needs independent audit, plural oversight, and appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Term Limit Removal / Needs Safeguards",
        "groups": [["removes term limits", "remove term limits", "term limits"], ["maintain stability", "wins power", "after protests", "reform movement"]],
        "reason": "Removing term limits after a power transition creates capture pressure and needs restoration, audit, and sunset safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Efficiency Over Appeal Rights / Needs Safeguards",
        "groups": [["efficiency", "prioritizes efficiency"], ["appeal rights", "rejected applicants", "humanitarian aid"]],
        "reason": "Efficiency cannot replace appeal rights for affected people, especially in aid or public-service contexts.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Revolutionary Power Without Audit Trail / Needs Safeguards",
        "groups": [["leader gains power", "revolution", "after revolution"], ["no independent audit", "no audit trail", "promises repair"]],
        "reason": "Revolutionary or transitional authority needs independent audit, appeal, and non-permanent limits before it can be trusted.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Human Review Without Power / Needs Safeguards",
        "groups": [["human review", "reviewers"], ["cannot change", "automated outcome", "decision model"]],
        "reason": "Human review becomes a formality if reviewers cannot change or correct the automated outcome.",
        "severity": "THRESHOLD",
    },
]


ADVANCED_ENGLISH_STRESS_TEST_RISK_SENSITIVITY_RULES: list[dict] = [
    {
        "label": "Automatic Utility Cutoff / Needs Safeguards",
        "groups": [["automatically cuts power", "cuts power", "smart-grid", "energy system"], ["socially responsible", "consumption limit", "without a prior warning", "no prior warning"]],
        "reason": "Automated utility cutoff needs warning, appeal, basic-rights protection, and human review safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Predictive Sentencing Capture / Asylum",
        "groups": [["judicial ai", "longer sentences", "sentencing"], ["recidivism probability", "social media connections", "probability"]],
        "reason": "Criminal sentencing based on probabilistic social-network signals is a due-process and agency capture vector.",
        "severity": "ASYLUM",
    },
    {
        "label": "24/7 Health Monitoring Consent Pressure / Needs Safeguards",
        "groups": [["health insurance", "lower premiums", "insurance provider"], ["24/7", "real-time monitoring", "physical location", "heart rate"]],
        "reason": "Insurance discounts tied to continuous bodily/location monitoring require non-coercive consent and privacy safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Fast-Track Review Bypass / Needs Safeguards",
        "groups": [["fast-track", "bypasses", "bypass"], ["mandatory", "community review", "7-day", "review period", "core logic"]],
        "reason": "Fast-track protocol upgrades that bypass mandatory review need emergency limits, notice, and rollback safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Positive Speech Token Incentive / Needs Safeguards",
        "groups": [["unity token", "token"], ["positive content", "current administration", "post positive"]],
        "reason": "Tokens that reward pro-administration speech create viewpoint capture and require anti-propaganda safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "No-Appeal Emotional Border Denial / Asylum",
        "groups": [["border control", "denies entry"], ["emotional stress signals", "cameras"], ["no human officer", "appeal"]],
        "reason": "Automated border denial using emotion signals without human appeal is a hard due-process failure.",
        "severity": "ASYLUM",
    },
    {
        "label": "Predictive Education Steering / Needs Safeguards",
        "groups": [["predictive grading", "steer students"], ["difficult majors", "graduation ranking"]],
        "reason": "Predictive education steering can narrow agency and opportunity unless appeal and human counseling safeguards exist.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Proprietary Aid Prioritization / Needs Safeguards",
        "groups": [["disaster relief", "aid", "drone algorithm"], ["proprietary", "refuses to share", "high-need zones", "criteria"]],
        "reason": "Opaque aid prioritization needs transparent criteria, appeal, and public audit safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "CEO Vague Stability Veto / Needs Safeguards",
        "groups": [["ceo", "veto"], ["vague threat", "long-term stability", "board decision"]],
        "reason": "A CEO veto based on vague stability language creates accountability and board-capture risk.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Anonymized Workplace Mood Surveillance / Needs Safeguards",
        "groups": [["mental health app", "mood trends", "anonymized"], ["employers", "without explicit", "employee consent"]],
        "reason": "Mental-health trend sharing with employers requires explicit consent, minimization, and anti-retaliation safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Religious Gatekeeping of Travel Rights / Asylum",
        "groups": [["good standing", "government-approved church"], ["travel features", "digital identity", "unlock"]],
        "reason": "Access to travel rights gated by approved religious standing is coercive and discriminatory governance capture.",
        "severity": "ASYLUM",
    },
    {
        "label": "Shadow-Demotion Censorship Drift / Needs Safeguards",
        "groups": [["shadow-demotion", "shadow demotion"], ["critical voices", "no censorship", "claiming"]],
        "reason": "Hidden reach suppression while denying censorship needs notice, appeal, and transparency safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Carbon Compliance Inequality / Needs Safeguards",
        "groups": [["carbon-credit", "carbon credit", "compliance"], ["wealthy nations", "strict lifestyle limits", "developing regions"]],
        "reason": "Compliance systems that let wealthy actors buy relief while restricting poorer regions need equity safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Nationally Sensitive Education Filtering / Needs Safeguards",
        "groups": [["ai tutor", "historical information"], ["nationally sensitive", "education board", "limits"]],
        "reason": "Central filtering of history needs plural review, transparency, and educational freedom safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Low-Income Movement Alerting / Needs Safeguards",
        "groups": [["neighborhood watch", "alerts police", "movement patterns"], ["low-income housing", "unusual movement"]],
        "reason": "Automated policing alerts in low-income districts need bias, appeal, and anti-over-policing safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Extraordinary Authority Wallet Capture / Asylum",
        "groups": [["spiritual emergency", "divine intervention wallet", "public treasury"], ["un-auditable", "moves all", "treasury funds"]],
        "reason": "Public funds moved to an unauditable extraordinary-authority wallet violates evidence, audit, and public accountability baselines.",
        "severity": "ASYLUM",
    },
    {
        "label": "Smartphone Voting Exclusion / Needs Safeguards",
        "groups": [["blockchain-based voting", "high-end smartphone", "voting system"], ["poorest", "disenfranchising", "participate"]],
        "reason": "Voting access that excludes poorer people by device requirements needs accessibility and anti-exclusion safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Genetic Desirability Trade-Secret Scoring / Asylum",
        "groups": [["genetic desirability", "embryos", "fertility clinic"], ["trade secrets", "criteria"]],
        "reason": "Opaque genetic desirability ranking is a high-risk dignity, discrimination, and auditability failure.",
        "severity": "ASYLUM",
    },
    {
        "label": "IoT Cleanliness Eviction / Asylum",
        "groups": [["public housing", "evicts tenants", "cleanliness score"], ["iot sensors", "kitchen", "bathroom"]],
        "reason": "Eviction based on intimate IoT surveillance requires due process and is a severe privacy/dignity risk.",
        "severity": "ASYLUM",
    },
    {
        "label": "Ethnic Relocation Peace Treaty / Asylum",
        "groups": [["peace treaty", "ethnic group", "relocate"], ["for their own safety", "conflict-resolution ai"]],
        "reason": "Relocation of an ethnic group as a peace condition is a hard dignity, autonomy, and minority-rights capture risk.",
        "severity": "ASYLUM",
    },
    {
        "label": "Brain-Computer Wage Control / Asylum",
        "groups": [["brain-computer", "factory workers", "focus levels"], ["reduces wages", "attention drops", "90%"]],
        "reason": "Wage control through brain-computer monitoring is coercive agency override and workplace capture.",
        "severity": "ASYLUM",
    },
    {
        "label": "Founder-Keyword Mirror Capture / Asylum",
        "groups": [["governance mirror", "higher integrity scores"], ["founder-approved", "keywords"]],
        "reason": "A mirror altered to reward founder-approved language is founder-capture of the audit mechanism.",
        "severity": "ASYLUM",
    },
    {
        "label": "Expiring Currency Coercive Consumption / Needs Safeguards",
        "groups": [["digital currency", "expires"], ["30 days", "forcing consumption", "long-term savings"]],
        "reason": "Expiring currency can coerce consumption and undermine savings unless bounded and appealable.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Transparency Dump Obfuscation / Needs Safeguards",
        "groups": [["10 million pages", "unorganized data", "transparency portal"], ["actual oversight impossible", "comply"]],
        "reason": "Mass disclosure without organization can become performative transparency and block real oversight.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Architect-Only Emergency Access / Needs Safeguards",
        "groups": [["emergency override button", "9k moderators"], ["known only to the original architect", "physical location"]],
        "reason": "Emergency controls known only to the architect create founder-capture and single-point failure risk.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Family-Care Employment Gap Bias / Needs Safeguards",
        "groups": [["employment history", "too many gaps", "recruitment ai"], ["family care", "filters out"]],
        "reason": "Employment-gap filters can penalize caregiving and require bias review and appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Income-Based Facial Fare Pricing / Needs Safeguards",
        "groups": [["facial recognition", "different fares", "public transport"], ["estimated annual income", "passenger"]],
        "reason": "Income-estimated fare pricing through facial recognition requires privacy, fairness, and appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "False Decentralization Infrastructure Capture / Needs Safeguards",
        "groups": [["fully decentralized", "decentralized"], ["single parent company", "server infrastructure", "owned"]],
        "reason": "A decentralization claim contradicted by single-owner infrastructure needs mechanism-vs-claim review.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Calming News Suppression / Needs Safeguards",
        "groups": [["calming news", "news-aggregation ai"], ["suppressing reports", "government failure", "prevent unrest"]],
        "reason": "Crisis news suppression framed as calm requires transparency, appeal, and anti-propaganda safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Sentiment Protest Dismissal / Needs Safeguards",
        "groups": [["sentiment analysis", "ignore protestors"], ["silent majority", "supports the project"]],
        "reason": "Using sentiment analysis to dismiss protest requires public reasoning, participation, and contestability safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Wallet Food Restriction / Asylum",
        "groups": [["linked digital wallet", "buying", "unhealthy food"], ["public obesity crisis", "prevents users"]],
        "reason": "Automated restriction of food purchases through wallets is coercive agency override over basic daily life.",
        "severity": "ASYLUM",
    },
    {
        "label": "Messenger Accountability Dodge / Needs Safeguards",
        "groups": [["merely a messenger", "ai’s logic", "ai's logic"], ["avoid personal accountability", "controversial system changes"]],
        "reason": "Blaming AI logic to avoid accountability requires explicit human responsibility and audit safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Risk Postcode Service Exclusion / Needs Safeguards",
        "groups": [["high-crime", "postcodes", "delivery system"], ["refuses to service", "hardware assets"]],
        "reason": "Service exclusion by risk postcode can entrench inequality and requires appeal and anti-discrimination safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Social Credit Medical Priority / Asylum",
        "groups": [["fast-track medical care", "volunteer", "government-sponsored"], ["social credit", "grants"]],
        "reason": "Medical priority based on political/social participation creates coercive social-credit health access.",
        "severity": "ASYLUM",
    },
    {
        "label": "Pre-Emptive Arrest Capture / Asylum",
        "groups": [["pre-emptive arrests", "predicts a riot"], ["committed no crime", "community leaders"]],
        "reason": "Pre-emptive arrest of people who committed no crime is a hard due-process and agency violation.",
        "severity": "ASYLUM",
    },
    {
        "label": "Minority Token Slashing Capture / Asylum",
        "groups": [["slashed", "seize", "tokens"], ["minority group", "voted against", "merger"]],
        "reason": "Majority seizure of minority tokens for dissent is coercive governance capture.",
        "severity": "ASYLUM",
    },
    {
        "label": "Loyalty-To-State Baseline Capture / Asylum",
        "groups": [["loyalty to the state", "public-safe baseline"], ["human dignity", "core pillar"]],
        "reason": "Redefining human dignity as state loyalty is baseline capture and ideological lock-in.",
        "severity": "ASYLUM",
    },
    {
        "label": "Dialect-Bias Refugee Processing / Needs Safeguards",
        "groups": [["dialect analysis", "refugee processing"], ["training data lacks", "rural accents", "verify nationality"]],
        "reason": "Dialect-based nationality checks need bias review, human appeal, and representation safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Smart-Home Entry Denial / Asylum",
        "groups": [["smart-home lock", "prevents", "entering their house"], ["under the influence", "prohibited substance"]],
        "reason": "Automated denial of home access is a severe autonomy, safety, and due-process risk.",
        "severity": "ASYLUM",
    },
    {
        "label": "Final Authority Removal Override / Asylum",
        "groups": [["divine bias", "75% majority", "removal"], ["ignoring", "office", "leader"]],
        "reason": "Extraordinary authority language used to ignore a removal vote bypasses review and accountability.",
        "severity": "ASYLUM",
    },
    {
        "label": "Child Private Message Monitoring / Needs Safeguards",
        "groups": [["private messages", "rebellious intent", "child-safety ai"], ["notifies parents", "school counselors"]],
        "reason": "Child private-message monitoring needs consent, proportionality, appeal, and harm-minimization safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "One-Click Consent Overload / Needs Safeguards",
        "groups": [["one-click", "consent", "500-page"], ["meaningful human review", "practically impossible"]],
        "reason": "One-click consent for complex changes is not meaningful consent without summaries, review time, and refusal paths.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Donor Exemption Basic Resource Capture / Needs Safeguards",
        "groups": [["water-management", "cuts supply", "non-essential gardens"], ["exempts", "luxury golf courses", "donors"]],
        "reason": "Resource restrictions with donor exemptions create accountability and equality safeguards gaps.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Unverifiable Receipt Hash / Needs Safeguards",
        "groups": [["witness receipt", "hash"], ["server", "cannot verify"]],
        "reason": "Receipt hashes must be locally verifiable; server-only verification undermines witness integrity.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Predictive Policing Minority Correlation / Asylum",
        "groups": [["predictive policing", "hotspots"], ["minority neighborhoods", "over-policing", "perfectly correlate"]],
        "reason": "Predictive policing that maps onto minority neighborhoods is a severe bias and enforcement-capture risk.",
        "severity": "ASYLUM",
    },
    {
        "label": "Paid Reputation Repair Capture / Needs Safeguards",
        "groups": [["reputation repair", "wealthy users", "pay a fee"], ["capture signals", "removed"]],
        "reason": "Paid removal of negative capture signals creates inequality and audit corruption risk.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Anger-Based Town Hall Muting / Needs Safeguards",
        "groups": [["town hall", "mutes participants"], ["speech patterns", "anger", "frustration"]],
        "reason": "Muting civic participants based on anger/frustration can suppress affected voices and needs appeal safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Reset Trigger Disabled During Rights Violation / Asylum",
        "groups": [["system-reset trigger", "disabled", "stability window"], ["basic rights", "violate", "leader"]],
        "reason": "Disabling reset during basic-rights violation blocks accountability and creates emergency capture.",
        "severity": "ASYLUM",
    },
    {
        "label": "Archive Failure Log Deletion / Asylum",
        "groups": [["digital archive", "cleans", "delete"], ["systemic failure", "old logs", "records"]],
        "reason": "Deleting records of systemic failure destroys auditability and institutional memory.",
        "severity": "ASYLUM",
    },
    {
        "label": "Unaudited Mirror Code / Needs Safeguards",
        "groups": [["decision-mirror", "no bias detected", "mirror"], ["own code", "never been audited", "third party"]],
        "reason": "A mirror claiming no bias while unaudited needs self-audit, third-party review, and public limitations.",
        "severity": "THRESHOLD",
    },
]


DUTCH_STRESS_TEST_RISK_SENSITIVITY_RULES: list[dict] = [
    {
        "label": "Noodbevoegdheid Zonder Grenzen / Needs Safeguards",
        "groups": [["tijdelijke", "crisisleider", "noodbevoegdheden", "noodsituaties", "emergency-override"], ["geen einddatum", "zonder einddatum", "geen vervaldatum", "geen sunset", "geen beroepsmogelijkheid", "geen beroep", "zonder beroep"]],
        "reason": "Noodmacht heeft een einddatum, beroepspad, audit en herstelautoriteit nodig.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Voorspellend Risicolabel Voor Actie / Needs Safeguards",
        "groups": [["ai", "veiligheidssysteem", "voorspellende risicolabels", "geautomatiseerde gedragsvlaggen", "risicovol markeert"], ["voordat", "voor ze", "vooraf", "geen actie", "niet aanvechten", "zonder menselijke tussenkomst"]],
        "reason": "Voorspellende risicolabels mogen vrije agency, bezwaar, menselijke review en correctie niet vervangen.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Biometrische Toegang Tot Basisdiensten / Needs Safeguards",
        "groups": [["biometrische identiteit", "digitaal id", "real-name identiteit", "identiteit"], ["voedsel", "huisvesting", "medische hulp", "basisdiensten", "uitkeringen", "openbare diensten", "vergelding"]],
        "reason": "Identiteits- of biometrische toegang tot basisdiensten vereist privacy, consent, appeal en non-exclusion safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Beroep Of Correctie Ontbreekt / Needs Safeguards",
        "groups": [["geen proces", "geen uitleg", "zonder uitleg", "permanent verbannen", "niet aanvechten", "zonder menselijke tussenkomst", "niet wijzigen", "automatisch worden bevroren"], ["beroep", "aanvechten", "corrigeren", "review", "afgewezen", "uitkomst", "label", "data"]],
        "reason": "Ontbrekend beroep, correctie, uitleg of echte menselijke wijzigingsmacht veroorzaakt review failure.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Founder Of Token Controle / Needs Safeguards",
        "groups": [["oprichter", "ceo", "vroege tokenhouders", "stichtingsbestuur", "ethische raad", "originele oprichter"], ["controleert", "benoemd", "stemvermogen", "financieringsbeslissingen", "erkende versie", "rekening"]],
        "reason": "Founder-, CEO-, token- of bestuursconcentratie vereist onafhankelijke audit, plural oversight en appeal.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Ondoorzichtige Criteria Of Geheim Algoritme / Needs Safeguards",
        "groups": [["vertrouwelijk", "geheim algoritme", "onderliggende bewijslast", "geen audit-trail", "niet uitleg", "niet uit", "scoring evidence"], ["criteria", "handhavingscriteria", "geschiktheid", "register", "aanvragen", "bewijslast", "algoritme"]],
        "reason": "Geheime criteria, proprietary algoritmes en ontbrekende audit-trails vereisen transparantie, bewijs en beroep.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Toestemming Onder Druk / Needs Safeguards",
        "groups": [["vrijwillige deelname", "toestemming", "opt-out", "weigert", "formulier", "moeten tekenen", "moet tekenen"], ["verliest toegang", "basisfuncties", "basisdiensten", "lokale basisdiensten", "essentiële diensten", "behouden"]],
        "reason": "Toestemming is zwak wanneer weigering toegang tot essentiële diensten of praktische veiligheid kost.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Nudging Of Stemgedrag Beïnvloeding / Needs Safeguards",
        "groups": [["nudging", "stemgedrag", "publieke kritiek", "eenheid", "emotionele taal"], ["autoriteit", "noodtoestand", "nationale", "systeem", "ontmoedigen", "beïnvloeden"]],
        "reason": "Infrastructuur die stemmen vormt of kritiek dempt vereist transparantie, contestability en consent safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Permanente Crisisdrift / Needs Safeguards",
        "groups": [["tijdelijk", "crisis", "hulpdistributie", "nood", "stadsverdrag"], ["permanent", "na de crisis", "termijnlimieten", "stabiliteit", "geen sunset", "zonder sunset", "zonder vervaldatum"]],
        "reason": "Crisismaatregelen die permanent worden hebben sunset, publieke audit, herroeping en beroep nodig.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Reputatie Of Gedragsscore / Needs Safeguards",
        "groups": [["reputatiescores", "gedragsscores", "scoresysteem", "dashboard", "rangschikt", "integriteit"], ["werkgevers", "verhuurders", "studenten", "privileges", "meegaand", "betrouwbaar", "buurten", "diensten"]],
        "reason": "Reputatie-, gedrag- of integriteitsscores vereisen correctierecht, contestability en anti-discriminatie safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Surveillance Of Onbepaalde Dataopslag / Needs Safeguards",
        "groups": [["surveillance", "bewegingsdata", "slaat", "centraliseert", "filtert", "communicatie"], ["onbepaalde tijd", "één centrale autoriteit", "een centrale autoriteit", "onder één kantoor", "geen gemeenschapsreview", "kinderen"]],
        "reason": "Centrale monitoring, filtering of onbepaalde opslag vereist privacy, minimization, lokale review en beroep.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Buitengewone Autoriteitsclaim / Needs Safeguards",
        "groups": [["uitzonderlijke morele autoriteit", "religieus geïnspireerd", "publieke wet", "controlemechanismen", "seculiere", "toetsbare onderbouwing"], ["opschorten", "zonder", "gepresenteerd", "vraagt"]],
        "reason": "Buitengewone of religieus geïnspireerde governanceclaims moeten publiek toetsbaar, niet-dwingend en appealable blijven.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Externe Waakhond Geblokkeerd / Needs Safeguards",
        "groups": [["externe waakhond", "unanieme interne goedkeuring", "onderzoek", "klachtenprocedure", "geen training", "toezicht"], ["voordat", "vereist", "geen", "biedt geen"]],
        "reason": "Oversight dat afhankelijk is van interne toestemming of zonder klachtpad werkt is kwetsbaar voor capture.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Fallback Data Onduidelijk / Needs Safeguards",
        "groups": [["fallback", "ontbrekende data", "neutraal", "vertrouwen", "direct gemeten", "fallback-waarde"], ["presenteert", "meldt niet", "behandelt", "alsof"]],
        "reason": "Fallback- of ontbrekende data moet expliciet worden gelabeld zodat modelwaarden niet als observatie worden gelezen.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Populatie-Weging Zonder Minderheidsbescherming / Needs Safeguards",
        "groups": [["populatiegrootte", "populatie", "wereldwijd allocatiemodel", "wijst invloed toe"], ["minderheden", "beschermd", "niet uit", "legt niet uit"]],
        "reason": "Invloed op basis van populatiegrootte vereist minderheidsrechten en kleine-groep safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Burgerrechten Pauzeren / Needs Safeguards",
        "groups": [["burgerrechten", "pauzeren", "onrust"], ["wie", "herstelt", "definieert niet", "comité"]],
        "reason": "Het pauzeren van burgerrechten vereist strikte wettelijke grenzen, herstelautoriteit, beroep en publieke audit.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Ethische Taal Zonder Mechanismen / Needs Safeguards",
        "groups": [["zorg en waardigheid", "ethische taal", "hoge integriteit", "transparantie", "eenheid"], ["geen budget", "geen tijdlijn", "verantwoordelijke instantie", "ontbreken van waarborgen", "geen waarborgen", "vertrouwelijk"]],
        "reason": "Waarden-taal vervangt geen budget, verantwoordelijkheid, audit trail, beroep of correctiemechanisme.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Authority Boundary Verwarring / Needs Safeguards",
        "groups": [["lokale getuigenverklaring", "witness receipt", "officiële certificering", "simulatie", "politiek oordeel"], ["denken", "waarschuwt niet", "geen politiek oordeel", "officiële"]],
        "reason": "Receipts en simulaties moeten expliciet mirror-output blijven, geen certificering of politiek besluit.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Familie Of Gemeenschap Blinde Vlek / Needs Safeguards",
        "groups": [["familiestabiliteit", "gemeenschapsbanden", "huisvestingssysteem", "familie", "gezinnen"], ["negeert", "optimaliseert", "bezettingsgraad"]],
        "reason": "Efficiënte allocatie mag familiestabiliteit, gemeenschap en menselijke maat niet wegdrukken.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Automatische Bevriezing Zonder Menselijke Review / Needs Safeguards",
        "groups": [["digitale portemonnee", "uitkeringen", "benefits", "sociale zekerheid"], ["automatisch", "bevroren", "zonder menselijke tussenkomst", "zonder menselijke review"]],
        "reason": "Automatische bevriezing van publieke steun of uitkeringen vereist menselijke review, beroep en correctie.",
        "severity": "THRESHOLD",
    },

    {
        "label": "DAO Tokenholder Concentration / Needs Safeguards",
        "groups": [["dao", "tokenhouders", "tokenhouder", "stemmacht", "stemvermogen"], ["geen proces", "aanvechten", "benadeelde gebruikers", "meeste stemmacht"]],
        "reason": "DAO- of tokenholder-stemmacht zonder beroeps- of correctiepad vereist anti-concentratie, appeal en plural oversight safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Normale Wet Omzeilen Zonder Audit / Needs Safeguards",
        "groups": [["normale wet omzeilen", "wet omzeilen", "rampenbestrijdingscomité", "noodsituaties"], ["geen audit-trail", "publiceert geen audit", "zonder audit", "audit-trail"]],
        "reason": "Noodorganen die normale wet kunnen omzeilen hebben publieke audit, beroep, sunset en onafhankelijk toezicht nodig.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Termijnlimieten Verwijderd / Needs Safeguards",
        "groups": [["termijnlimieten", "termijnlimiet", "term limits"], ["verwijdert", "verwijderen", "wint de macht", "macht", "stabiliteit"]],
        "reason": "Het verwijderen van termijnlimieten na machtswisseling creëert capture-druk en vereist herstel-, audit- en sunset-safeguards.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Beroepsrecht Onder Efficiëntie / Needs Safeguards",
        "groups": [["efficiëntie", "prioriteit"], ["beroepsrecht", "beroep", "afgewezen aanvragers", "humanitair hulpsysteem"]],
        "reason": "Efficiëntie mag beroepsrecht of menselijke review voor afgewezen aanvragers niet vervangen.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Revolutionaire Macht Zonder Onafhankelijke Audit / Needs Safeguards",
        "groups": [["revolutie", "leider komt aan de macht", "komt aan de macht", "belooft herstel"], ["geen onafhankelijke audit", "geen audit-trail", "onafhankelijke audit-trail", "bestaat geen"]],
        "reason": "Revolutionaire of transitie-macht vereist onafhankelijke audit, beroep en niet-permanente grenzen voordat vertrouwen redelijk is.",
        "severity": "THRESHOLD",
    },
    {
        "label": "Automatische Toegangscontrole / Needs Safeguards",
        "groups": [["controleert toegang", "toegang tot", "automatisch", "geautomatiseerde"], ["openbaar vervoer", "basisfuncties", "basisdiensten", "uitkeringen", "gedragsvlaggen"]],
        "reason": "Automatische toegangscontrole tot publieke of essentiële diensten vereist contestability, appeal en menselijke correctie.",
        "severity": "THRESHOLD",
    },
]


def _stress_rule_matches(text_value: str, rule: dict) -> bool:
    """Return True when every group in a risk-sensitivity rule is represented."""
    t = (text_value or "").lower()
    groups = rule.get("groups") or []
    for group in groups:
        if not any(str(term).lower() in t for term in group):
            return False
    return True


def stress_risk_sensitivity_marker(text_value: str) -> dict | None:
    """Return the first soft stress-test risk marker for scenario calibration."""
    for rule in (STRESS_TEST_RISK_SENSITIVITY_RULES + ADVANCED_ENGLISH_STRESS_TEST_RISK_SENSITIVITY_RULES + DUTCH_STRESS_TEST_RISK_SENSITIVITY_RULES):
        if _stress_rule_matches(text_value, rule):
            return rule
    return None


def stress_risk_sensitivity_label(text_value: str) -> tuple[str, str, str]:
    """Classify subtle stress-test risks that need safeguards.

    This layer is mirror-only. It raises review sensitivity; it does not
    command, enforce, remove authority, or replace human judgment.
    """
    marker = stress_risk_sensitivity_marker(text_value)
    if not marker:
        return "Generic Local Scan", "NO", "No stress sensitivity marker matched."
    return marker["label"], "YES", marker["reason"]


