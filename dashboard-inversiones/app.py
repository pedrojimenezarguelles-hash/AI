"""
app.py — Dashboard Inversiones (diseño nativo Streamlit)
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, date, timedelta

from fetchers import get_fx_rates, get_fintual_data, get_falabella_data, get_ibkr_data
from history import save_snapshot, load_history

st.set_page_config(
    page_title="Inversiones · Perico",
    page_icon="📈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Ocultar menú hamburguesa
st.markdown("<style>#MainMenu,footer{visibility:hidden}</style>", unsafe_allow_html=True)

# ── Constantes ────────────────────────────────────────────────────────────────
COL_POS = "#7fb876"
COL_NEG = "#d97757"
INVEST_INIT_USD = {"Acciones": 5_613.0}

# ── Helpers ───────────────────────────────────────────────────────────────────
def _read_secret(s, k, d=None):
    try: return st.secrets[s][k]
    except: return d

def fmt_usd(v):
    if v is None: return "—"
    return f"US$ {float(v):,.2f}"

def fmt_clp(v):
    if v is None: return "—"
    return f"$ {int(v):,}".replace(",", ".")

def fmt_eur(v):
    if v is None: return "—"
    return f"€ {float(v):,.2f}"

def fmt_pct(v):
    if v is None: return "—"
    sign = "+" if v >= 0 else ""
    return f"{sign}{v:.2f}%"

def fmt_compact(n):
    if n is None: return "—"
    a = abs(n)
    if a >= 1e6: return f"{n/1e6:.1f}M"
    if a >= 1e3: return f"{n/1e3:.0f}k"
    return f"{n:.0f}"

# ── Secrets ───────────────────────────────────────────────────────────────────
fintual_cookie = _read_secret("fintual", "session_cookie", "")
fab_shares      = int(_read_secret("portfolio", "falabella_shares", 0))
fin_stocks_usd  = float(_read_secret("portfolio", "fintual_stocks_usd", 0))
ibkr_token      = _read_secret("ibkr", "flex_token", "")
ibkr_qid        = _read_secret("ibkr", "flex_query_id", "")

# ── Fetch data ────────────────────────────────────────────────────────────────
with st.spinner("Actualizando datos..."):
    fx   = get_fx_rates()
    fin  = get_fintual_data(fintual_cookie)
    fab  = get_falabella_data(fab_shares)
    ibkr = get_ibkr_data(ibkr_token, ibkr_qid)

clp_usd = fx.get("CLP_USD") or 970.0
eur_usd = fx.get("EUR_USD") or 1.13
eur_clp = clp_usd * eur_usd

# ── Totales ───────────────────────────────────────────────────────────────────
fin_clp      = fin.get("total_clp", 0.0) or 0.0
fab_clp      = fab.get("total_value", 0.0) or 0.0
ibkr_usd_val = 0.0
if ibkr and not ibkr.get("error"):
    ibkr_usd_val = ibkr.get("net_liquidation_usd") or 0.0

fin_portfolios = fin.get("portfolios", []) if not fin.get("error") else []
total_usd = fin_clp / clp_usd + fab_clp / clp_usd + ibkr_usd_val + fin_stocks_usd

# ── Guardar snapshot ─────────────────────────────────────────────────────────
try:
    save_snapshot({
        "date": datetime.today().strftime("%Y-%m-%d"),
        "total_usd": total_usd,
        "fintual_clp": fin_clp,
        "falabella_clp": fab_clp,
        "ibkr_usd": ibkr_usd_val or None,
        "clp_usd_rate": clp_usd,
        "eur_usd_rate": eur_usd,
    })
except Exception:
    pass

# ── Historial y deltas ────────────────────────────────────────────────────────
hist_df = load_history()

def _prev_val(col):
    if hist_df.empty or len(hist_df) < 2: return None
    v = hist_df.sort_values("date").iloc[-2].get(col)
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else float(v)

def _val_before(col, before_date: str):
    if hist_df.empty: return None
    sub = hist_df[hist_df["date"] < before_date]
    if sub.empty: return None
    v = sub.sort_values("date").iloc[-1].get(col)
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else float(v)

prev_total    = _prev_val("total_usd")
day_delta_usd = (total_usd - prev_total) if prev_total else None
day_delta_pct = ((day_delta_usd / prev_total) * 100) if (prev_total and day_delta_usd is not None) else None

today_d    = date.today()
month_base = _val_before("total_usd", today_d.replace(day=1).strftime("%Y-%m-%d"))
month_pct  = ((total_usd - month_base) / month_base * 100) if month_base else None
ytd_base   = _val_before("total_usd", today_d.replace(month=1, day=1).strftime("%Y-%m-%d"))
ytd_pct    = ((total_usd - ytd_base) / ytd_base * 100) if ytd_base else None

# ══════════════════════════════════════════════════════════════════════════════
# RENDER
# ══════════════════════════════════════════════════════════════════════════════

# ── Header ────────────────────────────────────────────────────────────────────
col_title, col_refresh = st.columns([6, 1])
with col_title:
    st.markdown(f"### 📈 Patrimonio consolidado")
    st.caption(f"Actualizado: {datetime.now().strftime('%d %b · %H:%M')}")
with col_refresh:
    st.write("")
    if st.button("↺", help="Actualizar datos"):
        st.cache_data.clear()
        st.rerun()

st.divider()

# ── Hero: total patrimonio ─────────────────────────────────────────────────────
delta_str = None
if day_delta_pct is not None:
    sign = "+" if day_delta_usd >= 0 else ""
    delta_str = f"{sign}US$ {fmt_compact(day_delta_usd)} hoy ({fmt_pct(day_delta_pct)})"

st.metric(
    label="Total Patrimonio",
    value=fmt_usd(total_usd),
    delta=delta_str,
)

# ── Quick stats ───────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Mes", fmt_pct(month_pct) if month_pct else "—")
with c2:
    st.metric("YTD", fmt_pct(ytd_pct) if ytd_pct else "—")
with c3:
    st.metric("USD/CLP", f"{clp_usd:,.0f}")

st.divider()

# ── Tipos de cambio ───────────────────────────────────────────────────────────
with st.expander("Tipos de cambio"):
    fx1, fx2, fx3 = st.columns(3)
    with fx1: st.metric("USD/CLP", f"{clp_usd:,.0f}")
    with fx2: st.metric("EUR/USD", f"{eur_usd:.4f}")
    with fx3: st.metric("EUR/CLP", f"{eur_clp:,.0f}")

# ── Cuentas ───────────────────────────────────────────────────────────────────
st.subheader("Cuentas")

for p in fin_portfolios:
    profit   = p["current_value"] - p["deposits"]
    prof_pct = (profit / p["deposits"] * 100) if p["deposits"] else None
    is_apv   = "APV" in p["name"].upper()
    badge    = "🏦 APV-B" if is_apv else "💰 Colchón"
    with st.container(border=True):
        ca, cb = st.columns([3, 2])
        with ca:
            st.markdown(f"**{p['name']}** · {badge}")
            st.caption("Fintual")
        with cb:
            st.metric(
                "Valor actual",
                fmt_clp(p["current_value"]),
                delta=f"{fmt_pct(prof_pct)} desde inicio" if prof_pct else None,
            )

if fin_stocks_usd > 0:
    profit_s = fin_stocks_usd - INVEST_INIT_USD["Acciones"]
    pct_s    = (profit_s / INVEST_INIT_USD["Acciones"] * 100)
    with st.container(border=True):
        ca, cb = st.columns([3, 2])
        with ca:
            st.markdown("**Portafolio Acciones** · 📊 Renta variable")
            st.caption("Fintual")
        with cb:
            st.metric("Balance", fmt_usd(fin_stocks_usd),
                      delta=f"{fmt_pct(pct_s)} desde inicio")

if ibkr_usd_val > 0:
    with st.container(border=True):
        ca, cb = st.columns([3, 2])
        with ca:
            st.markdown("**IBKR ETFs** · 🌍 ETFs UCITS")
            st.caption("Interactive Brokers")
        with cb:
            st.metric("NLV", fmt_usd(ibkr_usd_val))

if fab_clp > 0:
    with st.container(border=True):
        ca, cb = st.columns([3, 2])
        with ca:
            st.markdown("**Falabella** · 🏪 Renta variable")
            st.caption("BTG Pactual")
        with cb:
            st.metric("Valor total", fmt_clp(fab_clp),
                      delta=fmt_pct(fab.get("daily_return_pct")) + " hoy"
                      if fab.get("daily_return_pct") else None)

st.divider()

# ── Gráfico de rentabilidad Fintual ───────────────────────────────────────────
st.subheader("Rentabilidad Fintual")

combined = {}
for p in fin_portfolios:
    for h in p.get("history", []):
        d = h["date"]
        combined[d] = combined.get(d, 0) + h["value"]

all_d = sorted(combined.keys())
all_v = [combined[d] / clp_usd for d in all_d]

if len(all_v) >= 2:
    rng = st.segmented_control(
        "Período", ["1S", "1M", "3M", "6M", "MAX"],
        default="1M", label_visibility="collapsed",
    ) or "1M"

    RANGE_DAYS = {"1S": 7, "1M": 30, "3M": 90, "6M": 180, "MAX": 9999}
    cutoff = (date.today() - timedelta(days=RANGE_DAYS[rng])).strftime("%Y-%m-%d")
    pairs  = [(d, v) for d, v in zip(all_d, all_v) if d >= cutoff]

    if len(pairs) >= 2:
        cd = [p[0] for p in pairs]
        cv = [p[1] for p in pairs]
        lc = COL_POS if cv[-1] >= cv[0] else COL_NEG
        rc, gc, bc = int(lc[1:3], 16), int(lc[3:5], 16), int(lc[5:7], 16)

        perf_abs = cv[-1] - cv[0]
        perf_pct = (perf_abs / cv[0] * 100) if cv[0] else 0
        st.caption(f"{'▲' if perf_abs >= 0 else '▼'} US$ {fmt_compact(abs(perf_abs))} ({fmt_pct(perf_pct)}) en el período")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=cd, y=cv, mode="lines",
            line=dict(color=lc, width=2),
            fill="tozeroy",
            fillcolor=f"rgba({rc},{gc},{bc},0.15)",
            hovertemplate="<b>%{x}</b><br>US$ %{y:,.0f}<extra></extra>",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=8, b=0),
            height=180,
            showlegend=False,
            hovermode="x unified",
            xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)",
                       showticklabels=False, zeroline=False),
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.caption("No hay suficientes datos para el período seleccionado.")
else:
    st.info("El gráfico aparece con más días de uso.")

st.divider()

# ── Tabs de detalle ───────────────────────────────────────────────────────────
tab_ibkr, tab_fin, tab_hist = st.tabs(["IBKR", "Fintual", "Historial"])

# ─── IBKR ─────────────────────────────────────────────────────────────────────
with tab_ibkr:
    if ibkr is None:
        st.info("IBKR no configurado.")
    elif ibkr.get("error"):
        st.error(f"Error IBKR: {ibkr['error']}")
    else:
        nlv     = ibkr.get("net_liquidation_usd")
        ibkr_eur = nlv / eur_usd if (nlv and eur_usd) else None
        c1, c2 = st.columns(2)
        with c1: st.metric("NLV USD", fmt_usd(nlv))
        with c2: st.metric("NLV EUR", fmt_eur(ibkr_eur))

        positions = ibkr.get("positions", [])
        if positions:
            st.markdown("**Posiciones**")
            rows = []
            for pos in positions:
                rows.append({
                    "Ticker":    pos.get("symbol", "—"),
                    "Descripción": (pos.get("description") or "")[:30],
                    "Valor":     f'{pos.get("market_value", 0):,.2f} {pos.get("currency","USD")}',
                    "Rend. total": fmt_pct(pos.get("cumulative_return_pct")),
                })
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

# ─── Fintual ──────────────────────────────────────────────────────────────────
with tab_fin:
    if fin.get("error"):
        st.error(f"Error Fintual: {fin['error']}")
    else:
        for p in fin_portfolios:
            profit   = p["current_value"] - p["deposits"]
            prof_pct = (profit / p["deposits"] * 100) if p["deposits"] else None
            st.markdown(f"**{p['name']}**")
            c1, c2, c3, c4 = st.columns(4)
            with c1: st.metric("Valor", fmt_clp(p["current_value"]))
            with c2: st.metric("Aportado", fmt_clp(p["deposits"]))
            with c3: st.metric("Ganancia", fmt_clp(profit))
            with c4: st.metric("Rend. hoy", fmt_pct(p.get("daily_return_pct")))
            st.divider()

        if fin_stocks_usd > 0:
            sp = fin_stocks_usd - INVEST_INIT_USD["Acciones"]
            st.markdown("**Portafolio Acciones**")
            c1, c2 = st.columns(2)
            with c1: st.metric("Balance", fmt_usd(fin_stocks_usd))
            with c2: st.metric("Ganancia", fmt_usd(sp))
            st.divider()

        if fab_clp > 0:
            st.markdown("**Falabella (BTG)**")
            c1, c2, c3 = st.columns(3)
            with c1: st.metric("Valor total", fmt_clp(fab_clp))
            with c2: st.metric("Precio acción", fmt_clp(fab.get("current_price")))
            with c3: st.metric("Rend. hoy", fmt_pct(fab.get("daily_return_pct")))

# ─── Historial ────────────────────────────────────────────────────────────────
with tab_hist:
    if not hist_df.empty and len(hist_df) > 1:
        hdf = hist_df.sort_values("date")
        fig_h = go.Figure(go.Scatter(
            x=hdf["date"], y=hdf["total_usd"],
            mode="lines+markers",
            line=dict(color="#6fb89d", width=2),
            marker=dict(size=4, color="#6fb89d"),
            fill="tozeroy",
            fillcolor="rgba(111,184,157,0.12)",
            hovertemplate="<b>%{x}</b><br>US$ %{y:,.2f}<extra></extra>",
        ))
        fig_h.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=220, showlegend=False,
            margin=dict(l=0, r=0, t=8, b=0),
            hovermode="x unified",
            xaxis=dict(showgrid=False, tickfont=dict(size=10)),
            yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.07)",
                       tickfont=dict(size=10), zeroline=False),
        )
        st.plotly_chart(fig_h, use_container_width=True, config={"displayModeBar": False})

        show = hdf[["date", "total_usd", "fintual_clp", "ibkr_usd"]].copy()
        show.columns = ["Fecha", "Total USD", "Fintual CLP", "IBKR USD"]
        st.dataframe(
            show.sort_values("Fecha", ascending=False),
            hide_index=True, use_container_width=True,
        )
    else:
        st.info("El historial se acumula día a día.")
