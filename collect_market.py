import os
import pandas as pd
import yfinance as yf

TICKERS = {
    "USD_KRW": "KRW=X",  # 원/달러 환율
    "KOSPI": "^KS11",  # 코스피
    "SP500": "^GSPC",  # S&P 500
    "Samsung": "005930.KS",  # 삼성전자
    "NVIDIA": "NVDA",  # 엔비디아
}

series_dict = {}
for name, ticker in TICKERS.items():
  try:
    hist = yf.Ticker(ticker).history(period="1mo")
    if hist is not None and not hist.empty and "Close" in hist.columns:
      s = hist["Close"].copy()
      s.index = pd.to_datetime(s.index).strftime("%Y-%m-%d")
      series_dict[name] = s
  except Exception as e:
    print(f"{name} 수집 실패: {e}")

if not series_dict:
  raise RuntimeError("수집된 데이터가 없습니다.")

new_df = pd.DataFrame(series_dict).sort_index().ffill().bfill().round(2)
new_df.index.name = "Date"
new_df = new_df.reset_index()

csv_path = "market_log.csv"
if os.path.exists(csv_path):
  old_df = pd.read_csv(csv_path)
  df = (
      pd.concat([old_df, new_df])
      .drop_duplicates(subset=["Date"], keep="last")
      .sort_values("Date")
  )
else:
  df = new_df

df.to_csv(csv_path, index=False, encoding="utf-8-sig")
print(f"성공! 총 {len(df)}일 치 데이터 저장 완료.")
