import streamlit as st
from utils.constants import ALL_STOCKS
from ui.scan_tab import render_scan_tab
from ui.trades_tab import render_trades_tab
from ui.backtest_tab import render_backtest_tab
from storage.models import Base
from storage.db import engine
import datetime

st.set_page_config(
    page_title="Arbitrage Trading System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Dark theme with your color palette: #091413 (bg), #285A48, #408A71, #B0E4CC (light text)
st.markdown("""
<style>
    /* Main container - Dark background */
    .stApp {
        background-color: #091413;
    }
    
    /* Headers */
    .main-header {
        font-size: 1.8rem;
        font-weight: 500;
        color: #B0E4CC;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #408A71;
    }
    
    .section-header {
        font-size: 1.2rem;
        font-weight: 500;
        color: #B0E4CC;
        margin: 1rem 0 0.75rem 0;
        letter-spacing: -0.2px;
    }
    
    /* Cards */
    .stat-card {
        background: #1a2a24;
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.3);
        border: 1px solid #285A48;
        transition: all 0.2s;
    }
    
    .stat-card:hover {
        border-color: #408A71;
        box-shadow: 0 2px 4px rgba(64,138,113,0.2);
        background: #1f322b;
    }
    
    .stat-label {
        color: #408A71;
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stat-value {
        color: #B0E4CC;
        font-size: 1.5rem;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #285A48;
        color: #B0E4CC;
        font-weight: 500;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background-color: #408A71;
        color: #091413;
        transform: translateY(-1px);
        box-shadow: 0 2px 8px rgba(64,138,113,0.3);
    }
    
    /* Sidebar */
    .css-1d391kg, [data-testid="stSidebar"] {
        background-color: #0f1e1a;
        border-right: 1px solid #285A48;
    }
    
    /* Sidebar text */
    .css-1d391kg .stMarkdown, [data-testid="stSidebar"] .stMarkdown {
        color: #B0E4CC;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background-color: transparent;
        padding: 0;
        border-bottom: 1px solid #285A48;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 6px 6px 0 0;
        padding: 0.5rem 1rem;
        font-weight: 500;
        color: #408A71;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #285A48;
        color: #B0E4CC;
    }
    
    /* Dataframe */
    .dataframe {
        background-color: #1a2a24;
        border-radius: 6px;
        border: 1px solid #285A48;
        color: #B0E4CC;
    }
    
    /* Metric cards */
    .metric-container {
        background: #1a2a24;
        border-radius: 8px;
        padding: 1rem;
        border: 1px solid #285A48;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 500;
        color: #B0E4CC;
    }
    
    .metric-label {
        color: #408A71;
        font-size: 0.75rem;
        margin-top: 0.25rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Status badges */
    .badge-success {
        background-color: #285A48;
        color: #B0E4CC;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 500;
    }
    
    .badge-warning {
        background-color: #408A71;
        color: #091413;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 500;
    }
    
    /* Alerts */
    .stAlert {
        border-radius: 6px;
        border-left: 3px solid;
    }
    
    /* Dividers */
    hr {
        margin: 1rem 0;
        border-color: #285A48;
    }
    
    /* Sidebar custom */
    .sidebar-status {
        background-color: #1a2a24;
        padding: 0.75rem;
        border-radius: 6px;
        border: 1px solid #285A48;
    }
    
    /* Select boxes, inputs, labels */
    .stSelectbox label, .stMultiSelect label, .stNumberInput label, .stSlider label {
        color: #B0E4CC !important;
    }
    
    .stSelectbox div, .stMultiSelect div, .stNumberInput input {
        background-color: #1a2a24 !important;
        color: #B0E4CC !important;
        border-color: #285A48 !important;
    }
    
    /* Text input */
    .stTextInput input {
        background-color: #1a2a24;
        color: #B0E4CC;
        border-color: #285A48;
    }
    
    /* Info/Warning/Success messages */
    .stAlert {
        background-color: #1a2a24;
        color: #B0E4CC;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1a2a24;
        color: #B0E4CC;
        border-color: #285A48;
    }
    
    /* Plotly charts background */
    .js-plotly-plot .plotly .main-svg {
        background-color: #091413 !important;
    }
    
    /* General text */
    .stMarkdown, p, div, span {
        color: #B0E4CC;
    }
    
    /* Metric delta */
    .stMetric {
        background-color: #1a2a24;
        border-radius: 8px;
        padding: 0.5rem;
        border: 1px solid #285A48;
    }
    
    .stMetric label {
        color: #408A71 !important;
    }
    
    .stMetric div {
        color: #B0E4CC !important;
    }
</style>
""", unsafe_allow_html=True)

Base.metadata.create_all(bind=engine)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style="text-align: left; padding: 0.5rem 0 1rem 0;">
        <h2 style="color: #B0E4CC; margin-bottom: 0.25rem; font-weight: 500;">Arbitrage System</h2>
        <p style="color: #408A71; font-size: 0.8rem;">NSE-BSE Trading Platform</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Market Status
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    st.markdown(f"""
    <div class="sidebar-status">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span style="color: #408A71; font-size: 0.8rem;">Market Status</span>
            <span class="badge-success">Live</span>
        </div>
        <div style="color: #B0E4CC; font-size: 0.7rem; margin-top: 0.5rem;">
            Last update: {current_time}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Configuration
    st.markdown('<p class="section-header">Configuration</p>', unsafe_allow_html=True)
    
    stocks = st.multiselect(
        "Select Stocks",
        ALL_STOCKS,
        default=ALL_STOCKS[:5],
        help="Choose stocks to monitor"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        tx_cost = st.slider("Transaction Cost", 1, 10, 3, help="bps")
    with col2:
        min_net = st.slider("Minimum Spread", 1, 20, 5, help="bps")
    
    qty = st.number_input("Position Size", 1, 1000, 100, help="Shares per trade")
    
    # System Info
    st.markdown("---")
    st.markdown('<p class="section-header">System</p>', unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background: #1a2a24; padding: 0.75rem; border-radius: 6px; border: 1px solid #285A48;">
        <div style="color: #408A71; font-size: 0.75rem;">Status: Operational</div>
        <div style="color: #408A71; font-size: 0.75rem; margin-top: 0.25rem;">Data Source: Yahoo Finance</div>
        <div style="color: #408A71; font-size: 0.75rem; margin-top: 0.25rem;">Version: 2.0</div>
    </div>
    """, unsafe_allow_html=True)

# Main content
st.markdown('<div class="main-header">Arbitrage Trading Dashboard</div>', unsafe_allow_html=True)

# Tabs
tab1, tab2, tab3 = st.tabs(["Scan & Trade", "Trade History", "Backtest"])

with tab1:
    render_scan_tab(stocks, tx_cost, min_net, qty)

with tab2:
    render_trades_tab()

with tab3:
    render_backtest_tab(stocks, tx_cost, min_net, qty)