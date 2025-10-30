# Financial Advisor Assistant - Quick Reference

## Sample Queries to Ask the Agent

### Meeting Preparation
```
"Prepare a summary for my meeting with account ACC01234-xyz5 tomorrow"

"What are the top 3 things I should discuss with Sarah Johnson?"

"Give me talking points for my 2pm meeting with client ACC05678"
```

### Client Analysis
```
"Which clients have portfolios over $5M but haven't contacted us in 6 months?"

"Show me all conservative investors who recently bought aggressive growth stocks"

"List clients with YTD returns below 5% that I should check in with"

"Find accounts that have traded more than 50 times this quarter"
```

### Sentiment & Concerns
```
"Which clients have expressed concerns about tech stocks lately?"

"Are any clients worried about the recent market volatility?"

"Show me clients asking about recession protection"

"Who has been asking about specific stocks like NVDA or TSLA?"
```

### Portfolio Insights
```
"What are the most traded assets across all my clients this month?"

"Show me clients with concentrated positions (>30% in one asset)"

"Which accounts have the highest turnover ratios?"

"Compare trading activity between aggressive and conservative clients"
```

### Compliance & Risk
```
"Are there any conservative clients trading high-risk assets?"

"Show me accounts that haven't been reviewed in over a year"

"Which clients have investment objectives that don't match their holdings?"

"Find accounts with unusual trading patterns"
```

## Expected Response Format

The agent should provide:

✅ **Structured Data**: Clear sections with headers  
✅ **Specific Numbers**: Portfolio values, dates, counts, percentages  
✅ **Context**: Comparisons to averages or benchmarks  
✅ **Action Items**: What to discuss or follow up on  
✅ **Source Citations**: Which index/field the data came from  

### Good Response Example:
```
CLIENT SUMMARY: Sarah Johnson (ACC01234-xyz5)

PORTFOLIO OVERVIEW:
• Value: $2.3M (+8.2% YTD)
• Risk Profile: Moderate
• Account Type: Joint Brokerage
• Last Review: 6 months ago (2024-04-15)

RECENT COMMUNICATIONS (Last 90 days):
• 5 email threads
• Top concerns: Tech sector volatility (3 emails), Interest rates (2 emails)
• Last contact: Oct 12, 2025 - Asked about bond allocation

TRADING ACTIVITY (Q3 2025):
• 15 trades, $180K total value
• Reduced: NVDA (-30%, $45K)
• Increased: AGG bonds (+$50K)
• Turnover: 8% (aligned with Moderate risk)

MEETING PREPARATION:
1. Discuss tech rebalancing rationale
2. Review fixed income strategy given rate environment
3. Confirm comfort level with current allocations
4. Schedule next quarterly review (overdue)

DATA SOURCES: account-information, wealth-management-emails (5 docs), trade-data (15 transactions)
```

## Common Use Cases

### 1️⃣ **Daily Morning Briefing**
*"Give me a summary of any important client activity from yesterday"*
- New trades executed
- Client emails received
- Accounts needing attention

### 2️⃣ **Weekly Portfolio Review**
*"Show me all accounts with concerning performance this week"*
- Underperforming portfolios
- Concentrated positions
- High turnover

### 3️⃣ **Monthly Client Outreach**
*"Which clients should I proactively contact this month?"*
- Low engagement accounts
- Overdue reviews
- Recent market-related concerns

### 4️⃣ **Quarterly Reporting**
*"Generate a summary of trading activity for account ACC01234 this quarter"*
- Total trades and volume
- Top purchases/sales
- Portfolio changes
- Performance metrics

### 5️⃣ **Thematic Analysis**
*"How are my clients positioned in the tech sector?"*
- Tech holdings by account
- Recent tech trades
- Client sentiment on tech

## Tips for Better Results

### ✅ DO:
- Be specific with account IDs when available
- Specify time periods (e.g., "last 3 months", "Q3 2025")
- Ask for cross-referenced data ("clients who discussed X and then traded Y")
- Request summaries before deep dives
- Ask follow-up questions to drill down

### ❌ DON'T:
- Ask for investment advice or recommendations
- Request trades to be executed
- Assume data beyond 12 months is available
- Ask for external market data not in Elasticsearch
- Request client contact without reviewing their profile first

## Data Freshness

| Index | Records | Time Range | Last Updated |
|-------|---------|------------|--------------|
| **wealth-management-emails** | 5,000 | Last 12 months | Oct 2025 |
| **account-information** | 5,324 | Current snapshot | Oct 2025 |
| **trade-data** | 269,108 | Last 12 months | Oct 2025 |

## Integration Examples

### With Calendar
*"What meetings do I have this week and what should I prepare for each?"*

### With Market Data
*"Based on today's tech sell-off, which of my clients should I contact?"*  
(Agent will find clients with tech exposure and recent tech-related concerns)

### With Compliance
*"Flag any accounts that might have suitability issues"*  
(Agent will check if investments align with risk profiles)

## Troubleshooting

**Agent returns no results?**
- Check account ID format: ACC##### -xxxx
- Verify date ranges are within last 12 months
- Try broader search terms for semantic queries

**Results seem incomplete?**
- Ask agent to check multiple indices
- Request data source citations
- Try splitting complex queries into steps

**Need more detail?**
- Ask for specific fields: "include trade dates and values"
- Request drill-down: "show me the actual email messages"
- Ask for raw data: "give me the full account details"

## Quick Stats (For Reference)

**Portfolio Distribution:**
- Average Portfolio: $5.0M
- Total AUM: $26.7B
- Risk Profiles: 20% Conservative, 30% Mod. Conservative, 33% Moderate, 13% Mod. Aggressive, 3% Aggressive

**Communication:**
- Avg. 1.44 email threads per client
- Top topics: Market news (26%), Specific investments (25%)

**Trading:**
- 269K trades total
- 76% Buy, 24% Sell
- 94% Executed, 6% Cancelled/Pending
- Avg. trade size: $262K

---

**Need Help?** Ask the agent: *"What can you help me with?"* or *"Show me example queries"*

