import { useState } from 'react'

// ── API call ──────────────────────────────────────────────────
const API = '/api'

async function runAssessment(formData) {
  const house = buildHousePayload(formData)
  const payload = {
    house,
    budget: formData.budget,
    question: formData.question || null,
  }
  const resp = await fetch(`${API}/full-assessment`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}))
    throw new Error(err.detail || `HTTP ${resp.status}`)
  }
  return resp.json()
}

// ── Map friendly form inputs → API fields ─────────────────────
function buildHousePayload(f) {
  // Insulation condition → U-values
  const uMap = {
    poor:    { wall: 1.6,  roof: 1.5,  floor: 1.0,  window: 4.8, door: 4.0 },
    average: { wall: 1.1,  roof: 0.5,  floor: 0.8,  window: 2.8, door: 3.0 },
    good:    { wall: 0.6,  roof: 0.25, floor: 0.5,  window: 1.8, door: 2.0 },
    vgood:   { wall: 0.21, roof: 0.16, floor: 0.15, window: 1.2, door: 1.4 },
  }
  const u = uMap[f.insulation] || uMap.average

  // Estimated areas from floor area + storeys
  const storeys = f.storeys || 2
  const gfa  = Math.round(f.floorArea / storeys)   // ground floor area
  const wall = Math.round(f.floorArea * 0.90)
  const roof = Math.round(gfa * 1.1)
  const win  = Math.round(wall * 0.14)

  // Heating efficiency
  const effMap = {
    oil_old: 74, oil_new: 88, gas_old: 72, gas_new: 90,
    electric: 100, heat_pump: 300, solid_fuel: 65, biomass: 80,
  }
  const eff = effMap[f.heatingType] || 78

  // Fuel mapping for API
  const fuelMap = {
    oil_old: { fuel: 'Heating Oil', group: 'oil' },
    oil_new: { fuel: 'Heating Oil', group: 'oil' },
    gas_old: { fuel: 'Mains Gas',   group: 'gas' },
    gas_new: { fuel: 'Mains Gas',   group: 'gas' },
    electric:   { fuel: 'Electricity',  group: 'electric' },
    heat_pump:  { fuel: 'Electricity',  group: 'heat_pump' },
    solid_fuel: { fuel: 'Solid Multi-Fuel', group: 'solid_fuel' },
    biomass:    { fuel: 'Wood Pellets', group: 'biomass' },
  }
  const fuelInfo = fuelMap[f.heatingType] || fuelMap.oil_old

  // Wall type by age
  const yr = f.yearBuilt
  const wallType = yr < 1940 ? 'Solid Masonry' : '300mm Cavity'

  // Age band
  let ageBand = '1970_1994'
  if      (yr < 1900)  ageBand = 'pre_1900'
  else if (yr < 1930)  ageBand = '1900_1929'
  else if (yr < 1950)  ageBand = '1930_1949'
  else if (yr < 1970)  ageBand = '1950_1969'
  else if (yr < 1995)  ageBand = '1970_1994'
  else if (yr < 2001)  ageBand = '1995_2000'
  else if (yr < 2011)  ageBand = '2001_2010'
  else                 ageBand = '2011_2020'

  return {
    county:                  f.county,
    house_type:              f.houseType,
    year_built:              yr,
    total_floor_area_m2:     f.floorArea,
    floor_area_m2:           gfa,
    wall_area_m2:            wall,
    roof_area_m2:            roof,
    window_area_m2:          win,
    num_storeys:             storeys,
    uvalue_wall:             u.wall,
    uvalue_roof:             u.roof,
    uvalue_floor:            u.floor,
    uvalue_window:           u.window,
    uvalue_door:             u.door,
    low_energy_lighting_pct: 30,
    heating_fuel:            fuelInfo.fuel,
    heating_fuel_group:      fuelInfo.group,
    water_heating_fuel:      fuelInfo.fuel,
    heating_efficiency:      eff,
    wall_type:               wallType,
    roof_type:               'Pitch Roof-Insul.on Ceiling',
    house_age_band:          ageBand,
    primary_residence:       true,
    qualifying_benefits:     f.benefits || [],
  }
}

