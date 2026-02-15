import plotly.graph_objects as go # type: ignore
#import dateutil
import pandas_ta as pta
import datetime
from datetime import datetime, timedelta
import pandas as pd



def plotly_table(dataframe):
    headerColor = "#0078ff"
    rowEvenColor = "#f8fafd"
    rowOddColor = "#e1efff"

    # alternating row colors
    n_rows = len(dataframe)
    row_colors = [
        rowEvenColor if i % 2 == 0 else rowOddColor
        for i in range(n_rows)
    ]
    fill_color = [row_colors] * (len(dataframe.columns) + 1)

    fig = go.Figure(
        data=[
            go.Table(
                header=dict(
                    values=["<b>Index</b>"] + [
                        f"<b>{str(i)[:10]}</b>" for i in dataframe.columns
                    ],
                    line_color=headerColor,
                    fill_color=headerColor,
                    align="center",
                    font=dict(color="white", size=15),
                    height=35,
                ),
                cells=dict(
                    values=[
                        [f"<b>{str(i)}</b>" for i in dataframe.index]
                    ] + [
                        dataframe[col].tolist() for col in dataframe.columns
                    ],
                    fill_color=fill_color,
                    align="left",
                    line_color="white",
                    font=dict(color="black", size=15),
                ),
            )
        ]
    )

    fig.update_layout(height=400, margin=dict(l=0, r=0, t=0, b=0))
    return fig



def filter_data(dataframe, num_period):
    """
    dataframe: pandas DataFrame with a DatetimeIndex (e.g. from yfinance)
    num_period: one of '1mo', '5d', '6mo', '1y', '5y', 'ytd', or None
    """

    # last date in the data
    last_date = dataframe.index[-1]

    # Choose a start date based on the requested period.
    # Here we approximate months/years using days, which is fine for charts.
    if num_period == '1mo':
        date = last_date - timedelta(days=30)
    elif num_period == '5d':
        date = last_date - timedelta(days=5)
    elif num_period == '6mo':
        date = last_date - timedelta(days=182)  # approx 6 months
    elif num_period == '1y':
        date = last_date - timedelta(days=365)
    elif num_period == '5y':
        date = last_date - timedelta(days=365 * 5)
    elif num_period == 'ytd':
        # from 1st Jan of the current year
        date = datetime(last_date.year, 1, 1)
    else:
        # no filter → start from the earliest date
        date = dataframe.index[0]

    # Filter using the DatetimeIndex and reset index for plotting
    filtered = dataframe[dataframe.index >= date]
    return filtered.reset_index()

    # function for plotly chart
def close_chart(dataframe, num_period = False):
    if num_period:
        dataframe = filter_data(dataframe,num_period)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['Open'],
                      mode = 'lines',
                      name = 'Open',line = dict(width = 2,color ='#5ab7ff')))    
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['High'],
                      mode = 'lines',name = 'High',line = dict(width = 2,color ='#0078ff')))    
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['Low'],
                      mode = 'lines',name = 'Low',line = dict(width = 2,color ='red')))    
    fig.update_xaxes(rangeslider_visible =True)
    fig.update_layout(height = 500,margin = dict(l = 0, r=20, t=20, b=0), plot_bgcolor ='white', paper_bgcolor = '#e1efff',legend = dict(
        yanchor = "top",
        xanchor = "right"
    ))
    return fig

    # Function for candlestick
def candlestick(dataframe, num_period):
    dataframe =filter_data(dataframe,num_period)
    fig = go.Figure()
    fig.add_trace(go.Candlestick(x = dataframe['Date'],
                    open = dataframe['Open'], high = dataframe['High'],  
                    low = dataframe['Low'], close = dataframe['Close']))   

    fig.update_layout(showlegend = False, height = 500, margin = dict(l=0, r=20, t=20, b= 0), plot_bgcolor = 'white',paper_bgcolor = '#e1efff')
    return fig

    
   # function for RSI
