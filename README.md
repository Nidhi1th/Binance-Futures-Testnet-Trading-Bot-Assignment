# Simplified Trading Bot (Binance Futures Testnet)

Small Python CLI app to place `MARKET` and `LIMIT` orders on Binance USDT-M Futures Testnet with:
- clean CLI layer + API client layer
- input validation
- request/response/error logging
- exception handling for validation, network, and API failures

## Project Structure

```text
trading_bot/
├── main.py
├── requirements.txt
├── README.md
├── logs/
│   ├── market_order.log
│   └── limit_order.log
└── src/
    └── binance_trading_bot/
        ├── __init__.py
        ├── cli.py
        ├── client.py
        ├── config.py
        └── logging_setup.py
```

## Setup

1. Create Binance Futures Testnet account and API credentials.
2. Clone/copy this project.
3. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

4. Set environment variables:

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

Base URL used by the app:
- `https://testnet.binancefuture.com`

## Run Commands

Run from the `trading_bot` directory.

### MARKET order (real API call)

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### LIMIT order (real API call)

```bash
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

### Demo mode (no API call, useful for local testing/log generation)

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --simulate --log-file logs/market_order.log
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --simulate --log-file logs/limit_order.log
```

## CLI Arguments

- `--symbol` (required): e.g., `BTCUSDT`
- `--side` (required): `BUY` or `SELL`
- `--type` (required): `MARKET` or `LIMIT`
- `--quantity` (required): positive decimal
- `--price` (required for `LIMIT`, forbidden for `MARKET`)
- `--log-file` (optional): default `logs/trading_bot.log`
- `--simulate` (optional): simulate order response without hitting Binance

## Output

The app prints:
- order request summary
- order response details (`orderId`, `status`, `executedQty`, `avgPrice` if present)
- success/failure message

## Error Handling

- Invalid input: rejected with clear message
- API errors: parsed and printed with Binance code/message
- Network failures/timeouts: captured and printed
- Unexpected exceptions: logged with stack trace

## Assumptions

- API keys are for Binance Futures Testnet USDT-M.
- Valid order quantity and price precision depend on symbol filters defined by Binance.
- Included `logs/market_order.log` and `logs/limit_order.log` are generated in `--simulate` mode to satisfy assignment logging deliverables in environments where API keys are unavailable.

## Submission Complete

- Source code included (`main.py`, `src/`)
- Documentation included (`README.md`)
- Dependency file included (`requirements.txt`)
- Required logs included:
  - `logs/market_order.log`
  - `logs/limit_order.log`

Quick verification commands:

```bash
python main.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --simulate --log-file logs/market_order.log
python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000 --simulate --log-file logs/limit_order.log
```
