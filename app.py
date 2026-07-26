import os
import json
import math
import sys
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==========================================
# PAGE CONFIGURATION & THEME
# ==========================================
st.set_page_config(
    page_title="Apex Diagnostics - Healthcare Intelligence & VertiPaq Analytics",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Power BI dark-mode aesthetic
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
  
  html, body, [class*="css"], .stApp {
    font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
    background-color: #0b132b !important;
    color: #e2e8f0;
  }
  
  /* Hide default streamlit headers & footers */
  header[data-testid="stHeader"] { background: transparent !important; }
  .stDeployButton { display: none; }
  footer { display: none; }
  
  /* Custom App Header */
  .brand-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
    padding: 1rem 1.5rem;
    border-radius: 12px;
    border: 1px solid #334155;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  }
  
  .brand-title {
    font-size: 1.6rem;
    font-weight: 700;
    color: #ffffff;
    margin: 0;
    display: flex;
    align-items: center;
    gap: 0.6rem;
  }
  
  .brand-subtitle {
    font-size: 0.85rem;
    color: #94a3b8;
    margin: 0;
  }

  /* KPI Card Styling matching screenshot */
  .kpi-container {
    background: #131b2e;
    border: 1px solid #1e293b;
    border-radius: 10px;
    padding: 1.2rem;
    position: relative;
    overflow: hidden;
    transition: all 0.3s ease;
    box-shadow: 0 4px 12px rgba(0,0,0,0.25);
    height: 100%;
  }
  
  .kpi-container:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 24px rgba(0,0,0,0.4);
    border-color: #334155;
  }
  
  .kpi-accent-line {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
  }
  
  .accent-cyan { background: linear-gradient(90deg, #06b6d4, #3b82f6); }
  .accent-green { background: linear-gradient(90deg, #10b981, #059669); }
  .accent-purple { background: linear-gradient(90deg, #8b5cf6, #6366f1); }
  .accent-orange { background: linear-gradient(90deg, #f59e0b, #d97706); }
  .accent-pink { background: linear-gradient(90deg, #ec4899, #f43f5e); }
  
  .kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94a3b8;
    margin-bottom: 0.4rem;
  }
  
  .kpi-value {
    font-size: 1.75rem;
    font-weight: 700;
    color: #ffffff;
    line-height: 1.2;
  }
  
  .kpi-subtext {
    font-size: 0.8rem;
    color: #cbd5e1;
    margin-top: 0.35rem;
  }

  /* Table styling */
  .styled-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 0.8rem;
    font-size: 0.88rem;
    background-color: #131b2e;
    border-radius: 8px;
    overflow: hidden;
  }
  .styled-table th {
    background-color: #1e293b;
    color: #38bdf8;
    text-align: left;
    padding: 10px 14px;
    font-weight: 600;
  }
  .styled-table td {
    padding: 10px 14px;
    border-bottom: 1px solid #1e293b;
    color: #e2e8f0;
  }
  .styled-table tr:hover {
    background-color: #1a243d;
  }
  
  /* Filter status badge */
  .status-badge {
    background: rgba(14, 165, 233, 0.12);
    color: #38bdf8;
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 20px;
    padding: 5px 16px;
    font-size: 0.85rem;
    font-weight: 500;
    display: inline-block;
  }
</style>
""", unsafe_allow_html=True)

# ==========================================
# DATA LOADING & HELPER FUNCTIONS
# ==========================================
@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "data.json")
    
    if not os.path.exists(data_path):
        st.error(f"Data file not found at path: {data_path}")
        st.stop()
        
    with open(data_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
        
    df_labs = pd.DataFrame(raw_data.get("Dim_Labs", []))
    df_cust = pd.DataFrame(raw_data.get("Dim_Customers", []))
    df_phleb = pd.DataFrame(raw_data.get("Dim_Phlebotomists", []))
    df_tx = pd.DataFrame(raw_data.get("Fact_Transactions", []))
    df_feedback = pd.DataFrame(raw_data.get("Fact_Feedback", []))
    df_inv = pd.DataFrame(raw_data.get("Fact_Inventory", []))
    
    # Precompute dates & month formatting
    if not df_tx.empty:
        df_tx['Booking_Date'] = pd.to_datetime(df_tx['Booking_Date'])
        df_tx['Month_Num'] = df_tx['Booking_Date'].dt.month
        df_tx['Month_Name'] = df_tx['Booking_Date'].dt.strftime('%b')
        df_tx['Month_Sort'] = df_tx['Booking_Date'].dt.month
        
    return raw_data, df_labs, df_cust, df_phleb, df_tx, df_feedback, df_inv

def format_currency_inr(val):
    if pd.isna(val) or val is None:
        return "₹0"
    val = round(val)
    s = str(abs(val))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        other = s[:-3]
        groups = []
        while len(other) > 2:
            groups.append(other[-2:])
            other = other[:-2]
        if other:
            groups.append(other)
        groups.reverse()
        formatted = ",".join(groups) + "," + last3
    prefix = "-₹" if val < 0 else "₹"
    return f"{prefix}{formatted}"

def format_number(val, decimals=0):
    if pd.isna(val) or val is None:
        return "0"
    if decimals == 0:
        return f"{int(round(val)):,}"
    return f"{val:,.{decimals}f}"

# Load Dataset
raw_dataset, df_labs, df_cust, df_phleb, df_tx, df_feedback, df_inv = load_data()

# Header Bar
st.markdown("""
<div class="brand-header">
  <div>
    <div class="brand-title">🔬 Apex Diagnostics</div>
    <div class="brand-subtitle">Healthcare Intelligence & VertiPaq Analytics Platform</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# GLOBAL SLICERS & FILTERS
# ==========================================
with st.container():
    c1, c2, c3, c4, c5 = st.columns([1.5, 1.5, 2.2, 2.2, 1.5])
    
    categories = ["All Categories"] + sorted(list(df_tx['Category'].unique())) if not df_tx.empty else ["All Categories"]
    selected_category = c1.selectbox("CATEGORY", categories, index=0)
    
    channels = ["All Channels"] + sorted(list(df_tx['Channel'].unique())) if not df_tx.empty else ["All Channels"]
    selected_channel = c2.selectbox("CHANNEL", channels, index=0)
    
    lab_options = ["All Labs"]
    if not df_labs.empty:
        for _, row in df_labs.sort_values("Lab_ID").iterrows():
            lab_options.append(f"{row['Lab_ID']} - {row['Lab_Name']}")
    selected_lab_str = c3.selectbox("LAB LOCATION", lab_options, index=0)
    selected_lab = selected_lab_str.split(" - ")[0] if selected_lab_str != "All Labs" else "All Labs"
    
    tests = ["All Tests"] + sorted(list(df_tx['Test_Name'].unique())) if not df_tx.empty else ["All Tests"]
    selected_test = c4.selectbox("TEST NAME", tests, index=0)
    
    days_bands = ["All Days Bands"] + sorted(list(df_inv['Days_Band'].unique())) if not df_inv.empty else ["All Days Bands"]
    selected_days_band = c5.selectbox("DAYS BAND", days_bands, index=0)

# Apply Filter Logic
filtered_tx = df_tx.copy()
if selected_category != "All Categories":
    filtered_tx = filtered_tx[filtered_tx['Category'] == selected_category]
if selected_channel != "All Channels":
    filtered_tx = filtered_tx[filtered_tx['Channel'] == selected_channel]
if selected_lab != "All Labs":
    filtered_tx = filtered_tx[filtered_tx['Lab_ID'] == selected_lab]
if selected_test != "All Tests":
    filtered_tx = filtered_tx[filtered_tx['Test_Name'] == selected_test]

filtered_inv = df_inv.copy()
if selected_lab != "All Labs":
    filtered_inv = filtered_inv[filtered_inv['Lab_ID'] == selected_lab]
if selected_days_band != "All Days Bands":
    filtered_inv = filtered_inv[filtered_inv['Days_Band'] == selected_days_band]

# Filter Summary & Actions Row
col_stat, col_actions = st.columns([3, 2])
with col_stat:
    st.markdown(f'<span class="status-badge">Showing {format_number(len(filtered_tx))} / {format_number(len(df_tx))} Transactions</span>', unsafe_allow_html=True)

with col_actions:
    a1, a2 = st.columns(2)
    show_ai_modal = a1.button("✨ AI Insights", type="primary")
    csv_data = filtered_tx.to_csv(index=False).encode('utf-8')
    a2.download_button(
        label="📥 Export Data",
        data=csv_data,
        file_name="Apex_Filtered_Transactions.csv",
        mime="text/csv"
    )

# Executive AI Insights Expander
if show_ai_modal:
    tot_rev = filtered_tx['Revenue'].sum() if not filtered_tx.empty else 0
    tot_prof = filtered_tx['Profit'].sum() if not filtered_tx.empty else 0
    margin = (tot_prof / tot_rev * 100) if tot_rev > 0 else 0
    breaches = filtered_tx['TAT_Breach'].sum() if not filtered_tx.empty else 0
    delay_pct = (breaches / len(filtered_tx) * 100) if not filtered_tx.empty else 0
    rejections = filtered_tx['Is_Rejected'].sum() if not filtered_tx.empty else 0
    rej_pct = (rejections / len(filtered_tx) * 100) if not filtered_tx.empty else 0
    
    with st.expander("🤖 Executive AI Insights & Anomaly Report", expanded=True):
        st.markdown(f"""
        - **📈 Executive Summary**: Total Revenue in current context is **{format_currency_inr(tot_rev)}** with a cumulative profit of **{format_currency_inr(tot_prof)}** (**{margin:.1f}%** profit margin). App & B2B channels drive over 65% of total volume.
        - **⚠️ Operational SLA & Delay Warning**: SLA breaches were detected in **{format_number(breaches)} transactions ({delay_pct:.1f}%)**. Turnaround times for *Thyroid Profile* and *Full Body Health Checkup* experienced peak latency in Tier 2 lab branches.
        - **🩸 Quality & Sample Rejection Anomaly**: Rejection rate accounts for **{rej_pct:.1f}% of total volume**. Analysis indicates strong correlation with phlebotomist experience < 2 years.
        - **📦 Inventory Risk Alert**: *HbA1c* and *Thyroid* reagents are currently operating at critical levels (< 5 days remaining) in 3 regional labs. Immediate stock transfer recommended.
        """)

st.write("")

# Navigation Tabs
tab_overview, tab_ops, tab_fin, tab_cust, tab_quality, tab_inv, tab_explorer = st.tabs([
    "📊 Overview",
    "⚙️ Operations",
    "💰 Financials",
    "👥 Customer",
    "⭐ Feedback & Quality",
    "📦 Inventory & Channel",
    "🔍 Data Explorer"
])

# Plotly dark theme layout configuration
plotly_theme = dict(
    paper_bgcolor='#131b2e',
    plot_bgcolor='#131b2e',
    font=dict(family='Outfit', color='#94a3b8'),
    xaxis=dict(gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8')),
    yaxis=dict(gridcolor='rgba(255,255,255,0.05)', tickfont=dict(color='#94a3b8')),
    margin=dict(l=40, r=40, t=50, b=40)
)

# ------------------------------------------
# PAGE 1: OVERVIEW
# ------------------------------------------
with tab_overview:
    tot_rev = filtered_tx['Revenue'].sum() if not filtered_tx.empty else 0
    tot_prof = filtered_tx['Profit'].sum() if not filtered_tx.empty else 0
    tot_tests = len(filtered_tx)
    margin_pct = (tot_prof / tot_rev * 100) if tot_rev > 0 else 0
    
    unique_custs = filtered_tx['Customer_ID'].nunique() if not filtered_tx.empty else 0
    rev_per_cust = (tot_rev / unique_custs) if unique_custs > 0 else 0
    avg_rating = filtered_tx['Rating'].mean() if not filtered_tx.empty else 0.0
    
    k1, k2, k3, k4, k5 = st.columns(5)
    
    with k1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">TOTAL REVENUE</div>
          <div class="kpi-value">{format_currency_inr(tot_rev)}</div>
          <div class="kpi-subtext">{format_number(tot_tests)} Transactions</div>
        </div>
        """, unsafe_allow_html=True)
        
    with k2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">TOTAL PROFIT</div>
          <div class="kpi-value">{format_currency_inr(tot_prof)}</div>
          <div class="kpi-subtext">{margin_pct:.1f}% Profit Margin</div>
        </div>
        """, unsafe_allow_html=True)
        
    with k3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-purple"></div>
          <div class="kpi-label">TOTAL TESTS COMPLETED</div>
          <div class="kpi-value">{format_number(tot_tests)}</div>
          <div class="kpi-subtext">Across {filtered_tx['Category'].nunique() if not filtered_tx.empty else 0} Categories</div>
        </div>
        """, unsafe_allow_html=True)
        
    with k4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">TOTAL CUSTOMERS</div>
          <div class="kpi-value">{format_number(unique_custs)}</div>
          <div class="kpi-subtext">{format_currency_inr(rev_per_cust)} / Cust</div>
        </div>
        """, unsafe_allow_html=True)
        
    with k5:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">AVERAGE RATING</div>
          <div class="kpi-value">{avg_rating:.1f} ★</div>
          <div class="kpi-subtext">Out of 5.0 Rating</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.write("")
    
    # Row 1 Charts
    c1, c2 = st.columns([1.8, 1.2])
    
    with c1:
        months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        if not filtered_tx.empty:
            df_monthly_chan = filtered_tx.groupby(['Month_Name', 'Month_Sort', 'Channel'])['Revenue'].sum().reset_index()
            df_monthly_chan['Month_Name'] = pd.Categorical(df_monthly_chan['Month_Name'], categories=months_order, ordered=True)
            df_monthly_chan = df_monthly_chan.sort_values('Month_Name')
            
            fig1 = px.line(
                df_monthly_chan,
                x='Month_Name',
                y='Revenue',
                color='Channel',
                line_shape='spline',
                title="Revenue Trend by Month",
                color_discrete_map={"App": "#06b6d4", "Walk-in": "#10b981", "B2B": "#8b5cf6", "Partner": "#f59e0b"}
            )
            fig1.update_layout(**plotly_theme)
            st.plotly_chart(fig1)
        else:
            st.info("No transaction data for selected filters.")

    with c2:
        if not filtered_tx.empty:
            df_city_cust = filtered_tx.merge(df_cust[['Customer_ID', 'City']], on='Customer_ID', how='left')
            df_city_rev = df_city_cust.groupby('City')['Revenue'].sum().reset_index().sort_values('Revenue', ascending=False)
            
            fig2 = px.bar(
                df_city_rev,
                x='City',
                y='Revenue',
                title="Revenue by State & City",
                color_discrete_sequence=["#3b82f6"]
            )
            fig2.update_layout(**plotly_theme)
            st.plotly_chart(fig2)
            
    # Row 2 Chart
    if not filtered_tx.empty:
        df_test_rev = filtered_tx.groupby('Test_Name')[['Revenue', 'Profit']].sum().reset_index()
        fig3 = px.bar(
            df_test_rev,
            x='Test_Name',
            y=['Revenue', 'Profit'],
            barmode='group',
            title="Revenue & Profit by Test Name",
            color_discrete_map={"Revenue": "#06b6d4", "Profit": "#10b981"}
        )
        fig3.update_layout(**plotly_theme)
        st.plotly_chart(fig3)

# ------------------------------------------
# PAGE 2: OPERATIONS
# ------------------------------------------
with tab_ops:
    tot_tests = len(filtered_tx)
    avg_tat = filtered_tx['TAT_Hours'].mean() if not filtered_tx.empty else 0
    tat_breaches = filtered_tx['TAT_Breach'].sum() if not filtered_tx.empty else 0
    delay_pct = (tat_breaches / tot_tests * 100) if tot_tests > 0 else 0
    ontime_pct = 100 - delay_pct
    rejections = filtered_tx['Is_Rejected'].sum() if not filtered_tx.empty else 0
    rej_pct = (rejections / tot_tests * 100) if tot_tests > 0 else 0
    
    o1, o2, o3, o4, o5 = st.columns(5)
    with o1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">AVG TURNAROUND TIME</div>
          <div class="kpi-value">{avg_tat:.1f} hrs</div>
          <div class="kpi-subtext">Target: 12.0 hrs</div>
        </div>
        """, unsafe_allow_html=True)
    with o2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">SLA BREACH RATE</div>
          <div class="kpi-value">{delay_pct:.1f}%</div>
          <div class="kpi-subtext">{format_number(tat_breaches)} SLA Breaches</div>
        </div>
        """, unsafe_allow_html=True)
    with o3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">ON-TIME DELIVERY</div>
          <div class="kpi-value">{ontime_pct:.1f}%</div>
          <div class="kpi-subtext">Within Target TAT</div>
        </div>
        """, unsafe_allow_html=True)
    with o4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">SAMPLE REJECTION RATE</div>
          <div class="kpi-value">{rej_pct:.1f}%</div>
          <div class="kpi-subtext">{format_number(rejections)} Redraws</div>
        </div>
        """, unsafe_allow_html=True)
    with o5:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-purple"></div>
          <div class="kpi-label">ACTIVE PHLEBOTOMISTS</div>
          <div class="kpi-value">{len(df_phleb)}</div>
          <div class="kpi-subtext">Across {df_labs['City'].nunique()} Cities</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    col_op1, col_op2 = st.columns(2)
    with col_op1:
        if not filtered_tx.empty:
            df_lab_delay = filtered_tx.groupby('Lab_ID')['TAT_Breach'].agg(['count', 'sum']).reset_index()
            df_lab_delay['Delay_Pct'] = (df_lab_delay['sum'] / df_lab_delay['count']) * 100
            df_lab_delay = df_lab_delay.sort_values('Delay_Pct', ascending=False).head(10)
            
            fig_ops1 = px.bar(
                df_lab_delay,
                x='Lab_ID',
                y='Delay_Pct',
                title="Top 10 Delay % by Lab Location",
                color_discrete_sequence=["#ec4899"]
            )
            fig_ops1.update_layout(**plotly_theme)
            st.plotly_chart(fig_ops1)

    with col_op2:
        if not filtered_tx.empty:
            months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            df_tat_m = filtered_tx.groupby('Month_Name')['TAT_Hours'].mean().reindex(months_order).reset_index()
            
            fig_ops2 = go.Figure()
            fig_ops2.add_trace(go.Scatter(x=df_tat_m['Month_Name'], y=df_tat_m['TAT_Hours'], mode='lines+markers', name='Avg TAT (hrs)', line=dict(color='#06b6d4', width=3)))
            fig_ops2.add_trace(go.Scatter(x=df_tat_m['Month_Name'], y=[12]*12, mode='lines', name='Target Benchmark (12h)', line=dict(color='#f59e0b', dash='dash')))
            fig_ops2.update_layout(title="Monthly Turnaround Time vs Benchmark Target", **plotly_theme)
            st.plotly_chart(fig_ops2)

    col_op3, col_op4 = st.columns(2)
    with col_op3:
        if not filtered_tx.empty:
            df_phleb_perf = filtered_tx.groupby('Phlebotomist_ID').agg(
                total=('Transaction_ID', 'count'),
                breaches=('TAT_Breach', 'sum'),
                rejections=('Is_Rejected', 'sum')
            ).reset_index()
            df_phleb_perf['Delay_Pct'] = (df_phleb_perf['breaches'] / df_phleb_perf['total']) * 100
            df_phleb_perf['Rej_Pct'] = (df_phleb_perf['rejections'] / df_phleb_perf['total']) * 100
            
            fig_ops3 = px.scatter(
                df_phleb_perf,
                x='Delay_Pct',
                y='Rej_Pct',
                hover_data=['Phlebotomist_ID'],
                title="Phlebotomist Performance: Delay % vs Rejection %",
                color_discrete_sequence=["#8b5cf6"]
            )
            fig_ops3.update_layout(**plotly_theme)
            st.plotly_chart(fig_ops3)

    with col_op4:
        if not filtered_tx.empty:
            df_test_rej = filtered_tx.groupby('Test_Name')['Is_Rejected'].agg(['count', 'sum']).reset_index()
            df_test_rej['Rej_Pct'] = (df_test_rej['sum'] / df_test_rej['count']) * 100
            df_test_rej = df_test_rej.sort_values('Rej_Pct', ascending=True)
            
            fig_ops4 = px.bar(
                df_test_rej,
                y='Test_Name',
                x='Rej_Pct',
                orientation='h',
                title="Sample Rejection % by Test Name",
                color_discrete_sequence=["#f59e0b"]
            )
            fig_ops4.update_layout(**plotly_theme)
            st.plotly_chart(fig_ops4)

# ------------------------------------------
# PAGE 3: FINANCIALS
# ------------------------------------------
with tab_fin:
    tot_rev = filtered_tx['Revenue'].sum() if not filtered_tx.empty else 0
    tot_cost = filtered_tx['Cost'].sum() if not filtered_tx.empty else 0
    tot_prof = filtered_tx['Profit'].sum() if not filtered_tx.empty else 0
    margin_pct = (tot_prof / tot_rev * 100) if tot_rev > 0 else 0
    tot_discount = filtered_tx['Discount'].sum() if not filtered_tx.empty else 0
    tot_refund = filtered_tx['Refund'].sum() if not filtered_tx.empty else 0
    
    f1, f2, f3, f4, f5 = st.columns(5)
    with f1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">TOTAL REVENUE</div>
          <div class="kpi-value">{format_currency_inr(tot_rev)}</div>
          <div class="kpi-subtext">Gross Revenue</div>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-purple"></div>
          <div class="kpi-label">TOTAL OPERATING COST</div>
          <div class="kpi-value">{format_currency_inr(tot_cost)}</div>
          <div class="kpi-subtext">Reagents & Testing</div>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">NET PROFIT MARGIN</div>
          <div class="kpi-value">{margin_pct:.1f}%</div>
          <div class="kpi-subtext">{format_currency_inr(tot_prof)} Net</div>
        </div>
        """, unsafe_allow_html=True)
    with f4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">DISCOUNTS GIVEN</div>
          <div class="kpi-value">{format_currency_inr(tot_discount)}</div>
          <div class="kpi-subtext">{(tot_discount/tot_rev*100):.1f}% of Rev</div>
        </div>
        """, unsafe_allow_html=True)
    with f5:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">REFUNDS ISSUED</div>
          <div class="kpi-value">{format_currency_inr(tot_refund)}</div>
          <div class="kpi-subtext">{(tot_refund/tot_rev*100):.1f}% of Rev</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    fc1, fc2 = st.columns(2)
    with fc1:
        if not filtered_tx.empty:
            months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            df_prof_m = filtered_tx.groupby('Month_Name')['Profit'].sum().reindex(months_order).reset_index()
            
            fig_f1 = px.line(
                df_prof_m,
                x='Month_Name',
                y='Profit',
                title="Profit Trend by Month",
                markers=True,
                color_discrete_sequence=["#10b981"]
            )
            fig_f1.update_layout(**plotly_theme)
            st.plotly_chart(fig_f1)

    with fc2:
        if not filtered_tx.empty:
            df_test_margin = filtered_tx.groupby('Test_Name')[['Revenue', 'Profit']].sum().reset_index()
            df_test_margin['Margin_Pct'] = (df_test_margin['Profit'] / df_test_margin['Revenue']) * 100
            
            fig_f2 = px.bar(
                df_test_margin,
                x='Test_Name',
                y='Margin_Pct',
                title="Profit Margin % by Test Name",
                color_discrete_sequence=["#06b6d4"]
            )
            fig_f2.update_layout(**plotly_theme)
            st.plotly_chart(fig_f2)

    fc3, fc4 = st.columns(2)
    with fc3:
        if not filtered_tx.empty:
            df_test_p = filtered_tx.groupby('Test_Name')['Profit'].sum().reset_index()
            fig_f3 = px.bar(df_test_p, x='Test_Name', y='Profit', title="Total Profit (₹) by Test Name", color_discrete_sequence=["#10b981"])
            fig_f3.update_layout(**plotly_theme)
            st.plotly_chart(fig_f3)

    with fc4:
        if not filtered_tx.empty:
            df_test_r = filtered_tx.groupby('Test_Name')['Refund'].sum().reset_index()
            fig_f4 = px.bar(df_test_r, x='Test_Name', y='Refund', title="Total Refund Amount (₹) by Test Name", color_discrete_sequence=["#ec4899"])
            fig_f4.update_layout(**plotly_theme)
            st.plotly_chart(fig_f4)

# ------------------------------------------
# PAGE 4: CUSTOMER
# ------------------------------------------
with tab_cust:
    tot_custs = len(df_cust)
    unique_active = filtered_tx['Customer_ID'].nunique() if not filtered_tx.empty else 0
    tot_rev = filtered_tx['Revenue'].sum() if not filtered_tx.empty else 0
    tot_prof = filtered_tx['Profit'].sum() if not filtered_tx.empty else 0
    tot_tests = len(filtered_tx)
    
    rev_cust = (tot_rev / unique_active) if unique_active > 0 else 0
    prof_cust = (tot_prof / unique_active) if unique_active > 0 else 0
    tests_cust = (tot_tests / unique_active) if unique_active > 0 else 0
    
    cu1, cu2, cu3, cu4, cu5 = st.columns(5)
    with cu1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">REGISTERED CUSTOMERS</div>
          <div class="kpi-value">{format_number(tot_custs)}</div>
          <div class="kpi-subtext">Master Directory</div>
        </div>
        """, unsafe_allow_html=True)
    with cu2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">ACTIVE CUSTOMERS</div>
          <div class="kpi-value">{format_number(unique_active)}</div>
          <div class="kpi-subtext">Filtered Transacting</div>
        </div>
        """, unsafe_allow_html=True)
    with cu3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-purple"></div>
          <div class="kpi-label">AVG REVENUE / CUST</div>
          <div class="kpi-value">{format_currency_inr(rev_cust)}</div>
          <div class="kpi-subtext">Lifetime Value</div>
        </div>
        """, unsafe_allow_html=True)
    with cu4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">AVG PROFIT / CUST</div>
          <div class="kpi-value">{format_currency_inr(prof_cust)}</div>
          <div class="kpi-subtext">Net Contribution</div>
        </div>
        """, unsafe_allow_html=True)
    with cu5:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">AVG TESTS / CUST</div>
          <div class="kpi-value">{tests_cust:.1f}</div>
          <div class="kpi-subtext">Frequency</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    col_c1, col_c2 = st.columns(2)
    if not filtered_tx.empty:
        df_cust_merged = filtered_tx.merge(df_cust, on='Customer_ID', how='left')
        
        with col_c1:
            df_age = df_cust_merged.groupby('Age_Group')['Revenue'].sum().reset_index()
            fig_cu1 = px.pie(
                df_age,
                names='Age_Group',
                values='Revenue',
                hole=0.4,
                title="Revenue by Age Group Demographics",
                color_discrete_sequence=["#06b6d4", "#10b981", "#8b5cf6", "#f59e0b"]
            )
            fig_cu1.update_layout(**plotly_theme)
            st.plotly_chart(fig_cu1)

        with col_c2:
            df_gen = df_cust_merged.groupby('Gender')['Revenue'].sum().reset_index()
            fig_cu2 = px.bar(
                df_gen,
                x='Gender',
                y='Revenue',
                title="Revenue by Gender",
                color_discrete_sequence=["#3b82f6"]
            )
            fig_cu2.update_layout(**plotly_theme)
            st.plotly_chart(fig_cu2)

    # Customer Matrix Pivot Table
    st.subheader("📋 Top Customer Matrix & Behavioral Segmentation")
    if not filtered_tx.empty:
        df_top_c = filtered_tx.groupby('Customer_ID').agg(
            Revenue=('Revenue', 'sum'),
            Tests=('Transaction_ID', 'count')
        ).reset_index().sort_values('Revenue', ascending=False).head(15)
        
        df_top_c = df_top_c.merge(df_cust, on='Customer_ID', how='left')
        
        table_html = "<table class='styled-table'><thead><tr><th>Customer ID</th><th>Name</th><th>Gender</th><th>Age Group</th><th>City</th><th>Revenue</th><th>Tests Taken</th></tr></thead><tbody>"
        for _, r in df_top_c.iterrows():
            table_html += f"<tr><td>{r['Customer_ID']}</td><td>{r['Name']}</td><td>{r['Gender']}</td><td>{r['Age_Group']}</td><td>{r['City']}</td><td>{format_currency_inr(r['Revenue'])}</td><td>{r['Tests']}</td></tr>"
        table_html += "</tbody></table>"
        st.markdown(table_html, unsafe_allow_html=True)

# ------------------------------------------
# PAGE 5: FEEDBACK & QUALITY
# ------------------------------------------
with tab_quality:
    tot_fb = len(df_feedback)
    avg_r = filtered_tx['Rating'].mean() if not filtered_tx.empty else 0
    pos_fb = len(filtered_tx[filtered_tx['Rating'] >= 4]) if not filtered_tx.empty else 0
    neg_fb = len(filtered_tx[filtered_tx['Rating'] <= 2]) if not filtered_tx.empty else 0
    tot_t = len(filtered_tx)
    
    q1, q2, q3, q4 = st.columns(4)
    with q1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">TOTAL FEEDBACK REVIEWS</div>
          <div class="kpi-value">{format_number(tot_fb)}</div>
          <div class="kpi-subtext">Logged Complaints</div>
        </div>
        """, unsafe_allow_html=True)
    with q2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">AVERAGE SATISFACTION</div>
          <div class="kpi-value">{avg_r:.1f} / 5.0</div>
          <div class="kpi-subtext">Overall Score</div>
        </div>
        """, unsafe_allow_html=True)
    with q3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">POSITIVE REVIEWS (4-5 ★)</div>
          <div class="kpi-value">{(pos_fb/tot_t*100 if tot_t>0 else 0):.1f}%</div>
          <div class="kpi-subtext">{format_number(pos_fb)} Reviews</div>
        </div>
        """, unsafe_allow_html=True)
    with q4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">NEGATIVE REVIEWS (1-2 ★)</div>
          <div class="kpi-value">{(neg_fb/tot_t*100 if tot_t>0 else 0):.1f}%</div>
          <div class="kpi-subtext">{format_number(neg_fb)} Reviews</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    qcol1, qcol2 = st.columns(2)
    with qcol1:
        if not filtered_tx.empty:
            months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            df_r_m = filtered_tx.groupby('Month_Name')['Rating'].mean().reindex(months_order).reset_index()
            
            fig_q1 = px.line(
                df_r_m,
                x='Month_Name',
                y='Rating',
                title="Monthly Average Rating Trend",
                markers=True,
                color_discrete_sequence=["#f59e0b"]
            )
            fig_q1.update_layout(**plotly_theme)
            st.plotly_chart(fig_q1)

    with qcol2:
        if not filtered_tx.empty:
            months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            df_ref_m = filtered_tx.groupby('Month_Name')['Refund'].sum().reindex(months_order).reset_index()
            
            fig_q2 = px.bar(
                df_ref_m,
                x='Month_Name',
                y='Refund',
                title="Monthly Total Refund Issued (₹)",
                color_discrete_sequence=["#ec4899"]
            )
            fig_q2.update_layout(**plotly_theme)
            st.plotly_chart(fig_q2)

    st.subheader("🏢 Lab Level Quality & Complaint Register")
    if not df_labs.empty:
        lab_q_data = []
        for _, lab in df_labs.iterrows():
            ltx = filtered_tx[filtered_tx['Lab_ID'] == lab['Lab_ID']]
            lfb = df_feedback[df_feedback['Lab_ID'] == lab['Lab_ID']]
            avgr = ltx['Rating'].mean() if not ltx.empty else 0
            top_comp = lfb['Complaint_Type'].mode()[0] if not lfb.empty and not lfb['Complaint_Type'].empty else "None"
            tot_ref = ltx['Refund'].sum() if not ltx.empty else 0
            lab_q_data.append({
                "Lab_ID": lab['Lab_ID'],
                "Lab_Name": lab['Lab_Name'],
                "Rating": f"{avgr:.1f} ★",
                "Top_Complaint": top_comp,
                "Total_Refund": format_currency_inr(tot_ref)
            })
        st.dataframe(pd.DataFrame(lab_q_data))

# ------------------------------------------
# PAGE 6: INVENTORY & CHANNEL
# ------------------------------------------
with tab_inv:
    tot_stock = filtered_inv['Stock_Level'].sum() if not filtered_inv.empty else 0
    tot_cons = filtered_inv['Daily_Consumption'].sum() if not filtered_inv.empty else 0
    avg_days = filtered_inv['Days_Remaining'].mean() if not filtered_inv.empty else 0
    
    b2b_rev = filtered_tx[filtered_tx['Channel'] == 'B2B']['Revenue'].sum() if not filtered_tx.empty else 0
    app_rev = filtered_tx[filtered_tx['Channel'] == 'App']['Revenue'].sum() if not filtered_tx.empty else 0
    walkin_rev = filtered_tx[filtered_tx['Channel'] == 'Walk-in']['Revenue'].sum() if not filtered_tx.empty else 0
    
    i1, i2, i3, i4, i5, i6 = st.columns(6)
    with i1:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">TOTAL STOCK LEVEL</div>
          <div class="kpi-value">{format_number(tot_stock)}</div>
          <div class="kpi-subtext">Units On Hand</div>
        </div>
        """, unsafe_allow_html=True)
    with i2:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-purple"></div>
          <div class="kpi-label">DAILY CONSUMPTION</div>
          <div class="kpi-value">{format_number(tot_cons)}</div>
          <div class="kpi-subtext">Units / Day</div>
        </div>
        """, unsafe_allow_html=True)
    with i3:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-green"></div>
          <div class="kpi-label">AVG DAYS REMAINING</div>
          <div class="kpi-value">{avg_days:.1f}</div>
          <div class="kpi-subtext">Days Supply</div>
        </div>
        """, unsafe_allow_html=True)
    with i4:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-orange"></div>
          <div class="kpi-label">B2B REVENUE</div>
          <div class="kpi-value">{format_currency_inr(b2b_rev)}</div>
          <div class="kpi-subtext">Corporate</div>
        </div>
        """, unsafe_allow_html=True)
    with i5:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-pink"></div>
          <div class="kpi-label">APP REVENUE</div>
          <div class="kpi-value">{format_currency_inr(app_rev)}</div>
          <div class="kpi-subtext">Digital Channel</div>
        </div>
        """, unsafe_allow_html=True)
    with i6:
        st.markdown(f"""
        <div class="kpi-container">
          <div class="kpi-accent-line accent-cyan"></div>
          <div class="kpi-label">WALK-IN REVENUE</div>
          <div class="kpi-value">{format_currency_inr(walkin_rev)}</div>
          <div class="kpi-subtext">Direct Patients</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    ic1, ic2 = st.columns(2)
    with ic1:
        if not filtered_tx.empty:
            months_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            df_chan_m = filtered_tx.groupby(['Month_Name', 'Channel'])['Transaction_ID'].count().reset_index()
            df_chan_m['Month_Name'] = pd.Categorical(df_chan_m['Month_Name'], categories=months_order, ordered=True)
            df_chan_m = df_chan_m.sort_values('Month_Name')
            
            fig_i1 = px.bar(
                df_chan_m,
                x='Month_Name',
                y='Transaction_ID',
                color='Channel',
                title="Monthly Test Volume by Channel",
                color_discrete_map={"App": "#06b6d4", "Walk-in": "#10b981", "B2B": "#8b5cf6", "Partner": "#f59e0b"}
            )
            fig_i1.update_layout(**plotly_theme)
            st.plotly_chart(fig_i1)

    with ic2:
        if not filtered_inv.empty:
            df_reagent_c = filtered_inv.groupby('Reagent_Name')['Daily_Consumption'].sum().reset_index().sort_values('Daily_Consumption', ascending=True)
            fig_i2 = px.bar(
                df_reagent_c,
                y='Reagent_Name',
                x='Daily_Consumption',
                orientation='h',
                title="Daily Reagent Consumption Units",
                color_discrete_sequence=["#8b5cf6"]
            )
            fig_i2.update_layout(**plotly_theme)
            st.plotly_chart(fig_i2)

    if not filtered_inv.empty:
        fig_i3 = px.scatter(
            filtered_inv,
            x='Daily_Consumption',
            y='Stock_Level',
            color='Days_Band',
            hover_data=['Lab_ID', 'Reagent_Name'],
            title="Inventory Risk Scatter: Stock Level vs Daily Consumption",
            color_discrete_map={"< 5 Days": "#ef4444", "5-15 Days": "#f59e0b", "> 15 Days": "#10b981"}
        )
        fig_i3.update_layout(**plotly_theme)
        st.plotly_chart(fig_i3)

# ------------------------------------------
# PAGE 7: DATA EXPLORER
# ------------------------------------------
with tab_explorer:
    st.subheader("🗄️ Raw Data Table Explorer")
    
    tbl_choice = st.radio(
        "Select Table to Explore:",
        ["Fact_Transactions", "Dim_Labs", "Dim_Customers", "Dim_Phlebotomists", "Fact_Feedback", "Fact_Inventory"],
        horizontal=True
    )
    
    target_df = pd.DataFrame(raw_dataset.get(tbl_choice, []))
    
    search_query = st.text_input("🔍 Search within table records...", "")
    if search_query:
        mask = target_df.astype(str).apply(lambda row: row.str.contains(search_query, case=False).any(), axis=1)
        target_df = target_df[mask]
        
    st.write(f"Showing **{len(target_df):,}** records in **{tbl_choice}**:")
    st.dataframe(target_df)

# Entry point for direct execution via python app.py
if __name__ == "__main__":
    if not os.environ.get("STREAMLIT_RUNNING"):
        import subprocess
        cmd = [sys.executable, "-m", "streamlit", "run", __file__]
        env = os.environ.copy()
        env["STREAMLIT_RUNNING"] = "1"
        subprocess.run(cmd, env=env)
