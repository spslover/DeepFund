"""
Configuration Loader for DeepFund
Loads and validates YAML configuration files
"""
import yaml
from pathlib import Path
from typing import Dict, Any
from graph.schemas import WorkflowConfig


def load_config(config_path: str) -> WorkflowConfig:
    """
    Load configuration from YAML file

    Args:
        config_path: Path to YAML configuration file

    Returns:
        WorkflowConfig object

    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid
    """
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_file, 'r') as f:
        config_data = yaml.safe_load(f)

    # Validate required fields
    required_fields = ['exp_name', 'tickers', 'workflow_analysts', 'llm']
    for field in required_fields:
        if field not in config_data:
            raise ValueError(f"Missing required field in config: {field}")

    # Parse LLM config
    llm_config = config_data.get('llm', {})
    if 'provider' not in llm_config or 'model' not in llm_config:
        raise ValueError("LLM config must contain 'provider' and 'model'")

    # Create WorkflowConfig
    workflow_config = WorkflowConfig(
        exp_name=config_data['exp_name'],
        tickers=config_data['tickers'],
        planner_mode=config_data.get('planner_mode', False),
        workflow_analysts=config_data['workflow_analysts'],
        llm_provider=llm_config['provider'],
        llm_model=llm_config['model'],
        initial_cash=config_data.get('initial_cash', 100000.0),
        max_positions=config_data.get('max_positions', 10)
    )

    return workflow_config


def save_config_example(output_path: str = "config/example.yaml"):
    """
    Save an example configuration file

    Args:
        output_path: Path to save example config
    """
    example_config = {
        'exp_name': 'example_experiment',
        'tickers': ['AAPL', 'MSFT', 'GOOGL'],
        'planner_mode': False,
        'workflow_analysts': [
            'technical_analyst',
            'fundamental_analyst',
            'sentiment_analyst'
        ],
        'llm': {
            'provider': 'openai',
            'model': 'gpt-4'
        },
        'initial_cash': 100000.0,
        'max_positions': 10
    }

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w') as f:
        yaml.dump(example_config, f, default_flow_style=False, sort_keys=False)

    print(f"Example configuration saved to: {output_path}")
