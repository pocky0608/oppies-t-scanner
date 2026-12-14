import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime

st.set_page_config(page_title="Oppie T-Scanner v4.0", layout="wide")
st.title("🚀 Oppie T-Scanner v4.0")
st.caption("自訂多選掃描 + 潛在翌日爆升候選 + 倉位計算 + 可刪除警報 | 純教育工具")

# Sidebar
st.sidebar.header("⚙️ 設定")
market = st.sidebar.selectbox("選擇市場", ["HK", "US"], index=0)
max_risk = st.sidebar.number_input("單筆最大風險 (HKD)", value=80, min_value=30)
atr_multiplier = st.sidebar.slider("止蝕 ATR 倍數", 0.8, 1.5, 1.0, 0.1)
rr_target = st.sidebar.slider("目標 R:R", 1.5, 3.0, 2.0, 0.1)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📡 自訂掃描器", "🔥 潛在爆升候選", "🧮 倉位計算器", "📈 互動圖表", "🛎️ Alert"])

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
        tr = pd.concat([(hist['High']-hist['Low']), abs(hist['High']-hist['Close'].shift()), abs(hist['Low']-hist['Close'].shift())], axis=1).max(axis=1)
        atr = round(tr.rolling(14).mean().iloc[-1], 3)
        vwap = round((today['Close'] * today['Volume']).sum() / today['Volume'].sum(), 2)
        prev_close = round(hist['Close'].iloc[-1] if len(hist)>1 else price, 2)
        change_pct = round((price - prev_close)/prev_close * 100, 2)
        return {'ticker': t, 'price': price, 'vwap': vwap, 'atr': atr, 'rvol': rvol, 'change_pct': change_pct}
    except:
        return None

# ====================== Tab 1: 自訂掃描器 ======================
with tab1:
    st.subheader("📡 自訂掃描器")
    st.caption(f"目前市場：**{market}** | 直接勾選想掃的股票")

    if market == "HK":
        common_stocks = ["0700", "9988", "3690", "1211", "0388", "1024", "9618", "9888", "1810", "9999", "2513"]
    else:
        common_stocks = ["NVDA", "TSLA", "SMCI", "ARM", "PLTR", "COIN", "MSTR", "AMD", "DELL", "MU"]

    selected = st.multiselect("選擇要掃描的股票", common_stocks, default=common_stocks[:6], key="multi_select")

    if st.button("🚀 開始掃描", type="primary"):
        if not selected:
            st.warning("請至少選擇一隻股票")
        else:
            results = []
            for t in selected:
                data = fetch_data(t, market)
                if data and data['rvol'] >= 1.5:
                    bias = "🔥 Long Bias" if data['price'] > data['vwap'] else "Monitor"
                    results.append([data['ticker'], data['price'], data['vwap'], data['atr'], data['rvol'], data['change_pct'], bias])
            
            if results:
                df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "ATR", "RVOL", "今日升幅%", "Bias"])
                st.dataframe(df.sort_values("RVOL", ascending=False), use_container_width=True, hide_index=True)
                st.success(f"找到 {len(results)} 個 RVOL ≥ 1.5 的機會")
            else:
                st.info("暫無 RVOL ≥ 1.5 的明顯機會")

# ====================== Tab 2: 潛在爆升候選 (新增) ======================
with tab2:
    st.subheader("🔥 潛在翌日爆升候選")
    st.caption("篩選條件：**RVOL ≥ 2.0 + 現價 > VWAP**（高成交 + 站上VWAP = 較強勢，僅供技術參考，非保證翌日爆升）")
    
    if market == "HK":
        pool = ["0700","9988","3690","1211","0388","1024","9618","9888","1810","9999","2513","00100"]
    else:
        pool = ["NVDA","TSLA","SMCI","ARM","PLTR","COIN","MSTR","AMD","DELL","MU","META","AAPL"]
    
    if st.button("掃描潛在爆升股", type="primary"):
        results = []
        for t in pool:
            data = fetch_data(t, market)
            if data and data['rvol'] >= 2.0 and data['price'] > data['vwap']:
                strength = "⭐⭐⭐" if data['rvol'] > 4.0 else "⭐⭐" if data['rvol'] > 2.8 else "⭐"
                results.append([data['ticker'], data['price'], data['vwap'], data['rvol'], data['change_pct'], strength])
        
        if results:
            df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "RVOL", "今日升幅%", "強勢度"])
            st.dataframe(df.sort_values("RVOL", ascending=False), use_container_width=True, hide_index=True)
            st.success("以上為潛在強勢候選 • 記住嚴守風險管理")
        else:
            st.info("今日暫無符合條件的爆升潛力股")

