"""
GreenHomeAI v2 — FastAPI Backend
==================================
Phase 5: REST API connecting the ML model, optimiser, and RAG advisor.

Endpoints:
  POST /predict          — predict CO2 for a house
  POST /optimise         — find best retrofits within a budget
  POST /ask              — ask the RAG advisor a question
  POST /full-assessment  — all three in one call (main endpoint for frontend)
  GET  /upgrades         — list all available upgrades and grant amounts
  GET  /health           — health check

Run locally:
  uvicorn main:app --reload --port 8000

Interactive docs at: http://localhost:8000/docs
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import traceback

# ── Import our Phase 2/3/4 modules ───────────────────────────
from optimiser import predict_co2, optimise_retrofits, RetrofitPlan
from grants_engine import UPGRADES, get_eligible_upgrades
from rag_advisor import ingest_documents, ask as rag_ask

# ── App setup ─────────────────────────────────────────────────
app = FastAPI(
    title="GreenHomeAI API",
    description="AI-powered Irish home energy retrofit advisor",
    version="2.0.0",
)

# Allow requests from the React frontend (any origin in dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load RAG collection once at startup ───────────────────────
print("Initialising RAG knowledge base...")
_rag_collection = ingest_documents()
print("RAG ready.")


# ══════════════════════════════════════════════════════════════
# Request / Response models
# ══════════════════════════════════════════════════════════════

class HouseInput(BaseModel):
    """All inputs needed to describe a house for CO2 prediction."""
    county:                  str   = Field("Co. Dublin",       description="Irish county")
    house_type:              str   = Field("Semi-detached house", description="Dwelling type")
    year_built:              int   = Field(1975,  ge=1800, le=2025, description="Year of construction")
    total_floor_area_m2:     float = Field(110.0, gt=0,    description="Total floor area m2")
    floor_area_m2:           float = Field(65.0,  gt=0,    description="Ground floor area m2")
    wall_area_m2:            float = Field(92.0,  gt=0,    description="Total wall area m2")
    roof_area_m2:            float = Field(55.0,  gt=0,    description="Roof area m2")
    window_area_m2:          float = Field(14.0,  gt=0,    description="Total window area m2")
    num_storeys:             int   = Field(2,     ge=1, le=5)
    uvalue_wall:             float = Field(1.1,   gt=0,    description="Wall U-value W/m2K")
    uvalue_roof:             float = Field(0.5,   gt=0,    description="Roof U-value W/m2K")
    uvalue_floor:            float = Field(0.8,   gt=0,    description="Floor U-value W/m2K")
    uvalue_window:           float = Field(2.8,   gt=0,    description="Window U-value W/m2K")
    uvalue_door:             float = Field(3.0,   gt=0,    description="Door U-value W/m2K")
    low_energy_lighting_pct: float = Field(30.0,  ge=0, le=100, description="% low energy lighting")
    heating_fuel:            str   = Field("Heating Oil",    description="Raw heating fuel name")
    heating_fuel_group:      str   = Field("oil",            description="Fuel group: gas/oil/heat_pump/electric/biomass/solid_fuel/other")
    water_heating_fuel:      str   = Field("Heating Oil",    description="Water heating fuel")
    heating_efficiency:      float = Field(74.0,  gt=0, le=400, description="Heating system efficiency %")
    wall_type:               str   = Field("300mm Cavity",   description="Wall construction type")
    roof_type:               str   = Field("Pitch Roof-Insul.on Ceiling", description="Roof type")
    house_age_band:          str   = Field("1970_1994",      description="Age band")
    primary_residence:       bool  = Field(True,             description="Is this the homeowner's primary residence?")
    qualifying_benefits:     list  = Field(default_factory=list, description="List of qualifying welfare benefits for Warmer Homes Scheme")

    def to_model_dict(self) -> dict:
        """Convert to the flat dict the ML model and optimiser expect."""
        import math
        hlp = (self.uvalue_wall   * self.wall_area_m2 +
               self.uvalue_roof   * self.roof_area_m2 +
               self.uvalue_floor  * self.floor_area_m2 +
               self.uvalue_window * self.window_area_m2)
        wwr = self.window_area_m2 / self.wall_area_m2 if self.wall_area_m2 > 0 else 0
        return {
            "county":                  self.county,
            "house_type":              self.house_type,
            "year_built":              self.year_built,
            "total_floor_area_m2":     self.total_floor_area_m2,
            "floor_area_m2":           self.floor_area_m2,
            "wall_area_m2":            self.wall_area_m2,
            "roof_area_m2":            self.roof_area_m2,
            "window_area_m2":          self.window_area_m2,
            "num_storeys":             self.num_storeys,
            "uvalue_wall":             self.uvalue_wall,
            "uvalue_roof":             self.uvalue_roof,
            "uvalue_floor":            self.uvalue_floor,
            "uvalue_window":           self.uvalue_window,
            "uvalue_door":             self.uvalue_door,
            "low_energy_lighting_pct": self.low_energy_lighting_pct,
            "heating_fuel":            self.heating_fuel,
            "heating_fuel_group":      self.heating_fuel_group,
            "water_heating_fuel":      self.water_heating_fuel,
            "heating_efficiency":      self.heating_efficiency,
            "wall_type":               self.wall_type,
            "roof_type":               self.roof_type,
            "house_age_band":          self.house_age_band,
            "heat_loss_proxy":         hlp,
            "window_wall_ratio":       wwr,
            "primary_residence":       self.primary_residence,
            "qualifying_benefits":     self.qualifying_benefits,
        }


class PredictRequest(BaseModel):
    house: HouseInput

class OptimiseRequest(BaseModel):
    house:  HouseInput
    budget: float = Field(10000.0, gt=0, description="Maximum out-of-pocket budget in EUR")

class AskRequest(BaseModel):
    question:      str  = Field(..., description="Homeowner's question in plain English")
    house_context: Optional[HouseInput] = Field(None, description="Optional house details for context-aware answers")

class FullAssessmentRequest(BaseModel):
    house:    HouseInput
    budget:   float = Field(10000.0, gt=0)
    question: Optional[str] = Field(None, description="Optional question for the AI advisor")


# ══════════════════════════════════════════════════════════════
# Endpoints
# ══════════════════════════════════════════════════════════════

@app.get("/health")
def health():
    """Simple health check."""
    return {"status": "ok", "version": "2.0.0"}


@app.get("/upgrades")
def list_upgrades():
    """Return all available upgrades with grant amounts and cost ranges."""
    result = []
    for uid, u in UPGRADES.items():
        result.append({
            "id":             uid,
            "name":           u.name,
            "description":    u.description,
            "gross_cost_min": u.gross_cost_min,
            "gross_cost_mid": u.gross_cost_mid,
            "gross_cost_max": u.gross_cost_max,
            "grant_amount":   u.grant_amount,
            "net_cost_min":   u.net_cost_min,
            "net_cost_mid":   u.net_cost_mid,
            "net_cost_max":   u.net_cost_max,
            "funded":         u.funded,
            "notes":          u.notes,
        })
    return {"upgrades": result, "total": len(result)}


@app.post("/predict")
def predict(req: PredictRequest):
    """
    Predict annual CO2 emissions for a house.

    Returns the predicted CO2 in kg/year and a BER band estimate.
    """
    try:
        house = req.house.to_model_dict()
        co2   = predict_co2(house)

        # Rough BER band from CO2
        if co2 < 1500:   ber = "A"
        elif co2 < 2500: ber = "B"
        elif co2 < 4000: ber = "C"
        elif co2 < 6000: ber = "D"
        elif co2 < 8000: ber = "E"
        elif co2 < 10000:ber = "F"
        else:            ber = "G"

        return {
            "co2_kg_per_year":     round(co2),
            "estimated_ber_band":  ber,
            "vs_national_avg_pct": round(co2 / 4500 * 100),  # % of national avg
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/optimise")
def optimise(req: OptimiseRequest):
    """
    Find the best retrofit upgrades for a house within a budget.

    Returns ranked upgrades, total costs, grants, CO2 savings, and payback period.
    """
    try:
        house = req.house.to_model_dict()
        plan  = optimise_retrofits(house, budget=req.budget)

        return {
            "budget":            plan.budget,
            "co2_baseline_kg":   round(plan.co2_baseline),
            "co2_after_kg":      round(plan.co2_after_plan),
            "co2_saved_kg":      round(plan.total_co2_saved),
            "co2_reduction_pct": round(plan.co2_reduction_pct, 1),
            "total_gross_cost":  round(sum(u.gross_cost for u in plan.selected_upgrades)),
            "total_grant":       round(plan.total_grant),
            "total_net_cost":    round(plan.total_cost),
            "annual_saving_eur": round(plan.annual_saving_eur),
            "payback_years":     round(plan.payback_years, 1),
            "upgrades": [
                {
                    "id":            u.upgrade_id,
                    "name":          u.name,
                    "description":   u.description,
                    "gross_cost":    round(u.gross_cost),
                    "grant_amount":  round(u.grant_amount),
                    "net_cost":      round(u.net_cost),
                    "co2_saved_kg":  round(u.co2_saved),
                    "co2_saved_pct": round(u.co2_saved_pct, 1),
                }
                for u in plan.selected_upgrades
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask")
def ask(req: AskRequest):
    """
    Ask the RAG AI advisor a question about retrofits, grants, or eligibility.

    Optionally pass house context for personalised answers.
    """
    try:
        house_ctx = req.house_context.to_model_dict() if req.house_context else None
        result    = rag_ask(req.question, _rag_collection, house_ctx)
        return {
            "question": req.question,
            "answer":   result["answer"],
            "sources":  result["sources"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/full-assessment")
def full_assessment(req: FullAssessmentRequest):
    """
    Main endpoint for the frontend.

    Runs all three components in one call:
      1. ML model → predicts current CO2
      2. Optimiser → finds best upgrades within budget
      3. RAG advisor → answers the homeowner's question (if provided)

    Returns a complete personalised retrofit assessment.
    """
    try:
        house = req.house.to_model_dict()

        # 1. CO2 prediction
        co2 = predict_co2(house)
        if co2 < 1500:   ber = "A"
        elif co2 < 2500: ber = "B"
        elif co2 < 4000: ber = "C"
        elif co2 < 6000: ber = "D"
        elif co2 < 8000: ber = "E"
        elif co2 < 10000:ber = "F"
        else:            ber = "G"

        # 2. Optimiser
        plan = optimise_retrofits(house, budget=req.budget)

        # 3. RAG question (optional)
        ai_answer = None
        if req.question:
            house_ctx = {
                **house,
                "co2_baseline": round(co2),
                "heating_fuel": req.house.heating_fuel,
            }
            rag_result = rag_ask(req.question, _rag_collection, house_ctx)
            ai_answer  = {
                "question": req.question,
                "answer":   rag_result["answer"],
                "sources":  rag_result["sources"],
            }

        # 4. Check Warmer Homes eligibility
        from grants_engine import check_warmer_homes
        warmer_homes_eligible = check_warmer_homes(house)

        return {
            "current_home": {
                "co2_kg_per_year":    round(co2),
                "estimated_ber_band": ber,
                "vs_national_avg_pct": round(co2 / 4500 * 100),
            },
            "retrofit_plan": {
                "budget":            plan.budget,
                "co2_baseline_kg":   round(plan.co2_baseline),
                "co2_after_kg":      round(plan.co2_after_plan),
                "co2_saved_kg":      round(plan.total_co2_saved),
                "co2_reduction_pct": round(plan.co2_reduction_pct, 1),
                "total_gross_cost":  round(sum(u.gross_cost for u in plan.selected_upgrades)),
                "total_grant":       round(plan.total_grant),
                "total_net_cost":    round(plan.total_cost),
                "annual_saving_eur": round(plan.annual_saving_eur),
                "payback_years":     round(plan.payback_years, 1),
                "upgrades": [
                    {
                        "id":            u.upgrade_id,
                        "name":          u.name,
                        "description":   u.description,
                        "gross_cost":    round(u.gross_cost),
                        "grant_amount":  round(u.grant_amount),
                        "net_cost":      round(u.net_cost),
                        "co2_saved_kg":  round(u.co2_saved),
                        "co2_saved_pct": round(u.co2_saved_pct, 1),
                    }
                    for u in plan.selected_upgrades
                ],
            },
            "warmer_homes_eligible": warmer_homes_eligible,
            "ai_answer": ai_answer,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{str(e)}\n{traceback.format_exc()}")
