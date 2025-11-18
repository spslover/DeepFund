"""
Constants for DeepFund Workflow
Defines analyst types, decision types, and other system constants
"""

# Analyst types available in the system
ANALYST_TYPES = {
    "technical_analyst": {
        "name": "Technical Analyst",
        "description": "Analyzes price movements, trends, and technical indicators",
        "signals": ["trend", "momentum", "support_resistance", "volume"]
    },
    "fundamental_analyst": {
        "name": "Fundamental Analyst",
        "description": "Analyzes company financials, earnings, and valuation metrics",
        "signals": ["earnings", "valuation", "growth", "profitability"]
    },
    "sentiment_analyst": {
        "name": "Sentiment Analyst",
        "description": "Analyzes market sentiment from news and social media",
        "signals": ["news_sentiment", "social_sentiment", "market_mood"]
    },
    "risk_analyst": {
        "name": "Risk Analyst",
        "description": "Analyzes portfolio risk, volatility, and correlation",
        "signals": ["volatility", "correlation", "risk_metrics"]
    },
    "macro_analyst": {
        "name": "Macro Analyst",
        "description": "Analyzes macroeconomic indicators and market conditions",
        "signals": ["economic_indicators", "market_regime", "sector_rotation"]
    },
    "quantitative_analyst": {
        "name": "Quantitative Analyst",
        "description": "Applies quantitative models and statistical analysis",
        "signals": ["factor_exposure", "statistical_signals", "quantitative_models"]
    }
}

# Decision types
DECISION_TYPES = ["BUY", "SELL", "HOLD"]

# Signal confidence levels
CONFIDENCE_LEVELS = {
    "very_low": 0.2,
    "low": 0.4,
    "medium": 0.6,
    "high": 0.8,
    "very_high": 0.9
}

# Default trading parameters
DEFAULT_INITIAL_CASH = 100000.0
DEFAULT_POSITION_SIZE = 0.1  # 10% of portfolio per position
DEFAULT_MAX_POSITIONS = 10

# Time windows for analysis
TIME_WINDOWS = {
    "short_term": 30,    # days
    "medium_term": 90,   # days
    "long_term": 365     # days
}
