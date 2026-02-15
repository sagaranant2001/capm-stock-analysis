import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import CAPM_func

st.title("📈 Calculate Beta and Expected Return")

# Sidebar inputs
st.sidebar.header("Input Parameters")
stocks = ["AAPL", "TSLA", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "NVDA"]
selected_stock = st.sidebar.selectbox("Choose a stock:", stocks)
num_years = st.sidebar.slider("Select number of years:", 1, 10, 2)

# Date range
end_date = pd.Timestamp.today()
start_date = end_date - pd.DateOffset(years=num_years)

# Download data
stock_data = yf.download(selected_stock, start=start_date, end=end_date, progress=False)
sp500_data = yf.download("^GSPC", start=start_date, end=end_date, progress=False)

if stock_data.empty or sp500_data.empty:
    st.warning("Data not available for the selected period or stock.")
    st.stop()

# Handle column levels (MultiIndex)
if isinstance(stock_data.columns, pd.MultiIndex):
    stock_data.columns = stock_data.columns.get_level_values(-1)
if isinstance(sp500_data.columns, pd.MultiIndex):
    sp500_data.columns = sp500_data.columns.get_level_values(-1)

# Select price columns (try Adj Close, else fallback to Close)
stock_price_col = "Adj Close" if "Adj Close" in stock_data.columns else "Close"
sp500_price_col = "Adj Close" if "Adj Close" in sp500_data.columns else "Close"

try:
    df = pd.DataFrame()
    df[selected_stock] = stock_data[stock_price_col]
    df["SP500"] = sp500_data[sp500_price_col]
    df.dropna(inplace=True)
except KeyError:
    st.error("Price column not found in the downloaded data.")
    st.stop()

# Calculate returns
returns_df = df.pct_change().dropna() * 100
beta, alpha = CAPM_func.calculate_beta(returns_df, selected_stock)

# Calculate expected return
daily_market_return = returns_df["SP500"].mean()
annual_market_return = daily_market_return * 252
expected_return = beta * annual_market_return

# Display results
st.subheader(f"📊 Stock: {selected_stock}")
col1, col2 = st.columns(2)
col1.metric("Beta", f"{beta:.4f}")
col2.metric("Expected Annual Return (%)", f"{expected_return:.2f}")

# Plot scatter and regression line
fig, ax = plt.subplots(figsize=(10, 5))
ax.scatter(returns_df["SP500"], returns_df[selected_stock], alpha=0.6, label=selected_stock, color="#1f77b4")
x_vals = np.array(ax.get_xlim())
y_vals = alpha + beta * x_vals
ax.plot(x_vals, y_vals, color="#d62728", label="Regression Line", linewidth=2)
ax.set_xlabel("S&P 500 Daily Return (%)")
ax.set_ylabel(f"{selected_stock} Daily Return (%)")
ax.set_title("CAPM: Stock vs Market Returns")
ax.legend()
ax.grid(True, linestyle="--", linewidth=0.5)
st.pyplot(fig)






