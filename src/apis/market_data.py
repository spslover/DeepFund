"""
Market Data API for DeepFund
Integrates with various financial data providers
"""
import os
import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class MarketDataAPI:
    """
    Unified market data API
    Fetches data from various sources (primarily Yahoo Finance for demo)
    """

    def __init__(self):
        """Initialize market data API"""
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.finnhub_key = os.getenv("FINNHUB_API_KEY")
        self.polygon_key = os.getenv("POLYGON_API_KEY")

    def get_market_data(
        self,
        ticker: str,
        trading_date: str,
        lookback_days: int = 90
    ) -> Dict[str, Any]:
        """
        Get comprehensive market data for a ticker

        Args:
            ticker: Stock ticker symbol
            trading_date: Trading date (YYYY-MM-DD)
            lookback_days: Number of days to look back

        Returns:
            Dict containing various market data
        """
        try:
            # Parse trading date
            end_date = datetime.strptime(trading_date, "%Y-%m-%d")
            start_date = end_date - timedelta(days=lookback_days)

            # Get stock data
            stock = yf.Ticker(ticker)

            # Get historical price data
            hist = stock.history(start=start_date, end=end_date)

            if hist.empty:
                return self._get_empty_data(ticker)

            # Compile comprehensive data
            data = {
                'ticker': ticker,
                'current_price': float(hist['Close'].iloc[-1]) if len(hist) > 0 else 0,
                'price_change_pct': self._calculate_price_change(hist),
                'volatility': self._calculate_volatility(hist),
                'price_history': self._format_price_history(hist),
                'technical_indicators': self._calculate_technical_indicators(hist),
                'fundamentals': self._get_fundamentals(stock),
                'financial_metrics': self._get_financial_metrics(stock),
                'earnings': self._get_earnings(stock),
                'news': self._get_news(stock),
                'social_sentiment': {},  # Placeholder for social sentiment
                'sentiment_indicators': {},  # Placeholder
                'volatility': self._get_volatility_metrics(hist),
                'correlation': {},  # Placeholder for correlation analysis
                'risk_metrics': self._calculate_risk_metrics(hist),
                'economic_indicators': {},  # Placeholder for macro data
                'market_regime': {},  # Placeholder
                'sector_performance': {},  # Placeholder
                'statistical_metrics': self._calculate_statistical_metrics(hist),
                'factor_exposures': {},  # Placeholder
                'quant_signals': self._calculate_quant_signals(hist),
            }

            return data

        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return self._get_empty_data(ticker)

    def _get_empty_data(self, ticker: str) -> Dict[str, Any]:
        """Return empty data structure"""
        return {
            'ticker': ticker,
            'current_price': 0,
            'price_change_pct': 0,
            'volatility': 0,
            'price_history': [],
            'technical_indicators': {},
            'fundamentals': {},
            'financial_metrics': {},
            'earnings': {},
            'news': [],
            'social_sentiment': {},
            'sentiment_indicators': {},
            'correlation': {},
            'risk_metrics': {},
            'economic_indicators': {},
            'market_regime': {},
            'sector_performance': {},
            'statistical_metrics': {},
            'factor_exposures': {},
            'quant_signals': {},
        }

    def _calculate_price_change(self, hist: pd.DataFrame) -> float:
        """Calculate price change percentage"""
        if len(hist) < 2:
            return 0.0
        return float(((hist['Close'].iloc[-1] / hist['Close'].iloc[0]) - 1) * 100)

    def _calculate_volatility(self, hist: pd.DataFrame) -> float:
        """Calculate price volatility (annualized)"""
        if len(hist) < 2:
            return 0.0
        returns = hist['Close'].pct_change().dropna()
        return float(returns.std() * np.sqrt(252) * 100)

    def _format_price_history(self, hist: pd.DataFrame) -> List[Dict]:
        """Format price history for analysis"""
        history = []
        for idx, row in hist.tail(30).iterrows():  # Last 30 days
            history.append({
                'date': idx.strftime('%Y-%m-%d'),
                'open': float(row['Open']),
                'high': float(row['High']),
                'low': float(row['Low']),
                'close': float(row['Close']),
                'volume': int(row['Volume'])
            })
        return history

    def _calculate_technical_indicators(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Calculate technical indicators"""
        if len(hist) < 20:
            return {}

        close = hist['Close']

        # Moving averages
        sma_20 = close.rolling(window=20).mean().iloc[-1] if len(close) >= 20 else 0
        sma_50 = close.rolling(window=50).mean().iloc[-1] if len(close) >= 50 else 0

        # RSI
        rsi = self._calculate_rsi(close)

        # MACD
        macd, signal = self._calculate_macd(close)

        return {
            'sma_20': float(sma_20) if not pd.isna(sma_20) else 0,
            'sma_50': float(sma_50) if not pd.isna(sma_50) else 0,
            'rsi': float(rsi) if not pd.isna(rsi) else 50,
            'macd': float(macd) if not pd.isna(macd) else 0,
            'macd_signal': float(signal) if not pd.isna(signal) else 0,
        }

    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """Calculate RSI indicator"""
        if len(prices) < period + 1:
            return 50.0

        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not pd.isna(rsi.iloc[-1]) else 50.0

    def _calculate_macd(self, prices: pd.Series) -> tuple:
        """Calculate MACD indicator"""
        if len(prices) < 26:
            return 0.0, 0.0

        ema_12 = prices.ewm(span=12, adjust=False).mean()
        ema_26 = prices.ewm(span=26, adjust=False).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9, adjust=False).mean()

        return macd.iloc[-1], signal.iloc[-1]

    def _get_fundamentals(self, stock: yf.Ticker) -> Dict[str, Any]:
        """Get fundamental data"""
        try:
            info = stock.info
            return {
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'forward_pe': info.get('forwardPE', 0),
                'peg_ratio': info.get('pegRatio', 0),
                'price_to_book': info.get('priceToBook', 0),
                'dividend_yield': info.get('dividendYield', 0),
            }
        except:
            return {}

    def _get_financial_metrics(self, stock: yf.Ticker) -> Dict[str, Any]:
        """Get financial metrics"""
        try:
            info = stock.info
            return {
                'revenue_growth': info.get('revenueGrowth', 0),
                'earnings_growth': info.get('earningsGrowth', 0),
                'profit_margin': info.get('profitMargins', 0),
                'operating_margin': info.get('operatingMargins', 0),
                'roe': info.get('returnOnEquity', 0),
                'roa': info.get('returnOnAssets', 0),
            }
        except:
            return {}

    def _get_earnings(self, stock: yf.Ticker) -> Dict[str, Any]:
        """Get earnings data"""
        try:
            earnings = stock.earnings
            if earnings is not None and not earnings.empty:
                return {
                    'latest_earnings': float(earnings['Earnings'].iloc[-1]) if len(earnings) > 0 else 0,
                    'earnings_trend': earnings.to_dict()
                }
        except:
            pass
        return {}

    def _get_news(self, stock: yf.Ticker) -> List[Dict]:
        """Get recent news"""
        try:
            news = stock.news
            return [
                {
                    'title': item.get('title', ''),
                    'publisher': item.get('publisher', ''),
                    'link': item.get('link', ''),
                }
                for item in news[:5]  # Top 5 news items
            ]
        except:
            return []

    def _get_volatility_metrics(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Calculate volatility metrics"""
        if len(hist) < 2:
            return {}

        returns = hist['Close'].pct_change().dropna()

        return {
            'daily_volatility': float(returns.std() * 100),
            'annualized_volatility': float(returns.std() * np.sqrt(252) * 100),
            'max_drawdown': self._calculate_max_drawdown(hist['Close']),
        }

    def _calculate_max_drawdown(self, prices: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative = (1 + prices.pct_change()).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        return float(drawdown.min() * 100)

    def _calculate_risk_metrics(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Calculate risk metrics"""
        if len(hist) < 2:
            return {}

        returns = hist['Close'].pct_change().dropna()

        return {
            'sharpe_ratio': self._calculate_sharpe_ratio(returns),
            'sortino_ratio': self._calculate_sortino_ratio(returns),
            'var_95': float(returns.quantile(0.05) * 100),
        }

    def _calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) == 0:
            return 0.0
        excess_returns = returns - (risk_free_rate / 252)
        if returns.std() == 0:
            return 0.0
        return float(excess_returns.mean() / returns.std() * np.sqrt(252))

    def _calculate_sortino_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sortino ratio"""
        if len(returns) == 0:
            return 0.0
        excess_returns = returns - (risk_free_rate / 252)
        downside_returns = returns[returns < 0]
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0.0
        return float(excess_returns.mean() / downside_returns.std() * np.sqrt(252))

    def _calculate_statistical_metrics(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Calculate statistical metrics"""
        if len(hist) < 2:
            return {}

        returns = hist['Close'].pct_change().dropna()

        return {
            'mean_return': float(returns.mean() * 100),
            'median_return': float(returns.median() * 100),
            'skewness': float(returns.skew()),
            'kurtosis': float(returns.kurtosis()),
        }

    def _calculate_quant_signals(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Calculate quantitative signals"""
        if len(hist) < 20:
            return {}

        close = hist['Close']

        # Mean reversion signal
        sma_20 = close.rolling(window=20).mean()
        distance_from_mean = ((close.iloc[-1] - sma_20.iloc[-1]) / sma_20.iloc[-1] * 100) if not pd.isna(sma_20.iloc[-1]) else 0

        # Momentum signal
        momentum_20 = ((close.iloc[-1] / close.iloc[-20]) - 1) * 100 if len(close) >= 20 else 0

        return {
            'mean_reversion_signal': float(distance_from_mean),
            'momentum_20d': float(momentum_20),
            'trend_strength': self._calculate_trend_strength(close),
        }

    def _calculate_trend_strength(self, prices: pd.Series) -> float:
        """Calculate trend strength using ADX-like measure"""
        if len(prices) < 14:
            return 0.0

        # Simplified trend strength calculation
        returns = prices.pct_change().dropna()
        positive_returns = returns[returns > 0].sum()
        negative_returns = abs(returns[returns < 0].sum())
        total_movement = positive_returns + negative_returns

        if total_movement == 0:
            return 0.0

        trend_strength = abs(positive_returns - negative_returns) / total_movement * 100
        return float(trend_strength)
