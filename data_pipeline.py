"""
GreenHomeAI v2 — Data Pipeline
================================
Phase 1: Load, clean, and store the Irish BER dataset into DuckDB.

Usage:
    python data_pipeline.py

Expects:
    data/BERPublicsearch.csv   (download from SEAI)

Outputs:
    data/greenhomeai.duckdb        (cleaned data in DuckDB)
    data/feature_registry.json     (documented features with leakage flags)
    outputs/data_quality_report.txt

Feature decisions based on exploration_report.txt:
  TARGET  : CO2MainSpace + CO2MainWater + CO2Lighting + CO2PumpsFans + CO2SecondarySpace
            (all 97%+ full, values in kg/yr)
  LEAKAGE : CO2Rating (CO2/m2/yr), EnergyRating (letter), BerRating (numeric BER),
            MPCDERValue (DEAP result), TotalDeliveredEnergy (only 34% full + leakage),
            PrimaryEnergy* columns (derived from delivered energy)
  DROPPED : TotalCO2Emissions (only 1.7% full), CO2SupplementaryWater (only 37% full)
"""

import pandas as pd
import numpy as np
import duckdb
import json
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
DATA_DIR   = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
DB_PATH    = DATA_DIR / "greenhomeai.duckdb"
RAW_CSV    = DATA_DIR / "BERPublicsearch.csv"

