# Expected Output Example

When you run DeepFund with a configuration, you should see output similar to this:

## Console Output

```
╭─────────────────────────────────────────────╮
│ DeepFund Trading System                     │
│ Experiment: basic_example                   │
│ Date: 2024-01-15                           │
│ Tickers: AAPL, MSFT, GOOGL                 │
╰─────────────────────────────────────────────╯

INFO     Saving configuration to database
INFO     Initializing agent state
INFO     Fetching market data
INFO     Running analyst agents
INFO     Running portfolio manager
INFO     Saving results to database

═══ Trading Decisions ═══
┏━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━┓
┃ Ticker ┃ Decision ┃ Quantity ┃ Price  ┃ Confidence ┃
┡━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━┩
│ AAPL   │ BUY      │ 50.00    │ $185.50│ 75.5%      │
│ MSFT   │ HOLD     │ 0.00     │ $378.25│ 60.0%      │
│ GOOGL  │ BUY      │ 30.00    │ $140.75│ 70.2%      │
└────────┴──────────┴──────────┴────────┴────────────┘

═══ Portfolio Status ═══
┏━━━━━━━━┳━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━┓
┃ Ticker ┃ Position ┃ Cash      ┃ Total Value ┃ Returns ┃
┡━━━━━━━━╇━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━┩
│ AAPL   │ 50.00    │ $24,058.33│ $33,333.33  │ 0.12%   │
│ MSFT   │ 0.00     │ $33,333.33│ $33,333.33  │ 0.00%   │
│ GOOGL  │ 30.00    │ $29,110.83│ $33,333.33  │ 0.08%   │
└────────┴──────────┴───────────┴─────────────┴─────────┘

✓ DeepFund execution completed successfully!
```

## Database Records

After execution, the following tables will be populated:

### Config Table
- Stores experiment configuration
- One record per unique experiment name

### Signal Table
- Stores analyst signals
- Multiple records per ticker (one per analyst)
- Example: Technical Analyst generates "BULLISH" signal for AAPL

### Decision Table
- Stores portfolio manager decisions
- One record per ticker
- Contains: BUY/SELL/HOLD decision with reasoning

### Portfolio Table
- Stores portfolio state
- One record per ticker per trading date
- Tracks positions, cash, total value, and returns
