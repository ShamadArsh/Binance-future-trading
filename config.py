"""
Application configuration.

Loads API credentials from a .env file using python-dotenv and exposes
them as module-level constants. The Binance Futures Testnet base URL is
hard-coded as required by the assignment specification.
"""

import os
import sys

from dotenv import load_dotenv

# Load environment variables from .env in the project root
load_dotenv()

# Binance Futures Testnet endpoint (USDT-M)
BASE_URL = "https://testnet.binancefuture.com"

# Read API credentials from environment
API_KEY = os.getenv("API_KEY", "")
API_SECRET = os.getenv("API_SECRET", "")


def validate_credentials():
    """
    Ensure API credentials are present.

    Exits the program with a clear message if either key is missing,
    rather than letting the Binance client fail with a confusing error.
    """
    if not API_KEY or not API_SECRET:
        print("ERROR: API credentials are missing.")
        print("Please create a .env file with API_KEY and API_SECRET.")
        print("See .env.example for the required format.")
        sys.exit(1)
