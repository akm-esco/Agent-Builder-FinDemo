import csv
import json
import random
import argparse
from datetime import datetime, timedelta

# Define common assets, industries, and topics for realistic variation
STOCKS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA", "META", "JPM", "BAC", "WFC",
    "JNJ", "PFE", "UNH", "XOM", "CVX", "KO", "PEP", "DIS", "NFLX", "AMD",
    "INTC", "CSCO", "V", "MA", "GS", "MS", "C", "BRK.B", "VZ", "T"
]

BONDS = ["US 10Y Treasury", "Corporate Bonds", "Municipal Bonds", "High-Yield Bonds", 
         "Investment-Grade Bonds", "TIPS", "International Bonds"]

ETFS = ["SPY", "QQQ", "IWM", "VTI", "VOO", "VEA", "VWO", "AGG", "BND", "TLT", 
        "GLD", "SLV", "XLE", "XLF", "XLK", "XLV", "VIG", "SCHD"]

INDUSTRIES = [
    "Technology", "Healthcare", "Financial Services", "Energy", "Consumer Goods",
    "Telecommunications", "Real Estate", "Utilities", "Materials", "Industrials",
    "Consumer Discretionary", "Biotechnology", "Semiconductors", "Banking",
    "Insurance", "Renewable Energy", "E-commerce", "Cloud Computing"
]

MARKET_EVENTS = [
    "Fed interest rate decision", "inflation report", "jobs report", "GDP numbers",
    "tech sector volatility", "banking sector concerns", "oil price fluctuations",
    "geopolitical tensions", "earnings season", "market correction", "bull market rally",
    "bond yield changes", "dollar strength", "recession fears", "AI boom"
]

def generate_client_message(topic_type, assets, industries, market_event):
    """Generate a realistic client message"""
    templates = {
        "market_news": [
            f"Hi, I saw the news about {market_event} today. How should this affect my portfolio?",
            f"Good morning, I'm concerned about the recent {market_event}. Should we adjust our strategy?",
            f"I've been reading about {market_event}. What's your take on this for my investments?",
            f"The {market_event} has me worried. Is my portfolio positioned well for this?",
            f"Can we discuss the implications of {market_event} on my holdings? I'm feeling uncertain.",
            f"Hi there, with all this talk about {market_event}, should I be doing anything differently?",
            f"I just saw the headlines about {market_event}. Time to make changes or stay the course?"
        ],
        "investment_strategy": [
            f"I've been thinking about increasing my exposure to {industries[0]}. What do you think?",
            f"Should we rebalance my portfolio? I feel like I'm too heavy in {industries[0]}.",
            f"I'd like to discuss a more aggressive growth strategy. Can we schedule a call?",
            f"I'm approaching retirement in 5 years. Should we shift to a more conservative approach?",
            f"What are your thoughts on adding more {industries[0]} stocks to diversify?",
            f"I inherited some money. How should we integrate this into my current investment strategy?",
            f"I want to focus more on dividend income. Can you recommend some changes?"
        ],
        "specific_investment": [
            f"Should I invest in {assets[0]}? I've been hearing a lot about it lately.",
            f"What's your opinion on {assets[0]}? Is it a good buy right now?",
            f"I'm thinking of selling my {assets[0]} position. Is this the right move?",
            f"Is now a good time to buy {assets[0]}? The price seems attractive.",
            f"I saw {assets[0]} dropped 10% today. Should I buy more or is this a red flag?",
            f"A friend recommended {assets[0]}. Should I add it to my portfolio?",
            f"I'm worried about my {assets[0]} holdings. They've been underperforming. Thoughts?",
            f"Do you think {assets[0]} is overvalued at current levels?",
            f"I want to invest $50,000. Should I put it in {assets[0]} or diversify more?",
            f"What are the risks of investing in {assets[0]} right now?"
        ],
        "portfolio_review": [
            f"Can we review my portfolio? I haven't looked at it in a while and want to ensure I'm on track.",
            f"How is my portfolio performing compared to the market?",
            f"I'd like to understand my current asset allocation. Can you break it down for me?",
            f"Are there any underperforming positions we should address?",
            f"Can you send me a summary of my year-to-date returns?"
        ]
    }
    
    return random.choice(templates[topic_type])

