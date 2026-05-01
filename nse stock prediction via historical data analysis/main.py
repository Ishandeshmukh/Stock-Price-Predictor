from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
import numpy as np

import requests
import subprocess
import signal
import sys
import time
from datetime import datetime, timedelta


path = "C:/Users/Ishan/stock-nse-india"
npm = "D:/Nodejs/npm.cmd"


def start_npm_server():
    print(f"Attempting to start npm server in: {path}")
    try:
        process = subprocess.Popen(
            [npm, "start"],
            cwd=path,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
        )
        print(f"npm server started with PID: {process.pid}")
        return process

    except FileNotFoundError:
        print("\nERROR: npm not found. Ensure Node.js is installed and added to PATH.")
        sys.exit(1)

    except Exception as e:
        print(f"\nERROR: starting npm server: {e}")
        sys.exit(1)


def stop_npm_server(process):
    if process:
        print(f"Stopping npm server (PID: {process.pid})...")
        try:
            process.send_signal(signal.CTRL_BREAK_EVENT)
            process.terminate()
            print("\nnpm server stopped.")
        except Exception as e:
            print(f"\nERROR: stopping npm server: {e}")


filename = "nifty50.txt"


def symbol_input():
    stock_symbol = input("\nEnter a stock symbol : ").upper()

    with open(filename, "r") as file:
        nifty50_symbols = [line.strip() for line in file]
    
    if stock_symbol in nifty50_symbols:
        retrieveData(stock_symbol)
        return stock_symbol
    else:
        print("\nEntered stock is invalid")
        return symbol_input()


openPrices = []
closePrices = []


def retrieveData(symbol):
    url = f"http://localhost:3000/api/equity/historical/{symbol}"

    # today and today-10
    today = datetime.today()
    date_end = today.strftime("%Y-%m-%d")
    date_start = (today - timedelta(days=20)).strftime("%Y-%m-%d")

    params = {
        "dateStart": date_start,
        "dateEnd": date_end
    }

    response = requests.get(url, params=params)

    candles = response.json()[0]["data"]

    # sort old → new
    candles.sort(
        key=lambda x: time.strptime(x["mtimestamp"], "%d-%b-%Y")
    )

    openPrices.clear()
    closePrices.clear()

    for c in candles[-20:]:
        openPrices.append(c["chOpeningPrice"])
        closePrices.append(c["chClosingPrice"])

    print(f"\nLast 20 entries fetched ({date_start} → {date_end})")
    linearRegression(openPrices,closePrices)


def linearRegression(openPrices,closePrices):
    X = np.arange(1, len(openPrices)+1).reshape(-1, 1)  # shape (10,1)

    # Linear Regression for Open Prices
    model_open = LinearRegression()
    model_open.fit(X, openPrices)
    next_day = np.array([[len(openPrices)+1]])  # day 11
    pred_open = model_open.predict(next_day)[0]

    # Linear Regression for Close Prices
    model_close = LinearRegression()
    model_close.fit(X, closePrices)
    pred_close = model_close.predict(next_day)[0]

    print(f"Predicted next open price: {pred_open:.2f}")
    print(f"Predicted next close price: {pred_close:.2f}")

    # --- Plotting ---
    plt.figure(figsize=(8,5))
    plt.plot(X, openPrices, 'go-', label="Open Prices")      # green circles
    plt.plot(X, closePrices, 'ro-', label="Close Prices")    # red circles
    plt.scatter(next_day, pred_open, color='blue', s=100, label="Predicted Open")
    plt.scatter(next_day, pred_close, color='black', s=100, label="Predicted Close")
    plt.xticks(np.append(X, next_day))
    plt.xlabel("Day")
    plt.ylabel("Price")
    plt.title("Open & Close Prices with Linear Regression Prediction")
    plt.legend()
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    server_process = start_npm_server()
    time.sleep(5)  # give server time to boot
    symbol_input()
    stop_npm_server(server_process)
