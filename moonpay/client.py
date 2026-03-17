"""MoonPay Python SDK — a Pythonic wrapper around the MoonPay CLI (`mp`)."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any, Optional

from .models import (
    Activity,
    Balance,
    BridgeResult,
    Deposit,
    Market,
    SafetyReport,
    SwapResult,
    Token,
    TransferResult,
)


class MoonPayError(Exception):
    """Raised when the MoonPay CLI returns an error."""

    def __init__(self, message: str, returncode: int = 1, stderr: str = ""):
        self.returncode = returncode
        self.stderr = stderr
        super().__init__(message)


class _PredictionMarkets:
    """Namespace for prediction-market commands."""

    def __init__(self, run: Any) -> None:
        self._run = run

    def trending(
        self,
        provider: str = "polymarket",
        limit: int = 20,
        page: int = 1,
    ) -> list[Market]:
        """Get trending prediction markets sorted by 24h volume."""
        data = self._run(
            "prediction-market",
            "market",
            "trending",
            "list",
            "--provider", provider,
            "--limit", str(limit),
            "--page", str(page),
        )
        return [Market.from_dict(item) for item in data.get("items", data if isinstance(data, list) else [])]

    def search(
        self,
        query: str,
        provider: str = "polymarket",
        limit: int = 10,
        page: int = 1,
    ) -> list[Market]:
        """Search prediction markets by query string."""
        data = self._run(
            "prediction-market",
            "market",
            "search",
            "--provider", provider,
            "--query", query,
            "--limit", str(limit),
            "--page", str(page),
        )
        return [Market.from_dict(item) for item in data.get("items", data if isinstance(data, list) else [])]


class _Deposits:
    """Namespace for deposit commands."""

    def __init__(self, run: Any) -> None:
        self._run = run

    def create(
        self,
        name: str,
        wallet: str,
        token: str,
        chain: str,
    ) -> Deposit:
        """Create a new deposit link with multi-chain deposit addresses."""
        data = self._run(
            "deposit",
            "create",
            "--name", name,
            "--wallet", wallet,
            "--token", token,
            "--chain", chain,
        )
        return Deposit.from_dict(data)


class MoonPay:
    """Python client that wraps the MoonPay CLI.

    All methods call ``mp`` (the MoonPay CLI) as a subprocess with the
    ``--json`` flag, parse the JSON output, and return typed dataclass
    objects.

    Parameters
    ----------
    cli_path:
        Explicit path to the ``mp`` binary.  When *None*, the binary is
        resolved via ``shutil.which("mp")``.

    Example
    -------
    >>> from moonpay import MoonPay
    >>> mp = MoonPay()
    >>> balances = mp.balances(wallet="main", chain="solana")
    >>> for b in balances:
    ...     print(f"{b.symbol}: {b.balance.amount}")
    """

    def __init__(self, cli_path: Optional[str] = None) -> None:
        self._cli = cli_path or shutil.which("mp") or shutil.which("moonpay")
        if not self._cli:
            raise MoonPayError(
                "MoonPay CLI not found. Install it with: npm i -g @moonpay/cli"
            )
        self.prediction_markets = _PredictionMarkets(self._run)
        self.deposits = _Deposits(self._run)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run(self, *args: str) -> Any:
        """Execute the CLI with ``--json`` and return parsed JSON."""
        cmd = [self._cli, *args, "--json"]
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )
        except FileNotFoundError:
            raise MoonPayError(f"CLI binary not found at {self._cli}")
        except subprocess.TimeoutExpired:
            raise MoonPayError("CLI command timed out after 120 seconds")

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        if result.returncode != 0:
            # Try to extract a useful message from stderr or stdout
            msg = stderr or stdout or f"CLI exited with code {result.returncode}"
            raise MoonPayError(msg, returncode=result.returncode, stderr=stderr)

        if not stdout:
            return {}

        # The CLI sometimes appends non-JSON lines (e.g. update notices).
        # Find the JSON object/array boundaries.
        json_str = _extract_json(stdout)
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as exc:
            raise MoonPayError(f"Failed to parse CLI JSON output: {exc}")

    # ------------------------------------------------------------------
    # Token balances
    # ------------------------------------------------------------------

    def balances(self, wallet: str = "main", chain: str = "solana") -> list[Balance]:
        """List all token balances in a wallet.

        Parameters
        ----------
        wallet:
            Local wallet name (e.g. ``"main"``).
        chain:
            Blockchain network (e.g. ``"solana"``, ``"ethereum"``).
        """
        data = self._run("token", "balance", "list", "--wallet", wallet, "--chain", chain)
        items = data.get("items", data if isinstance(data, list) else [])
        return [Balance.from_dict(item) for item in items]

    # ------------------------------------------------------------------
    # Token search / retrieve / trending
    # ------------------------------------------------------------------

    def search_token(
        self,
        query: str,
        chain: str = "solana",
        limit: int = 5,
    ) -> list[Token]:
        """Search for tokens by name, symbol, or address.

        Parameters
        ----------
        query:
            Search term (e.g. ``"SOL"``, ``"Bitcoin"``).
        chain:
            Blockchain to search on.
        limit:
            Maximum number of results.
        """
        data = self._run(
            "token", "search",
            "--query", query,
            "--chain", chain,
            "--limit", str(limit),
        )
        items = data.get("items", data if isinstance(data, list) else [])
        return [Token.from_dict(item) for item in items]

    def get_token(self, address: str, chain: str = "solana") -> Token:
        """Get detailed token information including market data.

        Parameters
        ----------
        address:
            Token contract address.
        chain:
            Blockchain network.
        """
        data = self._run("token", "retrieve", "--token", address, "--chain", chain)
        # The CLI may return the token directly or wrapped in an object
        if "address" in data:
            return Token.from_dict(data)
        # If wrapped in { token: { ... }, marketData: { ... } } flatten it
        token_data = data.get("token", data)
        if "marketData" not in token_data and "marketData" in data:
            token_data["marketData"] = data["marketData"]
        return Token.from_dict(token_data)

    def check_token(self, address: str, chain: str = "solana") -> SafetyReport:
        """Check a token for safety risks.

        Returns holder concentration, liquidity info, community warnings,
        and risk flags.

        Parameters
        ----------
        address:
            Token contract address.
        chain:
            Blockchain network.
        """
        data = self._run("token", "check", "--token", address, "--chain", chain)
        return SafetyReport.from_dict(data)

    def trending(
        self,
        chain: str = "solana",
        limit: int = 10,
        page: int = 1,
    ) -> list[Token]:
        """Get currently trending tokens on a blockchain.

        Parameters
        ----------
        chain:
            Blockchain network.
        limit:
            Number of results per page.
        page:
            Page number (starts at 1).
        """
        data = self._run(
            "token", "trending", "list",
            "--chain", chain,
            "--limit", str(limit),
            "--page", str(page),
        )
        items = data.get("items", data if isinstance(data, list) else [])
        return [Token.from_dict(item) for item in items]

    # ------------------------------------------------------------------
    # Swap / Bridge / Transfer
    # ------------------------------------------------------------------

    def swap(
        self,
        wallet: str,
        chain: str,
        from_token: str,
        to_token: str,
        amount: float,
    ) -> SwapResult:
        """Swap tokens on the same chain.

        Parameters
        ----------
        wallet:
            Local wallet name to sign with.
        chain:
            Chain to swap on.
        from_token:
            Input token address (selling).
        to_token:
            Output token address (buying).
        amount:
            Amount to sell.
        """
        data = self._run(
            "token", "swap",
            "--wallet", wallet,
            "--chain", chain,
            "--from-token", from_token,
            "--to-token", to_token,
            "--from-amount", str(amount),
        )
        return SwapResult.from_dict(data)

    def bridge(
        self,
        wallet: str,
        from_chain: str,
        to_chain: str,
        from_token: str,
        to_token: str,
        amount: float,
        to_wallet: Optional[str] = None,
    ) -> BridgeResult:
        """Bridge tokens across chains.

        Parameters
        ----------
        wallet:
            Local wallet name to sign with.
        from_chain:
            Source chain.
        to_chain:
            Destination chain.
        from_token:
            Source token address.
        to_token:
            Destination token address.
        amount:
            Amount to send.
        to_wallet:
            Destination wallet name or address (defaults to source wallet).
        """
        cmd = [
            "token", "bridge",
            "--from-wallet", wallet,
            "--from-chain", from_chain,
            "--to-chain", to_chain,
            "--from-token", from_token,
            "--to-token", to_token,
            "--from-amount", str(amount),
        ]
        if to_wallet:
            cmd.extend(["--to-wallet", to_wallet])
        data = self._run(*cmd)
        return BridgeResult.from_dict(data)

    def transfer(
        self,
        wallet: str,
        chain: str,
        to: str,
        token: str,
        amount: float,
    ) -> TransferResult:
        """Transfer tokens to another wallet on the same chain.

        Parameters
        ----------
        wallet:
            Local wallet name to sign with.
        chain:
            Chain to transfer on.
        to:
            Recipient wallet name or address.
        token:
            Token address to transfer.
        amount:
            Amount to transfer.
        """
        data = self._run(
            "token", "transfer",
            "--wallet", wallet,
            "--chain", chain,
            "--to", to,
            "--token", token,
            "--amount", str(amount),
        )
        return TransferResult.from_dict(data)

    # ------------------------------------------------------------------
    # Wallet activity
    # ------------------------------------------------------------------

    def activity(
        self,
        address: str,
        chain: str = "solana",
        limit: int = 20,
    ) -> list[Activity]:
        """List recent wallet activity (swaps, transfers, mints, burns).

        Parameters
        ----------
        address:
            Wallet address.
        chain:
            Chain to query.
        limit:
            Number of events to return.
        """
        data = self._run(
            "wallet", "activity", "list",
            "--wallet", address,
            "--chain", chain,
            "--limit", str(limit),
        )
        items = data.get("items", data if isinstance(data, list) else [])
        return [Activity.from_dict(item) for item in items]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_json(text: str) -> str:
    """Extract the first top-level JSON object or array from *text*.

    The MoonPay CLI sometimes appends informational lines (e.g. update
    notices) after the JSON payload.  This function finds the outermost
    ``{...}`` or ``[...]`` and returns just that substring.
    """
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        start = text.find(start_char)
        if start == -1:
            continue
        depth = 0
        in_string = False
        escape = False
        for i in range(start, len(text)):
            ch = text[i]
            if escape:
                escape = False
                continue
            if ch == "\\":
                escape = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
    return text