def generate_advisor_response(topic_type, assets, industries, market_event):
    """Generate a realistic advisor response"""
    
    # Helper to safely get assets
    asset_0 = assets[0] if len(assets) > 0 else "your holdings"
    asset_1 = assets[1] if len(assets) > 1 else random.choice(STOCKS)
    asset_2 = assets[2] if len(assets) > 2 else random.choice(STOCKS)
    
    # Helper to safely get industries
    industry_0 = industries[0] if len(industries) > 0 else "this sector"
    industry_1 = industries[1] if len(industries) > 1 else random.choice(INDUSTRIES)
    industry_2 = random.choice([i for i in INDUSTRIES if i != industry_0])
    
    responses = {
        "market_news": [
            f"Thanks for reaching out. The {market_event} is certainly significant. Given your long-term investment horizon and risk tolerance, I recommend staying the course. Short-term volatility is normal, and your diversified portfolio is well-positioned. However, we could consider adding some {industry_0} exposure for additional stability.",
            f"Good question. The {market_event} has created some uncertainty, but it also presents opportunities. I suggest we schedule a call to discuss potentially rebalancing toward {industry_0} and {industry_1}. Your current allocation should weather this well, but we can optimize.",
            f"I've been monitoring this closely. The {market_event} will likely impact {industry_0} in the short term, but fundamentals remain strong. I don't recommend any immediate changes. Let's review again in 30 days.",
            f"Great timing on your question. The {market_event} actually aligns with a recommendation I was preparing for you. We should consider adding {asset_0} and reducing exposure to {industry_0}. Can we talk this week?",
            f"I understand your concern about {market_event}. Based on historical patterns, this type of volatility typically presents buying opportunities. Your portfolio has good diversification across {industry_0} and {industry_1}, so I'm not worried about your long-term outlook."
        ],
        "investment_strategy": [
            f"That's a solid idea. Increasing {industry_0} exposure makes sense given current market conditions. I'd suggest adding positions in {asset_0} and {asset_1}. We should also consider {random.choice(ETFS)} for broader sector exposure.",
            f"I've been thinking the same thing. Your current allocation is 60/40 stocks/bonds, and we could shift to 65/35 to boost growth potential. This would involve adding more {industry_0} and {industry_1} positions while maintaining your risk parameters.",
            f"Given your 5-year timeline, yes, we should gradually shift toward more conservative positions. I recommend increasing your bond allocation and adding more dividend-focused stocks in {industry_0}. Let's target a 50/50 allocation by year 3.",
            f"Great question. For diversification, I'd recommend {asset_0}, {asset_1}, and {random.choice(ETFS)}. This would give you exposure to {industry_0} without overconcentrating your portfolio.",
            f"An aggressive growth strategy could work for you. I'd suggest increasing allocation to {industry_0} and {industry_1}, particularly {asset_0} and {asset_1}. We'd be targeting 10-12% annual returns with this approach, but expect higher volatility."
        ],
        "specific_investment": [
            f"I've analyzed {asset_0} and I think it's fairly valued right now. It has strong fundamentals in the {industry_0} sector. Given your risk profile, I'd suggest a modest position of 2-3% of your portfolio. It fits well with your existing holdings.",
            f"{asset_0} is interesting, but I have some concerns about valuation. The {industry_0} sector is crowded right now. Instead, I'd recommend {asset_1}, which offers better value and similar growth potential.",
            f"I wouldn't rush to sell {asset_0}. While it's had a tough quarter, the long-term outlook for {industry_0} remains strong. Let's hold for now and reassess in 90 days. The fundamentals haven't changed.",
            f"Yes, {asset_0} looks attractive here. The recent pullback has created a good entry point. I recommend buying in two tranches—half now and half in 30 days—to average in. This fits well with your {industry_0} thesis.",
            f"I'd approach {asset_0} with caution. While the {industry_0} sector is hot, this particular stock has some execution risks. If you want exposure here, consider {random.choice(ETFS)} instead for diversification.",
            f"{asset_0} is definitely overvalued by traditional metrics, but it's a leader in {industry_0}. For a long-term hold, it could work, but I'd limit it to 1-2% of your portfolio. Growth is strong but priced in."
        ],
        "portfolio_review": [
            f"Your portfolio is performing well—up 8.2% YTD vs 7.5% for the S&P 500. Your {industry_0} and {industry_1} positions have been strong contributors. I'm comfortable with current allocations, but we should watch your {asset_0} position, which has underperformed.",
            f"I'm attaching your Q3 performance summary. You're on track to meet your goals. Current allocation is 62% stocks, 33% bonds, 5% alternatives. Your top performers have been {asset_0} and {asset_1}. We should consider taking some profits on {asset_0}.",
            f"Good timing—I was about to reach out. Your portfolio has lagged the market by 1.5% this quarter, primarily due to {industry_0} underperformance. I recommend rotating some capital from {asset_0} into {industry_1} positions for Q4.",
            f"Your asset allocation looks good: well-diversified across {industry_0}, {industry_1}, and {industry_2}. No immediate concerns. Your bond ladder is performing as expected. Let's connect quarterly to stay on track.",
            f"Year-to-date you're up 11.3%, which is excellent. Your risk-adjusted returns are strong. Main holdings include {asset_0}, {asset_1}, and {asset_2}. Everything looks healthy. Let's maintain this course."
        ]
    }
    
    return random.choice(responses[topic_type])

