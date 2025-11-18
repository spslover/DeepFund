"""
Validators for DeepFund
Input validation and data checking utilities
"""
from datetime import datetime
from typing import List


def validate_trading_date(date_str: str) -> bool:
    """
    Validate trading date format

    Args:
        date_str: Date string to validate (YYYY-MM-DD)

    Returns:
        True if valid, False otherwise
    """
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_tickers(tickers: List[str]) -> bool:
    """
    Validate ticker symbols

    Args:
        tickers: List of ticker symbols

    Returns:
        True if valid, False otherwise
    """
    if not tickers or len(tickers) == 0:
        return False

    for ticker in tickers:
        if not ticker or not isinstance(ticker, str):
            return False
        if len(ticker) > 10:  # Reasonable max length
            return False

    return True


def validate_analyst_types(analysts: List[str]) -> bool:
    """
    Validate analyst types

    Args:
        analysts: List of analyst type names

    Returns:
        True if valid, False otherwise
    """
    from graph.constants import ANALYST_TYPES

    if not analysts or len(analysts) == 0:
        return False

    for analyst in analysts:
        if analyst not in ANALYST_TYPES:
            print(f"Warning: Unknown analyst type: {analyst}")
            return False

    return True


def validate_llm_config(provider: str, model: str) -> bool:
    """
    Validate LLM configuration

    Args:
        provider: LLM provider name
        model: Model identifier

    Returns:
        True if valid, False otherwise
    """
    valid_providers = ['openai', 'deepseek', 'anthropic', 'azure']

    if provider.lower() not in valid_providers:
        print(f"Warning: Unknown LLM provider: {provider}")
        return False

    if not model or not isinstance(model, str):
        return False

    return True
