import io
import re
import html
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

_icon = Path("assets/favicon.png")
st.set_page_config(
    page_title="AIDIN | AI Inventory & Demand Intelligence",
    page_icon=str(_icon) if _icon.exists() else "📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--line:rgba(255,255,255,.08);--gold:#d4af37;--cyan:#4fd1c5;--violet:#8b5cf6;--muted:#93a3bd;}
.stApp{background:radial-gradient(1200px 600px at 10% -10%,rgba(79,209,197,.11),transparent 60%),radial-gradient(1000px 600px at 100% 0%,rgba(139,92,246,.11),transparent 55%),#070b16;color:#e8edf7;font-family:'Inter',sans-serif;}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:1.3rem;max-width:1500px;}
h1,h2,h3,.brand{font-family:'Space Grotesk',sans-serif;letter-spacing:-.02em;}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0a1020,#0b1326);border-right:1px solid var(--line);}
section[data-testid="stSidebar"] div[role="radiogroup"]{gap:6px;}
section[data-testid="stSidebar"] div[role="radiogroup"] label{padding:12px 14px;border-radius:14px;border:1px solid transparent;transition:all .25s ease;cursor:pointer;width:100%;}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{background:rgba(255,255,255,.05);border-color:var(--line);transform:translateX(4px);}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,rgba(212,175,55,.22),rgba(139,92,246,.10));border-color:rgba(212,175,55,.45);box-shadow:0 8px 24px rgba(212,175,55,.10);}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child{display:none;}
/* Upload widgets */
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]{background:rgba(255,255,255,.04);border:1px dashed rgba(212,175,55,.45);border-radius:14px;}
section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]:hover{border-color:var(--gold);background:rgba(212,175,55,.06);}
section[data-testid="stSidebar"] [data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.03);}
.data-badge{display:inline-flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;font-size:.76rem;font-weight:600;border:1px solid var(--line);background:rgba(255,255,255,.05);color:#cdd8ea;margin-bottom:6px;}
.data-badge.on{border-color:rgba(79,209,197,.6);color:#4fd1c5;}
.kpi{border-radius:22px;padding:20px 22px;background:linear-gradient(150deg,rgba(255,255,255,.075),rgba(255,255,255,.02));border:1px solid var(--line);box-shadow:0 20px 50px rgba(0,0,0,.28);position:relative;overflow:hidden;margin-bottom:12px;}
.kpi:before{content:"";position:absolute;inset:0 0 auto 0;height:2px;background:linear-gradient(90deg,var(--gold),var(--cyan),var(--violet));}
.kpi-label{font-size:.74rem;text-transform:uppercase;letter-spacing:.15em;color:var(--muted);font-weight:600;}
.kpi-value{font-family:'Space Grotesk';font-size:2.15rem;font-weight:700;line-height:1.15;margin:.25rem 0;}
.kpi-delta{font-size:.82rem;color:var(--muted);}
.gold{color:var(--gold);} .cyan{color:var(--cyan);} .violet{color:#a78bfa;}
.card{background:linear-gradient(160deg,rgba(255,255,255,.06),rgba(255,255,255,.02));border:1px solid var(--line);border-radius:20px;padding:20px 22px;box-shadow:0 18px 45px rgba(0,0,0,.28);line-height:1.6;}
.pill{display:inline-flex;align-items:center;gap:8px;padding:7px 14px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.05);font-size:.8rem;color:#cdd8ea;margin:2px 4px 2px 0;}
.topnav{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:10px 12px 10px 20px;margin-bottom:22px;border-radius:999px;background:linear-gradient(90deg,rgba(255,255,255,.07),rgba(255,255,255,.025));border:1px solid var(--line);backdrop-filter:blur(14px);box-shadow:0 12px 40px rgba(0,0,0,.3);}
.topnav .crumb{font-size:.78rem;letter-spacing:.2em;color:var(--gold);font-weight:700;}
.topnav .tags{display:flex;gap:8px;flex-wrap:wrap;}
.topnav .tag{padding:8px 16px;border-radius:999px;font-size:.78rem;color:#dbe4f2;background:rgba(255,255,255,.05);border:1px solid var(--line);transition:.25s;}
.topnav .tag:hover{border-color:rgba(212,175,55,.6);color:#fff;transform:translateY(-2px);}
.topnav .live{background:linear-gradient(135deg,#d4af37,#b8860b);color:#0a1020;font-weight:700;border:none;}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22c55e;margin-right:7px;box-shadow:0 0 10px #22c55e;}
.stButton>button,.stDownloadButton>button{background:linear-gradient(135deg,#d4af37,#b8860b);color:#0a1020;border:none;border-radius:12px;font-weight:700;padding:.6rem 1.2rem;}
.stButton>button:hover,.stDownloadButton>button:hover{filter:brightness(1.1);color:#0a1020;}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:16px;overflow:hidden;}
/* Hide Streamlit's default footer */
footer[data-testid="stFooter"] {
    display: none;
}

/* Custom footer */
.aidin-footer {
    width: 100%;
    margin-top: 65px;
    padding: 28px 10px 18px;
    text-align: center;
    border-top: 1px solid rgba(255,255,255,.09);
    position: relative;
    background: transparent;
}

.aidin-footer .footer-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
    letter-spacing: 4px;
    color: #d4af37;
    margin: 0;
}

.aidin-footer .footer-tagline {
    font-size: 10px;
    letter-spacing: 3px;
    color: #93a3bd;
    margin: 5px 0 16px;
}

.aidin-footer .footer-credit {
    font-size: 12px;
    color: #93a3bd;
    opacity: .75;
    margin: 0;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Demo data
# ----------------------------------------------------------------------------
@st.cache_data
def load_demo():
    rng = np.random.default_rng(7)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=180)
    products = ["Aurora Pro", "Nimbus Lite", "Vertex Max", "Pulse Mini", "Orbit X"]
    rows = []
    for p in products:
        base = rng.integers(180, 520)
        dem = np.maximum(20, base + np.linspace(0, rng.integers(-40, 70), 180) + 35 * np.sin(np.linspace(0, 6 * np.pi, 180)) + rng.normal(0, 18, 180))
        for i, dt in enumerate(dates):
            rows.append([dt, p, dem[i], max(0, dem[i] * rng.uniform(.8, 1.2))])
    df = pd.DataFrame(rows, columns=["date", "product", "forecast", "actual"])
    inv = pd.DataFrame({"product": products, "on_hand": rng.integers(80, 900, 5), "reorder_point": rng.integers(150, 420, 5),
                        "safety_stock": rng.integers(40, 180, 5), "unit_cost": rng.uniform(12, 85, 5).round(2),
                        "supplier": ["Nordwind", "Kairos", "Helix", "Meridian", "Atlas"]})
    sup = pd.DataFrame({"supplier": ["Nordwind", "Kairos", "Helix", "Meridian", "Atlas"], "otif": rng.uniform(.78, .98, 5).round(3),
                        "avg_lead_time": rng.uniform(4, 21, 5).round(1), "quality_score": rng.uniform(82, 99, 5).round(1), "cost_index": rng.uniform(.85, 1.2, 5).round(2)})
    return df, inv, sup


@st.cache_data
def make_templates():
    """Starter CSVs users can download, edit and upload again."""
    df, inv, sup = load_demo()
    last = df[df["date"] >= df["date"].max() - pd.Timedelta(days=44)]
    demand = last[["date", "product", "actual"]].rename(columns={"actual": "quantity"}).copy()
    demand["date"] = demand["date"].dt.strftime("%Y-%m-%d")
    demand["quantity"] = demand["quantity"].round().astype(int)
    return (demand.to_csv(index=False).encode(),
            inv.to_csv(index=False).encode(),
            sup.to_csv(index=False).encode())


# ----------------------------------------------------------------------------
# CSV reading, column detection and cleaning
# ----------------------------------------------------------------------------
NONE = "(none)"

DEMAND_FIELDS = [("date", "Date", True), ("product", "Product / SKU", True),
                 ("actual", "Quantity sold", True), ("forecast", "Forecast", False)]
INV_FIELDS = [("product", "Product / SKU", True), ("on_hand", "On hand", True),
              ("reorder_point", "Reorder point", False), ("safety_stock", "Safety stock", False),
              ("unit_cost", "Unit cost", False), ("supplier", "Supplier", False),
              ("lead_time", "Lead time (days)", False)]
SUP_FIELDS = [("supplier", "Supplier", True), ("otif", "OTIF rate", True),
              ("avg_lead_time", "Avg lead time (days)", True),
              ("quality_score", "Quality score", False), ("cost_index", "Cost index", False)]

ALIASES = {
    "date": ["date", "order_date", "sale_date", "sales_date", "invoice_date", "day", "timestamp", "period", "ds"],
    "product": ["product", "sku", "item", "item_name", "item_code", "product_name", "product_id", "material", "part", "part_number"],
    "actual": ["quantity", "qty", "actual", "units", "units_sold", "quantity_sold", "demand", "sales", "sold", "order_qty", "y"],
    "forecast": ["forecast", "forecast_qty", "predicted", "prediction", "yhat"],
    "on_hand": ["on_hand", "onhand", "stock", "inventory", "qty_on_hand", "quantity_on_hand", "current_stock", "available", "stock_on_hand"],
    "reorder_point": ["reorder_point", "reorder_level", "rop", "reorder_qty_point", "min_stock"],
    "safety_stock": ["safety_stock", "safety", "buffer_stock", "ss"],
    "unit_cost": ["unit_cost", "cost", "unit_price", "price", "cost_per_unit"],
    "supplier": ["supplier", "vendor", "supplier_name", "vendor_name"],
    "lead_time": ["lead_time", "lead_time_days", "leadtime", "lt_days"],
    "otif": ["otif", "otif_rate", "on_time_in_full", "on_time_rate", "delivery_performance"],
    "avg_lead_time": ["avg_lead_time", "average_lead_time", "lead_time", "lead_time_days", "leadtime"],
    "quality_score": ["quality_score", "quality", "quality_rating"],
    "cost_index": ["cost_index", "price_index", "cost_factor"],
}


def _norm(s):
    return re.sub(r"[^a-z0-9]+", "_", str(s).strip().lower()).strip("_")


def guess(columns, key):
    norm = {_norm(c): c for c in columns}
    for alias in ALIASES[key]:
        if alias in norm:
            return norm[alias]
    return None


@st.cache_data(show_spinner=False)
def read_csv(raw: bytes) -> pd.DataFrame:
    last_err = None
    for enc in ("utf-8-sig", "latin-1"):
        for kwargs in ({"sep": None, "engine": "python"}, {}):
            try:
                out = pd.read_csv(io.BytesIO(raw), encoding=enc, **kwargs)
                out.columns = [str(c).strip() for c in out.columns]
                return out
            except UnicodeDecodeError as e:
                last_err = e
                break
            except Exception as e:  # delimiter sniffing can fail on single-column files
                last_err = e
    raise ValueError(last_err)


def needs_attention(columns, fields):
    return any(req and guess(columns, key) is None for key, _, req in fields)


def mapper(columns, sig, fields):
    """Selectboxes pre-filled with auto-detected columns. Returns {field: column or None}."""
    opts = [NONE] + list(columns)
    out = {}
    for key, label, required in fields:
        g = guess(columns, key)
        choice = st.selectbox(label + (" *" if required else ""), opts,
                              index=opts.index(g) if g in opts else 0, key=f"map_{sig}_{key}")
        out[key] = None if choice == NONE else choice
    return out


def _clean_names(s):
    return s.astype(str).str.strip()


def build_demand(raw, m):
    d = pd.DataFrame({
        "date": pd.to_datetime(raw[m["date"]], errors="coerce"),
        "product": _clean_names(raw[m["product"]]),
        "actual": pd.to_numeric(raw[m["actual"]], errors="coerce"),
    })
    d["forecast"] = pd.to_numeric(raw[m["forecast"]], errors="coerce") if m.get("forecast") else np.nan
    rows_in = len(d)
    d = d.dropna(subset=["date", "actual"])
    d = d[~d["product"].isin(["", "nan", "None"])]
    d["actual"] = d["actual"].clip(lower=0)
    d["date"] = d["date"].dt.normalize()
    d = (d.groupby(["date", "product"], as_index=False)
          .agg(actual=("actual", "sum"), forecast=("forecast", lambda s: s.sum(min_count=1)))
          .sort_values(["product", "date"]).reset_index(drop=True))
    if d.empty:
        raise ValueError("No valid demand rows. Check the date and quantity columns.")
    # Baseline forecast (one-step-ahead exponential smoothing) when none is supplied
    base = d.groupby("product")["actual"].transform(lambda s: s.shift(1).ewm(span=14, adjust=False).mean()).fillna(d["actual"])
    estimated = d["forecast"].isna().all()
    d["forecast"] = d["forecast"].fillna(base)
    return d[["date", "product", "forecast", "actual"]], {"rows_in": rows_in, "rows_used": len(d), "forecast_estimated": bool(estimated)}


def build_suppliers(raw, m):
    s = pd.DataFrame({
        "supplier": _clean_names(raw[m["supplier"]]),
        "otif": pd.to_numeric(raw[m["otif"]], errors="coerce"),
        "avg_lead_time": pd.to_numeric(raw[m["avg_lead_time"]], errors="coerce"),
        "quality_score": pd.to_numeric(raw[m["quality_score"]], errors="coerce") if m.get("quality_score") else 90.0,
        "cost_index": pd.to_numeric(raw[m["cost_index"]], errors="coerce") if m.get("cost_index") else 1.0,
    })
    s = s.dropna(subset=["otif", "avg_lead_time"])
    s = s[~s["supplier"].isin(["", "nan", "None"])]
    s = s.groupby("supplier", as_index=False).mean(numeric_only=True)
    if s.empty:
        raise ValueError("No valid supplier rows. Check the OTIF and lead-time columns.")
    if s["otif"].max() > 1.5:
        s["otif"] = s["otif"] / 100
    if s["quality_score"].max() <= 1.5:
        s["quality_score"] = s["quality_score"] * 100
    s["quality_score"] = s["quality_score"].fillna(90.0)
    s["cost_index"] = s["cost_index"].fillna(1.0)
    return s.round(3)


def build_inventory(raw, m, demand, sup):
    inv = pd.DataFrame({"product": _clean_names(raw[m["product"]]),
                        "on_hand": pd.to_numeric(raw[m["on_hand"]], errors="coerce")})
    for k in ("reorder_point", "safety_stock", "unit_cost"):
        inv[k] = pd.to_numeric(raw[m[k]], errors="coerce") if m.get(k) else np.nan
    inv["supplier"] = _clean_names(raw[m["supplier"]]) if m.get("supplier") else "Unassigned"
    inv["lead"] = pd.to_numeric(raw[m["lead_time"]], errors="coerce") if m.get("lead_time") else np.nan
    inv = inv.dropna(subset=["on_hand"])
    inv = inv[~inv["product"].isin(["", "nan", "None"])]
    if inv.empty:
        raise ValueError("No valid inventory rows. Check the product and on-hand columns.")
    inv["on_hand"] = inv["on_hand"].clip(lower=0)
    inv = inv.groupby("product", as_index=False).agg(
        on_hand=("on_hand", "sum"), reorder_point=("reorder_point", "first"), safety_stock=("safety_stock", "first"),
        unit_cost=("unit_cost", "first"), supplier=("supplier", "first"), lead=("lead", "first"))

    # Daily demand statistics per product (missing days count as zero)
    piv = demand.pivot_table(index="date", columns="product", values="actual", aggfunc="sum")
    piv = piv.reindex(pd.date_range(piv.index.min(), piv.index.max())).fillna(0)
    avg = inv["product"].map(piv.mean()).fillna(0)
    sd = inv["product"].map(piv.std(ddof=0)).fillna(0)

    derived = []
    if sup is not None:
        inv["lead"] = inv["lead"].fillna(inv["supplier"].map(sup.set_index("supplier")["avg_lead_time"]))
    inv["lead"] = inv["lead"].fillna(7.0)
    if inv["safety_stock"].isna().any():
        derived.append("safety stock")
        inv["safety_stock"] = inv["safety_stock"].fillna(np.round(1.65 * sd * np.sqrt(inv["lead"])))
    if inv["reorder_point"].isna().any():
        derived.append("reorder point")
        inv["reorder_point"] = inv["reorder_point"].fillna(np.round(avg * inv["lead"] + inv["safety_stock"]))
    if inv["unit_cost"].isna().any():
        derived.append("unit cost (set to 1.00)")
        inv["unit_cost"] = inv["unit_cost"].fillna(1.0)
    return inv[["product", "on_hand", "reorder_point", "safety_stock", "unit_cost", "supplier"]], derived


# ----------------------------------------------------------------------------
# UI helpers
# ----------------------------------------------------------------------------
def style(fig, h=400):
    fig.update_layout(template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=1.1, x=0))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)"); fig.update_yaxes(gridcolor="rgba(255,255,255,.06)")
    return fig


def kpi(label, value, delta, accent="cyan"):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value {accent}">{value}</div><div class="kpi-delta">{delta}</div></div>', unsafe_allow_html=True)


def header(page, title, sub, tags):
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
    st.markdown(f'<div class="topnav"><div class="crumb">AIDIN / {page.upper()}</div><div class="tags">{tag_html}<span class="tag live"><span class="dot"></span>{DATA_LABEL}</span></div></div>', unsafe_allow_html=True)
    st.markdown(f"# {title}")
    st.caption(sub)


def money(v):
    v = float(v)
    if abs(v) >= 1e6:
        return f"${v / 1e6:,.2f}M"
    if abs(v) >= 1e3:
        return f"${v / 1e3:,.0f}K"
    return f"${v:,.0f}"


def mape(actual, forecast):
    m = actual > 0
    if not m.any():
        return 0.0
    return float((np.abs(actual[m] - forecast[m]) / actual[m]).mean() * 100)


esc = html.escape

# ----------------------------------------------------------------------------
# Sidebar: navigation, data upload, scenario controls
# ----------------------------------------------------------------------------
custom = None  # filled in when the user's own files are valid

with st.sidebar:
    st.markdown('<div style="display:flex;gap:12px;align-items:center;padding:6px 4px 18px"><div style="width:46px;height:46px;border-radius:14px;background:linear-gradient(135deg,#d4af37,#8b5cf6);display:flex;align-items:center;justify-content:center;font-family:Space Grotesk;font-weight:800;color:#0a1020">AI</div><div><div class="brand" style="font-size:1.1rem;font-weight:700;color:#fff">AIDIN</div><div style="font-size:.68rem;color:#93a3bd;letter-spacing:.14em">INVENTORY INTELLIGENCE</div></div></div>', unsafe_allow_html=True)
    page = st.radio("Navigation", ["Command Center", "Demand Forecasting", "Replenishment", "Risk & Simulation", "Suppliers", "Procurement Assistant"], label_visibility="collapsed")
    st.divider()

    # ---- Your data -----------------------------------------------------------
    st.markdown("**Your data**")
    up_demand = st.file_uploader("Demand history (CSV)", type=["csv"], key="up_demand",
                                 help="One row per sale or day: date, product, quantity. Required.")
    up_inv = st.file_uploader("Inventory snapshot (CSV)", type=["csv"], key="up_inv",
                              help="One row per product: product, on hand. Reorder point, safety stock, unit cost and supplier are optional. Required.")
    up_sup = st.file_uploader("Suppliers (CSV, optional)", type=["csv"], key="up_sup",
                              help="One row per supplier: supplier, OTIF, average lead time. Quality score and cost index are optional.")

    with st.expander("Download CSV templates"):
        t_demand, t_inv, t_sup = make_templates()
        st.download_button("Demand template", t_demand, "aidin_demand_template.csv", "text/csv", use_container_width=True)
        st.download_button("Inventory template", t_inv, "aidin_inventory_template.csv", "text/csv", use_container_width=True)
        st.download_button("Suppliers template", t_sup, "aidin_suppliers_template.csv", "text/csv", use_container_width=True)

    raw, maps = {}, {}
    for key, up, fields, title in (("demand", up_demand, DEMAND_FIELDS, "Map demand columns"),
                                   ("inv", up_inv, INV_FIELDS, "Map inventory columns"),
                                   ("sup", up_sup, SUP_FIELDS, "Map supplier columns")):
        if up is None:
            continue
        try:
            raw[key] = read_csv(up.getvalue())
        except Exception as e:
            st.error(f"Could not read {up.name}: {e}")
            continue
        with st.expander(title, expanded=needs_attention(raw[key].columns, fields)):
            st.caption(f"{up.name} · {len(raw[key]):,} rows. Fields marked * are required.")
            maps[key] = mapper(raw[key].columns, f"{key}_{up.name}_{up.size}", fields)

    if up_demand is None and up_inv is None and up_sup is None:
        st.caption("Showing demo data. Upload a demand history and an inventory CSV to analyze your own.")
    elif "demand" not in raw or "inv" not in raw:
        st.warning("Upload both the demand history and the inventory snapshot to switch to your data. Demo data is shown until then.")
    else:
        missing = [f"{lbl} (demand)" for k, lbl, req in DEMAND_FIELDS if req and not maps["demand"][k]]
        missing += [f"{lbl} (inventory)" for k, lbl, req in INV_FIELDS if req and not maps["inv"][k]]
        if missing:
            st.error("Map the required columns: " + ", ".join(missing) + ". Demo data is shown until then.")
        else:
            try:
                sup_df = None
                if "sup" in raw:
                    sup_missing = [lbl for k, lbl, req in SUP_FIELDS if req and not maps["sup"][k]]
                    if sup_missing:
                        st.warning("Supplier file ignored. Map: " + ", ".join(sup_missing) + ".")
                    else:
                        sup_df = build_suppliers(raw["sup"], maps["sup"])
                d_df, d_info = build_demand(raw["demand"], maps["demand"])
                i_df, derived = build_inventory(raw["inv"], maps["inv"], d_df, sup_df)
                overlap = len(set(d_df["product"]) & set(i_df["product"]))
                if overlap == 0:
                    st.error("No product names match between the demand and inventory files. Check the product columns. Demo data is shown until then.")
                else:
                    custom = dict(df=d_df, inv=i_df, sup=sup_df, info=d_info, derived=derived, overlap=overlap)
                    st.success(f"Using your data: {len(d_df):,} demand rows, {len(i_df):,} products.")
                    if d_info["forecast_estimated"]:
                        st.caption("No forecast column mapped. A smoothed baseline forecast is estimated from your history.")
                    if derived:
                        st.caption("Estimated from your demand history: " + ", ".join(derived) + ".")
                    if sup_df is None:
                        st.caption("No supplier file. The Suppliers page needs one.")
            except Exception as e:
                st.error(f"Could not process your files: {e}")

    st.divider()
    st.markdown("**Scenario controls**")
    shock = st.slider("Demand shock (%)", -40, 80, 12)
    delay = st.slider("Supplier delay (days)", 0, 25, 4)
    cap = st.slider("Warehouse capacity (%)", 50, 120, 95)
    horizon = st.select_slider("Horizon (days)", options=[30, 60, 90, 180], value=90)
    st.divider()
    pill_slot = st.empty()

# ----------------------------------------------------------------------------
# Resolve active dataset
# ----------------------------------------------------------------------------
if custom:
    df, inv, sup = custom["df"].copy(), custom["inv"].copy(), custom["sup"]
    DATA_LABEL = "Your data"
else:
    df, inv, sup = (x.copy() for x in load_demo())
    DATA_LABEL = "Demo data"

inv["status"] = np.where(inv.on_hand < inv.reorder_point, "Critical", np.where(inv.on_hand < inv.reorder_point * 1.35, "Watch", "Healthy"))
overall_mape = mape(df["actual"], df["forecast"])
accuracy = float(np.clip(100 - overall_mape, 0, 100))
pill_slot.markdown(f'<span class="pill">Forecast accuracy <b class="gold">{accuracy:.1f}%</b></span><span class="pill">Refreshed {datetime.now():%d %b, %H:%M}</span>', unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
if page == "Command Center":
    header(page, "Command Center", "Inventory health, demand signals, and operational exposure at a glance.", ["Multi-echelon", "AI-enabled"])
    gap = np.maximum(0, inv.reorder_point - inv.on_hand)
    n_ok = int((inv.on_hand >= inv.reorder_point).sum())
    n_crit = int((inv.on_hand < inv.reorder_point).sum())
    exposure = float((gap * inv.unit_cost).sum())
    target = inv.reorder_point * 1.6
    excess = float((np.maximum(0, inv.on_hand - target) * inv.unit_cost).sum())
    n_exc = int((inv.on_hand > target).sum())

    c = st.columns(4)
    with c[0]: kpi("SKUs at or above reorder point", f"{n_ok / len(inv) * 100:.1f}%", f"{n_ok} of {len(inv)} SKUs", "cyan")
    with c[1]: kpi("Forecast accuracy", f"{accuracy:.1f}%", f"MAPE {overall_mape:.1f}%", "gold")
    with c[2]: kpi("Stockout exposure", money(exposure), f"{n_crit} high-risk SKUs", "violet")
    with c[3]: kpi("Excess inventory", money(excess), f"{n_exc} SKUs above target", "cyan")

    a, b = st.columns([2.2, 1])
    with a:
        st.markdown("### Demand versus forecast")
        g = df.groupby("date")[["forecast", "actual"]].sum().reset_index()
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=g.date, y=g.forecast, name="AI forecast", line=dict(color="#d4af37", width=3), fill="tozeroy", fillcolor="rgba(212,175,55,.10)"))
        fig.add_trace(go.Scatter(x=g.date, y=g.actual, name="Actual", line=dict(color="#4fd1c5", width=2.5)))
        st.plotly_chart(style(fig, 390), use_container_width=True)
    with b:
        st.markdown("### Inventory health")
        health = inv.assign(cover=inv.on_hand / inv.reorder_point.replace(0, np.nan)).sort_values("cover", na_position="last").head(25)
        fig = px.bar(health, x="product", y="on_hand", color="status", color_discrete_map={"Critical": "#ef4444", "Watch": "#d4af37", "Healthy": "#4fd1c5"})
        st.plotly_chart(style(fig, 390).update_layout(showlegend=False), use_container_width=True)
        if len(inv) > 25:
            st.caption("Showing the 25 SKUs with the lowest coverage.")

    st.markdown("### AI operational brief")
    worst = inv.assign(gap=inv.reorder_point - inv.on_hand).sort_values("gap", ascending=False).iloc[0]
    if worst.gap > 0:
        recent = df[df["product"] == worst["product"]].tail(14)
        f_sum, a_sum = recent.forecast.sum(), recent.actual.sum()
        trend = (a_sum / f_sum - 1) * 100 if f_sum > 0 else 0.0
        qty = int(max(0, worst.reorder_point * 1.6 - worst.on_hand))
        brief = (f'<b class="gold">Recommended action:</b> Expedite <b>{qty:,} units</b> of <b>{esc(str(worst["product"]))}</b> from {esc(str(worst.supplier))}. '
                 f'On hand is {worst.on_hand:,.0f} against a reorder point of {worst.reorder_point:,.0f}. '
                 f'Demand over the last 14 days ran {trend:+.1f}% versus forecast.')
    else:
        brief = '<b class="gold">Recommended action:</b> All SKUs are at or above their reorder points. No urgent purchase orders are needed.'
    st.markdown(f'<div class="card">{brief}</div>', unsafe_allow_html=True)

    with st.expander("Data summary"):
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Demand rows", f"{len(df):,}")
        s2.metric("Products with demand", f"{df['product'].nunique():,}")
        s3.metric("Products in inventory", f"{len(inv):,}")
        s4.metric("Date range", f"{df.date.min():%d %b %Y} to {df.date.max():%d %b %Y}")
        if custom:
            st.caption(f"Rows read: {custom['info']['rows_in']:,}. Rows used after cleaning and daily aggregation: {custom['info']['rows_used']:,}. "
                       f"Products found in both files: {custom['overlap']:,}.")
        else:
            st.caption("This is generated demo data. Upload your own CSV files in the sidebar to replace it.")

elif page == "Demand Forecasting":
    header(page, "Demand Forecasting", "Ensemble forecasting across statistical, ML, and causal models.", ["Ensemble ML", "Confidence bands"])
    p = st.selectbox("Product", sorted(df["product"].unique()))
    d = df[df["product"] == p].copy()
    prior = d.actual.shift(1).rolling(14, min_periods=1).mean().fillna(d.actual)
    d["ens"] = d.forecast * .55 + prior * .45
    a, b = st.columns([2.4, 1])
    with a:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=d.date, y=d.ens * 1.16, line=dict(width=0), showlegend=False))
        fig.add_trace(go.Scatter(x=d.date, y=d.ens * .86, name="Confidence band", fill="tonexty", line=dict(width=0), fillcolor="rgba(139,92,246,.18)"))
        fig.add_trace(go.Scatter(x=d.date, y=d.actual, name="Actual", line=dict(color="#4fd1c5", width=2.5)))
        fig.add_trace(go.Scatter(x=d.date, y=d.ens, name="Ensemble", line=dict(color="#d4af37", width=3)))
        st.plotly_chart(style(fig, 430), use_container_width=True)
    with b:
        st.markdown("### Model error")
        m = pd.DataFrame({"Model": ["Base forecast", "14-day average", "Ensemble blend"],
                          "MAPE": [mape(d.actual, d.forecast), mape(d.actual, prior), mape(d.actual, d.ens)]})
        fig = px.bar(m, x="MAPE", y="Model", orientation="h", color="MAPE", color_continuous_scale=["#4fd1c5", "#d4af37", "#ef4444"])
        st.plotly_chart(style(fig, 320).update_layout(coloraxis_showscale=False), use_container_width=True)
        st.caption("MAPE in %, lower is better. The ensemble blends the base forecast (55%) with the prior 14-day average (45%).")

elif page == "Replenishment":
    header(page, "Replenishment & Procurement", "Optimized order quantities, reorder timing, and safety stock.", ["EOQ", "Safety stock"])
    inv["recommended_order"] = np.maximum(0, inv.reorder_point * 1.6 - inv.on_hand).round()
    inv["urgency"] = np.where(inv.on_hand < inv.reorder_point * .8, "Expedite", np.where(inv.on_hand < inv.reorder_point, "Order now", "Monitor"))
    inv["order_value"] = inv.recommended_order * inv.unit_cost
    a, b = st.columns([1.25, 1])
    with a:
        st.markdown("### Recommended purchase orders")
        po = inv[["product", "supplier", "on_hand", "reorder_point", "safety_stock", "recommended_order", "urgency"]]
        st.dataframe(po, use_container_width=True, hide_index=True)
        st.download_button("Download recommendations (CSV)", po.to_csv(index=False).encode(), "aidin_recommended_orders.csv", "text/csv")
    with b:
        st.markdown("### Order value allocation")
        top = inv[inv.order_value > 0].nlargest(10, "order_value")
        if top.empty:
            st.info("No orders are recommended. Every SKU is above its order-up-to level.")
        else:
            fig = px.pie(top, names="product", values="order_value", hole=.62, color_discrete_sequence=["#d4af37", "#4fd1c5", "#8b5cf6", "#38bdf8", "#f472b6"])
            st.plotly_chart(style(fig, 360).update_layout(showlegend=False), use_container_width=True)
            if len(inv[inv.order_value > 0]) > 10:
                st.caption("Showing the 10 largest orders by value.")
        if st.button("Generate approval-ready POs"):
            st.success("Purchase orders drafted and routed to the approval workflow.")

elif page == "Risk & Simulation":
    header(page, "Supply-Chain Simulation", "Stress-test demand spikes, supplier delays, and capacity limits.", ["Digital twin", "Scenario lab"])
    days = pd.date_range(start=pd.Timestamp.today().normalize(), periods=horizon)
    # Use the most recent forecast days; repeat the pattern if the history is shorter than the horizon
    daily = np.resize(df.groupby("date").forecast.sum().tail(horizon).values, horizon)
    stock0 = inv.on_hand.sum() * cap / 100
    base_inv = np.maximum(0, stock0 - np.cumsum(daily) * .12 + np.arange(horizon) * daily.mean() * .1)
    scen = np.maximum(0, stock0 - np.cumsum(daily * (1 + shock / 100)) * .12 + np.maximum(0, np.arange(horizon) - delay) * daily.mean() * .1)
    a, b = st.columns([2.3, 1])
    with a:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=days, y=base_inv, name="Baseline", line=dict(color="#4fd1c5", width=3)))
        fig.add_trace(go.Scatter(x=days, y=scen, name="Shock scenario", line=dict(color="#ef4444", width=3, dash="dash")))
        fig.add_hline(y=inv.safety_stock.sum(), line=dict(color="#d4af37", dash="dot"), annotation_text="Safety stock")
        st.plotly_chart(style(fig, 440), use_container_width=True)
    with b:
        risk = float(np.clip((shock + delay * 2.4 + abs(100 - cap)) * .9, 0, 100))
        short = float(np.sum(np.maximum(0, inv.safety_stock.sum() - scen)))
        kpi("Service-level risk", f"{risk:.0f}%", "Composite disruption score", "violet")
        kpi("Days below safety stock", f"{int((scen < inv.safety_stock.sum()).sum())}", f"Over {horizon}-day horizon", "gold")
        kpi("Capital at risk", f"${short * float(inv.unit_cost.mean()):,.0f}", "Safety-stock gap value", "cyan")

elif page == "Suppliers":
    header(page, "Supplier Intelligence", "Reliability, lead-time stability, quality, and cost.", ["OTIF", "Risk scoring"])
    if sup is None:
        st.info("Upload a suppliers CSV in the sidebar (supplier, OTIF, average lead time) to see supplier scoring. Use the template download there for the exact format.")
    else:
        sup = sup.copy()
        a, b = st.columns([1.3, 1])
        with a:
            fig = go.Figure(go.Scatter(x=sup.avg_lead_time, y=sup.otif, mode="markers+text", text=sup.supplier, textposition="top center",
                                       marker=dict(size=sup.quality_score * .5, color=sup.cost_index, colorscale="Viridis", line=dict(color="#d4af37", width=2))))
            fig.update_xaxes(title="Average lead time (days)"); fig.update_yaxes(title="OTIF rate")
            st.plotly_chart(style(fig, 430), use_container_width=True)
        with b:
            st.markdown("### Scorecard")
            sup["score"] = (sup.otif * 100 * .4 + np.clip(100 - sup.avg_lead_time * 3, 0, 100) * .3 + sup.quality_score * .3).round(1)
            st.dataframe(sup.sort_values("score", ascending=False), use_container_width=True, hide_index=True)

else:
    header(page, "AI Procurement Assistant", "Policy-aware PO drafting and approval routing.", ["Agent-ready", "Approvals"])
    q = st.text_input("Ask the assistant", value="Which SKU needs an expedited purchase order this week?")
    if st.button("Run agent"):
        worst = inv.assign(gap=inv.reorder_point - inv.on_hand).sort_values("gap", ascending=False).iloc[0]
        qty = int(max(0, worst.reorder_point * 1.6 - worst.on_hand))
        st.markdown(f'<div class="card"><b class="gold">Agent response</b><br><b>{esc(str(worst["product"]))}</b> has the largest gap to reorder point. Recommended PO: <b>{qty:,} units</b> from {esc(str(worst.supplier))}, estimated cost <b>${qty * worst.unit_cost:,.0f}</b>.<br>Approval route: category manager, finance check, supplier confirmation.</div>', unsafe_allow_html=True)
    st.markdown("### Approval queue")
    st.dataframe(pd.DataFrame({"PO": ["PO-10482", "PO-10483", "PO-10484"], "Status": ["Awaiting finance", "Awaiting approval", "Auto-approved"]}), use_container_width=True, hide_index=True)

st.markdown("""
<div class="aidin-footer">
    <div class="footer-name">AIDIN</div>
    <div class="footer-tagline">INVENTORY INTELLIGENCE</div>
    <div class="footer-credit">
        Designed and Developed by Mohamed Riyaz S.
    </div>
</div>
""", unsafe_allow_html=True)
