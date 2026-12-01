"""
Mandi Price API market-price service.

This version resolves state/district/market/commodity names through the
AGMARKNET client instead of relying on a hand-written list of numeric IDs.

Install the dependency in your backend environment:
    python -m pip install --upgrade agmarknet pandas

The service only returns prices supplied by AGMARKNET. It does not replace
missing prices with yesterday's price or fabricate a report date.
"""

from datetime import date as date_type, datetime, timedelta
import logging
import requests

from backend.database.db import db
from backend.database.models import MarketPrice

try:
    from agmarknet import Agmarknet
except ImportError:  # Keep the module importable so the error can be returned clearly.
    Agmarknet = None


logger = logging.getLogger(__name__)
_agmarknet_client = None


def _client():
    """Create one reusable AGMARKNET client."""
    global _agmarknet_client

    if Agmarknet is None:
        raise RuntimeError(
            "The 'agmarknet' package is not installed. Run: "
            "python -m pip install --upgrade agmarknet pandas"
        )

    if _agmarknet_client is None:
        _agmarknet_client = Agmarknet()

    return _agmarknet_client


def _clean(value):
    """Convert pandas/numpy values into JSON/database-friendly Python values."""
    if value is None:
        return None

    try:
        # pandas.NaT / numpy.nan / pandas.NA
        if value != value:
            return None
    except (TypeError, ValueError):
        pass

    if hasattr(value, "to_pydatetime"):
        value = value.to_pydatetime()

    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d")

    if isinstance(value, date_type):
        return value.strftime("%Y-%m-%d")

    text = str(value).strip()
    if text.lower() in {"", "none", "nan", "nat", "null", "<na>"}:
        return None

    return value


def _field(record, *names):
    """Find a field using common AGMARKNET spelling variations."""
    normalized = {
        str(key).strip().casefold().replace(" ", "_"): value
        for key, value in record.items()
    }

    for name in names:
        key = name.strip().casefold().replace(" ", "_")
        if key in normalized:
            value = _clean(normalized[key])
            if value is not None:
                return value

    return None


def _as_float(value):
    value = _clean(value)
    if value is None:
        return None

    try:
        result = float(str(value).replace(",", "").replace("₹", "").strip())
        return result if result >= 0 else None
    except (TypeError, ValueError):
        return None


def _as_records(result):
    """Convert a pandas DataFrame or list of dictionaries to records."""
    if result is None:
        return []

    if hasattr(result, "empty") and hasattr(result, "to_dict"):
        if result.empty:
            return []
        return result.to_dict(orient="records")

    if isinstance(result, dict):
        for key in ("records", "data", "results"):
            value = result.get(key)
            if isinstance(value, list):
                return [row for row in value if isinstance(row, dict)]
        return []

    if isinstance(result, list):
        return [row for row in result if isinstance(row, dict)]

    return []


def _normalise_report_date(value):
    value = _clean(value)
    if value is None:
        return None

    if isinstance(value, str):
        text = value.strip()
        for fmt in (
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%Y/%m/%d",
            "%d %b %Y",
            "%d %B %Y",
        ):
            try:
                return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue

        # Handle ISO timestamps.
        try:
            return datetime.fromisoformat(text.replace("Z", "+00:00")).strftime(
                "%Y-%m-%d"
            )
        except ValueError:
            return None

    if isinstance(value, (datetime, date_type)):
        return value.strftime("%Y-%m-%d")

    return None


