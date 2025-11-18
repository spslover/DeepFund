"""
Planner Agent for DeepFund
Orchestrates which analysts to run based on market conditions
"""
import json
from typing import Dict, Any, List
from .base_agent import BaseAgent
from graph.prompts import PLANNER_PROMPT
from graph.constants import ANALYST_TYPES


class PlannerAgent(BaseAgent):
    """Planner agent that selects which analysts to run"""

    def __init__(self, llm_provider: str, llm_model: str):
        """
        Initialize planner agent

        Args:
            llm_provider: LLM provider
            llm_model: LLM model
        """
        super().__init__(name="planner", llm_provider=llm_provider, llm_model=llm_model)

    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Select analysts to run based on market conditions

        Args:
            state: Current agent state

        Returns:
            Updated state with selected analysts
        """
        self.log_execution(state, "Starting planner analysis")

        try:
            # Prepare context
            available_analysts = state.get('workflow_analysts', [])
            market_context = self._prepare_market_context(state)

            # Format prompt
            analyst_descriptions = "\n".join([
                f"- {analyst}: {ANALYST_TYPES.get(analyst, {}).get('description', 'No description')}"
                for analyst in available_analysts
            ])

            user_prompt = PLANNER_PROMPT.format(
                available_analysts=analyst_descriptions,
                trading_date=state.get('trading_date', ''),
                tickers=', '.join(state.get('tickers', [])),
                market_context=market_context
            )

            # Call LLM
            response = self.call_llm(
                system_prompt="You are a Portfolio Planning Agent.",
                user_prompt=user_prompt,
                temperature=0.7
            )

            # Parse response
            parsed = self.parse_json_response(response)

            if parsed and 'selected_analysts' in parsed:
                state['selected_analysts'] = parsed['selected_analysts']
                state['planner_reasoning'] = parsed.get('reasoning', '')
                self.log_execution(
                    state,
                    f"Selected analysts: {', '.join(parsed['selected_analysts'])}"
                )
            else:
                # Fallback: use all available analysts
                state['selected_analysts'] = available_analysts
                state['planner_reasoning'] = "Default: using all available analysts"
                self.log_execution(state, "Using all available analysts (fallback)")

        except Exception as e:
            self.log_error(state, f"Error in planner: {str(e)}")
            # Fallback: use all analysts
            state['selected_analysts'] = state.get('workflow_analysts', [])

        return state

    def _prepare_market_context(self, state: Dict[str, Any]) -> str:
        """
        Prepare market context summary for planner

        Args:
            state: Agent state

        Returns:
            Market context string
        """
        market_data = state.get('market_data', {})

        if not market_data:
            return "No market data available"

        context_parts = []

        for ticker, data in market_data.items():
            price_change = data.get('price_change_pct', 0)
            volatility = data.get('volatility', 0)

            context_parts.append(
                f"{ticker}: Price change: {price_change:.2f}%, Volatility: {volatility:.2f}%"
            )

        return "\n".join(context_parts)