# ====================== 倉位計算器 ======================
with tab3:
    st.subheader("🧮 倉位計算器")
    ticker_input = st.text_input("輸入 Ticker", "9988", key="calc_ticker")
    live = fetch_data(ticker_input, market)
    if live:
        st.info(f"**即時** {live['ticker']} | 現價 ${live['price']} | VWAP ${live['vwap']} | RVOL {live['rvol']} | 升幅 {live['change_pct']}%")
    
    entry = st.number_input("計劃 Entry", value=live['price'] if live else 100.0, format="%.2f")
    atr = st.number_input("ATR(14)", value=2.5, format="%.3f")
    
    if st.button("計算倉位 + Levels", type="primary"):
        sl = round(entry - (atr * atr_multiplier), 2)
        risk_per_share = max(round(entry - sl, 3), 0.01)
        shares = int(max_risk / risk_per_share)
        target = round(entry + (risk_per_share * rr_target), 2)
        profit = round(shares * (target - entry), 1)
        st.table(pd.DataFrame({
            "項目": ["Entry", "Stop Loss", "Target", "股數", "單筆風險", "潛在利潤"],
            "數值": [f"${entry}", f"${sl}", f"${target}", f"{shares}股", f"HKD {max_risk}", f"HKD {profit}"]
        }))

# ====================== 圖表 & Alert (簡化保持原功能) ======================
with tab4:
    st.subheader("📈 5分鐘 VWAP 圖表")
    chart_ticker = st.text_input("輸入 Ticker", "9988", key="chart_input")
    if st.button("繪製圖表"):
        data = fetch_data(chart_ticker, market)
        if data:
            sym = chart_ticker.upper().replace(".HK","")
            hist = yf.download(sym, period="1d", interval="5m")
            if not hist.empty:
                tp = (hist['High'] + hist['Low'] + hist['Close']) / 3
                hist['VWAP'] = (tp * hist['Volume']).cumsum() / hist['Volume'].cumsum()
                fig = go.Figure()
                fig.add_trace(go.Candlestick(x=hist.index, open=hist['Open'], high=hist['High'], low=hist['Low'], close=hist['Close']))
                fig.add_trace(go.Scatter(x=hist.index, y=hist['VWAP'], line=dict(color='orange', width=2.5), name="VWAP"))
                fig.update_layout(title=f"{data['ticker']} 5分鐘圖 (VWAP)", height=650, xaxis_rangeslider_visible=False)
                st.plotly_chart(fig, use_container_width=True)

with tab5:
    st.subheader("🛎️ Alert Manager")
    if 'alerts' not in st.session_state:
        st.session_state.alerts = []
    
    col1, col2 = st.columns([3,2])
    with col1:
        a_ticker = st.text_input("Ticker", "9988", key="alert_t").upper()
    with col2:
        cond = st.selectbox("條件", ["Price >", "Price <", "RVOL >"])
    val = st.number_input("目標值", value=100.0, format="%.2f")
    
    if st.button("新增警報"):
        st.session_state.alerts.append({"ticker": a_ticker, "condition": cond, "value": val})
        st.success(f"已加入 {a_ticker} {cond} {val}")
        st.rerun()
    
    st.subheader("已設定警報")
    if st.session_state.alerts:
        for i, alert in enumerate(st.session_state.alerts[:]):
            c1, c2 = st.columns([4,1])
            with c1:
                st.write(f"{alert['ticker']} | {alert['condition']} {alert['value']}")
            with c2:
                if st.button("🗑️", key=f"del{i}"):
                    st.session_state.alerts.pop(i)
                    st.rerun()
    else:
        st.info("未有警報")

st.caption("**免責**：純教育用途 • 所有數據來自 yfinance • 交易有風險 • 請 Paper Trade 練習")
