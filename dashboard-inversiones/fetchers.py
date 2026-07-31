"""
fetchers.py — All API calls for the investment dashboard.
"""

import requests
import yfinance as yf
import pandas as pd
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Optional, Tuple
import streamlit as st
import time


# ---------------------------------------------------------------------------
# FX Rates
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300)
def get_fx_rates() -> dict:
    """
    Fetch CLP/USD and EUR/USD rates via yfinance (real-time quotes).
    Returns dict with keys: CLP_USD (CLP per 1 USD), EUR_USD (USD per 1 EUR).
    """
    result = {"CLP_USD": None, "EUR_USD": None, "error": None}
    try:
        clp_hist = yf.Ticker("USDCLP=X").history(period="2d")
        eur_hist = yf.Ticker("EURUSD=X").history(period="2d")
        if not clp_hist.empty:
            result["CLP_USD"] = float(clp_hist["Close"].iloc[-1])
        if not eur_hist.empty:
            result["EUR_USD"] = float(eur_hist["Close"].iloc[-1])
    except Exception as e:
        result["error"] = f"FX error: {e}"
        result["CLP_USD"] = 970.0
        result["EUR_USD"] = 1.13
    return result


# ---------------------------------------------------------------------------
# Fintual
# ---------------------------------------------------------------------------

def _fintual_cookies(session_cookie: str) -> dict:
    return {"_fintual_session_cookie": session_cookie}


@st.cache_data(ttl=3600)
def get_goal_history(investments_tuple: tuple, deposited: float, start_date: str) -> list:
    """
    Reconstruct daily portfolio value from underlying real_asset prices.
    investments_tuple: tuple of tuples ((weight, asset_id), ...)
    Returns list of {date, value} dicts in the same currency as deposited.
    """
    investments = [{"weight": w, "asset_id": aid} for w, aid in investments_tuple]
    to_date = datetime.today().strftime("%Y-%m-%d")
    asset_prices: dict = {}
    for inv in investments:
        aid = inv["asset_id"]
        try:
            resp = requests.get(
                f"https://fintual.cl/api/real_assets/{aid}/days",
                params={"from_date": start_date, "to_date": to_date},
                timeout=15,
            )
            if resp.status_code == 200:
                asset_prices[aid] = {
                    d["attributes"]["date"]: float(d["attributes"]["price"])
                    for d in resp.json().get("data", [])
                }
        except Exception:
            pass

    all_dates = sorted(set().union(*[p.keys() for p in asset_prices.values()]))
    if not all_dates:
        return []

    first_date = all_dates[0]
    start_prices = {aid: p[first_date] for aid, p in asset_prices.items() if first_date in p}

    history = []
    for date in all_dates:
        daily_factor = sum(
            inv["weight"] * (asset_prices[inv["asset_id"]].get(date, 0) / start_prices[inv["asset_id"]])
            for inv in investments
            if inv["asset_id"] in start_prices and start_prices[inv["asset_id"]] != 0
        )
        history.append({"date": date, "value": round(deposited * daily_factor, 0)})
    return history


def _fintual_daily_return(investments: list, days: int = 2) -> Optional[float]:
    """
    Estimate daily return as weighted average of underlying real_asset price changes.
    investments: list of {"weight": float, "asset_id": int}
    """
    to_date = datetime.today().strftime("%Y-%m-%d")
    from_date = (datetime.today() - timedelta(days=days + 5)).strftime("%Y-%m-%d")
    try:
        total_return = 0.0
        for inv in investments:
            asset_id = inv.get("asset_id")
            weight = inv.get("weight", 0)
            resp = requests.get(
                f"https://fintual.cl/api/real_assets/{asset_id}/days",
                params={"from_date": from_date, "to_date": to_date},
                timeout=15,
            )
            if resp.status_code != 200:
                return None
            day_data = resp.json().get("data", [])
            if len(day_data) < 2:
                return None
            prices = [float(d["attributes"]["price"]) for d in day_data]
            prev, curr = prices[-2], prices[-1]
            if prev and prev != 0:
                total_return += weight * ((curr - prev) / prev) * 100
        return total_return
    except Exception:
        return None


