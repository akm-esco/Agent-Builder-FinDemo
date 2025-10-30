import csv
import json
import random
from datetime import datetime, timedelta
from collections import defaultdict

# Read account information to align trade volumes with portfolio values
print("Reading account information to align trade data...")
account_info = {}
with open('account_information.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        account_info[row['account_id']] = {
            'portfolio_value': float(row['portfolio_value']),
            'risk_profile': row['risk_profile'],
            'account_type': row['account_type'],
            'age': int(row['age']),
            'account_opened_date': row['account_opened_date']
        }

print(f"Loaded {len(account_info)} accounts from account information")

# Read account IDs and associated stocks from email dataset
print("Reading email dataset to extract accounts and mentioned assets...")
account_stocks = defaultdict(set)
account_industries = defaultdict(set)
account_email_dates = defaultdict(list)

with open('wealth_management_emails.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        account_id = row['account_id']
        # Parse assets mentioned
        assets = [asset.strip() for asset in row['assets_mentioned'].split(',')]
        for asset in assets:
            # Only add if it looks like a stock symbol (all caps, short)
            if asset.isupper() and len(asset) <= 5 and not any(word in asset.lower() for word in ['bond', 'treasury']):
                account_stocks[account_id].add(asset)
        
        # Parse industries
        industries = [ind.strip() for ind in row['industries_mentioned'].split(',')]
        for industry in industries:
            account_industries[account_id].add(industry)
        
        # Store email dates for realistic trade timing
        account_email_dates[account_id].append(row['date'])

print(f"Found {len(account_stocks)} accounts with stock mentions")

# Additional stock symbols to fill out portfolios
ALL_STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "JPM", "BAC", "WFC",
    "JNJ", "PFE", "UNH", "XOM", "CVX", "KO", "PEP", "DIS", "NFLX", "AMD",
    "INTC", "CSCO", "V", "MA", "GS", "MS", "C", "BRK.B", "VZ", "T",
    "ORCL", "CRM", "ADBE", "PYPL", "IBM", "QCOM", "TXN", "AVGO", "SBUX", "NKE",
    "MCD", "HD", "LOW", "WMT", "TGT", "COST", "BA", "CAT", "DE", "MMM",
    "HON", "UNP", "UPS", "FDX", "LMT", "RTX", "NOC", "MRK", "ABBV", "BMY",
    "GILD", "AMGN", "CVS", "CI", "HUM", "ISRG", "SYK", "MDT", "ABT", "TMO"
]

# ETFs
ETFS = [
    "SPY", "QQQ", "IWM", "VTI", "VOO", "VEA", "VWO", "AGG", "BND", "TLT",
    "GLD", "SLV", "XLE", "XLF", "XLK", "XLV", "VIG", "SCHD", "VYM", "VXUS",
    "EFA", "EEM", "LQD", "HYG", "MUB", "VNQ", "IEMG", "VCIT", "BNDX", "VTIP"
]

TRADE_TYPES = ["Market Order", "Limit Order", "Stop Loss", "Stop Limit"]
TRADE_ACTIONS = ["Buy", "Sell"]
TRADE_STATUSES = ["Executed", "Pending", "Cancelled", "Partially Filled"]

# Realistic price ranges for different stock categories
PRICE_RANGES = {
    "high_price": (200, 3500),    # GOOGL, AMZN, NVDA, TSLA
    "mid_price": (50, 200),       # Most stocks
    "low_price": (10, 50),        # Some stocks
    "etf_price": (20, 500),       # ETFs
}

def get_stock_price_range(symbol):
    """Get realistic price range for a stock symbol"""
    high_price_stocks = ["GOOGL", "AMZN", "TSLA", "NVDA", "BRK.B", "GOOG", "BKNG"]
    low_price_stocks = ["T", "F", "GE", "BAC", "C", "PFE", "INTC", "VZ"]
    
    if symbol in high_price_stocks:
        return PRICE_RANGES["high_price"]
    elif symbol in low_price_stocks:
        return PRICE_RANGES["low_price"]
    elif symbol in ETFS:
        return PRICE_RANGES["etf_price"]
    else:
        return PRICE_RANGES["mid_price"]