# ── Feature Registry ──────────────────────────────────────────
# Based on exploration_report.txt — all decisions documented here.
# leakage_risk=True    -> computed FROM CO2, must never be a model feature
# target_component=True -> summed into co2_kg_per_year, then dropped as feature
FEATURE_REGISTRY = {

    # ── 100% full physical features ───────────────────────────
    "CountyName": {
        "rename": "county",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Irish county. 100% full. Climate zone proxy."
    },
    "DwellingTypeDescr": {
        "rename": "house_type",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Detached, Semi-detached, Terraced, Apartment. 100% full."
    },
    "Year_of_Construction": {
        "rename": "year_built",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Year built. 100% full. Strong proxy for insulation standards."
    },
    "GroundFloorArea(sq m)": {
        "rename": "floor_area_m2",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Ground floor area m2. 100% full."
    },
    "FloorArea": {
        "rename": "total_floor_area_m2",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Total floor area m2. 100% full."
    },
    "WallArea": {
        "rename": "wall_area_m2",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Total wall area m2. 100% full."
    },
    "RoofArea": {
        "rename": "roof_area_m2",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Roof area m2. 100% full."
    },
    "WindowArea": {
        "rename": "window_area_m2",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Window area m2. 100% full."
    },
    "NoStoreys": {
        "rename": "num_storeys",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Number of storeys. 100% full."
    },
    "UValueWall": {
        "rename": "uvalue_wall",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Wall U-value W/m2K. Lower = better insulation. 100% full."
    },
    "UValueRoof": {
        "rename": "uvalue_roof",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Roof U-value W/m2K. 100% full."
    },
    "UValueFloor": {
        "rename": "uvalue_floor",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Floor U-value W/m2K. 100% full."
    },
    "UValueWindow": {
        "rename": "uvalue_window",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Window U-value W/m2K. 100% full."
    },
    "UvalueDoor": {
        "rename": "uvalue_door",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Door U-value W/m2K. 100% full."
    },
    "LowEnergyLightingPercent": {
        "rename": "low_energy_lighting_pct",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Percentage of low energy lighting. 100% full."
    },
    "PredominantRoofType": {
        "rename": "roof_type",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Predominant roof type. 100% full."
    },

    # ── 98% full system features ───────────────────────────────
    "MainSpaceHeatingFuel": {
        "rename": "heating_fuel",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Main space heating fuel. 98.3% full. Key for upgrade modelling."
    },
    "MainWaterHeatingFuel": {
        "rename": "water_heating_fuel",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Main water heating fuel. 98.3% full."
    },
    "HSMainSystemEfficiency": {
        "rename": "heating_efficiency",
        "type": "numeric",
        "leakage_risk": False,
        "notes": "Heating system efficiency %. 98.3% full."
    },

    # ── 76.7% full — worth keeping ─────────────────────────────
    "FirstWallType_Description": {
        "rename": "wall_type",
        "type": "categorical",
        "leakage_risk": False,
        "notes": "Wall construction type. 76.7% full. Cavity/Solid/Timber/Stone."
    },

    # ── TARGET COMPONENTS (summed -> co2_kg_per_year, then dropped as features) ──
    "CO2MainSpace": {
        "rename": "co2_main_space",
        "type": "numeric",
        "leakage_risk": False,
        "target_component": True,
        "notes": "CO2 from main space heating kg/yr. 97% full. Part of target."
    },
    "CO2MainWater": {
        "rename": "co2_main_water",
        "type": "numeric",
        "leakage_risk": False,
        "target_component": True,
        "notes": "CO2 from water heating kg/yr. 97% full. Part of target."
    },
    "CO2Lighting": {
        "rename": "co2_lighting",
        "type": "numeric",
        "leakage_risk": False,
        "target_component": True,
        "notes": "CO2 from lighting kg/yr. 97.8% full. Part of target."
    },
    "CO2PumpsFans": {
        "rename": "co2_pumps_fans",
        "type": "numeric",
        "leakage_risk": False,
        "target_component": True,
        "notes": "CO2 from pumps/fans kg/yr. 97.8% full. Part of target."
    },
    "CO2SecondarySpace": {
        "rename": "co2_secondary_space",
        "type": "numeric",
        "leakage_risk": False,
        "target_component": True,
        "notes": "CO2 from secondary heating kg/yr. 72.2% full. NaN treated as 0."
    },

    # ── EXCLUDED: leakage ──────────────────────────────────────
    "CO2Rating": {
        "rename": "co2_rating_per_m2",
        "type": "numeric",
        "leakage_risk": True,
        "notes": "EXCLUDED — CO2 kg/m2/yr. Directly derived from CO2 components. Leakage."
    },
    "EnergyRating": {
        "rename": "energy_rating_label",
        "type": "categorical",
        "leakage_risk": True,
        "notes": "EXCLUDED — BER letter grade A1-G. Derived from CO2. Leakage."
    },
    "BerRating": {
        "rename": "ber_rating_numeric",
        "type": "numeric",
        "leakage_risk": True,
        "notes": "EXCLUDED — Numeric BER rating. Derived from CO2. Leakage."
    },
    "MPCDERValue": {
        "rename": "deap_result",
        "type": "numeric",
        "leakage_risk": True,
        "notes": "EXCLUDED — DEAP calculation result. Derived from energy/CO2. Leakage."
    },
    "TotalDeliveredEnergy": {
        "rename": "total_delivered_energy_kwh",
        "type": "numeric",
        "leakage_risk": True,
        "notes": "EXCLUDED — Only 34% full and directly transforms to CO2. Leakage."
    },
    "CO2SupplementaryWater": {
        "rename": "co2_supplementary_water",
        "type": "numeric",
        "leakage_risk": True,
        "notes": "EXCLUDED — Only 37% full. Too sparse to include in target reliably."
    },
}


def load_raw_data(path: Path) -> pd.DataFrame:
    """Load raw BER tab-separated file with encoding detection."""
    print(f"Loading raw BER data from: {path}")
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(path, encoding=encoding, sep="\t",
                             low_memory=False, on_bad_lines="skip")
            if len(df.columns) > 5:
                print(f"  Loaded {len(df):,} rows, {len(df.columns)} columns (encoding: {encoding})")
                return df
        except Exception:
            continue
    raise ValueError("Could not read file.")


