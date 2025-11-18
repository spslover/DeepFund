"""
SQLite Database Setup for DeepFund
Creates local SQLite database with all required tables
"""
import sqlite3
from pathlib import Path


def create_sqlite_database(db_path: str = "assets/deepfund.db"):
    """Create SQLite database with DeepFund schema"""

    # Ensure assets directory exists
    db_file = Path(__file__).parent.parent / db_path
    db_file.parent.mkdir(parents=True, exist_ok=True)

    # Connect to database (creates if doesn't exist)
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Config table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS config (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exp_name TEXT UNIQUE NOT NULL,
            tickers TEXT NOT NULL,
            planner_mode INTEGER DEFAULT 0,
            workflow_analysts TEXT NOT NULL,
            llm_provider TEXT NOT NULL,
            llm_model TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Portfolio table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exp_name TEXT NOT NULL,
            trading_date DATE NOT NULL,
            ticker TEXT NOT NULL,
            position REAL DEFAULT 0,
            cash REAL DEFAULT 0,
            total_value REAL DEFAULT 0,
            returns REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE,
            UNIQUE(exp_name, trading_date, ticker)
        )
    """)

    # Decision table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decision (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exp_name TEXT NOT NULL,
            trading_date DATE NOT NULL,
            ticker TEXT NOT NULL,
            decision_type TEXT NOT NULL CHECK (decision_type IN ('BUY', 'SELL', 'HOLD')),
            quantity REAL DEFAULT 0,
            price REAL DEFAULT 0,
            reasoning TEXT,
            confidence REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE
        )
    """)

    # Signal table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS signal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exp_name TEXT NOT NULL,
            trading_date DATE NOT NULL,
            ticker TEXT NOT NULL,
            analyst_name TEXT NOT NULL,
            signal_type TEXT NOT NULL,
            signal_value TEXT,
            analysis TEXT,
            confidence REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE
        )
    """)

    # Create indexes
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_portfolio_exp_date ON portfolio(exp_name, trading_date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_decision_exp_date ON decision(exp_name, trading_date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_signal_exp_date ON signal(exp_name, trading_date)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_signal_analyst ON signal(analyst_name)")

    # Create trigger for updated_at
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS update_config_updated_at
        AFTER UPDATE ON config
        BEGIN
            UPDATE config SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
        END
    """)

    conn.commit()
    conn.close()

    print(f"✓ SQLite database created successfully at: {db_file}")
    return str(db_file)


if __name__ == "__main__":
    create_sqlite_database()
