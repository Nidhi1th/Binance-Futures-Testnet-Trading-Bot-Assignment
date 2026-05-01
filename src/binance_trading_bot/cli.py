"""Command-line interface for placing Futures testnet orders."""

from __future__ import annotations

import argparse
import logging
import sys
from decimal import Decimal, InvalidOperation
from typing import Any

from .client import BinanceAPIError, BinanceFuturesClient, OrderRequest
from .config import load_config
from .logging_setup import setup_logging

logger = logging.getLogger(__name__)

VALID_SIDES = {"BUY", "SELL"}
VALID_TYPES = {"MARKET", "LIMIT"}


def positive_decimal(value: str) -> Decimal:
    """Argparse type validator for positive decimals."""
    try:
        decimal_value = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError(f"Invalid decimal value: {value}") from exc

    if decimal_value <= 0:
        raise argparse.ArgumentTypeError("Value must be > 0")
    return decimal_value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT order on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g., BTCUSDT")
    parser.add_argument(
        "--side",
        required=True,
        type=str.upper,
        choices=sorted(VALID_SIDES),
        help="Order side",
    )
    parser.add_argument(
        "--type",
        required=True,
        type=str.upper,
        choices=sorted(VALID_TYPES),
        help="Order type",
    )
    parser.add_argument(
        "--quantity", required=True, type=positive_decimal, help="Order quantity"
    )
    parser.add_argument(
        "--price",
        type=positive_decimal,
        default=None,
        help="Limit price (required when --type LIMIT)",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to output log file",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Simulate order without API call (for demo/log generation).",
    )
    return parser


def validate_args(args: argparse.Namespace) -> None:
    if args.type == "LIMIT" and args.price is None:
        raise ValueError("--price is required when --type LIMIT")
    if args.type == "MARKET" and args.price is not None:
        raise ValueError("--price must not be provided for MARKET orders")


def print_summary(request: OrderRequest) -> None:
    print("\nOrder Request Summary")
    print("-" * 22)
    print(f"Symbol    : {request.symbol}")
    print(f"Side      : {request.side}")
    print(f"Type      : {request.order_type}")
    print(f"Quantity  : {request.quantity}")
    if request.price is not None:
        print(f"Price     : {request.price}")


def print_response(payload: dict[str, Any]) -> None:
    print("\nOrder Response")
    print("-" * 14)
    print(f"orderId      : {payload.get('orderId')}")
    print(f"status       : {payload.get('status')}")
    print(f"executedQty  : {payload.get('executedQty')}")
    avg_price = payload.get("avgPrice")
    if avg_price is not None:
        print(f"avgPrice     : {avg_price}")


def simulate_payload(request: OrderRequest) -> dict[str, Any]:
    return {
        "orderId": 999999999,
        "symbol": request.symbol,
        "status": "NEW" if request.order_type == "LIMIT" else "FILLED",
        "executedQty": "0" if request.order_type == "LIMIT" else str(request.quantity),
        "avgPrice": str(request.price or Decimal("0")),
    }


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    setup_logging(args.log_file)

    try:
        validate_args(args)
        order_request = OrderRequest(
            symbol=args.symbol.upper(),
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
        )
        print_summary(order_request)

        if args.simulate:
            payload = simulate_payload(order_request)
            logging.info("Simulated order response | %s", payload)
        else:
            config = load_config()
            client = BinanceFuturesClient(config)
            payload = client.place_order(order_request)

        print_response(payload)
        print("\nOrder placement successful.")
        return 0
    except ValueError as exc:
        logger.error("Input validation error: %s", exc)
        print(f"\nError: {exc}")
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"\nOrder placement failed: {exc}")
        return 1
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Unexpected failure")
        print(f"\nUnexpected error: {exc}")
        return 1


def main() -> None:
    sys.exit(run())
