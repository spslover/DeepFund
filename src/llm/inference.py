"""
LLM Inference Module for DeepFund
Supports multiple LLM providers: OpenAI, DeepSeek, Anthropic, Azure
"""
import os
from typing import Dict, List, Optional, Any
from tenacity import retry, stop_after_attempt, wait_exponential


class LLMClient:
    """Unified LLM client interface"""

    def __init__(self, provider: str, model: str):
        """
        Initialize LLM client

        Args:
            provider: LLM provider name (openai, deepseek, anthropic, azure)
            model: Model identifier
        """
        self.provider = provider.lower()
        self.model = model
        self._client = None
        self._init_client()

    def _init_client(self):
        """Initialize the appropriate LLM client"""
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "deepseek":
            self._init_deepseek()
        elif self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "azure":
            self._init_azure()
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def _init_openai(self):
        """Initialize OpenAI client"""
        try:
            from openai import OpenAI

            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")

            self._client = OpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def _init_deepseek(self):
        """Initialize DeepSeek client (uses OpenAI-compatible API)"""
        try:
            from openai import OpenAI

            api_key = os.getenv("DEEPSEEK_API_KEY")
            if not api_key:
                raise ValueError("DEEPSEEK_API_KEY not found in environment")

            self._client = OpenAI(
                api_key=api_key,
                base_url="https://api.deepseek.com"
            )
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def _init_anthropic(self):
        """Initialize Anthropic client"""
        try:
            from anthropic import Anthropic

            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not found in environment")

            self._client = Anthropic(api_key=api_key)
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")

    def _init_azure(self):
        """Initialize Azure OpenAI client"""
        try:
            from openai import AzureOpenAI

            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
            api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")

            if not api_key or not endpoint:
                raise ValueError("AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT required")

            self._client = AzureOpenAI(
                api_key=api_key,
                azure_endpoint=endpoint,
                api_version=api_version
            )
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """
        Generate response from LLM

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional provider-specific arguments

        Returns:
            Generated text response
        """
        if self.provider in ["openai", "deepseek", "azure"]:
            return self._generate_openai(messages, temperature, max_tokens, **kwargs)
        elif self.provider == "anthropic":
            return self._generate_anthropic(messages, temperature, max_tokens, **kwargs)

    def _generate_openai(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int, **kwargs) -> str:
        """Generate response using OpenAI-compatible API"""
        response = self._client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        return response.choices[0].message.content

    def _generate_anthropic(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int, **kwargs) -> str:
        """Generate response using Anthropic API"""
        # Convert messages format for Anthropic
        system_message = None
        formatted_messages = []

        for msg in messages:
            if msg['role'] == 'system':
                system_message = msg['content']
            else:
                formatted_messages.append({
                    'role': msg['role'],
                    'content': msg['content']
                })

        kwargs_clean = {k: v for k, v in kwargs.items() if k not in ['model', 'messages', 'temperature', 'max_tokens']}

        response = self._client.messages.create(
            model=self.model,
            messages=formatted_messages,
            system=system_message,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs_clean
        )
        return response.content[0].text


# Global LLM client cache
_llm_clients: Dict[str, LLMClient] = {}


def get_llm_client(provider: str, model: str) -> LLMClient:
    """
    Get or create LLM client

    Args:
        provider: LLM provider name
        model: Model identifier

    Returns:
        LLMClient instance
    """
    key = f"{provider}:{model}"
    if key not in _llm_clients:
        _llm_clients[key] = LLMClient(provider, model)
    return _llm_clients[key]


def call_llm(
    provider: str,
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    max_tokens: int = 2000,
    **kwargs
) -> str:
    """
    Convenience function to call LLM

    Args:
        provider: LLM provider name
        model: Model identifier
        messages: List of message dicts
        temperature: Sampling temperature
        max_tokens: Maximum tokens
        **kwargs: Additional arguments

    Returns:
        Generated response text
    """
    client = get_llm_client(provider, model)
    return client.generate(messages, temperature, max_tokens, **kwargs)
