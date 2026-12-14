import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Oppie T-Scanner v5.1", layout="wide")

# ====================== 日系簡約手繪風版面 ======================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700;900&family=Noto+Sans+TC:wght@400;500;700&display=swap');

    :root {
        --paper: #f7f1e5;
        --paper-soft: #fffaf0;
        --ink: #2f2a26;
        --muted: #7a6f63;
        --line: #d8cbb8;
        --sakura: #e8a2a2;
        --matcha: #8fae8b;
        --indigo: #5b7a99;
        --sun: #e9c46a;
    }

    html, body, [class*="css"] {
        font-family: "Noto Sans TC", "Zen Maru Gothic", sans-serif;
        color: var(--ink);
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(232, 162, 162, 0.18), transparent 26rem),
            radial-gradient(circle at 88% 4%, rgba(143, 174, 139, 0.18), transparent 24rem),
            linear-gradient(180deg, #fbf6ea 0%, var(--paper) 100%);
    }

    .block-container {
        max-width: 1280px;
        padding-top: 2.2rem;
        padding-bottom: 3rem;
    }

    /* 手繪感標題卡 */
    .oppie-hero {
        position: relative;
        overflow: hidden;
        background: rgba(255, 250, 240, 0.88);
        border: 2px solid var(--ink);
        border-radius: 28px 22px 30px 20px;
        box-shadow: 6px 7px 0 rgba(47, 42, 38, 0.12);
        padding: 1.6rem 1.8rem 1.35rem;
        margin-bottom: 1.35rem;
    }
    .oppie-hero::after {
        content: "○  ◌  ○";
        position: absolute;
        right: 1.4rem;
        top: 1rem;
        color: var(--sakura);
        font-size: 1.35rem;
        letter-spacing: .35rem;
        transform: rotate(3deg);
    }
    .oppie-kicker {
        display: inline-block;
        background: #fff;
        border: 1.5px dashed var(--matcha);
        border-radius: 999px;
        color: #5f7d5c;
        font-size: .82rem;
        font-weight: 700;
        letter-spacing: .08em;
        padding: .28rem .75rem;
        margin-bottom: .7rem;
        transform: rotate(-1deg);
    }
    .oppie-title {
        font-family: "Zen Maru Gothic", "Noto Sans TC", sans-serif;
        font-size: clamp(2rem, 4vw, 3.2rem);
        font-weight: 900;
        line-height: 1.08;
        margin: 0;
    }
    .oppie-subtitle {
        color: var(--muted);
        font-size: 1rem;
        margin-top: .55rem;
    }
    .oppie-note {
        display: inline-block;
        margin-top: .9rem;
        background: rgba(233, 196, 106, .28);
        border-radius: 6px 14px 8px 16px;
        padding: .38rem .75rem;
        transform: rotate(-.6deg);
        font-size: .9rem;
    }

    h1, h2, h3 {
        font-family: "Zen Maru Gothic", "Noto Sans TC", sans-serif !important;
        letter-spacing: .01em;
    }
    h2, h3 { color: var(--ink); }

    /* Sidebar：似一張貼喺牆上嘅便條 */
    section[data-testid="stSidebar"] {
        background: #fff8ea;
        border-right: 2px dashed var(--line);
    }
    section[data-testid="stSidebar"] > div {
        padding-top: 1.4rem;
    }
    section[data-testid="stSidebar"] h2 {
        background: #fff;
        border: 1.8px solid var(--ink);
        border-radius: 18px 14px 20px 12px;
        box-shadow: 4px 4px 0 rgba(47,42,38,.10);
        padding: .65rem .85rem;
        transform: rotate(-.7deg);
    }

    /* Tabs：手帳索引貼 */
    .stTabs [data-baseweb="tab-list"] {
        gap: .55rem;
        background: rgba(255,250,240,.72);
        border: 1.8px solid var(--line);
        border-radius: 22px;
        padding: .55rem;
        box-shadow: 4px 5px 0 rgba(47,42,38,.07);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 16px 13px 17px 12px;
        padding: .65rem 1rem;
        font-weight: 700;
        color: var(--muted);
        transition: all .18s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: #fff;
        color: var(--ink);
        transform: translateY(-1px) rotate(-.4deg);
    }
    .stTabs [aria-selected="true"] {
        background: var(--ink) !important;
        color: #fffaf0 !important;
        box-shadow: 3px 3px 0 rgba(232,162,162,.65);
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }
    .stTabs [data-baseweb="tab-panel"] {
        background: rgba(255,250,240,.78);
        border: 1.8px solid var(--line);
        border-radius: 26px 20px 28px 18px;
        box-shadow: 6px 7px 0 rgba(47,42,38,.07);
        padding: 1.35rem 1.45rem 1.6rem;
        margin-top: .9rem;
    }

    /* 按鈕 */
    .stButton > button {
        border: 2px solid var(--ink) !important;
        border-radius: 18px 14px 19px 13px !important;
        box-shadow: 4px 4px 0 rgba(47,42,38,.18);
        font-weight: 800 !important;
        padding: .68rem 1.15rem !important;
        transition: all .15s ease;
    }
    .stButton > button:hover {
        transform: translate(-1px, -2px) rotate(-.4deg);
        box-shadow: 6px 7px 0 rgba(47,42,38,.18);
    }
    .stButton > button:active {
        transform: translate(2px, 2px);
        box-shadow: 1px 1px 0 rgba(47,42,38,.18);
    }
    .stButton > button[kind="primary"] {
        background: var(--matcha) !important;
        color: #fff !important;
    }

    /* 輸入框 */
    .stTextInput input,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"] > div {
        background: #fffdf7 !important;
        border: 1.7px solid var(--line) !important;
        border-radius: 15px 12px 16px 11px !important;
        box-shadow: inset 2px 2px 0 rgba(216,203,184,.28);
    }
    .stTextInput input:focus,
    .stNumberInput input:focus {
        border-color: var(--indigo) !important;
        box-shadow: 0 0 0 3px rgba(91,122,153,.16) !important;
    }

    /* Slider */
    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background: var(--sakura) !important;
        border: 2px solid var(--ink) !important;
        box-shadow: 2px 2px 0 rgba(47,42,38,.18);
    }

    /* 提示訊息 */
    div[data-testid="stAlert"] {
        border: 1.7px dashed var(--line) !important;
        border-radius: 20px 15px 21px 14px !important;
        box-shadow: 4px 4px 0 rgba(47,42,38,.06);
        background: rgba(255,255,255,.72) !important;
    }

    /* 表格 */
    div[data-testid="stDataFrame"],
    div[data-testid="stTable"] {
        background: #fffdf7;
        border: 1.8px solid var(--line);
        border-radius: 20px 15px 21px 14px;
        box-shadow: 5px 6px 0 rgba(47,42,38,.07);
        overflow: hidden;
        padding: .35rem;
    }

    .oppie-section-title {
        display: flex;
        align-items: center;
        gap: .65rem;
        font-family: "Zen Maru Gothic", "Noto Sans TC", sans-serif;
        font-size: 1.55rem;
        font-weight: 900;
        margin: .15rem 0 .55rem;
    }
    .oppie-icon {
        width: 2.35rem;
        height: 2.35rem;
        flex: 0 0 auto;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: #fffdf7;
        border: 1.8px solid var(--ink);
        border-radius: 15px 12px 16px 11px;
        box-shadow: 3px 3px 0 rgba(47,42,38,.14);
        transform: rotate(-2deg);
    }
    .oppie-icon svg { width: 1.45rem; height: 1.45rem; }
    .oppie-hero-icon {
        width: 3.4rem; height: 3.4rem;
        display: inline-flex; align-items: center; justify-content: center;
        vertical-align: -.65rem; margin-right: .45rem;
        background: #fff; border: 2px solid var(--ink);
        border-radius: 20px 16px 21px 15px;
        box-shadow: 4px 4px 0 rgba(232,162,162,.55);
        transform: rotate(-3deg);
    }
    .oppie-hero-icon svg { width: 2.15rem; height: 2.15rem; }

    hr {
        border: none;
        border-top: 2px dashed var(--line);
        margin: 1.4rem 0;
    }

    @media (max-width: 760px) {
        .block-container { padding: 1rem .8rem 2rem; }
        .oppie-hero { padding: 1.25rem 1.1rem; }
        .oppie-hero::after { display: none; }
        .stTabs [data-baseweb="tab-panel"] { padding: 1rem .9rem 1.2rem; }
    }
    </style>

    <div class="oppie-hero">
        <div class="oppie-kicker">OPPIE NOTEBOOK ・ 手帳模式</div>
        <div class="oppie-title"><span class="oppie-hero-icon"><svg viewBox="0 0 24 24" fill="none" stroke="#2f2a26" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15c5-3.5 7-8.5 7-13-4.5 0-9.5 2-13 7l-3 7 7-3c.7.7 1.3 1.3 2 2Z" fill="#fff4f4"/><circle cx="14.5" cy="9.5" r="2" fill="#bcd3e8"/><path d="M5 15c-1.5.5-2.5 2-3 4 2-.5 3.5-1.5 4-3M9 19c.5 1.5 2 2.5 4 3-.5-2-1.5-3.5-3-4" fill="#f4c95d"/></svg></span>Oppie T-Scanner v5.1</div>
        <div class="oppie-subtitle">自動全市場掃描（加大股票池）＋ 修復市場選擇器 ＋ 潛在爆升候選</div>
        <div class="oppie-note">純教育工具・慢慢睇，唔好追住個市跑</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ====================== 手繪 SVG 圖示（取代 Emoji） ======================
