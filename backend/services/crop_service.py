from backend.config import Config
from backend.services.market_price_service import get_market_prices
from backend.database.db import db
from backend.database.models import CropRecommendationHistory


CROP_KNOWLEDGE_BASE = [
    {
        "name": "Wheat",
        "soil_types": ["Loamy", "Clay", "Alluvial", "Silt"],
        "seasons": ["Rabi", "Winter"],
        "temp_range": (12, 25),
        "rainfall_range": (50, 100),
        "base_yield_quintal_per_acre": 18,
        "description": "Wheat grows best in cool winters and fertile loamy or alluvial soils with moderate moisture."
    },
    {
        "name": "Rice",
        "soil_types": ["Clay", "Loamy", "Alluvial", "Peaty"],
        "seasons": ["Kharif", "Monsoon"],
        "temp_range": (20, 38),
        "rainfall_range": (150, 300),
        "base_yield_quintal_per_acre": 22,
        "description": "Rice thrives in hot, humid climates with heavy rainfall and water-retentive clay or loamy soils."
    },
    {
        "name": "Cotton",
        "soil_types": ["Black", "Loamy", "Sandy", "Clay"],
        "seasons": ["Kharif", "Monsoon", "Summer"],
        "temp_range": (21, 35),
        "rainfall_range": (60, 110),
        "base_yield_quintal_per_acre": 12,
        "description": "Cotton excels in deep black cotton soil or well-drained loams in warm climate conditions."
    },
    {
        "name": "Tomato",
        "soil_types": ["Loamy", "Sandy", "Alluvial", "Chalky"],
        "seasons": ["Kharif", "Rabi", "Zaid", "Year-round"],
        "temp_range": (18, 30),
        "rainfall_range": (40, 90),
        "base_yield_quintal_per_acre": 150,
        "description": "Tomato requires warm sunny weather, deep friable loamy soil, and steady irrigation."
    },
    {
        "name": "Soybean",
        "soil_types": ["Black", "Loamy", "Clay", "Alluvial"],
        "seasons": ["Kharif", "Monsoon"],
        "temp_range": (20, 32),
        "rainfall_range": (70, 120),
        "base_yield_quintal_per_acre": 10,
        "description": "Soybean is a vital oilseed crop thriving in fertile black and loamy soils with good drainage."
    },
    {
        "name": "Potato",
        "soil_types": ["Sandy", "Loamy", "Alluvial", "Silt"],
        "seasons": ["Rabi", "Winter"],
        "temp_range": (15, 24),
        "rainfall_range": (40, 80),
        "base_yield_quintal_per_acre": 100,
        "description": "Potato prefers loose, well-drained sandy loam soil and cool growing temperatures."
    },
    {
        "name": "Maize",
        "soil_types": ["Loamy", "Alluvial", "Black", "Sandy"],
        "seasons": ["Kharif", "Rabi", "Zaid"],
        "temp_range": (18, 32),
        "rainfall_range": (50, 100),
        "base_yield_quintal_per_acre": 25,
        "description": "Maize is a versatile cereal growing well in warm conditions and well-drained fertile soils."
    },
    {
        "name": "Onion",
        "soil_types": ["Loamy", "Alluvial", "Sandy"],
        "seasons": ["Rabi", "Kharif"],
        "temp_range": (13, 28),
        "rainfall_range": (40, 75),
        "base_yield_quintal_per_acre": 110,
        "description": "Onion demands friable sandy loam soil with good organic matter and non-flooding conditions."
    }
]


def safe_float(value, default):
    """
    Safely convert a value to float.

    Handles:
    - None
    - empty strings
    - invalid text
    - numeric strings
    - integers/floats
    """
    try:
        if value is None:
            return float(default)

        if isinstance(value, str) and not value.strip():
            return float(default)

        return float(value)

    except (TypeError, ValueError):
        return float(default)


def calculate_suitability_score(crop, soil_type, season, state):
    """Calculates agronomic soil and regional suitability score (0 - 100%)."""

    score = 50.0

    soil_type = soil_type or "Loamy"
    season = season or "Kharif"

    # Soil match
    soil_match = any(
        st.lower() in soil_type.lower()
        for st in crop["soil_types"]
    )

    if soil_match:
        score += 30.0
    else:
        score += 10.0

    # Season match
    season_match = any(
        s.lower() in season.lower() or "year-round" in s.lower()
        for s in crop["seasons"]
    )

    if season_match:
        score += 20.0
    else:
        score += 5.0

    return min(score, 98.0)


