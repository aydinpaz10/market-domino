"""Fama-French 3 factors (daily, Ken French library) + SMH as a semiconductor-industry control."""
import pandas_datareader.data as w, yfinance as yf, pandas as pd
ff = w.DataReader("F-F_Research_Data_Factors_daily", "famafrench", start="2018-01-01")[0] / 100
smh = yf.download("SMH", start="2018-01-01", progress=False, auto_adjust=True)["Close"].squeeze().pct_change().rename("SMH")
ff.index = ff.index.to_timestamp() if hasattr(ff.index,'to_timestamp') else pd.to_datetime(ff.index); out = ff.join(smh, how="left"); out.to_csv("data/factors_daily.csv"); print(out.tail(2), out.index.min(), out.index.max(), len(out))
