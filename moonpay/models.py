"""Data models for the MoonPay Python SDK."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Token & Market Data
# ---------------------------------------------------------------------------

@dataclass
class TimeframeStat:
    """A value bucketed by timeframe (5m, 1h, 4h, 12h, 24h)."""
    m5: Optional[float] = None
    h1: Optional[float] = None
    h4: Optional[float] = None
    h12: Optional[float] = None
    h24: Optional[float] = None

    @classmethod
    def from_dict(cls, d: Optional[dict[str, Any]]) -> Optional["TimeframeStat"]:
        if not d:
            return None
        return cls(
            m5=d.get("5m"),
            h1=d.get("1h"),
            h4=d.get("4h"),
            h12=d.get("12h"),
            h24=d.get("24h"),
        )


@dataclass
class MarketData:
    """On-chain market data for a token."""
    liquidity: Optional[float] = None
    market_cap: Optional[float] = None
    price: Optional[float] = None
    price_change_percent: Optional[TimeframeStat] = None
    volume: Optional[TimeframeStat] = None
    volume_change_percent: Optional[TimeframeStat] = None
    trades: Optional[TimeframeStat] = None
    buys: Optional[TimeframeStat] = None
    sells: Optional[TimeframeStat] = None
    unique_wallets: Optional[TimeframeStat] = None

    @classmethod
    def from_dict(cls, d: Optional[dict[str, Any]]) -> Optional["MarketData"]:
        if not d:
            return None
        return cls(
            liquidity=d.get("liquidity"),
            market_cap=d.get("marketCap"),
            price=d.get("price"),
            price_change_percent=TimeframeStat.from_dict(d.get("priceChangePercent")),
            volume=TimeframeStat.from_dict(d.get("volume")),
            volume_change_percent=TimeframeStat.from_dict(d.get("volumeChangePercent")),
            trades=TimeframeStat.from_dict(d.get("trades")),
            buys=TimeframeStat.from_dict(d.get("buys")),
            sells=TimeframeStat.from_dict(d.get("sells")),
            unique_wallets=TimeframeStat.from_dict(d.get("uniqueWallets")),
        )


@dataclass
class Token:
    """A token with optional market data."""
    address: str
    name: str
    symbol: str
    chain: str
    decimals: Optional[int] = None
    image: Optional[str] = None
    market_data: Optional[MarketData] = None

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Token":
        return cls(
            address=d["address"],
            name=d.get("name", ""),
            symbol=d.get("symbol", ""),
            chain=d.get("chain", ""),
            decimals=d.get("decimals"),
            image=d.get("image"),
            market_data=MarketData.from_dict(d.get("marketData")),
        )


# ---------------------------------------------------------------------------
# Balance
# ---------------------------------------------------------------------------

@dataclass
class BalanceInfo:
    amount: float
    value: float
    price: float

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "BalanceInfo":
        return cls(
            amount=d.get("amount", 0),
            value=d.get("value", 0),
            price=d.get("price", 0),
        )


@dataclass
class Balance:
    """A token balance in a wallet."""
    address: str
    name: str
    symbol: str
    chain: str
    decimals: int
    image: Optional[str]
    balance: BalanceInfo

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Balance":
        return cls(
            address=d["address"],
            name=d.get("name", ""),
            symbol=d.get("symbol", ""),
            chain=d.get("chain", ""),
            decimals=d.get("decimals", 0),
            image=d.get("image"),
            balance=BalanceInfo.from_dict(d.get("balance", {})),
        )


# ---------------------------------------------------------------------------
# Safety / Token Check
# ---------------------------------------------------------------------------

@dataclass
class LiquidityInfo:
    total: Optional[float] = None
    locked: Optional[float] = None

    @classmethod
    def from_dict(cls, d: Optional[dict[str, Any]]) -> Optional["LiquidityInfo"]:
        if not d:
            return None
        return cls(total=d.get("total"), locked=d.get("locked"))


@dataclass
class SafetyReport:
    """Result of a token safety check."""
    token: Token
    top10_holder_percent: Optional[float] = None
    liquidity: Optional[LiquidityInfo] = None
    community_notes: list[str] = field(default_factory=list)
    risks: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "SafetyReport":
        token_data = d.get("token", {})
        token = Token(
            address=token_data.get("address", ""),
            name=token_data.get("name", ""),
            symbol=token_data.get("symbol", ""),
            chain=token_data.get("chain", ""),
        )
        hc = d.get("holderConcentration", {})
        return cls(
            token=token,
            top10_holder_percent=hc.get("top10Percent"),
            liquidity=LiquidityInfo.from_dict(d.get("liquidity")),
            community_notes=d.get("communityNotes", []),
            risks=d.get("risks", []),
        )


# ---------------------------------------------------------------------------
# Transaction Results
# ---------------------------------------------------------------------------

@dataclass
class SwapResult:
    """Result of a token swap."""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def transaction_id(self) -> Optional[str]:
        return self.raw.get("transactionId") or self.raw.get("id")

    @property
    def status(self) -> Optional[str]:
        return self.raw.get("status")

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "SwapResult":
        return cls(raw=d)


@dataclass
class BridgeResult:
    """Result of a token bridge."""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def transaction_id(self) -> Optional[str]:
        return self.raw.get("transactionId") or self.raw.get("id")

    @property
    def status(self) -> Optional[str]:
        return self.raw.get("status")

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "BridgeResult":
        return cls(raw=d)


@dataclass
class TransferResult:
    """Result of a token transfer."""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def transaction_id(self) -> Optional[str]:
        return self.raw.get("transactionId") or self.raw.get("id")

    @property
    def status(self) -> Optional[str]:
        return self.raw.get("status")

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "TransferResult":
        return cls(raw=d)


# ---------------------------------------------------------------------------
# Activity
# ---------------------------------------------------------------------------

@dataclass
class Activity:
    """A wallet activity event (swap, transfer, mint, burn, etc.)."""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def event_type(self) -> Optional[str]:
        return self.raw.get("type") or self.raw.get("eventType")

    @property
    def timestamp(self) -> Optional[str]:
        return self.raw.get("timestamp") or self.raw.get("blockTimestamp")

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Activity":
        return cls(raw=d)


# ---------------------------------------------------------------------------
# Prediction Markets
# ---------------------------------------------------------------------------

@dataclass
class MarketOutcome:
    outcome: str
    price: float
    token_id: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "MarketOutcome":
        return cls(
            outcome=d.get("outcome", ""),
            price=d.get("price", 0),
            token_id=d.get("tokenId"),
        )


@dataclass
class MarketInfo:
    """A single prediction market within an event."""
    id: str
    question: str
    outcomes: list[str] = field(default_factory=list)
    outcome_prices: list[float] = field(default_factory=list)
    outcome_tokens: list[MarketOutcome] = field(default_factory=list)
    volume: Optional[float] = None
    volume_24hr: Optional[float] = None
    liquidity: Optional[float] = None
    last_trade_price: Optional[float] = None
    best_bid: Optional[float] = None
    best_ask: Optional[float] = None
    status: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "MarketInfo":
        return cls(
            id=d.get("id", ""),
            question=d.get("question", ""),
            outcomes=d.get("outcomes", []),
            outcome_prices=d.get("outcomePrices", []),
            outcome_tokens=[MarketOutcome.from_dict(t) for t in d.get("outcomeTokens", [])],
            volume=d.get("volume"),
            volume_24hr=d.get("volume24hr"),
            liquidity=d.get("liquidity"),
            last_trade_price=d.get("lastTradePrice"),
            best_bid=d.get("bestBid"),
            best_ask=d.get("bestAsk"),
            status=d.get("status"),
        )


@dataclass
class Market:
    """A prediction market event (may contain multiple sub-markets)."""
    id: str
    title: str
    slug: Optional[str] = None
    description: Optional[str] = None
    image: Optional[str] = None
    volume: Optional[float] = None
    volume_24hr: Optional[float] = None
    liquidity: Optional[float] = None
    active: bool = True
    closed: bool = False
    markets: list[MarketInfo] = field(default_factory=list)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Market":
        return cls(
            id=d.get("id", ""),
            title=d.get("title", ""),
            slug=d.get("slug"),
            description=d.get("description"),
            image=d.get("image"),
            volume=d.get("volume"),
            volume_24hr=d.get("volume24hr"),
            liquidity=d.get("liquidity"),
            active=d.get("active", True),
            closed=d.get("closed", False),
            markets=[MarketInfo.from_dict(m) for m in d.get("markets", [])],
        )


# ---------------------------------------------------------------------------
# Deposits
# ---------------------------------------------------------------------------

@dataclass
class Deposit:
    """A deposit link."""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def id(self) -> Optional[str]:
        return self.raw.get("id")

    @property
    def name(self) -> Optional[str]:
        return self.raw.get("name")

    @property
    def status(self) -> Optional[str]:
        return self.raw.get("status")

    @property
    def addresses(self) -> dict[str, str]:
        return self.raw.get("addresses", {})

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Deposit":
        return cls(raw=d)