def generate_thread(include_enrichment=False):
    """Generate a single email thread
    
    Args:
        include_enrichment: If True, include enrichment fields like topic_type, 
                          assets_mentioned, industries_mentioned, and market_event
    """
    topic_type = random.choice(["market_news", "investment_strategy", "specific_investment", "portfolio_review"])
    
    # Select assets and industries for this thread (some will repeat for trend detection)
    num_assets = random.randint(1, 3)
    num_industries = random.randint(1, 2)
    
    # Weight certain popular assets/industries to appear more frequently
    popular_assets = ["AAPL", "MSFT", "TSLA", "NVDA", "SPY", "QQQ"]
    popular_industries = ["Technology", "Healthcare", "Financial Services"]
    
    if random.random() < 0.4:  # 40% chance to use popular assets
        assets = [random.choice(popular_assets)]
        assets += random.sample(STOCKS + ETFS + BONDS, min(num_assets - 1, 2))
    else:
        assets = random.sample(STOCKS + ETFS + BONDS, num_assets)
    
    if random.random() < 0.4:  # 40% chance to use popular industries
        industries = [random.choice(popular_industries)]
        if num_industries > 1:
            industries.append(random.choice([i for i in INDUSTRIES if i not in industries]))
    else:
        industries = random.sample(INDUSTRIES, num_industries)
    
    market_event = random.choice(MARKET_EVENTS)
    
    # Generate the messages
    client_msg = generate_client_message(topic_type, assets, industries, market_event)
    advisor_msg = generate_advisor_response(topic_type, assets, industries, market_event)
    
    # Generate a date within the last year
    days_ago = random.randint(1, 365)
    thread_date = datetime.now() - timedelta(days=days_ago)
    
    # Build the result with core fields
    result = {
        "date": thread_date.strftime("%Y-%m-%d"),
        "client_message": client_msg,
        "advisor_response": advisor_msg
    }
    
    # Add enrichment fields if requested
    if include_enrichment:
        result["topic_type"] = topic_type
        result["assets_mentioned"] = ", ".join(assets)
        result["industries_mentioned"] = ", ".join(industries)
        result["market_event"] = market_event
    
    return result

