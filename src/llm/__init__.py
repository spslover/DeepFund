"""LLM provider module for DeepFund"""
from .inference import get_llm_client, call_llm

__all__ = ["get_llm_client", "call_llm"]
