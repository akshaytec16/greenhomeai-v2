"""
GreenHomeAI v2 — Dataset Explorer
===================================
Run this BEFORE the data pipeline.
It analyses the raw BER dataset and produces a full report
so we know exactly what columns exist, what's usable, and what to drop.

Usage:
    python explore_data.py

Outputs:
    outputs/exploration_report.txt   — full column-by-column analysis
"""

import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR   = Path(__file__).parent
DATA_DIR   = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
RAW_CSV    = DATA_DIR / "BERPublicsearch.csv"

OUTPUT_DIR.mkdir(exist_ok=True)


def load(path):
    print(f"Loading {path} ...")
    for encoding in ["utf-8", "latin-1", "cp1252"]:
        try:
            df = pd.read_csv(path, encoding=encoding, sep="\t",
                             low_memory=False, on_bad_lines="skip")
            if len(df.columns) > 5:
                print(f"  ✅ {len(df):,} rows x {len(df.columns)} columns  (encoding: {encoding})")
                return df
        except Exception:
            continue
    raise ValueError("Could not load file.")


def analyse(df):
    lines = []
    lines.append("GreenHomeAI v2 — BER Dataset Exploration Report")
    lines.append("=" * 60)
    lines.append(f"Total rows   : {len(df):,}")
    lines.append(f"Total columns: {len(df.columns)}")
    lines.append("")

    # ── CO2-related columns ──────────────────────────────────
    co2_cols = [c for c in df.columns if "co2" in c.lower() or "emission" in c.lower()]
    lines.append("── CO2 / Emissions Columns ──────────────────────────────")
    for col in co2_cols:
        series = pd.to_numeric(df[col], errors="coerce")
        nulls  = series.isna().sum()
        pct    = 100 * nulls / len(df)
        if nulls < len(df):
            lines.append(f"  {col}")
            lines.append(f"    non-null: {len(df)-nulls:,}  ({100-pct:.1f}%)")
            lines.append(f"    min={series.min():.2f}  max={series.max():.2f}  mean={series.mean():.2f}")
        else:
            lines.append(f"  {col}  — ALL NULL")
    lines.append("")

    # ── Energy columns ───────────────────────────────────────
    energy_cols = [c for c in df.columns if "energy" in c.lower() or "delivered" in c.lower()]
    lines.append("── Energy Columns ───────────────────────────────────────")
    for col in energy_cols:
        series = pd.to_numeric(df[col], errors="coerce")
        nulls  = series.isna().sum()
        pct    = 100 * nulls / len(df)
        lines.append(f"  {col}  —  {len(df)-nulls:,} non-null ({100-pct:.1f}%)")
    lines.append("")

    # ── All columns summary ──────────────────────────────────
    lines.append("── All Columns: Null % and Sample Values ────────────────")
    for col in df.columns:
        nulls = df[col].isna().sum()
        pct   = 100 * nulls / len(df)
        sample = df[col].dropna().head(3).tolist()
        lines.append(f"  [{100-pct:5.1f}% full]  {col}")
        lines.append(f"            sample: {sample}")
    lines.append("")

    # ── High-null columns (>50% missing) ────────────────────
    lines.append("── Columns with >50% missing data (candidates to drop) ──")
    for col in df.columns:
        nulls = df[col].isna().sum()
        pct   = 100 * nulls / len(df)
        if pct > 50:
            lines.append(f"  {col}  —  {pct:.1f}% null")
    lines.append("")

    # ── Categorical columns ──────────────────────────────────
    lines.append("── Categorical Columns: Value Counts ────────────────────")
    cat_cols = df.select_dtypes(include="object").columns.tolist()
    for col in cat_cols:
        nulls  = df[col].isna().sum()
        pct    = 100 * nulls / len(df)
        n_unique = df[col].nunique()
        top5   = df[col].value_counts().head(5).to_dict()
        lines.append(f"  {col}  ({100-pct:.1f}% full, {n_unique} unique values)")
        for val, cnt in top5.items():
            lines.append(f"    {str(val)[:50]:<52} {cnt:>8,}")
    lines.append("")

    return "\n".join(lines)


def main():
    df = load(RAW_CSV)
    print("Analysing columns...")
    report = analyse(df)

    report_path = OUTPUT_DIR / "exploration_report.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\n✅ Report saved to: {report_path}")
    print("   Open that file and share it here — then we decide what to keep.\n")


if __name__ == "__main__":
    main()