def normalize_agmarknet_records(
    records,
    state=None,
    district=None,
    market=None,
    commodity=None,
):
    """Normalise real AGMARKNET report rows into the application's schema."""
    normalized = []

    for record in records:
        commodity_name = _field(
            record, "cmdt_name", "commodity_name", "commodity", "commodity_name"
        ) or commodity

        report_date = _normalise_report_date(
            _field(
                record,
                "arrival_date",
                "reported_date",
                "price_date",
                "date",
                "arrival date",
            )
        )

        modal_price = _as_float(
            _field(
                record,
                "modal_price",
                "modal price",
                "model_price",
                "model price",
                "as_on_price",
            )
        )

        # Never present a missing/previous-day value as the requested day's price.
        if modal_price is None or report_date is None:
            continue

        normalized.append(
            {
                "commodity": str(commodity_name or "Unknown"),
                "variety": _field(record, "variety_name", "variety") or "Not reported",
                "grade": _field(record, "grade_name", "grade") or "Not reported",
                "state": str(_field(record, "state_name", "state") or "Unknown"),
                "district": str(_field(record, "district_name", "district") or "Unknown"),
                "market": str(_field(record, "market_name", "market") or "Unknown"),
                "min_price": _as_float(
                    _field(record, "min_price", "minimum_price", "min price")
                ),
                "max_price": _as_float(
                    _field(record, "max_price", "maximum_price", "max price")
                ),
                "modal_price": modal_price,
                "unit": "₹/quintal",
                "price_date": report_date,
                "source": "Mandi Price API",
                "is_live": False,
                "is_cached": False,
                "arrival": _field(
                    record, "arrival", "arrivals", "arrival_qty", "arrival_quantity"
                ),
                "previous_price": _as_float(
                    _field(record, "one_day_ago_price", "previous_price")
                ),
                "two_day_ago_price": _as_float(
                    _field(record, "two_day_ago_price")
                ),
                "trend": _field(record, "trend"),
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
        )

    return normalized


def fetch_agmarknet_market_data(
    state=None, district=None, market=None, commodity=None, variety=None, date=None,
):
    """Fetch real daily prices for a state/commodity; location fallback is handled later.

    The upstream public API currently supports state and commodity reliably. We
    intentionally keep all rows from that response so the caller can try the
    selected market, then district, then state without inventing a location.
    Returns [] for a successful empty response and None on request failure.
    """
    if not state or state.strip().casefold() == "all":
        return None
    if not commodity or commodity.strip().casefold() == "all":
        return None

    try:
        response = requests.get(
            "https://mandi-api.onrender.com/v1/prices",
            params={"state": state.strip(), "commodity": commodity.strip()},
            timeout=12,
        )
        response.raise_for_status()
        payload = response.json()
        raw_rows = payload.get("data", []) if isinstance(payload, dict) else []
        if not isinstance(raw_rows, list):
            return None
        normalized = normalize_agmarknet_records(
            [row for row in raw_rows if isinstance(row, dict)],
            state=state, commodity=commodity,
        )
        # Keep only the requested state and commodity, never overwrite actual
        # district/market names with the user's requested values.
        def same(value, wanted):
            if not wanted or wanted.strip().casefold() == "all":
                return True
            actual = str(value or "").strip().casefold()
            wanted = wanted.strip().casefold()
            return actual != "unknown" and (wanted in actual or actual in wanted)

        normalized = [r for r in normalized
                      if same(r.get("state"), state)
                      and same(r.get("commodity"), commodity)
                      and same(r.get("variety"), variety)]
        return sorted(normalized, key=lambda r: r.get("price_date") or "", reverse=True)
    except Exception as error:
        logger.warning("Mandi Price API request failed: %s", error)
        return None


def _location_matches(value, wanted):
    """Case-insensitive partial match for mandi names supplied by users."""
    if not wanted or wanted.strip().casefold() in {"all", "any", ""}:
        return True
    actual = str(value or "").strip().casefold()
    wanted = wanted.strip().casefold()
    return actual not in {"", "unknown", "none"} and (wanted in actual or actual in wanted)


def _latest_rows(rows, requested_date=None):
    """Prefer requested date if available; otherwise return the newest report date."""
    if not rows:
        return []
    if requested_date:
        exact = [r for r in rows if r.get("price_date") == requested_date]
        if exact:
            return exact
    newest = max((r.get("price_date") or "" for r in rows), default="")
    return [r for r in rows if r.get("price_date") == newest]


def get_latest_available_market_price(
    state=None, district=None, market=None, commodity=None, variety=None, days_back=7,
):
    """Return latest matching reported rows with honest location/date labels."""
    result = get_market_prices(state, district, market, commodity, variety)
    return result.get("data", []) if result.get("success") else None


def get_market_prices(
    state=None, district=None, market=None, commodity=None, variety=None, date=None,
):
    """Return current available reported prices with transparent geographic fallback.

    Search order: selected market -> selected district -> entire state. Within the
    first level that has matching records, prefer the selected date if present;
    otherwise show the newest reported date and clearly explain the fallback.
    """
    requested_date = (date or datetime.now().strftime("%Y-%m-%d")).strip()
    try:
        datetime.strptime(requested_date, "%Y-%m-%d")
    except ValueError:
        requested_date = datetime.now().strftime("%Y-%m-%d")

    records = fetch_agmarknet_market_data(
        state=state, commodity=commodity, date=requested_date,
    )
    base = {"source": "Mandi Price API (Government mandi data)",
            "is_live": False, "is_cached": False,
            "requested_date": requested_date}
    if records is None:
        return {"success": False, "status": "error", "data": [], **base,
                "message": "Could not retrieve mandi data. Check your internet connection and try again."}
    if not records:
        return {"success": True, "status": "no_data", "data": [], **base,
                "message": "No reported prices were returned for this state and commodity. Try another crop or state."}

    # Never claim a row belongs to a requested market if its actual market is unknown.
    level = "state"
    candidates = records
    if market and market.strip().casefold() not in {"all", "any"}:
        exact_market = [r for r in records if _location_matches(r.get("market"), market)
                        and (not district or _location_matches(r.get("district"), district))]
        if exact_market:
            candidates, level = exact_market, "market"
    if level == "state" and district and district.strip().casefold() not in {"all", "any"}:
        district_rows = [r for r in records if _location_matches(r.get("district"), district)]
        if district_rows:
            candidates, level = district_rows, "district"

    selected = _latest_rows(candidates, requested_date)
    if not selected:
        return {"success": True, "status": "no_data", "data": [], **base,
                "message": "No usable reported price records were found for these filters."}

    newest_date = max(r.get("price_date", "") for r in selected)
    exact_date = newest_date == requested_date
    requested_market_matched = (level == "market" or not market or market.strip().casefold() in {"all", "any"})
    requested_district_matched = (level in {"market", "district"} or not district or district.strip().casefold() in {"all", "any"})
    fallback_used = not (requested_market_matched and requested_district_matched)

    for row in selected:
        row["is_live"] = False  # Daily reported data is not tick-by-tick live.
        row["is_cached"] = False
        row["source"] = base["source"]
        row["data_status"] = "reported" if exact_date else "latest_available"
        row["location_match"] = level

    sync_market_prices_to_db(selected)
    if fallback_used and not exact_date:
        message = (f"No exact match was found for {market or district}. Showing the latest available "
                   f"{commodity} report from {selected[0].get('market', 'the returned market')} "
                   f"dated {newest_date}. This is not a quote for the requested market or date.")
    elif fallback_used:
        message = (f"No report matched the requested market. Showing prices from {level} level; "
                   f"the actual market name and report date are shown on each result.")
    elif not exact_date:
        message = (f"No report was found for {requested_date}. Showing the latest available report "
                   f"dated {newest_date}; this is not today's price unless the dates match.")
    else:
        message = (f"Reported mandi prices for {newest_date}. Daily reported data is not tick-by-tick live pricing.")

    return {"success": True,
            "status": "stale" if (not exact_date or fallback_used) else "live",
            "data": selected, **base,
            "latest_available_date": newest_date,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "message": message}


def sync_market_prices_to_db(records):
    """Save valid reported prices for historical trends; never save undated rows."""
    try:
        for row in records:
            price = _as_float(row.get("modal_price"))
            report_date = _normalise_report_date(row.get("price_date"))

            if price is None or report_date is None:
                continue

            existing = MarketPrice.query.filter_by(
                commodity=row["commodity"],
                state=row["state"],
                market=row["market"],
                price_date=report_date,
            ).first()

            if existing:
                existing.modal_price = price
                if row.get("min_price") is not None:
                    existing.min_price = float(row["min_price"])
                if row.get("max_price") is not None:
                    existing.max_price = float(row["max_price"])
                if hasattr(existing, "updated_at"):
                    existing.updated_at = datetime.utcnow()
            else:
                new_entry = MarketPrice(
                    commodity=row["commodity"],
                    variety=row.get("variety") or "Not reported",
                    state=row["state"],
                    district=row["district"],
                    market=row["market"],
                    min_price=(
                        float(row["min_price"])
                        if row.get("min_price") is not None
                        else 0.0
                    ),
                    max_price=(
                        float(row["max_price"])
                        if row.get("max_price") is not None
                        else 0.0
                    ),
                    modal_price=price,
                    unit=row.get("unit") or "₹/quintal",
                    price_date=report_date,
                    source="Mandi Price API",
                    is_demo_data=False,
                )
                db.session.add(new_entry)

        db.session.commit()

    except Exception as error:
        db.session.rollback()
        logger.warning("Market-price database sync failed: %s", error)


def get_historical_market_prices(
    commodity="Tomato",
    state="Karnataka",
    district=None,
    timeframe="30d",
):
    """Return stored Mandi Price API observations; no sample values are generated."""
    if not commodity or commodity.strip().casefold() == "all":
        return {
            "success": True,
            "commodity": commodity or "All",
            "state": state or "All India",
            "timeframe": timeframe,
            "current_modal_price": None,
            "previous_modal_price": None,
            "percentage_change": None,
            "trend": None,
            "history": [],
            "unit": "₹/quintal",
            "is_live": False,
            "message": "Select a commodity to view its historical prices.",
        }

    query = MarketPrice.query.filter(
        MarketPrice.commodity.ilike(f"%{commodity.strip()}%")
    )

    if state and state.strip().casefold() != "all":
        query = query.filter(MarketPrice.state.ilike(f"%{state.strip()}%"))

    if district and district.strip():
        query = query.filter(
            MarketPrice.district.ilike(f"%{district.strip()}%")
        )

    try:
        days_by_timeframe = {"7d": 7, "30d": 30, "3m": 90, "6m": 180}
        days = days_by_timeframe.get(str(timeframe).lower(), 30)
        cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        query = query.filter(MarketPrice.price_date >= cutoff)
    except Exception:
        pass

    db_records = query.order_by(MarketPrice.price_date.asc()).all()
    history = []

    for record in db_records:
        price = _as_float(getattr(record, "modal_price", None))
        report_date = _normalise_report_date(getattr(record, "price_date", None))
        if price is None or report_date is None:
            continue

        history.append(
            {
                "date": report_date,
                "modal_price": price,
                "min_price": _as_float(getattr(record, "min_price", None)),
                "max_price": _as_float(getattr(record, "max_price", None)),
            }
        )

    if not history:
        return {
            "success": True,
            "commodity": commodity,
            "state": state or "All India",
            "timeframe": timeframe,
            "current_modal_price": None,
            "previous_modal_price": None,
            "percentage_change": None,
            "trend": None,
            "history": [],
            "unit": "₹/quintal",
            "is_live": False,
            "message": "No historical market-price data is stored for these filters.",
        }

    current_price = history[-1]["modal_price"]
    previous_price = history[-2]["modal_price"] if len(history) > 1 else None

    if previous_price is None or previous_price == 0:
        percentage_change = None
        trend = "unchanged"
    else:
        percentage_change = round(
            ((current_price - previous_price) / previous_price) * 100, 2
        )
        trend = (
            "up" if percentage_change > 0
            else "down" if percentage_change < 0
            else "unchanged"
        )

    return {
        "success": True,
        "commodity": commodity,
        "state": state or "All India",
        "timeframe": timeframe,
        "current_modal_price": current_price,
        "previous_modal_price": previous_price,
        "percentage_change": percentage_change,
        "trend": trend,
        "history": history,
        "unit": "₹/quintal",
        "is_live": False,
    }


def _filter_table(filters, candidates):
    """Read a filter table from the SDK's FilterTables object/dict."""
    for candidate in candidates:
        try:
            value = getattr(filters, candidate)
            if value is not None:
                return value
        except Exception:
            pass

        try:
            value = filters[candidate]
            if value is not None:
                return value
        except Exception:
            pass

    return None


def _table_records(table):
    if table is None:
        return []

    if hasattr(table, "empty") and hasattr(table, "to_dict"):
        if table.empty:
            return []
        return table.to_dict(orient="records")

    if isinstance(table, list):
        return [row for row in table if isinstance(row, dict)]

    return []


def _names_from_filter_table(table, name_fields):
    names = set()

    for row in _table_records(table):
        for field in name_fields:
            value = _field(row, field)
            if value is not None and str(value).strip():
                names.add(str(value).strip())
                break

    return sorted(names, key=str.casefold)


def get_available_commodities():
    """Convenience list for the UI; API data coverage may vary by commodity."""
    return ["Tomato", "Rice", "Wheat", "Onion", "Potato", "Cotton", "Soybean", "Maize", "Groundnut", "Chilli", "Garlic"]


def get_available_markets(state=None):
    """Markets are returned from the price query; no complete market directory is exposed."""
    return []
