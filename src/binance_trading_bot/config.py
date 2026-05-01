"""Configuration helpers for the trading bot."""

from __future__ import annotations

import os
from dataclasses import dataclass


TESTNET_BASE_URL = "https://testnet.binancefuture.com"


@dataclass(frozen=True)
class BinanceConfig:
    """Runtime configuration for Binance Futures API client."""

    api_key: str
    api_secret: str
    base_url: str = TESTNET_BASE_URL
    timeout_seconds: int = 15


def load_config() -> BinanceConfig:
    """Load config from environment variables."""
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

    if not api_key or not api_secret:
        raise ValueError(
            "Missing credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET."
        )

    return BinanceConfig(api_key=api_key, api_secret=api_secret)
