"""
DeepFund Main Entry Point
Orchestrates the multi-agent trading system
"""
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from util.config_loader import load_config
from util.logger import setup_logger
from util.validators import validate_trading_date, validate_tickers, validate_analyst_types
from database.db_helper import DatabaseHelper
from apis.market_data import MarketDataAPI
from agents.registry import AgentRegistry
from graph.schemas import AgentState


class DeepFund:
    """Main DeepFund orchestrator"""

    def __init__(self, config_path: str, trading_date: str, use_local_db: bool = False):
        """
        Initialize DeepFund system

        Args:
            config_path: Path to configuration file
            trading_date: Trading date (YYYY-MM-DD)
            use_local_db: Use local SQLite instead of Supabase
        """
        # Load environment variables
        load_dotenv()

        # Setup logger
        self.logger = setup_logger("deepfund")
        self.console = Console()

        # Validate inputs
        if not validate_trading_date(trading_date):
            raise ValueError(f"Invalid trading date format: {trading_date}")

        self.trading_date = trading_date

        # Load configuration
        self.logger.info(f"Loading configuration from: {config_path}")
        self.config = load_config(config_path)

        # Validate configuration
        if not validate_tickers(self.config.tickers):
            raise ValueError("Invalid tickers in configuration")
        if not validate_analyst_types(self.config.workflow_analysts):
            raise ValueError("Invalid analyst types in configuration")

        # Initialize components
        self.db = DatabaseHelper(use_local_db=use_local_db)
        self.market_data_api = MarketDataAPI()
        self.agent_registry = AgentRegistry(
            llm_provider=self.config.llm_provider,
            llm_model=self.config.llm_model
        )

        # Initialize state
        self.state = None

    def run(self):
        """Run the DeepFund trading system"""
        try:
            self.console.print(Panel.fit(
                f"[bold cyan]DeepFund Trading System[/bold cyan]\n"
                f"Experiment: {self.config.exp_name}\n"
                f"Date: {self.trading_date}\n"
                f"Tickers: {', '.join(self.config.tickers)}",
                border_style="cyan"
            ))

            # Step 1: Save configuration to database
            self.logger.info("Saving configuration to database")
            self._save_config()

            # Step 2: Initialize state
            self.logger.info("Initializing agent state")
            self._initialize_state()

            # Step 3: Fetch market data
            self.logger.info("Fetching market data")
            self._fetch_market_data()

            # Step 4: Run planner (if enabled)
            if self.config.planner_mode:
                self.logger.info("Running planner agent")
                self._run_planner()
            else:
                self.state['selected_analysts'] = self.config.workflow_analysts

            # Step 5: Run analysts
            self.logger.info("Running analyst agents")
            self._run_analysts()

            # Step 6: Run portfolio manager
            self.logger.info("Running portfolio manager")
            self._run_portfolio_manager()

            # Step 7: Save results to database
            self.logger.info("Saving results to database")
            self._save_results()

            # Step 8: Display results
            self._display_results()

            self.console.print("\n[bold green]✓ DeepFund execution completed successfully![/bold green]")

        except Exception as e:
            self.logger.error(f"Error during execution: {e}", exc_info=True)
            self.console.print(f"\n[bold red]✗ Error: {e}[/bold red]")
            sys.exit(1)

    def _save_config(self):
        """Save configuration to database"""
        config_data = {
            'exp_name': self.config.exp_name,
            'tickers': self.config.tickers,
            'planner_mode': self.config.planner_mode,
            'workflow_analysts': self.config.workflow_analysts,
            'llm_provider': self.config.llm_provider,
            'llm_model': self.config.llm_model
        }
        self.db.insert_config(config_data)

    def _initialize_state(self):
        """Initialize agent state"""
        self.state = AgentState(
            exp_name=self.config.exp_name,
            trading_date=self.trading_date,
            tickers=self.config.tickers,
            planner_mode=self.config.planner_mode,
            workflow_analysts=self.config.workflow_analysts,
            llm_provider=self.config.llm_provider,
            llm_model=self.config.llm_model
        ).dict()

    def _fetch_market_data(self):
        """Fetch market data for all tickers"""
        market_data = {}

        with self.console.status("[bold green]Fetching market data...") as status:
            for ticker in self.config.tickers:
                status.update(f"[bold green]Fetching data for {ticker}...")
                data = self.market_data_api.get_market_data(
                    ticker=ticker,
                    trading_date=self.trading_date
                )
                market_data[ticker] = data

        self.state['market_data'] = market_data

    def _run_planner(self):
        """Run planner agent"""
        planner = self.agent_registry.get_planner()
        self.state = planner.process(self.state)

    def _run_analysts(self):
        """Run analyst agents"""
        selected_analysts = self.state.get('selected_analysts', [])

        with self.console.status("[bold green]Running analyst agents...") as status:
            for analyst_type in selected_analysts:
                status.update(f"[bold green]Running {analyst_type}...")
                analyst = self.agent_registry.get_analyst(analyst_type)
                self.state = analyst.process(self.state)

    def _run_portfolio_manager(self):
        """Run portfolio manager"""
        portfolio_manager = self.agent_registry.get_portfolio_manager()
        self.state = portfolio_manager.process(self.state)

    def _save_results(self):
        """Save results to database"""
        # Save signals
        for signal in self.state.get('signals', []):
            signal_data = {
                'exp_name': self.config.exp_name,
                'trading_date': self.trading_date,
                'ticker': signal.ticker if hasattr(signal, 'ticker') else signal['ticker'],
                'analyst_name': signal.analyst_name if hasattr(signal, 'analyst_name') else signal['analyst_name'],
                'signal_type': signal.signal_type if hasattr(signal, 'signal_type') else signal['signal_type'],
                'signal_value': signal.signal_value if hasattr(signal, 'signal_value') else signal['signal_value'],
                'analysis': signal.analysis if hasattr(signal, 'analysis') else signal['analysis'],
                'confidence': signal.confidence if hasattr(signal, 'confidence') else signal['confidence']
            }
            self.db.insert_signal(signal_data)

        # Save decisions
        for decision in self.state.get('decisions', []):
            decision_data = {
                'exp_name': self.config.exp_name,
                'trading_date': self.trading_date,
                'ticker': decision.ticker if hasattr(decision, 'ticker') else decision['ticker'],
                'decision_type': decision.decision_type if hasattr(decision, 'decision_type') else decision['decision_type'],
                'quantity': decision.quantity if hasattr(decision, 'quantity') else decision['quantity'],
                'price': decision.price if hasattr(decision, 'price') else decision['price'],
                'reasoning': decision.reasoning if hasattr(decision, 'reasoning') else decision['reasoning'],
                'confidence': decision.confidence if hasattr(decision, 'confidence') else decision['confidence']
            }
            self.db.insert_decision(decision_data)

        # Save portfolio updates
        for ticker, portfolio_update in self.state.get('portfolio', {}).items():
            portfolio_data = {
                'exp_name': self.config.exp_name,
                'trading_date': self.trading_date,
                'ticker': ticker,
                'position': portfolio_update.position if hasattr(portfolio_update, 'position') else portfolio_update['position'],
                'cash': portfolio_update.cash if hasattr(portfolio_update, 'cash') else portfolio_update['cash'],
                'total_value': portfolio_update.total_value if hasattr(portfolio_update, 'total_value') else portfolio_update['total_value'],
                'returns': portfolio_update.returns if hasattr(portfolio_update, 'returns') else portfolio_update['returns']
            }
            self.db.insert_portfolio(portfolio_data)

    def _display_results(self):
        """Display results in console"""
        self.console.print("\n[bold cyan]═══ Trading Decisions ═══[/bold cyan]")

        # Decisions table
        decisions_table = Table(show_header=True, header_style="bold magenta")
        decisions_table.add_column("Ticker", style="cyan")
        decisions_table.add_column("Decision", style="yellow")
        decisions_table.add_column("Quantity", style="green")
        decisions_table.add_column("Price", style="blue")
        decisions_table.add_column("Confidence", style="magenta")

        for decision in self.state.get('decisions', []):
            decisions_table.add_row(
                decision.ticker if hasattr(decision, 'ticker') else decision['ticker'],
                decision.decision_type if hasattr(decision, 'decision_type') else decision['decision_type'],
                f"{decision.quantity if hasattr(decision, 'quantity') else decision['quantity']:.2f}",
                f"${decision.price if hasattr(decision, 'price') else decision['price']:.2f}",
                f"{(decision.confidence if hasattr(decision, 'confidence') else decision['confidence']) * 100:.1f}%"
            )

        self.console.print(decisions_table)

        # Portfolio table
        self.console.print("\n[bold cyan]═══ Portfolio Status ═══[/bold cyan]")
        portfolio_table = Table(show_header=True, header_style="bold magenta")
        portfolio_table.add_column("Ticker", style="cyan")
        portfolio_table.add_column("Position", style="yellow")
        portfolio_table.add_column("Cash", style="green")
        portfolio_table.add_column("Total Value", style="blue")
        portfolio_table.add_column("Returns", style="magenta")

        for ticker, portfolio_update in self.state.get('portfolio', {}).items():
            portfolio_table.add_row(
                ticker,
                f"{portfolio_update.position if hasattr(portfolio_update, 'position') else portfolio_update['position']:.2f}",
                f"${portfolio_update.cash if hasattr(portfolio_update, 'cash') else portfolio_update['cash']:.2f}",
                f"${portfolio_update.total_value if hasattr(portfolio_update, 'total_value') else portfolio_update['total_value']:.2f}",
                f"{(portfolio_update.returns if hasattr(portfolio_update, 'returns') else portfolio_update['returns']) * 100:.2f}%"
            )

        self.console.print(portfolio_table)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="DeepFund - AI-Powered Fund Investment System"
    )
    parser.add_argument(
        "--config",
        type=str,
        required=True,
        help="Path to configuration YAML file"
    )
    parser.add_argument(
        "--trading-date",
        type=str,
        required=True,
        help="Trading date in YYYY-MM-DD format"
    )
    parser.add_argument(
        "--local-db",
        action="store_true",
        help="Use local SQLite database instead of Supabase"
    )

    args = parser.parse_args()

    # Run DeepFund
    deepfund = DeepFund(
        config_path=args.config,
        trading_date=args.trading_date,
        use_local_db=args.local_db
    )
    deepfund.run()


if __name__ == "__main__":
    main()
