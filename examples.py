#!/usr/bin/env python3
"""Examples for every method in the moonpay-py SDK.

Run individual examples:
    python examples.py balances
    python examples.py search
    python examples.py get_token
    python examples.py check
    python examples.py trending
    python examples.py swap
    python examples.py bridge
    python examples.py transfer
    python examples.py activity
    python examples.py prediction_trending
    python examples.py prediction_search
    python examples.py deposit

Or run all read-only examples:
    python examples.py all
"""

from __future__ import annotations

import sys

from moonpay import MoonPay, MoonPayError

# Well-known token addresses on Solana
SOL = "So11111111111111111111111111111111111111112"
USDC = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"


def example_balances(mp: MoonPay) -> None:
    """List wallet balances."""
    print("=== Balances (wallet=main, chain=solana) ===\n")
    balances = mp.balances(wallet="main", chain="solana")
    for b in balances:
        print(f"  {b.symbol:>10}  {b.balance.amount:>14.6f}  (${b.balance.value:,.2f})")
    print()


def example_search(mp: MoonPay) -> None:
    """Search for tokens."""
    print("=== Token Search: 'SOL' on Solana ===\n")
    tokens = mp.search_token("SOL", chain="solana", limit=3)
    for t in tokens:
        price = t.market_data.price if t.market_data else "N/A"
        print(f"  {t.symbol:>10}  {t.name:<25}  price={price}")
    print()


def example_get_token(mp: MoonPay) -> None:
    """Get detailed token info."""
    print(f"=== Token Details: SOL ===\n")
    token = mp.get_token(SOL, chain="solana")
    print(f"  Name:       {token.name}")
    print(f"  Symbol:     {token.symbol}")
    print(f"  Address:    {token.address}")
    if token.market_data:
        md = token.market_data
        print(f"  Price:      ${md.price:,.6f}")
        print(f"  Market Cap: ${md.market_cap:,.0f}" if md.market_cap else "")
        print(f"  Liquidity:  ${md.liquidity:,.0f}" if md.liquidity else "")
        if md.volume:
            print(f"  Vol (24h):  ${md.volume.h24:,.0f}" if md.volume.h24 else "")
    print()


def example_check(mp: MoonPay) -> None:
    """Check a token for safety risks."""
    print(f"=== Safety Check: SOL ===\n")
    report = mp.check_token(SOL, chain="solana")
    print(f"  Token:   {report.token.symbol} ({report.token.name})")
    if report.liquidity:
        print(f"  Liquidity total:  ${report.liquidity.total:,.0f}" if report.liquidity.total else "")
        print(f"  Liquidity locked: ${report.liquidity.locked:,.0f}" if report.liquidity.locked else "")
    print(f"  Top-10 holders:   {report.top10_holder_percent}")
    print(f"  Risks:            {report.risks or 'None'}")
    print(f"  Community notes:  {report.community_notes or 'None'}")
    print()


def example_trending(mp: MoonPay) -> None:
    """Get trending tokens."""
    print("=== Trending Tokens (Solana) ===\n")
    tokens = mp.trending(chain="solana", limit=5)
    for t in tokens:
        price = f"${t.market_data.price:,.6f}" if t.market_data and t.market_data.price else "N/A"
        vol = f"${t.market_data.volume.h24:,.0f}" if t.market_data and t.market_data.volume and t.market_data.volume.h24 else "N/A"
        print(f"  {t.symbol:>12}  price={price:<16}  vol_24h={vol}")
    print()


def example_swap(mp: MoonPay) -> None:
    """Swap tokens (CAUTION: this executes a real swap)."""
    print("=== Swap: 0.01 SOL -> USDC on Solana ===\n")
    result = mp.swap(
        wallet="main",
        chain="solana",
        from_token=SOL,
        to_token=USDC,
        amount=0.01,
    )
    print(f"  Transaction ID: {result.transaction_id}")
    print(f"  Status:         {result.status}")
    print()


