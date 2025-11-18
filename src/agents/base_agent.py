"""
Base Agent Class for DeepFund
Provides common functionality for all agents
"""
import json
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
from llm.inference import call_llm


class BaseAgent(ABC):
    """Base class for all DeepFund agents"""

    def __init__(self, name: str, llm_provider: str, llm_model: str):
        """
        Initialize base agent

        Args:
            name: Agent name
            llm_provider: LLM provider (openai, deepseek, anthropic, etc.)
            llm_model: LLM model identifier
        """
        self.name = name
        self.llm_provider = llm_provider
        self.llm_model = llm_model

    @abstractmethod
    def process(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process the agent state and return updated state

        Args:
            state: Current agent state

        Returns:
            Updated agent state
        """
        pass

    def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """
        Call LLM with system and user prompts

        Args:
            system_prompt: System prompt
            user_prompt: User prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens

        Returns:
            LLM response text
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        return call_llm(
            provider=self.llm_provider,
            model=self.llm_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )

    def parse_json_response(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse JSON response from LLM

        Args:
            response: LLM response text

        Returns:
            Parsed JSON dict or None if parsing fails
        """
        try:
            # Try to find JSON in the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1

            if start_idx != -1 and end_idx > start_idx:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                return json.loads(response)
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON response: {e}")
            print(f"Response: {response}")
            return None

    def log_execution(self, state: Dict[str, Any], message: str):
        """Add execution log message to state"""
        if 'execution_log' not in state:
            state['execution_log'] = []
        state['execution_log'].append(f"[{self.name}] {message}")

    def log_error(self, state: Dict[str, Any], error: str):
        """Add error message to state"""
        if 'errors' not in state:
            state['errors'] = []
        state['errors'].append(f"[{self.name}] {error}")
