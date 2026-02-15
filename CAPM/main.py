# main.py
import streamlit as st
import pandas as pd
import yfinance as yf
import datetime as datetime
import numpy as np

import CAPM_func
from plotly_figure import plotly_table  # keep if you use it elsewhere

# ---------------- GLOBAL PAGE CONFIG ----------------
st.set_page_config(
    page_title="Trading App",
    page_icon="📉",
    layout="wide"
)

# ---------------- GREY SIDEBAR THEME ----------------
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background-color: #d9d9d9;
    }
    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1rem;
    }
    [data-testid="stSidebar"] .stRadio > label {
        font-weight: 600;
        font-size: 16px;
        color: black;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label[data-baseweb="radio"] {
        padding: 0.35rem 0.75rem;
        border-radius: 4px;
    }
    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] > label[data-baseweb="radio"][aria-checked="true"] {
        background-color: #bfbfbf;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- SINGLE SIDEBAR MENU ----------------
st.sidebar.title("📊 MENU")
page = st.sidebar.radio(
    "",
    (
        "Trading App",
        "CAPM Return",
        "CAPM Beta",
        "Stock Analysis",
        "Stock Prediction"
    ),
    index=0
)

# ------------------------------------------------------
# Helper: common CAPM data calculation (from CAPM_Return.py)
# ------------------------------------------------------
def get_capm_data(stock_list, stock_year):
    end_date = datetime.date.today()
    start_date = datetime.date(
        datetime.date.today().year - stock_year,
        datetime.date.today().month,
        datetime.date.today().day
    )

    # Download stock prices (per‑ticker close)
    stocks_df = pd.DataFrame()
    for stock in stock_list:
        data = yf.download(stock, period=f"{stock_year}y")
        stocks_df[f"{stock}"] = data["Close"]

    stocks_df.reset_index(inplace=True)
    stocks_df["Date"] = stocks_df["Date"].astype("datetime64[ns]")
    stocks_df["Date"] = pd.to_datetime(stocks_df["Date"].astype(str).str[:10])

    # Download SP500
    SP500 = yf.download("^GSPC", start=start_date, end=end_date, auto_adjust=True, progress=False)

    if isinstance(SP500.columns, pd.MultiIndex):
        SP500.columns = [
            " ".join([str(x) for x in col if str(x) not in ("", "nan")]).strip()
            for col in SP500.columns.values
        ]

    if "Date" not in SP500.columns:
        SP500 = SP500.reset_index()

    price_col = next((c for c in SP500.columns if "Adj" in str(c)), None)
    if price_col is None:
        price_col = "Close" if "Close" in SP500.columns else SP500.columns[1]

    SP500 = SP500[["Date", price_col]].rename(columns={price_col: "SP500"})
    SP500["Date"] = pd.to_datetime(SP500["Date"].astype(str).str[:10], errors="coerce")

    # Merge stock prices with SP500
    stocks_df = pd.merge(stocks_df, SP500, on="Date", how="inner")

    return stocks_df

# ======================================================
# 1️⃣ TRADING APP PAGE  (from trading_app.py)
# ======================================================
if page == "Trading App":
    st.title("Trading Guide App :bar_chart:")

    st.header(
        "We provide the Greatest platform for you to collect all the "
        "information prior to investing in stocks."
    )

    st.image(
        r"C:\Users\Dell\Documents\pythonProject1miniproject3rdsem\CAPM\utils\app.jpg",
        use_container_width=True
    )

    st.markdown("## We provide the following services:")

    st.markdown("#### :one: Stock Information")
    st.write("Through this page, you can see all the information about stock.")

    st.markdown("#### :two: Stock Prediction")
    st.write(
        "You can explore predicted closing prices for the next 30 days "
        "based on historical stock data and advanced forecasting models."
    )

    st.markdown("#### :three: CAPM Return")
    st.write(
        "Discover how the Capital Asset Pricing Model (CAPM) calculates "
        "the expected return of different stock assets based on risk."
    )

    st.markdown("#### :four: CAPM Beta")
    st.write("Calculate Beta and expected return for individual stocks.")

# ======================================================
# 2️⃣ CAPM RETURN PAGE  (from CAPM_Return.py)
# ======================================================
elif page == "CAPM Return":
    st.title("Capital Asset Pricing Model – Return")

    colm1, colm2 = st.columns([1, 1])
    with colm1:
        stock_list = st.multiselect(
            "Choose 4 stocks",
            ("TSLA", "AAPL", "NFLX", "MSFT", "MGM", "AMZN", "NVDA", "GOOG"),
            ["TSLA", "AAPL", "AMZN", "GOOG"]
        )
    with colm2:
        stock_year = st.number_input("Number of years", 1, 10, value=4)

    if len(stock_list) == 0:
        st.warning("Please select at least one stock.")
        st.stop()

    stocks_df = get_capm_data(stock_list, stock_year)

    colm1, colm2 = st.columns([1, 1])
    with colm1:
        st.markdown("### Dataframe head")
        st.dataframe(stocks_df.head(), use_container_width=True)
    with colm2:
        st.markdown("### Dataframe tail")
        st.dataframe(stocks_df.tail(), use_container_width=True)

    # Price charts
    colm1, colm2 = st.columns([1, 1])
    with colm1:
        st.markdown("Price of all the Stocks")
        st.plotly_chart(CAPM_func.interactive_plot(stocks_df))
    with colm2:
        st.markdown("Price of all the Stocks (After Normalization)")
        st.plotly_chart(CAPM_func.interactive_plot(CAPM_func.normalize(stocks_df)))

    # Daily returns
    stocks_daily_return = CAPM_func.daily_returns(stocks_df)

    beta = {}
    alpha = {}
    for i in stocks_daily_return.columns:
        if i != "Date" and i != "SP500":
            b, a = CAPM_func.calculate_beta(stocks_daily_return, i)
            beta[i] = b
            alpha[i] = a

    beta_df = pd.DataFrame(columns=["Stock", "Beta Value"])
    beta_df["Stock"] = beta.keys()
    beta_df["Beta Value"] = [str(round(i, 2)) for i in beta.values()]

    with colm1:
        st.markdown("#### Calculated Beta value")
        st.dataframe(beta_df, use_container_width=True)

    rf = 0
    rm = stocks_daily_return["SP500"].mean() * 252

    return_df = pd.DataFrame()
    return_value = []
    for stock, value in beta.items():
        return_value.append(str(round(rf + (value * (rm - rf)), 2)))

    return_df["Stock"] = list(beta.keys())
    return_df["Return Value"] = return_value

    with colm2:
        st.markdown("#### Calculated Return Value Using CAPM")
        st.dataframe(return_df, use_container_width=True)

# ======================================================
# 3️⃣ CAPM BETA PAGE (you can customize later)
# ======================================================
elif page == "CAPM Beta":
    st.title("CAPM Beta")
    st.info("You can reuse the same CAPM calculations here and show only Beta values.")

# ======================================================
# 4️⃣ STOCK ANALYSIS PAGE
# ======================================================
elif page == "Stock Analysis":
    st.title("📈 Stock Analysis")
    st.info("This page will display company profile, sector, fundamentals, etc.")

# ======================================================
# 5️⃣ STOCK PREDICTION PAGE
# ======================================================
elif page == "Stock Prediction":
    st.title("🔮 Stock Prediction")
    st.info("This page will contain future stock price prediction models.")
