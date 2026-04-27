"""
GreenHomeAI v2 — API Test Script
===================================
Phase 5: Tests every endpoint against the running FastAPI server.

Run the server first in a separate PowerShell window:
  uvicorn main:app --reload --port 8000

Then run this script:
  python test_api.py
"""

import json
import requests

BASE = "http://localhost:8000"

# ── Test house: 1975 semi-D, Cork, oil boiler ────────────────
HOUSE = {
    "county":                  "Co. Cork",
    "house_type":              "Semi-detached house",
    "year_built":              1975,
    "total_floor_area_m2":     110.0,
    "floor_area_m2":           65.0,
    "wall_area_m2":            92.0,
    "roof_area_m2":            55.0,
    "window_area_m2":          14.0,
    "num_storeys":             2,
    "uvalue_wall":             1.1,
    "uvalue_roof":             0.5,
    "uvalue_floor":            0.8,
    "uvalue_window":           2.8,
    "uvalue_door":             3.0,
    "low_energy_lighting_pct": 30.0,
    "heating_fuel":            "Heating Oil",
    "heating_fuel_group":      "oil",
    "water_heating_fuel":      "Heating Oil",
    "heating_efficiency":      74.0,
    "wall_type":               "300mm Cavity",
    "roof_type":               "Pitch Roof-Insul.on Ceiling",
    "house_age_band":          "1970_1994",
    "primary_residence":       True,
    "qualifying_benefits":     [],
}

def sep(title):
    print(f"\n{'='*55}")
    print(f"  {title}")
    print('='*55)

def ok(label, value):
    print(f"  OK  {label}: {value}")

def fail(label, error):
    print(f"  FAIL {label}: {error}")


# ── 1. Health ────────────────────────────────────────────────
sep("GET /health")
try:
    r = requests.get(f"{BASE}/health", timeout=5)
    r.raise_for_status()
    ok("Status", r.json()["status"])
except Exception as e:
    fail("Health check", e)


# ── 2. List upgrades ─────────────────────────────────────────
sep("GET /upgrades")
try:
    r = requests.get(f"{BASE}/upgrades", timeout=5)
    r.raise_for_status()
    data = r.json()
    ok("Total upgrades", data["total"])
    for u in data["upgrades"][:3]:
        print(f"       {u['name']:<35} Grant: EUR {u['grant_amount']:,}")
    print("       ...")
except Exception as e:
    fail("List upgrades", e)


# ── 3. Predict CO2 ───────────────────────────────────────────
sep("POST /predict")
try:
    r = requests.post(f"{BASE}/predict", json={"house": HOUSE}, timeout=30)
    r.raise_for_status()
    data = r.json()
    ok("CO2 prediction",    f"{data['co2_kg_per_year']:,} kg/yr")
    ok("Estimated BER band", data['estimated_ber_band'])
    ok("vs national avg",   f"{data['vs_national_average']}%")
except Exception as e:
    fail("Predict", e)


# ── 4. Optimise ──────────────────────────────────────────────
sep("POST /optimise  (budget: EUR 10,000)")
try:
    r = requests.post(f"{BASE}/optimise",
                      json={"house": HOUSE, "budget": 10000},
                      timeout=120)
    r.raise_for_status()
    data = r.json()
    ok("CO2 baseline",    f"{data['co2_baseline_kg']:,} kg/yr")
    ok("CO2 after plan",  f"{data['co2_after_kg']:,} kg/yr")
    ok("CO2 reduction",   f"{data['co2_reduction_pct']}%")
    ok("Total grants",    f"EUR {data['total_grant']:,}")
    ok("Total you pay",   f"EUR {data['total_net_cost']:,}")
    ok("Payback",         f"{data['payback_years']} years")
    print(f"\n  Recommended upgrades:")
    for u in data["upgrades"]:
        print(f"    - {u['name']:<33} saves {u['co2_saved_kg']:>5,} kg  "
              f"net EUR {u['net_cost']:>5,}")
except Exception as e:
    fail("Optimise", e)


# ── 5. Ask RAG ───────────────────────────────────────────────
sep("POST /ask")
try:
    r = requests.post(f"{BASE}/ask",
                      json={"question": "What SEAI grants are available for wall insulation?"},
                      timeout=300)
    r.raise_for_status()
    data = r.json()
    ok("Question", data["question"])
    print(f"\n  Answer: {data['answer'][:350]}...")
    ok("Sources", ", ".join(data["sources"]))
except Exception as e:
    fail("Ask RAG", e)


# ── 6. Full assessment ───────────────────────────────────────
sep("POST /full-assessment")
try:
    payload = {
        "house":    HOUSE,
        "budget":   8000,
        "question": "Should I get cavity wall insulation or external wall insulation first?"
    }
    r = requests.post(f"{BASE}/full-assessment", json=payload, timeout=300)
    r.raise_for_status()
    data = r.json()

    home = data["current_home"]
    plan = data["retrofit_plan"]
    ok("Current CO2",         f"{home['co2_kg_per_year']:,} kg/yr  (BER: {home['estimated_ber_band']})")
    ok("CO2 after upgrades",  f"{plan['co2_after_kg']:,} kg/yr  ({plan['co2_reduction_pct']}% reduction)")
    ok("You pay",             f"EUR {plan['total_net_cost']:,}  (grants: EUR {plan['total_grant']:,})")
    ok("Payback",             f"{plan['payback_years']} years")
    ok("Warmer Homes elig.",  data["warmer_homes_eligible"])
    if data.get("ai_answer"):
        print(f"\n  AI Answer: {data['ai_answer']['answer'][:300]}...")
except Exception as e:
    fail("Full assessment", e)


print(f"\n{'='*55}")
print("  All tests complete.")
print(f"{'='*55}")
print("\n  Interactive docs: http://localhost:8000/docs")
print("  Next: Phase 6 — React frontend\n")
