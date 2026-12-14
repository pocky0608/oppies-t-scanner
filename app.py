import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Oppie T-Scanner v3.3", layout="wide")
st.title("🚀 Oppie T-Scanner v3.3")
st.caption("VWAP Pullback + 自訂掃描 + 倉位計算 + 可刪除警報 | 純教育工具")

# Sidebar 只放帳戶設定
st.sidebar.header("💰 帳戶設定")
max_risk = st.sidebar.number_input("單筆最大風險 (HKD)", value=80, min_value=30, key="max_risk")
atr_multiplier = st.sidebar.slider("止蝕 ATR 倍數", 0.8, 1.5, 1.0, 0.1, key="atr_mult")
rr_target = st.sidebar.slider("目標 R:R", 1.5, 3.0, 2.0, 0.1, key="rr_target")

tab1, tab2, tab3, tab4 = st.tabs(["📡 掃描器", "🧮 倉位計算器", "📈 互動圖表", "🛎️ Alert"])

def fetch_data(ticker, market_choice):
    try:
        t = ticker.strip().upper()
        if market_choice == "HK" and not t.endswith(".HK"):
            t += ".HK"
        if market_choice == "US" and ".HK" in t:
            t = t.replace(".HK", "")
        stock = yf.Ticker(t)
        hist = stock.history(period="5d", interval="5m")
        today = stock.history(period="1d", interval="5m")
        if hist.empty or today.empty: 
            return None
        price = round(today['Close'].iloc[-1], 2)
        vol = int(today['Volume'].iloc[-1])
        avg_vol = int(hist['Volume'].mean())
        rvol = round(vol / avg_vol, 2) if avg_vol > 0 else 1.0
        tr = pd.concat([(hist['High']-hist['Low']), 
                        abs(hist['High']-hist['Close'].shift()), 
                        abs(hist['Low']-hist['Close'].shift())], axis=1).max(axis=1)
        atr = round(tr.rolling(14).mean().iloc[-1], 3)
        vwap = round((today['Close'] * today['Volume']).sum() / today['Volume'].sum(), 2)
        return {'price': price, 'vwap': vwap, 'atr': atr, 'rvol': rvol, 'ticker': t}
    except:
        return None

# ====================== 掃描器 ======================
with tab1:
    st.subheader("🔍 掃描器")
    
    col_m1, col_m2 = st.columns([1, 2])
    with col_m1:
        market = st.selectbox("選擇市場", ["HK", "US"], index=0, key="market_tab")
    
    with col_m2:
        default_hk = "0700,9988,2318,0005,0388,1024"
        default_us = "SFIX,SMCI,JBLU,ARM,NVDA,TSLA"
        default_list = default_hk if market == "HK" else default_us
        
        custom_list = st.text_input(
            "自訂掃描清單 (用逗號分隔)", 
            value=default_list,
            placeholder="例如：9988,0700,SFIX,0388",
            key="custom_watchlist"
        )
    
    st.caption("💡 清空後再按「開始掃描」就會用上方預設清單")
    
    if st.button("🚀 開始掃描", type="primary", key="scan_btn"):
        tickers = [t.strip() for t in custom_list.split(",") if t.strip()]
        if not tickers:
            tickers = [t.strip() for t in default_list.split(",")]
        
        results = []
        for t in tickers:
            d = fetch_data(t, market)
            if d and d['rvol'] >= 1.5:
                bias = "Long (VWAP Pullback)" if d['price'] > d['vwap'] else "Monitor"
                results.append([d['ticker'], d['price'], d['vwap'], d['atr'], d['rvol'], bias])
        
        if results:
            df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "ATR", "RVOL", "Bias"])
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.success(f"掃描完成！找到 {len(results)} 個 RVOL ≥ 1.5 的機會")
        else:
            st.info("暫無明顯高 RVOL 機會")

