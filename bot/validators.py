"""
Input validation for trading bot order parameters.

Validates all CLI arguments before any API call is made. Collects
all errors and returns them together so the user sees every problem
at once rather than fixing them one at a time.
"""

import logging

logger = logging.getLogger(__name__)

# Allowed values for side and order type
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT")


def validate_order_params(symbol, side, order_type, quantity, price=None):
    """
    Validate all order parameters.

    Args:
        symbol (str):       Trading pair symbol (e.g., "BTCUSDT").
        side (str):         Order side — must be "BUY" or "SELL".
        order_type (str):   Order type — must be "MARKET" or "LIMIT".
        quantity (str/float): Order quantity — must be greater than 0.
        price (str/float):   Order price — required for LIMIT, must be > 0.

    Returns:
        tuple: (is_valid: bool, errors: list of error message strings)
    """
    errors = []

    # --- Symbol ---
    if not symbol:
        errors.append("Symbol is required (e.g., BTCUSDT).")
        logger.warning("Validation error: symbol is missing")

    # --- Side ---
    if not side:
        errors.append("Side is required (BUY or SELL).")
        logger.warning("Validation error: side is missing")
    elif side.upper() not in VALID_SIDES:
        errors.append(
            "Invalid side '%s'. Must be BUY or SELL." % side
        )
        logger.warning("Validation error: invalid side '%s'", side)

    # --- Order Type ---
    if not order_type:
        errors.append("Order type is required (MARKET or LIMIT).")
        logger.warning("Validation error: order type is missing")
    elif order_type.upper() not in VALID_ORDER_TYPES:
        errors.append(
            "Invalid order type '%s'. Must be MARKET or LIMIT." % order_type
        )
        logger.warning("Validation error: invalid order type '%s'", order_type)

    # --- Quantity ---
    try:
        qty = float(quantity) if quantity is not None else 0
        if qty <= 0:
            errors.append("Quantity must be greater than 0.")
            logger.warning(
                "Validation error: quantity must be > 0 (got %s)", quantity
            )
    except (ValueError, TypeError):
        errors.append("Quantity must be a valid number (got '%s')." % quantity)
        logger.warning(
            "Validation error: quantity is not numeric: '%s'", quantity
        )

    # --- Price (required for LIMIT only) ---
    normalized_type = order_type.upper() if order_type else ""
    if normalized_type == "LIMIT":
        if price is None or str(price).strip() == "":
            errors.append("Price is required for LIMIT orders.")
            logger.warning("Validation error: price missing for LIMIT order")
        else:
            try:
                price_value = float(price)
                if price_value <= 0:
                    errors.append("Price must be greater than 0.")
                    logger.warning(
                        "Validation error: price must be > 0 (got %s)", price
                    )
            except (ValueError, TypeError):
                errors.append(
                    "Price must be a valid number (got '%s')." % price
                )
                logger.warning(
                    "Validation error: price is not numeric: '%s'", price
                )

    is_valid = len(errors) == 0
    return is_valid, errors
