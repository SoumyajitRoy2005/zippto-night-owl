import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl · Executive Dashboard",
    page_icon="🦉",
    layout="wide",
)

# ---------------- PREMIUM CSS ----------------
st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #0B1220 0%, #0F172A 100%); color: #E2E8F0; }
    section[data-testid="stSidebar"] { background: #0A0F1C; border-right: 1px solid #1E293B; }
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #111C33 0%, #16223D 100%);
        border: 1px solid #24324F; border-radius: 14px;
        padding: 14px 16px; box-shadow: 0 4px 18px rgba(0,0,0,0.35);
    }
    div[data-testid="stMetric"] label {
        color: #94A3B8 !important; font-size: 0.72rem !important;
        letter-spacing: 0.05em; text-transform: uppercase;
    }
    div[data-testid="stMetricValue"] {
        color: #F8FAFC !important; font-size: 1.35rem !important; font-weight: 700 !important;
    }
    h1, h2, h3 { color: #F8FAFC !important; font-weight: 700 !important; }

    /* Tabs */
    button[data-baseweb="tab"] div, button[data-baseweb="tab"] p, button[data-baseweb="tab"] span {
        color: #E2E8F0 !important; font-weight: 600 !important; opacity: 1 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] div,
    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span {
        color: #38BDF8 !important; font-weight: 700 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        border-bottom: 2px solid #38BDF8 !important;
    }

    /* Button */
    div.stButton > button p, div.stButton > button div, div.stButton > button span {
        color: #0F172A !important; font-weight: 700 !important;
    }
    div.stButton > button {
        background-color: #F8FAFC !important; border: 1px solid #38BDF8 !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- DATA ----------------
@st.cache_data
def load_data():
    import os
    if os.path.exists("orders_slim.csv.gz"):
        df = pd.read_csv("orders_slim.csv.gz")
    else:
        df = pd.read_csv("orders_slim.csv")

    df["created_ist"] = pd.to_datetime(df["created_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
    df["date_ist"] = df["created_ist"].dt.date
    df["week_num"] = ((df["created_ist"] - pd.Timestamp("2026-08-03", tz="Asia/Kolkata")).dt.days // 7) + 1

    df["net_revenue"] = 0.22 * (df["gmv"] - df["discount"]) + df["delivery_fee"]
    rider_map = {0:58,1:58,2:58,3:58,4:42,5:42,6:34,7:34,8:34,9:34,10:34,11:34,
                 12:34,13:34,14:34,15:34,16:34,17:34,18:34,19:34,20:34,21:34,22:42,23:42}
    df["rider_cost"] = df["hour_ist"].map(rider_map).fillna(34)
    df["packaging"] = 7.0

    launch_ts = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")
    night_mask = df["is_night"] & (df["created_ist"] >= launch_ts)
    total_night_orders = night_mask.sum()
    n_night_stores = 16
    days_since_launch = (df["created_ist"].max() - launch_ts).days + 1
    total_night_store_cost = n_night_stores * days_since_launch * 2300
    night_cost_per_order = total_night_store_cost / total_night_orders if total_night_orders > 0 else 0
    df["night_store_cost"] = np.where(night_mask, night_cost_per_order, 0.0)

    df["contribution"] = df["net_revenue"] - df["packaging"] - df["rider_cost"] - df["night_store_cost"]

    def hour_band(h):
        if h in (0,1,2,3): return "Night (00–04)"
        if 4 <= h <= 9: return "Morning (04–10)"
        if 10 <= h <= 15: return "Afternoon (10–16)"
        if 16 <= h <= 21: return "Evening (16–22)"
        return "Late (22–00)"
    df["hour_band"] = df["hour_ist"].apply(hour_band)
    return df

df = load_data()

# ---------------- PAGE STATE ----------------
if "page" not in st.session_state:
    st.session_state.page = "landing"

def go_dashboard():
    st.session_state.page = "dashboard"

# ---------------- LANDING PAGE ----------------
if st.session_state.page == "landing":
    st.markdown("<h1 style='text-align:center; font-size:3rem;'>🦉 Zippto Night Owl</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align:center; font-size:1.2rem; color:#94A3B8;'>Are late-night orders making or losing money?</p>", unsafe_allow_html=True)
    st.markdown("---")

    total_orders = len(df)
    total_gmv = df["gmv"].sum()
    night_margin = df[df["is_night"]]["contribution"].mean()
    day_margin = df[~df["is_night"]]["contribution"].mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Orders", f"{total_orders:,}")
    col2.metric("Total GMV", f"₹{total_gmv:,.0f}")
    col3.metric("Night Margin/Order", f"₹{night_margin:,.2f}")

    st.markdown("---")

    # Custom dark-red banner (matches the exact look)
    if night_margin < 0:
        st.markdown(f"""
        <div style="background-color:#3B1219; border:1px solid #EF4444; border-radius:10px; padding:18px 22px; margin:16px 0;">
            <span style="color:#FFFFFF; font-weight:700; font-size:1.15rem;">
                Verdict: Night orders LOSE ₹{abs(night_margin):.2f} per order (Day orders earn ₹{day_margin:.2f})
            </span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background-color:#14532D; border:1px solid #22C55E; border-radius:10px; padding:18px 22px; margin:16px 0;">
            <span style="color:#FFFFFF; font-weight:700; font-size:1.15rem;">
                Verdict: Night orders EARN ₹{night_margin:.2f} per order (Day: ₹{day_margin:.2f})
            </span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Enter Dashboard →", use_container_width=True):
        go_dashboard()
        st.rerun()
    st.stop()

# ---------------- DASHBOARD ----------------
st.title("Zippto Night Owl — Dashboard")
st.markdown("##### Filter by city, hour band, week and experiment group")
st.markdown("---")

st.sidebar.markdown("## Filters")
if st.sidebar.button("Reset filters"):
    st.rerun()

cities = sorted(df["city_clean"].dropna().unique())
sel_cities = st.sidebar.multiselect("City", cities, default=cities)

bands = ["Night (00–04)", "Morning (04–10)", "Afternoon (10–16)", "Evening (16–22)", "Late (22–00)"]
sel_bands = st.sidebar.multiselect("Hour band", bands, default=bands)

weeks = sorted(df["week_num"].dropna().unique().astype(int))
sel_weeks = st.sidebar.multiselect("Week", weeks, default=weeks)

if "experiment_group" in df.columns:
    groups = sorted(df["experiment_group"].dropna().unique())
    sel_groups = st.sidebar.multiselect("Experiment group", groups, default=groups)
    df = df[df["experiment_group"].isin(sel_groups)]

d = df[df["city_clean"].isin(sel_cities) & df["hour_band"].isin(sel_bands) & df["week_num"].isin(sel_weeks)]

st.markdown("### Quick search")
search_query = st.text_input("Type a city, store ID or experiment group (e.g., Gurugram, SBEN00, free_delivery)", "")

if search_query:
    q = search_query.lower()
    mask = (
        d["city_clean"].str.lower().str.contains(q, na=False)
        | d["store_id"].str.lower().str.contains(q, na=False)
        | d["experiment_group"].astype(str).str.lower().str.contains(q, na=False)
    )
    d = d[mask]
    st.caption(f"Showing {len(d):,} orders matching '{search_query}'")

st.markdown("---")

st.subheader("Headline metrics")
r1c1, r1c2, r1c3 = st.columns(3)
r2c1, r2c2, r2c3 = st.columns(3)

r1c1.metric("Orders", f"{len(d):,}")
r1c2.metric("GMV", f"₹{d['gmv'].sum():,.0f}")
r1c3.metric("AOV", f"₹{d['gmv'].mean():,.0f}" if len(d) else "₹0")
r2c1.metric("Margin / order", f"₹{d['contribution'].mean():,.2f}" if len(d) else "₹0")

repeat = (d.groupby("customer_id").size() >= 2).mean() * 100 if len(d) else 0
r2c2.metric("Repeat rate", f"{repeat:.1f}%")

on_time = (d["delivered_minutes"] <= d["promised_minutes"]).mean() * 100 if len(d) else 0
r2c3.metric("On-time %", f"{on_time:.1f}%")

st.markdown("---")

night_d = d[d["is_night"] == True]
day_d = d[d["is_night"] == False]
night_margin = night_d["contribution"].mean() if len(night_d) else 0
day_margin = day_d["contribution"].mean() if len(day_d) else 0

if night_margin < 0:
    st.markdown(f"""
    <div style="background-color:#3B1219; border:1px solid #EF4444; border-radius:10px; padding:14px 20px; margin:12px 0;">
        <span style="color:#FFFFFF; font-weight:600; font-size:1rem;">
            Key finding: Night orders lose ₹{abs(night_margin):.2f} per order (day orders earn ₹{day_margin:.2f}).
        </span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <div style="background-color:#14532D; border:1px solid #22C55E; border-radius:10px; padding:14px 20px; margin:12px 0;">
        <span style="color:#FFFFFF; font-weight:600; font-size:1rem;">
            Key finding: Night orders earn ₹{night_margin:.2f} per order (day: ₹{day_margin:.2f}).
        </span>
    </div>
    """, unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Overview", "Cities & Hours", "Drill-down"])

base_layout = dict(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#F8FAFC", size=13),
    title_font=dict(color="#F8FAFC", size=16),
    xaxis=dict(tickfont=dict(color="#FFFFFF", size=12), title_font=dict(color="#E2E8F0", size=13)),
    yaxis=dict(tickfont=dict(color="#FFFFFF", size=12), title_font=dict(color="#E2E8F0", size=13)),
    legend=dict(font=dict(color="#E2E8F0"), bgcolor="rgba(0,0,0,0)"),
    coloraxis_colorbar=dict(tickfont=dict(color="#F8FAFC"), title_font=dict(color="#E2E8F0"))
)

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        band_agg = d.groupby("hour_band").agg(orders=("order_id","count")).reindex(bands).dropna().reset_index()
        fig = px.bar(band_agg, x="hour_band", y="orders", title="Orders by hour band",
                     color="orders", color_continuous_scale="Blues")
        fig.update_layout(**base_layout)
        st.plotly_chart(fig, use_container_width=True)
    with col_b:
        band_m = d.groupby("hour_band").agg(margin=("contribution","mean")).reindex(bands).dropna().reset_index()
        fig2 = px.bar(band_m, x="hour_band", y="margin", title="Contribution margin per order",
                      color="margin", color_continuous_scale="Teal")
        fig2.add_hline(y=0, line_dash="dash", line_color="#EF4444")
        fig2.update_layout(**base_layout)
        st.plotly_chart(fig2, use_container_width=True)

    week_agg = d.groupby("week_num").agg(orders=("order_id","count")).reset_index()
    fig3 = px.line(week_agg, x="week_num", y="orders", markers=True, title="Weekly order trend")
    fig3.update_layout(**base_layout)
    st.plotly_chart(fig3, use_container_width=True)

with tab2:
    city_agg = d.groupby("city_clean").agg(orders=("order_id","count"), gmv=("gmv","sum"), margin=("contribution","mean")).reset_index().sort_values("gmv", ascending=False)
    fig4 = px.bar(city_agg, x="city_clean", y="gmv", text_auto=True, title="GMV by city")
    fig4.update_layout(**base_layout)
    st.plotly_chart(fig4, use_container_width=True)
    st.dataframe(city_agg, use_container_width=True)

with tab3:
    store_agg = d.groupby("store_id").agg(orders=("order_id","count"), gmv=("gmv","sum"), margin=("contribution","mean")).reset_index().sort_values("orders", ascending=False)
    st.dataframe(store_agg, use_container_width=True)

st.caption("Cleaned delivered orders · net revenue = 22% × (GMV − discount) + delivery fee · night store cost applied to night orders since launch")
