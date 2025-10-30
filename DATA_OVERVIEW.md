# Wealth Management Synthetic Data - Complete Overview

This project contains a comprehensive synthetic dataset for wealth management analysis, consisting of linked data across email communications, account information, and trade history.

## 📊 Complete Dataset Summary

### Generated Files

1. **wealth_management_emails.csv** (10,000 rows)
   - Email threads between advisors and clients
   - Topics: market news, investment strategies, specific investments, portfolio reviews

2. **account_information.csv** (5,324 rows)
   - Detailed account holder information
   - Portfolio values, risk profiles, demographics

3. **trade_data.csv** (206,329 rows)
   - Complete trade history for all accounts
   - Includes buys, sells, prices, quantities, commissions

4. **All data also available in JSONL format** for easy ingestion into various systems

## 🔗 Data Relationships

```
account_information.csv
         ↓
    account_id (Primary Key)
         ↓
         ├─→ wealth_management_emails.csv (1:Many)
         │   └─ Links accounts to email communications
         │
         └─→ trade_data.csv (1:Many)
             └─ Links accounts to all their trades
```

All three datasets are **linked by `account_id`**, enabling powerful cross-dataset analysis:
- See which stocks a client traded after discussing them in emails
- Analyze trading patterns by account demographics
- Correlate email topics with trading activity
- Track advisor-client relationships through communications and trades

## 📁 File Details

### 1. Email Communications (wealth_management_emails.csv)

**10,000 email threads** between wealth management advisors and clients

**Key Columns:**
- `thread_id` - Unique thread identifier
- `account_id` - Customer account (links to other datasets)
- `date` - Email date
- `topic_type` - market_news, investment_strategy, specific_investment, portfolio_review
- `client_message` - Client's email
- `advisor_response` - Advisor's response
- `assets_mentioned` - Stocks/ETFs/bonds discussed
- `industries_mentioned` - Industries referenced
- `market_event` - Market event mentioned

**Statistics:**
- 5,324 unique accounts
- Average 1.88 emails per account (some have up to 8)
- Date range: Last 365 days
- Most mentioned: NVDA, MSFT, AAPL, TSLA, SPY, QQQ
- Top industries: Healthcare, Technology, Financial Services

### 2. Account Information (account_information.csv)

**5,324 detailed account profiles** matching the email dataset

**Key Columns:**

*Personal Information:*
- `account_id` - Unique account identifier
- `account_holder_name` - Full name
- `first_name`, `last_name` - Individual names
- `email` - Email address
- `phone` - Phone number
- `street_address`, `city`, `state`, `zip_code` - Mailing address
- `age` - Account holder age

*Account Details:*
- `account_type` - Individual Brokerage, Joint Brokerage, IRA types, Trust, Corporate, etc.
- `account_opened_date` - When account was opened (1-15 years ago)
- `account_status` - Active/Inactive
- `last_activity_date` - Most recent activity

*Financial Profile:*
- `annual_income` - Annual income ($50K - $1M+)
- `net_worth` - Total net worth
- `employment_status` - Employment type
- `accredited_investor` - Yes/No (based on income/net worth)

*Investment Profile:*
- `risk_profile` - Conservative to Aggressive (5 levels)
- `investment_objective` - Capital preservation, growth, income, etc.

*Portfolio Metrics:*
- `portfolio_value` - Total portfolio value
- `cash_balance` - Available cash
- `market_value` - Value of securities held
- `cost_basis` - Original cost of holdings
- `unrealized_gain_loss` - Unrealized profit/loss
- `unrealized_gain_loss_pct` - Percentage gain/loss
- `ytd_return_pct` - Year-to-date return percentage

*Compliance:*
- `advisor_assigned` - Assigned advisor ID
- `kyc_status` - KYC compliance status
- `tax_id_verified` - Tax ID verification status

**Statistics:**
- **Total AUM**: $26.7 billion across all accounts
- **Average Portfolio**: $5.0 million
- **Largest Portfolio**: $24.7 million
- **Smallest Portfolio**: $13,555
- **Average Age**: 56.9 years
- **Accredited Investors**: 57.0%
- **Account Types**: Evenly distributed across 10 types
- **Risk Distribution**: 33% Moderate, 30% Mod. Conservative, 20% Conservative

### 3. Trade Data (trade_data.csv)

**206,329 trades** executed across all accounts over 1-3 years

