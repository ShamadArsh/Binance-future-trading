"""
Binance Futures Testnet client factory.

Creates and returns a configured python-binance Client instance
pointed at the Binance Futures Testnet (USDT-M) endpoint.
"""

import logging

from binance import Client

import config

logger = logging.getLogger(__name__)


def create_client():
    """
    Create a Binance Futures Testnet client.

    Uses the API credentials loaded by config.py and the testnet
    base URL specified in the assignment.

    Returns:
        binance.Client: Configured client instance.

    Exits:
        Calls config.validate_credentials() which exits if credentials
        are missing.
    """
    # Ensure credentials exist before attempting to create the client
    config.validate_credentials()

    logger.info("Creating Binance Futures Testnet client")
    client = Client(config.API_KEY, config.API_SECRET, testnet=True)

    # Override the futures base URL to the testnet endpoint
    client.FUTURES_URL = config.BASE_URL

    logger.info("Binance Futures Testnet client created successfully")
    return client
