# Binance Futures Testnet Trading Bot

## Project Overview

A CLI-based trading bot for the **Binance Futures Testnet (USDT-M)** built with Python 3 and the [`python-binance`](https://github.com/sammchardy/python-binance) library.

The bot supports placing **MARKET** and **LIMIT** orders (both **BUY** and **SELL**) directly from the command line. It validates all user inputs, prints an order summary before execution, logs API activity to a file, and handles errors gracefully so the application never crashes unexpectedly.

---

## Project Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py
│   ├── client.py           # Binance Futures testnet client factory
│   ├── orders.py           # MARKET and LIMIT order placement
│   ├── validators.py       # Input validation with clear error messages
│   └── logging_config.py   # Logging configuration (file + console)
│
├── logs/
│   └── trading.log         # Log file (auto-created)
│
├── cli.py                  # CLI entry point (argparse)
├── config.py               # Loads .env and exposes config constants
├── .env.example            # Template for API credentials
├── requirements.txt        # Python dependencies
└── README.md
```

---

## Installation

### 1. Clone or download the project

Place the project files in your desired directory.

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
```

Activate it:

- **Linux / macOS:**
  ```bash
  source venv/bin/activate
  ```
- **Windows:**
  ```bash
  venv\Scripts\activate
  ```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `python-binance` — Binance API client library
- `python-dotenv` — Loads environment variables from `.env`

---

## Configuration

### Creating the `.env` file

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Open `.env` and fill in your testnet API credentials:
   ```
   API_KEY=your_actual_testnet_api_key
   API_SECRET=your_actual_testnet_api_secret
   ```

### Obtaining Binance Futures Testnet API Keys

1. Go to the **Binance Futures Testnet** page: [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in using your Binance account (the testnet is free and uses test funds).
3. Scroll to the bottom-left of the page and click **"API Key"**, or look for the **API Key** section.
4. Click **"Generate HMAC_SHA1 Key"** (or the equivalent generate button).
5. Copy the **API Key** and **Secret Key** that are displayed.
6. Paste them into your `.env` file as shown above.

> **Note:** Testnet API keys are separate from your main Binance account keys. They only work on the testnet endpoint and use simulated funds.

---

## Usage

### Command-Line Arguments

| Argument          | Short | Required | Description                                      |
|-------------------|-------|----------|--------------------------------------------------|
| `--symbol`        | `-s`  | Yes      | Trading pair symbol (e.g., `BTCUSDT`)            |
| `--side`          | `-d`  | Yes      | Order side: `BUY` or `SELL`                      |
| `--order-type`    | `-t`  | Yes      | Order type: `MARKET` or `LIMIT`                  |
| `--quantity`      | `-q`  | Yes      | Order quantity (must be greater than 0)          |
| `--price`         | `-p`  | LIMIT only | Limit price (must be greater than 0)           |

### Example Commands

**MARKET BUY** — Buy at the current market price:
```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001
```

**MARKET SELL** — Sell at the current market price:
```bash
python cli.py --symbol BTCUSDT --side SELL --order-type MARKET --quantity 0.001
```

**LIMIT BUY** — Buy at a specified limit price:
```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.001 --price 50000
```

**LIMIT SELL** — Sell at a specified limit price:
```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 60000
```

---

## Output

### Before placing an order

The bot prints an **order summary** showing all parameters for review:

```
==================================================
ORDER SUMMARY
==================================================
  Symbol:     BTCUSDT
  Side:       BUY
  Type:       LIMIT
  Quantity:   0.001
  Price:      50000
==================================================
```

### After execution

On success:
```
==================================================
ORDER RESULT
==================================================
  Status:        SUCCESS
  Order ID:      123456789
  Order Status:  NEW
  Executed Qty:  0
  Average Price: N/A
==================================================
```

On failure, a clear error message is printed (e.g., Binance API error, network error, etc.).

---

## Logging

All activity is logged to `logs/trading.log`. The log captures:

- **API requests** — parameters sent to Binance
- **API responses** — responses received from Binance
- **Validation errors** — failed input checks
- **Exceptions** — full tracebacks for debugging

Example log entry:
```
2025-01-15 10:30:45 - INFO - Trading Bot started
2025-01-15 10:30:45 - INFO - API Request: futures_create_order {'symbol': 'BTCUSDT', ...}
2025-01-15 10:30:46 - INFO - API Response: {'orderId': 123456789, ...}
2025-01-15 10:30:46 - INFO - Trading Bot finished
```

---

## Error Handling

The bot handles the following error types gracefully:

| Error Type                | Description                                              |
|---------------------------|----------------------------------------------------------|
| Invalid user input        | Caught by validators with clear messages                 |
| Binance API errors        | Insufficient balance, invalid symbol, rate limits, etc.  |
| Network errors            | Timeouts, connection failures, DNS issues                |
| Unexpected exceptions     | Catch-all ensures the app never crashes with a traceback |

---

## Assumptions

1. The user has access to the **Binance Futures Testnet** and can generate API keys.
2. The `.env` file is located in the project root directory.
3. Trading pairs are specified in uppercase (e.g., `BTCUSDT`, `ETHUSDT`).
4. **LIMIT orders** use `GTC` (Good Till Cancelled) time-in-force.
5. Quantities and prices respect Binance Futures **lot size filters** and **price filters** for the given symbol (the bot does not pre-validate these; Binance will reject orders that violate them).
6. The bot places **one order per invocation** — it is not a persistent trading loop.
7. The testnet provides simulated funds for testing purposes.
8. Python 3.8+ is installed on the system.
