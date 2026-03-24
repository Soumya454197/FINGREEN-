# ─────────────────────────────────────────────────────────────────────────────
# analysis_response_builder.py
#
# Drop this function into your upload route (app/routes/upload.py).
# Call build_analysis_response(category_totals) after nlp_service
# returns the spending per category, then return it as your API response.
# ─────────────────────────────────────────────────────────────────────────────

# Emission factors: tCO₂e per $1,000 spent  (DEFRA / EPA spend-based)
EMISSION_FACTORS = {
    "Energy & Utilities":  5.20,   # high — grid electricity & gas
    "Transportation":      4.80,   # diesel fleet, freight
    "Manufacturing":       4.50,   # process energy
    "Office Operations":   2.80,   # HVAC, equipment
    "Travel":              4.00,   # air/rail blend
    "IT Infrastructure":   1.60,   # cloud/servers (improving)
}

# Scope assignment for each category
SCOPE_MAP = {
    "Energy & Utilities":  "scope2",   # purchased electricity
    "Transportation":      "scope1",   # owned fleet
    "Manufacturing":       "scope1",   # on-site combustion
    "Office Operations":   "scope2",   # facility energy
    "Travel":              "scope3",   # business travel
    "IT Infrastructure":   "scope3",   # upstream cloud
}

# Category subtitles shown on hotspot cards
CATEGORY_SUBTITLES = {
    "Energy & Utilities":  "Electricity, gas, district heating",
    "Transportation":      "Fleet vehicles, logistics",
    "Manufacturing":       "Production processes, equipment",
    "Office Operations":   "HVAC, office equipment",
    "Travel":              "Air, rail, hotel stays",
    "IT Infrastructure":   "Servers, cloud, software",
}

# Recommendation templates keyed by category
RECOMMENDATION_TEMPLATES = {
    "Energy & Utilities": {
        "icon": "⚡", "title": "Switch to Renewable Energy Sources",
        "desc": "Transition to renewable energy contracts (wind/solar PPAs) for primary facilities. "
                "Reducing grid electricity dependency is the highest-impact single action for your emission profile.",
        "cost": "$120K", "timeline": "12 months", "roi": "3.2x",
    },
    "Transportation": {
        "icon": "🚛", "title": "Optimize Fleet & Logistics Routes",
        "desc": "Implement AI-powered route optimization for fleet vehicles. "
                "Analysis of transportation expenditure shows routing inefficiencies, especially in last-mile delivery.",
        "cost": "$45K", "timeline": "6 months", "roi": "5.1x",
    },
    "Manufacturing": {
        "icon": "🏭", "title": "Modernize Manufacturing Equipment",
        "desc": "Upgrade aging manufacturing equipment to energy-efficient models. "
                "Production lines operating below optimal efficiency represent significant reduction potential.",
        "cost": "$280K", "timeline": "24 months", "roi": "2.1x",
    },
    "Travel": {
        "icon": "✈️", "title": "Virtual-First Travel Policy",
        "desc": "Implement a mandatory virtual-first meeting policy with travel approval workflow. "
                "A significant share of travel spend can be replaced by digital meetings without business impact.",
        "cost": "$8K", "timeline": "3 months", "roi": "8.4x",
    },
    "Office Operations": {
        "icon": "🏢", "title": "Smart Building Energy Management",
        "desc": "Deploy IoT-based HVAC and lighting controls to reduce office energy consumption "
                "during off-peak and unoccupied hours.",
        "cost": "$35K", "timeline": "6 months", "roi": "4.0x",
    },
    "IT Infrastructure": {
        "icon": "💻", "title": "Cloud Efficiency & Green Hosting",
        "desc": "Migrate to carbon-neutral cloud providers and implement auto-scaling to reduce "
                "idle compute emissions and right-size infrastructure.",
        "cost": "$20K", "timeline": "4 months", "roi": "6.0x",
    },
}

# Compliance limits (tCO₂e unless noted)
COMPLIANCE_LIMITS = {
    "SEBI BRSR — Scope 1 Emissions":  {"limit": 5700,  "unit": "tCO₂e", "scope": "scope1"},
    "SEBI BRSR — Scope 2 Emissions":  {"limit": 10600, "unit": "tCO₂e", "scope": "scope2"},
    "EPA GHG — Total Annual":         {"limit": 21000, "unit": "tCO₂e", "scope": "total"},
    "ISO 14064 — Emission Intensity": {"limit": 9000,  "unit": "tCO₂e/$M", "scope": "intensity"},
    "CDP — Scope 3 Disclosure":       {"limit": 5000,  "unit": "tCO₂e", "scope": "scope3"},
}