def _svg(paths):
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="#2f2a26" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
        + paths + '</svg>'
    )

ICONS = {
    "gear": _svg('<circle cx="12" cy="12" r="3.2" fill="#f4c95d"/><path d="M12 2.8v3M12 18.2v3M2.8 12h3M18.2 12h3M5.5 5.5l2.1 2.1M16.4 16.4l2.1 2.1M18.5 5.5l-2.1 2.1M7.6 16.4l-2.1 2.1"/>'),
    "radar": _svg('<circle cx="12" cy="12" r="8.5" fill="#eef5ea"/><circle cx="12" cy="12" r="4.8"/><circle cx="12" cy="12" r="1.2" fill="#e8a2a2"/><path d="M12 12 18 6"/><circle cx="16.5" cy="14.5" r="1.4" fill="#8fae8b"/>'),
    "flame": _svg('<path d="M12 3c1 3.5-3.5 5-3.5 9a3.8 3.8 0 0 0 7.6 0c0-1.8-1-3-2-4.5.2 2.8-1.2 3.7-2.1 3.7C13.2 8.5 13.5 5.5 12 3Z" fill="#f6b17a"/><path d="M8.5 21h7"/>'),
    "calculator": _svg('<rect x="5" y="3" width="14" height="18" rx="3" fill="#fff4f4"/><rect x="8" y="6" width="8" height="3.5" rx="1" fill="#bcd3e8"/><path d="M8.5 13h.1M12 13h.1M15.5 13h.1M8.5 16.5h.1M12 16.5h.1M15.5 16.5h.1"/>'),
    "chart": _svg('<path d="M4 4v15.5h16"/><path d="M7 15l3.5-4 3 2.5L18 8" stroke="#5b7a99"/><circle cx="18" cy="8" r="1.5" fill="#e8a2a2"/>'),
    "bell": _svg('<path d="M6 16v-5a6 6 0 0 1 12 0v5l1.5 3h-15L6 16Z" fill="#fff3c9"/><path d="M10 21a2.2 2.2 0 0 0 4 0"/>'),
}

