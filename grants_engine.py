"""
GreenHomeAI v2 — Grants Engine
================================
SEAI grant amounts and eligibility rules — verified March 2026.

Sources:
  - seai.ie/grants/home-energy-grants/individual-grants
  - seai.ie/sites/default/files/publications/Median-costs-of-individual-energy-upgrades.pdf
  - seai.ie/news-and-events/news/increased-grant-amounts-for-homeowners
  - bordgaisenergy.ie/one-stop-shop/grants

Key 2025/2026 changes baked in:
  - Gas/oil condensing boilers: NO LONGER FUNDED by SEAI (grant = 0)
  - Heat pump grant raised to up to EUR 12,500 (was EUR 6,500)
  - Windows & doors grant is now live (new scheme)
  - Second wall measure now allowed as of March 2026
  - All costs use verified min/mid/max ranges from SEAI median cost data
"""

from dataclasses import dataclass, field
from typing import Optional


WARMER_HOMES_BENEFITS = [
    "fuel_allowance",
    "jobseekers_allowance",
    "working_family_payment",
    "one_parent_family_payment",
    "domiciliary_care_allowance",
    "carers_allowance",
    "disability_allowance",
]


@dataclass
class Upgrade:
    id:               str
    name:             str
    description:      str
    gross_cost_min:   float
    gross_cost_mid:   float
    gross_cost_max:   float
    grant_amount:     float
    net_cost_min:     float
    net_cost_mid:     float
    net_cost_max:     float
    co2_impact:       dict  = field(default_factory=dict)
    max_year_built:   Optional[int] = 2011
    requires_seai_contractor: bool  = True
    cannot_combine_with:      list  = field(default_factory=list)
    applicable_fuels:         list  = field(default_factory=list)
    funded:                   bool  = True
    notes:                    str   = ""

    @property
    def gross_cost(self): return self.gross_cost_mid
    @property
    def net_cost(self):   return self.net_cost_mid


