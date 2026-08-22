import streamlit as st
import yfinance as yf
import pandas as pd

st.set_page_config(layout="wide", page_title="Weighted Stock Screener")
st.title("⚖️ Weighted Conviction Screener")
st.markdown("Adjust the importance of each metric to generate a custom 0-100 score.")

WATCHLIST = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "JNJ", "V"]

# 1. FETCH DATA (Cached so it only runs once)
@st.cache_data
def get_raw_data(tickers):
    data = []
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            data.append({
                "Ticker": ticker,
                "PEG Ratio": info.get("pegRatio"),
                "ROE": info.get("returnOnEquity"),
                "Margin": info.get("operatingMargins"),
                "Current Ratio": info.get("currentRatio"),
                "Debt/Equity": info.get("debtToEquity")
            })
        except Exception:
            pass
    return pd.DataFrame(data)

with st.spinner("Fetching live data..."):
    df_raw = get_raw_data(WATCHLIST)

# 2. SIDEBAR SLIDERS (Determine the multiplier for each category)
st.sidebar.header("Metric Weights")
st.sidebar.markdown("Set importance from 0 (Ignore) to 10 (Crucial)")

w_peg = st.sidebar.slider("PEG Ratio Weight", 0, 10, 8)
w_roe = st.sidebar.slider("ROE Weight", 0, 10, 6)
w_margin = st.sidebar.slider("Operating Margin Weight", 0, 10, 5)
w_current = st.sidebar.slider("Current Ratio Weight", 0, 10, 4)
w_debt = st.sidebar.slider("Debt/Equity Weight", 0, 10, 7)

# 3. SCORING LOGIC (Runs instantly when sliders move)
def calculate_scores(df):
    scored_data = []
    
    # Calculate the maximum possible base score (3 points max per category * its weight)
    max_possible_score = (3 * w_peg) + (3 * w_roe) + (3 * w_margin) + (3 * w_current) + (3 * w_debt)
    
    # Prevent division by zero if all sliders are set to 0
    if max_possible_score == 0:
        max_possible_score = 1
        
    for _, row in df.iterrows():
        base_points = {"peg": 0, "roe": 0, "margin": 0, "current": 0, "debt": 0}
        
        # Base scoring (0 to 3 points per metric)
        if pd.notna(row["PEG Ratio"]):
            if row["PEG Ratio"] <= 1.2: base_points["peg"] = 3
            elif row["PEG Ratio"] <= 1.8: base_points["peg"] = 2
            elif row["PEG Ratio"] <= 2.5: base_points["peg"] = 1
                
        if pd.notna(row["ROE"]):
            if row["ROE"] >= 0.20: base_points["roe"] = 3
            elif row["ROE"] >= 0.15: base_points["roe"] = 2
            elif row["ROE"] >= 0.10: base_points["roe"] = 1
                
        if pd.notna(row["Margin"]):
            if row["Margin"] >= 0.20: base_points["margin"] = 3
            elif row["Margin"] >= 0.15: base_points["margin"] = 2
            elif row["Margin"] >= 0.10: base_points["margin"] = 1
                
        if pd.notna(row["Current Ratio"]):
            if row["Current Ratio"] >= 2.0: base_points["current"] = 3
            elif row["Current Ratio"] >= 1.5: base_points["current"] = 2
            elif row["Current Ratio"] >= 1.2: base_points["current"] = 1
                
        if pd.notna(row["Debt/Equity"]):
            if row["Debt/Equity"] <= 50: base_points["debt"] = 3
            elif row["Debt/Equity"] <= 100: base_points["debt"] = 2
            elif row["Debt/Equity"] <= 150: base_points["debt"] = 1

        # Apply weights
        weighted_total = (
            (base_points["peg"] * w_peg) + 
            (base_points["roe"] * w_roe) + 
            (base_points["margin"] * w_margin) + 
            (base_points["current"] * w_current) + 
            (base_points["debt"] * w_debt)
        )
        
        # Normalize to a 0-100 scale
        final_100_score = (weighted_total / max_possible_score) * 100
        
        scored_data.append({
            "Ticker": row["Ticker"],
            "Score": round(final_100_score),
            "PEG Ratio": round(row["PEG Ratio"], 2) if pd.notna(row["PEG Ratio"]) else None,
            "ROE (%)": round(row["ROE"] * 100, 2) if pd.notna(row["ROE"]) else None,
            "Op Margin (%)": round(row["Margin"] * 100, 2) if pd.notna(row["Margin"]) else None,
            "Current Ratio": round(row["Current Ratio"], 2) if pd.notna(row["Current Ratio"]) else None,
            "Debt/Equity": round(row["Debt/Equity"], 2) if pd.notna(row["Debt/Equity"]) else None,
        })
        
    return pd.DataFrame(scored_data)

# 4. RENDER RESULTS
df_scored = calculate_scores(df_raw)
df_scored = df_scored.sort_values(by="Score", ascending=False).reset_index(drop=True)

st.dataframe(
    df_scored.style.background_gradient(subset=["Score"], cmap="RdYlGn", vmin=0, vmax=100),
    use_container_width=True
)
