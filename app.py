import streamlit as st
import yfinance as yf
import pandas as pd

# Set page layout to wide for better data viewing
st.set_page_config(layout="wide", page_title="Watchlist Screener")

st.title("📈 Watchlist Screener")
st.markdown("Filter and analyze your top 25 candidates.")

# 1. Define your watchlist (Replace with your actual 25 tickers)
WATCHLIST = ["AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM", "JNJ", "V"]

# 2. Fetch Data (Cached so it doesn't reload on every slider tweak)
@st.cache_data
def load_data(tickers):
    data = []
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            data.append({
                "Ticker": ticker,
                "Price": info.get("currentPrice", 0),
                "P/E Ratio": info.get("trailingPE", 0),
                "52 Week High": info.get("fiftyTwoWeekHigh", 0),
                "Dividend Yield (%)": round(info.get("dividendYield", 0) * 100, 2) if info.get("dividendYield") else 0.0,
                "Market Cap (B)": round(info.get("marketCap", 0) / 1e9, 2)
            })
        except Exception:
            pass # Skip tickers that fail to load
    return pd.DataFrame(data)

df = load_data(WATCHLIST)

# 3. Sidebar Filters
st.sidebar.header("Filter Candidates")

# Create a slider for P/E Ratio
max_pe = st.sidebar.slider("Maximum P/E Ratio", 
                           min_value=0, 
                           max_value=100, 
                           value=50)

# Create a slider for minimum dividend yield
min_div = st.sidebar.slider("Minimum Dividend Yield (%)", 
                            min_value=0.0, 
                            max_value=10.0, 
                            value=0.0, 
                            step=0.5)

# Apply the filters to our dataframe
filtered_df = df[
    (df["P/E Ratio"] <= max_pe) & 
    (df["Dividend Yield (%)"] >= min_div)
]

# 4. Display Results
st.subheader(f"Passing Candidates: {len(filtered_df)}")

# st.dataframe is interactive out-of-the-box (sortable columns)
st.dataframe(filtered_df, use_container_width=True)