def build_analysis_response(category_totals: dict) -> dict:
    """
    Given category_totals = {"Energy & Utilities": 850000, "Transportation": 640000, ...}
    (values are spending in $), compute and return the full analysis dict.
    """

    # ── Per-category CO₂e ─────────────────────────────────────────────────
    categories = []
    for cat, spending in category_totals.items():
        if spending <= 0:
            continue
        factor = EMISSION_FACTORS.get(cat, 3.0)
        co2e = round(spending / 1000 * factor, 1)
        intensity = round(co2e / (spending / 1_000_000), 2) if spending > 0 else 0
        categories.append({
            "category":   cat,
            "spending":   spending,
            "co2e_tonnes": co2e,
            "intensity":  intensity,
        })

    categories.sort(key=lambda x: x["co2e_tonnes"], reverse=True)

    # ── Totals ────────────────────────────────────────────────────────────
    total_spending = sum(c["spending"] for c in categories)
    total_co2e    = round(sum(c["co2e_tonnes"] for c in categories), 1)
    emission_intensity = round(total_co2e / (total_spending / 1_000_000), 2) if total_spending else 0

    # ── Scope breakdown ───────────────────────────────────────────────────
    scope_totals = {"scope1": 0.0, "scope2": 0.0, "scope3": 0.0}
    for c in categories:
        scope = SCOPE_MAP.get(c["category"], "scope3")
        scope_totals[scope] += c["co2e_tonnes"]

    def pct(val):
        return round(val / total_co2e * 100) if total_co2e else 0

    scopes = {
        "scope1": pct(scope_totals["scope1"]),
        "scope2": pct(scope_totals["scope2"]),
        "scope3": pct(scope_totals["scope3"]),
    }

    # ── Reduction potential ───────────────────────────────────────────────
    # Weighted average: top category saves ~35%, others ~25%
    potential_co2e = sum(
        c["co2e_tonnes"] * (0.35 if i == 0 else 0.25)
        for i, c in enumerate(categories)
    )
    reduction_pct = round(potential_co2e / total_co2e * 100) if total_co2e else 0

    # ── Recommendations (top 4 hotspot categories) ────────────────────────
    recommendations = []
    for i, c in enumerate(categories[:4]):
        tmpl = RECOMMENDATION_TEMPLATES.get(c["category"], {
            "icon": "💡", "title": f"Reduce {c['category']} Emissions",
            "desc": f"Audit and optimise expenditure in {c['category']} to cut associated emissions.",
            "cost": "$50K", "timeline": "12 months", "roi": "2.0x",
        })
        saving = round(c["co2e_tonnes"] * (0.35 if i == 0 else 0.25))
        recommendations.append({
            "icon":         tmpl["icon"],
            "title":        tmpl["title"],
            "description":  tmpl["desc"],
            "co2e_saving":  f"{saving:,}",
            "cost":         tmpl["cost"],
            "timeline":     tmpl["timeline"],
            "roi":          tmpl["roi"],
            "impact_level": "high" if i < 2 else "medium",
        })

    # ── Compliance checks ─────────────────────────────────────────────────
    scope_values = {
        "scope1":    scope_totals["scope1"],
        "scope2":    scope_totals["scope2"],
        "scope3":    scope_totals["scope3"],
        "total":     total_co2e,
        "intensity": emission_intensity,
    }
    compliance_checks = []
    for name, cfg in COMPLIANCE_LIMITS.items():
        val = scope_values.get(cfg["scope"], 0)
        compliance_checks.append({
            "name":    name,
            "current": f"{val:,.0f} {cfg['unit']}",
            "limit":   cfg["limit"],
            "value":   val,
            "label":   cfg["unit"],
        })

    passed = sum(1 for c in compliance_checks if c["value"] <= c["limit"] * 0.80)
    advisory = sum(1 for c in compliance_checks if c["limit"] * 0.80 < c["value"] <= c["limit"])

    compliance = {
        "checks": compliance_checks,
        "passed": passed,
        "advisory": advisory,
        "failed": len(compliance_checks) - passed - advisory,
        "ai_recs": [
            {
                "title": "Prioritise the highest-emission category",
                "desc": f"Your top source — {categories[0]['category'] if categories else 'N/A'} "
                        f"— accounts for the most CO₂e. Immediate action here delivers the largest absolute reduction.",
            },
            {
                "title": "Build regulatory buffer before limits tighten",
                "desc": "SEBI BRSR thresholds are expected to tighten in FY2027. "
                        "Maintaining margins now avoids costly last-minute compliance changes.",
            },
            {
                "title": "Strengthen Scope 3 supply chain tracking",
                "desc": "Engaging key suppliers for emissions data strengthens CDP scores "
                        "and meets growing investor reporting requirements.",
            },
            {
                "title": "Benchmark against industry peers",
                "desc": f"Your emission intensity is {emission_intensity:,.0f} tCO₂e/$M. "
                        "Comparing against sector averages identifies whether your improvement rate is competitive.",
            },
        ],
    }

    return {
        "total_co2e":             total_co2e,
        "total_spending":         total_spending,
        "emission_intensity":     emission_intensity,
        "reduction_potential_pct": reduction_pct,
        "categories":             categories,
        "scopes":                 scopes,
        "recommendations":        recommendations,
        "compliance":             compliance,
        # monthly_trend is optional — populate from DB if you store historical data
        # "monthly_trend": [{"month": "Jan", "co2e": ..., "spending": ...}, ...]
    }


# ─────────────────────────────────────────────────────────────────────────────
# HOW TO USE in app/routes/upload.py:
#
#   from app.services.nlp_service import categorize_spending
#   from .analysis_response_builder import build_analysis_response
#
#   @router.post("/analyse")
#   async def analyse(file: UploadFile = File(...)):
#       text = extract_text(file)                   # your existing extractor
#       category_totals = categorize_spending(text) # nlp_service function
#       analysis = build_analysis_response(category_totals)
#       return {"analysis": analysis}
# ─────────────────────────────────────────────────────────────────────────────