@st.cache_data(ttl=300)
def get_fintual_data(session_cookie: str) -> dict:
    """
    Fetch Fintual portfolio data using browser session cookie.

    Returns dict:
        portfolios: list of {name, id, current_value, deposits, profit_sum,
                              daily_return_pct, cumulative_return_pct, history}
        total_clp: sum of all portfolio values
        error: None or error message
    """
    result = {"portfolios": [], "total_clp": 0.0, "error": None}

    if not session_cookie:
        result["error"] = "Fintual session cookie not configured."
        return result

    cookies = _fintual_cookies(session_cookie)
    try:
        resp = requests.get(
            "https://fintual.cl/api/goals",
            cookies=cookies,
            timeout=15,
        )
        if resp.status_code == 401:
            result["error"] = "Sesión de Fintual expirada — actualiza fintual.session_cookie en secrets."
            return result
        resp.raise_for_status()
        portfolios = resp.json().get("data", [])
    except Exception as e:
        result["error"] = str(e)
        return result

    if not portfolios:
        result["error"] = "Fintual no devolvió portfolios."
        return result

    total = 0.0
    parsed = []
    for p in portfolios:
        attrs = p.get("attributes", {})
        pid = p.get("id")

        name = attrs.get("name", f"Portfolio {pid}")
        current_value = float(attrs.get("nav") or 0)
        deposits = float(attrs.get("deposited") or 0)
        profit_sum = float(attrs.get("profit") or 0)
        investments = attrs.get("investments", [])

        daily_return_pct = _fintual_daily_return(investments)

        cumulative_return_pct = None
        if deposits and deposits != 0:
            cumulative_return_pct = (profit_sum / deposits) * 100

        start_date = attrs.get("created_at", "")[:10]
        inv_tuple = tuple((i["weight"], i["asset_id"]) for i in investments)
        history = get_goal_history(inv_tuple, deposits, start_date) if inv_tuple and start_date else []

        total += current_value
        parsed.append(
            {
                "name": name,
                "id": pid,
                "current_value": current_value,
                "deposits": deposits,
                "profit_sum": profit_sum,
                "daily_return_pct": daily_return_pct,
                "cumulative_return_pct": cumulative_return_pct,
                "start_date": start_date,
                "investments": investments,
                "history": history,
            }
        )

    result["portfolios"] = parsed
    result["total_clp"] = total
    return result


# ---------------------------------------------------------------------------
# Falabella (BTG)
# ---------------------------------------------------------------------------

@st.cache_data(ttl=300)
def get_falabella_data(num_shares: int) -> dict:
    """
    Fetch Falabella stock data from Yahoo Finance.

    Returns dict:
        current_price: float (CLP)
        total_value: float (CLP)
        daily_return_pct: float or None
        cumulative_return_pct: None (no cost basis available)
        history: list of {date, value}  (60-day total portfolio value history)
        error: None or message
    """
    result = {
        "current_price": None,
        "total_value": None,
        "daily_return_pct": None,
        "cumulative_return_pct": None,
        "history": [],
        "error": None,
    }

    if not num_shares or num_shares <= 0:
        result["error"] = "Number of Falabella shares not configured."
        return result

    try:
        ticker = yf.Ticker("FALABELLA.SN")
        # Fetch 65 days to ensure 60 trading days
        hist = ticker.history(period="65d", interval="1d")

        if hist.empty:
            result["error"] = "No data returned for FALABELLA.SN from Yahoo Finance."
            return result

        latest = hist.iloc[-1]
        current_price = float(latest["Close"])
        total_value = current_price * num_shares

        # Daily return
        if len(hist) >= 2:
            prev_close = float(hist.iloc[-2]["Close"])
            if prev_close != 0:
                result["daily_return_pct"] = ((current_price - prev_close) / prev_close) * 100

        result["current_price"] = current_price
        result["total_value"] = total_value

        # Build 60-day history as portfolio value
        history = []
        for date_idx, row in hist.iterrows():
            date_str = date_idx.strftime("%Y-%m-%d")
            portfolio_val = float(row["Close"]) * num_shares
            history.append({"date": date_str, "value": portfolio_val})

        result["history"] = history

    except Exception as e:
        result["error"] = f"Error fetching Falabella data: {e}"

    return result


# ---------------------------------------------------------------------------
# IBKR Flex Queries
# ---------------------------------------------------------------------------

def _ibkr_send_request(token: str, query_id: str) -> Optional[str]:
    """
    Step 1 of IBKR Flex Query: submit request and get ReferenceCode.
    """
    url = (
        "https://gdcdyn.interactivebrokers.com/Universal/servlet/"
        f"FlexStatementService.SendRequest?t={token}&q={query_id}&v=3"
    )
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        status = root.findtext("Status")
        if status == "Success":
            return root.findtext("ReferenceCode")
        return None
    except Exception:
        return None