def section_title(icon, title):
    st.markdown(
        f'<div class="oppie-section-title"><span class="oppie-icon">{ICONS[icon]}</span>{title}</div>',
        unsafe_allow_html=True,
    )

# ====================== 市場選擇器 (重要修復) ======================
if 'market' not in st.session_state:
    st.session_state.market = "HK"

st.sidebar.markdown(f'<div class="oppie-section-title"><span class="oppie-icon">{ICONS["gear"]}</span>設定</div>', unsafe_allow_html=True)
market = st.sidebar.selectbox(
    "選擇市場",
    ["HK", "US"],
    index=0 if st.session_state.market == "HK" else 1,
    key="market_selector"
)
st.session_state.market = market

max_risk = st.sidebar.number_input("單筆最大風險 (HKD)", value=80, min_value=30)
atr_multiplier = st.sidebar.slider("止蝕 ATR 倍數", 0.8, 1.5, 1.0, 0.1)
rr_target = st.sidebar.slider("目標 R:R", 1.5, 3.0, 2.0, 0.1)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["自動掃描器", "潛在爆升候選", "倉位計算器", "互動圖表", "Alert"])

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
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else price
        change_pct = round((price - prev_close)/prev_close * 100, 2)
        return {'ticker': t, 'price': price, 'vwap': vwap, 'atr': atr, 'rvol': rvol, 'change_pct': change_pct}
    except:
        return None

