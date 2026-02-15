# importing necessary libraries #
import streamlit as st
import pandas as pd
import yfinance as yf
import datetime as datetime
import CAPM_func
import numpy as np

# setting page config #
st.set_page_config(page_title="CARM",
                   page_icon="chart_with_upwards_trend",
                   layout="wide")

# setting title using st of streamlit
st.title("Capital Asset Pricing Model")

# Correct tickers for yfinance are short codes, e.g.AAPL(Apple), AMZN(Amazon), TSLA(Tesla), GOOGL or GOOG(Google / Alphabet).
# STEP-1:taking input from user (stock name and stock year) using dropdown functionality
# STEP-2:As these both columns are in separate lines,we need to arrange both in single line (row) using st.column() function
colm1, colm2 = st.columns([1, 1])
with colm1:
    stock_list = st.multiselect("Choose 4 stocks", ("TSLA", "AAPL", "NFLX", "MSFT", "MGM", "AMZN", "NVDA", "GOOG"),
                                ["TSLA", "AAPL", "AMZN", "GOOG"])
with colm2:
    stock_year = st.number_input("Number of years", 1, 10)

# downloading data for SP500

# The S&P 500 (Standard & Poor’s 500) is one of the most important and widely used stock market indices in the world.
# 🟦 What is the S&P 500?
# The S&P 500 is an index that tracks the performance of 500 of the largest publicly traded companies in the United States.
# It represents about 80% of the entire U.S. stock market value, so it is used as a benchmark to measure how well the overall
# U.S. stock market is performing.


end_date = datetime.date.today()
# current date-user ne jo date enter ki hogi (line number-35 explanation for e.g I want data of 2021 to 2025 so that means (2025-2021 = 4 (aur month,day currrent date ki rahegi))
start_date = datetime.date(datetime.date.today().year - stock_year, datetime.date.today().month, datetime.date.today().day)

stock = yf.download(stock_list, start_date, end_date)

SP500 = yf.download("^GSPC", start=start_date, end=end_date, auto_adjust=True, progress=False)

#SP500 = yf.download("^GSPC",start_date,end_date)

# Fetch S&P 500 data
# 🟦 What is GSPC?
# ^GSPC is the Yahoo Finance symbol used to download data for the S&P 500 Index.
# S&P 500 = Stock market index of 500 major U.S. companies
# Yahoo Finance ticker = ^GSPC
# Example:
# AAPL → Apple
# TSLA → Tesla
# MSFT → Microsoft
# ^GSPC → S&P 500 Index

# sp500 = yf.download("^GSPC", start_date, end_date)

#print(stock.head())
#print(SP500.head())

# what is ticker
# 🟦 A ticker is a short code or nickname used to identify a company or index in the stock market.
# Just like people have names,
# companies in the stock market have ticker symbols.
# 🟢Examples (Very Simple)
# Company / Index	Full Name	Ticker
# Apple	Apple Inc.	AAPL
# Tesla	Tesla Inc.	TSLA
# Microsoft	Microsoft Corp.	MSFT
# Amazon	Amazon.com	AMZN
# S&P 500 Index	S&P 500	^GSPC
# 🟣 Why do we need tickers?
# Because full names are long.
# Instead of writing:
# Download data for “S&P 500 Index”
# We can simply write:
# ^GSPC

stocks_df = pd.DataFrame()

''''''
for stock in stock_list:
    data = yf.download(stock, period=f'{stock_year}y')
 #   print(data.head())
    stocks_df[f'{stock}'] = data["Close"]
#print(stocks_df.head())

stocks_df.reset_index(inplace=True)
SP500.reset_index(inplace=True)
#SP500.columns=["Date", "SP500"]

stocks_df["Date"] = stocks_df["Date"].astype("datetime64[ns]")
stocks_df["Date"] = stocks_df["Date"].apply(lambda x:str(x)[:10])
stocks_df["Date"] = pd.to_datetime(stocks_df["Date"])

# ---------- Minimal fix: flatten SP500 MultiIndex, pick Adj Close, ensure Date column ----------
# If SP500 has MultiIndex columns (level 2), flatten them to single strings:
if isinstance(SP500.columns, pd.MultiIndex):
    SP500.columns = [' '.join([str(x) for x in col if str(x) not in ('', 'nan')]).strip()
                     for col in SP500.columns.values]

# Ensure Date is a column (reset index if Date is index)
if 'Date' not in SP500.columns:
    SP500 = SP500.reset_index()

# Pick adjusted close if present, otherwise fall back to Close
price_col = next((c for c in SP500.columns if 'Adj' in str(c)), None)
if price_col is None:
    price_col = 'Close' if 'Close' in SP500.columns else SP500.columns[1]

SP500 = SP500[['Date', price_col]].rename(columns={price_col: 'SP500'})
SP500['Date'] = pd.to_datetime(SP500['Date'].astype(str).str[:10], errors='coerce')
# --------------------------------------------------------------------------------------------

stocks_df = pd.merge(stocks_df, SP500, on="Date", how="inner")
#print(stocks_df)

colm1 ,colm2 = st.columns ([1,1])
with colm1:
    st.markdown("### Dataframe head")
    st.dataframe(stocks_df.head(), use_container_width= True)
with colm2:
    st.markdown("### Dataframe head")
    st.dataframe(stocks_df.tail(), use_container_width= True)


## Calling interactive_plot using from CAPM_Function
colm1,colm2 = st.columns([1,1])
with colm1:
    st.markdown("Price of all te Stocks")
    st.plotly_chart(CAPM_func.interactive_plot(stocks_df))

with colm2:
    # print(CAPM_Function.normalize(stocks_df))
    st.markdown("Price of all te Stocks (After Normalization)")
    st.plotly_chart(CAPM_func.interactive_plot(CAPM_func.normalize(stocks_df)))

stocks_daily_return = CAPM_func.daily_returns(stocks_df)
print(stocks_daily_return.head())

## function for showing Calculated Beta value and Calculated Return Value Using CAPM
beta = {}
alpha = {}

for i in stocks_daily_return.columns:
    if i !="Date" and i != "SP500":
        print("columns in stocks_daily_return:", stocks_daily_return.columns.tolist())
        b, a = CAPM_func.calculate_beta(stocks_daily_return, i)
        beta[i] = b;
        alpha[i] = a;
print(beta,alpha)

beta_df = pd.DataFrame(columns = ["Stock", "Beta Value"])
beta_df["Stock"] = beta.keys();
beta_df["Beta Value"] = [str(round(i,2))for i in beta.values()]

with colm1:
    st.markdown("#### Calculated Beta value")
    st.dataframe(beta_df, use_container_width = True)

rf = 0
rm = stocks_daily_return["SP500"].mean()*252

return_df = pd.DataFrame()
return_value = []
for stock, value in beta.items():
    return_value.append(str(round(rf + (value * (rm - rf)),2)))
return_df["Stock"]= stock_list

return_df["Return Value"]= return_value

with colm2:
    st.markdown("#### Calculated Return Value Using CAPM")

    st.dataframe(return_df, use_container_width = True)






