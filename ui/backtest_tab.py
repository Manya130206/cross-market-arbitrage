import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data.fetcher import fetch_live
from services.scanner import scan_market
import numpy as np

def render_backtest_tab(stocks, tx_cost, min_net, qty):
    st.markdown('<p class="section-header">Backtest Engine</p>', unsafe_allow_html=True)
    
    # Backtest parameters
    col1, col2, col3 = st.columns(3)
    with col1:
        initial_capital = st.number_input("Initial Capital (₹)", 10000, 10000000, 100000, step=10000)
    with col2:
        risk_per_trade = st.slider("Risk per Trade (%)", 1, 10, 2)
    with col3:
        st.markdown("<br>", unsafe_allow_html=True)
        run_backtest = st.button("Run Backtest", use_container_width=True)
    
    if run_backtest:
        with st.spinner("Running simulation..."):
            # Simulate backtest
            prices = fetch_live(stocks)
            trades = scan_market(prices, tx_cost, min_net, qty)
            
            if not trades:
                st.info("No trading signals found for the current parameters")
                return
            
            # Create backtest simulation
            df = pd.DataFrame(trades)
            df['cumulative'] = df['net_pnl'].cumsum()
            df['portfolio_value'] = initial_capital + df['cumulative']
            df['returns'] = df['portfolio_value'].pct_change().fillna(0)
            
            # Performance metrics
            total_return = (df['portfolio_value'].iloc[-1] - initial_capital) / initial_capital * 100
            sharpe_ratio = df['returns'].mean() / df['returns'].std() * np.sqrt(252) if df['returns'].std() > 0 else 0
            max_drawdown = (df['portfolio_value'].cummax() - df['portfolio_value']).max()
            win_rate = (df['net_pnl'] > 0).sum() / len(df) * 100
            
            # Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Total Return</div>
                    <div class="stat-value" style="color: #B0E4CC;">
                        {total_return:.1f}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Sharpe Ratio</div>
                    <div class="stat-value">{sharpe_ratio:.2f}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Max Drawdown</div>
                    <div class="stat-value">₹{max_drawdown:,.0f}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-label">Win Rate</div>
                    <div class="stat-value">{win_rate:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Portfolio chart
            st.markdown('<p class="section-header">Portfolio Performance</p>', unsafe_allow_html=True)
            
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=('Portfolio Value', 'Returns per Trade'),
                vertical_spacing=0.1
            )
            
            # Portfolio value
            fig.add_trace(
                go.Scatter(x=df.index, y=df['portfolio_value'], 
                          mode='lines', name='Portfolio Value',
                          line=dict(color='#408A71', width=2)),
                row=1, col=1
            )
            
            # Returns
            colors = ['#B0E4CC' if x > 0 else '#285A48' for x in df['net_pnl']]
            fig.add_trace(
                go.Bar(x=df.index, y=df['net_pnl'], 
                       name='P&L per Trade', marker_color=colors),
                row=2, col=1
            )
            
            fig.update_layout(
                height=500,
                plot_bgcolor='#091413',
                paper_bgcolor='#091413',
                font_color='#B0E4CC',
                showlegend=False
            )
            
            fig.update_xaxes(title_text="Trade Number", row=2, col=1, gridcolor='#285A48')
            fig.update_yaxes(title_text="Portfolio Value (₹)", row=1, col=1, gridcolor='#285A48')
            fig.update_yaxes(title_text="P&L (₹)", row=2, col=1, gridcolor='#285A48')
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Trade details
            st.markdown('<p class="section-header">Trade Details</p>', unsafe_allow_html=True)
            
            display_df = df[['stock', 'direction', 'net_pnl']].copy()
            display_df['net_pnl'] = display_df['net_pnl'].apply(lambda x: f"₹{x:,.2f}")
            display_df.columns = ['Stock', 'Action', 'P&L']
            
            st.dataframe(display_df, use_container_width=True)