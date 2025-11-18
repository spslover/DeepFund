"""
Agent Registry for DeepFund
Manages creation and retrieval of agents
"""
from typing import Dict
from .analyst_agent import AnalystAgent
from .planner_agent import PlannerAgent
from .portfolio_manager import PortfolioManager
from .base_agent import BaseAgent


class AgentRegistry:
    """Registry for managing DeepFund agents"""

    def __init__(self, llm_provider: str, llm_model: str):
        """
        Initialize agent registry

        Args:
            llm_provider: LLM provider
            llm_model: LLM model
        """
        self.llm_provider = llm_provider
        self.llm_model = llm_model
        self._agents: Dict[str, BaseAgent] = {}

    def get_analyst(self, analyst_type: str) -> AnalystAgent:
        """
        Get or create analyst agent

        Args:
            analyst_type: Type of analyst

        Returns:
            AnalystAgent instance
        """
        if analyst_type not in self._agents:
            self._agents[analyst_type] = AnalystAgent(
                analyst_type=analyst_type,
                llm_provider=self.llm_provider,
                llm_model=self.llm_model
            )
        return self._agents[analyst_type]

    def get_planner(self) -> PlannerAgent:
        """
        Get or create planner agent

        Returns:
            PlannerAgent instance
        """
        if 'planner' not in self._agents:
            self._agents['planner'] = PlannerAgent(
                llm_provider=self.llm_provider,
                llm_model=self.llm_model
            )
        return self._agents['planner']

    def get_portfolio_manager(self) -> PortfolioManager:
        """
        Get or create portfolio manager

        Returns:
            PortfolioManager instance
        """
        if 'portfolio_manager' not in self._agents:
            self._agents['portfolio_manager'] = PortfolioManager(
                llm_provider=self.llm_provider,
                llm_model=self.llm_model
            )
        return self._agents['portfolio_manager']

    def clear(self):
        """Clear all cached agents"""
        self._agents.clear()
