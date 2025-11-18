"""
Portfolio Manager Agent for DeepFund
Makes trading decisions based on analyst signals
"""
import json
from typing import Dict, Any
from datetime import datetime
from .base_agent import BaseAgent
from graph.prompts import PORTFOLIO_MANAGER_PROMPT
from graph.schemas import Decision, PortfolioUpdate
from graph.constants import DEFAULT_INITIAL_CASH


class PortfolioManager(BaseAgent):
    """Portfolio manager agent that makes trading decisions"""

    def __init__(self, llm_provider: str, llm_model: str):
        """
        Initialize portfolio manager

        Args:
            llm_provider: LLM provider
            llm_model: LLM model
        """
        super().__init__(name="portfolio_manager", llm_provider=llm_provider, llm_model=llm_model)

    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make trading decisions for all tickers

        Args:
            state: Current agent state

        Returns:
            Updated state with trading decisions
        """
        self.log_execution(state, "Starting portfolio manager analysis")

        # Initialize portfolio if needed
        if 'portfolio' not in state:
            state['portfolio'] = self._initialize_portfolio(state)

        for ticker in state.get('tickers', []):
            try:
                decision = self._make_decision(state, ticker)
                if decision:
                    if 'decisions' not in state:
                        state['decisions'] = []
                    state['decisions'].append(decision)

                    # Update portfolio based on decision
                    self._update_portfolio(state, ticker, decision)

                    self.log_execution(
                        state,
                        f"Decision for {ticker}: {decision.decision_type} ({decision.quantity} shares)"
                    )
            except Exception as e:
                self.log_error(state, f"Error making decision for {ticker}: {str(e)}")

        return state

    def _initialize_portfolio(self, state: Dict[str, Any]) -> Dict[str, PortfolioUpdate]:
        """Initialize empty portfolio"""
        portfolio = {}
        for ticker in state.get('tickers', []):
            portfolio[ticker] = PortfolioUpdate(
                ticker=ticker,
                position=0.0,
                cash=DEFAULT_INITIAL_CASH / len(state.get('tickers', [1])),
                total_value=DEFAULT_INITIAL_CASH / len(state.get('tickers', [1])),
                returns=0.0,
                timestamp=datetime.now()
            )
        return portfolio

    def _make_decision(self, state: Dict[str, Any], ticker: str) -> Decision:
        """
        Make trading decision for a specific ticker

        Args:
            state: Agent state
            ticker: Ticker symbol

        Returns:
            Decision object
        """
        # Get signals for this ticker
        signals = [s for s in state.get('signals', []) if s.ticker == ticker]

        # Get current portfolio state
        portfolio_state = state.get('portfolio', {}).get(ticker, {})
        market_data = state.get('market_data', {}).get(ticker, {})
        current_price = market_data.get('current_price', 0)

        # Format signals for prompt
        signals_text = "\n".join([
            f"- {s.analyst_name}: {s.signal_value} (confidence: {s.confidence:.2f})\n  Analysis: {s.analysis}"
            for s in signals
        ])

        # Format portfolio state
        if isinstance(portfolio_state, dict):
            portfolio_text = json.dumps(portfolio_state, indent=2)
            available_cash = portfolio_state.get('cash', 0)
        else:
            portfolio_text = json.dumps(portfolio_state.dict(), indent=2)
            available_cash = portfolio_state.cash

        # Format prompt
        user_prompt = PORTFOLIO_MANAGER_PROMPT.format(
            trading_date=state.get('trading_date', ''),
            ticker=ticker,
            portfolio_state=portfolio_text,
            analyst_signals=signals_text,
            current_price=current_price,
            available_cash=available_cash
        )

        # Call LLM
        response = self.call_llm(
            system_prompt="You are a Portfolio Manager.",
            user_prompt=user_prompt,
            temperature=0.7
        )

        # Parse response
        parsed = self.parse_json_response(response)

        if not parsed:
            # Fallback: HOLD decision
            parsed = {
                "decision_type": "HOLD",
                "quantity": 0,
                "reasoning": "Unable to make decision",
                "confidence": 0.5
            }

        # Create Decision object
        return Decision(
            ticker=ticker,
            decision_type=parsed.get('decision_type', 'HOLD'),
            quantity=float(parsed.get('quantity', 0)),
            price=current_price,
            reasoning=parsed.get('reasoning', ''),
            confidence=float(parsed.get('confidence', 0.5)),
            timestamp=datetime.now()
        )

    def _update_portfolio(self, state: Dict[str, Any], ticker: str, decision: Decision):
        """
        Update portfolio based on trading decision

        Args:
            state: Agent state
            ticker: Ticker symbol
            decision: Trading decision
        """
        portfolio = state.get('portfolio', {})
        current_position = portfolio.get(ticker, PortfolioUpdate(ticker=ticker))

        if isinstance(current_position, dict):
            position = current_position.get('position', 0)
            cash = current_position.get('cash', 0)
        else:
            position = current_position.position
            cash = current_position.cash

        # Update based on decision type
        if decision.decision_type == 'BUY':
            cost = decision.quantity * decision.price
            if cost <= cash:
                position += decision.quantity
                cash -= cost
        elif decision.decision_type == 'SELL':
            if decision.quantity <= position:
                position -= decision.quantity
                cash += decision.quantity * decision.price

        # Calculate total value and returns
        total_value = cash + (position * decision.price)
        initial_value = DEFAULT_INITIAL_CASH / len(state.get('tickers', [1]))
        returns = (total_value - initial_value) / initial_value if initial_value > 0 else 0

        # Update portfolio
        portfolio[ticker] = PortfolioUpdate(
            ticker=ticker,
            position=position,
            cash=cash,
            total_value=total_value,
            returns=returns,
            timestamp=datetime.now()
        )

        state['portfolio'] = portfolio
