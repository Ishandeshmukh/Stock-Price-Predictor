import requests
import pandas as pd
import time
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SYMBOL_FILE = os.path.join(BASE_DIR, "nifty50.txt")
OUTPUT_DIR = os.path.join(BASE_DIR, "data")

START_DATE = "1995-01-01"   # practical "30 year" start
END_DATE = datetime.today().strftime("%Y-%m-%d")


os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch_stock(symbol):
    print(f"Fetching {symbol}...")
    url = f"{BASE_DIR}/{symbol}"
    params = {
        "dateStart": START_DATE,
        "dateEnd": END_DATE
    }

    try:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if not data or "data" not in data[0]:
            print(f"⚠ No data for {symbol}")
            return

        candles = data[0]["data"]

        rows = []
        for c in candles:
            rows.append({
                "date": datetime.strptime(c["mtimestamp"], "%d-%b-%Y").strftime("%Y-%m-%d"),
                "open": c["chOpeningPrice"],
                "high": c["chHighPrice"],
                "low": c["chLowPrice"],
                "close": c["chClosingPrice"],
                "volume": c["chTradeVolume"]
            })

        df = pd.DataFrame(rows)
        df.sort_values("date", inplace=True)

        file_path = f"{OUTPUT_DIR}/{symbol}.csv"
        df.to_csv(file_path, index=False)

        print(f"✅ Saved {symbol} ({len(df)} rows)")

    except Exception as e:
        print(f"❌ Error fetching {symbol}: {e}")

def main():
    with open(SYMBOL_FILE, "r") as f:
        symbols = [line.strip() for line in f if line.strip()]

    print(f"Total symbols: {len(symbols)}")
    print(f"Date range: {START_DATE} → {END_DATE}")

    for symbol in symbols:
        fetch_stock(symbol)
        time.sleep(1)  # ❗ important: avoid API overload

    print("\nAll data downloaded!")

if __name__ == "__main__":
    main()