// ── Constants ─────────────────────────────────────────────────
const COUNTIES = [
  'Co. Carlow','Co. Cavan','Co. Clare','Co. Cork','Co. Donegal',
  'Co. Dublin','Co. Galway','Co. Kerry','Co. Kildare','Co. Kilkenny',
  'Co. Laois','Co. Leitrim','Co. Limerick','Co. Longford','Co. Louth',
  'Co. Mayo','Co. Meath','Co. Monaghan','Co. Offaly','Co. Roscommon',
  'Co. Sligo','Co. Tipperary','Co. Waterford','Co. Westmeath',
  'Co. Wexford','Co. Wicklow',
]

const HOUSE_TYPES = [
  { id: 'Detached house',        icon: '🏠', label: 'Detached' },
  { id: 'Semi-detached house',   icon: '🏘️', label: 'Semi-D' },
  { id: 'End of terrace house',  icon: '🏡', label: 'End Terrace' },
  { id: 'Mid-terrace house',     icon: '🏚️', label: 'Mid Terrace' },
  { id: 'Apartment',             icon: '🏢', label: 'Apartment' },
  { id: 'Bungalow',              icon: '🛖', label: 'Bungalow' },
]

const HEATING_TYPES = [
  { id: 'oil_old',    icon: '🛢️', label: 'Oil Boiler', sub: 'Older / standard' },
  { id: 'oil_new',    icon: '🛢️', label: 'Oil Boiler', sub: 'High efficiency' },
  { id: 'gas_old',    icon: '🔥', label: 'Gas Boiler', sub: 'Older / standard' },
  { id: 'gas_new',    icon: '🔥', label: 'Gas Boiler', sub: 'Condensing' },
  { id: 'heat_pump',  icon: '♻️', label: 'Heat Pump',  sub: 'Air or ground source' },
  { id: 'electric',   icon: '⚡', label: 'Electric',   sub: 'Immersion / storage' },
  { id: 'solid_fuel', icon: '🪵', label: 'Solid Fuel', sub: 'Coal / turf' },
  { id: 'biomass',    icon: '🌿', label: 'Biomass',    sub: 'Wood pellets / logs' },
]

const INSULATION_OPTIONS = [
  { id: 'poor',    icon: '🥶', label: 'Poorly insulated', sub: 'Pre-1980, no upgrades' },
  { id: 'average', icon: '🏠', label: 'Some insulation', sub: 'Partial upgrades' },
  { id: 'good',    icon: '🌡️', label: 'Well insulated', sub: 'Most areas done' },
  { id: 'vgood',   icon: '✅', label: 'Highly insulated', sub: 'Recent deep retrofit' },
]

// ── Hero ──────────────────────────────────────────────────────
function Hero({ onStart }) {
  return (
    <div className="hero fade-up">
      <div className="hero-eyebrow">
        <span className="hero-eyebrow-dot" />
        AI-powered retrofit advisor for Irish homes
      </div>
      <h1>
        Reduce your home's <em>carbon footprint</em><br />
        and cut your energy bills
      </h1>
      <p className="hero-sub">
        Enter your home details, set your budget, and GreenHomeAI will calculate
        your CO₂ emissions, find the best SEAI-funded upgrades, and answer your
        retrofit questions — all in under 60 seconds.
      </p>
      <div className="hero-stats">
        <div className="hero-stat">
          <span className="hero-stat-val">€12,500</span>
          <span className="hero-stat-lbl">Max heat pump grant</span>
        </div>
        <div className="hero-stat">
          <span className="hero-stat-val">1.3M+</span>
          <span className="hero-stat-lbl">Irish homes analysed</span>
        </div>
        <div className="hero-stat">
          <span className="hero-stat-val">60–80%</span>
          <span className="hero-stat-lbl">Typical CO₂ reduction</span>
        </div>
      </div>
      <button className="btn btn-primary btn-lg" onClick={onStart}>
        Start My Assessment →
      </button>
    </div>
  )
}

