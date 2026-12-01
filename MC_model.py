import os
import requests
import numpy as np
import matplotlib.pyplot as plt
from dotenv import load_dotenv

load_dotenv()  # loads FMP_API_KEY from a local .env file (not committed to git)

API_KEY = os.getenv("FMP_API_KEY") # get your own API key if you don't have one, you can get one from https://financialmodelingprep.com/developer/docs
if not API_KEY:
    raise SystemExit(
        "Missing FMP_API_KEY. Copy .env.example to .env and add your key."
    )

url = (
    "https://financialmodelingprep.com/stable/"
    f"historical-price-eod/full?symbol=AAPL&apikey={API_KEY}"
)
data = requests.get(url, timeout=10).json()

if not isinstance(data, list):
    raise SystemExit(f"API error: {data}")

data.sort(key=lambda d: d["date"])  # oldest --> newest
close = np.array([d["close"] for d in data])
log_ret = np.diff(np.log(close))  # dailu log returns
mu, sigma = log_ret.mean(), log_ret.std(ddof=1)


N, T = 10000, 252
rng = np.random.default_rng(42)
Z = rng.normal(mu, sigma, size=(N, T))  # 1 row = 1 simulation

S0 = close[-1]  # lastest close
paths = S0 * np.exp(np.cumsum(Z, axis=1))  # price paths

# plot the first 100 paths
plt.figure(figsize=(10, 6))
plt.title("Stock Price Paths")
plt.xlabel("Time")
plt.ylabel("Stock Price")
plt.plot(paths[:100].T, lw=0.6, alpha=0.4)
plt.axhline(S0, ls="--", color="k")
# plt.legend([f"Path {i}" for i in range(100)], loc="upper left")
plt.savefig("stock_price_paths.png")
plt.show()
plt.close()

# Not that Important: You can ignore this part


# plot the histogram of the final prices
plt.figure(figsize=(10, 6))
plt.title("Histogram of Final Prices")
plt.xlabel("Final Price")
plt.ylabel("Frequency")
plt.hist(paths[:, -1], bins=100, density=True)
plt.savefig("histogram_of_final_prices.png")
plt.show()
plt.close()

# plot the plot of the final prices
plt.figure(figsize=(10, 6))
plt.title("Plot of Final Prices")
plt.xlabel("Time") # time is the number of days
plt.ylabel("Final Price") # final price is the price at the end of the simulation
plt.plot(paths[:, -1], lw=0.6, alpha=0.4)
plt.axhline(S0, ls="--", color="k")
plt.legend([f"Path {i}" for i in range(100)], loc="best") # legend is the paths
plt.savefig("plot_of_final_prices.png") # save the plot as a png file
plt.show() # show the plot
plt.close() # close the plot 

p_up = (paths[:, -1] > S0).mean()  # finish above start
p_loss = (paths[:, -1] < S0).mean()  
print(f"P(up) = {p_up:.1%}    P(loss) = {p_loss:.1%}") 