def example_bridge(mp: MoonPay) -> None:
    """Bridge tokens (CAUTION: this executes a real bridge)."""
    print("=== Bridge: 1 USDC Solana -> Ethereum ===\n")
    ETH_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
    result = mp.bridge(
        wallet="main",
        from_chain="solana",
        to_chain="ethereum",
        from_token=USDC,
        to_token=ETH_USDC,
        amount=1.0,
    )
    print(f"  Transaction ID: {result.transaction_id}")
    print(f"  Status:         {result.status}")
    print()


def example_transfer(mp: MoonPay) -> None:
    """Transfer tokens (CAUTION: this executes a real transfer)."""
    print("=== Transfer: 0.01 USDC to funded-sol ===\n")
    result = mp.transfer(
        wallet="main",
        chain="solana",
        to="funded-sol",
        token=USDC,
        amount=0.01,
    )
    print(f"  Transaction ID: {result.transaction_id}")
    print(f"  Status:         {result.status}")
    print()


def example_activity(mp: MoonPay) -> None:
    """List wallet activity."""
    print("=== Wallet Activity ===\n")
    # First get the wallet address from balances
    activities = mp.activity(
        address="main",
        chain="solana",
        limit=5,
    )
    for a in activities:
        print(f"  {a.event_type or 'unknown':>12}  {a.timestamp or ''}")
    print()


def example_prediction_trending(mp: MoonPay) -> None:
    """Get trending prediction markets."""
    print("=== Trending Prediction Markets ===\n")
    markets = mp.prediction_markets.trending(limit=5)
    for m in markets:
        vol_str = f"${m.volume_24hr:,.0f}" if m.volume_24hr else "N/A"
        print(f"  {m.title[:60]:<60}  vol_24h={vol_str}")
    print()


def example_prediction_search(mp: MoonPay) -> None:
    """Search prediction markets."""
    print("=== Prediction Market Search: 'bitcoin' ===\n")
    markets = mp.prediction_markets.search("bitcoin", limit=3)
    for m in markets:
        print(f"  {m.title}")
        for sub in m.markets[:2]:
            prices = ", ".join(
                f"{o}={p}" for o, p in zip(sub.outcomes, sub.outcome_prices)
            )
            print(f"    -> {sub.question[:50]}  [{prices}]")
    print()


def example_deposit(mp: MoonPay) -> None:
    """Create a deposit link (CAUTION: creates a real deposit link)."""
    print("=== Create Deposit Link ===\n")
    deposit = mp.deposits.create(
        name="SDK Test Deposit",
        wallet="main",
        token="USDC",
        chain="solana",
    )
    print(f"  Deposit ID: {deposit.id}")
    print(f"  Name:       {deposit.name}")
    print(f"  Status:     {deposit.status}")
    print(f"  Addresses:  {deposit.addresses}")
    print()


# Map of example names to functions
EXAMPLES: dict[str, callable] = {
    "balances": example_balances,
    "search": example_search,
    "get_token": example_get_token,
    "check": example_check,
    "trending": example_trending,
    "swap": example_swap,
    "bridge": example_bridge,
    "transfer": example_transfer,
    "activity": example_activity,
    "prediction_trending": example_prediction_trending,
    "prediction_search": example_prediction_search,
    "deposit": example_deposit,
}

# Read-only examples that are safe to run without spending funds
SAFE_EXAMPLES = [
    "balances", "search", "get_token", "check", "trending",
    "activity", "prediction_trending", "prediction_search",
]


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)

    name = sys.argv[1]
    mp = MoonPay()

    if name == "all":
        for ex_name in SAFE_EXAMPLES:
            try:
                EXAMPLES[ex_name](mp)
            except MoonPayError as e:
                print(f"  [ERROR] {e}\n")
    elif name in EXAMPLES:
        try:
            EXAMPLES[name](mp)
        except MoonPayError as e:
            print(f"  [ERROR] {e}")
            sys.exit(1)
    else:
        print(f"Unknown example: {name}")
        print(f"Available: {', '.join(EXAMPLES)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