// ── Step 1: Your Home ─────────────────────────────────────────
function Step1({ data, onChange }) {
  return (
    <div className="fade-up">
      <h2>Your Home</h2>
      <p className="step-sub">Tell us the basics about your property.</p>

      <div className="form-grid" style={{ marginBottom: 24 }}>
        <div className="field">
          <label>County</label>
          <select value={data.county} onChange={e => onChange('county', e.target.value)}>
            {COUNTIES.map(c => <option key={c}>{c}</option>)}
          </select>
        </div>
        <div className="field">
          <label>Year Built</label>
          <div className="slider-wrap">
            <div className="slider-val">{data.yearBuilt}</div>
            <input type="range" min={1850} max={2024} value={data.yearBuilt}
              onChange={e => onChange('yearBuilt', +e.target.value)} />
          </div>
        </div>
      </div>

      <div className="field" style={{ marginBottom: 24 }}>
        <label>House Type</label>
        <div className="tile-grid">
          {HOUSE_TYPES.map(ht => (
            <div key={ht.id}
              className={`tile ${data.houseType === ht.id ? 'selected' : ''}`}
              onClick={() => onChange('houseType', ht.id)}>
              <div className="tile-icon">{ht.icon}</div>
              <div className="tile-label">{ht.label}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="form-grid cols-3">
        <div className="field">
          <label>Total Floor Area (m²)</label>
          <div className="slider-wrap">
            <div className="slider-val">{data.floorArea}<small> m²</small></div>
            <input type="range" min={30} max={400} value={data.floorArea}
              onChange={e => onChange('floorArea', +e.target.value)} />
          </div>
          <span className="field-hint">Including all floors</span>
        </div>
        <div className="field">
          <label>Number of Storeys</label>
          <div className="tile-grid">
            {[1, 2, 3].map(n => (
              <div key={n}
                className={`tile ${data.storeys === n ? 'selected' : ''}`}
                onClick={() => onChange('storeys', n)}>
                <div className="tile-label">{n}</div>
                <div className="tile-sub">{n === 1 ? 'Single' : n === 2 ? 'Two' : 'Three+'}</div>
              </div>
            ))}
          </div>
        </div>
        <div className="field">
          <label>Roof Type</label>
          <div className="tile-grid">
            {[{ id: 'pitched', label: 'Pitched', icon: '🏠' }, { id: 'flat', label: 'Flat', icon: '🔲' }].map(r => (
              <div key={r.id}
                className={`tile ${data.roofType === r.id ? 'selected' : ''}`}
                onClick={() => onChange('roofType', r.id)}>
                <div className="tile-icon">{r.icon}</div>
                <div className="tile-label">{r.label}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

// ── Step 2: Heating & Insulation ──────────────────────────────
function Step2({ data, onChange }) {
  return (
    <div className="fade-up">
      <h2>Heating &amp; Insulation</h2>
      <p className="step-sub">Your heating system and how well insulated your home currently is.</p>

      <div className="field" style={{ marginBottom: 28 }}>
        <label>Primary Heating System</label>
        <div className="tile-grid" style={{ gridTemplateColumns: 'repeat(4, 1fr)' }}>
          {HEATING_TYPES.map(ht => (
            <div key={ht.id}
              className={`tile ${data.heatingType === ht.id ? 'selected' : ''}`}
              onClick={() => onChange('heatingType', ht.id)}>
              <div className="tile-icon">{ht.icon}</div>
              <div className="tile-label">{ht.label}</div>
              <div className="tile-sub">{ht.sub}</div>
            </div>
          ))}
        </div>
      </div>

      <div className="field" style={{ marginBottom: 16 }}>
        <label>Current Insulation Level</label>
        <div className="tile-grid" style={{ gridTemplateColumns: 'repeat(4, 1fr)' }}>
          {INSULATION_OPTIONS.map(opt => (
            <div key={opt.id}
              className={`tile ${data.insulation === opt.id ? 'selected' : ''}`}
              onClick={() => onChange('insulation', opt.id)}>
              <div className="tile-icon">{opt.icon}</div>
              <div className="tile-label">{opt.label}</div>
              <div className="tile-sub">{opt.sub}</div>
            </div>
          ))}
        </div>
        <span className="field-hint">
          Not sure? If your home was built before 1980 and never upgraded, choose "Poorly insulated".
          Most 1980–2010 homes are "Some insulation".
        </span>
      </div>
    </div>
  )
}

// ── Step 3: Budget & Question ─────────────────────────────────
function Step3({ data, onChange }) {
  const formatted = data.budget >= 1000
    ? `€${(data.budget / 1000).toFixed(0)}k`
    : `€${data.budget}`

  return (
    <div className="fade-up">
      <h2>Your Budget &amp; Question</h2>
      <p className="step-sub">How much can you invest after grants? And ask us anything.</p>

      <div className="field" style={{ marginBottom: 32 }}>
        <label>Maximum Budget (after SEAI grants)</label>
        <div className="slider-wrap">
          <div className="slider-val">{formatted}<small> out-of-pocket</small></div>
          <input type="range" min={1000} max={50000} step={500} value={data.budget}
            onChange={e => onChange('budget', +e.target.value)} />
        </div>
        <span className="field-hint">
          This is what you're willing to spend yourself — grants are on top of this.
          E.g. a €5k budget could unlock €10k+ in upgrades with SEAI grants.
        </span>
      </div>

      <div className="field" style={{ marginBottom: 24 }}>
        <label>Ask the AI Advisor (optional)</label>
        <textarea
          rows={3}
          placeholder="e.g. Should I install a heat pump before insulating my walls? Am I eligible for the Warmer Homes Scheme?"
          value={data.question}
          onChange={e => onChange('question', e.target.value)}
          style={{ resize: 'vertical' }}
        />
        <span className="field-hint">
          Get a personalised answer using verified SEAI 2026 information. Powered by local Llama 3.1.
        </span>
      </div>

      <div className="field">
        <label>Do you receive any of these? (for Warmer Homes eligibility)</label>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 4 }}>
          {['Fuel Allowance', 'Working Family Payment', 'One-Parent Family Payment',
            'Jobseeker\'s Allowance (long-term)', 'Disability Allowance', 'Back to Education Allowance'].map(b => {
            const selected = (data.benefits || []).includes(b)
            return (
              <div key={b}
                className={`tile ${selected ? 'selected' : ''}`}
                style={{ flex: 'none', padding: '8px 14px' }}
                onClick={() => {
                  const curr = data.benefits || []
                  onChange('benefits', selected ? curr.filter(x => x !== b) : [...curr, b])
                }}>
                <div className="tile-label" style={{ fontSize: '0.8rem' }}>{b}</div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

// ── Loading screen ────────────────────────────────────────────
function LoadingScreen() {
  return (
    <div className="loading-screen fade-in">
      <div className="spinner" />
      <h3>Running your assessment…</h3>
      <p>Predicting CO₂ · Finding best upgrades · Consulting AI advisor</p>
    </div>
  )
}

// ── Results ───────────────────────────────────────────────────
function Results({ data, onReset }) {
  const home = data.current_home
  const plan = data.retrofit_plan
  const ai   = data.ai_answer
  const wh   = data.warmer_homes_eligible

  const co2Class = home.co2_kg_per_year > 8000 ? 'high'
                 : home.co2_kg_per_year > 4500 ? 'medium' : 'good'

  const maxCO2 = Math.max(plan.co2_baseline_kg, 12000)

  return (
    <div className="results-wrap fade-up">

      {/* Hero card */}
      <div className="results-hero">
        <div>
          <div className="results-hero-title">Your Home Assessment</div>
          <h2>Here's your personalised retrofit plan</h2>
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginTop: 12 }}>
            <span className={`ber-badge ber-${home.estimated_ber_band}`}>
              BER Band {home.estimated_ber_band}
            </span>
            <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)', alignSelf: 'center' }}>
              {home.vs_national_avg_pct > 100
                ? `${home.vs_national_avg_pct - 100}% above national average`
                : `${100 - home.vs_national_avg_pct}% below national average`}
            </span>
          </div>
        </div>
        <div className="co2-display">
          <div className={`co2-number ${co2Class}`}>
            {home.co2_kg_per_year.toLocaleString()}
          </div>
          <div className="co2-unit">kg CO₂ / year</div>
          <div className="co2-vs">currently</div>
        </div>
      </div>

      {/* Summary stats */}
      <div className="summary-grid">
        <div className="summary-card">
          <div className="summary-label">CO₂ Reduction</div>
          <div className="summary-value green">{plan.co2_reduction_pct}%</div>
          <div className="summary-sub">{plan.co2_saved_kg.toLocaleString()} kg/yr saved</div>
        </div>
        <div className="summary-card">
          <div className="summary-label">SEAI Grants</div>
          <div className="summary-value green">€{plan.total_grant.toLocaleString()}</div>
          <div className="summary-sub">available for your plan</div>
        </div>
        <div className="summary-card">
          <div className="summary-label">You Pay</div>
          <div className="summary-value">€{plan.total_net_cost.toLocaleString()}</div>
          <div className="summary-sub">after all grants</div>
        </div>
        <div className="summary-card">
          <div className="summary-label">Payback</div>
          <div className="summary-value amber">{plan.payback_years} yrs</div>
          <div className="summary-sub">€{plan.annual_saving_eur.toLocaleString()}/yr savings</div>
        </div>
      </div>

      {/* CO2 before/after */}
      <div className="co2-compare">
        <div className="section-title" style={{ marginBottom: 16 }}>CO₂ Impact</div>
        <div className="co2-bar-wrap">
          <div className="co2-bar-label">
            <span>Before upgrades</span>
            <span>{plan.co2_baseline_kg.toLocaleString()} kg/yr</span>
          </div>
          <div className="co2-bar-track">
            <div className="co2-bar-fill before"
              style={{ width: `${Math.min(100, plan.co2_baseline_kg / maxCO2 * 100)}%` }}>
              {plan.co2_baseline_kg.toLocaleString()} kg
            </div>
          </div>
        </div>
        <div className="co2-bar-wrap">
          <div className="co2-bar-label">
            <span>After upgrades</span>
            <span>{plan.co2_after_kg.toLocaleString()} kg/yr</span>
          </div>
          <div className="co2-bar-track">
            <div className="co2-bar-fill after"
              style={{ width: `${Math.min(100, plan.co2_after_kg / maxCO2 * 100)}%` }}>
              {plan.co2_after_kg.toLocaleString()} kg
            </div>
          </div>
        </div>
        <div className="co2-reduction-pill">
          ↓ {plan.co2_reduction_pct}% reduction — equivalent to taking {Math.round(plan.co2_saved_kg / 2000)} car{Math.round(plan.co2_saved_kg / 2000) !== 1 ? 's' : ''} off the road
        </div>
      </div>

      {/* Recommended upgrades */}
      <div className="section-title">Recommended Upgrades</div>
      <div className="upgrades-list">
        {plan.upgrades.map((u, i) => (
          <div className="upgrade-card" key={u.id}
            style={{ animationDelay: `${i * 0.07}s` }}>
            <div>
              <div className="upgrade-name">{u.name}</div>
              <div className="upgrade-desc">{u.description}</div>
            </div>
            <div className="upgrade-co2">
              <div className="upgrade-co2-val">↓{u.co2_saved_kg.toLocaleString()}</div>
              <div className="upgrade-co2-lbl">kg CO₂/yr</div>
            </div>
            <div>
              {u.grant_amount > 0
                ? <span className="grant-badge">SEAI €{u.grant_amount.toLocaleString()}</span>
                : <span className="grant-badge no-grant">No grant</span>}
            </div>
            <div className="upgrade-cost">
              {u.net_cost === 0
                ? <div className="free-badge">FREE ✓</div>
                : <>
                    <div className="upgrade-cost-val">€{u.net_cost.toLocaleString()}</div>
                    <div className="upgrade-cost-lbl">you pay</div>
                  </>}
            </div>
          </div>
        ))}
      </div>

      {/* Warmer Homes */}
      <div className={`warmer-homes-banner ${wh ? 'eligible' : 'not-eligible'}`}>
        <div className="wh-icon">{wh ? '🏠' : 'ℹ️'}</div>
        <div>
          <div className="wh-title">
            {wh ? '✅ You may qualify for the Warmer Homes Scheme'
                : 'Warmer Homes Scheme'}
          </div>
          <div className="wh-body">
            {wh
              ? 'Based on your answers, you may be eligible for fully free home upgrades through SEAI\'s Warmer Homes Scheme. Contact SEAI at seai.ie or call 0818 072 400 to apply. Note: current waiting time is 24–26 months.'
              : 'The Warmer Homes Scheme provides free upgrades for homeowners on certain welfare payments in homes built before 2006. You did not appear to meet all criteria, but check seai.ie/grants-and-supports/warmer-homes-scheme/ to confirm.'
            }
          </div>
        </div>
      </div>

      {/* AI Answer */}
      {ai && (
        <div className="ai-card">
          <div className="ai-header">
            <div className="ai-icon">🤖</div>
            <div className="ai-title">GreenHomeAI Advisor</div>
          </div>
          <div className="ai-question">"{ai.question}"</div>
          <div className="ai-answer">{ai.answer}</div>
          {ai.sources && ai.sources.length > 0 && (
            <div className="ai-sources">
              <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginRight: 4 }}>Sources:</span>
              {ai.sources.map(s => <span key={s} className="source-chip">{s}</span>)}
            </div>
          )}
        </div>
      )}

      {/* Footer */}
      <div className="results-footer">
        <p>Want to try a different budget or house? Start a new assessment below.</p>
        <button className="btn btn-outline" onClick={onReset}>
          ← Start New Assessment
        </button>
      </div>
    </div>
  )
}

// ── Main App ──────────────────────────────────────────────────
const STEPS = ['Your Home', 'Heating', 'Budget']

const DEFAULT_FORM = {
  county:      'Co. Dublin',
  houseType:   'Semi-detached house',
  yearBuilt:   1980,
  floorArea:   110,
  storeys:     2,
  roofType:    'pitched',
  heatingType: 'oil_old',
  insulation:  'average',
  budget:      10000,
  question:    '',
  benefits:    [],
}

export default function App() {
  const [page, setPage]       = useState('home')   // 'home' | 'form' | 'loading' | 'results' | 'error'
  const [step, setStep]       = useState(0)
  const [form, setForm]       = useState(DEFAULT_FORM)
  const [results, setResults] = useState(null)
  const [error, setError]     = useState('')

  function onChange(key, val) {
    setForm(f => ({ ...f, [key]: val }))
  }

  function canAdvance() {
    if (step === 0) return form.houseType && form.county && form.floorArea > 0
    if (step === 1) return form.heatingType && form.insulation
    return true
  }

  async function handleSubmit() {
    setPage('loading')
    setError('')
    try {
      const data = await runAssessment(form)
      setResults(data)
      setPage('results')
    } catch (e) {
      setError(e.message || 'Something went wrong. Is the API server running on port 8000?')
      setPage('error')
    }
  }

  function reset() {
    setPage('home')
    setStep(0)
    setForm(DEFAULT_FORM)
    setResults(null)
    setError('')
  }

  return (
    <div className="app-wrapper">
      {/* Nav */}
      <nav className="nav">
        <div className="container-wide nav-inner">
          <a className="nav-logo" href="#" onClick={reset}>
            <span className="nav-logo-dot" />
            GreenHomeAI
          </a>
          <span className="nav-badge">SEAI 2026 Data</span>
        </div>
      </nav>

      {/* Main */}
      <main style={{ flex: 1 }}>
        {page === 'home' && (
          <div className="container">
            <Hero onStart={() => setPage('form')} />
          </div>
        )}

        {page === 'form' && (
          <div className="container" style={{ padding: '24px 24px 60px' }}>
            {/* Progress */}
            <div className="progress-wrap">
              <div className="progress-steps">
                {STEPS.map((s, i) => (
                  <>
                    <div key={s} className={`progress-step ${i === step ? 'active' : i < step ? 'done' : ''}`}>
                      <div className="progress-num">
                        {i < step ? '✓' : i + 1}
                      </div>
                      <span className="progress-label">{s}</span>
                    </div>
                    {i < STEPS.length - 1 && (
                      <div key={`line-${i}`} className={`progress-line ${i < step ? 'done' : ''}`} />
                    )}
                  </>
                ))}
              </div>
            </div>

            <div className="form-card">
              {step === 0 && <Step1 data={form} onChange={onChange} />}
              {step === 1 && <Step2 data={form} onChange={onChange} />}
              {step === 2 && <Step3 data={form} onChange={onChange} />}

              <div className="form-nav">
                <button className="btn btn-outline"
                  onClick={() => step === 0 ? setPage('home') : setStep(s => s - 1)}>
                  ← {step === 0 ? 'Back' : 'Previous'}
                </button>
                {step < STEPS.length - 1
                  ? <button className="btn btn-primary"
                      disabled={!canAdvance()}
                      onClick={() => setStep(s => s + 1)}>
                      Continue →
                    </button>
                  : <button className="btn btn-primary"
                      onClick={handleSubmit}>
                      Run Assessment →
                    </button>
                }
              </div>
            </div>
          </div>
        )}

        {page === 'loading' && (
          <div className="container">
            <LoadingScreen />
          </div>
        )}

        {page === 'results' && results && (
          <div className="container-wide" style={{ padding: '0 24px' }}>
            <Results data={results} onReset={reset} />
          </div>
        )}

        {page === 'error' && (
          <div className="container" style={{ paddingTop: 40 }}>
            <div className="error-card">
              <strong>Assessment failed</strong><br />{error}
            </div>
            <div style={{ display: 'flex', gap: 12, marginTop: 16 }}>
              <button className="btn btn-primary" onClick={() => setPage('form')}>
                ← Try Again
              </button>
              <button className="btn btn-outline" onClick={reset}>
                Start Over
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="container-wide footer-inner">
          <span>GreenHomeAI v2 · Grant data verified March 2026 · seai.ie</span>
          <span>Built with LightGBM · PuLP · Llama 3.1 · FastAPI · React</span>
        </div>
      </footer>
    </div>
  )
}
