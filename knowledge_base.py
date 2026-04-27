"""
GreenHomeAI v2 — SEAI Knowledge Base
=======================================
Phase 4: Verified SEAI knowledge chunks for RAG ingestion.

All claims verified via Gemini web research (March 2026).
Sources: seai.ie, epa.ie, gov.ie, aib.ie retrofit report 2024,
         citizensinformation.ie, National Residential Retrofit Plan 2026.

Corrections applied vs original draft:
  - Attic savings: corrected to €150-€250 (was €400)
  - Cavity wall savings: corrected to €200-€300 (was €500)
  - Attic + cavity combined: corrected to €400-€600 (was €800)
  - Heat pump payback: corrected to 6-10 years (was 5-12)
  - External wall payback: corrected to 10-16 years (was 20)
  - Roof heat loss: corrected to 30% (was 25%)
  - SEAI approval time: corrected to minutes/5 days (was 1-2 weeks)
  - Wall insulation duration: now split by type (was one figure)
  - Warmer Homes waiting list: corrected to 24-26 months (was 1-2 years)
  - Deep retrofit duration: corrected to 4-8 months (was 2-6 weeks)
  - BER cost: corrected to €150-€350 (was €250 max)
  - ASHP COP: corrected to 3.0-4.0 (was fixed 3.0)
  - Boiler efficiency: corrected to 60-94% (was 70-94%)
  - Semi-D party walls: corrected thermal bypass risk warning (was "minimal loss")

New content added (National Residential Retrofit Plan 2026):
  - Enhanced grants for first-time buyers and welfare recipients
  - Full heat pump grant breakdown (base + radiators + renewable bonus)
  - Second wall measure rule change detail
  - New windows & doors scheme detail
"""

