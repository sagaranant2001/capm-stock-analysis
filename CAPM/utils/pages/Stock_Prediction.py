import streamlit as st
from model_train import get_data, get_rolling_mean, get_differencing_order,scaling,evaluate_model,get_forecast,inverse_scaling
import pandas as pd
from plotly_figure import plotly_table, Moving_Average_forecast

# setting page layout
st.set_page_config(
    page_title="Stock_Prediction",
    page_icon="page_with_downwards_trend",
    layout = "wide"
)

# setting title
st.title("Stock Prediction")

col1,col2,col3 = st.columns(3)

with col1:
    ticker = st.text_input('Stock Ticker', 'AAPL')

rmse = 0

st.subheader('Predicting Next 30 Days Close Price for: ' + ticker)

close_price = get_data(ticker)
rolling_price = get_rolling_mean(close_price)

differencing_order = get_differencing_order(rolling_price)
scaled_data, scaler = scaling(rolling_price)
rmse = evaluate_model(scaled_data, differencing_order)

st.write("**Model RMSE Score: **",rmse)

forecast = get_forecast(scaled_data, differencing_order)

forecast = inverse_scaling(scaler, forecast.reshape(-1, 1))
st.write('#### Forecast Data (Next 30 days)')
forecast_df = pd.DataFrame(forecast, columns=['Close'])
fig_tail = plotly_table(forecast_df.sort_index(ascending=True).round(3))
fig_tail.update_layout(height = 220)
st.plotly_chart(fig_tail, use_conatiner_width = True)



forecast = get_forecast(scaled_data, differencing_order)
forecast = inverse_scaling(scaler, forecast.reshape(-1, 1))

# 🔹 Convert NumPy array → DataFrame
forecast = pd.DataFrame(forecast, columns=["Close"])
forecast = pd.concat([rolling_price, forecast])


st.plotly_chart(Moving_Average_forecast(forecast.iloc[150:]), use_container_width = True,config={"responsive": True})