# ====================== 其他 tab (保持不變) ======================
with tab2:
    st.subheader("🧮 倉位計算器")
    ticker_input = st.text_input("Ticker", "9988", key="calc_ticker")
    live = fetch_data(ticker_input, market)
    if live:
        st.info(f"**即時**: {live['ticker']} | 現價 ${live['price']} | VWAP ${live['vwap']} | RVOL {live['rvol']} | ATR {live['atr']}")
    
    entry = st.number_input("計劃 Entry", value=live['price'] if live else 100.0, format="%.2f", key="entry_input")
    atr = st.number_input("ATR(14)", value=live['atr'] if live else 2.5, format="%.3f", key="atr_input")
    
    if st.button("計算倉位 + Levels", type="primary", key="calc_btn"):
        sl = round(entry - (atr * atr_multiplier), 2)
        risk_per_share = max(round(entry - sl, 3), 0.01)
        shares = int(max_risk / risk_per_share)
        target = round(entry + (risk_per_share * rr_target), 2)
        profit = round(shares * (target - entry), 1)
        st.table(pd.DataFrame({
            "項目": ["Entry", "Stop Loss", "Target", "股數", "單筆風險", "潛在利潤"],
            "數值": [f"${entry}", f"${sl}", f"${target}", f"{shares}股", f"HKD {max_risk}", f"HKD {profit}"]
        }))
        st.success("計算完成 • 嚴守止蝕！")

with tab3:
    st.subheader("📈 5分鐘圖表 (VWAP)")
    chart_input = st.text_input("輸入 Ticker 睇圖", "9988", key="chart_ticker")
    if st.button("繪製圖表", key="plot_btn"):
        data = fetch_data(chart_input, market)
        if data:
            sym = chart_input.upper().replace(".HK","")
            hist = yf.download(sym, period="1d", interval="5m")
            if not hist.empty:
                tp = (hist['High'] + hist['Low'] + hist['Close']) / 3
                hist['VWAP'] = (tp * hist['Volume']).cumsum() / hist['Volume'].cumsum()
                fig = go.Figure()
                fig.add_trace(go.Candlestick(x=hist.index, open=hist['Open'], high=hist['High'], low=hist['Low'], close=hist['Close'], name="K線"))
                fig.add_trace(go.Scatter(x=hist.index, y=hist['VWAP'], line=dict(color='orange', width=2.5), name="VWAP"))
                fig.update_layout(title=f"{data['ticker']} 5分鐘圖表 (VWAP)", height=650, xaxis_rangeslider_visible=False)
                st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("🛎️ Alert Manager")
    if 'alerts' not in st.session_state:
        st.session_state.alerts = []
    
    col1, col2 = st.columns([2, 2])
    with col1:
        alert_input = st.text_input("Ticker", "9988", key="alert_ticker")
        a_ticker = alert_input.upper().strip()
    with col2:
        cond = st.selectbox("條件", ["Price >", "Price <", "RVOL >", "Near VWAP"], key="alert_condition")
    val = st.number_input("目標值", value=100.0, format="%.2f", key="alert_value")
    
    if st.button("新增警報", key="add_alert_btn"):
        st.session_state.alerts.append({"ticker": a_ticker, "condition": cond, "value": val})
        st.success(f"已加入 {a_ticker} {cond} {val}")
        st.rerun()
    
    st.subheader("已設定警報")
    if st.session_state.alerts:
        for i, alert in enumerate(st.session_state.alerts[:]):
            col_a, col_b = st.columns([5, 1])
            with col_a:
                st.write(f"{alert['ticker']} | {alert['condition']} {alert['value']}")
            with col_b:
                if st.button("🗑️", key=f"del_{i}"):
                    st.session_state.alerts.pop(i)
                    st.rerun()
    else:
        st.info("目前沒有警報")

    if st.button("清除所有警報"):
        st.session_state.alerts.clear()
        st.success("已清除所有警報")
        st.rerun()

st.caption("**免責聲明**：純教育用途 • 請 Paper Trade • 交易有風險")
