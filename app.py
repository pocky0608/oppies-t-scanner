import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import re
import time
import json
import os
from datetime import datetime, time as dtime
from zoneinfo import ZoneInfo
import streamlit.components.v1 as components

st.set_page_config(page_title="財自大計", layout="wide")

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

    .candidate-card {
        background: #fffdf7;
        border: 1.8px solid var(--line);
        border-radius: 22px 17px 23px 16px;
        box-shadow: 5px 6px 0 rgba(47,42,38,.07);
        padding: 1rem 1.1rem;
        margin: .85rem 0;
    }
    .candidate-ticker {
        display: inline-block;
        font-family: "Zen Maru Gothic", "Noto Sans TC", sans-serif;
        font-size: 1.45rem; font-weight: 900;
        background: #fff; border: 1.8px solid var(--ink);
        border-radius: 15px 12px 16px 11px;
        box-shadow: 3px 3px 0 rgba(232,162,162,.55);
        padding: .18rem .75rem; margin-bottom: .75rem;
        transform: rotate(-.7deg);
    }
    .candidate-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: .65rem;
    }
    .candidate-item {
        background: rgba(247,241,229,.72);
        border: 1.4px dashed var(--line);
        border-radius: 15px 12px 16px 11px;
        padding: .55rem .7rem;
    }
    .candidate-label { color: var(--muted); font-size: .82rem; font-weight: 700; }
    .candidate-value { font-size: 1.08rem; font-weight: 800; margin-top: .12rem; word-break: break-word; }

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
        <div class="oppie-title"><span class="oppie-hero-icon"><svg viewBox="0 0 24 24" fill="none" stroke="#2f2a26" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15c5-3.5 7-8.5 7-13-4.5 0-9.5 2-13 7l-3 7 7-3c.7.7 1.3 1.3 2 2Z" fill="#fff4f4"/><circle cx="14.5" cy="9.5" r="2" fill="#bcd3e8"/><path d="M5 15c-1.5.5-2.5 2-3 4 2-.5 3.5-1.5 4-3M9 19c.5 1.5 2 2.5 4 3-.5-2-1.5-3.5-3-4" fill="#f4c95d"/></svg></span>財自大計</div>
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

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(["自動掃描器", "潛在爆升候選", "倉位計算器", "互動圖表", "Alert", "有重磅消息爆升", "每日掃描紀錄"])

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



# ====================== 每日掃描紀錄：預計 vs 實際結果 ======================
SCAN_LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daily_scan_log.json")

