-- DeepFund Database Schema for Supabase
-- This schema defines the core tables for the DeepFund trading system

-- Config table: Store user-defined configurations
CREATE TABLE IF NOT EXISTS config (
    id SERIAL PRIMARY KEY,
    exp_name VARCHAR(255) UNIQUE NOT NULL,
    tickers TEXT[] NOT NULL,
    planner_mode BOOLEAN DEFAULT FALSE,
    workflow_analysts TEXT[] NOT NULL,
    llm_provider VARCHAR(100) NOT NULL,
    llm_model VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Portfolio table: Record portfolio updates
CREATE TABLE IF NOT EXISTS portfolio (
    id SERIAL PRIMARY KEY,
    exp_name VARCHAR(255) NOT NULL,
    trading_date DATE NOT NULL,
    ticker VARCHAR(20) NOT NULL,
    position DECIMAL(20, 8) DEFAULT 0,
    cash DECIMAL(20, 2) DEFAULT 0,
    total_value DECIMAL(20, 2) DEFAULT 0,
    returns DECIMAL(10, 4) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE,
    UNIQUE(exp_name, trading_date, ticker)
);

-- Decision table: Record trading decisions from managers
CREATE TABLE IF NOT EXISTS decision (
    id SERIAL PRIMARY KEY,
    exp_name VARCHAR(255) NOT NULL,
    trading_date DATE NOT NULL,
    ticker VARCHAR(20) NOT NULL,
    decision_type VARCHAR(20) NOT NULL CHECK (decision_type IN ('BUY', 'SELL', 'HOLD')),
    quantity DECIMAL(20, 8) DEFAULT 0,
    price DECIMAL(20, 4) DEFAULT 0,
    reasoning TEXT,
    confidence DECIMAL(5, 2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE
);

-- Signal table: Record signals generated from analysts
CREATE TABLE IF NOT EXISTS signal (
    id SERIAL PRIMARY KEY,
    exp_name VARCHAR(255) NOT NULL,
    trading_date DATE NOT NULL,
    ticker VARCHAR(20) NOT NULL,
    analyst_name VARCHAR(100) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    signal_value TEXT,
    analysis TEXT,
    confidence DECIMAL(5, 2) DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (exp_name) REFERENCES config(exp_name) ON DELETE CASCADE
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_portfolio_exp_date ON portfolio(exp_name, trading_date);
CREATE INDEX IF NOT EXISTS idx_decision_exp_date ON decision(exp_name, trading_date);
CREATE INDEX IF NOT EXISTS idx_signal_exp_date ON signal(exp_name, trading_date);
CREATE INDEX IF NOT EXISTS idx_signal_analyst ON signal(analyst_name);

-- Create updated_at trigger for config table
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_config_updated_at BEFORE UPDATE ON config
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
