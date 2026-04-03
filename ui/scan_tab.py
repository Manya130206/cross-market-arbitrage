import streamlit as st
import pandas as pd
from data.fetcher import fetch_live
from services.scanner import scan_market
from storage.repository import save_trade
import time

def render_scan_tab(stocks, tx_cost, min_net, qty):
    # Stats row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Monitoring</div>
            <div class="stat-value">{len(stocks)}</div>
            <div class="stat-label" style="margin-top: 0.25rem;">active symbols</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Threshold</div>
            <div class="stat-value">{min_net} bps</div>
            <div class="stat-label" style="margin-top: 0.25rem;">minimum spread</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Position Size</div>
            <div class="stat-value">{qty}</div>
            <div class="stat-label" style="margin-top: 0.25rem;">shares per trade</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Scan button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        scan_button = st.button("Scan Market", use_container_width=True)
    
    if scan_button:
        with st.spinner("Analyzing market data..."):
            time.sleep(0.5)
            prices = fetch_live(stocks)
            trades = scan_market(prices, tx_cost, min_net, qty)
            
            if not trades:
                st.info("No arbitrage opportunities found with current settings")
                st.markdown("""
                <div style="background: #1a2a24; padding: 0.75rem; border-radius: 6px; margin-top: 0.5rem; border: 1px solid #408A71;">
                    <span style="color: #B0E4CC;">Tip: Try lowering the minimum spread or increasing transaction cost tolerance</span>
                </div>
                """, unsafe_allow_html=True)
                return
            
            # Save trades
            for t in trades:
                save_trade(t)
            
            st.success(f"{len(trades)} trade(s) executed")
            
            # Display trades
            df = pd.DataFrame(trades)
            
            st.markdown('<p class="section-header">Trade Execution Summary</p>', unsafe_allow_html=True)
            
            # Format dataframe
            display_df = df[['stock', 'direction', 'nse_price', 'bse_price', 'net_pnl']].copy()
            display_df['net_pnl'] = display_df['net_pnl'].apply(lambda x: f"₹{x:,.2f}")
            display_df.columns = ['Stock', 'Action', 'NSE Price', 'BSE Price', 'Net P&L']
            
            st.dataframe(display_df, use_container_width=True)
            
            # P&L Summary
            total_pnl = df['net_pnl'].sum()
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-value">₹{total_pnl:,.2f}</div>
                    <div class="metric-label">Total P&L</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                avg_pnl = df['net_pnl'].mean()
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-value">₹{avg_pnl:,.2f}</div>
                    <div class="metric-label">Average per Trade</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                win_rate = (df['net_pnl'] > 0).sum() / len(df) * 100
                st.markdown(f"""
                <div class="metric-container">
                    <div class="metric-value">{win_rate:.0f}%</div>
                    <div class="metric-label">Win Rate</div>
                </div>
                """, unsafe_allow_html=True)