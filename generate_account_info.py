import csv
import json
import random
from datetime import datetime, timedelta
from decimal import Decimal

# Read unique account IDs from the email dataset
print("Reading account IDs from email dataset...")
account_ids = set()
with open('wealth_management_emails.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        account_ids.add(row['account_id'])

account_ids = sorted(list(account_ids))
print(f"Found {len(account_ids)} unique accounts")

# Reference data for generating realistic account information
FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
    "William", "Barbara", "David", "Elizabeth", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
    "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
    "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle",
    "Kenneth", "Dorothy", "Kevin", "Carol", "Brian", "Amanda", "George", "Melissa",
    "Timothy", "Deborah", "Ronald", "Stephanie", "Edward", "Rebecca", "Jason", "Sharon",
    "Jeffrey", "Laura", "Ryan", "Cynthia", "Jacob", "Kathleen", "Gary", "Amy",
    "Nicholas", "Shirley", "Eric", "Angela", "Jonathan", "Helen", "Stephen", "Anna",
    "Larry", "Brenda", "Justin", "Pamela", "Scott", "Nicole", "Brandon", "Emma",
    "Benjamin", "Samantha", "Samuel", "Katherine", "Raymond", "Christine", "Gregory", "Debra"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas",
    "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "White",
    "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young",
    "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
    "Carter", "Roberts", "Gomez", "Phillips", "Evans", "Turner", "Diaz", "Parker",
    "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris", "Morales", "Murphy",
    "Cook", "Rogers", "Gutierrez", "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey",
    "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox", "Ward", "Richardson",
    "Watson", "Brooks", "Chavez", "Wood", "James", "Bennett", "Gray", "Mendoza"
]

STATES = [
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
    "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
    "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
    "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
]

ACCOUNT_TYPES = [
    "Individual Brokerage",
    "Joint Brokerage",
    "Traditional IRA",
    "Roth IRA",
    "SEP IRA",
    "401(k) Rollover",
    "Trust Account",
    "Corporate Account",
    "Retirement Account",
    "Managed Account"
]

RISK_PROFILES = [
    "Conservative",
    "Moderately Conservative",
    "Moderate",
    "Moderately Aggressive",
    "Aggressive"
]

INVESTMENT_OBJECTIVES = [
    "Capital Preservation",
    "Income Generation",
    "Balanced Growth and Income",
    "Long-term Growth",
    "Aggressive Growth",
    "Tax-Advantaged Income",
    "Retirement Planning",
    "Education Funding",
    "Estate Planning",
    "Wealth Accumulation"
]

EMPLOYMENT_STATUSES = [
    "Employed Full-Time",
    "Employed Part-Time",
    "Self-Employed",
    "Retired",
    "Business Owner",
    "Executive",
    "Professional",
    "Consultant",
    "Not Employed"
]

def generate_phone():
    """Generate a realistic US phone number"""
    area_code = random.randint(200, 999)
    exchange = random.randint(200, 999)
    number = random.randint(1000, 9999)
    return f"({area_code}) {exchange}-{number}"

def generate_email(first_name, last_name):
    """Generate a realistic email address"""
    domains = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com", "aol.com"]
    formats = [
        f"{first_name.lower()}.{last_name.lower()}",
        f"{first_name.lower()}{last_name.lower()}",
        f"{first_name.lower()}{random.randint(1, 999)}",
        f"{first_name[0].lower()}{last_name.lower()}",
        f"{first_name.lower()}.{last_name[0].lower()}"
    ]
    return f"{random.choice(formats)}@{random.choice(domains)}"