def RSI(dataframe, num_period):
    dataframe['RSI'] = pta.rsi(dataframe['Close'])
    dataframe = filter_data(dataframe,num_period)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x = dataframe['Date'],
        y = dataframe.RSI, name ='RSI', marker_color='red',line = dict(width = 2, color = 'orange')
    ))
    fig.add_trace(go.Scatter(
        
        x = dataframe['Date'],
        y = [70]*len(dataframe), name ='Overbought', marker_color ='red', line = dict(width =2, color ='red', dash ='dash'),
    ))

    fig.add_trace(go.Scatter(
        x = dataframe['Date'],
        y = [30]*len(dataframe),fill = 'tonexty', name = 'Oversold', marker_color = '#79da84', line =dict(width =2, color ='#79da84', dash = 'dash')
    ))
    fig.update_layout(yaxis_range=[0,100],
        height = 200, plot_bgcolor = 'white', paper_bgcolor = '#e1efff', margin = dict(l = 0, r =0, t=0, b=0),legend = dict(orientation = 'h',
    yanchor ="top",
    y = 1.02,
    xanchor = "right",
    x= 1
    ))
    return fig
    
    
 ## function for moving average   
def Moving_Average(dataframe,num_period):

    dataframe['SMA_50'] = pta.sma(dataframe['Close'],50)
    dataframe = filter_data(dataframe,num_period)
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['Open'],
                      mode = 'lines',
                      name = 'Open',line = dict(width = 2,color ='#5ab7ff')))    
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['Close'],
                      mode = 'lines',name = 'Close',line = dict(width = 2,color ='#0078ff')))    
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['Low'],
                      mode = 'lines',name = 'Low',line = dict(width = 2,color ='red'))) 
    fig.add_trace(go.Scatter(x = dataframe['Date'],y = dataframe['SMA_50'],
                      mode = 'lines',name = 'SMA 50',line = dict(width = 2,color ='purple')))

    fig.update_xaxes(rangeslider_visible =True)
    fig.update_layout(height = 500,margin = dict(l = 0, r=20, t=20, b=0), plot_bgcolor ='white', paper_bgcolor = '#e1efff',legend = dict(
        yanchor = "top",
        xanchor = "right"
    ))             
     
    return fig

   ## function for MACD
def MACD(dataframe, num_period):
    # macd = pta.macd(dataframe[['Close']].iloc[:, 0])
    # macd_signal = pta.macd(dataframe[['Close']].iloc[:,1])
    # macd_hist = pta.macd(dataframe[['Close']].iloc[:,2])
    macd_all = pta.macd(dataframe['Close'])          # one call
    macd_line   = macd_all['MACD_12_26_9']
    macd_signal = macd_all['MACDs_12_26_9']
    macd_hist   = macd_all['MACDh_12_26_9']
    dataframe = pd.concat([dataframe, macd_all], axis=1)
    dataframe['MACD_Signal'] =macd_signal
    dataframe['MACD_Hist'] =macd_hist
    dataframe = filter_data(dataframe,num_period)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x = dataframe['Date'],
        y = dataframe['MACD_12_26_9'], name ='MACD', marker_color='orange',line = dict(width = 2, color = 'orange')
    ))
    fig.add_trace(go.Scatter(
        
        x = dataframe['Date'],
        y = dataframe['MACDh_12_26_9'], name ='Overbought', marker_color ='red', line = dict(width =2, color ='red', dash ='dash'),
    ))
    c= ['red' if cl <0 else "green" for cl in macd_hist]
    
    fig.update_layout(yaxis_range=[0,100],
        height = 200, plot_bgcolor = 'white', paper_bgcolor = '#e1efff', margin = dict(l = 0, r =0, t=0, b=0),legend = dict(orientation = 'h',
    yanchor ="top",
    y = 1.02,
    xanchor = "right",
    x= 1
        ))     
    return fig


def Moving_Average_forecast(forecast):
    fig = go.Figure()

    fig.add_trace(go.Scatter(x = forecast.index[:-30], y = forecast['Close'].iloc[:-30],
                      mode = 'lines',
                      name = 'Close Price',line = dict(width = 2,color ='black')))

    fig.add_trace(go.Scatter(x = forecast.index[:-31], y = forecast['Close'].iloc[:-31],
                      mode = 'lines',
                      name = 'Future Close Price',line = dict(width = 2,color ='red')))
    

    fig.update_xaxes(rangeslider_visible = True)
    fig.update_layout(height = 500,margin = dict(l = 0, r=20, t=20, b=0), plot_bgcolor ='white', paper_bgcolor = '#e1efff',legend = dict(
        yanchor = "top",
        xanchor = "right"
    ))

    return fig

    
                              
   




    
    
