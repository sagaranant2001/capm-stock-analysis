import yfinance as yf
from statsmodels.tsa.stattools import adfuller
from sklearn.metrics import mean_squared_error, r2_score
from statsmodels.tsa.arima.model import ARIMA
import numpy as np
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import pandas as pd

def get_data(ticker):
    stock_data = yf.download(ticker, start = "2025-01-01")
    return stock_data[['Close']]

def stationary_check(close_price):
    adf_test = adfuller(close_price)
    p_value = round(adf_test[1],3)
    return p_value

def get_rolling_mean(close_price):
    rolling_price = close_price.rolling(window=7).mean().dropna()
    return rolling_price

def get_differencing_order(close_price):

    p_value = stationary_check(close_price)
    d = 0
    while True:
        if p_value> 0.05:
            d +=1
            close_price = close_price.diff().dropna()
            p_value = stationary_check(close_price)
        else:
            break
    return d     

def fit_model(train_data, differencing_order):
    """
    Fit ARIMA model on training data and return the fitted model.
    """
    model = ARIMA(train_data, order=(30, differencing_order, 30))
    fitted_model = model.fit()
    return fitted_model



def evaluate_model(data, differencing_order):
    """
    Split data into train/test, fit ARIMA on train,
    forecast over test length, and compute RMSE.
    """
    train_size = int(len(data) * 0.8)
    train_data = data[:train_size]
    test_data = data[train_size:]

    model_fit = fit_model(train_data, differencing_order)
    predictions = model_fit.forecast(steps=len(test_data))

    rmse = np.sqrt(mean_squared_error(test_data, predictions))
    return rmse

def scaling(close_price):
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(np.array(close_price).reshape(-1,1))
    return scaled_data, scaler

def get_forecast(data, differencing_order, steps=30):
    """
    Fit ARIMA on full data and forecast `steps` future points.
    """
    model_fit = fit_model(data, differencing_order)
    forecast = model_fit.forecast(steps=steps)
    return forecast


def inverse_scaling(scaler, scaled_data):
    close_price = scaler.inverse_transform(np.array(scaled_data).reshape(-1,1))
    return close_price 
      