def load_scan_log():
    try:
        with open(SCAN_LOG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return st.session_state.get("scan_log", [])

def save_scan_log(records):
    st.session_state.scan_log = records
    try:
        with open(SCAN_LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    except Exception:
        pass  # Streamlit Cloud 檔案系統可能係暫存，session 內仍會保留

def log_scan(market_name, source, ticker, scan_price, prediction, target=None, stop=None):
    """每日掃描完記錄每隻掃描過嘅股票；同一日同一來源同一代碼只保留最新一次。"""
    if scan_price is None:
        return
    today = datetime.now(ZoneInfo("Asia/Hong_Kong")).strftime("%Y-%m-%d")
    records = load_scan_log()
    records = [r for r in records if not (
        r.get("日期") == today and r.get("市場") == market_name
        and r.get("來源") == source and r.get("代碼") == ticker
    )]
    records.append({
        "日期": today, "市場": market_name, "來源": source, "代碼": ticker,
        "掃描價": round(float(scan_price), 2), "預計結果": prediction,
        "目標價": target, "止蝕價": stop,
        "實際開市價": None, "實際收市價": None, "實際升幅%": None,
        "吻唔吻合": "待更新",
    })
    save_scan_log(records)

def update_scan_results():
    """每日更新：用掃描日之後第一個交易日開市/收市，核對預計結果。"""
    records = load_scan_log()
    today = datetime.now(ZoneInfo("Asia/Hong_Kong")).date()
    for r in records:
        if r.get("吻唔吻合") not in (None, "待更新"):
            continue
        try:
            scan_date = datetime.strptime(r["日期"], "%Y-%m-%d").date()
            if scan_date >= today:
                continue
            hist = yf.Ticker(r["代碼"]).history(period="1mo", interval="1d")
            if hist.empty:
                continue
            hist_dates = [d.date() for d in pd.to_datetime(hist.index)]
            future = [(d, row) for d, row in zip(hist_dates, hist.itertuples()) if d > scan_date]
            if not future:
                continue
            _, row = future[0]
            actual_open, actual_close = float(row.Open), float(row.Close)
            scan_price = float(r["掃描價"])
            actual_change = (actual_close / scan_price - 1) * 100
            gap_change = (actual_open / scan_price - 1) * 100
            r["實際開市價"] = round(actual_open, 2)
            r["實際收市價"] = round(actual_close, 2)
            r["實際升幅%"] = round(actual_change, 2)
            prediction = r.get("預計結果", "")
            if "高開2%" in prediction:
                r["吻唔吻合"] = "吻合" if gap_change >= 2 else "唔吻合"
            elif "無訊號" in prediction:
                r["吻唔吻合"] = "吻合" if abs(actual_change) < 2 else "唔吻合"
            else:
                r["吻唔吻合"] = "吻合" if actual_change > 0 else "唔吻合"
        except Exception:
            continue
    save_scan_log(records)
    return records

# ====================== 新增：港股翌日爆升 / 美股重磅消息掃描 ======================
HK_BREAKOUT_POOL = ["0700","9988","2318","0388","0005","1299","3690","9618","1024","9888","1810","1211","9999","6869","2382","3968","1398","3988","0001","0016","0285","0669","2020","2269","9961","9688","0788","2018","1347","1119","6690","9626","0981","2025","9992","1038","0175","0288","0386","0002","0823","1113","6881","9997"]
US_NEWS_POOL = ["NVDA","TSLA","SMCI","ARM","PLTR","COIN","MSTR","AMD","DELL","MU","META","AAPL","GOOGL","AMZN","MSFT","NFLX","AVGO","CRWD","SNOW","DDOG","RIVN","SOFI","HOOD","ROKU","UPST","INTC","QCOM","AMAT","KLAC","ASML","TQQQ","SPY","IWM","QQQ"]
NEWS_KEYWORDS = ["bloomberg", "advanced talks", "all-cash", "acquisition"]

def _atr_from_hist(hist, period=14):
    if hist is None or len(hist) < 2:
        return None
    tr = pd.concat([
        hist['High'] - hist['Low'],
        abs(hist['High'] - hist['Close'].shift()),
        abs(hist['Low'] - hist['Close'].shift()),
    ], axis=1).max(axis=1)
    atr = tr.rolling(period).mean().iloc[-1]
    return None if pd.isna(atr) else float(atr)

def fetch_hk_next_day_candidate(ticker):
    """港股 14:45 翌日高開候選：升幅、成交額、5日線、近3日回調再升、14:00後反彈。"""
    try:
        symbol = ticker.strip().upper()
        if not symbol.endswith(".HK"):
            symbol += ".HK"
        stock = yf.Ticker(symbol)
        daily = stock.history(period="1mo", interval="1d")
        intraday = stock.history(period="1d", interval="5m")
        if len(daily) < 8 or intraday.empty:
            return None

        price = float(intraday['Close'].iloc[-1])
        prev_close = float(daily['Close'].iloc[-2])
        change_pct = (price / prev_close - 1) * 100
        if not (2 <= change_pct <= 6):  # 同時撇除已升10%+
            return None

        # 成交額：今日累計成交額 vs 過去5個交易日平均成交額
        today_turnover = float((intraday['Close'] * intraday['Volume']).sum())
        past_turnover = (daily['Close'].iloc[-6:-1] * daily['Volume'].iloc[-6:-1]).mean()
        turnover_ratio = today_turnover / past_turnover if past_turnover else 0
        if turnover_ratio < 1.5:
            return None

        # 股價在5日線（MA5）之上
        ma5 = float(daily['Close'].tail(5).mean())
        if price <= ma5:
            return None

        # 最近3日有回調再升：近3日曾跌，今日收復並升穿前一日收市
        recent = daily.tail(4)
        had_pullback = bool((recent['Close'].pct_change().iloc[1:-1] < 0).any()) or float(recent['Low'].iloc[-3:-1].min()) < float(recent['Close'].iloc[-4])
        rising_again = price > prev_close and price > float(recent['Close'].iloc[-3])
        if not (had_pullback and rising_again):
            return None

        # 14:00後由低位反彈，尾盤買入盤增強（以尾段價量作代理指標）
        idx = pd.to_datetime(intraday.index)
        if idx.tz is not None:
            idx = idx.tz_convert("Asia/Hong_Kong")
        afternoon = intraday[idx.time >= dtime(14, 0)]
        if len(afternoon) < 3:
            return None
        afternoon_low = float(afternoon['Low'].min())
        rebound_pct = (price / afternoon_low - 1) * 100 if afternoon_low else 0
        tail = afternoon.tail(6)       # 最近約30分鐘
        earlier = afternoon.head(max(len(afternoon) - 6, 1))
        tail_volume_rate = float(tail['Volume'].mean())
        earlier_volume_rate = float(earlier['Volume'].mean()) if len(earlier) else tail_volume_rate
        buying_strength = tail_volume_rate / earlier_volume_rate if earlier_volume_rate else 0
        tail_rising = price >= float(tail['Close'].iloc[0])
        if rebound_pct <= 0 or not tail_rising or buying_strength < 1.0:
            return None

        atr = _atr_from_hist(stock.history(period="5d", interval="5m")) or price * 0.02
        stop_loss = round(price - atr * atr_multiplier, 2)
        risk = max(price - stop_loss, 0.01)
        take_profit = round(price + risk * rr_target, 2)

        # 翌日高開2%以上機會評分（教育用估算，唔係保證）
        score = 0
        score += 25 if 3 <= change_pct <= 5 else 15
        score += 25 if turnover_ratio >= 2 else 15
        score += 20 if rebound_pct >= 1 else 10
        score += 20 if buying_strength >= 1.5 else 10
        score += 10 if price > ma5 * 1.01 else 5
        gap_chance = "高" if score >= 80 else "中高" if score >= 65 else "中"

        return {
            "代碼": symbol, "現價": round(price, 2), "升幅%": round(change_pct, 2),
            "成交額倍數": round(turnover_ratio, 2), "MA5": round(ma5, 2),
            "14:00後反彈%": round(rebound_pct, 2), "尾盤量比": round(buying_strength, 2),
            "翌日高開2%+機會": gap_chance, "機會評分": score,
            "建議買入時間": "14:45-15:30，企穩尾盤高位先入",
            "建議買入價": round(price, 2), "止盈": take_profit, "止蝕": stop_loss,
        }
    except Exception:
        return None

def _news_text_and_source(item):
    content = item.get("content", item) if isinstance(item, dict) else {}
    title = content.get("title") or item.get("title", "")
    summary = content.get("summary") or item.get("summary", "")
    provider = content.get("provider") or {}
    source = provider.get("displayName") if isinstance(provider, dict) else ""
    source = source or item.get("publisher", "") or "Yahoo Finance"
    link = ""
    canonical = content.get("canonicalUrl") or {}
    if isinstance(canonical, dict):
        link = canonical.get("url", "")
    link = link or item.get("link", "")
    return f"{title} {summary}".strip(), source, link

def _extract_rumour_price(text, shares_outstanding=None):
    # 先搵每股交易價，例如 $120 per share / $120 a share
    m = re.search(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*(?:per share|a share|/share)", text, re.I)
    if m:
        return float(m.group(1)), "每股傳聞價"
    # 再搵總交易額，例如 $XX billion，再用流通股數粗算每股價
    m = re.search(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*billion", text, re.I)
    if m and shares_outstanding:
        return float(m.group(1)) * 1e9 / shares_outstanding, f"${m.group(1)} billion 總額估算"
    if m:
        return None, f"${m.group(1)} billion（未能換算每股價）"
    return None, "未有公開傳聞價"

def fetch_us_heavy_news_candidate(ticker):
    """美股重磅消息放量：盤前、細市值/流通盤、首5分鐘量、20日線、新聞關鍵詞。"""
    try:
        symbol = ticker.strip().upper().replace(".HK", "")
        stock = yf.Ticker(symbol)
        info = stock.info or {}
        market_cap = info.get("marketCap")
        float_shares = info.get("floatShares") or info.get("sharesOutstanding")
        if not market_cap or market_cap >= 15_000_000_000:
            return None
        if not float_shares or float_shares >= 100_000_000:
            return None

        daily = stock.history(period="2mo", interval="1d")
        if len(daily) < 21:
            return None
        prev_close = float(daily['Close'].iloc[-2])
        yesterday_volume = float(daily['Volume'].iloc[-2])
        ma20 = float(daily['Close'].tail(20).mean())

        # 盤前 04:00-09:30 ET（yfinance prepost 數據，延遲視乎來源）
        intraday = stock.history(period="5d", interval="5m", prepost=True)
        if intraday.empty:
            return None
        idx = pd.to_datetime(intraday.index)
        if idx.tz is not None:
            idx = idx.tz_convert("America/New_York")
        intraday = intraday.copy()
        intraday.index = idx
        latest_day = intraday.index.date.max()
        today = intraday[intraday.index.date == latest_day]
        premarket = today[(today.index.time >= dtime(4, 0)) & (today.index.time < dtime(9, 30))]
        if premarket.empty:
            return None
        price = float(premarket['Close'].iloc[-1])
        change_pct = (price / prev_close - 1) * 100
        premarket_volume = float(premarket['Volume'].sum())
        if price <= 5 or change_pct <= 8 or premarket_volume <= yesterday_volume * 0.5:
            return None
        if price <= ma20 * 1.15:
            return None

        # 首5分鐘成交量 vs 過去5日平均首5分鐘
        first5_volumes = []
        for day in sorted(set(intraday.index.date))[-6:-1]:
            day_data = intraday[intraday.index.date == day]
            regular = day_data[day_data.index.time >= dtime(9, 30)]
            if not regular.empty:
                first5_volumes.append(float(regular.iloc[0]['Volume']))
        today_regular = today[today.index.time >= dtime(9, 30)]
        if not first5_volumes or today_regular.empty:
            return None
        first5_volume = float(today_regular.iloc[0]['Volume'])
        avg_first5 = sum(first5_volumes) / len(first5_volumes)
        if avg_first5 <= 0 or first5_volume <= avg_first5 * 3:
            return None

        # 新聞關鍵詞：Bloomberg / advanced talks / all-cash / $XX billion / acquisition
        matched = None
        for item in (stock.news or []):
            text, source, link = _news_text_and_source(item)
            lower = text.lower()
            has_keyword = any(k in lower for k in NEWS_KEYWORDS) or bool(re.search(r"\$\s*[0-9]+(?:\.[0-9]+)?\s*billion", lower))
            if has_keyword:
                matched = (text, source, link)
                break
        if not matched:
            return None
        news_text, news_source, news_link = matched
        rumour_price, rumour_note = _extract_rumour_price(news_text, float_shares)
        premium_multiple = round(rumour_price / price, 2) if rumour_price and price else None

        return {
            "標記": "重磅" if change_pct > 30 else "",
            "代碼": symbol, "現價": round(price, 2), "升幅%": round(change_pct, 2),
            "成交量": int(premarket_volume), "首5分鐘量倍數": round(first5_volume / avg_first5, 2),
            "傳聞交易價": round(rumour_price, 2) if rumour_price else rumour_note,
            "溢價倍數": premium_multiple, "新聞來源": news_source, "新聞連結": news_link,
        }
    except Exception:
        return None

def browser_notify(title, body):
    # 只會喺 app 開住、瀏覽器容許通知時響；app 閂咗就唔會收到，唔係真正手機 Push。
    safe_title = title.replace('"', "'")
    safe_body = body.replace('"', "'")
    components.html(
        f"""
        <script>
        if ("Notification" in window) {{
            if (Notification.permission === "granted") {{
                new Notification("{safe_title}", {{body: "{safe_body}"}});
            }} else if (Notification.permission !== "denied") {{
                Notification.requestPermission().then(function(p) {{
                    if (p === "granted") new Notification("{safe_title}", {{body: "{safe_body}"}});
                }});
            }}
        }}
        </script>
        """,
        height=0,
    )

# ====================== Tab 1: 自動掃描器 ======================
with tab1:
    section_title("radar", "自動全市場掃描器")
    with st.expander("查看掃描條件", expanded=False):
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
                if data:
                    matched = data['rvol'] >= 1.7 and data['price'] > data['vwap']
                    log_scan(market, "自動掃描器", data['ticker'], data['price'],
                             "Long Bias，預計上升" if matched else "無訊號，預計唔會大升")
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
    section_title("flame", "潛在翌日爆升候選（港股）")
    hk_now = datetime.now(ZoneInfo("Asia/Hong_Kong"))
    with st.expander("查看掃描條件", expanded=False):
        st.caption("每日14:45掃描：單日升幅2-6%（撇除已升10%+）｜成交額 ≥ 過去5日平均1.5倍｜股價在5日線之上｜最近3日有回調再升｜14:00後由低位反彈、尾盤買入盤增強")
        st.info(f"香港時間 {hk_now:%H:%M}｜建議14:45後掃描，結果會俾埋翌日高開2%+機會、建議買入時間/價、止盈止蝕（教育估算，唔係保證）")

    if st.button("掃描港股翌日爆升候選", type="primary"):
        with st.spinner("正在掃描港股候選，請稍候..."):
            results = []
            for t in HK_BREAKOUT_POOL:
                data = fetch_hk_next_day_candidate(t)
                if data:
                    results.append(data)
                    log_scan("HK", "潛在爆升候選", data["代碼"], data["現價"],
                             "預計翌日高開2%以上", data["止盈"], data["止蝕"])
                else:
                    basic = fetch_data(t, "HK")
                    if basic:
                        log_scan("HK", "潛在爆升候選", basic['ticker'], basic['price'],
                                 "無訊號，預計唔會大升")
        if results:
            results = sorted(results, key=lambda x: x["機會評分"], reverse=True)
            for item in results:
                fields = [
                    ("現價", item["現價"]), ("升幅%", item["升幅%"]),
                    ("成交額倍數", item["成交額倍數"]), ("MA5", item["MA5"]),
                    ("14:00後反彈%", item["14:00後反彈%"]), ("尾盤量比", item["尾盤量比"]),
                    ("翌日高開2%+機會", item["翌日高開2%+機會"]), ("機會評分", item["機會評分"]),
                    ("建議買入時間", item["建議買入時間"]), ("建議買入價", item["建議買入價"]),
                    ("止盈", item["止盈"]), ("止蝕", item["止蝕"]),
                ]
                grid = "".join(
                    f'<div class="candidate-item"><div class="candidate-label">{label}</div>'
                    f'<div class="candidate-value">{value}</div></div>'
                    for label, value in fields
                )
                st.markdown(
                    f'<div class="candidate-card"><div class="candidate-ticker">{item["代碼"]}</div>'
                    f'<div class="candidate-grid">{grid}</div></div>',
                    unsafe_allow_html=True,
                )
            st.success(f"找到 {len(results)} 隻最有機會翌日高開2%+嘅候選 • 請結合風險管理使用")
        else:
            st.info("暫時未有同時符合全部條件嘅港股候選")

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


# ====================== Tab 6: 有重磅消息爆升（美股） ======================
with tab6:
    section_title("bell", "有重磅消息爆升（美股）")
    with st.expander("查看掃描條件", expanded=False):
        st.caption("盤前04:00-09:30 ET｜股價>5美元、升幅>8%、盤前量>昨日全日50%｜市值<150億、流通盤<1億｜首5分鐘量>過去5日平均首5分鐘x3｜價格企上20日線15%以上｜新聞含 Bloomberg / advanced talks / all-cash / $XX billion / acquisition")
        st.warning("自動掃描只會喺呢個 app 開住嗰陣運作，通知係瀏覽器通知；app 閂咗或者電話鎖屏清走頁面，就唔會收到真正手機 Push。要閂app都響，需要另外接 Push 服務同後台伺服器。")

    auto_scan = st.checkbox("自動背後掃描（app開住時）", value=False, key="us_news_auto_scan")
    scan_interval = st.slider("自動掃描間隔（秒）", 60, 900, 300, 60, key="us_news_scan_interval")
    manual_scan = st.button("立即掃描重磅消息股", type="primary", key="us_news_manual_scan")

    if "us_news_last_scan" not in st.session_state:
        st.session_state.us_news_last_scan = 0
    due = auto_scan and (time.time() - st.session_state.us_news_last_scan >= scan_interval)

    if manual_scan or due:
        st.session_state.us_news_last_scan = time.time()
        with st.spinner("正在掃描美股重磅消息放量股，請稍候..."):
            results = []
            for t in US_NEWS_POOL:
                data = fetch_us_heavy_news_candidate(t)
                if data:
                    results.append(data)
                    log_scan("US", "有重磅消息爆升", data["代碼"], data["現價"],
                             "重磅消息，預計上升" if data["標記"] == "重磅" else "有消息放量，預計上升")
                else:
                    basic = fetch_data(t, "US")
                    if basic:
                        log_scan("US", "有重磅消息爆升", basic['ticker'], basic['price'],
                                 "無訊號，預計唔會大升")
        st.session_state.us_news_results = results
        if results:
            heavy = [r for r in results if r["標記"] == "重磅"]
            target = heavy[0] if heavy else results[0]
            browser_notify(
                "有重磅消息爆升" if heavy else "重磅消息掃描有結果",
                f"{target['代碼']} 現價 {target['現價']}，升幅 {target['升幅']}%"
            )

    results = st.session_state.get("us_news_results", [])
    if results:
        df = pd.DataFrame(results).sort_values("升幅%", ascending=False).reset_index(drop=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.success("升幅>30%已標記為「重磅」• 傳聞交易價/溢價倍數只係按新聞文字估算，落單前要核實新聞原文")
    elif manual_scan or due:
        st.info("暫時未有同時符合全部條件嘅美股重磅消息候選")

    if auto_scan:
        st.caption(f"自動掃描開住：每 {scan_interval} 秒掃一次（app要保持開啟）")
        time.sleep(scan_interval)
        st.rerun()


# ====================== Tab 7: 每日掃描紀錄 ======================
with tab7:
    section_title("chart", "每日掃描紀錄")
    with st.expander("查看紀錄說明", expanded=False):
        st.caption("凡每日掃描完（自動掃描器／港股潛在爆升候選／美股有重磅消息爆升），會列出掃描咗嘅股票、預計結果，同之後實際開市/收市吻唔吻合。㩒「每日更新結果」會用掃描日之後第一個交易日數據核對。紀錄會存入 daily_scan_log.json；如果部署平台檔案系統係暫存，重新部署後舊紀錄可能會消失。")

    if st.button("每日更新結果", type="primary", key="update_scan_log"):
        with st.spinner("正在更新實際結果，請稍候..."):
            update_scan_results()
        st.success("已更新實際結果")

    records = load_scan_log()
    if records:
        df = pd.DataFrame(records).sort_values(["日期", "市場", "來源", "代碼"], ascending=[False, True, True, True])
        dates = ["全部"] + sorted(df["日期"].unique().tolist(), reverse=True)
        chosen_date = st.selectbox("選擇日期", dates, key="scan_log_date")
        if chosen_date != "全部":
            df = df[df["日期"] == chosen_date]

        finished = df[df["吻唔吻合"].isin(["吻合", "唔吻合"])]
        if len(finished):
            hit_rate = (finished["吻唔吻合"] == "吻合").mean() * 100
            st.info(f"已核對 {len(finished)} 隻｜吻合 {(finished['吻唔吻合'] == '吻合').sum()} 隻｜吻合率 {hit_rate:.1f}%")
        else:
            st.info("暫時未有已核對結果；掃描日之後第一個交易日再㩒「每日更新結果」")

        for _, item in df.iterrows():
            fields = [
                ("日期", item["日期"]), ("市場", item["市場"]), ("來源", item["來源"]),
                ("掃描價", item["掃描價"]), ("預計結果", item["預計結果"]),
                ("目標價", item["目標價"]), ("止蝕價", item["止蝕價"]),
                ("實際開市價", item["實際開市價"]), ("實際收市價", item["實際收市價"]),
                ("實際升幅%", item["實際升幅%"]), ("吻唔吻合", item["吻唔吻合"]),
            ]
            grid = "".join(
                f'<div class="candidate-item"><div class="candidate-label">{label}</div>'
                f'<div class="candidate-value">{value if pd.notna(value) else "待更新"}</div></div>'
                for label, value in fields
            )
            st.markdown(
                f'<div class="candidate-card"><div class="candidate-ticker">{item["代碼"]}</div>'
                f'<div class="candidate-grid">{grid}</div></div>',
                unsafe_allow_html=True,
            )

        st.download_button(
            "下載掃描紀錄 CSV",
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="daily_scan_log.csv",
            mime="text/csv",
        )
    else:
        st.info("暫時未有掃描紀錄；去其他 Tab 掃描一次，呢度就會自動列出")
