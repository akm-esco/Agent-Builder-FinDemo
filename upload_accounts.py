import csv
import json
from elasticsearch import Elasticsearch, helpers
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================
# For better security:
# 1. Copy config_example.py to config.py
# 2. Fill in your actual credentials in config.py
# 3. config.py is in .gitignore and won't be committed
# ============================================================================

try:
    from config import ES_ENDPOINT_URL, ES_API_KEY
    print("✓ Using credentials from config.py")
except ImportError:
    # Fallback to example values (CHANGE THESE!)
    print("⚠ Warning: config.py not found. Using example credentials.")
    print("  Copy config_example.py to config.py and update with your credentials.")
    ES_ENDPOINT_URL = "https://your-deployment.es.region.cloud.elastic.cloud:443"
    ES_API_KEY = "your-api-key-here"

INDEX_NAME = "account-information"
CSV_FILE = "account_information.csv"
BATCH_SIZE = 500
REQUEST_TIMEOUT = 60
AUTO_DELETE_EXISTING_INDEX = True

# ============================================================================

def create_es_client():
    """Create and return an Elasticsearch client"""
    es_params = {
        "hosts": [ES_ENDPOINT_URL],
        "api_key": ES_API_KEY,
        "request_timeout": REQUEST_TIMEOUT,
        "max_retries": 3,
        "retry_on_timeout": True
    }
    
    try:
        es = Elasticsearch(**es_params)
        if es.ping():
            info = es.info()
            print(f"✓ Connected to Elasticsearch")
            print(f"  Cluster: {info['cluster_name']}")
            print(f"  Version: {info['version']['number']}")
            return es
        else:
            print("✗ Failed to connect")
            return None
    except Exception as e:
        print(f"✗ Connection error: {str(e)}")
        return None

def create_index_with_mapping(es):
    """Create the index with appropriate mappings for account information"""
    
    info = es.info()
    is_serverless = info.get('version', {}).get('build_flavor') == 'serverless'
    
    mapping = {
        "mappings": {
            "properties": {
                "account_id": {"type": "keyword"},
                "account_holder_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "first_name": {"type": "keyword"},
                "last_name": {"type": "keyword"},
                "email": {"type": "keyword"},
                "phone": {"type": "keyword"},
                "street_address": {"type": "text"},
                "city": {"type": "keyword"},
                "state": {"type": "keyword"},
                "zip_code": {"type": "keyword"},
                "age": {"type": "integer"},
                "account_type": {"type": "keyword"},
                "account_opened_date": {"type": "date", "format": "yyyy-MM-dd"},
                "account_status": {"type": "keyword"},
                "risk_profile": {"type": "keyword"},
                "investment_objective": {"type": "keyword"},
                "investment_objective_semantic": {
                    "type": "semantic_text",
                    "inference_id": ".elser-2-elastic"
                },
                "employment_status": {"type": "keyword"},
                "annual_income": {"type": "long"},
                "net_worth": {"type": "long"},
                "portfolio_value": {"type": "double"},
                "cash_balance": {"type": "double"},
                "market_value": {"type": "double"},
                "cost_basis": {"type": "double"},
                "unrealized_gain_loss": {"type": "double"},
                "unrealized_gain_loss_pct": {"type": "double"},
                "ytd_return_pct": {"type": "double"},
                "last_activity_date": {"type": "date", "format": "yyyy-MM-dd"},
                "advisor_assigned": {"type": "keyword"},
                "kyc_status": {"type": "keyword"},
                "tax_id_verified": {"type": "keyword"},
                "accredited_investor": {"type": "keyword"},
                "created_at": {"type": "date", "format": "yyyy-MM-dd HH:mm:ss||strict_date_optional_time||epoch_millis"},
                "indexed_at": {"type": "date"}
            }
        }
    }
    
    # Add settings - mode works in both serverless and managed
    if is_serverless:
        mapping["settings"] = {
            "index": {
                "mode": "lookup"
            }
        }
    else:
        mapping["settings"] = {
            "number_of_shards": 1,
            "number_of_replicas": 1,
            "index": {
                "mode": "lookup"
            }
        }
    
    print(f"  Deployment type: {'Serverless' if is_serverless else 'Managed'}")
    print(f"  Index mode: lookup")
    
    if es.indices.exists(index=INDEX_NAME):
        print(f"⚠ Index '{INDEX_NAME}' already exists.")
        if AUTO_DELETE_EXISTING_INDEX:
            print(f"  Auto-deleting existing index")
            es.indices.delete(index=INDEX_NAME)
            print(f"✓ Deleted existing index")
    
    try:
        es.indices.create(index=INDEX_NAME, body=mapping)
        print(f"✓ Created index '{INDEX_NAME}' with mappings")
        print(f"✓ Semantic text field: investment_objective_semantic (ELSER .elser-2-elastic)")
        return True
    except Exception as e:
        print(f"✗ Error creating index: {str(e)}")
        return False

