import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Oppie T-Scanner v3", layout="wide")
st.title("🚀 Oppie T-Scanner v3")
st.caption("VWAP Pullback Scanner | 純教育 | 2026-12-14")

st.sidebar.header("帳戶設定")
max_risk = st.sidebar.number_input("單筆最大風險 (HKD)", value=80, min_value=30)
atr_multiplier = st.sidebar.slider("止蝕 ATR 倍數", 0.8, 1.5, 1.0, 0.1)
rr_target = st.sidebar.slider("目標 R:R", 1.5, 3.0, 2.0, 0.1)
market = st.sidebar.selectbox("市場", ["US", "HK"])

tab1, tab2, tab3, tab4 = st.tabs(["📡 掃描器", "🧮 倉位計算器", "📈 互動圖表", "🛎️ Alert"])

def fetch_data(ticker):
    try:
        if market == "HK" and not ticker.endswith(".HK"): ticker += ".HK"
        if market == "US" and ".HK" in ticker: ticker = ticker.replace(".HK","")
        stock = yf.Ticker(ticker)
        hist = stock.history(period="5d", interval="5m")
        today = stock.history(period="1d", interval="5m")
        if hist.empty: return None
        price = round(today['Close'].iloc[-1], 2)
        vol = int(today['Volume'].iloc[-1])
        avg_vol = int(hist['Volume'].mean())
        rvol = round(vol / avg_vol, 1) if avg_vol > 0 else 1.0
        tr = pd.concat([hist['High']-hist['Low'], abs(hist['High']-hist['Close'].shift()), abs(hist['Low']-hist['Close'].shift())], axis=1).max(axis=1)
        atr = round(tr.rolling(14).mean().iloc[-1], 3)
        vwap = round((today['Close'] * today['Volume']).sum() / today['Volume'].sum(), 2)
        return {'price':price, 'vwap':vwap, 'atr':atr, 'rvol':rvol, 'ticker':ticker}
    except:
        return None

with tab1:
    st.subheader("掃描器")
    watchlist = ["SFIX", "SMCI", "JBLU", "9988", "0700"] if market == "US" else ["9988", "0700", "0005"]
    if st.button("🔄 開始掃描", type="primary"):
        results = []
        for t in watchlist:
            d = fetch_data(t)
            if d and d['rvol'] >= 2.5:
                results.append([d['ticker'], d['price'], d['vwap'], d['atr'], d['rvol']])
        if results:
            st.dataframe(pd.DataFrame(results, columns=["Ticker","現價","VWAP","ATR","RVOL"]), use_container_width=True, hide_index=True)
            st.success("掃描完成。只做 RVOL 強 + VWAP pullback")
        else:
            st.info("暫無高 RVOL 機會")

with tab2:
    st.subheader("倉位計算器")
    ticker = st.text_input("Ticker", "SFIX").upper()
    live = fetch_data(ticker)
    if live: st.info(f"現價: ${live['price']} | VWAP: ${live['vwap']} | RVOL: {live['rvol']}")
    entry = st.number_input("Entry", value=live['price'] if live else 10.0, format="%.2f")
    atr = st.number_input("ATR", value=live['atr'] if live else 0.3, format="%.3f")
    if st.button("計算倉位", type="primary"):
        sl = round(entry - atr * atr_multiplier, 2)
        risk_per_share = max(entry - sl, 0.01)
        shares = int(max_risk / risk_per_share)
        target = round(entry + (risk_per_share * rr_target), 2)
        st.success(f"股數: {shares}股 | SL: ${sl} | Target: ${target}")

with tab3:
    st.subheader("互動圖表")
    ct = st.text_input("輸入 Ticker 睇圖", "SFIX").upper()
    if st.button("繪製圖表"):
        hist = yf.download(ct.replace(".HK",""), period="1d", interval="5m")
        if not hist.empty:
            hist['VWAP'] = ((hist['High'] + hist['Low'] + hist['Close'])/3 * hist['Volume']).cumsum() / hist['Volume'].cumsum()
            fig = go.Figure()
            fig.add_candlestick(x=hist.index, open=hist['Open'], high=hist['High'], low=hist['Low'], close=hist['Close'])
            fig.add_trace(go.Scatter(x=hist.index, y=hist['VWAP'], line=dict(color='orange', width=2), name="VWAP"))
            fig.update_layout(height=600, title=f"{ct} 5分鐘圖")
            st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Alert Manager")
    if 'alerts' not in st.session_state: st.session_state.alerts = []
    a_ticker = st.text_input("Ticker", "SFIX").upper()
    cond = st.selectbox("條件", ["Price >", "RVOL >", "Near VWAP"])
    val = st.number_input("數值", value=5.0)
    if st.button("新增警報"):
        st.session_state.alerts.append({"t":a_ticker, "c":cond, "v":val})
        st.success("警報已加入")
    if st.button("檢查所有警報"):
        st.info("模擬檢查完成（教育用途）")

st.caption("純教育工具 • Paper Trade 先 • 風險自負")
