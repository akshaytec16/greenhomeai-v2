"""
GreenHomeAI v2 — Retrofit Optimiser
======================================
Phase 3: Given a house and a budget, find the combination of upgrades
         that maximises CO2 reduction using integer linear programming (PuLP).

Usage:
    python optimiser.py

How it works:
    This is a variant of the 0/1 Knapsack Problem:
    - Knapsack capacity = your budget in euros
    - Items = available upgrades
    - Item weight = net cost of each upgrade (after SEAI grant)
    - Item value = CO2 kg saved per year by that upgrade
    - Goal = maximise total CO2 saved within budget

    We use PuLP to solve this exactly with integer programming.
"""

import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List
from dataclasses import dataclass, field

import pulp
from grants_engine import UPGRADES, get_eligible_upgrades, apply_upgrade

BASE_DIR  = Path(__file__).parent
MODEL_DIR = BASE_DIR / "models"

def _load_model():
    model_path = MODEL_DIR / "co2_model.pkl"
    feat_path  = MODEL_DIR / "feature_columns.json"
    enc_path   = MODEL_DIR / "label_encoders.pkl"
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found at {model_path}. Run ml_engine.py first.")
    with open(model_path, "rb") as f:
        model = pickle.load(f)
    with open(feat_path, "r") as f:
        feature_cols = json.load(f)
    with open(enc_path, "rb") as f:
        label_encoders = pickle.load(f)
    return model, feature_cols, label_encoders

try:
    _MODEL, _FEATURE_COLS, _ENCODERS = _load_model()
    print("Model loaded successfully.")
except FileNotFoundError as e:
    print(f"WARNING: {e}")
    _MODEL = None
    _FEATURE_COLS = []
    _ENCODERS = {}


@dataclass
class UpgradeResult:
    upgrade_id:    str
    name:          str
    net_cost:      float
    gross_cost:    float
    grant_amount:  float
    co2_before:    float
    co2_after:     float
    co2_saved:     float
    co2_saved_pct: float
    description:   str


@dataclass
class RetrofitPlan:
    house_input:       Dict[str, Any]
    budget:            float
    co2_baseline:      float
    selected_upgrades: List[UpgradeResult] = field(default_factory=list)
    total_cost:        float = 0.0
    total_grant:       float = 0.0
    total_co2_saved:   float = 0.0
    co2_after_plan:    float = 0.0
    co2_reduction_pct: float = 0.0
    payback_years:     float = 0.0
    annual_saving_eur: float = 0.0


def predict_co2(house: Dict[str, Any]) -> float:
    if _MODEL is None:
        raise RuntimeError("Model not loaded. Run ml_engine.py first.")

    row = {col: house.get(col, 0) for col in _FEATURE_COLS}
    df  = pd.DataFrame([row])

    for col, encoder in _ENCODERS.items():
        if col in df.columns:
            val = str(df[col].iloc[0])
            if val in encoder.classes_:
                df[col] = encoder.transform([val])[0]
            else:
                df[col] = encoder.transform([encoder.classes_[0]])[0]

    # Recompute engineered features if U-values changed
    u_cols = ["uvalue_wall", "uvalue_roof", "uvalue_floor", "uvalue_window"]
    a_cols = ["wall_area_m2", "roof_area_m2", "floor_area_m2", "window_area_m2"]
    if all(c in house for c in u_cols + a_cols):
        hlp = (house["uvalue_wall"]   * house.get("wall_area_m2",   80) +
               house["uvalue_roof"]   * house.get("roof_area_m2",   50) +
               house["uvalue_floor"]  * house.get("floor_area_m2",  60) +
               house["uvalue_window"] * house.get("window_area_m2", 15))
        if "heat_loss_proxy" in df.columns:
            df["heat_loss_proxy"] = hlp
        if "window_wall_ratio" in df.columns:
            wall = house.get("wall_area_m2", 80)
            win  = house.get("window_area_m2", 15)
            df["window_wall_ratio"] = win / wall if wall > 0 else 0

    return max(float(_MODEL.predict(df)[0]), 0)