def generate_trade_price(symbol, trade_date):
    """Generate a realistic price for a stock on a given date"""
    min_price, max_price = get_stock_price_range(symbol)
    base_price = random.uniform(min_price, max_price)
    
    # Add some date-based variation (simulate market movement)
    days_ago = (datetime.now().date() - trade_date).days
    volatility = random.uniform(-0.02, 0.02)  # ±2% daily variation
    price_adjustment = 1 + (volatility * (days_ago / 30))  # Compound over time
    
    price = base_price * price_adjustment
    
    # Round to 2 decimal places
    return round(max(0.01, price), 2)

def calculate_commission(trade_value, trade_type):
    """Calculate commission based on trade value and type"""
    # Most brokers now have $0 commissions, but some charge for certain order types
    if trade_type in ["Stop Loss", "Stop Limit"]:
        return round(random.uniform(0, 10), 2)
    else:
        # Mix of $0 and small commissions
        return 0 if random.random() < 0.85 else round(random.uniform(0, 6.95), 2)

def generate_trade_quantity(price, account_portfolio_value, risk_profile='Moderate'):
    """Generate a realistic quantity based on price, account size, and risk profile"""
    
    # Trade size as % of portfolio varies by risk profile
    risk_based_ranges = {
        'Conservative': (0.005, 0.02),  # 0.5% to 2%
        'Moderately Conservative': (0.01, 0.03),  # 1% to 3%
        'Moderate': (0.01, 0.05),  # 1% to 5%
        'Moderately Aggressive': (0.02, 0.08),  # 2% to 8%
        'Aggressive': (0.03, 0.12)  # 3% to 12%
    }
    
    min_pct, max_pct = risk_based_ranges.get(risk_profile, (0.01, 0.05))
    trade_size_pct = random.uniform(min_pct, max_pct)
    trade_value = account_portfolio_value * trade_size_pct
    
    # Calculate quantity
    quantity = int(trade_value / price)
    
    # Ensure minimum quantity of 1
    quantity = max(1, quantity)
    
    # Sometimes round to nice numbers (more common for larger trades)
    if random.random() < 0.3:
        if quantity >= 100:
            quantity = round(quantity / 100) * 100
        elif quantity >= 10:
            quantity = round(quantity / 10) * 10
    
    return quantity