def _ibkr_get_statement(reference_code: str, token: str) -> Optional[str]:
    """
    Step 2 of IBKR Flex Query: retrieve the XML statement using ReferenceCode.
    Polls up to 5 times with 3-second delays (IBKR may take a few seconds to generate).
    """
    url = (
        "https://gdcdyn.interactivebrokers.com/Universal/servlet/"
        f"FlexStatementService.GetStatement?q={reference_code}&t={token}&v=3"
    )
    for attempt in range(5):
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
            # Actual data response has root tag FlexQueryResponse
            if root.tag == "FlexQueryResponse":
                return resp.text
            status = root.findtext("Status")
            if status == "Success":
                return resp.text
            if status in ("Processing", "Pending"):
                time.sleep(3)
                continue
            return None
        except Exception:
            if attempt < 4:
                time.sleep(3)
    return None


def _parse_ibkr_xml(xml_text: str) -> dict:
    """
    Parse IBKR Flex Query XML to extract positions and net liquidation value.
    Returns dict with positions list and net_liquidation_value.
    """
    result = {"positions": [], "net_liquidation_eur": None, "net_liquidation_usd": None}
    try:
        root = ET.fromstring(xml_text)

        # Net Liquidation value from EquitySummaryByReportDateInBase or AccountInformation
        for summary in root.iter("EquitySummaryByReportDateInBase"):
            total = summary.get("total")
            if total:
                result["net_liquidation_usd"] = float(total)
                break

        # Also try CashReportCurrency or PortfolioModelAllocation
        if result["net_liquidation_usd"] is None:
            for acc in root.iter("AccountInformation"):
                nlv = acc.get("netLiquidation")
                if nlv:
                    result["net_liquidation_usd"] = float(nlv)
                    break

        # Open positions
        total_market_value_usd = 0.0
        for pos in root.iter("OpenPosition"):
            symbol = pos.get("symbol", "")
            position_size = pos.get("position")
            market_price = pos.get("markPrice") or pos.get("closePrice")
            market_value = pos.get("positionValue") or pos.get("value")
            currency = pos.get("currency", "USD")
            description = pos.get("description") or pos.get("securityID") or symbol
            unrealized_pnl = pos.get("unrealizedPnl") or pos.get("fifoPnlUnrealized")
            cost_basis_price = pos.get("costBasisPrice")
            fx_rate = pos.get("fxRateToBase")
            pct_return = None
            if market_price and cost_basis_price:
                try:
                    mp = float(market_price)
                    cbp = float(cost_basis_price)
                    if cbp != 0:
                        pct_return = ((mp - cbp) / cbp) * 100
                except Exception:
                    pass

            mv_float = float(market_value) if market_value else None
            if mv_float and fx_rate:
                try:
                    total_market_value_usd += mv_float * float(fx_rate)
                except Exception:
                    pass

            result["positions"].append(
                {
                    "symbol": symbol,
                    "description": description,
                    "position": float(position_size) if position_size else None,
                    "market_price": float(market_price) if market_price else None,
                    "market_value": mv_float,
                    "currency": currency,
                    "unrealized_pnl": float(unrealized_pnl) if unrealized_pnl else None,
                    "cumulative_return_pct": pct_return,
                }
            )

        # Fallback NLV: sum of positions converted to USD
        if result["net_liquidation_usd"] is None and total_market_value_usd > 0:
            result["net_liquidation_usd"] = round(total_market_value_usd, 2)

    except Exception:
        pass

    return result


@st.cache_data(ttl=300)
def get_ibkr_data(token: str, query_id: str) -> Optional[dict]:
    """
    Fetch IBKR portfolio data via Flex Query.

    Returns None if IBKR not configured.
    Returns dict:
        positions: list of position dicts
        net_liquidation_usd: float or None
        net_liquidation_eur: float or None
        error: None or message
    """
    if not token or not query_id:
        return None  # IBKR not configured — caller should handle gracefully

    result = {
        "positions": [],
        "net_liquidation_usd": None,
        "net_liquidation_eur": None,
        "error": None,
    }

    ref_code = _ibkr_send_request(token, query_id)
    if not ref_code:
        result["error"] = (
            "Could not initiate IBKR Flex Query. "
            "Check your token and query_id in secrets."
        )
        return result

    # IBKR needs a moment to generate the report
    time.sleep(3)

    xml_text = _ibkr_get_statement(ref_code, token)
    if not xml_text:
        result["error"] = "IBKR Flex Query timed out or returned an error."
        return result

    parsed = _parse_ibkr_xml(xml_text)
    result["positions"] = parsed["positions"]
    result["net_liquidation_usd"] = parsed["net_liquidation_usd"]
    result["net_liquidation_eur"] = parsed["net_liquidation_eur"]
    return result