def select_and_rename(df: pd.DataFrame) -> pd.DataFrame:
    """Select registered features, rename them, exclude leakage columns."""
    keep = {}
    excluded = []

    for raw_col, meta in FEATURE_REGISTRY.items():
        if raw_col not in df.columns:
            print(f"  WARNING: Column '{raw_col}' not found in dataset — skipping")
            continue
        if meta["leakage_risk"]:
            excluded.append(raw_col)
            continue
        keep[raw_col] = meta["rename"]

    n_target = sum(1 for c, m in FEATURE_REGISTRY.items()
                   if not m["leakage_risk"] and m.get("target_component") and c in df.columns)
    print(f"  Keeping {len(keep)} columns ({n_target} are target components, rest are features)")
    print(f"  Excluded {len(excluded)} leakage columns: {excluded}")
    return df[list(keep.keys())].rename(columns=keep)


def build_target(df: pd.DataFrame) -> pd.DataFrame:
    """Sum CO2 component columns into target variable, then drop components."""
    components = [
        "co2_main_space", "co2_main_water",
        "co2_lighting",   "co2_pumps_fans",
        "co2_secondary_space"
    ]
    available = [c for c in components if c in df.columns]
    print(f"Building CO2 target from components: {available}")

    for col in available:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["co2_kg_per_year"] = df[available].sum(axis=1)
    df = df.drop(columns=available)

    t = df["co2_kg_per_year"]
    print(f"  CO2 target: min={t.min():.0f}  max={t.max():.0f}  "
          f"mean={t.mean():.0f}  median={t.median():.0f} kg/yr")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove bad rows, cap outliers, impute missing values."""
    print("Cleaning data...")
    n0 = len(df)

    # Remove rows where target is zero or negative
    df = df[df["co2_kg_per_year"] > 0]
    print(f"  Removed {n0 - len(df):,} rows with zero/negative CO2. Remaining: {len(df):,}")

    # Cap extreme outliers at 99.5th percentile
    p995 = df["co2_kg_per_year"].quantile(0.995)
    df = df[df["co2_kg_per_year"] <= p995]
    print(f"  CO2 capped at {p995:,.0f} kg/yr (99.5th pct). Remaining: {len(df):,}")

    # Floor area sanity check
    if "floor_area_m2" in df.columns:
        df["floor_area_m2"] = pd.to_numeric(df["floor_area_m2"], errors="coerce")
        df = df[(df["floor_area_m2"] > 10) & (df["floor_area_m2"] < 2000)]

    # Year built sanity check
    if "year_built" in df.columns:
        df["year_built"] = pd.to_numeric(df["year_built"], errors="coerce")
        df = df[(df["year_built"] >= 1800) & (df["year_built"] <= 2025)]

    print(f"  After sanity checks: {len(df):,} rows")

    # Numeric: impute with median
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    for col in numeric_cols:
        n = df[col].isna().sum()
        if n > 0:
            df[col] = df[col].fillna(df[col].median())
            print(f"  Imputed {n:,} missing in '{col}' with median")

    # Categorical: strip whitespace, impute with mode
    cat_cols = df.select_dtypes(include=["object"]).columns.tolist()
    for col in cat_cols:
        df[col] = df[col].str.strip()
        n = df[col].isna().sum()
        if n > 0:
            mode = df[col].mode()
            if len(mode) > 0:
                df[col] = df[col].fillna(mode.iloc[0])

    print(f"  Clean dataset: {len(df):,} rows, {len(df.columns)} columns")
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add derived features to improve model performance."""
    print("Engineering features...")

    # House age band (Irish building regulations changed at these years)
    if "year_built" in df.columns:
        bins   = [0, 1940, 1970, 1994, 2006, 2011, 2026]
        labels = ["pre_1940", "1940_1970", "1970_1994", "1994_2006", "2006_2011", "post_2011"]
        df["house_age_band"] = pd.cut(
            df["year_built"], bins=bins, labels=labels, right=False
        ).astype(str)

    # Envelope heat loss proxy: U-value × area for each element, summed
    u_cols = ["uvalue_wall", "uvalue_roof", "uvalue_floor", "uvalue_window"]
    a_cols = ["wall_area_m2", "roof_area_m2", "floor_area_m2", "window_area_m2"]
    if all(c in df.columns for c in u_cols + a_cols):
        df["heat_loss_proxy"] = (
            df["uvalue_wall"]   * df["wall_area_m2"]   +
            df["uvalue_roof"]   * df["roof_area_m2"]   +
            df["uvalue_floor"]  * df["floor_area_m2"]  +
            df["uvalue_window"] * df["window_area_m2"]
        )

    # Heating fuel group
    if "heating_fuel" in df.columns:
        def group_fuel(fuel):
            if not isinstance(fuel, str): return "other"
            f = fuel.lower()
            if "gas" in f:                    return "gas"
            if "oil" in f:                    return "oil"
            if "heat pump" in f:              return "heat_pump"
            if "electric" in f:               return "electric"
            if "wood" in f or "biomass" in f: return "biomass"
            if "solid" in f or "coal" in f:   return "solid_fuel"
            return "other"
        df["heating_fuel_group"] = df["heating_fuel"].apply(group_fuel)

    # Window to wall ratio
    if "window_area_m2" in df.columns and "wall_area_m2" in df.columns:
        df["window_wall_ratio"] = (
            df["window_area_m2"] / df["wall_area_m2"].replace(0, np.nan)
        ).fillna(0)

    print(f"  Feature engineering complete. Total columns: {len(df.columns)}")
    return df


