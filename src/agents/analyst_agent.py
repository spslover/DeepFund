"""
Analyst Agent for DeepFund
Implements various analyst types: technical, fundamental, sentiment, risk, macro, quantitative
"""
import json
from typing import Dict, Any
from datetime import datetime
from .base_agent import BaseAgent
from graph.prompts import get_analyst_prompt
from graph.schemas import Signal


class AnalystAgent(BaseAgent):
    """Analyst agent that generates trading signals"""

    def __init__(self, analyst_type: str, llm_provider: str, llm_model: str):
        """
        Initialize analyst agent

        Args:
            analyst_type: Type of analyst (technical_analyst, fundamental_analyst, etc.)
            llm_provider: LLM provider
            llm_model: LLM model
        """
        super().__init__(name=analyst_type, llm_provider=llm_provider, llm_model=llm_model)
        self.analyst_type = analyst_type
        self.prompt_template = get_analyst_prompt(analyst_type)

    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate analyst signals for all tickers

        Args:
            state: Current agent state

        Returns:
            Updated state with analyst signals
        """
        self.log_execution(state, f"Starting {self.analyst_type} analysis")

        for ticker in state.get('tickers', []):
            try:
                signal = self._generate_signal(state, ticker)
                if signal:
                    if 'signals' not in state:
                        state['signals'] = []
                    state['signals'].append(signal)
                    self.log_execution(state, f"Generated signal for {ticker}: {signal.signal_value}")
            except Exception as e:
                self.log_error(state, f"Error analyzing {ticker}: {str(e)}")

        return state

    def _generate_signal(self, state: Dict[str, Any], ticker: str) -> Signal:
        """
        Generate signal for a specific ticker

        Args:
            state: Agent state
            ticker: Ticker symbol

        Returns:
            Signal object
        """
        # Prepare context data
        context = self._prepare_context(state, ticker)

        # Format prompt
        user_prompt = self.prompt_template.format(
            ticker=ticker,
            trading_date=state.get('trading_date', ''),
            **context
        )

        # Call LLM
        response = self.call_llm(
            system_prompt=f"You are a {self.analyst_type.replace('_', ' ').title()}.",
            user_prompt=user_prompt,
            temperature=0.7
        )

        # Parse response
        parsed = self.parse_json_response(response)

        if not parsed:
            # Fallback: create neutral signal
            parsed = {
                "signal_type": self.analyst_type,
                "signal_value": "NEUTRAL",
                "analysis": "Unable to generate signal",
                "confidence": 0.5
            }

        # Create Signal object
        return Signal(
            analyst_name=self.analyst_type,
            ticker=ticker,
            signal_type=parsed.get('signal_type', self.analyst_type),
            signal_value=parsed.get('signal_value', 'NEUTRAL'),
            analysis=parsed.get('analysis', ''),
            confidence=float(parsed.get('confidence', 0.5)),
            timestamp=datetime.now()
        )

    def _prepare_context(self, state: Dict[str, Any], ticker: str) -> Dict[str, Any]:
        """
        Prepare context data for the analyst

        Args:
            state: Agent state
            ticker: Ticker symbol

        Returns:
            Context dict with relevant data
        """
        market_data = state.get('market_data', {}).get(ticker, {})

        # Common context for all analysts
        context = {
            'price_data': json.dumps(market_data.get('price_history', []), indent=2),
            'current_price': market_data.get('current_price', 0),
        }

        # Analyst-specific context
        if self.analyst_type == 'technical_analyst':
            context.update({
                'technical_indicators': json.dumps(market_data.get('technical_indicators', {}), indent=2),
            })
        elif self.analyst_type == 'fundamental_analyst':
            context.update({
                'fundamentals': json.dumps(market_data.get('fundamentals', {}), indent=2),
                'financial_metrics': json.dumps(market_data.get('financial_metrics', {}), indent=2),
                'earnings_data': json.dumps(market_data.get('earnings', {}), indent=2),
            })
        elif self.analyst_type == 'sentiment_analyst':
            context.update({
                'news_data': json.dumps(market_data.get('news', []), indent=2),
                'social_sentiment': json.dumps(market_data.get('social_sentiment', {}), indent=2),
                'sentiment_indicators': json.dumps(market_data.get('sentiment_indicators', {}), indent=2),
            })
        elif self.analyst_type == 'risk_analyst':
            context.update({
                'volatility_data': json.dumps(market_data.get('volatility', {}), indent=2),
                'correlation_data': json.dumps(market_data.get('correlation', {}), indent=2),
                'risk_metrics': json.dumps(market_data.get('risk_metrics', {}), indent=2),
            })
        elif self.analyst_type == 'macro_analyst':
            context.update({
                'economic_data': json.dumps(market_data.get('economic_indicators', {}), indent=2),
                'market_regime': json.dumps(market_data.get('market_regime', {}), indent=2),
                'sector_data': json.dumps(market_data.get('sector_performance', {}), indent=2),
            })
        elif self.analyst_type == 'quantitative_analyst':
            context.update({
                'statistical_data': json.dumps(market_data.get('statistical_metrics', {}), indent=2),
                'factor_data': json.dumps(market_data.get('factor_exposures', {}), indent=2),
                'quant_signals': json.dumps(market_data.get('quant_signals', {}), indent=2),
            })

        return context