UPGRADES = {

    "attic_insulation": Upgrade(
        id="attic_insulation", name="Attic Insulation",
        description="Install 300mm mineral wool insulation. Grant often covers full cost.",
        gross_cost_min=1100, gross_cost_mid=1500, gross_cost_max=2500,
        grant_amount=1500,
        net_cost_min=0,      net_cost_mid=0,      net_cost_max=1000,
        co2_impact={"uvalue_roof": 0.13},
        notes="Grant fully covers typical cost. Cannot claim twice for same property.",
    ),

    "cavity_wall_insulation": Upgrade(
        id="cavity_wall_insulation", name="Cavity Wall Insulation",
        description="Pump EPS bead insulation into existing wall cavity. Not for solid/stone walls.",
        gross_cost_min=1500, gross_cost_mid=1983, gross_cost_max=3000,
        grant_amount=1700,
        net_cost_min=0,      net_cost_mid=283,    net_cost_max=1300,
        co2_impact={"uvalue_wall": 0.27},
        notes="As of March 2026: second wall measure now allowed.",
    ),

    "internal_wall_insulation": Upgrade(
        id="internal_wall_insulation", name="Internal Wall Insulation",
        description="Insulated plasterboard on inside of external walls. For solid/stone walls.",
        gross_cost_min=6530,  gross_cost_mid=10532, gross_cost_max=13000,
        grant_amount=4500,
        net_cost_min=2030,    net_cost_mid=6032,    net_cost_max=8500,
        co2_impact={"uvalue_wall": 0.25},
        cannot_combine_with=["cavity_wall_insulation", "external_wall_insulation"],
        notes="Usually requires ventilation upgrade. Second wall measure now allowed (Mar 2026).",
    ),

    "external_wall_insulation": Upgrade(
        id="external_wall_insulation", name="External Wall Insulation",
        description="Rigid insulation boards on outside of house, then rendered. Works on all wall types.",
        gross_cost_min=13500, gross_cost_mid=23333, gross_cost_max=28000,
        grant_amount=8000,
        net_cost_min=5500,    net_cost_mid=15333,   net_cost_max=20000,
        co2_impact={"uvalue_wall": 0.21},
        cannot_combine_with=["cavity_wall_insulation", "internal_wall_insulation"],
        notes="May require planning permission. Second wall measure now allowed (Mar 2026).",
    ),

    "floor_insulation": Upgrade(
        id="floor_insulation", name="Floor Insulation",
        description="Insulate ground floor. Rigid boards under screed or blown under suspended floors.",
        gross_cost_min=4000, gross_cost_mid=6000, gross_cost_max=8000,
        grant_amount=3500,
        net_cost_min=500,    net_cost_mid=2500,   net_cost_max=4500,
        co2_impact={"uvalue_floor": 0.20},
        notes="Often done as part of deeper retrofit. Cannot claim twice.",
    ),

    "triple_glazing": Upgrade(
        id="triple_glazing", name="Triple Glazed Windows",
        description="Full replacement with A-rated triple glazed units. New 2025 windows grant applies.",
        gross_cost_min=8000,  gross_cost_mid=14000, gross_cost_max=20000,
        grant_amount=4000,
        net_cost_min=4000,    net_cost_mid=10000,   net_cost_max=16000,
        co2_impact={"uvalue_window": 0.8},
        cannot_combine_with=["double_glazing"],
        notes="Must meet minimum fabric performance standard. Must fully replace old windows.",
    ),

    "double_glazing": Upgrade(
        id="double_glazing", name="Double Glazed Windows",
        description="Replacement with double glazed units. Lower cost than triple, still big improvement.",
        gross_cost_min=6000,  gross_cost_mid=10000, gross_cost_max=15000,
        grant_amount=4000,
        net_cost_min=2000,    net_cost_mid=6000,    net_cost_max=11000,
        co2_impact={"uvalue_window": 1.4},
        cannot_combine_with=["triple_glazing"],
        notes="Must meet minimum fabric performance standard.",
    ),

    "external_door": Upgrade(
        id="external_door", name="Insulated External Door",
        description="Replace external door(s) with insulated units. Max 2 doors per application.",
        gross_cost_min=1500, gross_cost_mid=2500, gross_cost_max=3500,
        grant_amount=1600,
        net_cost_min=0,      net_cost_mid=900,    net_cost_max=1900,
        co2_impact={"uvalue_door": 1.5},
        notes="Max 2 doors. Must meet minimum fabric performance standard.",
    ),

    "condensing_boiler_gas": Upgrade(
        id="condensing_boiler_gas", name="High Efficiency Gas Boiler",
        description="Modern A-rated condensing gas boiler. NOTE: No SEAI grant available.",
        gross_cost_min=2500, gross_cost_mid=3500, gross_cost_max=4500,
        grant_amount=0,
        net_cost_min=2500,   net_cost_mid=3500,   net_cost_max=4500,
        co2_impact={"heating_efficiency": 92.0},
        applicable_fuels=["gas"],
        funded=False,
        notes="SEAI grant ENDED 2025. Fossil fuel boilers no longer funded.",
    ),

    "condensing_boiler_oil": Upgrade(
        id="condensing_boiler_oil", name="High Efficiency Oil Boiler",
        description="Modern A-rated condensing oil boiler. NOTE: No SEAI grant available.",
        gross_cost_min=3000, gross_cost_mid=4000, gross_cost_max=5000,
        grant_amount=0,
        net_cost_min=3000,   net_cost_mid=4000,   net_cost_max=5000,
        co2_impact={"heating_efficiency": 92.0},
        applicable_fuels=["oil"],
        funded=False,
        notes="SEAI grant ENDED 2025. Fossil fuel boilers no longer funded.",
    ),

    "heat_pump_ashp": Upgrade(
        id="heat_pump_ashp", name="Air Source Heat Pump",
        description=(
            "Replace boiler with air source heat pump. ~3x more efficient than burning fuel. "
            "Requires Technical Assessment (low HLI) before install. Grant up to EUR 12,500."
        ),
        gross_cost_min=14000, gross_cost_mid=16833, gross_cost_max=22000,
        grant_amount=12500,
        net_cost_min=1500,    net_cost_mid=4333,    net_cost_max=9500,
        co2_impact={"heating_fuel_group": "heat_pump", "heating_efficiency": 300.0},
        max_year_built=2021,
        applicable_fuels=["gas", "oil", "electric", "solid_fuel", "biomass"],
        cannot_combine_with=["heat_pump_gshp", "condensing_boiler_gas", "condensing_boiler_oil"],
        notes=(
            "Requires Technical Assessment for low HLI before install. "
            "Can bypass if compliant BER already on file (Q1 2025 rule). "
            "One Stop Shop route: home must reach B2 BER after works."
        ),
    ),

    "heat_pump_gshp": Upgrade(
        id="heat_pump_gshp", name="Ground Source Heat Pump",
        description=(
            "Heat pump using buried ground loops. More efficient than air source (COP ~4.0). "
            "Higher install cost but better performance in winter. Grant up to EUR 12,500."
        ),
        gross_cost_min=20000, gross_cost_mid=28000, gross_cost_max=35000,
        grant_amount=12500,
        net_cost_min=7500,    net_cost_mid=15500,   net_cost_max=22500,
        co2_impact={"heating_fuel_group": "heat_pump", "heating_efficiency": 400.0},
        max_year_built=2021,
        applicable_fuels=["gas", "oil", "electric", "solid_fuel", "biomass"],
        cannot_combine_with=["heat_pump_ashp", "condensing_boiler_gas", "condensing_boiler_oil"],
        notes="Requires suitable garden/land area for ground loops. Technical Assessment required.",
    ),

    "solar_pv": Upgrade(
        id="solar_pv", name="Solar PV Panels",
        description="Solar panels to generate electricity. Max funded: 4kWp. Grant capped at EUR 1,800.",
        gross_cost_min=6000, gross_cost_mid=8600,  gross_cost_max=12000,
        grant_amount=1800,
        net_cost_min=4200,   net_cost_mid=6800,    net_cost_max=10200,
        co2_impact={"low_energy_lighting_pct": 100.0},
        max_year_built=2021,
        notes="Max 4kWp funded. South/SW/SE orientation maximises yield. Cannot replace existing system.",
    ),

    "solar_thermal": Upgrade(
        id="solar_thermal", name="Solar Thermal (Hot Water)",
        description="Roof collectors heat domestic hot water — covers ~50-60% of annual hot water needs.",
        gross_cost_min=3500, gross_cost_mid=4233, gross_cost_max=6000,
        grant_amount=1200,
        net_cost_min=2300,   net_cost_mid=3033,  net_cost_max=4800,
        co2_impact={"uvalue_door": 1.5},
        max_year_built=2021,
        notes="Cannot fund if replacing existing solar thermal system.",
    ),

    "heating_controls": Upgrade(
        id="heating_controls", name="Heating Controls Upgrade",
        description="Smart thermostat, TRVs, zone controls. Consistent 8-12% energy saving.",
        gross_cost_min=1200, gross_cost_mid=1500, gross_cost_max=2000,
        grant_amount=700,
        net_cost_min=500,    net_cost_mid=800,    net_cost_max=1300,
        co2_impact={"heating_efficiency_boost": 0.08},
        notes="Combinable with any heating system upgrade.",
    ),
}


