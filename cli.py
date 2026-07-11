#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot - CLI Entry Point.

Accepts command-line arguments for placing MARKET and LIMIT orders
on the Binance Futures Testnet (USDT-M). Validates input, prints an
order summary before execution, and reports results after execution.

Usage examples:
    MARKET BUY:
        python cli.py -s BTCUSDT -d BUY -t MARKET -q 0.001
    MARKET SELL:
        python cli.py -s BTCUSDT -d SELL -t MARKET -q 0.001
    LIMIT BUY:
        python cli.py -s BTCUSDT -d BUY -t LIMIT -q 0.001 -p 50000
    LIMIT SELL:
        python cli.py -s BTCUSDT -d SELL -t LIMIT -q 0.001 -p 60000
"""

import argparse
import logging
import sys

# Third-party exception types for granular error handling
from binance.exceptions import (
    BinanceAPIException,
    BinanceRequestException,
)
from requests.exceptions import RequestException

from bot.client import create_client
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import validate_order_params

logger = logging.getLogger(__name__)


def parse_arguments():
    """
    Parse and return CLI arguments using argparse.

    Returns:
        argparse.Namespace: Parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  MARKET BUY:\n"
            "    python cli.py -s BTCUSDT -d BUY"
            " -t MARKET -q 0.001\n"
            "  MARKET SELL:\n"
            "    python cli.py -s BTCUSDT -d SELL"
            " -t MARKET -q 0.001\n"
            "  LIMIT BUY:\n"
            "    python cli.py -s BTCUSDT -d BUY"
            " -t LIMIT -q 0.001 -p 50000\n"
            "  LIMIT SELL:\n"
            "    python cli.py -s BTCUSDT -d SELL"
            " -t LIMIT -q 0.001 -p 60000\n"
        ),
    )

    parser.add_argument(
        "--symbol", "-s",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT)",
    )
    parser.add_argument(
        "--side", "-d",
        required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--order-type", "-t",
        required=True,
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity", "-q",
        required=True,
        help="Order quantity (must be greater than 0)",
    )
    parser.add_argument(
        "--price", "-p",
        required=False,
        default=None,
        help="Limit price (required for LIMIT, > 0)",
    )

    return parser.parse_args()


def print_order_summary(symbol, side, order_type, quantity, price=None):
    """
    Print a summary of the order before placing it.

    Gives the user a chance to review the order details. Price is
    only shown for LIMIT orders since MARKET orders ignore it.
    """
    print("\n" + "=" * 50)
    print("ORDER SUMMARY")
    print("=" * 50)
    print("  Symbol:     %s" % symbol)
    print("  Side:       %s" % side)
    print("  Type:       %s" % order_type)
    print("  Quantity:   %s" % quantity)
    if order_type.upper() == "LIMIT" and price is not None:
        print("  Price:      %s" % price)
    print("=" * 50 + "\n")


def print_order_result(response):
    """
    Print the result of a successfully placed order.

    Extracts and displays key fields from the Binance API response.
    """
    print("\n" + "=" * 50)
    print("ORDER RESULT")
    print("=" * 50)
    print("  Status:        SUCCESS")
    print("  Order ID:      %s" % response.get("orderId", "N/A"))
    print("  Order Status:  %s" % response.get("status", "N/A"))
    print("  Executed Qty:  %s" % response.get("executedQty", "N/A"))

    avg_price = response.get("avgPrice")
    if avg_price and avg_price != "0":
        print("  Average Price: %s" % avg_price)
    else:
        print("  Average Price: N/A")

    print("=" * 50 + "\n")


def main():
    """
    Main CLI entry point.

    Orchestrates: logging setup, argument parsing, validation,
    client creation, order placement, and result output.

    Handles all exception types gracefully and never crashes with
    an unhandled traceback.
    """
    # Set up logging first so every step is captured
    setup_logging()
    logger.info("Trading Bot started")

    # Parse CLI arguments
    args = parse_arguments()

    symbol = args.symbol
    side = args.side.upper()
    order_type = args.order_type.upper()
    quantity = args.quantity
    price = args.price

    # --- Validation ---
    is_valid, errors = validate_order_params(
        symbol, side, order_type, quantity, price
    )

    if not is_valid:
        print("\nValidation failed:")
        for error in errors:
            print("  - %s" % error)
        print("\nOrder not placed. Please correct the errors and try again.\n")
        logger.warning("Order validation failed: %s", errors)
        sys.exit(1)

    logger.info(
        "Validation passed: symbol=%s, side=%s, type=%s, qty=%s, price=%s",
        symbol, side, order_type, quantity, price,
    )

    # --- Order Summary ---
    print_order_summary(symbol, side, order_type, quantity, price)

    # --- Place Order ---
    try:
        client = create_client()

        # Convert numeric params for the API call
        qty_float = float(quantity)
        price_float = float(price) if price is not None else None

        response = place_order(
            client, symbol, side, order_type, qty_float, price_float
        )

        print_order_result(response)
        logger.info("Order placed successfully: %s", response)

    except BinanceAPIException as e:
        # Binance API error (insufficient balance, invalid symbol, etc.)
        print("\nERROR: Binance API error.")
        print("  Code:    %s" % e.code)
        print("  Message: %s" % e.message)
        print("\nOrder failed.\n")
        logger.exception("BinanceAPIException encountered")

    except BinanceRequestException as e:
        # Binance request error (malformed request, non-JSON response)
        print("\nERROR: Binance request error.")
        print("  Message: %s" % str(e))
        print("\nOrder failed.\n")
        logger.exception("BinanceRequestException encountered")

    except RequestException as e:
        # Network error (timeout, DNS failure, connection refused)
        print("\nERROR: Network error.")
        print("  Message: %s" % str(e))
        print("  Please check your internet connection and try again.\n")
        logger.exception("Network error (RequestException) encountered")

    except Exception as e:
        # Catch-all for any unexpected error - never crash
        print("\nERROR: An unexpected error occurred.")
        print("  Message: %s" % str(e))
        print("\nOrder failed.\n")
        logger.exception("Unexpected exception encountered")

    finally:
        logger.info("Trading Bot finished")


if __name__ == "__main__":
    main()