def _calculate_upgrade_saving(house, upgrade, baseline_co2):
    new_house = apply_upgrade(house, upgrade)
    new_co2   = predict_co2(new_house)
    saved     = max(baseline_co2 - new_co2, 0)
    pct       = (saved / baseline_co2 * 100) if baseline_co2 > 0 else 0
    # Support both dataclass and dict
    get = lambda u, k: getattr(u, k) if hasattr(u, k) else u[k]
    return UpgradeResult(
        upgrade_id    = get(upgrade, "id"),
        name          = get(upgrade, "name"),
        net_cost      = get(upgrade, "net_cost"),
        gross_cost    = get(upgrade, "gross_cost"),
        grant_amount  = get(upgrade, "grant_amount"),
        co2_before    = baseline_co2,
        co2_after     = new_co2,
        co2_saved     = saved,
        co2_saved_pct = pct,
        description   = get(upgrade, "description"),
    )


def optimise_retrofits(house: Dict[str, Any], budget: float) -> RetrofitPlan:
    baseline_co2 = predict_co2(house)
    plan = RetrofitPlan(house_input=house, budget=budget, co2_baseline=baseline_co2)

    eligible   = get_eligible_upgrades(house)
    candidates = []

    print(f"\n  Baseline CO2: {baseline_co2:,.0f} kg/yr")
    print(f"  Budget:       EUR {budget:,.0f}")
    print(f"  Evaluating {len(eligible)} eligible upgrades...")

    for upgrade in eligible:
        result = _calculate_upgrade_saving(house, upgrade, baseline_co2)
        if result.net_cost <= budget and result.co2_saved > 0:
            candidates.append(result)
            print(f"    {result.name:<35} saves {result.co2_saved:>6,.0f} kg  "
                  f"costs EUR {result.net_cost:>6,.0f}  ({result.co2_saved_pct:.1f}%)")

    if not candidates:
        print("  No affordable upgrades found within budget.")
        return plan

    print("\n  Running PuLP optimiser...")
    prob = pulp.LpProblem("RetrofitOptimiser", pulp.LpMaximize)
    x    = {c.upgrade_id: pulp.LpVariable(f"x_{c.upgrade_id}", cat="Binary")
            for c in candidates}

    # Objective: maximise CO2 saved
    prob += pulp.lpSum(c.co2_saved * x[c.upgrade_id] for c in candidates)

    # Constraint: stay within budget
    prob += pulp.lpSum(c.net_cost * x[c.upgrade_id] for c in candidates) <= budget

    # Only one wall insulation type
    wall_ids   = ["cavity_wall_insulation", "internal_wall_insulation", "external_wall_insulation"]
    wall_cands = [c for c in candidates if c.upgrade_id in wall_ids]
    if len(wall_cands) > 1:
        prob += pulp.lpSum(x[w.upgrade_id] for w in wall_cands) <= 1

    # Boiler OR heat pump — not both
    heat_ids   = ["condensing_boiler", "heat_pump_ashp"]
    heat_cands = [c for c in candidates if c.upgrade_id in heat_ids]
    if len(heat_cands) > 1:
        prob += pulp.lpSum(x[h.upgrade_id] for h in heat_cands) <= 1

    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    status = pulp.LpStatus[prob.status]
    print(f"  Solver status: {status}")

    if status != "Optimal":
        return plan

    selected = [c for c in candidates if pulp.value(x[c.upgrade_id]) > 0.5]

    # Run combined prediction after all upgrades applied together
    combined_house = house.copy()
    for s in selected:
        upgrade_obj = UPGRADES.get(s.upgrade_id)
        if upgrade_obj:
            combined_house = apply_upgrade(combined_house, upgrade_obj)
    combined_co2  = predict_co2(combined_house)
    total_saved   = max(baseline_co2 - combined_co2, 0)

    fuel = house.get("heating_fuel_group", "oil")
    rate = {"oil": 0.27, "gas": 0.22, "heat_pump": 0.15}.get(fuel, 0.20)
    annual_saving = total_saved * rate
    total_net     = sum(s.net_cost for s in selected)
    payback       = (total_net / annual_saving) if annual_saving > 0 else 999

    plan.selected_upgrades  = selected
    plan.total_cost         = total_net
    plan.total_grant        = sum(s.grant_amount for s in selected)
    plan.total_co2_saved    = total_saved
    plan.co2_after_plan     = combined_co2
    plan.co2_reduction_pct  = (total_saved / baseline_co2 * 100) if baseline_co2 > 0 else 0
    plan.annual_saving_eur  = annual_saving
    plan.payback_years      = payback
    return plan