# ====================== Tab 1: 自動掃描器 ======================
with tab1:
    section_title("radar", "自動全市場掃描器")
    st.caption(f"**目前市場：{market}** | 程式自動掃描大量活躍股票並篩選")

    if market == "HK":
        stock_pool = ["0700","9988","2318","0388","0005","1299","3690","9618","1024","9888","1810","1211","9999","6869","2382","3968","1398","3988","0001","0016","0285","0669","2020","2269","9961","9688","0788","2018","1347","1119","6690","9626","0981","2025","9992","1038","0175","0288","0386","0002","0823","1113","6881","9997"]
    else:
        stock_pool = ["NVDA","TSLA","SMCI","ARM","PLTR","COIN","MSTR","AMD","DELL","MU","META","AAPL","GOOGL","AMZN","MSFT","NFLX","AVGO","CRWD","SNOW","DDOG","RIVN","SOFI","HOOD","ROKU","UPST","AMD","INTC","QCOM","AMAT","KLAC","ASML","TQQQ","SPY","IWM","QQQ"]

    st.info(f"目前自動掃描池有 **{len(stock_pool)}** 隻活躍股票（{market}市場）")

    if st.button("掃描整個市場", type="primary"):
        with st.spinner("正在掃描整個市場，請稍候..."):
            results = []
            for t in stock_pool:
                data = fetch_data(t, market)
                if data and data['rvol'] >= 1.7 and data['price'] > data['vwap']:
                    bias = "Strong Long Bias" if data['change_pct'] > 1.0 else "Long Bias"
                    results.append([data['ticker'], data['price'], data['vwap'], data['atr'], data['rvol'], data['change_pct'], bias])

            if results:
                df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "ATR", "RVOL", "升幅%", "Bias"])
                df = df.sort_values("RVOL", ascending=False).reset_index(drop=True)
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.success(f"掃描完成！找到 {len(results)} 個符合條件的機會")
            else:
                st.warning("今日暫無 RVOL ≥ 1.7 且高於 VWAP 的強勢股票")

# ====================== Tab 2: 潛在爆升候選 ======================
with tab2:
    section_title("flame", "潛在翌日爆升候選")
    st.caption(f"**目前市場：{market}** | 篩選條件：RVOL ≥ 2.5 + 現價 > VWAP")

    if st.button("掃描潛在爆升股", type="primary"):
        pool = stock_pool[:25]  # 使用上面已定義的 pool
        results = []
        for t in pool:
            data = fetch_data(t, market)
            if data and data['rvol'] >= 2.5 and data['price'] > data['vwap']:
                strength = "●●●" if data['rvol'] > 5 else "●●" if data['rvol'] > 3.5 else "●"
                results.append([data['ticker'], data['price'], data['vwap'], data['rvol'], data['change_pct'], strength])

        if results:
            df = pd.DataFrame(results, columns=["Ticker", "現價", "VWAP", "RVOL", "升幅%", "強勢度"])
            st.dataframe(df.sort_values("RVOL", ascending=False), use_container_width=True, hide_index=True)
            st.success("以上為最強勢候選 • 請結合風險管理使用")
        else:
            st.info("今日未有足夠強勢的爆升候選")

# ====================== 其餘功能保持不變 ======================
with tab3:
    section_title("calculator", "倉位計算器")
    ticker_input = st.text_input("輸入 Ticker", "9988" if market=="HK" else "NVDA", key="calc_ticker")
    live = fetch_data(ticker_input, market)
    if live:
        st.info(f"**即時** {live['ticker']} | 現價 ${live['price']} | VWAP$ {live['vwap']} | RVOL {live['rvol']} | 升幅 {live['change_pct']}%")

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
            "數值": [f" ${entry}", f"$ {sl}", f"${target}", f"{shares}股", f"HKD {max_risk}", f"HKD {profit}"]
        }))

with tab4:
    section_title("chart", "5分鐘 VWAP 圖表")
    chart_ticker = st.text_input("輸入 Ticker", "9988" if market=="HK" else "NVDA", key="chart_ticker")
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
                fig.update_layout(
                    title=f"{data['ticker']} 5分鐘圖 (VWAP)",
                    height=650,
                    xaxis_rangeslider_visible=False,
                    paper_bgcolor="rgba(255,250,240,0)",
                    plot_bgcolor="rgba(255,253,247,0.85)",
                    font=dict(family="Noto Sans TC, sans-serif", color="#2f2a26"),
                    margin=dict(l=35, r=25, t=65, b=35),
                    xaxis=dict(gridcolor="rgba(216,203,184,0.45)", zerolinecolor="rgba(216,203,184,0.7)"),
                    yaxis=dict(gridcolor="rgba(216,203,184,0.45)", zerolinecolor="rgba(216,203,184,0.7)"),
                )
                st.plotly_chart(fig, use_container_width=True)

with tab5:
    section_title("bell", "Alert Manager")
    if 'alerts' not in st.session_state:
        st.session_state.alerts = []

    col1, col2 = st.columns([3,2])
    with col1:
        a_ticker = st.text_input("Ticker", "9988" if market=="HK" else "NVDA", key="alert_t").upper().strip()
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
            c1, c2 = st.columns([5,1])
            with c1:
                st.write(f"{alert['ticker']} | {alert['condition']} {alert['value']}")
            with c2:
                if st.button("刪除", key=f"del_{i}"):
                    st.session_state.alerts.pop(i)
                    st.rerun()
    else:
        st.info("目前沒有警報")
