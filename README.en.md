# Stock Trading Simulator

[简体中文](README.md)

A local Windows paper trading simulator for mainland China A-shares, Hong Kong stocks, and U.S. stocks. Add stocks to your own watchlists, follow real market quotes and charts, and place orders with virtual funds. Quotes refresh automatically or on demand, and timeliness depends on the data provider. The interface is available in Chinese and English.

Issues, suggestions, and code contributions are welcome.

## Starting balances

On first run, each local installation creates three independent wallets.

| Market | Virtual balance |
| --- | ---: |
| A-shares | 1,000,000 CNY |
| Hong Kong | 1,000,000 HKD |
| United States | 1,000,000 USD |

Watchlists, orders, positions, and cash activity are stored in data/wallet.sqlite3. App windows opened from the same installation directory share that ledger.

## Run on Windows

Use Windows x64, 64-bit Python 3.14 with the py launcher available, and Microsoft Edge WebView2 Runtime. The development build has been tested on Windows 11 x64.

1. Use a Windows package that includes desktop/bin/TradeTerminal.exe and its WebView2 SDK DLLs, or run the build command below from the repository root with PowerShell 7.
2. Run launch.cmd from the project root. First launch creates a Python environment and installs dependencies.
3. Click **English** to switch to English, or **中文** to switch to Chinese. The app remembers your choice. Security names appear as supplied by market data providers.

~~~powershell
pwsh -NoProfile -File .\desktop\build.ps1
~~~

The browser interface is at [http://127.0.0.1:8740/](http://127.0.0.1:8740/). Submitted orders can continue to be processed by the local service after the desktop window closes.

## How orders and quotes work

- Search by ticker or name, star a security, and choose an intraday, 5-minute, daily, or weekly chart. Use **Refresh** to update the selected market, chart, and wallet while keeping the current order draft.
- Place day-limit or protected-market paper orders. A pending buy order reserves cash. Filled quantities and estimated fees are posted to the wallet, and cancelled or expired quantities release their reservations.
- Click **Sell** next to a security in **Positions** to open its limit sell ticket. The button is disabled when no shares are available to sell.
- Fills are estimated using trades or the best available bid and offer. Trading is focused on regular continuous sessions. Quote coverage, depth, and delay vary by provider, instrument, and trading session.
- The primary quote source is Tencent Finance. Charts use East Money, Yahoo Finance, or available alternatives. Nasdaq is a source for best bid and ask data for U.S. stocks. The Chinese README lists the exchange references used for trading and settlement rules. [Chinese market data and rules notes](README.md#行情和模拟成交)

## Data and distribution

The source code is available under the [MIT License](LICENSE).

The app is intended for learning and simulated trading. Third-party quotes, charts, order book data, and reference data are subject to their providers’ terms. Confirm usage and redistribution permissions before releasing or hosting market data. [HKEX market data licensing](https://www.hkex.com.hk/Global/Exchange/FAQ/Market-Data?sc_lang=en) · [Yahoo terms of service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)
