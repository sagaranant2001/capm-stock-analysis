import streamlit as st
from plotly_figure import plotly_table


# setting page layout
st.set_page_config(
    page_title="Trading App",
    page_icon="chart_with_downwards_trend:",
    layout = "wide"
)

# setting title
st.title("Trading Guide App :bar_chart:")

# setting header
st.header("We provide the Greatest platform for you to collect all the information prior to investing in stocks.")

#setting image
st.image("C:\\Users\\Dell\\Documents\\pythonProject1miniproject3rdsem\\CAPM\\utils\\app.jpg")

st.markdown("## we provide the following services:")

st.markdown("#### :one: Stock Information")
st.write("Through this page, you can see all the information about stock. ")

st.markdown("#### :two: stock Prediction")
st.write("You can explore prediction closing prices for the next 30 days based on historical stock data and advanced forcasting module.")

st.markdown("#### :three: CAPM Return")
st.write("Discover how the Capital Asset Pricing Modeil (CAPM) calculate the expected return of different stocks asset based on its risk and ")

st.markdown('#### :four: CAPM Beta')
st.write("Calculate Beta znd Expected Return for Individual stocks.")








