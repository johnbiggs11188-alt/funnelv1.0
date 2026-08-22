import streamlit as st
import yfinance as yf
import pandas as pd

# Set page layout to wide
st.set_page_config(layout="wide", page_title="Composite Stock Screener")
st.title("🏆 Fundamental Conviction Screener")
st.markdown("Ranking technically-qualified stocks by underlying business strength.")

# Replace with your actual 25 technical candidates
WATCHLIST = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "JNJ", "V"] 

@st.cache_data
def load_and_score_data(tickers):
    data = []
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # 1. Extract metrics (default to None if missing)
            peg = info.get("pegRatio")
            roe = info.get("returnOnEquity")
            margin = info.get("operatingMargins")
            current_ratio = info.get("currentRatio")
            debt_eq = info.get("debtToEquity")
            
            # 2. Scoring Logic (Max 20 points per category = 100 max)
            score = 0
            
            # PEG Ratio (Lower is better)
            if peg is not None:
                if peg <= 1.2: score += 20
                elif peg <= 1.8: score += 15
                elif peg <= 2.5: score += 10
                    
            # ROE (Higher is better)
            if roe is not None:
                if roe >= 0.20: score += 20
                elif roe >= 0.15: score += 15
                elif roe >= 0.10: score += 10
                    
            # Operating Margin (Higher is better)
            if margin is not None:
                if margin >= 0.20: score += 20
                elif margin >= 0.15: score += 15
                elif margin >= 0.10: score += 10
                    
            # Current Ratio (Higher is better)
            if current_ratio is not None:
                if current_ratio >= 2.0: score += 20
                elif current_ratio >= 1.5: score += 15
                elif current_ratio >= 1.2: score += 10
                    
            # Debt to Equity (Lower is better)
            if debt_eq is not None:
                if debt_eq <= 50: score += 20
                elif debt_eq <= 100: score += 15
                elif debt_eq <= 150: score += 10
                    
            # 3. Append to list
            data.append({
                "Ticker": ticker,
                "Conviction Score": score,
                "PEG Ratio": peg,
                "ROE (%)": round(roe * 100, 2) if roe else None,
                "Op Margin (%)": round(margin * 100, 2) if margin else None,
                "Current Ratio": current_ratio,
                "Debt/Equity": debt_eq
            })
        except Exception:
            pass # Skip ticker if API fails
            
    df = pd.DataFrame(data)
    # Sort by highest score first
    return df.sort_values(by="Conviction Score", ascending=False).reset_index(drop=True)

# Fetch data with a loading spinner
with st.spinner("Fetching data and calculating scores..."):
    df_scored = load_and_score_data(WATCHLIST)

st.subheader(f"Ranked Candidates: {len(df_scored)}")

# Display the dataframe with a background color gradient on the score column
st.dataframe(
    df_scored.style.background_gradient(subset=["Conviction Score"], cmap="RdYlGn"),
    use_container_width=True
)