**Key Columns:**
- `trade_id` - Unique trade identifier
- `account_id` - Account that executed trade (links to other datasets)
- `trade_date` - Date trade was placed
- `settlement_date` - Settlement date (T+2)
- `symbol` - Stock/ETF symbol
- `action` - Buy or Sell
- `quantity` - Number of shares
- `price` - Price per share
- `trade_value` - Total value (quantity × price)
- `commission` - Commission charged
- `total_amount` - Final amount including commission
- `trade_type` - Market Order, Limit Order, Stop Loss, Stop Limit
- `status` - Executed, Pending, Cancelled, Partially Filled
- `exchange` - NASDAQ, NYSE, NYSE ARCA
- `time_executed` - Execution time (if executed)

**Statistics:**
- **Total Trades**: 206,329
- **Total Trade Value**: $21.7 billion
- **Average Trade Size**: $105,173
- **Average Trades per Account**: 39.4
- **Buy/Sell Ratio**: 78% Buy, 22% Sell
- **Execution Rate**: 94% executed successfully
- **Date Range**: October 2022 - October 2025
- **Most Traded**: QQQ (8,870 trades), NVDA (8,827), AAPL (8,564)
- **Zero Commission**: 42.4% of trades (modern broker pricing)
- **Average Commission**: $2.77 per trade

## 🎯 Use Cases & Analysis Ideas

### 1. Email-to-Trade Correlation
Track when clients ask about specific stocks in emails and analyze if/when they actually trade those stocks:
```python
# Example: Find trades that happened within 7 days of discussing a stock
- Join emails with trades on account_id
- Filter where stock in assets_mentioned matches trade symbol
- Compare email date with trade date
```

### 2. Advisor Effectiveness Analysis
Evaluate advisors based on:
- Response quality (sentiment analysis)
- Client portfolio performance
- Trade execution timing relative to recommendations
- Client retention and portfolio growth

### 3. Risk Profile Alignment
Check if trading behavior matches declared risk profile:
- Aggressive traders should have aggressive risk profiles
- Conservative accounts should have lower portfolio volatility
- Identify mismatches for compliance review

### 4. Market Event Response
Analyze how different market events trigger:
- Email volume spikes
- Changes in trading patterns
- Shift in asset allocations
- Client sentiment changes

### 5. Portfolio Performance Analysis
- Group accounts by demographics (age, income, account type)
- Compare YTD returns across risk profiles
- Identify top-performing account characteristics
- Analyze unrealized gains/losses distribution

### 6. Trade Pattern Analysis
- Identify most popular stocks by account type
- Analyze buy/sell timing relative to market conditions
- Study commission impact on different trade sizes
- Detect unusual trading patterns

### 7. Customer Segmentation
Segment clients by:
- Portfolio value + trading frequency
- Age + risk profile + investment objective
- Email engagement level + trading activity
- AUM contribution + growth potential

## 📈 Sample Queries

### SQL Examples

```sql
-- Top 10 most active traders by trade count
SELECT a.account_holder_name, a.portfolio_value, 
       COUNT(t.trade_id) as trade_count,
       SUM(t.trade_value) as total_volume
FROM account_information a
JOIN trade_data t ON a.account_id = t.account_id
WHERE t.status = 'Executed'
GROUP BY a.account_id
ORDER BY trade_count DESC
LIMIT 10;

-- Accounts that discussed and then traded AAPL
SELECT DISTINCT e.account_id, a.account_holder_name,
       e.date as email_date, e.client_message,
       t.trade_date, t.action, t.quantity, t.price
FROM wealth_management_emails e
JOIN trade_data t ON e.account_id = t.account_id
JOIN account_information a ON e.account_id = a.account_id
WHERE e.assets_mentioned LIKE '%AAPL%'
  AND t.symbol = 'AAPL'
  AND t.trade_date BETWEEN e.date AND DATE_ADD(e.date, INTERVAL 30 DAY)
ORDER BY e.account_id, e.date;

-- Average portfolio value by risk profile
SELECT risk_profile, 
       COUNT(*) as account_count,
       AVG(portfolio_value) as avg_portfolio,
       AVG(ytd_return_pct) as avg_ytd_return
FROM account_information
GROUP BY risk_profile
ORDER BY avg_portfolio DESC;

-- Most discussed stocks in emails vs most traded stocks
SELECT 
  (SELECT assets_mentioned FROM ... ) as discussed,
  (SELECT symbol FROM trade_data ... ) as traded;
```

### Python Pandas Examples