def generate_trades_for_account(account_id, num_trades=None):
    """Generate trade history for a specific account aligned with portfolio value"""
    
    trades = []
    
    # Get account information for realistic trade generation
    acct_info = account_info.get(account_id)
    if not acct_info:
        return []  # Skip if no account info
    
    portfolio_value = acct_info['portfolio_value']
    risk_profile = acct_info['risk_profile']
    account_type = acct_info['account_type']
    
    # Determine number of trades based on portfolio size, risk profile, and account type
    if num_trades is None:
        # Base number of trades correlates with portfolio size
        if portfolio_value < 100000:
            base_trades = random.randint(5, 15)
        elif portfolio_value < 500000:
            base_trades = random.randint(15, 30)
        elif portfolio_value < 2000000:
            base_trades = random.randint(30, 60)
        else:
            base_trades = random.randint(60, 100)
        
        # Adjust by risk profile (aggressive traders trade more)
        risk_multiplier = {
            'Conservative': 0.5,
            'Moderately Conservative': 0.7,
            'Moderate': 1.0,
            'Moderately Aggressive': 1.3,
            'Aggressive': 1.8
        }.get(risk_profile, 1.0)
        
        # Adjust by account type
        type_multiplier = 1.0
        if 'IRA' in account_type or 'Retirement' in account_type:
            type_multiplier = 0.6  # Retirement accounts trade less
        elif 'Trust' in account_type:
            type_multiplier = 0.5  # Trust accounts trade conservatively
        
        # Add some email-based activity
        email_count = len(account_email_dates.get(account_id, []))
        email_trades = email_count * random.randint(1, 3)
        
        num_trades = int(base_trades * risk_multiplier * type_multiplier) + email_trades
        num_trades = max(5, min(num_trades, 150))  # Cap between 5 and 150 trades
    
    # Get stocks mentioned in emails for this account
    account_symbols = list(account_stocks.get(account_id, set()))
    
    # Add some additional stocks to diversify
    additional_stocks = random.sample(ALL_STOCKS + ETFS, random.randint(5, 15))
    all_symbols = list(set(account_symbols + additional_stocks))
    
    if not all_symbols:
        all_symbols = random.sample(ALL_STOCKS, 10)
    
    # Use actual portfolio value for trade sizing
    account_portfolio_value = portfolio_value
    
    # Generate trades over the past 1-3 years
    start_date = datetime.now() - timedelta(days=random.randint(365, 1095))
    
    # Track positions to make sells realistic
    positions = defaultdict(int)  # symbol -> quantity held
    
    for i in range(num_trades):
        # Generate trade date
        days_from_start = random.randint(0, (datetime.now() - start_date).days)
        trade_date = start_date + timedelta(days=days_from_start)
        
        # Sometimes align trades near email dates
        if account_id in account_email_dates and random.random() < 0.3:
            email_date = datetime.strptime(random.choice(account_email_dates[account_id]), "%Y-%m-%d")
            # Trade within 7 days of email
            trade_date = email_date + timedelta(days=random.randint(-7, 7))
        
        # Select symbol (prefer stocks mentioned in emails)
        if account_symbols and random.random() < 0.6:
            symbol = random.choice(account_symbols)
        else:
            symbol = random.choice(all_symbols)
        
        # Determine action (Buy vs Sell)
        # If we don't have a position, must buy first
        # If we have a position, can sell
        if positions[symbol] > 0 and random.random() < 0.3:
            action = "Sell"
            # Sell partial or full position
            max_sell = positions[symbol]
            quantity = random.randint(1, max_sell)
        else:
            action = "Buy"
            # Generate buy quantity
            price = generate_trade_price(symbol, trade_date.date())
            quantity = generate_trade_quantity(price, account_portfolio_value, risk_profile)
        
        # Generate price
        price = generate_trade_price(symbol, trade_date.date())
        
        # Calculate trade value
        trade_value = round(quantity * price, 2)
        
        # Generate trade type
        trade_type = random.choice(TRADE_TYPES)
        
        # Calculate commission
        commission = calculate_commission(trade_value, trade_type)
        
        # Calculate total (includes commission)
        if action == "Buy":
            total = round(trade_value + commission, 2)
        else:
            total = round(trade_value - commission, 2)
        
        # Generate status (most are executed)
        status = random.choices(
            TRADE_STATUSES,
            weights=[0.94, 0.02, 0.02, 0.02],
            k=1
        )[0]
        
        # Update position tracking
        if status == "Executed":
            if action == "Buy":
                positions[symbol] += quantity
            else:
                positions[symbol] -= quantity
                positions[symbol] = max(0, positions[symbol])  # Can't go negative
        
        # Settlement date (T+2 for stocks)
        settlement_date = trade_date + timedelta(days=2)
        
        # Generate trade ID
        trade_id = f"TRD{trade_date.strftime('%Y%m%d')}{random.randint(100000, 999999)}"
        
        # Create trade record
        trade = {
            "trade_id": trade_id,
            "account_id": account_id,
            "trade_date": trade_date.strftime("%Y-%m-%d"),
            "settlement_date": settlement_date.strftime("%Y-%m-%d"),
            "symbol": symbol,
            "action": action,
            "quantity": quantity,
            "price": price,
            "trade_value": trade_value,
            "commission": commission,
            "total_amount": total,
            "trade_type": trade_type,
            "status": status,
            "exchange": random.choice(["NASDAQ", "NYSE", "NYSE ARCA"]),
            "time_executed": trade_date.strftime("%H:%M:%S") if status == "Executed" else None,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        trades.append(trade)
    
    # Sort trades by date
    trades.sort(key=lambda x: x['trade_date'])
    
    return trades

def main():
    """Generate trade data for all accounts"""
    
    # Only process accounts that have both account info and email mentions
    valid_accounts = set(account_stocks.keys()) & set(account_info.keys())
    print(f"\nGenerating trade data for {len(valid_accounts)} accounts (with both account info and emails)...")
    
    all_trades = []
    accounts_processed = 0
    accounts_skipped = 0
    
    for account_id in valid_accounts:
        trades = generate_trades_for_account(account_id)
        if trades:
            all_trades.extend(trades)
            accounts_processed += 1
        else:
            accounts_skipped += 1
        
        if accounts_processed % 100 == 0:
            print(f"  Processed {accounts_processed} accounts, generated {len(all_trades)} trades...")
    
    print(f"  Total: {len(all_trades)} trades generated from {accounts_processed} accounts")
    if accounts_skipped > 0:
        print(f"  Skipped: {accounts_skipped} accounts (no account info)")
    
    # Write to CSV
    csv_filename = "trade_data.csv"
    fieldnames = [
        "trade_id", "account_id", "trade_date", "settlement_date", "symbol",
        "action", "quantity", "price", "trade_value", "commission", "total_amount",
        "trade_type", "status", "exchange", "time_executed", "created_at"
    ]
    
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_trades)
    
    print(f"\n✓ Successfully generated {csv_filename} with {len(all_trades)} trades!")
    
    # Write to JSON Lines format as well
    jsonl_filename = "trade_data.jsonl"
    with open(jsonl_filename, 'w', encoding='utf-8') as f:
        for trade in all_trades:
            f.write(json.dumps(trade) + '\n')
    
    print(f"✓ Also saved as {jsonl_filename} (JSON Lines format)")
    
    # Print statistics
    print(f"\n{'='*60}")
    print("TRADE STATISTICS")
    print(f"{'='*60}")
    
    print(f"\nTrade Volume:")
    print(f"  Total Trades: {len(all_trades):,}")
    print(f"  Accounts with Trades: {len(account_stocks):,}")
    print(f"  Average Trades per Account: {len(all_trades)/len(account_stocks):.1f}")
    
    # Buy vs Sell
    buys = sum(1 for t in all_trades if t['action'] == 'Buy')
    sells = len(all_trades) - buys
    print(f"\nAction Distribution:")
    print(f"  Buy: {buys:,} ({buys/len(all_trades)*100:.1f}%)")
    print(f"  Sell: {sells:,} ({sells/len(all_trades)*100:.1f}%)")
    
    # Total dollar volume
    total_volume = sum(t['trade_value'] for t in all_trades)
    print(f"\nDollar Volume:")
    print(f"  Total Trade Value: ${total_volume:,.2f}")
    print(f"  Average Trade Size: ${total_volume/len(all_trades):,.2f}")
    print(f"  Largest Trade: ${max(t['trade_value'] for t in all_trades):,.2f}")
    print(f"  Smallest Trade: ${min(t['trade_value'] for t in all_trades):,.2f}")
    
    # Status distribution
    status_counts = {}
    for trade in all_trades:
        status_counts[trade['status']] = status_counts.get(trade['status'], 0) + 1
    
    print(f"\nStatus Distribution:")
    for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {status}: {count:,} ({count/len(all_trades)*100:.1f}%)")
    
    # Most traded symbols
    symbol_counts = {}
    symbol_volumes = {}
    for trade in all_trades:
        symbol = trade['symbol']
        symbol_counts[symbol] = symbol_counts.get(symbol, 0) + 1
        symbol_volumes[symbol] = symbol_volumes.get(symbol, 0) + trade['trade_value']
    
    print(f"\nTop 15 Most Traded Symbols (by trade count):")
    top_symbols = sorted(symbol_counts.items(), key=lambda x: x[1], reverse=True)[:15]
    for symbol, count in top_symbols:
        print(f"  {symbol}: {count:,} trades (${symbol_volumes[symbol]:,.0f} volume)")
    
    # Trade type distribution
    type_counts = {}
    for trade in all_trades:
        type_counts[trade['trade_type']] = type_counts.get(trade['trade_type'], 0) + 1
    
    print(f"\nTrade Type Distribution:")
    for trade_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {trade_type}: {count:,} ({count/len(all_trades)*100:.1f}%)")
    
    # Commission statistics
    total_commissions = sum(t['commission'] for t in all_trades)
    avg_commission = total_commissions / len(all_trades)
    zero_commission_trades = sum(1 for t in all_trades if t['commission'] == 0)
    
    print(f"\nCommission Statistics:")
    print(f"  Total Commissions: ${total_commissions:,.2f}")
    print(f"  Average Commission: ${avg_commission:.2f}")
    print(f"  Zero-Commission Trades: {zero_commission_trades:,} ({zero_commission_trades/len(all_trades)*100:.1f}%)")
    
    # Date range
    dates = [t['trade_date'] for t in all_trades]
    print(f"\nDate Range:")
    print(f"  Earliest Trade: {min(dates)}")
    print(f"  Latest Trade: {max(dates)}")
    
    # Portfolio alignment validation
    print(f"\n{'='*60}")
    print("PORTFOLIO ALIGNMENT VALIDATION")
    print(f"{'='*60}")
    
    # Calculate trade volume per account
    account_trade_volumes = {}
    for trade in all_trades:
        acc_id = trade['account_id']
        account_trade_volumes[acc_id] = account_trade_volumes.get(acc_id, 0) + trade['trade_value']
    
    # Sample 10 accounts to show alignment
    print(f"\nSample Account Alignment (10 examples):")
    print(f"{'Account ID':<18} {'Portfolio Value':<20} {'Total Trade Volume':<20} {'Turnover Ratio':<15}")
    print("-" * 78)
    
    sample_accounts = random.sample(list(account_trade_volumes.keys()), min(10, len(account_trade_volumes)))
    for acc_id in sample_accounts:
        portfolio_val = account_info.get(acc_id, {}).get('portfolio_value', 0)
        trade_vol = account_trade_volumes[acc_id]
        turnover_ratio = trade_vol / portfolio_val if portfolio_val > 0 else 0
        print(f"{acc_id:<18} ${portfolio_val:>16,.0f}   ${trade_vol:>16,.0f}   {turnover_ratio:>12.2f}x")
    
    # Overall statistics
    ratios = []
    for acc_id, trade_vol in account_trade_volumes.items():
        portfolio_val = account_info.get(acc_id, {}).get('portfolio_value', 0)
        if portfolio_val > 0:
            ratios.append(trade_vol / portfolio_val)
    
    if ratios:
        avg_turnover = sum(ratios) / len(ratios)
        print(f"\nOverall Turnover Statistics:")
        print(f"  Average Turnover Ratio: {avg_turnover:.2f}x")
        print(f"  Min Turnover: {min(ratios):.2f}x")
        print(f"  Max Turnover: {max(ratios):.2f}x")
        print(f"  Median Turnover: {sorted(ratios)[len(ratios)//2]:.2f}x")
        print(f"\n  Note: Turnover ratio = Total trade volume / Portfolio value")
        print(f"        Typical range: 0.5x - 3.0x annually is realistic")
    
    print()

if __name__ == "__main__":
    main()
