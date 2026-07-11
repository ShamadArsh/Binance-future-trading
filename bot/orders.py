"""
Order placement logic for the Binance Futures Testnet.

Wraps the python-binance futures order creation API, providing clean
functions for MARKET and LIMIT orders. Handles all error types and
returns a structured result so the CLI can format the output.
"""

import logging

logger = logging.getLogger(__name__)


def place_market_order(client, symbol, side, quantity):
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        client:   binance.Client instance.
        symbol:   Trading pair (e.g., "BTCUSDT").
        side:     "BUY" or "SELL".
        quantity: Order quantity as a float.

    Returns:
        dict: The raw API response from Binance on success.

    Raises:
        Exception: Any error from the Binance API or network layer.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    logger.info("API Request: futures_create_order %s", params)
    response = client.futures_create_order(**params)
    logger.info("API Response: %s", response)

    return response


def place_limit_order(client, symbol, side, quantity, price):
    """
    Place a LIMIT order on Binance Futures Testnet.

    Uses GTC (Good Till Cancelled) time in force, which is the
    default and most commonly required time-in-force for LIMIT
    orders on Binance Futures.

    Args:
        client:   binance.Client instance.
        symbol:   Trading pair (e.g., "BTCUSDT").
        side:     "BUY" or "SELL".
        quantity: Order quantity as a float.
        price:    Limit price as a float.

    Returns:
        dict: The raw API response from Binance on success.

    Raises:
        Exception: Any error from the Binance API or network layer.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": "GTC",
    }

    logger.info("API Request: futures_create_order %s", params)
    response = client.futures_create_order(**params)
    logger.info("API Response: %s", response)

    return response


def place_order(client, symbol, side, order_type, quantity, price=None):
    """
    Place an order by dispatching to the appropriate handler.

    This is the single entry point used by the CLI. It logs the
    request, delegates to place_market_order or place_limit_order,
    and handles all exception types uniformly.

    Args:
        client:     binance.Client instance.
        symbol:     Trading pair (e.g., "BTCUSDT").
        side:       "BUY" or "SELL".
        order_type: "MARKET" or "LIMIT".
        quantity:   Order quantity (numeric).
        price:      Limit price (numeric, required for LIMIT).

    Returns:
        dict: The raw API response on success.

    Raises:
        Exception: Re-raises after logging so the CLI can catch it.
    """
    try:
        if order_type.upper() == "MARKET":
            return place_market_order(client, symbol, side, quantity)
        elif order_type.upper() == "LIMIT":
            return place_limit_order(client, symbol, side, quantity, price)
        else:
            raise ValueError("Unsupported order type: %s" % order_type)

    except Exception:
        # Log the full exception with traceback before re-raising
        logger.exception(
            "Error placing %s %s order for %s", order_type, side, symbol
        )
        raise