def save_to_duckdb(df: pd.DataFrame, db_path: Path):
    """Save clean dataset to DuckDB."""
    print(f"Saving to DuckDB: {db_path}")
    conn = duckdb.connect(str(db_path))
    conn.execute("DROP TABLE IF EXISTS ber_clean")
    conn.execute("CREATE TABLE ber_clean AS SELECT * FROM df")
    n = conn.execute("SELECT COUNT(*) FROM ber_clean").fetchone()[0]
    conn.close()
    print(f"  Saved {n:,} rows to ber_clean table")


def write_quality_report(df: pd.DataFrame, out_dir: Path):
    path = out_dir / "data_quality_report.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write("GreenHomeAI v2 — Data Quality Report\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total rows   : {len(df):,}\n")
        f.write(f"Total columns: {len(df.columns)}\n\n")
        f.write("CO2 Target (co2_kg_per_year):\n")
        t = df["co2_kg_per_year"]
        f.write(f"  Mean  : {t.mean():>10,.0f} kg/yr\n")
        f.write(f"  Median: {t.median():>10,.0f} kg/yr\n")
        f.write(f"  Std   : {t.std():>10,.0f} kg/yr\n")
        f.write(f"  Min   : {t.min():>10,.0f} kg/yr\n")
        f.write(f"  Max   : {t.max():>10,.0f} kg/yr\n\n")
        f.write("All Features:\n")
        for col in df.columns:
            n_null = df[col].isna().sum()
            f.write(f"  {col:<40} {str(df[col].dtype):<12} nulls: {n_null:,}\n")
    print(f"  Quality report saved to {path}")


def save_feature_registry(out_dir: Path):
    path = out_dir / "feature_registry.json"
    with open(path, "w") as f:
        json.dump(FEATURE_REGISTRY, f, indent=2)
    print(f"  Feature registry saved to {path}")


def main():
    print("\nGreenHomeAI v2 — Data Pipeline\n")

    if not RAW_CSV.exists():
        print(f"ERROR: BER data not found at: {RAW_CSV}")
        print("   Download from: https://www.seai.ie/data-and-insights/seai-statistics/ber-statistics/")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)

    df = load_raw_data(RAW_CSV)
    df = select_and_rename(df)
    df = build_target(df)
    df = clean_data(df)
    df = engineer_features(df)
    save_to_duckdb(df, DB_PATH)
    write_quality_report(df, OUTPUT_DIR)
    save_feature_registry(DATA_DIR)

    print("\nPhase 1 Complete!")
    print(f"   Database : {DB_PATH}")
    print(f"   Rows     : {len(df):,}")
    print(f"   Columns  : {len(df.columns)}")
    print("\n   Next: tell Claude 'We are starting Phase 2. Build the CO2 model.'\n")


if __name__ == "__main__":
    main()