def print_plan(plan: RetrofitPlan):
    print("\n" + "=" * 60)
    print("  GreenHomeAI - Personalised Retrofit Plan")
    print("=" * 60)
    print(f"  Budget:     EUR {plan.budget:>8,.0f}")
    print(f"  CO2 now:    {plan.co2_baseline:>8,.0f} kg/yr")
    if not plan.selected_upgrades:
        print("  No upgrades recommended within this budget.")
        return
    print(f"\n  Recommended Upgrades:")
    print(f"  {'Upgrade':<33} {'Gross':>7} {'Grant':>7} {'Net':>7} {'CO2 saved':>10}")
    print(f"  {'-'*33} {'------':>7} {'-----':>7} {'-----':>7} {'---------':>10}")
    for u in plan.selected_upgrades:
        print(f"  {u.name:<33} "
              f"EUR {u.gross_cost:>5,.0f} EUR {u.grant_amount:>5,.0f} "
              f"EUR {u.net_cost:>5,.0f} {u.co2_saved:>8,.0f} kg")
    print(f"\n  Total gross cost:    EUR {sum(u.gross_cost for u in plan.selected_upgrades):,.0f}")
    print(f"  Total SEAI grants:   EUR {plan.total_grant:,.0f}")
    print(f"  Total you pay:       EUR {plan.total_cost:,.0f}")
    print(f"  CO2 after upgrades:  {plan.co2_after_plan:,.0f} kg/yr")
    print(f"  CO2 saved:           {plan.total_co2_saved:,.0f} kg/yr ({plan.co2_reduction_pct:.1f}% reduction)")
    print(f"  Annual saving:       EUR {plan.annual_saving_eur:,.0f}/yr (estimated)")
    print(f"  Payback period:      {plan.payback_years:.1f} years")
    print("=" * 60)


def save_plan_json(plan: RetrofitPlan, path: Path):
    output = {
        "budget":            plan.budget,
        "co2_baseline_kg":   plan.co2_baseline,
        "co2_after_kg":      plan.co2_after_plan,
        "co2_saved_kg":      plan.total_co2_saved,
        "co2_reduction_pct": plan.co2_reduction_pct,
        "total_gross_cost":  sum(u.gross_cost for u in plan.selected_upgrades),
        "total_grant":       plan.total_grant,
        "total_net_cost":    plan.total_cost,
        "annual_saving_eur": plan.annual_saving_eur,
        "payback_years":     plan.payback_years,
        "upgrades": [{
            "id":            u.upgrade_id,
            "name":          u.name,
            "description":   u.description,
            "gross_cost":    u.gross_cost,
            "grant_amount":  u.grant_amount,
            "net_cost":      u.net_cost,
            "co2_saved_kg":  u.co2_saved,
            "co2_saved_pct": u.co2_saved_pct,
        } for u in plan.selected_upgrades]
    }
    with open(path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"  Plan saved to {path}")


def main():
    print("\nGreenHomeAI v2 - Phase 3: Retrofit Optimiser\n")

    # Test: 1975 semi-D in Cork, oil boiler, poor insulation
    test_house = {
        "county": "Co. Cork", "house_type": "Semi-detached house",
        "year_built": 1975, "floor_area_m2": 65.0, "total_floor_area_m2": 110.0,
        "wall_area_m2": 92.0, "roof_area_m2": 55.0, "window_area_m2": 14.0,
        "num_storeys": 2, "uvalue_wall": 1.1, "uvalue_roof": 0.5,
        "uvalue_floor": 0.8, "uvalue_window": 2.8, "uvalue_door": 3.0,
        "low_energy_lighting_pct": 30.0,
        "heating_fuel": "Heating Oil", "heating_fuel_group": "oil",
        "water_heating_fuel": "Heating Oil", "heating_efficiency": 74.0,
        "wall_type": "300mm Cavity", "roof_type": "Pitch Roof-Insul.on Ceiling",
        "house_age_band": "1970_1994",
        "heat_loss_proxy": 1.1*92 + 0.5*55 + 0.8*65 + 2.8*14,
        "window_wall_ratio": 14.0 / 92.0,
    }

    Path("outputs").mkdir(exist_ok=True)
    for budget in [5000, 10000, 20000]:
        print(f"\n{'#'*60}")
        print(f"  Budget: EUR {budget:,}")
        print(f"{'#'*60}")
        plan = optimise_retrofits(test_house, budget=budget)
        print_plan(plan)
        save_plan_json(plan, Path(f"outputs/retrofit_plan_{budget}.json"))

    print("\nPhase 3 Complete!")
    print("  Next: tell Claude 'We are starting Phase 4. Build the RAG advisor.'\n")

if __name__ == "__main__":
    main()