def main():
    """Generate the CSV file with 5000 email threads"""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Generate wealth management email threads with optional enrichment fields'
    )
    parser.add_argument(
        '--include-enrichment',
        action='store_true',
        help='Include enrichment fields (topic_type, assets_mentioned, industries_mentioned, market_event)'
    )
    args = parser.parse_args()
    
    # Load account IDs
    print("Loading account IDs from accounts file...")
    account_ids = []
    with open('/users/anishmathur/documents/github/synthetic-financial-data/generated_data/generated_accounts.jsonl', 'r') as f:
        for line in f:
            account = json.loads(line.strip())
            account_ids.append(account['account_id'])
    
    print(f"Loaded {len(account_ids)} account IDs")
    
    # Create weighted account distribution for realistic multi-thread clients
    print("Creating weighted account distribution...")
    weighted_account_ids = []
    
    # About 1500 clients will be "active" with multiple threads
    num_active_clients = 1500
    active_accounts = random.sample(account_ids, num_active_clients)
    
    # Build weighted list: active accounts appear 2-8 times, others appear once
    for acc_id in account_ids:
        if acc_id in active_accounts:
            weighted_account_ids.extend([acc_id] * random.randint(2, 8))
        else:
            weighted_account_ids.append(acc_id)
    
    # Shuffle the weighted list
    random.shuffle(weighted_account_ids)
    
    print("Generating 5,000 wealth management email threads...")
    if args.include_enrichment:
        print("(Including enrichment fields)")
    else:
        print("(Core fields only - no enrichment)")
    
    threads = []
    for i in range(5000):
        thread = generate_thread(include_enrichment=args.include_enrichment)
        thread["thread_id"] = i + 1
        
        # Assign account ID
        if i < len(weighted_account_ids):
            thread["account_id"] = weighted_account_ids[i]
        else:
            thread["account_id"] = random.choice(account_ids)
        
        threads.append(thread)
        
        if (i + 1) % 1000 == 0:
            print(f"Generated {i + 1} threads...")
    
    # Write to CSV
    filename = "wealth_management_emails.csv"
    
    # Define fieldnames based on whether enrichment is included
    if args.include_enrichment:
        fieldnames = ["thread_id", "account_id", "date", "topic_type", "client_message", 
                     "advisor_response", "assets_mentioned", "industries_mentioned", "market_event"]
    else:
        fieldnames = ["thread_id", "account_id", "date", "client_message", "advisor_response"]
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(threads)
    
    print(f"\n✓ Successfully generated {filename} with 5,000 email threads!")
    print(f"\nColumns included:")
    print("  - thread_id: Unique identifier for each thread")
    print("  - account_id: Customer account ID from accounts file")
    print("  - date: Date of the email exchange")
    if args.include_enrichment:
        print("  - topic_type: Category of the conversation")
    print("  - client_message: The client's initial message")
    print("  - advisor_response: The advisor's response")
    if args.include_enrichment:
        print("  - assets_mentioned: Stocks, ETFs, or bonds discussed")
        print("  - industries_mentioned: Industries referenced")
        print("  - market_event: Market event or news mentioned")
    
    # Print some statistics
    account_usage = {}
    
    for thread in threads:
        # Count account usage
        acc_id = thread["account_id"]
        account_usage[acc_id] = account_usage.get(acc_id, 0) + 1
    
    print(f"\nAccount statistics:")
    print(f"  Total threads: {len(threads)}")
    print(f"  Unique accounts used: {len(account_usage)}")
    print(f"  Average threads per account: {len(threads) / len(account_usage):.2f}")
    
    print(f"\nTop 10 most active accounts (by number of email threads):")
    top_accounts = sorted(account_usage.items(), key=lambda x: x[1], reverse=True)[:10]
    for acc_id, count in top_accounts:
        print(f"  {acc_id}: {count} threads")
    
    # Print additional statistics if enrichment is included
    if args.include_enrichment:
        asset_counts = {}
        industry_counts = {}
        
        for thread in threads:
            # Count assets
            if "assets_mentioned" in thread:
                for asset in thread["assets_mentioned"].split(", "):
                    asset_counts[asset] = asset_counts.get(asset, 0) + 1
            # Count industries
            if "industries_mentioned" in thread:
                for industry in thread["industries_mentioned"].split(", "):
                    industry_counts[industry] = industry_counts.get(industry, 0) + 1
        
        print(f"\nMost frequently mentioned assets:")
        top_assets = sorted(asset_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        for asset, count in top_assets:
            print(f"  {asset}: {count} times")
        
        print(f"\nMost frequently mentioned industries:")
        top_industries = sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        for industry, count in top_industries:
            print(f"  {industry}: {count} times")

if __name__ == "__main__":
    main()