def get_eligible_upgrades(house: dict) -> list:
    """Return eligible Upgrade objects for this house."""
    year_built = house.get("year_built", 1980)
    fuel       = house.get("heating_fuel_group", "")
    eligible   = []

    for uid, u in UPGRADES.items():
        if u.max_year_built and year_built >= u.max_year_built:
            continue
        if u.applicable_fuels and fuel not in u.applicable_fuels:
            continue

        # Already at good standard
        if uid == "attic_insulation"        and house.get("uvalue_roof",   1.0) <= 0.16: continue
        if uid in ("cavity_wall_insulation",
                   "internal_wall_insulation",
                   "external_wall_insulation") and house.get("uvalue_wall", 1.0) <= 0.25: continue
        if uid == "floor_insulation"        and house.get("uvalue_floor",  1.0) <= 0.25: continue
        if uid == "triple_glazing"          and house.get("uvalue_window", 3.0) <= 0.90: continue
        if uid == "double_glazing"          and house.get("uvalue_window", 3.0) <= 1.40: continue
        if uid == "external_door"           and house.get("uvalue_door",   3.0) <= 1.50: continue

        # Cavity wall only on cavity-walled homes
        if uid == "cavity_wall_insulation":
            wall_type = str(house.get("wall_type", "")).lower()
            if not any(w in wall_type for w in ["cavity", "filled cavity", "300mm"]):
                continue

        # Heat pump: proxy HLI — wall must be reasonably insulated
        if uid in ("heat_pump_ashp", "heat_pump_gshp"):
            if house.get("uvalue_wall", 2.0) >= 0.8:
                continue
            if fuel == "heat_pump":
                continue

        if uid in ("condensing_boiler_gas", "condensing_boiler_oil"):
            if fuel == "heat_pump":
                continue

        eligible.append(u)

    return eligible


