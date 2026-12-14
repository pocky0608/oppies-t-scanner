import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Oppie T-Scanner v3", layout="wide")
st.title("🚀 Oppie T-Scanner v3")
st.caption("VWAP Pullback + 倉位計算 + 圖表 | 純教育工具 | 2026-12-14")

st.sidebar.header("💰 帳戶設定")
max_risk = st.sidebar.number_input("單筆最大風險 (HKD)", value=80, min_value=30, key="max_risk")
atr_multiplier = st.sidebar.slider("止蝕 ATR 倍數", 0.8, 1.5, 1.0, 0.1, key="atr_mult")
rr_target = st.sidebar.slider("目標 R:R", 1.5, 3.0, 2.0, 0.1, key="rr_target")
market = st.sidebar.selectbox("市場", ["US", "HK"], key="market_select")

tab1, tab2, tab3, tab4 = st.tabs(["📡 掃描器", "🧮 倉位計算器", "📈 互動圖表", "🛎️ Alert"])

def fetch_data(ticker):
    try:
        if market == "HK" and not ticker.endswith(".HK"):
            ticker += ".HK"
        if market == "US" and ".HK" in ticker:
            ticker = ticker.replace(".HK", "")
        stock = yf.Ticker(ticker)
        hist = stock.history(period="5d", interval="5m")
        today = stock.history(period="1d", interval="5m")
        if hist.empty or today.empty: return None
        price = round(today['Close'].iloc[-1], 2)
        vol = int(today['Volume'].iloc[-1])
        avg_vol = int(hist['Volume'].mean())
        rvol = round(vol / avg_vol, 1) if avg_vol > 0 else 1.0
        tr = pd.concat([(hist['High']-hist['Low']), abs(hist['High']-hist['Close'].shift()), abs(hist['Low']-hist['Close'].shift())], axis=1).max(axis=1)
        atr = round(tr.rolling(14).mean().iloc[-1], 3)
        vwap = round((today['Close'] * today['Volume']).sum() / today['Volume'].sum(), 2)
        return {'price': price, 'vwap': vwap, 'atr': atr, 'rvol': rvol, 'ticker': ticker}
    except:
        return None

with tab1:
    st.subheader("🔍 掃描器")
    watchlist = ["SFIX", "SMCI", "JBLU", "9988", "0700", "0005"]
    if st.button("開始掃描", type="primary", key="scan_btn"):
        results = []
        for t in watchlist:
            d = fetch_data(t)
            if d and d['rvol'] >= 2.0:
                bias = "Long (VWAP Pullback)" if d['price'] > d['vwap'] else "Monitor"
                results.append([d['ticker'], d['price'], d['vwap'], d['atr'], d['rvol'], bias])
        if results:
            df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "ATR", "RVOL", "Bias"])
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.success("掃描完成。只做 RVOL 強 + Clean Setup")
        else:
            st.info("暫無明顯高 RVOL 機會")

with tab2:
    st.subheader("🧮 倉位計算器")
    ticker_input = st.text_input("Ticker", "SFIX", key="calc_ticker")
    ticker = ticker_input.upper().strip() if ticker_input else "SFIX"
    live = fetch_data(ticker)
    if live:
        st.info(f"**即時**: ${live['price']} | VWAP ${live['vwap']} | RVOL {live['rvol']} | ATR {live['atr']}")
    entry = st.number_input("計劃 Entry", value=live['price'] if live else 10.0, format="%.2f", key="entry_input")
    atr = st.number_input("ATR(14)", value=live['atr'] if live else 0.35, format="%.3f", key="atr_input")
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
        st.success("已計算完成。嚴守止蝕！")

with tab3:
    st.subheader("📈 5分鐘圖表 (VWAP)")
    chart_input = st.text_input("輸入 Ticker 睇圖", "SFIX", key="chart_ticker")
    ct = chart_input.upper().strip() if chart_input else "SFIX"
    if st.button("繪製圖表", key="plot_btn"):
        data = fetch_data(ct)
        if data:
            sym = ct.replace(".HK","") if ct.endswith(".HK") else ct
            hist = yf.download(sym, period="1d", interval="5m")
            if not hist.empty:
                tp = (hist['High'] + hist['Low'] + hist['Close']) / 3
                hist['VWAP'] = (tp * hist['Volume']).cumsum() / hist['Volume'].cumsum()
                fig = go.Figure()
                fig.add_trace(go.Candlestick(x=hist.index, open=hist['Open'], high=hist['High'], low=hist['Low'], close=hist['Close'], name="K線"))
                fig.add_trace(go.Scatter(x=hist.index, y=hist['VWAP'], line=dict(color='orange', width=2.5), name="VWAP"))
                fig.update_layout(title=f"{data['ticker']} 5分鐘圖表", height=650, xaxis_rangeslider_visible=False)
                st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("🛎️ Alert Manager")
    if 'alerts' not in st.session_state:
        st.session_state.alerts = []
    col1, col2 = st.columns(2)
    with col1:
        alert_input = st.text_input("Ticker", "SFIX", key="alert_ticker")
        a_ticker = alert_input.upper().strip() if alert_input else "SFIX"
    with col2:
        cond = st.selectbox("條件", ["Price >", "Price <", "RVOL >", "Near VWAP"], key="alert_condition")
    val = st.number_input("目標值", value=5.0, format="%.2f", key="alert_value")
    if st.button("新增警報", key="add_alert_btn"):
        st.session_state.alerts.append({"ticker": a_ticker, "condition": cond, "value": val})
        st.success(f"已加入 {a_ticker} {cond} {val}")
    if st.button("檢查所有警報", key="check_alert_btn"):
        triggered = []
        for alert in st.session_state.alerts:
            d = fetch_data(alert["ticker"])
            if d:
                if (alert["condition"] == "Price >" and d["price"] > alert["value"]) or \
                   (alert["condition"] == "Price <" and d["price"] < alert["value"]) or \
                   (alert["condition"] == "RVOL >" and d["rvol"] > alert["value"]) or \
                   (alert["condition"] == "Near VWAP" and abs(d["price"] - d["vwap"]) < 0.08):
                    triggered.append(f"🚨 {alert['ticker']} 已觸發！ 現價 {d['price']}")
        if triggered:
            for t in triggered:
                st.error(t)
            st.balloons()
        else:
            st.success("全部警報未觸發")

st.caption("**免責聲明**：純教育用途 • 請 Paper Trade 練習 • 日內交易風險極高")
