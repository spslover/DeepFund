"""
Database Helper for DeepFund
Provides unified interface for both SQLite and Supabase databases
"""
import os
import json
import sqlite3
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path


class DatabaseHelper:
    """Unified database interface for DeepFund"""

    def __init__(self, use_local_db: bool = False):
        """
        Initialize database connection

        Args:
            use_local_db: If True, use SQLite; otherwise use Supabase
        """
        self.use_local_db = use_local_db

        if use_local_db:
            self._init_sqlite()
        else:
            self._init_supabase()

    def _init_sqlite(self):
        """Initialize SQLite connection"""
        db_path = Path(__file__).parent.parent / "assets" / "deepfund.db"

        if not db_path.exists():
            from .sqlite_setup import create_sqlite_database
            create_sqlite_database()

        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    def _init_supabase(self):
        """Initialize Supabase connection"""
        try:
            from supabase import create_client, Client

            url = os.getenv("SUPABASE_URL")
            key = os.getenv("SUPABASE_KEY")

            if not url or not key:
                raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set in environment")

            self.supabase: Client = create_client(url, key)
        except ImportError:
            raise ImportError("supabase package not installed. Run: pip install supabase")

    def insert_config(self, config_data: Dict[str, Any]) -> bool:
        """Insert experiment configuration"""
        if self.use_local_db:
            return self._sqlite_insert_config(config_data)
        else:
            return self._supabase_insert_config(config_data)

    def _sqlite_insert_config(self, config_data: Dict[str, Any]) -> bool:
        """Insert config into SQLite"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO config
                (exp_name, tickers, planner_mode, workflow_analysts, llm_provider, llm_model)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                config_data['exp_name'],
                json.dumps(config_data['tickers']),
                1 if config_data['planner_mode'] else 0,
                json.dumps(config_data['workflow_analysts']),
                config_data['llm_provider'],
                config_data['llm_model']
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting config: {e}")
            return False

    def _supabase_insert_config(self, config_data: Dict[str, Any]) -> bool:
        """Insert config into Supabase"""
        try:
            self.supabase.table('config').upsert(config_data).execute()
            return True
        except Exception as e:
            print(f"Error inserting config: {e}")
            return False

    def insert_signal(self, signal_data: Dict[str, Any]) -> bool:
        """Insert analyst signal"""
        if self.use_local_db:
            return self._sqlite_insert_signal(signal_data)
        else:
            return self._supabase_insert_signal(signal_data)

    def _sqlite_insert_signal(self, signal_data: Dict[str, Any]) -> bool:
        """Insert signal into SQLite"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO signal
                (exp_name, trading_date, ticker, analyst_name, signal_type, signal_value, analysis, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                signal_data['exp_name'],
                signal_data['trading_date'],
                signal_data['ticker'],
                signal_data['analyst_name'],
                signal_data['signal_type'],
                signal_data.get('signal_value', ''),
                signal_data.get('analysis', ''),
                signal_data.get('confidence', 0.0)
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting signal: {e}")
            return False

    def _supabase_insert_signal(self, signal_data: Dict[str, Any]) -> bool:
        """Insert signal into Supabase"""
        try:
            self.supabase.table('signal').insert(signal_data).execute()
            return True
        except Exception as e:
            print(f"Error inserting signal: {e}")
            return False

    def insert_decision(self, decision_data: Dict[str, Any]) -> bool:
        """Insert trading decision"""
        if self.use_local_db:
            return self._sqlite_insert_decision(decision_data)
        else:
            return self._supabase_insert_decision(decision_data)

    def _sqlite_insert_decision(self, decision_data: Dict[str, Any]) -> bool:
        """Insert decision into SQLite"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO decision
                (exp_name, trading_date, ticker, decision_type, quantity, price, reasoning, confidence)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                decision_data['exp_name'],
                decision_data['trading_date'],
                decision_data['ticker'],
                decision_data['decision_type'],
                decision_data.get('quantity', 0.0),
                decision_data.get('price', 0.0),
                decision_data.get('reasoning', ''),
                decision_data.get('confidence', 0.0)
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting decision: {e}")
            return False

    def _supabase_insert_decision(self, decision_data: Dict[str, Any]) -> bool:
        """Insert decision into Supabase"""
        try:
            self.supabase.table('decision').insert(decision_data).execute()
            return True
        except Exception as e:
            print(f"Error inserting decision: {e}")
            return False

    def insert_portfolio(self, portfolio_data: Dict[str, Any]) -> bool:
        """Insert portfolio update"""
        if self.use_local_db:
            return self._sqlite_insert_portfolio(portfolio_data)
        else:
            return self._supabase_insert_portfolio(portfolio_data)

    def _sqlite_insert_portfolio(self, portfolio_data: Dict[str, Any]) -> bool:
        """Insert portfolio into SQLite"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO portfolio
                (exp_name, trading_date, ticker, position, cash, total_value, returns)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                portfolio_data['exp_name'],
                portfolio_data['trading_date'],
                portfolio_data['ticker'],
                portfolio_data.get('position', 0.0),
                portfolio_data.get('cash', 0.0),
                portfolio_data.get('total_value', 0.0),
                portfolio_data.get('returns', 0.0)
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting portfolio: {e}")
            return False

    def _supabase_insert_portfolio(self, portfolio_data: Dict[str, Any]) -> bool:
        """Insert portfolio into Supabase"""
        try:
            self.supabase.table('portfolio').upsert(portfolio_data).execute()
            return True
        except Exception as e:
            print(f"Error inserting portfolio: {e}")
            return False

    def get_signals(self, exp_name: str, trading_date: str, ticker: Optional[str] = None) -> List[Dict]:
        """Get signals for a specific experiment and date"""
        if self.use_local_db:
            return self._sqlite_get_signals(exp_name, trading_date, ticker)
        else:
            return self._supabase_get_signals(exp_name, trading_date, ticker)

    def _sqlite_get_signals(self, exp_name: str, trading_date: str, ticker: Optional[str] = None) -> List[Dict]:
        """Get signals from SQLite"""
        cursor = self.conn.cursor()

        if ticker:
            cursor.execute("""
                SELECT * FROM signal
                WHERE exp_name = ? AND trading_date = ? AND ticker = ?
            """, (exp_name, trading_date, ticker))
        else:
            cursor.execute("""
                SELECT * FROM signal
                WHERE exp_name = ? AND trading_date = ?
            """, (exp_name, trading_date))

        return [dict(row) for row in cursor.fetchall()]

    def _supabase_get_signals(self, exp_name: str, trading_date: str, ticker: Optional[str] = None) -> List[Dict]:
        """Get signals from Supabase"""
        query = self.supabase.table('signal').select('*').eq('exp_name', exp_name).eq('trading_date', trading_date)

        if ticker:
            query = query.eq('ticker', ticker)

        result = query.execute()
        return result.data if result.data else []

    def close(self):
        """Close database connection"""
        if self.use_local_db and hasattr(self, 'conn'):
            self.conn.close()