def calculate_market_score(modal_price):
    """Normalizes market price into a 0 - 100 benchmark score."""

    modal_price = safe_float(modal_price, 2600.0)

    if modal_price <= 0:
        return 50.0

    if modal_price >= 5000:
        return 95.0

    elif modal_price >= 3500:
        return 88.0

    elif modal_price >= 2200:
        return 78.0

    elif modal_price >= 1500:
        return 68.0

    else:
        return 55.0


def calculate_weather_score(season):
    """Calculates season/weather alignment score (0 - 100%)."""

    season = season or "Kharif"

    if season in ["Kharif", "Monsoon"]:
        return 92.0

    elif season in ["Rabi", "Winter"]:
        return 90.0

    else:
        return 85.0


def get_price_aware_crop_recommendations(
    soil_type="Loamy",
    season="Kharif",
    state="Maharashtra",
    district=None,
    acreage=1.0
):
    """
    Price-Aware Crop Recommendation Pipeline:

    1. Computes agronomic suitability score
    2. Fetches market prices
    3. Computes season/weather alignment
    4. Calculates combined weighted score
    5. Estimates potential revenue
    6. Saves recommendation history
    """

    # ---------------------------------------------------------
    # 1. SAFELY NORMALIZE INPUTS
    # ---------------------------------------------------------

    soil_type = soil_type or "Loamy"
    season = season or "Kharif"
    state = state or "Maharashtra"

    try:
        acreage = float(acreage)

        if acreage <= 0:
            acreage = 1.0

    except (TypeError, ValueError):
        acreage = 1.0

    # ---------------------------------------------------------
    # 2. GET CONFIGURATION WEIGHTS
    # ---------------------------------------------------------

    w_suitability = safe_float(
        getattr(Config, "WEIGHT_SUITABILITY", 0.60),
        0.60
    )

    w_market = safe_float(
        getattr(Config, "WEIGHT_MARKET", 0.25),
        0.25
    )

    w_weather = safe_float(
        getattr(Config, "WEIGHT_WEATHER", 0.15),
        0.15
    )

    # ---------------------------------------------------------
    # 3. FETCH MARKET PRICE DATA
    # ---------------------------------------------------------

    market_response = get_market_prices(
        state=state,
        district=district
    )

    if not isinstance(market_response, dict):
        market_response = {}

    prices_list = market_response.get("data") or []

    if not isinstance(prices_list, list):
        prices_list = []

    is_demo = market_response.get("is_demo_data", True)

    ranked_recommendations = []

    # ---------------------------------------------------------
    # 4. PROCESS EACH CROP
    # ---------------------------------------------------------

    for crop in CROP_KNOWLEDGE_BASE:

        crop_name = crop["name"]

        # -----------------------------------------------------
        # Find market price for this crop
        # -----------------------------------------------------

        matching_prices = []

        for p in prices_list:

            if not isinstance(p, dict):
                continue

            commodity = p.get("commodity")

            if commodity is None:
                continue

            if str(commodity).strip().lower() == crop_name.lower():
                matching_prices.append(p)

        # -----------------------------------------------------
        # Fallback price if market data is unavailable
        # -----------------------------------------------------

        if not matching_prices:

            matching_prices = [
                {
                    "commodity": crop_name,
                    "modal_price": 2600.0,
                    "min_price": 2200.0,
                    "max_price": 3000.0,
                    "market": "State APMC Benchmark",
                    "price_date": "2026-08-15"
                }
            ]

        p_info = matching_prices[0]

        # -----------------------------------------------------
        # SAFELY READ MARKET VALUES
        # -----------------------------------------------------

        modal_price = safe_float(
            p_info.get("modal_price"),
            2600.0
        )

        min_price = safe_float(
            p_info.get("min_price"),
            modal_price * 0.85
        )

        max_price = safe_float(
            p_info.get("max_price"),
            modal_price * 1.15
        )

        # Prevent invalid price ranges
        if min_price <= 0:
            min_price = modal_price * 0.85

        if max_price <= 0:
            max_price = modal_price * 1.15

        if max_price < min_price:
            min_price, max_price = max_price, min_price

        market_name = (
            p_info.get("market")
            or "State APMC Benchmark"
        )

        price_date = (
            p_info.get("price_date")
            or "Not available"
        )

        # -----------------------------------------------------
        # 5. COMPONENT SCORES
        # -----------------------------------------------------

        suitability_score = calculate_suitability_score(
            crop,
            soil_type,
            season,
            state
        )

        market_score = calculate_market_score(
            modal_price
        )

        weather_score = calculate_weather_score(
            season
        )

        # -----------------------------------------------------
        # 6. COMBINED SCORE
        # -----------------------------------------------------

        final_combined_score = round(
            (suitability_score * w_suitability)
            +
            (market_score * w_market)
            +
            (weather_score * w_weather),
            1
        )

        # -----------------------------------------------------
        # 7. RECOMMENDATION REASONS
        # -----------------------------------------------------

        reasons = []

        soil_match = any(
            st.lower() in soil_type.lower()
            for st in crop["soil_types"]
        )

        if soil_match:
            reasons.append(
                f"Ideal match for {soil_type} soil type"
            )
        else:
            reasons.append(
                f"Compatible with {soil_type} soil conditions"
            )

        season_match = any(
            s.lower() in season.lower()
            for s in crop["seasons"]
        )

        if season_match:
            reasons.append(
                f"Highly suited for {season} growing season"
            )
        else:
            reasons.append(
                f"Adaptable to {season} weather conditions"
            )

        if modal_price > 3000:

            reasons.append(
                f"Strong current market price "
                f"(₹{modal_price:,.0f}/quintal)"
            )

        elif modal_price > 2000:

            reasons.append(
                f"Stable market demand "
                f"(₹{modal_price:,.0f}/quintal)"
            )

        else:

            reasons.append(
                "Affordable seed/cultivation input cost"
            )

        # -----------------------------------------------------
        # 8. ESTIMATED YIELD
        # -----------------------------------------------------

        base_yield = safe_float(
            crop.get("base_yield_quintal_per_acre"),
            1.0
        )

        est_yield = base_yield * acreage

        # -----------------------------------------------------
        # 9. ESTIMATED REVENUE
        # -----------------------------------------------------

        est_min_rev = round(
            est_yield * min_price,
            0
        )

        est_max_rev = round(
            est_yield * max_price,
            0
        )

        est_modal_rev = round(
            est_yield * modal_price,
            0
        )

        # -----------------------------------------------------
        # 10. ADD RECOMMENDATION
        # -----------------------------------------------------

        ranked_recommendations.append({

            "crop_name": crop_name,

            "description": crop["description"],

            "final_combined_score": final_combined_score,

            "suitability_score": round(
                suitability_score,
                1
            ),

            "market_score": round(
                market_score,
                1
            ),

            "weather_score": round(
                weather_score,
                1
            ),

            "current_modal_price": modal_price,

            "min_price": min_price,

            "max_price": max_price,

            "unit": "₹/quintal",

            "market_name": market_name,

            "price_date": price_date,

            "reasons": reasons,

            "estimated_yield_quintals": est_yield,

            "potential_revenue_modal": est_modal_rev,

            "potential_revenue_range":
                f"₹{est_min_rev:,.0f} - ₹{est_max_rev:,.0f}",

            "disclaimer":
                "Potential market value is a price indicator only "
                "and does not guarantee farmer net profit."
        })

    # ---------------------------------------------------------
    # 11. SORT RECOMMENDATIONS
    # ---------------------------------------------------------

    ranked_recommendations.sort(
        key=lambda x: x["final_combined_score"],
        reverse=True
    )

    # ---------------------------------------------------------
    # 12. SAVE TOP RECOMMENDATION
    # ---------------------------------------------------------

    if ranked_recommendations:

        top = ranked_recommendations[0]

        try:

            history_rec = CropRecommendationHistory(
                soil_type=soil_type,
                season=season,
                state=state,
                recommended_crop=top["crop_name"],
                suitability_score=top["suitability_score"],
                combined_score=top["final_combined_score"]
            )

            db.session.add(history_rec)
            db.session.commit()

        except Exception as e:

            db.session.rollback()

            print(
                f"[Crop History Warning] {e}"
            )

    # ---------------------------------------------------------
    # 13. RETURN RESULT
    # ---------------------------------------------------------

    return {
        "recommendations": ranked_recommendations,

        "weights_used": {
            "suitability": w_suitability,
            "market": w_market,
            "weather": w_weather
        },

        "is_demo_data": is_demo
    }