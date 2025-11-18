# DeepFund Quick Start Guide

This guide will help you get started with DeepFund in 5 minutes.

## Prerequisites

- Python 3.10 or higher
- An OpenAI API key (or DeepSeek/Anthropic API key)

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/HKUSTDial/DeepFund.git
cd DeepFund
```

### 2. Install dependencies

**Using uv (recommended):**
```bash
# Install uv if you haven't
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies
uv sync
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

**Using pip:**
```bash
pip install -r requirements.txt
```

**Using conda:**
```bash
conda env create -f environment.yml
conda activate deepfund
```

### 3. Set up environment variables
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```bash
OPENAI_API_KEY=sk-your-api-key-here
```

### 4. Initialize local database
```bash
cd src
python database/sqlite_setup.py
```

## Running Your First Experiment

### Basic Example
```bash
cd src
python main.py --config config/example_basic.yaml --trading-date 2024-01-15 --local-db
```

This will:
1. Fetch market data for AAPL, MSFT, GOOGL
2. Run technical, fundamental, and sentiment analysts
3. Generate trading decisions
4. Display results in a beautiful table

Expected output:
```
╭─────────────────────────────────────────────╮
│ DeepFund Trading System                     │
│ Experiment: basic_example                   │
│ Date: 2024-01-15                           │
│ Tickers: AAPL, MSFT, GOOGL                 │
╰─────────────────────────────────────────────╯

INFO     Fetching market data
INFO     Running analyst agents
INFO     Running portfolio manager

═══ Trading Decisions ═══
[Trading decisions table will appear here]

═══ Portfolio Status ═══
[Portfolio status table will appear here]

✓ DeepFund execution completed successfully!
```

## Understanding the Output

### Trading Decisions Table
Shows the AI's decision for each stock:
- **Ticker**: Stock symbol
- **Decision**: BUY, SELL, or HOLD
- **Quantity**: Number of shares
- **Price**: Current market price
- **Confidence**: AI's confidence level (0-100%)

### Portfolio Status Table
Shows your portfolio state:
- **Position**: Number of shares owned
- **Cash**: Available cash
- **Total Value**: Position value + Cash
- **Returns**: Percentage return

## Next Steps

### Try Advanced Mode with Planner
```bash
python main.py --config config/example_advanced.yaml --trading-date 2024-01-15 --local-db
```

The planner agent will intelligently select which analysts to run based on market conditions.

### Use Different LLM Provider
Edit your config file to use DeepSeek:
```yaml
llm:
  provider: "deepseek"
  model: "deepseek-chat"
```

Then add your DeepSeek API key to `.env`:
```bash
DEEPSEEK_API_KEY=your-key-here
```

### View Database Results
The results are saved in `src/assets/deepfund.db`. You can view them using:
- SQLite Browser
- VSCode SQLite extension
- Python with sqlite3

### Create Your Own Configuration
Copy one of the example configs and customize it:
```bash
cp config/example_basic.yaml config/my_experiment.yaml
```

Edit the file to:
- Change tickers
- Add/remove analysts
- Enable/disable planner mode
- Adjust LLM settings

Then run:
```bash
python main.py --config config/my_experiment.yaml --trading-date 2024-01-15 --local-db
```

## Troubleshooting

### "No module named 'openai'"
```bash
pip install openai
```

### "OPENAI_API_KEY not found"
Make sure you created `.env` file and added your API key.

### "Invalid trading date"
Use format: YYYY-MM-DD (e.g., 2024-01-15)

### Database errors
Re-initialize the database:
```bash
cd src
python database/sqlite_setup.py
```

## Tips

1. **Start with basic mode** (planner_mode: false) to understand the system
2. **Use local database** (--local-db flag) for testing
3. **Test with 1-2 tickers** first before scaling up
4. **Check the logs** for detailed execution information
5. **Review analyst prompts** in `src/graph/prompts.py` to understand their analysis

## Getting Help

- 📖 Full documentation: See [README.md](README.md)
- 🐛 Issues: Report bugs on [GitHub Issues](https://github.com/HKUSTDial/DeepFund/issues)
- 💬 Questions: Contact cli942@connect.hkust-gz.edu.cn

Happy trading! 🚀
