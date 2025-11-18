# 💰💰 DeepFund 🔥🔥

[![arXiv](https://img.shields.io/badge/arXiv-2505.11065-b31b1b.svg)](https://arxiv.org/abs/2505.11065)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

**Will LLMs Be Professional At Fund Investment?**

This project serves as an ideal solution to the above key question. We evaluate the trading capability of LLM across various financial markets given a unified environment. The LLM shall ingest external information, drive a multi-agent system, and make trading decisions. The LLM performance will be presented in a trading arena view across various dimensions.

<p align="center">
  <img src="./image/arena.png" alt="Arena" width="80%" />
</p>

> 🏁 Car-racing is for illustration only. LLM performance is subject to the real market.
> ‼️ This project is for research purposes only, it **DOES NOT TRADE**.

## Updates

- **2025-10**: Check out the latest news about DeepFund on [QuantML](link) and [SyncedTech(机器之心)](link). Besides, our project won the **Best Open-source Award (最佳开源项目)** in AI Agent 2025 competition.
- **2025-09**: Our project paper is accepted by **NeurIPS 2025** as a poster.
- **2025-08**: Our vision paper is accepted by **IJCAI 2025 FinLLM Workshop** with **Oral Paper Award**.
- **2025-06**: DeepFund & Arena Leaderboard is available for demonstration.
- **2025-05**: Our project paper is released on arXiv.

## Contact Us

This project aims to be a long-term research project. We are adding more particular analysts, expanding market coverage and building dashboard to deliver fresh insights.

- **General Inquiries**: Mr. Changlun Li, cli942[at]connect.hkust-gz.edu.cn
- **Research Collaboration**: Prof. Yuyu Luo, yuyuluo[at]hkust-gz.edu.cn

## Framework

<p align="center">
  <img src="./image/framework.png" alt="Framework" width="80%" />
</p>

The DeepFund system consists of:
- **Planner Agent**: Orchestrates which analysts to run based on market conditions (optional)
- **Analyst Agents**: Specialized agents for technical, fundamental, sentiment, risk, macro, and quantitative analysis
- **Portfolio Manager**: Makes trading decisions based on analyst signals
- **Database Layer**: Tracks configuration, signals, decisions, and portfolio state
- **Market Data API**: Fetches real-time and historical market data

## Setup Environment

### Choose an environment manager:

**Option 1: Using Anaconda**
1. Install Conda (if not already installed): Go to [anaconda.com/download](https://www.anaconda.com/download)

**Option 2: Using uv**
1. Install uv (if not already installed): Go to [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/)

### Clone the repository:

```bash
git clone https://github.com/HKUSTDial/DeepFund.git
cd DeepFund
```

### Create a virtual environment:

**If you are using Anaconda:**
```bash
conda env create -f environment.yml
conda activate deepfund
```

**If you are using uv:**
```bash
uv sync  # detects pyproject.toml, creates venv at project root, and installs dependencies
source .venv/bin/activate  # or .venv\Scripts\activate for Windows
```

### Set up environment variables:

```bash
# Create .env file for your API keys (OpenAI, DeepSeek, etc.)
cp .env.example .env
```

Edit `.env` and add your API keys:
```bash
OPENAI_API_KEY=your_openai_api_key_here
DEEPSEEK_API_KEY=your_deepseek_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Database (if using Supabase)
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here

# Financial Data APIs (optional)
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
FINNHUB_API_KEY=your_finnhub_key_here
POLYGON_API_KEY=your_polygon_key_here
```

## Connect to Database

To better track the system performance, DeepFund uses a database to timely monitor the trading status. Besides, it also stores the LLM reasoning results for future analysis and traceback.

### Option 1: Use Supabase (Recommended)

DeepFund connects to Supabase by default.

- Supabase is a PostgreSQL-compatible Cloud Database
- You can create a free account on [Supabase website](https://supabase.com)
- Refer to `src/database/supabase_setup.sql` to create the tables
- Update the `SUPABASE_URL` and `SUPABASE_KEY` in `.env` file

### Option 2: Use SQLite (Local)

SQLite is a lightweight database that stores data locally.

Run the following command to create a SQLite database:
```bash
cd src
python database/sqlite_setup.py
```

You may need to install VSCode Extension **SQLite Viewer** to explore the database.
- Path: `src/assets/deepfund.db`

### Relation Diagram

DeepFund system gets supported by four elementary tables:

- **Config**: store user-defined configurations
- **Portfolio**: record the portfolio updates
- **Decision**: record the trading decisions from managers
- **Signal**: record the signals generated from analysts

<p align="center">
  <img src="./image/db_schema.gif" alt="DeepFund ERD" width="80%" />
</p>

## Running the System

Enter the src directory and run the main.py file with configuration:

```bash
cd src
python main.py --config config/example_basic.yaml --trading-date 2024-01-15
```

**Command line arguments:**
- `--config`: Path to YAML configuration file (required)
- `--trading-date`: Trading date in YYYY-MM-DD format (required)
- `--local-db`: Use local SQLite instead of Supabase (optional)

**Example with local database:**
```bash
python main.py --config config/example_basic.yaml --trading-date 2024-01-15 --local-db
```

**Note**: `trading-date` coordinates the trading date for the system. It can be set to historical trading date till the last trading date. As the portfolio is updated daily, client must use it in chronological order to replay the trading history.

## Configurations

Configs are saved in `src/config`. Below is a config template:

```yaml
# Deep Fund Configuration
exp_name: "my_unique_exp_name"

# Trading settings
tickers:
  - AAPL
  - MSFT
  - GOOGL

# Analysts to run, refer to graph/constants.py
planner_mode: false
workflow_analysts:
  - technical_analyst
  - fundamental_analyst
  - sentiment_analyst

# LLM model settings, refer to llm/inference.py
llm:
  provider: "openai"  # openai, deepseek, anthropic, azure
  model: "gpt-4"
```

### Planner Mode

We use `planner_mode` configs to switch the mode:

- **True**: Planner agent orchestrates which analysts to run from `workflow_analysts`.
- **False**: All workflow analysts are running in parallel without orchestration.

### Remarks

- `exp_name` is unique identifier for each experiment. You shall use another one for different experiments when configs are changed.
- Specify `--local-db` flag to use SQLite. Otherwise, DeepFund connects to Supabase by default.

## Available Analysts

DeepFund includes the following analyst types:

1. **Technical Analyst** (`technical_analyst`)
   - Analyzes price movements, trends, and technical indicators
   - Signals: trend, momentum, support/resistance, volume

2. **Fundamental Analyst** (`fundamental_analyst`)
   - Analyzes company financials, earnings, and valuation metrics
   - Signals: earnings, valuation, growth, profitability

3. **Sentiment Analyst** (`sentiment_analyst`)
   - Analyzes market sentiment from news and social media
   - Signals: news sentiment, social sentiment, market mood

4. **Risk Analyst** (`risk_analyst`)
   - Analyzes portfolio risk, volatility, and correlation
   - Signals: volatility, correlation, risk metrics

5. **Macro Analyst** (`macro_analyst`)
   - Analyzes macroeconomic indicators and market conditions
   - Signals: economic indicators, market regime, sector rotation

6. **Quantitative Analyst** (`quantitative_analyst`)
   - Applies quantitative models and statistical analysis
   - Signals: factor exposure, statistical signals, quantitative models

## Project Structure

```
deepfund/
├── src/
│   ├── main.py                   # Main entry point
│   ├── agents/                   # Agent build and registry
│   │   ├── base_agent.py
│   │   ├── analyst_agent.py
│   │   ├── planner_agent.py
│   │   ├── portfolio_manager.py
│   │   └── registry.py
│   ├── apis/                     # APIs for external financial data
│   │   └── market_data.py
│   ├── config/                   # Configuration files
│   │   ├── example_basic.yaml
│   │   ├── example_advanced.yaml
│   │   └── example_deepseek.yaml
│   ├── database/                 # Database setup and helper
│   │   ├── supabase_setup.sql
│   │   ├── sqlite_setup.py
│   │   └── db_helper.py
│   ├── example/                  # Expected output
│   │   └── expected_output.md
│   ├── graph/                    # Workflow, prompt, and schema
│   │   ├── constants.py
│   │   ├── schemas.py
│   │   └── prompts.py
│   ├── llm/                      # LLM providers
│   │   └── inference.py
│   └── util/                     # Utility functions and helpers
│       ├── config_loader.py
│       ├── logger.py
│       └── validators.py
├── environment.yml               # For Conda
├── pyproject.toml               # For uv and pip
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
└── README.md                    # Project documentation
```

## Example Usage

### Basic Example (No Planner)

```bash
cd src
python main.py --config config/example_basic.yaml --trading-date 2024-01-15 --local-db
```

This runs all specified analysts in parallel and makes trading decisions.

### Advanced Example (With Planner)

```bash
cd src
python main.py --config config/example_advanced.yaml --trading-date 2024-01-15
```

This uses the planner agent to dynamically select which analysts to run based on market conditions.

### Using DeepSeek LLM

```bash
cd src
python main.py --config config/example_deepseek.yaml --trading-date 2024-01-15 --local-db
```

This example uses DeepSeek as the LLM provider instead of OpenAI.

## Supported LLM Providers

- **OpenAI**: GPT-4, GPT-3.5-turbo, etc.
- **DeepSeek**: deepseek-chat, deepseek-coder
- **Anthropic**: Claude-3, Claude-2
- **Azure OpenAI**: All Azure-hosted OpenAI models

Configure the provider in your config file:
```yaml
llm:
  provider: "openai"  # or "deepseek", "anthropic", "azure"
  model: "gpt-4"      # model name
```

## Adding New Analysts

To add a new analyst type:

1. Define the analyst in `src/graph/constants.py`:
```python
ANALYST_TYPES = {
    "my_new_analyst": {
        "name": "My New Analyst",
        "description": "Description of what this analyst does",
        "signals": ["signal_type_1", "signal_type_2"]
    }
}
```

2. Add a prompt template in `src/graph/prompts.py`

3. Add the analyst to your config file:
```yaml
workflow_analysts:
  - my_new_analyst
```

## Acknowledgements

The project gets inspiration and support from the following projects:

- [AI Hedge Fund](https://github.com/virattt/ai-hedge-fund) - An AI Hedge Fund Team
- [LangGraph](https://github.com/langchain-ai/langgraph) - Tutorial on Workflows and Agents
- [OpenManus](https://github.com/aiwaves-cn/agents) - An open-source framework for building general AI agents
- [Supabase](https://supabase.com) - The Open Source Firebase Alternative
- [Cursor AI](https://cursor.sh) - The AI Code Editor

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=HKUSTDial/DeepFund&type=Date)](https://star-history.com/#HKUSTDial/DeepFund&Date)

## Citation

If you find it useful, please cite it as follows:

### Project Paper
```bibtex
@misc{li2025timetravel,
      title={Time Travel is Cheating: Going Live with DeepFund for Real-Time Fund Investment Benchmarking},
      author={Changlun Li and Yao Shi and Chen Wang and Qiqi Duan and Runke Ruan and Weijie Huang and Haonan Long and Lijun Huang and Nan Tang and Yuyu Luo},
      year={2025},
      eprint={2505.11065},
      archivePrefix={arXiv},
      primaryClass={cs.CE},
      url={https://arxiv.org/abs/2505.11065},
}
```

### Vision Paper
```bibtex
@misc{li2025deepfund,
      title={DeepFund: Will LLM be Professional at Fund Investment? A Live Arena Perspective},
      author={Changlun Li and Yao Shi and Yuyu Luo and Nan Tang},
      year={2025},
      eprint={2503.18313},
      archivePrefix={arXiv},
      primaryClass={cs.MA},
      url={https://arxiv.org/abs/2503.18313},
}
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

⚠️ **This project is for research purposes only. It does NOT trade real money.**

The predictions and decisions made by the AI agents should not be considered as financial advice. Always consult with a qualified financial advisor before making investment decisions.