def generate_documents(csv_file):
    """Generator function to read CSV and yield documents"""
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            doc = {
                "_index": INDEX_NAME,
                "_id": row['account_id'],
                "_source": {
                    "account_id": row['account_id'],
                    "account_holder_name": row['account_holder_name'],
                    "first_name": row['first_name'],
                    "last_name": row['last_name'],
                    "email": row['email'],
                    "phone": row['phone'],
                    "street_address": row['street_address'],
                    "city": row['city'],
                    "state": row['state'],
                    "zip_code": row['zip_code'],
                    "age": int(row['age']),
                    "account_type": row['account_type'],
                    "account_opened_date": row['account_opened_date'],
                    "account_status": row['account_status'],
                    "risk_profile": row['risk_profile'],
                    "investment_objective": row['investment_objective'],
                    "investment_objective_semantic": row['investment_objective'],
                    "employment_status": row['employment_status'],
                    "annual_income": int(float(row['annual_income'])),
                    "net_worth": int(float(row['net_worth'])),
                    "portfolio_value": float(row['portfolio_value']),
                    "cash_balance": float(row['cash_balance']),
                    "market_value": float(row['market_value']),
                    "cost_basis": float(row['cost_basis']),
                    "unrealized_gain_loss": float(row['unrealized_gain_loss']),
                    "unrealized_gain_loss_pct": float(row['unrealized_gain_loss_pct']),
                    "ytd_return_pct": float(row['ytd_return_pct']),
                    "last_activity_date": row['last_activity_date'],
                    "advisor_assigned": row['advisor_assigned'],
                    "kyc_status": row['kyc_status'],
                    "tax_id_verified": row['tax_id_verified'],
                    "accredited_investor": row['accredited_investor'],
                    "created_at": row['created_at'],
                    "indexed_at": datetime.now().isoformat()
                }
            }
            yield doc

def upload_documents(es, csv_file):
    """Upload documents to Elasticsearch using bulk API"""
    print(f"\nUploading documents from {csv_file}...")
    print(f"Batch size: {BATCH_SIZE} documents per batch\n")
    
    try:
        success_count = 0
        error_count = 0
        
        for ok, response in helpers.streaming_bulk(
            es,
            generate_documents(csv_file),
            chunk_size=BATCH_SIZE,
            raise_on_error=False,
            max_retries=3
        ):
            if ok:
                success_count += 1
                if success_count % 500 == 0:
                    print(f"  Uploaded {success_count} documents...")
            else:
                error_count += 1
                print(f"✗ Error uploading document: {response}")
        
        print(f"\n✓ Upload complete!")
        print(f"  Successfully uploaded: {success_count} documents")
        if error_count > 0:
            print(f"  Errors: {error_count} documents")
        
        es.indices.refresh(index=INDEX_NAME)
        return success_count, error_count
        
    except Exception as e:
        print(f"✗ Error during bulk upload: {str(e)}")
        return 0, 0

def verify_upload(es):
    """Verify the upload by checking document count"""
    try:
        count = es.count(index=INDEX_NAME)['count']
        
        print(f"\n{'='*60}")
        print("VERIFICATION")
        print(f"{'='*60}")
        print(f"Documents in index: {count}")
        
        # Sample aggregations
        result = es.search(
            index=INDEX_NAME,
            body={
                "size": 0,
                "aggs": {
                    "by_risk_profile": {
                        "terms": {"field": "risk_profile", "size": 10}
                    },
                    "by_account_type": {
                        "terms": {"field": "account_type", "size": 10}
                    },
                    "avg_portfolio": {
                        "avg": {"field": "portfolio_value"}
                    },
                    "total_aum": {
                        "sum": {"field": "portfolio_value"}
                    }
                }
            }
        )
        
        print(f"\nRisk Profile Distribution:")
        for bucket in result['aggregations']['by_risk_profile']['buckets']:
            print(f"  {bucket['key']}: {bucket['doc_count']}")
        
        print(f"\nAccount Type Distribution:")
        for bucket in result['aggregations']['by_account_type']['buckets'][:5]:
            print(f"  {bucket['key']}: {bucket['doc_count']}")
        
        avg_portfolio = result['aggregations']['avg_portfolio']['value']
        total_aum = result['aggregations']['total_aum']['value']
        print(f"\nPortfolio Metrics:")
        print(f"  Total AUM: ${total_aum:,.2f}")
        print(f"  Average Portfolio: ${avg_portfolio:,.2f}")
        
    except Exception as e:
        print(f"\n✗ Error during verification: {str(e)}")

def main():
    print("="*60)
    print("ELASTICSEARCH BULK UPLOADER")
    print("Account Information")
    print("="*60)
    print(f"\nConfiguration:")
    print(f"  Endpoint: {ES_ENDPOINT_URL}")
    print(f"  Index: {INDEX_NAME}")
    print(f"  CSV: {CSV_FILE}")
    print("="*60)
    
    print("\n[1/4] Connecting to Elasticsearch...")
    es = create_es_client()
    if not es:
        return
    
    print("\n[2/4] Creating/checking index...")
    if not create_index_with_mapping(es):
        return
    
    print("\n[3/4] Counting documents in CSV...")
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        doc_count = sum(1 for line in f) - 1
    print(f"✓ Found {doc_count} documents to upload")
    
    print("\n[4/4] Uploading documents...")
    success_count, error_count = upload_documents(es, CSV_FILE)
    
    if success_count > 0:
        verify_upload(es)
    
    print(f"\n{'='*60}")
    print("UPLOAD COMPLETE")
    print(f"{'='*60}")
    print(f"\nIndex: {INDEX_NAME}")
    print(f"Documents: {success_count}")
    print()

if __name__ == "__main__":
    main()