DOCUMENTS = [

    # ── Grant Overview ───────────────────────────────────────
    {
        "id": "grants_overview_1",
        "topic": "grants_overview",
        "source": "SEAI Better Energy Homes",
        "text": """
The SEAI Better Energy Homes scheme provides grants to homeowners in Ireland
to improve the energy efficiency of their homes. Grants are available for
insulation, windows, doors, heat pumps, solar panels, and heating controls.
The scheme is open to all homeowners regardless of income. Homes must have
been built and occupied before 2011 to qualify for most grants.
All work must be carried out by an SEAI-registered contractor.
You apply for the grant before the work starts, not after.
Grants are paid directly to the homeowner after the work is completed and verified.
""",
    },
    {
        "id": "grants_overview_2",
        "topic": "grants_overview",
        "source": "SEAI Better Energy Homes",
        "text": """
To apply for SEAI grants you must:
1. Check your home is eligible (built before 2011 for most grants)
2. Choose an SEAI-registered contractor from the SEAI website
3. Get a quote from the contractor
4. Apply online at seai.ie before work begins — online applications are approved
   in minutes to 5 working days (not weeks)
5. Have the work completed by the registered contractor
6. Submit your grant claim with contractor invoice and photos
7. SEAI pays the grant amount into your bank account within 4 to 6 weeks
   of submitting all correct paperwork and post-works BER certificate

You cannot apply for a grant after the work has already been done.
The contractor must be registered with SEAI — you cannot use a friend or do it yourself.
Landlords (both private individual and corporate) can also apply.
Corporate landlords must complete a De Minimis Declaration before applying.
""",
    },

    # ── Individual Grant Amounts ─────────────────────────────
    {
        "id": "grant_amounts_insulation",
        "topic": "grant_amounts",
        "source": "SEAI Grant Table 2025/2026",
        "text": """
Current SEAI grant amounts for insulation (2025/2026):

Attic insulation: €1,500 standard grant. Enhanced grant up to €2,500 for
first-time buyers of existing homes and homeowners on qualifying welfare payments.
Typical gross cost €1,100 to €2,500. Standard grant often covers full cost.

Cavity wall insulation: €1,700 grant. Typical gross cost €1,500 to €3,000.
Net cost typically €0 to €1,300 after grant.

Internal wall insulation: €4,500 grant. Typical gross cost €6,530 to €13,000.
Net cost typically €2,030 to €8,500 after grant.

External wall insulation: €8,000 grant. Typical gross cost €13,500 to €28,000.
Net cost typically €5,500 to €20,000 after grant.

Floor insulation: €3,500 grant. Typical gross cost €4,000 to €8,000.
Net cost typically €500 to €4,500 after grant.

As of March 2026, homeowners can now apply for a second wall measure.
For example, if you previously received a cavity wall insulation grant,
you can now also apply for external wall insulation on the same property.
This rule change came into effect with the National Residential Retrofit Plan 2026.
""",
    },
    {
        "id": "grant_amounts_windows_doors",
        "topic": "grant_amounts",
        "source": "SEAI Grant Table 2025/2026 — New Windows & Doors Scheme",
        "text": """
Current SEAI grant amounts for windows and doors (new scheme, March 2026):

Triple glazed windows: €4,000 grant. Typical gross cost €8,000 to €20,000.
Net cost typically €4,000 to €16,000 after grant.

Double glazed windows: €4,000 grant. Typical gross cost €6,000 to €15,000.
Net cost typically €2,000 to €11,000 after grant.

You cannot claim both a double glazing and triple glazing grant — choose one.
Windows must fully replace the existing windows, not add secondary glazing.
The home's fabric (walls and attic) must meet a minimum performance standard
to qualify for the windows and doors grant.

Insulated external door: €800 per door, maximum 2 doors = €1,600 total.
Typical gross cost €1,500 to €3,500 for two doors.

The windows and doors grant is new, introduced March 2026 under the
National Residential Retrofit Plan. It was not available before this date.
""",
    },
    {
        "id": "grant_amounts_heating",
        "topic": "grant_amounts",
        "source": "SEAI Grant Table 2025/2026",
        "text": """
Current SEAI grant amounts for heating systems (2025/2026):

Air source heat pump: up to €12,500 total grant. This expanded grant consists of:
  - Base unit grant: €6,500
  - Radiator and pipework upgrade allowance: €2,000
  - Renewable Heat Bonus: €4,000 (for homes decommissioning a fossil fuel boiler)
Previously the heat pump grant was a flat €6,500 — it has nearly doubled.

Ground source heat pump: up to €12,500 grant (same structure as air source).
Typical gross cost €20,000 to €35,000. Net cost typically €7,500 to €22,500.

Heating controls upgrade (smart thermostat, TRVs, zone controls): €700 grant.
Typical gross cost €1,200 to €2,000. Net cost typically €500 to €1,300.

IMPORTANT: SEAI no longer provides grants for gas or oil condensing boilers.
Fossil fuel heating systems have been completely defunded as of 2025.
If you install a new gas or oil boiler you will receive zero grant from SEAI.
""",
    },
    {
        "id": "grant_amounts_solar",
        "topic": "grant_amounts",
        "source": "SEAI Grant Table 2025/2026",
        "text": """
Current SEAI grant amounts for solar energy (2025/2026):

Solar PV panels: €1,800 grant. Maximum funded system size is 4kWp.
Typical gross cost €6,000 to €12,000. Net cost typically €4,200 to €10,200.
Works best on south, south-west, or south-east facing roofs in Ireland.
SEAI does not mandate a specific roof orientation but south-facing maximises yield.
Cannot claim if replacing an existing solar PV system.

Solar thermal (hot water): €1,200 grant.
Typical gross cost €3,500 to €6,000. Net cost typically €2,300 to €4,800.
Solar thermal can provide 50 to 60 percent of a home's annual hot water needs.
Cannot claim if replacing an existing solar thermal system.
""",
    },

    # ── Enhanced Grants 2026 ─────────────────────────────────
    {
        "id": "enhanced_grants_2026",
        "topic": "grants_overview",
        "source": "National Residential Retrofit Plan 2026",
        "text": """
New enhanced grants introduced under the National Residential Retrofit Plan 2026:

First-Time Buyers of existing homes:
  First-time buyers can now claim an enhanced fixed grant for attic insulation
  of up to €2,500 (standard grant is €1,500).
  This is specifically for buyers purchasing existing older homes,
  to make the first upgrade as close to free as possible.

Homeowners on qualifying welfare payments:
  Homeowners receiving qualifying social welfare payments can now access
  enhanced fixed grants outside the Warmer Homes Scheme waiting list.
  This means eligible welfare recipients do not need to wait 24 to 26 months
  for the Warmer Homes Scheme — they can access higher grants immediately
  through the Better Energy Homes route.
  This applies to the same qualifying payments as the Warmer Homes Scheme
  (Fuel Allowance, Working Family Payment, One-Parent Family Payment, etc.).
""",
    },

    # ── Heat Pump Eligibility ────────────────────────────────
    {
        "id": "heat_pump_eligibility_1",
        "topic": "heat_pump",
        "source": "SEAI Heat Pump Grant Requirements",
        "text": """
To qualify for the SEAI heat pump grant your home must meet requirements
around insulation quality, measured by the Heat Loss Indicator (HLI).

The Heat Loss Indicator measures how much heat escapes from your home per square metre.
A lower HLI means better insulation and a more suitable home for a heat pump.
Heat pumps work much less efficiently in poorly insulated homes —
installing one in a draughty uninsulated house will not reduce bills as expected.

Before the heat pump is installed, an SEAI Technical Assessment must be carried out
by a registered assessor to confirm your home has a sufficiently low HLI.

As of Q1 2025: if your home already has a compliant BER certificate on file
with SEAI, you may bypass the Technical Assessment entirely.

Generally, homes built after the year 2000 with some insulation upgrades
are likely to meet the HLI requirement. Pre-1970 homes with no insulation
will likely fail and need wall and attic insulation first before applying
for the heat pump grant.
""",
    },
    {
        "id": "heat_pump_eligibility_2",
        "topic": "heat_pump",
        "source": "SEAI Heat Pump Grant — One Stop Shop Route",
        "text": """
Heat pump eligibility via the One Stop Shop deep retrofit route:

If doing a full deep retrofit through an SEAI One Stop Shop
(rather than applying for an individual heat pump grant),
the home must achieve a minimum BER rating of B2 upon completion of all works.

The One Stop Shop will plan insulation upgrades and a heat pump together
as a package to ensure the B2 target is reached.
They coordinate all the work, manage grant applications, and handle the BER assessment.
This is often the best route for older homes that need multiple upgrades.

Examples of SEAI One Stop Shops:
  - Bord Gáis Energy Home Upgrades
  - SSE Airtricity Home Energy
  - Tipperary Energy Agency
  - Sustainable Energy Communities network
""",
    },
    {
        "id": "heat_pump_vs_boiler",
        "topic": "heat_pump",
        "source": "GreenHomeAI Advice — Verified March 2026",
        "text": """
Heat pump versus oil or gas boiler — which should I choose?

A heat pump is the better long-term choice for reducing CO2 and energy bills.

Heat pumps move heat rather than create it. For every 1 unit of electricity used,
an air source heat pump delivers 3.0 to 4.0 units of heat (COP of 3.0 to 4.0).
A ground source heat pump achieves COP 4.0 or higher due to stable soil temperatures.
An oil or gas boiler converts fuel to heat at 60 to 94 percent efficiency —
old boilers can be as low as 60%, modern condensing boilers reach up to 94%.

CO2 savings: switching from oil to a heat pump typically reduces heating CO2
by 60 to 75 percent in a well-insulated Irish home.

Running costs: heat pumps use electricity. Despite electricity costing more per kWh
than gas, the 3x to 4x efficiency means annual bills are typically lower.
Combined with solar PV, heat pump running costs fall further.

SEAI no longer grants gas or oil boiler replacements.
The heat pump grant is now up to €12,500 making them significantly more accessible.

The main requirement: your home must be well enough insulated (low HLI)
before a heat pump will work efficiently. Do insulation first.
""",
    },

    # ── Warmer Homes Scheme ──────────────────────────────────
    {
        "id": "warmer_homes_1",
        "topic": "warmer_homes_scheme",
        "source": "SEAI Warmer Homes Scheme",
        "text": """
The SEAI Warmer Homes Scheme provides fully funded home energy upgrades
at zero cost to eligible homeowners. This is very different from Better Energy Homes
which only covers part of the cost.

To qualify for the Warmer Homes Scheme you must meet ALL of these criteria:
1. The home must be your primary residence
2. The home must have been built before 2006
3. You must be receiving one of the qualifying social welfare payments:
   - Fuel Allowance
   - Job Seekers Allowance (for more than 6 months AND have a child under 7)
   - Working Family Payment
   - One-Parent Family Payment
   - Domiciliary Care Allowance
   - Carers Allowance (and you live with the person you are caring for)
   - Disability Allowance (for more than 6 months AND have a child under 7)

If you qualify, the upgrade is completely free — SEAI pays the full cost.
Current waiting time: 24 to 26 months from application to completed works.

NEW 2026: Homeowners on qualifying welfare payments can now also access
enhanced fixed grants immediately through Better Energy Homes,
without waiting for the Warmer Homes Scheme. Both options are now available.
""",
    },
    {
        "id": "warmer_homes_2",
        "topic": "warmer_homes_scheme",
        "source": "SEAI Warmer Homes Scheme",
        "text": """
How is the Warmer Homes Scheme different from Better Energy Homes?

Better Energy Homes (BEH):
  - Open to ALL homeowners regardless of income or welfare status
  - Covers part of the cost — homeowner pays the remainder
  - Homeowner chooses their own SEAI-registered contractor
  - Online applications approved in minutes to 5 working days
  - Faster to access — work can begin within days of approval

Warmer Homes Scheme:
  - Only for homeowners on qualifying social welfare payments
  - Completely FREE — zero cost to the homeowner
  - SEAI assigns a contractor — you do not choose
  - Current wait time: 24 to 26 months (up from previous estimates of 1-2 years)
  - Covers deeper retrofit works than BEH typically

NEW 2026: If you are on qualifying welfare payments, you can now access
enhanced Better Energy Homes grants immediately AND still be on the
Warmer Homes Scheme waiting list. You do not have to choose one or the other.
""",
    },

    # ── Insulation Guidance ──────────────────────────────────
    {
        "id": "insulation_types",
        "topic": "insulation",
        "source": "SEAI Homeowners Guide to Wall Insulation",
        "text": """
Types of wall insulation and which one applies to your home:

Cavity wall insulation:
  - For homes built roughly 1940 to 2000 with a cavity between inner and outer walls
  - Cheapest wall insulation option
  - Insulation beads or mineral wool pumped into the existing cavity
  - Job typically completed in 1 to 2 days
  - Cannot be done on solid masonry, stone, or concrete block walls

Internal wall insulation (dry lining):
  - For solid walls — pre-1940 stone or brick homes without a cavity
  - Insulated plasterboard fixed to inside of external walls
  - Reduces internal floor area slightly
  - Takes 2 to 3 days per room — full house takes longer
  - Usually requires ventilation upgrades to prevent moisture issues

External wall insulation:
  - Works on all wall types — cavity or solid
  - Rigid insulation boards fixed to outside and rendered over
  - Best thermal performance of all wall types
  - Does not reduce internal floor area
  - Most expensive wall option — typically 2 to 3 weeks for a full house
  - May require planning permission in some areas

As of March 2026, a second wall measure is now allowed — if you previously
received cavity wall insulation, you can now apply for external wall insulation
on the same property to push the home toward an A-rating.
""",
    },
    {
        "id": "insulation_attic",
        "topic": "insulation",
        "source": "SEAI Blog — Winter Ready Home Guide",
        "text": """
Attic insulation is one of the best value upgrades available for Irish homes.

Up to 30 percent of heat loss in an uninsulated home escapes through the roof.
Installing 300mm of mineral wool insulation in the attic can reduce this dramatically.

The standard SEAI grant of €1,500 typically covers the full cost for a standard
semi-detached or terraced home. For first-time buyers of existing homes,
the enhanced grant is up to €2,500.

Attic insulation is usually the first upgrade recommended because:
1. Cheapest upgrade with the fastest payback — typically 1 to 3 years
2. Grant covers most or all of the cost
3. Completed in 1 day with minimal disruption to the household
4. Immediately improves comfort — warmer in winter, cooler in summer
5. Makes the home better suited for a heat pump later

Current building regulations recommend at least 250 to 300mm of attic insulation.
Many pre-1990 Irish homes have little or no attic insulation.
""",
    },
    {
        "id": "insulation_semi_d_party_walls",
        "topic": "insulation",
        "source": "SEAI Room Heat Loss and Radiator Sizing Guidance",
        "text": """
Party walls in semi-detached and terraced homes — an important clarification:

It is a common misconception that party walls (shared walls with neighbours)
lose no heat. DEAP software calculates zero heat loss through a party wall
only when the neighbouring home is also heated to the same temperature.

However, uninsulated cavity party walls can act as chimneys — warm air from
your home rises through the uninsulated cavity of the party wall and escapes
at the top. This is called thermal bypass and is a significant hidden source
of heat loss in Irish semi-detached homes.

If the neighbouring property is vacant, unheated, or significantly cooler,
heat loss through party walls can be substantial.

For most occupied semi-detached homes, focus on attic, external walls,
floor, and windows first. But be aware that party wall thermal bypass exists
and may be worth addressing in a deep retrofit scenario.
""",
    },

    # ── Common Questions ─────────────────────────────────────
    {
        "id": "faq_how_much_save",
        "topic": "faq",
        "source": "gov.ie Energy Upgrades — Verified March 2026",
        "text": """
How much money will I save on energy bills after retrofitting?

Verified figures for typical Irish semi-detached homes:

Attic insulation alone: €150 to €250 per year
(SEAI states individual attic upgrade saves up to €230 annually)

Cavity wall insulation alone: €200 to €300 per year
(Similar to attic — SEAI estimates €230 to €300 depending on home size)

Attic + cavity wall together: €400 to €600 per year
(Confirmed by SEAI and SSE Airtricity — combined upgrades save up to €600 annually)

Switching from oil boiler to heat pump: €500 to €1,500 per year
(Highly dependent on previous oil usage and whether solar PV is also installed)

A full deep retrofit (moving a D-rated home to A-rated):
€2,000 or more per year — SEAI data shows moving from €2,580/yr heating bills
to €560/yr after a full retrofit is achievable.

Payback periods:
  Attic insulation: 1 to 3 years (fastest payback of any measure)
  Cavity wall: 2 to 5 years
  Heat pump: 6 to 10 years (AIB Retrofit Report 2024)
  External wall insulation: 10 to 16 years (rising fuel costs shorten this)
""",
    },
    {
        "id": "faq_landlord",
        "topic": "faq",
        "source": "SEAI Better Energy Homes",
        "text": """
Can landlords apply for SEAI grants?

Yes. SEAI Better Energy Homes grants are available to all private landlords
and commercial landlords, not just owner-occupiers. The property does not need
to be your primary residence to claim a Better Energy Homes grant.

A landlord can apply for insulation, windows, heat pump, solar, and controls grants
on a rental property the same way a homeowner would.

Corporate landlords and companies must complete a De Minimis Declaration
before applying, due to EU State Aid rules on the amount of state aid a company can receive.

Individual private landlords follow the same application process as homeowners.

Note: the Warmer Homes Scheme (fully free upgrades) does require the property
to be the applicant's primary residence — so landlords cannot use that scheme.
But Better Energy Homes grants are fully open to landlords.
""",
    },
    {
        "id": "faq_gas_boiler_grant",
        "topic": "faq",
        "source": "SEAI Individual Grants — Verified March 2026",
        "text": """
Can I get an SEAI grant for a new gas or oil boiler?

No. SEAI completely ended grants for gas and oil condensing boilers in 2025.
There is zero grant available for any fossil fuel heating system — gas, oil, or solid fuel.
This applies to both new installations and boiler replacements.

If you install a new gas or oil boiler you will pay the full cost yourself
with no SEAI support. Typical cost: €2,500 to €4,500 for gas, €3,000 to €5,000 for oil.

SEAI's position is that grants should support the transition away from fossil fuels,
not extend their use. The focus is now entirely on heat pumps.

The heat pump grant has been increased to up to €12,500 to compensate —
making heat pumps much more affordable than they were when boiler grants existed.

If your boiler breaks down and you cannot afford a heat pump right now,
you can still replace it — but you will receive no SEAI grant for doing so.
""",
    },
    {
        "id": "faq_heat_pump_savings",
        "topic": "faq",
        "source": "GreenHomeAI Advice — Verified March 2026",
        "text": """
How much will I save per year by installing a heat pump?

Switching from an oil or gas boiler to an air source heat pump typically saves
€500 to €1,500 per year on energy bills for an Irish home.

The saving varies depending on:
- How much oil or gas you currently use
- How well insulated your home is (better insulation = bigger saving)
- Whether you also install solar PV (solar + heat pump is the best combination)
- Electricity vs oil/gas price movements

SEAI data shows that moving a typical D-rated home (heating bill ~€2,580/yr)
to an A-rated home with a heat pump (heating bill ~€560/yr) saves over €2,000/yr.
That is a full deep retrofit saving, not just the heat pump alone.

For heat pump only in a reasonably insulated home:
  - Replacing oil: typically €600 to €1,200/yr saving
  - Replacing gas: typically €400 to €900/yr saving
  - With solar PV added: savings increase by a further €300 to €600/yr

Payback period for a heat pump: 6 to 10 years including the SEAI grant.
After payback, the savings continue for the 15 to 20 year lifetime of the unit.
""",
    },
    {
        "id": "faq_how_long",
        "topic": "faq",
        "source": "SEAI Process Guide — Verified March 2026",
        "text": """
How long does the SEAI grant process take?

Better Energy Homes individual grants:
  - Apply online — takes 15 to 30 minutes
  - SEAI approval: minutes to 5 working days (online is near-instant)
  - Work can start once you receive SEAI approval
  - Attic insulation: completed in 1 day
  - Cavity wall insulation: 1 to 2 days
  - Internal dry-lining (wall by wall): 2 to 3 days per room
  - External wall insulation (full house): 2 to 3 weeks
  - Heat pump installation: 3 to 7 days (if radiator upgrades are straightforward)
  - Grant payment: within 4 to 6 weeks of submitting completed paperwork and BER

Warmer Homes Scheme:
  - Current waiting list: 24 to 26 months (SEAI official figure, March 2026)
  - SEAI contacts you when a contractor is available in your area
  - You do not need to manage contractors or applications yourself

One Stop Shop deep retrofit:
  - Initial survey and quote: 2 to 4 weeks
  - Full deep retrofit (fabric + heat pump + windows): 4 to 8 months of works
  - A true deep retrofit requiring the home to be vacated is a major project
""",
    },
    {
        "id": "faq_order_of_upgrades",
        "topic": "faq",
        "source": "GreenHomeAI Advice — Verified March 2026",
        "text": """
What order should I do retrofits in?

The recommended order for most Irish homes:

Step 1 — Fabric first (insulation):
  Start with attic insulation, then wall insulation, then floor insulation.
  These reduce how much heat escapes. They also make a heat pump viable later.
  NEVER install a heat pump in a poorly insulated home — it will not work efficiently.

Step 2 — Air tightness:
  Draught-proof windows, doors, and gaps. New insulated external doors.
  The new SEAI windows and doors grant (March 2026) helps with this step.
  Note: home's fabric (walls and attic) must meet a minimum standard first
  to qualify for the windows and doors grant.

Step 3 — Heating system:
  Once well-insulated, switch to a heat pump. An air source heat pump is
  the standard recommendation. SEAI no longer grants fossil fuel boilers.
  The heat pump grant is now up to €12,500.

Step 4 — Renewables:
  Add solar PV after the heating system is sorted. Pairs very well with
  a heat pump — solar generates electricity, heat pump uses it efficiently.

Step 5 — Controls:
  Smart thermostat and TRVs can be added at any stage and are always good value.

The GreenHomeAI optimiser follows this logic — it will not recommend a heat pump
unless the home's insulation is already at a sufficient standard.
""",
    },
    {
        "id": "faq_ber_rating",
        "topic": "faq",
        "source": "SEAI BER Explanation — Verified March 2026",
        "text": """
What is a BER rating and why does it matter?

BER stands for Building Energy Rating — Ireland's official home energy label,
from A1 (most efficient) to G (least efficient).

A BER assessment is carried out by a registered assessor who visits the home.
Cost: €150 to €350 depending on home size (€150 for apartments, up to €350 for
large detached homes).

BER ratings and what they mean:
  A1, A2, A3: Very high efficiency — modern well-insulated homes
  B1, B2, B3: Good — recent builds or well-retrofitted homes
  C1, C2, C3: Average — typical 1980s to 2000s Irish homes
  D1, D2:     Below average — 1960s and 1970s homes with minimal insulation
  E, F, G:    Poor — older homes, little or no insulation

For the SEAI heat pump grant via the One Stop Shop route:
your home must achieve at least B2 after all retrofit works are complete.

A BER is legally required before selling or renting a home in Ireland.
Improving your BER rating typically increases the market value of the property.
""",
    },
    {
        "id": "faq_house_types",
        "topic": "faq",
        "source": "SEAI Homeowners Wall Insulation Guide — Verified March 2026",
        "text": """
Does the type of house affect which upgrades to prioritise?

Semi-detached and terraced houses:
  - Share walls with neighbours — DEAP assumes zero heat loss through party walls
    when the neighbour's home is occupied and heated
  - However, uninsulated cavity party walls carry a thermal bypass risk
    (warm air escaping through the uninsulated cavity at the top of the wall)
  - Priority: attic insulation, external or cavity walls, windows

Detached houses:
  - All four walls fully exposed — wall insulation has highest impact
  - Larger attic — attic insulation is critical
  - Higher heating bills than semi-detached of the same size
  - Priority: attic, all four walls, floor

Bungalows:
  - Very large roof area relative to floor area — attic insulation is the
    single most important upgrade, more so than for two-storey homes
  - Ground floor heat loss matters more — floor insulation worth considering
  - Priority: attic first, then walls and floor

Apartments:
  - Mid-floor apartments only lose heat through one or two external walls
    and benefit from ambient heat from neighbouring apartments
  - Much lower heat loss than detached or semi-detached houses
  - Priority: windows, heating controls, hot water efficiency
""",
    },

    # ── Carbon and Environment ────────────────────────────────
    {
        "id": "co2_context",
        "topic": "environment",
        "source": "EPA Ireland GHG Data — Verified March 2026",
        "text": """
Why does home energy efficiency matter for the environment in Ireland?

Residential buildings account for approximately 9.7 percent of Ireland's
total greenhouse gas emissions (EPA 2024/2025 reporting).

The average Irish home produces around 4,000 to 5,000 kg of CO2 per year
from space heating, water heating, and lighting combined.

An oil-heated pre-1980 Irish home with poor insulation can produce
8,000 to 12,000 kg of CO2 per year — double the national average.

The average Irish car produces approximately 2,000 kg of CO2 per year
(based on average mileage of 16,000km at 115 to 120g CO2/km).

Ireland's legal commitments under the Climate Action and Low Carbon Development
Act 2021: 51 percent reduction in greenhouse gas emissions by 2030
and net zero by 2050.

A full home retrofit from a D-rated oil-heated home to a B2-rated heat pump home
can reduce a single home's CO2 by 60 to 80 percent.
That is the equivalent of taking one to three cars off the road permanently.

Carbon payback periods (time for CO2 saved in use to outweigh CO2 of manufacturing):
  Insulation materials (EPS/mineral wool): 1 to 3 years
  Heat pump system: 3 to 8 years (improving as electricity grid decarbonises)
""",
    },
]


def get_all_documents():
    return DOCUMENTS

def get_documents_by_topic(topic: str):
    return [d for d in DOCUMENTS if d["topic"] == topic]

def get_all_topics():
    return list(set(d["topic"] for d in DOCUMENTS))


if __name__ == "__main__":
    topics = get_all_topics()
    print(f"Knowledge base: {len(DOCUMENTS)} documents across {len(topics)} topics")
    print(f"Topics: {', '.join(sorted(topics))}")
    total_words = sum(len(d['text'].split()) for d in DOCUMENTS)
    print(f"Total words: {total_words:,}")
