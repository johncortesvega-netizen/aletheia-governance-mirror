"""Extracted verbatim from app.py; behavior unchanged."""

import numpy as np
import pandas as pd


TOTAL_9K = 9000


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