```python
import pandas as pd

# Load all datasets
emails = pd.read_csv('wealth_management_emails.csv')
accounts = pd.read_csv('account_information.csv')
trades = pd.read_csv('trade_data.csv')

# Merge everything
full_data = trades.merge(accounts, on='account_id') \
                  .merge(emails, on='account_id')

# Analyze trading volume by age group
accounts['age_group'] = pd.cut(accounts['age'], 
                               bins=[0, 35, 50, 65, 100],
                               labels=['<35', '35-50', '50-65', '65+'])
trade_by_age = trades.merge(accounts[['account_id', 'age_group']], 
                             on='account_id')
print(trade_by_age.groupby('age_group')['trade_value'].sum())

# Find accounts with email mentions but no trades of that stock
# (potential missed opportunities)
...
```

## 🚀 Loading into Elasticsearch

All three datasets can be uploaded to Elasticsearch using the provided script:

```bash
# Modify upload_to_elasticsearch.py to upload each dataset
python3 upload_to_elasticsearch.py

# Then create index patterns for:
# - wealth-management-emails
# - account-information  
# - trade-data
```

### Elasticsearch Query Examples

```json
// Find all communications and trades for a specific account
GET wealth-management-emails,trade-data/_search
{
  "query": {
    "term": { "account_id": "ACC00001-5074" }
  }
}

// Aggregate total trade value by stock symbol
GET trade-data/_search
{
  "size": 0,
  "aggs": {
    "by_symbol": {
      "terms": { "field": "symbol", "size": 20 },
      "aggs": {
        "total_value": { "sum": { "field": "trade_value" }}
      }
    }
  }
}

// Find high-value portfolios with aggressive risk
GET account-information/_search
{
  "query": {
    "bool": {
      "must": [
        { "range": { "portfolio_value": { "gte": 1000000 }}},
        { "term": { "risk_profile": "Aggressive" }}
      ]
    }
  }
}
```

## 🔧 Generation Scripts

All data was generated using:
- `generate_10k_emails.py` - Email thread generator
- `generate_account_info.py` - Account information generator
- `generate_trade_data.py` - Trade data generator

**Key Features:**
- ✅ All account IDs are consistent across datasets
- ✅ Trades reference stocks mentioned in emails
- ✅ Trade dates align with email dates (30% within 7 days of email)
- ✅ Portfolio values, age, and risk profiles are correlated
- ✅ Realistic price ranges for different stocks
- ✅ Position tracking (can't sell what you don't own)
- ✅ Modern brokerage features (zero commissions, various order types)

## 📊 Data Quality Notes

**Realistic Characteristics:**
- Portfolio values correlate with account type (retirement accounts larger)
- Age correlates with risk profile (older = more conservative)
- Trade volumes vary by account size
- Commission structures reflect modern brokers (many $0 commissions)
- Settlement dates follow T+2 rules
- Stock prices vary realistically by symbol and date
- Email topics influence which stocks are traded

**Synthetic Data Disclaimer:**
- All names, addresses, and personal information are randomly generated
- Stock prices are simulated (not real historical prices)
- Email content is template-based for consistency
- This data is for testing, development, and demonstration purposes only

## 📝 File Formats

**CSV Format:**
- Standard comma-separated values
- UTF-8 encoding
- Header row included
- Suitable for Excel, SQL databases, pandas

**JSONL Format:**
- One JSON object per line
- Easy streaming ingestion
- Perfect for Elasticsearch, MongoDB
- Suitable for big data processing

## 🎓 Learning & Experimentation

This dataset is perfect for:
- **Data Science Practice**: Feature engineering, ML models, predictions
- **SQL Learning**: Complex joins, aggregations, window functions
- **Elasticsearch Training**: Search, aggregations, visualizations
- **Business Intelligence**: Dashboard creation, KPI tracking
- **Python/Pandas**: Data manipulation, analysis, visualization
- **Financial Analysis**: Portfolio optimization, risk assessment
- **Customer Analytics**: Segmentation, behavior analysis, churn prediction

## 🔒 Privacy & Compliance

- ✅ 100% synthetic data - no real personal information
- ✅ Safe to use in development environments
- ✅ No GDPR/CCPA concerns
- ✅ Can be shared freely for testing purposes
- ✅ No need for data anonymization

## 📞 Next Steps

1. **Explore the data**: Load CSVs into Excel or pandas and explore
2. **Run sample queries**: Try the SQL/Python examples above
3. **Upload to Elasticsearch**: Use the provided upload script
4. **Create dashboards**: Build Kibana dashboards for visualization
5. **Build applications**: Use as backend data for demo applications
6. **Train ML models**: Predict trading patterns, email sentiment, etc.

---

**Total Dataset Size:**
- 221,653 total records
- 5,324 unique accounts
- 3+ years of trading history
- $26.7B in assets under management
- $21.7B in trade volume

This comprehensive synthetic dataset provides a realistic foundation for wealth management analytics, application development, and data science experimentation!