def apply_upgrade(house: dict, upgrade) -> dict:
    """Return new house dict with upgrade applied. Handles dataclass or dict."""
    new_house = house.copy()
    changes   = getattr(upgrade, "co2_impact", None) or upgrade.get("feature_changes", {})
    for feature, new_value in changes.items():
        if feature == "heating_efficiency_boost":
            current = new_house.get("heating_efficiency", 80)
            new_house["heating_efficiency"] = min(current * (1 + new_value), 98)
        elif new_value is not None:
            new_house[feature] = new_value
    return new_house


def check_warmer_homes(house: dict) -> bool:
    """Return True if household may qualify for 100% free Warmer Homes Scheme."""
    if house.get("year_built", 2000) >= 2006:
        return False
    if not house.get("primary_residence", True):
        return False
    return any(b in WARMER_HOMES_BENEFITS for b in house.get("qualifying_benefits", []))


def print_grants_summary(eligible: list) -> None:
    print("\nEligible Upgrades and SEAI Grants (2025/2026):")
    print("-" * 88)
    print(f"  {'Upgrade':<38} {'Gross mid':>10}  {'Grant':>8}  {'Net mid':>8}  {'Funded':>8}")
    print("-" * 88)
    for u in eligible:
        funded_str = "YES" if u.funded else "NO GRANT"
        print(f"  {u.name:<38} "
              f"EUR {u.gross_cost_mid:>6,.0f}  "
              f"EUR {u.grant_amount:>6,.0f}  "
              f"EUR {u.net_cost_mid:>6,.0f}  "
              f"{funded_str:>8}")
    print("-" * 88)
    print(f"  Total SEAI grants available: EUR {sum(u.grant_amount for u in eligible if u.funded):,}")


if __name__ == "__main__":
    house = {
        "year_built": 1975, "heating_fuel_group": "oil",
        "heating_efficiency": 74.0, "uvalue_wall": 1.1,
        "uvalue_roof": 0.5, "uvalue_floor": 0.8,
        "uvalue_window": 2.8, "uvalue_door": 3.0,
        "wall_type": "300mm Cavity", "primary_residence": True,
    }
    print("Example: 1975 oil-heated semi-detached house")
    eligible = get_eligible_upgrades(house)
    print_grants_summary(eligible)
    whs = check_warmer_homes({**house, "qualifying_benefits": ["fuel_allowance"]})
    print(f"\n  Warmer Homes Scheme eligible: {whs}")
