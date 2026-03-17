# moonpay-py

A Pythonic wrapper around the [MoonPay CLI](https://www.moonpay.com/) (`mp`). Call any MoonPay CLI command from Python scripts and notebooks with typed dataclass results -- no external dependencies beyond the standard library.

## Prerequisites

- Python 3.10+
- MoonPay CLI installed and authenticated (`npm i -g @moonpay/cli && mp login`)

## Install

```bash
pip install -e .
```

## Quick Start

```python
from moonpay import MoonPay

mp = MoonPay()

# Check your balances
for b in mp.balances(wallet="main", chain="solana"):
    print(f"{b.symbol}: {b.balance.amount} (${b.balance.value:.2f})")

# Search for tokens
tokens = mp.search_token("SOL", chain="solana")
print(tokens[0].market_data.price)

# Get detailed token info
token = mp.get_token("So11111111111111111111111111111111111111112", chain="solana")
print(f"{token.symbol} market cap: ${token.market_data.market_cap:,.0f}")

# Check token safety
report = mp.check_token("So11111111111111111111111111111111111111112", chain="solana")
print(f"Risks: {report.risks}")

# Trending tokens
for t in mp.trending(chain="solana", limit=5):
    print(f"{t.symbol}: ${t.market_data.price:.6f}")

# Swap tokens
result = mp.swap(wallet="main", chain="solana",
                 from_token="So11111111111111111111111111111111111111112",
                 to_token="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                 amount=0.1)

# Bridge tokens
result = mp.bridge(wallet="main", from_chain="solana", to_chain="ethereum",
                   from_token="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                   to_token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
                   amount=10.0)

# Transfer tokens
result = mp.transfer(wallet="main", chain="solana",
                     to="funded-sol",
                     token="EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
                     amount=1.0)

# Wallet activity
for a in mp.activity(address="main", chain="solana"):
    print(f"{a.event_type} at {a.timestamp}")

# Prediction markets
for m in mp.prediction_markets.trending(limit=5):
    print(f"{m.title} (${m.volume_24hr:,.0f} 24h vol)")

markets = mp.prediction_markets.search("bitcoin")
print(markets[0].title)

# Create deposit links
deposit = mp.deposits.create(name="Treasury", wallet="main",
                              token="USDC", chain="solana")
print(deposit.addresses)
```

## API Reference

### `MoonPay(cli_path=None)`

Create a client. Automatically finds the `mp` binary on your PATH, or pass an explicit path.

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `balances(wallet, chain)` | `list[Balance]` | Token balances in a wallet |
| `search_token(query, chain, limit)` | `list[Token]` | Search tokens by name/symbol |
| `get_token(address, chain)` | `Token` | Detailed token info with market data |
| `check_token(address, chain)` | `SafetyReport` | Safety risks, holder concentration, liquidity |
| `trending(chain, limit, page)` | `list[Token]` | Currently trending tokens |
| `swap(wallet, chain, from_token, to_token, amount)` | `SwapResult` | Swap tokens on-chain |
| `bridge(wallet, from_chain, to_chain, from_token, to_token, amount)` | `BridgeResult` | Bridge tokens cross-chain |
| `transfer(wallet, chain, to, token, amount)` | `TransferResult` | Transfer tokens |
| `activity(address, chain, limit)` | `list[Activity]` | Recent wallet activity |
| `prediction_markets.trending(provider, limit)` | `list[Market]` | Trending prediction markets |
| `prediction_markets.search(query, provider, limit, page)` | `list[Market]` | Search prediction markets |
| `deposits.create(name, wallet, token, chain)` | `Deposit` | Create a deposit link |

### Error Handling

All errors raise `MoonPayError` with the CLI's error message:

```python
from moonpay import MoonPay, MoonPayError

mp = MoonPay()
try:
    mp.swap(wallet="main", chain="solana", from_token="...", to_token="...", amount=1000000)
except MoonPayError as e:
    print(f"Swap failed: {e}")
```

## Examples

```bash
# Run a single example
python examples.py balances
python examples.py trending

# Run all read-only examples
python examples.py all
```

## Models

All return types are Python dataclasses with full type hints:

- `Token` -- address, name, symbol, chain, decimals, image, market_data
- `MarketData` -- price, market_cap, liquidity, volume, trades (all with timeframe breakdowns)
- `Balance` -- token info + balance amount/value/price
- `SafetyReport` -- token, holder concentration, liquidity, risks, community notes
- `SwapResult` / `BridgeResult` / `TransferResult` -- transaction ID, status, raw data
- `Activity` -- event type, timestamp, raw data
- `Market` -- prediction market event with sub-markets, outcomes, and prices
- `Deposit` -- deposit link with multi-chain addresses