def generate_account_info(account_id):
    """Generate detailed account information for a given account ID"""
    
    # Generate personal information
    first_name = random.choice(FIRST_NAMES)
    last_name = random.choice(LAST_NAMES)
    
    # For joint accounts, add second name
    account_type = random.choice(ACCOUNT_TYPES)
    if "Joint" in account_type:
        second_first = random.choice(FIRST_NAMES)
        account_holder_name = f"{first_name} {last_name} & {second_first} {last_name}"
    else:
        account_holder_name = f"{first_name} {last_name}"
    
    # Generate account opening date (1-15 years ago)
    days_ago = random.randint(365, 365 * 15)
    account_opened = datetime.now() - timedelta(days=days_ago)
    
    # Generate last activity date (within last 60 days)
    last_activity = datetime.now() - timedelta(days=random.randint(1, 60))
    
    # Generate portfolio value (correlated with account age and type)
    base_value = random.uniform(10000, 5000000)
    if "IRA" in account_type or "Retirement" in account_type:
        base_value *= random.uniform(1.5, 3.0)  # Retirement accounts tend to be larger
    if "Trust" in account_type or "Corporate" in account_type:
        base_value *= random.uniform(2.0, 5.0)  # Trust/corporate accounts are larger
    
    portfolio_value = round(base_value, 2)
    
    # Generate cash balance (typically 2-10% of portfolio)
    cash_balance = round(portfolio_value * random.uniform(0.02, 0.10), 2)
    
    # Generate market value
    market_value = round(portfolio_value - cash_balance, 2)
    
    # Generate cost basis (for unrealized gains/losses)
    cost_basis = round(market_value * random.uniform(0.70, 1.05), 2)
    unrealized_gain_loss = round(market_value - cost_basis, 2)
    unrealized_gain_loss_pct = round((unrealized_gain_loss / cost_basis * 100), 2) if cost_basis > 0 else 0
    
    # Generate YTD return
    ytd_return = round(random.uniform(-15.0, 35.0), 2)
    
    # Generate address
    street_number = random.randint(100, 9999)
    street_names = ["Main", "Oak", "Maple", "Cedar", "Elm", "Washington", "Park", "Lake", "Hill", "Pine"]
    street_types = ["St", "Ave", "Rd", "Ln", "Dr", "Ct", "Way", "Blvd"]
    street = f"{street_number} {random.choice(street_names)} {random.choice(street_types)}"
    
    city_examples = [
        "Springfield", "Franklin", "Clinton", "Madison", "Georgetown", "Arlington",
        "Salem", "Fairview", "Bristol", "Manchester", "Oakland", "Riverside",
        "Clayton", "Milton", "Newport", "Ashland", "Burlington", "Dayton"
    ]
    city = random.choice(city_examples)
    state = random.choice(STATES)
    zip_code = f"{random.randint(10000, 99999)}"
    
    # Generate age based on account type
    if "Retirement" in account_type or "IRA" in account_type:
        age = random.randint(45, 80)
    elif "Trust" in account_type:
        age = random.randint(50, 85)
    else:
        age = random.randint(25, 75)
    
    # Generate annual income
    income_brackets = [50000, 75000, 100000, 150000, 200000, 300000, 500000, 1000000]
    annual_income = random.choice(income_brackets) + random.randint(-20000, 50000)
    
    # Generate net worth (typically 5-20x annual income, depending on age)
    net_worth_multiplier = (age - 20) / 5  # Increases with age
    net_worth = round(annual_income * random.uniform(5, net_worth_multiplier), 0)
    
    # Risk profile often correlates with age
    if age < 35:
        risk_profile = random.choice(["Moderate", "Moderately Aggressive", "Aggressive"])
    elif age < 55:
        risk_profile = random.choice(["Moderately Conservative", "Moderate", "Moderately Aggressive"])
    else:
        risk_profile = random.choice(["Conservative", "Moderately Conservative", "Moderate"])
    
    # Investment objective correlates with account type and age
    if "Retirement" in account_type or "IRA" in account_type:
        if age >= 60:
            investment_objective = random.choice(["Capital Preservation", "Income Generation", "Balanced Growth and Income"])
        else:
            investment_objective = random.choice(["Retirement Planning", "Long-term Growth", "Balanced Growth and Income"])
    elif "Trust" in account_type:
        investment_objective = random.choice(["Estate Planning", "Capital Preservation", "Tax-Advantaged Income"])
    else:
        investment_objective = random.choice(INVESTMENT_OBJECTIVES)
    
    # Employment status correlates with age
    if age >= 65:
        employment_status = "Retired" if random.random() < 0.7 else random.choice(EMPLOYMENT_STATUSES[:5])
    elif age >= 55:
        employment_status = random.choice(EMPLOYMENT_STATUSES[:8])
    else:
        employment_status = random.choice(EMPLOYMENT_STATUSES[:7])
    
    return {
        "account_id": account_id,
        "account_holder_name": account_holder_name,
        "first_name": first_name,
        "last_name": last_name,
        "email": generate_email(first_name, last_name),
        "phone": generate_phone(),
        "street_address": street,
        "city": city,
        "state": state,
        "zip_code": zip_code,
        "age": age,
        "account_type": account_type,
        "account_opened_date": account_opened.strftime("%Y-%m-%d"),
        "account_status": "Active" if random.random() < 0.98 else "Inactive",
        "risk_profile": risk_profile,
        "investment_objective": investment_objective,
        "employment_status": employment_status,
        "annual_income": annual_income,
        "net_worth": int(net_worth),
        "portfolio_value": portfolio_value,
        "cash_balance": cash_balance,
        "market_value": market_value,
        "cost_basis": cost_basis,
        "unrealized_gain_loss": unrealized_gain_loss,
        "unrealized_gain_loss_pct": unrealized_gain_loss_pct,
        "ytd_return_pct": ytd_return,
        "last_activity_date": last_activity.strftime("%Y-%m-%d"),
        "advisor_assigned": f"ADV{random.randint(1000, 9999)}",
        "kyc_status": "Complete" if random.random() < 0.95 else "Pending",
        "tax_id_verified": "Yes" if random.random() < 0.98 else "No",
        "accredited_investor": "Yes" if annual_income >= 200000 or net_worth >= 1000000 else "No",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

def main():
    """Generate account information for all accounts in the email dataset"""
    
    print("\nGenerating account information...")
    accounts = []
    
    for i, account_id in enumerate(account_ids):
        account = generate_account_info(account_id)
        accounts.append(account)
        
        if (i + 1) % 100 == 0:
            print(f"  Generated {i + 1} accounts...")
    
    # Write to CSV
    csv_filename = "account_information.csv"
    fieldnames = [
        "account_id", "account_holder_name", "first_name", "last_name", "email", "phone",
        "street_address", "city", "state", "zip_code", "age", "account_type",
        "account_opened_date", "account_status", "risk_profile", "investment_objective",
        "employment_status", "annual_income", "net_worth", "portfolio_value",
        "cash_balance", "market_value", "cost_basis", "unrealized_gain_loss",
        "unrealized_gain_loss_pct", "ytd_return_pct", "last_activity_date",
        "advisor_assigned", "kyc_status", "tax_id_verified", "accredited_investor",
        "created_at"
    ]
    
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(accounts)
    
    print(f"\n✓ Successfully generated {csv_filename} with {len(accounts)} accounts!")
    
    # Write to JSON Lines format as well
    jsonl_filename = "account_information.jsonl"
    with open(jsonl_filename, 'w', encoding='utf-8') as f:
        for account in accounts:
            f.write(json.dumps(account) + '\n')
    
    print(f"✓ Also saved as {jsonl_filename} (JSON Lines format)")
    
    # Print statistics
    print(f"\n{'='*60}")
    print("ACCOUNT STATISTICS")
    print(f"{'='*60}")
    
    total_aum = sum(acc['portfolio_value'] for acc in accounts)
    avg_portfolio = total_aum / len(accounts)
    
    print(f"\nPortfolio Metrics:")
    print(f"  Total AUM: ${total_aum:,.2f}")
    print(f"  Average Portfolio: ${avg_portfolio:,.2f}")
    print(f"  Largest Portfolio: ${max(acc['portfolio_value'] for acc in accounts):,.2f}")
    print(f"  Smallest Portfolio: ${min(acc['portfolio_value'] for acc in accounts):,.2f}")
    
    # Account type distribution
    account_type_counts = {}
    for acc in accounts:
        account_type_counts[acc['account_type']] = account_type_counts.get(acc['account_type'], 0) + 1
    
    print(f"\nAccount Type Distribution:")
    for acc_type, count in sorted(account_type_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {acc_type}: {count} ({count/len(accounts)*100:.1f}%)")
    
    # Risk profile distribution
    risk_counts = {}
    for acc in accounts:
        risk_counts[acc['risk_profile']] = risk_counts.get(acc['risk_profile'], 0) + 1
    
    print(f"\nRisk Profile Distribution:")
    for risk, count in sorted(risk_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {risk}: {count} ({count/len(accounts)*100:.1f}%)")
    
    # Age distribution
    ages = [acc['age'] for acc in accounts]
    print(f"\nAge Distribution:")
    print(f"  Average Age: {sum(ages)/len(ages):.1f}")
    print(f"  Youngest: {min(ages)}")
    print(f"  Oldest: {max(ages)}")
    
    # Accredited investors
    accredited = sum(1 for acc in accounts if acc['accredited_investor'] == 'Yes')
    print(f"\nAccredited Investors: {accredited} ({accredited/len(accounts)*100:.1f}%)")
    
    print()

if __name__ == "__main__":
    main()
