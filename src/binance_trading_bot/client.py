"""Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from urllib.parse import urlencode

import requests
from requests import Response
from requests.exceptions import RequestException

from .config import BinanceConfig

logger = logging.getLogger(__name__)


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error."""


@dataclass(frozen=True)
class OrderRequest:
    """Validated order payload."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None


class BinanceFuturesClient:
    """Small client for Binance USDT-M Futures Testnet."""

    def __init__(self, config: BinanceConfig):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": config.api_key})

    def _sign_query(self, query_string: str) -> str:
        signature = hmac.new(
            self.config.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _post(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.config.base_url}{endpoint}"
        query_string = urlencode(params, doseq=True)
        signature = self._sign_query(query_string)
        signed_params = {**params, "signature": signature}

        logger.info("API Request | POST %s | params=%s", endpoint, params)
        try:
            response: Response = self.session.post(
                url, params=signed_params, timeout=self.config.timeout_seconds
            )
        except RequestException as exc:
            logger.exception("Network error while calling Binance API")
            raise BinanceAPIError(f"Network error: {exc}") from exc

        logger.info(
            "API Response | status=%s | body=%s",
            response.status_code,
            response.text,
        )
        return self._handle_response(response)

    @staticmethod
    def _handle_response(response: Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            raise BinanceAPIError(
                f"Invalid JSON response from Binance: {response.text}"
            ) from exc

        if response.status_code >= 400:
            code = payload.get("code", "unknown")
            message = payload.get("msg", "unknown error")
            raise BinanceAPIError(f"Binance API error {code}: {message}")

        return payload

    def place_order(self, request: OrderRequest) -> dict[str, Any]:
        """Place market/limit order on Binance Futures Testnet."""
        params: dict[str, Any] = {
            "symbol": request.symbol,
            "side": request.side,
            "type": request.order_type,
            "quantity": str(request.quantity),
            "timestamp": int(time.time() * 1000),
            "recvWindow": 5000,
        }

        if request.order_type == "LIMIT":
            params["price"] = str(request.price)
            params["timeInForce"] = "GTC"

        return self._post("/fapi/v1/order", params)
