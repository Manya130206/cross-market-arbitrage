import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from storage.db import get_session
from storage.models import TradeORM
from datetime import datetime

def render_trades_tab():
    st.markdown('<p class="section-header">Trade History</p>', unsafe_allow_html=True)
    
    session = get_session()
    rows = session.query(TradeORM).order_by(TradeORM.time.desc()).all()
    session.close()
    
    if not rows:
        st.info("No trades executed yet. Start scanning to see your trading history.")
        return
    
    # Convert to DataFrame
    data = [{
        "timestamp": r.time,
        "stock": r.stock,
        "pnl": r.net_pnl,
        "quantity": r.qty,
        "direction": r.direction,
        "nse": r.nse_price,
        "bse": r.bse_price
    } for r in rows]
    
    df = pd.DataFrame(data)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    total_pnl = df['pnl'].sum()
    win_rate = (df['pnl'] > 0).sum() / len(df) * 100
    avg_pnl = df['pnl'].mean()
    total_trades = len(df)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Total P&L</div>
            <div class="stat-value" style="color: #B0E4CC;">
                ₹{total_pnl:,.2f}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Win Rate</div>
            <div class="stat-value">{win_rate:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Avg P&L</div>
            <div class="stat-value">₹{avg_pnl:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Total Trades</div>
            <div class="stat-value">{total_trades}</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<p class="section-header">P&L Progression</p>', unsafe_allow_html=True)
        df_cumsum = df.sort_values('timestamp')
        df_cumsum['cumulative_pnl'] = df_cumsum['pnl'].cumsum()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_cumsum['timestamp'],
            y=df_cumsum['cumulative_pnl'],
            mode='lines+markers',
            name='Cumulative P&L',
            line=dict(color='#408A71', width=2),
            marker=dict(size=6, color='#B0E4CC')
        ))
        fig.update_layout(
            plot_bgcolor='#091413',
            paper_bgcolor='#091413',
            font_color='#B0E4CC',
            xaxis_title="Date",
            yaxis_title="P&L (₹)",
            hovermode='x',
            showlegend=False,
            xaxis=dict(gridcolor='#285A48'),
            yaxis=dict(gridcolor='#285A48')
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<p class="section-header">P&L Distribution</p>', unsafe_allow_html=True)
        fig = px.histogram(df, x='pnl', nbins=20, 
                          color_discrete_sequence=['#408A71'])
        fig.update_layout(
            plot_bgcolor='#091413',
            paper_bgcolor='#091413',
            font_color='#B0E4CC',
            xaxis_title="P&L per Trade (₹)",
            yaxis_title="Frequency",
            showlegend=False,
            xaxis=dict(gridcolor='#285A48'),
            yaxis=dict(gridcolor='#285A48')
        )
        fig.add_vline(x=0, line_dash="dash", line_color="#B0E4CC")
        st.plotly_chart(fig, use_container_width=True)
    
    # Top performers
    st.markdown('<p class="section-header">Performance by Stock</p>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    
    stock_pnl = df.groupby('stock')['pnl'].sum().sort_values(ascending=False)
    
    if len(stock_pnl) > 0:
        top_stock = stock_pnl.index[0]
        top_pnl = stock_pnl.values[0]
        
        worst_stock = stock_pnl.index[-1]
        worst_pnl = stock_pnl.values[-1]
        
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Best Performer</div>
                <div class="stat-value">{top_stock}</div>
                <div class="stat-label" style="color: #408A71;">+₹{top_pnl:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Worst Performer</div>
                <div class="stat-value">{worst_stock}</div>
                <div class="stat-label" style="color: #408A71;">₹{worst_pnl:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_pnl_stock = df.groupby('stock')['pnl'].mean().mean()
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-label">Avg per Stock</div>
                <div class="stat-value">₹{avg_pnl_stock:,.2f}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Trade history table with filters
    st.markdown('<p class="section-header">Trade Log</p>', unsafe_allow_html=True)
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        stock_filter = st.multiselect("Filter by Stock", options=df['stock'].unique(), key="stock_filter")
    with col2:
        date_range = st.date_input("Date Range", 
                                   [df['timestamp'].min().date(), df['timestamp'].max().date()],
                                   key="date_range")
    with col3:
        pnl_filter = st.selectbox("Filter by P&L", ["All", "Profitable Only", "Loss Only"], key="pnl_filter")
    
    # Apply filters
    filtered_df = df.copy()
    if stock_filter:
        filtered_df = filtered_df[filtered_df['stock'].isin(stock_filter)]
    if len(date_range) == 2:
        filtered_df = filtered_df[(filtered_df['timestamp'].dt.date >= date_range[0]) & 
                                  (filtered_df['timestamp'].dt.date <= date_range[1])]
    if pnl_filter == "Profitable Only":
        filtered_df = filtered_df[filtered_df['pnl'] > 0]
    elif pnl_filter == "Loss Only":
        filtered_df = filtered_df[filtered_df['pnl'] < 0]
    
    # Display table
    display_df = filtered_df[['timestamp', 'stock', 'direction', 'quantity', 'pnl']].copy()
    display_df['pnl'] = display_df['pnl'].apply(lambda x: f"₹{x:,.2f}")
    display_df.columns = ['Date & Time', 'Stock', 'Action', 'Quantity', 'P&L']
    
    st.dataframe(display_df, use_container_width=True)
    
    # Export
    if st.button("Export to CSV"):
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name=f"trades_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )